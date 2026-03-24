# AAU Chatbot 🌾

An AI-powered chatbot for **Anand Agricultural University (AAU)** built using RAG (Retrieval-Augmented Generation) with Ollama LLM, semantic search, and a clean web interface.

---

## 📸 Preview

> Ask questions about AAU faculty, colleges, research stations, KVKs, programs, and more — and get accurate answers instantly.

---

## ✨ Features

- 🔍 **Semantic Search** — Finds the most relevant answer using sentence embeddings
- 🤖 **Ollama LLM Integration** — Uses llama2 locally for natural language responses
- 🎙️ **Text-to-Speech** — Click the speaker icon to hear any response read aloud
- 📚 **Rich Knowledge Base** — Faculty, colleges, KVKs, research stations, programs, contacts
- ⚡ **Smart Caching** — Embeddings cached for fast startup; auto-reloads when data changes
- 🌐 **Web Interface** — Clean, responsive chat UI built with Bootstrap

---

## 🗂️ Project Structure

```
AAU-Chatbot/
├── app_simple.py              # Main Flask application
├── university_data.json       # Primary structured data (faculty, colleges, KVKs, etc.)
├── AAU_All_Scraped_Data.json  # Web-scraped AAU content
├── train_data.jsonl           # Q&A training pairs
├── generate_training_data.py  # Script to regenerate training data
├── requirements.txt           # Python dependencies
├── templates/
│   └── index.html             # Chat UI
├── static/
│   ├── style.css              # Styling
│   └── script.js              # Frontend logic + TTS
└── fine_tuned_model/          # Fine-tuned sentence transformer model
```

---

## 🛠️ Prerequisites

### 1. Python 3.8+
Download from [python.org](https://www.python.org/downloads/)

### 2. Ollama
Download and install from [ollama.ai](https://ollama.ai)

### 3. Pull the llama2 model
```bash
ollama pull llama2
```

---

## 🚀 Steps to Run

### Step 1 — Clone the repository
```bash
git clone https://github.com/ved775/AAU-Chatbot.git
cd AAU-Chatbot
```

### Step 2 — Install Python dependencies
```bash
pip install -r requirements.txt
```

### Step 3 — Start Ollama
Make sure Ollama is running before starting the app:
```bash
ollama serve
```
> If Ollama is already running in the background, skip this step.

### Step 4 — Run the application
```bash
python app_simple.py
```

### Step 5 — Open in browser
```
http://localhost:5000
```

> **First run** will take 2–3 minutes to generate and cache embeddings. Subsequent runs start in under 10 seconds.

---

## 💬 Example Questions

| Query | Example Answer |
|-------|---------------|
| `Who is the Vice Chancellor of AAU?` | Dr. K. B. Kathiria |
| `faculty of CAIT` | Lists all 12 faculty members |
| `email of Dr. D. K. Parmar` | dkparmar@aau.in |
| `list of all KVKs of AAU` | All 3 Krishi Vigyan Kendras |
| `all research stations of AAU` | All 28 research stations |
| `official website of AAU` | https://aau.in |
| `programs offered by CAIT` | B.Tech, M.Tech, Ph.D. in Agri IT |

---

## 🔄 Updating Data

All university data is stored in `university_data.json`. To update faculty info, contacts, colleges, KVKs, or research stations:

1. Edit `university_data.json`
2. Restart the app — it **automatically detects changes** and rebuilds embeddings

```bash
python app_simple.py
```

No manual cache deletion needed.

---

## 🏗️ How It Works

```
User Query
    ↓
Sentence Embedding (fine-tuned model)
    ↓
Cosine Similarity Search (against 2000+ documents)
    ↓
Top matching context retrieved
    ↓
Ollama llama2 generates natural language answer
    ↓
Response shown with confidence score + 🔊 TTS button
```

---

## ⚙️ System Requirements

| Component | Minimum |
|-----------|---------|
| Python | 3.8+ |
| RAM | 8 GB |
| Disk | 5 GB (for llama2 model) |
| OS | Windows / Linux / macOS |

---

## 🐛 Troubleshooting

**Ollama not running**
```bash
ollama serve
```

**llama2 model not found**
```bash
ollama pull llama2
```

**Embeddings corrupted / wrong answers**
```bash
# Delete cache and restart
del embeddings.pkl      # Windows
rm embeddings.pkl       # Linux/macOS
python app_simple.py
```

**Slow first response**
> Normal — llama2 loads into memory on first query. Subsequent queries take 2–3 seconds.

---

## 📦 Dependencies

| Package | Purpose |
|---------|---------|
| `flask` | Web server |
| `sentence-transformers` | Semantic embeddings |
| `torch` | ML backend |
| `numpy` | Vector math |
| `requests` | Ollama API calls |

---

## 👨‍💻 Built With

- [Flask](https://flask.palletsprojects.com/) — Python web framework
- [Sentence Transformers](https://www.sbert.net/) — Semantic search
- [Ollama](https://ollama.ai/) — Local LLM inference
- [Bootstrap 5](https://getbootstrap.com/) — UI framework
- [Web Speech API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API) — Text-to-speech

---

## 📄 License

This project is for educational purposes at Anand Agricultural University.
