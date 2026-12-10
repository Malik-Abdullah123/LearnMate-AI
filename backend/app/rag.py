from pathlib import Path
from youtube_transcript_api import YouTubeTranscriptApi
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.messages import SystemMessage, HumanMessage
from pypdf import PdfReader
from .config import OPENAI_API_KEY, CHAT_MODEL, EMBEDDING_MODEL

# Per-chat vector stores. For a production deployment, persist indexes and use a proper user/session store.
STORES = {}

def _embedder():
    if not OPENAI_API_KEY: raise ValueError('OPENAI_API_KEY missing. Add it to backend/.env')
    return OpenAIEmbeddings(model=EMBEDDING_MODEL, api_key=OPENAI_API_KEY)

def _index(text, source, page=None, chat_id='default'):
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=180)
    docs = splitter.create_documents([text], metadatas=[{'source':source, 'page':page}])
    if not docs: return 0
    store = FAISS.from_documents(docs, _embedder())
    if chat_id in STORES:
        # Merge documents into the existing chat index.
        STORES[chat_id].add_documents(docs)
    else: STORES[chat_id] = store
    return len(docs)

def add_pdf(file_path: str, filename: str, chat_id: str):
    reader = PdfReader(file_path)
    count = 0
    for i, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ''
        if text.strip(): count += _index(text, filename, i, chat_id)
    if count == 0: raise ValueError('No extractable text found. This may be a scanned PDF; OCR is not included in this version.')
    return {'filename':filename, 'pages':len(reader.pages), 'chunks':count}

def add_youtube(video_id: str, chat_id: str):
    transcript = YouTubeTranscriptApi().fetch(video_id, languages=['en'])
    text = ' '.join(item.text for item in transcript)
    count = _index(text, f'YouTube video {video_id}', None, chat_id)
    return {'video_id':video_id, 'chunks':count}

def answer(chat_id: str, question: str, history: list):
    if chat_id not in STORES: raise ValueError('Upload a PDF or load a YouTube video into this chat first.')
    docs = STORES[chat_id].similarity_search(question, k=5)
    context = '\n\n'.join(f"Source: {d.metadata.get('source')} | Page: {d.metadata.get('page') or 'transcript'}\n{d.page_content}" for d in docs)
    llm = ChatOpenAI(model=CHAT_MODEL, temperature=0.2, api_key=OPENAI_API_KEY)
    messages = [SystemMessage(content='Answer using the supplied source context. If the context does not contain the answer, say so clearly. Cite PDF page numbers or video source when possible. Do not invent citations.'), *history[-8:], HumanMessage(content=f'Context:\n{context}\n\nQuestion: {question}')]
    result = llm.invoke(messages)
    sources = [{'source':d.metadata.get('source'), 'page':d.metadata.get('page')} for d in docs]
    return {'answer':result.content, 'sources':sources}
