import os,webbrowser,threading,io
from pathlib import Path
from fastapi import FastAPI,HTTPException,UploadFile,File
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel,Field
import uvicorn
from . import store
from .config import ROOT,load,save,public
from .engine import answer,AIError
app=FastAPI(title='Exefille AI'); WEB=ROOT/'web'; app.mount('/static',StaticFiles(directory=WEB),name='static')
class Chat(BaseModel): message:str=Field(min_length=1,max_length=20000); conversation_id:str|None=None
class Settings(BaseModel): provider:str; base_url:str; model:str; api_key:str|None=None; temperature:float=Field(.7,ge=0,le=2); system_prompt:str=''; remember_conversations:bool=True
class Memory(BaseModel): content:str=Field(min_length=1,max_length=2000)
@app.on_event('startup')
def startup(): store.init()
@app.get('/')
def home(): return FileResponse(WEB/'index.html')
@app.get('/manifest.webmanifest')
def manifest(): return FileResponse(WEB/'manifest.webmanifest',media_type='application/manifest+json')
@app.get('/api/health')
def health(): return {'ok':True,'name':'Exefille AI','version':'0.1.0'}
@app.get('/api/config')
def get_config(): return public()
@app.put('/api/config')
def put_config(x:Settings):
 if x.provider not in ('ollama','cloud') or not x.base_url.startswith(('http://','https://')): raise HTTPException(400,'Проверьте провайдера и URL')
 v=x.model_dump(); v['api_key']=v['api_key'] or load()['api_key']; save(v); return public()
@app.get('/api/conversations')
def get_chats(): return store.chats()
@app.post('/api/chat')
async def chat(x:Chat):
 cid=x.conversation_id or store.new_chat(x.message[:48]); hist=store.messages(cid); store.add_message(cid,'user',x.message)
 ctx=store.context(x.message); mem=store.memories()
 if mem and load()['remember_conversations']: ctx+='\\n'.join(m['content'] for m in mem[:20])
 try: out=await answer([{'role':m['role'],'content':m['content']} for m in hist[-24:]]+[{'role':'user','content':x.message}],ctx)
 except AIError as e: raise HTTPException(502,str(e))
 store.add_message(cid,'assistant',out); return {'conversation_id':cid,'answer':out}
@app.get('/api/conversations/{cid}/messages')
def get_messages(cid:str): return store.messages(cid)
@app.get('/api/memories')
def get_memories(): return store.memories()
@app.post('/api/memories')
def post_memory(x:Memory): return {'id':store.add_memory(x.content),'content':x.content}
@app.delete('/api/memories/{mid}')
def remove_memory(mid:int): store.del_memory(mid); return {'ok':True}
@app.get('/api/knowledge')
def get_docs(): return store.docs()
@app.post('/api/knowledge')
async def upload(file:UploadFile=File(...)):
 name=Path(file.filename or 'file.txt').name; raw=await file.read()
 if len(raw)>12*1024*1024: raise HTTPException(413,'Файл больше 12 МБ')
 try:
  if name.lower().endswith('.pdf'):
   from pypdf import PdfReader
   text='\\n'.join(p.extract_text() or '' for p in PdfReader(io.BytesIO(raw)).pages)
  elif name.lower().endswith(('.txt','.md','.csv','.json')): text=raw.decode('utf-8-sig')
  else: raise HTTPException(400,'Формат не поддерживается')
 except HTTPException: raise
 except Exception as e: raise HTTPException(400,'Не удалось прочитать файл: '+str(e))
 if not text.strip(): raise HTTPException(400,'В файле нет текста')
 return {'id':store.add_doc(name,text[:500000]),'filename':name}
def run():
 host=os.getenv('EXEFILLE_AI_HOST','127.0.0.1'); port=int(os.getenv('EXEFILLE_AI_PORT','8765'))
 if os.getenv('EXEFILLE_AI_OPEN_BROWSER','1')=='1': threading.Timer(1.2,lambda:webbrowser.open(f'http://{host}:{port}')).start()
 uvicorn.run(app,host=host,port=port)
