"""
app.py
──────────────────────────────────────────────────────────────────────────────
Streamlit skeleton — plug your call_llm() in and go.

Sections
────────
1. Imports & page config
2. Custom CSS  (dark terminal aesthetic)
3. Session state init
4. Sidebar — system prompt + parameters
5. Main — chat interface
6. ──── PLUG YOUR call_llm HERE ────
"""

import streamlit as st
from prompt import SYSTEM_PROMPT, build_prompt
from genai_engine import call_llm    



# 1. PAGE CONFIG
st.set_page_config(
    page_title="Social Media Post Analyzer",
    page_icon="📱",
    layout="wide",
    # initial_sidebar_state="expanded",
)


# ─────────────────────────────────────────────────────────────────────────────
# 2. CUSTOM CSS
# ─────────────────────────────────────────────────────────────────────────────

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Syne:wght@400;700&display=swap');

/* ── root ── */
html, body, [class*="css"] {
    font-family: 'Syne', sans-serif;
    background: #0d0d0d;
    color: #e8e8e0;
}

/* ── sidebar ── */
[data-testid="stSidebar"] {
    background: #111;
    border-right: 1px solid #2a2a2a;
}
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p {
    color: #aaa !important;
    font-size: 0.82rem;
    letter-spacing: 0.05em;
    text-transform: uppercase;
}

/* ── chat messages ── */
.user-msg, .bot-msg {
    padding: 0.9rem 1.2rem;
    border-radius: 6px;
    margin-bottom: 0.7rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.88rem;
    line-height: 1.65;
}
.user-msg {
    background: #1a1a1a;
    border-left: 3px solid #f0c040;
    color: #e8e8e0;
}
.bot-msg {
    background: #141414;
    border-left: 3px solid #40c0a0;
    color: #d0d8d0;
}
.role-label {
    font-size: 0.7rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin-bottom: 0.35rem;
    opacity: 0.55;
}

/* ── input area ── */
.stTextArea textarea {
    background: #111 !important;
    color: #e8e8e0 !important;
    border: 1px solid #2a2a2a !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.88rem !important;
    border-radius: 6px !important;
}
.stTextArea textarea:focus {
    border-color: #f0c040 !important;
    box-shadow: 0 0 0 2px rgba(240,192,64,0.15) !important;
}

/* ── buttons ── */
.stButton > button {
    background: #f0c040;
    color: #0d0d0d;
    font-family: 'Syne', sans-serif;
    font-weight: 700;
    font-size: 0.82rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    border: none;
    border-radius: 4px;
    padding: 0.5rem 1.4rem;
    transition: background 0.15s;
}
.stButton > button:hover {
    background: #ffd966;
}
.stButton > button[kind="secondary"] {
    background: transparent;
    color: #666;
    border: 1px solid #2a2a2a;
}
.stButton > button[kind="secondary"]:hover {
    border-color: #555;
    color: #aaa;
}

/* ── status badges ── */
.badge-ok    { color: #40c0a0; font-size: 0.78rem; }
.badge-error { color: #f06060; font-size: 0.78rem; }
.badge-spin  { color: #f0c040; font-size: 0.78rem; }

/* ── headings ── */
h1 { font-family: 'Syne', sans-serif; font-size: 1.4rem; letter-spacing: -0.01em; }
h3 { font-family: 'Syne', sans-serif; font-size: 0.95rem; color: #555; text-transform: uppercase; letter-spacing: 0.1em; }

/* hide streamlit chrome ── */
#MainMenu, footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# 3. SESSION STATE
# ─────────────────────────────────────────────────────────────────────────────

def _init_state():
    defaults = {
        "messages":      [],   # [{"role": "user"|"assistant", "text": "..."}]
        "last_status":   None, # "ok" | "error" | None
        "last_error":    "",
        "total_calls":   0,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

_init_state()


# ─────────────────────────────────────────────────────────────────────────────
# 4. SIDEBAR — configuration
# ─────────────────────────────────────────────────────────────────────────────

# with st.sidebar:
#     st.markdown("## ⚡ Config")
#     st.divider()

#     system_prompt = st.text_area(
#         "System prompt",
#         value="You are a helpful, concise assistant.",
#         height=120,
#         help="Sets the persona / instructions for every call.",
#     )

#     st.markdown("#### Parameters")
#     temperature = st.slider("Temperature", 0.0, 1.0, 0.5, 0.05)
#     max_tokens  = st.slider("Max tokens",  100, 4000, 1000, 100)
#     expect_json = st.toggle("Expect JSON response", value=False)

#     st.divider()
#     st.markdown("#### Session")
#     col1, col2 = st.columns(2)
#     with col1:
#         st.metric("Calls", st.session_state.total_calls)
#     with col2:
#         if st.session_state.last_status == "ok":
#             st.markdown('<p class="badge-ok">● OK</p>', unsafe_allow_html=True)
#         elif st.session_state.last_status == "error":
#             st.markdown('<p class="badge-error">● Error</p>', unsafe_allow_html=True)

#     if st.button("Clear chat", type="secondary", use_container_width=True):
#         st.session_state.messages    = []
#         st.session_state.last_status = None
#         st.session_state.last_error  = ""
#         st.rerun()


# ─────────────────────────────────────────────────────────────────────────────
# 5. MAIN — header + chat history
# ─────────────────────────────────────────────────────────────────────────────

st.markdown("# Social Media Post Analyzer")
st.markdown("### Generative AI system that analyzes the text of a social media post and classifies its tone, intent, and communication style")
st.divider()

chat_container = st.container()

with chat_container:
    if not st.session_state.messages:
        st.markdown(
            '<p style="color:#333; font-family: JetBrains Mono, monospace; font-size:0.85rem;">'
            '// start a conversation below</p>',
            unsafe_allow_html=True,
        )
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            st.markdown(
                f'<div class="user-msg"><div class="role-label">you</div>{msg["text"]}</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f'<div class="bot-msg"><div class="role-label">assistant</div>{msg["text"]}</div>',
                unsafe_allow_html=True,
            )

if st.session_state.last_status == "error":
    st.error(st.session_state.last_error)

st.divider()

# ─────────────────────────────────────────────────────────────────────────────
# 6. INPUT + ──── PLUG YOUR call_llm HERE ────
# ─────────────────────────────────────────────────────────────────────────────

user_input = st.text_area(
    "Your message",
    placeholder="Ask anything…",
    height=100,
    label_visibility="collapsed",
)

col_send, col_space = st.columns([1, 5])
with col_send:
    send = st.button("Send ⚡", use_container_width=True)

if send and user_input.strip():
    # Save user turn
    st.session_state.messages.append({"role": "user", "text": user_input.strip()})

    # ── ⬇⬇  THIS IS WHERE YOU PLUG IN YOUR call_llm  ⬇⬇ ─────────────────────
    with st.spinner("Thinking…"):
        result = call_llm(
            system_prompt=SYSTEM_PROMPT,
            user_message=user_input.strip(),
            temperature=0.2,
            max_tokens=300,
            expect_json=True,
        )
    # ── ⬆⬆  END PLUG-IN ZONE  ⬆⬆ ──────────────────────────────────────────

    st.session_state.total_calls += 1

    if result["status"] == "ok":
        # Plain text response
        reply = result.get("text") or str(result.get("data", ""))
        st.session_state.messages.append({"role": "assistant", "text": reply})
        st.session_state.last_status = "ok"
        st.session_state.last_error  = ""

    else:
        st.session_state.last_status = "error"
        st.session_state.last_error  = result.get("message", "Unknown error.")

    st.rerun()