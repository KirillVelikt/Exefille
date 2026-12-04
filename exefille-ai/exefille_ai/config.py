import json, os
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
DATA=Path(os.getenv('EXEFILLE_AI_DATA',ROOT/'data')).resolve()
DEFAULT={'provider':'ollama','base_url':'http://127.0.0.1:11434/v1','model':'qwen2.5:7b','api_key':'','temperature':0.7,'system_prompt':'Ты — Exefille AI, полезный и точный ИИ-помощник. Отвечай на русском языке, если пользователь пишет по-русски.','remember_conversations':True}
def ensure():
 DATA.mkdir(parents=True,exist_ok=True); (DATA/'knowledge').mkdir(exist_ok=True)
def load():
 ensure(); p=DATA/'config.json'
 try: return {**DEFAULT,**json.loads(p.read_text('utf-8'))}
 except (OSError,ValueError): return DEFAULT.copy()
def save(v):
 c=load(); c.update({k:v[k] for k in DEFAULT if k in v}); (DATA/'config.json').write_text(json.dumps(c,ensure_ascii=False,indent=2),'utf-8'); return c
def public():
 c=load(); return {k:c[k] for k in ('provider','base_url','model','temperature','system_prompt','remember_conversations')} | {'has_api_key':bool(c['api_key'])}
