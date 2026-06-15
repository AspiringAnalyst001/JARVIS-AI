# ⚡ JARVIS — Personal AI Assistant

A free, working AI assistant powered by Claude.

---

## 🚀 Quick Start (5 minutes)

### 1. Get your free API key
→ https://console.anthropic.com (free credits included)

### 2. Option A: Web UI (easiest, no install)
1. Open `jarvis_ui.html` in your browser
2. Paste your API key in the bottom field
3. Start talking to JARVIS!

### 3. Option B: Terminal version
```bash
# Install core dependency
pip install anthropic

# Set your API key
export ANTHROPIC_API_KEY=sk-ant-YOUR_KEY_HERE

# Run JARVIS
python jarvis.py
```

### 4. Add voice (optional)
```bash
# Mac
brew install portaudio
pip install pyttsx3 speechrecognition pyaudio

# Linux
sudo apt install portaudio19-dev python3-pyaudio
pip install pyttsx3 speechrecognition pyaudio

# Windows
pip install pyttsx3 speechrecognition pyaudio
```

### 5. Add memory (optional)
```bash
pip install chromadb
```

---

## 💬 Commands (terminal version)
| Command | Action |
|---|---|
| `voice` | Toggle voice on/off |
| `save <fact>` | Save to long-term memory |
| `quit` | Exit JARVIS |

---

## 🛠️ Built-in Tools
- ⏰ **Get time** — current date/time
- 🔍 **Web search** — DuckDuckGo (free, no key)
- 📄 **Read files** — from your filesystem
- ✏️ **Write files** — to your filesystem

---

## 💰 Cost
- Free tier: ~500–1000 messages with new account credits
- After that: ~$0.001 per message with Haiku model (very cheap)

---

## 🔧 Upgrade Ideas
- Add Whisper for better voice recognition
- Connect Gmail API for email management
- Add Home Assistant for smart home control
- Build a wake word with Porcupine
- Deploy to a Raspberry Pi for always-on assistant
"# JARVIS-AI" 
