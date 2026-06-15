# 🤖 J.A.R.V.I.S AI Assistant

J.A.R.V.I.S (Just A Rather Very Intelligent System) is a local AI-powered virtual assistant built using Python, FastAPI, Ollama, ChromaDB, and Faster-Whisper. The assistant supports conversational AI, voice input, memory storage, web search, and local Large Language Models (LLMs) running entirely on your machine.

## 🚀 Features

* 💬 AI Chat Assistant powered by Ollama
* 🎙️ Voice-to-Text using Faster-Whisper
* 🧠 Long-Term Memory using ChromaDB
* 🌐 Web Search Integration
* ⚡ FastAPI Backend
* 🎨 Modern Responsive Frontend
* 🔒 Fully Local and Privacy Friendly
* 📂 Document and Context Retrieval
* 📝 Conversation History Management

---

## 🛠️ Tech Stack

### Backend

* Python
* FastAPI
* Uvicorn
* Ollama
* ChromaDB
* Sentence Transformers
* Faster-Whisper

### Frontend

* HTML5
* CSS3
* JavaScript

### AI Models

* Qwen 2.5 Coder 7B
* Llama 3
* Mistral
* Any Ollama-compatible model

---

## 📁 Project Structure

```text
JARVIS/
│
├── main.py
├── requirements.txt
├── chroma_db/
├── uploads/
├── static/
│   ├── style.css
│   ├── script.js
│
├── templates/
│   └── index.html
│
└── README.md
```

---

## ⚙️ Installation

### Clone Repository

```bash
git clone https://github.com/AspiringAnalyst001/JARVIS-AI.git
cd JARVIS-AI
```

### Create Virtual Environment

```bash
python -m venv venv
```

Activate Environment

#### Windows

```bash
venv\Scripts\activate
```

#### Linux/Mac

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 🦙 Install Ollama

Download Ollama:

https://ollama.com/download

Pull a model:

```bash
ollama pull qwen2.5-coder:7b
```

or

```bash
ollama pull llama3
```

Verify:

```bash
ollama list
```

---

## ▶️ Running JARVIS

Start Ollama:

```bash
ollama serve
```

Run FastAPI Server:

```bash
uvicorn main:app --reload
```

Open Browser:

```text
http://localhost:8000
```

---

## 🎤 Voice Assistant

JARVIS uses Faster-Whisper for local speech recognition.

Supported Features:

* Voice Commands
* Speech-to-Text
* AI Response Generation
* Context-Aware Conversations

---

## 🧠 Memory System

JARVIS stores previous conversations using ChromaDB.

Capabilities:

* Conversation Recall
* Context Retention
* Persistent Memory Storage
* Semantic Search

---

## 🌟 Future Improvements

* Wake Word Detection
* Text-to-Speech
* Image Understanding
* PDF Knowledge Base
* Multi-Agent Support
* Home Automation Integration
* Mobile App Support

---

## 📸 Screenshots

Add screenshots of your JARVIS interface here.

```markdown
![JARVIS Dashboard](screenshots/dashboard.png)
```

---

## 👨‍💻 Author

**Daipayan Sengupta**

* Data Analyst
* Business Analyst
* Python Developer
* AI & Automation Enthusiast

GitHub: https://github.com/AspiringAnalyst001

---

## 📜 License

This project is open-source and available under the MIT License.

---

### ⭐ If you found this project useful, please give it a star on GitHub!
