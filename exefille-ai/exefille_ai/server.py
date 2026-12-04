import io
import os
import threading
import webbrowser
from pathlib import Path
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
import uvicorn
from . import store
from .config import ROOT, load, save, public
from .engine import answer, AIError

app=FastAPI(title="Exefille AI",version="1.0.0")
WEB=ROOT/"web"
app.mount("/static",StaticFiles(directory=WEB),name="static")

class Chat(BaseModel):
    message:str=Field(min_length=1,max_length=20000)
    conversation_id:str|None=None
class Settings(BaseModel):
    provider:str
    base_url:str
    model:str
    vision_model:str="qwen2.5vl:7b"
    api_key:str|None=None
    temperature:float=Field(.4,ge=0,le=2)
    system_prompt:str=""
    remember_conversations:bool=True
class Memory(BaseModel):
    content:str=Field(min_length=1,max_length=2000)
class DesktopAnalysis(BaseModel):
    prompt:str=Field("Опиши интерфейс и объясни следующий безопасный шаг.",max_length=4000)
    image_data:str=Field(min_length=1,max_length=8_000_000)
    mime_type:str="image/png"
class Lesson(BaseModel):
    title:str=Field(min_length=1,max_length=100)
    steps:list[dict]=Field(min_length=1,max_length=200)

@app.on_event("startup")
def startup(): store.init()

@app.get("/")
def home(): return FileResponse(WEB/"index.html")
@app.get("/manifest.webmanifest")
def manifest(): return FileResponse(WEB/"manifest.webmanifest",media_type="application/manifest+json")
@app.get("/api/health")
def health(): return {"ok":True,"name":"Exefille AI","version":"1.0.0"}
@app.get("/api/config")
def get_config(): return public()
@app.put("/api/config")
def put_config(settings:Settings):
    if settings.provider not in ("ollama","cloud"): raise HTTPException(400,"Провайдер должен быть ollama или cloud")
    if not settings.base_url.startswith(("http://","https://")): raise HTTPException(400,"Укажите корректный HTTP(S) URL")
    values=settings.model_dump()
    values["api_key"]=settings.api_key or load()["api_key"]
    save(values)
    return public()
@app.get("/api/conversations")
def get_chats(): return store.chats()
@app.post("/api/chat")
async def chat(request:Chat):
    chat_id=request.conversation_id or store.new_chat(request.message[:48])
    history=store.messages(chat_id)
    store.add_message(chat_id,"user",request.message)
    context=store.context(request.message)
    if load()["remember_conversations"]:
        saved=store.memories()[:20]
        if saved: context+="\n\nПАМЯТЬ ПОЛЬЗОВАТЕЛЯ:\n"+"\n".join(item["content"] for item in saved)
    try:
        response=await answer([{"role":item["role"],"content":item["content"]} for item in history[-24:]]+
                              [{"role":"user","content":request.message}],context)
    except AIError as error: raise HTTPException(502,str(error)) from error
    store.add_message(chat_id,"assistant",response)
    return {"conversation_id":chat_id,"answer":response}
@app.get("/api/conversations/{chat_id}/messages")
def get_messages(chat_id:str): return store.messages(chat_id)
@app.get("/api/memories")
def get_memories(): return store.memories()
@app.post("/api/memories")
def post_memory(memory:Memory): return {"id":store.add_memory(memory.content),"content":memory.content}
@app.delete("/api/memories/{memory_id}")
def remove_memory(memory_id:int): store.del_memory(memory_id); return {"ok":True}
@app.get("/api/knowledge")
def get_knowledge(): return store.docs()
@app.post("/api/knowledge")
async def upload_knowledge(file:UploadFile=File(...)):
    filename=Path(file.filename or "document.txt").name
    raw=await file.read()
    if len(raw)>12*1024*1024: raise HTTPException(413,"Файл больше 12 МБ")
    try:
        if filename.lower().endswith(".pdf"):
            from pypdf import PdfReader
            content="\n".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(raw)).pages)
        elif filename.lower().endswith((".txt",".md",".csv",".json")): content=raw.decode("utf-8-sig")
        else: raise HTTPException(400,"Поддерживаются PDF, TXT, MD, CSV и JSON")
    except HTTPException: raise
    except Exception as error: raise HTTPException(400,"Не удалось прочитать файл") from error
    if not content.strip(): raise HTTPException(400,"В файле нет извлекаемого текста")
    return {"id":store.add_doc(filename,content[:500000]),"filename":filename}
@app.post("/api/desktop/analyze")
async def analyze_desktop(request:DesktopAnalysis):
    if request.mime_type not in ("image/png","image/jpeg","image/webp"): raise HTTPException(400,"Неподдерживаемый формат снимка экрана")
    try: result=await answer([{"role":"user","content":request.prompt}],image={"data":request.image_data,"mime_type":request.mime_type})
    except AIError as error: raise HTTPException(502,str(error)) from error
    return {"analysis":result}
@app.post("/api/desktop/lessons")
def create_lesson(lesson:Lesson):
    lesson_id=store.save_lesson(lesson.title,lesson.steps,"")
    return {"id":lesson_id,"title":lesson.title,"steps":len(lesson.steps)}
@app.get("/api/desktop/lessons")
def get_lessons(): return store.lessons()
@app.post("/api/desktop/lessons/{lesson_id}/analyze")
async def analyze_lesson(lesson_id:int):
    item=store.lesson(lesson_id)
    if not item: raise HTTPException(404,"Урок не найден")
    import json
    steps=json.loads(item["steps"])
    prompt=("Пользователь показал последовательность действий мышью. Преврати её в понятную инструкцию: "
            "что можно достоверно вывести, что неизвестно без скриншотов, где возможны ошибки. "
            "Не придумывай названия кнопок по одним координатам. Данные демонстрации: "+json.dumps(steps,ensure_ascii=False))
    try: result=await answer([{"role":"user","content":prompt}])
    except AIError as error: raise HTTPException(502,str(error)) from error
    store.update_lesson_analysis(lesson_id,result)
    return {"analysis":result}
@app.delete("/api/desktop/lessons/{lesson_id}")
def remove_lesson(lesson_id:int): store.delete_lesson(lesson_id); return {"ok":True}

def run():
    host=os.getenv("EXEFILLE_AI_HOST","127.0.0.1")
    port=int(os.getenv("EXEFILLE_AI_PORT","8765"))
    if os.getenv("EXEFILLE_AI_OPEN_BROWSER","1")=="1":
        threading.Timer(1.2,lambda:webbrowser.open(f"http://{host}:{port}")).start()
    uvicorn.run(app,host=host,port=port)
