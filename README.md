# ⠓⠑⠇⠇⠕ BrailleBook Pro (AI Text → Braille → Speech Converter)

> A modern, full-stack web application with a glassmorphism UI for converting English and Hindi text or documents (.TXT / .PDF) into Unicode Braille and Speech with live analytics.

---

## ✨ Features

- 🎨 **Modern Glassmorphism UI**: Glass cards, Aurora animated background, floating glowing blobs, dark/light themes.
- 📂 **Drag & Drop File Upload**: Supports extracting text from `.txt` and `.pdf` files.
- 📖 **Grade 1 & Bharati Braille Engine**: Full support for English Grade 1 Braille (uppercase, lowercase, digits, punctuation) and Devanagari Hindi Bharati Braille.
- 🔊 **Audio Speech Controls**: Play, Pause, Resume, Stop speech playback with rate/speed adjustment and system voice selection.
- 🌐 **Hindi + English Support**: Auto-language detection with instant English ↔ Hindi translation capabilities.
- 📊 **Real-time Statistics**: Live counters for characters, words, lines, and estimated reading time.
- 📜 **Braille Reference Chart**: Searchable interactive grid of English and Hindi Braille alphabets and numbers.
- 🌙 **Dark & Light Mode**: Seamless theme switching remembered across browser reloads.
- 🕓 **Conversion History**: Save, review, clear, and reload past conversions.
- ⬇ **Braille File Export**: Download Braille output directly as `.txt` files.

---

## 📁 Project Structure

```
BrailleBook-Pro/
│
├── app.py                  # Flask web server & REST API
├── braille.py              # English & Hindi (Bharati) Braille conversion engine
├── pdf_reader.py           # TXT & PDF text extractor
├── speech.py               # Speech synthesis module
├── translator.py           # Deep translation engine (English/Hindi)
├── history.py              # History manager storing JSON logs
├── requirements.txt        # Python dependency manifest
├── README.md               # Project documentation
│
├── uploads/                # File upload storage
├── downloads/              # Downloadable outputs
├── history/                # History JSON store
│
├── templates/
│   └── index.html          # Main single-page web app
│
└── static/
    ├── style.css           # Glassmorphism & Aurora animation stylesheet
    ├── script.js           # Core interactive client logic
    └── darkmode.js         # Theme toggle manager
```

---

## 🛠 Prerequisites & Installation

### 1. Requirements
- Python 3.8 or higher
- pip (Python package installer)

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

---

## 🚀 Running the Application

Start the Flask server:
```bash
python app.py
```

Open your browser and navigate to:
```
http://127.0.0.1:5000
```

---

## 🧪 Running Unit Tests

To run the automated braille translation test suite:
```bash
python -m unittest discover -s . -p "test_*.py"
```
