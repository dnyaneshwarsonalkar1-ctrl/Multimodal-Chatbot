# NOVA AI — Premium ChatGPT-Style Multimodal AI Assistant

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-19-61DAFB.svg)](https://react.dev/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-1.4%2B-F7931E.svg)](https://scikit-learn.org/)
[![Google Gen AI](https://img.shields.io/badge/Google_Gen_AI-Gemini_2.5_Flash-4285F4.svg)](https://ai.google.dev/)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o-412991.svg)](https://openai.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**NOVA AI** is a complete, production-ready, ChatGPT-style multimodal AI assistant. It provides dual AI provider intelligence (**Google Gemini** & **OpenAI**), real-time token streaming via Server-Sent Events (SSE), multi-image and audio perception, universal document parsing (PDF, DOCX, PPTX, XLSX, CSV, Code), live web search grounding with clickable source citations, and multilingual support across 17+ languages.

---

## 🌟 Key Capabilities

1. **Dual-Provider AI Intelligence Engine**:
   - **Google Gemini API**: Native support for `gemini-2.5-flash` (fast everyday conversational model) and `gemini-2.5-pro` (deep reasoning model for complex coding, math, and science).
   - **OpenAI API**: Official integration supporting `gpt-4o`, `gpt-4o-mini`, and `o3-mini`.
   - **On-the-Fly Model Selector**: Switch models seamlessly directly from the chat composer dropdown.
   - **Transparent Failover**: If the primary engine experiences a temporary rate limit or quota block, requests fail over to the secondary configured engine with honest model attribution.
2. **Real-Time Token-by-Token Streaming**:
   - Server-Sent Events (SSE) stream responses token-by-token directly from the generative model.
   - Animated streaming cursor and a responsive "Stop Generating" control.
3. **Multimodal Vision & Audio Perception**:
   - Understands images (JPG, JPEG, PNG, WEBP) including screenshots, handwritten mathematics, charts, architectural diagrams, and botanical disease photos.
   - Supports audio recordings and uploads (MP3, WAV, M4A, OGG, WEBM) for transcription, summarization, and audio Q&A.
   - Direct clipboard image pasting (`Ctrl+V`) and drag-and-drop file upload.
4. **Universal Document & File Intelligence (RAG)**:
   - Indexes **PDF** (multi-page text), **DOCX** (Word documents), **PPTX** (PowerPoint slide-by-slide outlines), **XLSX** (Excel sheets & tabular grids), **CSV**, **JSON**, **XML**, **HTML**, and **Source Code** (`.py`, `.js`, `.ts`, `.java`, `.cpp`, `.go`, `.rs`, `.sql`, `.sh`).
   - Overlapping TF-IDF chunking and Cosine Similarity retrieval.
   - Document-grounded answers prioritize verified file contents and avoid hallucinated facts.
5. **Live Web Search Grounding**:
   - Google Search grounding retrieves current information, breaking news, and facts.
   - Displays real clickable source chips with titles and URLs beside answers.
6. **Native Multilingual & Mixed-Language Support**:
   - Understands and communicates in English, Kannada (ಕನ್ನಡ), Hindi (हिन्दी), Telugu (తెలుగు), Tamil (தமிழ்), Malayalam (മലയാളം), Marathi (मराठी), Bengali (বাংলা), Gujarati (ગુજરાતી), Punjabi (ਪੰਜਾਬੀ), Urdu (اردو), Arabic (العربية), French (Français), German (Deutsch), Spanish (Español), Japanese (日本語), Chinese (中文), and more.
   - Automatic script detection and support for Romanized mixed dialects (**Kanglish** and **Hinglish**).
7. **Complete Voice & Audio Experience**:
   - Speech-to-text voice dictation via Web Speech API.
   - Text-to-speech audio synthesis with play, pause, stop, and voice language controls.
8. **ChatGPT-Style Premium UI/UX**:
   - Collapsible sidebar with date-based session grouping (_Today_, _Previous 7 Days_, _Older_).
   - Edit user message capability and regenerate response button.
   - Multi-format conversation export (**JSON**, **TXT**, and **Print/PDF**).
   - Markdown rendering with syntax-highlighted code blocks, copy buttons, and tables.
   - Dark mode default with light mode switch.
8. **Instagram Reel Analyzer (Fake News & Deepfake Forensics)**:
   - **Instagram Icon Button**: Gradient-styled Instagram launcher in the chat toolbar and attachment menu.
   - **Dual Input Modes**: Paste Instagram Reel URLs or upload recorded/downloaded Reel videos (`.mp4`, `.mov`, `.webm`).
   - **OpenCV Keyframe & Forensic Signals**: Extracts video duration, aspect ratio, frame sharpness, and facial boundaries.
   - **Speech & On-Screen Text OCR**: Transcribes video dialogue and reads on-screen text.
   - **Fact-Checking Engine**: Cross-checks claims against government gazettes, news wires, and fact-checking bureaus (`Supported`, `Contradicted`, `Misleading`, `Unverified`).
   - **AI Media & Deepfake Detection**: Inspects facial inconsistencies, generative artifacts, and synthetic voice indicators (`Likely AI-generated`, `Possible manipulation`, `No clear AI indicators`, `Inconclusive`).
   - **Standardized 4-Section Report**: Reel Information, News Verification, AI Media Detection, Overall Assessment, with one-click **"Insert in Chat"** and **Markdown Download**.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A["User Input: Text, Voice STT, Image, Audio, or Document"] --> B{"Input Modality Dispatch"}

    B -->|"Text / Speech"| C["1. NLP Preprocessing\n(Contraction Expansion, Lemmatization)"]
    C --> D["2. Scikit-Learn Intent Classifier\n(TF-IDF + Logistic Regression, 98.68% Acc)"]
    C --> E["3. TF-IDF Knowledge Retrieval\n(Cosine Similarity on KB & Document Chunks)"]

    B -->|"Web Query"| W["4. Live Web Search Engine\n(Google Search Grounding & Source Citations)"]

    B -->|"Images (JPG, PNG, WEBP)"| F["5. Multimodal Vision Processor\n(Pillow Verification & Storage)"]
    B -->|"Audio (MP3, WAV, M4A)"| AU["6. Multimodal Audio Processor\n(Gemini Audio API / Transcription)"]
    B -->|"Docs (PDF, PPTX, XLSX, DOCX)"| G["7. Document Parser & Chunker\n(PyMuPDF, Zip/XML Parser)"]

    D & E & W & F & AU & G --> H["8. Multi-Turn Context Manager\n(SQLite Session History & Cross-turn Image/Doc Memory)"]

    H --> I{"9. Multi-Provider AI Engine"}
    I -->|"Gemini 2.5 Flash / Pro"| J["Google Gemini API\n(Official Google Gen AI SDK)"]
    I -->|"GPT-4o / GPT-4o Mini"| OA["OpenAI API Service\n(HTTPX Streaming Client)"]
    I -->|"Offline Fallback"| K["NOVA AI Cognitive Engine\n(Local Physics, Math & CS Knowledge)"]

    J & OA & K --> S["10. Server-Sent Events (SSE) Streaming\n(Real-time Token Delivery)"]
    S --> L["11. Database Persistence & Feedback (SQLite)\n(Messages, Citations, Ratings)"]
    L --> U["12. Premium ChatGPT-Style Frontend\n(Markdown, Syntax Copy, TTS, Model Switcher)"]
```

---

## 🚀 Quick Start Guide

### Prerequisites

- **Python 3.10+** (Tested on Python 3.10 to 3.14)
- **Node.js 18+** (For frontend build, pre-built bundle included)

### 1. Configure API Keys in `backend/.env`

Open `backend/.env` and configure your API keys:

```env
# Primary: Google Gemini API (Get free key at https://aistudio.google.com/apikey)
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-flash
GOOGLE_SEARCH_GROUNDING=false

# Secondary: OpenAI API (Optional, get key at https://platform.openai.com/api-keys)
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini

PORT=8000
HOST=127.0.0.1
DATABASE_URL=sqlite:///./intellibot.db
MAX_UPLOAD_SIZE_MB=20
```

### 2. Install Python Dependencies

```powershell
python -m pip install -r backend/requirements.txt
```

### 3. Launch NOVA AI

```powershell
python run_app.py
```

_(or double-click `start_nova_ai.bat`)_

Open your browser at:
👉 **[http://127.0.0.1:8000](http://127.0.0.1:8000)**

---

## 🧪 Automated System Verification

NOVA AI includes a comprehensive 12-suite automated verification test suite covering all modalities:

```powershell
python test_system.py
```

### Verified Test Suites:

1. `[Test 1]` SQLite Database Initialization & Schema Auto-Migration
2. `[Test 2]` NLP Preprocessing & Lemmatization
3. `[Test 3]` Scikit-Learn Supervised Intent Classifier (14 classes, 98.68% accuracy)
4. `[Test 4]` TF-IDF Vectorizer & Cosine Similarity Knowledge Retrieval
5. `[Test 5]` Multimodal Image Vision Attachment Pipeline
6. `[Test 6]` Audio Upload & Media Category Dispatcher (.mp3, .wav, .m4a)
7. `[Test 7]` Universal Document Parsing (PowerPoint .pptx, Excel .xlsx, CSV, Code)
8. `[Test 8]` Multi-Turn Cross-Turn Context Retention
9. `[Test 9]` Multilingual & Romanized Dialect Detection (Kannada, Hindi, Kanglish, Hinglish)
10. `[Test 10]` Multi-Provider AI Architecture (Gemini & OpenAI service initialization)
11. `[Test 11]` Real-time Streaming Generator & Model Dispatch
12. `[Test 12]` Live Web Search Engine & Grounded Source Extraction

---

## 🛠️ Frontend Development (Optional)

If modifying React frontend components in `frontend/src/`:

```powershell
cd frontend
npm install
npm run build
```

The compiled assets will be written to `frontend/dist/` and served automatically by FastAPI.

---

## 📋 Academic Viva Q&A Guide

**Q1: How does NOVA AI support multiple AI providers?**

> _Answer_: NOVA AI utilizes a decoupled provider architecture (`MultimodalService` + `OpenAIService`). The active model is chosen dynamically per request (`gemini-2.5-flash`, `gemini-2.5-pro`, `gpt-4o`, `gpt-4o-mini`). If the primary provider hits a quota or rate limit, requests fail over to the secondary engine with honest model attribution.

**Q2: How does real-time token streaming work?**

> _Answer_: FastAPI exposes a `POST /api/chat/stream` endpoint returning Server-Sent Events (`text/event-stream`). Generative streams from the Gemini SDK (`generate_content_stream`) or OpenAI SSE streams yield tokens incrementally without artificial delays.

**Q3: How are diverse document formats parsed without third-party cloud dependencies?**

> _Answer_: The `document_service.py` module uses pure-Python ZIP and XML parsers for PowerPoint (`.pptx`) and Excel (`.xlsx`), PyMuPDF for `.pdf`, standard CSV readers, and Unicode decoders for code files. Chunks are embedded and indexed via TF-IDF Vector Space Models.

---

## 📄 License

MIT License. Developed for advanced engineering demonstrations and presentations.
