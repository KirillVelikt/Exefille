import httpx
from .config import load
class AIError(Exception): pass
async def answer(messages,context=''):
 c=load(); system=c['system_prompt']+('\\n\\nБАЗА ЗНАНИЙ:\\n'+context if context else '')
 h={'Content-Type':'application/json'}
 if c['provider']=='cloud':
  if not c['api_key']: raise AIError('Добавьте API-ключ в настройках.')
  h['Authorization']='Bearer '+c['api_key']
 url=c['base_url'].rstrip('/')
 if not url.endswith('/chat/completions'): url+='/chat/completions'
 try:
  async with httpx.AsyncClient(timeout=120) as client: r=await client.post(url,json={'model':c['model'],'messages':[{'role':'system','content':system}]+messages,'temperature':c['temperature']},headers=h); r.raise_for_status(); return r.json()['choices'][0]['message']['content']
 except httpx.ConnectError as e: raise AIError('Модель недоступна. Проверьте адрес и запустите Ollama.') from e
 except httpx.HTTPStatusError as e: raise AIError('Ошибка модели HTTP '+str(e.response.status_code)+': '+e.response.text[:300]) from e
