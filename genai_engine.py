"""
llm_client.py
─────────────────────────────────────────────────────────────────────────────
Skeleton for a Gemini-first / OpenRouter-fallback LLM client.

Pattern lifted from a racing-sim debrief app and generalised for any project.

Usage
─────
    from llm_client import call_llm

    result = call_llm(
        system_prompt="You are a helpful assistant.",
        user_message="Explain recursion in one paragraph.",
    )
    if result["status"] == "ok":
        print(result["text"])
    else:
        print("Error:", result["message"])

Environment variables (via .env or Streamlit secrets)
──────────────────────────────────────────────────────
    GEMINI_API_KEY      (or GOOGLE_API_KEY)
    OPENROUTER_API_KEY
"""

import json
import os

from dotenv import load_dotenv
from google import genai as google_genai
from openai import OpenAI

load_dotenv()


# ─────────────────────────────────────────────────────────────────────────────
# CONFIG — swap models here without touching any logic
# ─────────────────────────────────────────────────────────────────────────────

GEMINI_MODELS = [
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
    "gemini-2.5-flash-lite",
]

OPENROUTER_MODELS = [
    "meta-llama/llama-3.3-70b-instruct:free",
    "mistralai/mistral-small-3.1-24b-instruct:free",
    "deepseek/deepseek-r1:free",
]

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

DEFAULT_TEMPERATURE = 0.5
DEFAULT_MAX_TOKENS  = 1000


# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def _get_secret(key: str) -> str:
    """Read from Streamlit secrets first, fall back to .env / environment."""
    try:
        import streamlit as st          # optional — only needed on Streamlit
        return st.secrets.get(key, "")
    except Exception:
        return os.getenv(key, "")


def _parse_json(raw: str) -> dict:
    """Strip optional ```json … ``` fences, then parse."""
    text = raw.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        text  = "\n".join(lines[1:-1]).strip()
    return json.loads(text)


def _log(label: str, detail: str = "") -> None:
    """Minimal console logger — replace with your own logging module."""
    print(f"[llm_client] {label}" + (f": {detail}" if detail else ""))


# ─────────────────────────────────────────────────────────────────────────────
# PROVIDER — GEMINI
# ─────────────────────────────────────────────────────────────────────────────

def _call_gemini(
    system_prompt: str,
    user_message: str,
    temperature: float,
    max_tokens: int,
) -> tuple[str, str]:
    """
    Try each Gemini model in order.
    Returns (text, model_name) on success.
    Raises RuntimeError on hard failure or full quota exhaustion.
    """
    api_key = _get_secret("GEMINI_API_KEY") or _get_secret("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("Gemini API key not set (GEMINI_API_KEY / GOOGLE_API_KEY).")

    client      = google_genai.Client(api_key=api_key)
    full_prompt = f"{system_prompt}\n\n{user_message}"

    for model in GEMINI_MODELS:
        try:
            response = client.models.generate_content(
                model=model,
                contents=full_prompt,
                config={
                    "temperature": temperature,
                    "max_output_tokens": max_tokens,
                },
            )
            _log(f"Gemini OK — {model}")
            return response.text, model

        except Exception as e:
            err = str(e)
            if "429" in err or "quota" in err.lower():
                _log(f"Gemini quota — {model}", err)
                continue                         # try next model
            _log(f"Gemini hard error — {model}", err)
            raise RuntimeError(f"Gemini failed on {model}: {e}")

    raise RuntimeError("All Gemini models quota-exhausted.")


# ─────────────────────────────────────────────────────────────────────────────
# PROVIDER — OPENROUTER
# ─────────────────────────────────────────────────────────────────────────────

def _call_openrouter(
    system_prompt: str,
    user_message: str,
    temperature: float,
    max_tokens: int,
) -> tuple[str, str]:
    """
    Try each OpenRouter model in order.
    Returns (text, model_name) on success.
    Raises RuntimeError if every model fails.
    """
    api_key = _get_secret("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("OpenRouter API key not set (OPENROUTER_API_KEY).")

    client = OpenAI(base_url=OPENROUTER_BASE_URL, api_key=api_key)

    for model in OPENROUTER_MODELS:
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user",   "content": user_message},
                ],
                temperature=temperature,
                max_tokens=max_tokens,
            )
            text = response.choices[0].message.content
            _log(f"OpenRouter OK — {model}")
            return text, model

        except Exception as e:
            _log(f"OpenRouter error — {model}", str(e))
            continue

    raise RuntimeError("All OpenRouter models failed.")


# ─────────────────────────────────────────────────────────────────────────────
# UNIFIED CALLER — Gemini → OpenRouter fallback
# ─────────────────────────────────────────────────────────────────────────────

def _call_with_fallback(
    system_prompt: str,
    user_message: str,
    temperature: float,
    max_tokens: int,
) -> str:
    """
    Try Gemini first. On quota exhaustion, fall back to OpenRouter.
    Returns raw response text.
    Raises RuntimeError if both providers fail.
    """
    try:
        text, _ = _call_gemini(system_prompt, user_message, temperature, max_tokens)
        return text

    except RuntimeError as gemini_err:
        _log("Gemini unavailable — trying OpenRouter", str(gemini_err))

    text, _ = _call_openrouter(system_prompt, user_message, temperature, max_tokens)
    return text


# ─────────────────────────────────────────────────────────────────────────────
# PUBLIC API
# ─────────────────────────────────────────────────────────────────────────────

def call_llm(
    system_prompt: str,
    user_message: str,
    temperature: float = DEFAULT_TEMPERATURE,
    max_tokens: int    = DEFAULT_MAX_TOKENS,
    expect_json: bool  = False,
) -> dict:
    """
    Send a prompt and return a unified result dict.

    Parameters
    ──────────
    system_prompt   System / persona instructions.
    user_message    The actual user turn.
    temperature     Sampling temperature (0 = deterministic, 1 = creative).
    max_tokens      Hard cap on output length.
    expect_json     If True, strip markdown fences and parse the response as JSON.
                    On parse failure, returns status="error".

    Returns
    ───────
    Success (plain):  {"status": "ok",    "text": "..."}
    Success (JSON):   {"status": "ok",    "data": {...}}
    Failure:          {"status": "error", "message": "..."}
    """
    try:
        raw = _call_with_fallback(system_prompt, user_message, temperature, max_tokens)

        if expect_json:
            try:
                return {"status": "ok", "data": _parse_json(raw)}
            except json.JSONDecodeError as e:
                _log("JSON parse error", str(e))
                return {"status": "error", "message": "Response was not valid JSON. Try again."}

        return {"status": "ok", "text": raw.strip()}

    except Exception as e:
        _log("Both providers failed", str(e))
        return {"status": "error", "message": f"All LLM providers unreachable. ({e})"}


# ─────────────────────────────────────────────────────────────────────────────
# QUICK SMOKE TEST  (python llm_client.py)
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    result = call_llm(
        system_prompt="You are a concise assistant.",
        user_message="What is the capital of France? Reply in one sentence.",
    )
    print(result)