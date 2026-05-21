# 🚀 Social Media Post Analyzer

[App Link](https://chiral-pulse.streamlit.app/)

An AI-powered application that analyzes the text of a social media post and classifies its **tone**, **intent**, and **communication style** using Generative AI.

Built to demonstrate practical prompt engineering, structured AI outputs, and real-world NLP classification workflows.

---

## ✨ Features

* 🔍 Analyze social media posts in real time
* 🎭 Detect post tone

  * Positive
  * Negative
  * Neutral
* 🎯 Identify intent

  * Promotional
  * Complaint
  * Informational
  * Announcement
  * Opinion
* 🗣️ Detect communication style

  * Formal
  * Casual
  * Persuasive
  * Informative
* 📝 Generate concise AI summaries
* ⚡ Fast response generation using Gemini API
* 🌑 Clean cyberpunk-inspired UI

---

## 🖼️ Preview

### Complaint-style Analysis

* Detects negative sentiment
* Identifies complaint intent
* Summarizes customer frustration

### Informative Announcement Analysis

* Detects neutral tone
* Identifies informational intent
* Extracts maintenance announcement summary

---

## 🛠️ Tech Stack

* **Frontend:** Streamlit
* **Backend:** Python
* **LLM:** Gemini API
* **Prompt Engineering:** Structured classification prompts
* **Environment Management:** dotenv

---

## 📂 Project Structure

```bash
social-media-post-analyzer/
│
│
├── app.py                 # Streamlit frontend
├── gemini_client.py       # Gemini API service layer
├── prompts.py             # Prompt templates
├── requirements.txt
├── .env
│
│
```

---

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/Asadullah2412/Social-Media-Post-Analyzer.git
cd social-media-post-analyzer
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate environment:

#### Windows

```bash
venv\Scripts\activate
```

#### Mac/Linux

```bash
source venv/bin/activate
```

---

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

### 4. Configure API Key

Create a `.env` file:

```env
GEMINI_API_KEY=your_api_key_here
```

---

## ▶️ Run the Application

```bash
streamlit run app.py
```

---

## 🧠 Example Input

```text
Really disappointed with the customer support experience today. I’ve been waiting three days for a response regarding a failed payment issue, and there’s still no resolution.
```

## 📤 Example Output

```json
{
  "tone": "Negative",
  "intent": "Complaint",
  "communication_style": "Opinion",
  "summary": "The post expresses frustration regarding delayed customer support for a payment issue."
}
```

![alt text](<ui2.png>)

---

## 🎯 Use Cases

* Social media moderation
* Brand sentiment analysis
* Customer feedback classification
* AI-powered marketing tools
* Communication intelligence systems
* NLP learning projects

---

## 🔥 Future Improvements

* Multi-language support
* Emotion intensity scoring
* Hashtag and keyword extraction
* Dashboard analytics
* CSV batch analysis
* Fine-tuned classification models
* Export reports as PDF/CSV

---

## 📸 UI Inspiration

The interface is inspired by:

* Cyberpunk terminal aesthetics
* Minimal AI dashboards
* Futuristic conversational systems

![alt text](<ui1.png>)

---

## 🤖 About the Project

This project was created to explore:

* Generative AI applications
* Prompt engineering techniques
* Structured AI responses
* Real-time text classification systems

It demonstrates how LLMs can be used beyond chatbots for practical content intelligence workflows.

---

---

## ⭐ If you like this project

Give it a star on GitHub and connect with me on LinkedIn!
