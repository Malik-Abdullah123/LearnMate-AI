<<<<<<< HEAD
# LearnMate AI — YouTube & PDF Learning Assistant

A beginner-friendly RAG application for asking questions about YouTube transcripts and PDF files. Backend: FastAPI, LangChain, OpenAI embeddings/chat model, FAISS. Chat messages are stored in SQLite.

## Requirements
- Python 3.10 or 3.11 recommended
- OpenAI API key with API billing/credits enabled
- Internet access for API calls and YouTube transcript retrieval

## Setup (Windows PowerShell)
1. Extract the ZIP and open the `LearnMate-AI` folder in VS Code.
2. Open terminal and enter backend: `cd backend`
3. Create virtual environment: `py -3.11 -m venv .venv`
4. Activate it: `.venv\\Scripts\\Activate.ps1` (if blocked, run `Set-ExecutionPolicy -Scope Process Bypass` then activate again).
5. Install dependencies: `python -m pip install --upgrade pip` then `pip install -r requirements.txt`.
6. Edit `backend/.env`; replace `your_openai_api_key_here` with your own key. Do not share or upload this file.
7. Start server from the `backend` folder: `uvicorn app.main:app --reload`.
8. Open `http://127.0.0.1:8000`. API docs: `http://127.0.0.1:8000/docs`.

## How to use
1. Click **New chat**.
2. Choose a PDF, or paste a YouTube URL and click Add.
3. Wait for the indexing confirmation.
4. Ask a question in the bottom box. Answers are grounded in retrieved chunks; source labels are shown below the answer.
5. Create another chat to keep a separate source collection.

## How it works (viva)
1. PDF extraction: PyPDF reads selectable text page by page. YouTubeTranscriptApi fetches English captions.
2. Chunking: RecursiveCharacterTextSplitter divides text into 1,000-character chunks with 180-character overlap.
3. Embeddings: text-embedding-3-small converts chunks into vectors.
4. FAISS: stores vectors and retrieves the five most similar chunks for a question.
5. RAG: retrieved text is passed as context to gpt-4o-mini, which generates an answer.
6. SQLite: stores chat titles and message history.

## Limitations / next improvements
- Scanned PDFs need OCR; this version reports when no text is extractable.
- YouTube videos need accessible English captions; transcript availability varies.
- FAISS indexes currently live in process memory and are lost when the server restarts. Persist indexes for a production version.
- No authentication or per-user access control; do not deploy publicly as-is.
- Chat titles are currently generic. Add title generation, streaming, delete/rename, and document management as future improvements.
- The included web UI is intentionally lightweight and uses plain HTML/CSS/JS; no Node build is required.
=======
# LearnMate-AI
>>>>>>> 209d609e9f3c60b5b25a1f1195d23fc7f25cc079
