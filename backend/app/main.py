from pathlib import Path
from uuid import uuid4
import re
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from . import database
from .schemas import ChatRequest
from .rag import add_pdf, add_youtube, answer

app = FastAPI(title='LearnMate AI', version='1.0.0', description='Chat with YouTube videos and PDF documents')
UPLOAD_DIR = Path('data/uploads'); UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
database.init_db()

@app.get('/api/health')
def health(): return {'status':'ok'}

@app.get('/api/chats')
def chats(): return database.list_chats()

@app.post('/api/chats')
def new_chat():
    chat_id = str(uuid4()); database.create_chat(chat_id, 'New learning chat')
    return {'chat_id':chat_id}

@app.get('/api/chats/{chat_id}/messages')
def messages(chat_id:str): return database.get_messages(chat_id)

@app.post('/api/chats/{chat_id}/pdf')
async def upload_pdf(chat_id:str, file:UploadFile=File(...)):
    if not file.filename.lower().endswith('.pdf'): raise HTTPException(400,'Please upload a PDF file.')
    path = UPLOAD_DIR / f'{uuid4()}.pdf'
    try:
        content = await file.read()
        if len(content) > 20*1024*1024: raise HTTPException(413,'PDF must be 20 MB or smaller.')
        path.write_bytes(content)
        return add_pdf(str(path), file.filename, chat_id)
    except HTTPException: raise
    except Exception as e: raise HTTPException(400,str(e))
    finally: path.unlink(missing_ok=True)

@app.post('/api/chats/{chat_id}/youtube')
def youtube(chat_id:str, body:dict):
    video_id = str(body.get('video_id','')).strip()
    match = re.search(r'(?:v=|youtu\.be/|shorts/)([A-Za-z0-9_-]{11})',video_id)
    video_id = match.group(1) if match else video_id
    if not re.fullmatch(r'[A-Za-z0-9_-]{11}',video_id): raise HTTPException(400,'Enter a valid YouTube URL or 11-character video ID.')
    try: return add_youtube(video_id,chat_id)
    except Exception as e: raise HTTPException(400,str(e))

@app.post('/api/chat')
def chat(req:ChatRequest):
    try:
        history = database.get_messages(req.chat_id)
        from langchain_core.messages import HumanMessage, AIMessage
        lc_history=[]
        for m in history:
            lc_history.append(HumanMessage(content=m['content']) if m['role']=='user' else AIMessage(content=m['content']))
        database.add_message(req.chat_id,'user',req.question)
        result=answer(req.chat_id,req.question,lc_history)
        database.add_message(req.chat_id,'assistant',result['answer'])
        return result
    except Exception as e: raise HTTPException(400,str(e))

FRONTEND = Path(__file__).resolve().parents[2] / 'frontend'
app.mount('/static',StaticFiles(directory=FRONTEND),name='static')
@app.get('/')
def home(): return FileResponse(FRONTEND/'index.html')
