import tempfile
from pathlib import Path

def test_store_roundtrip(monkeypatch):
 import exefille_ai.config as cfg
 import exefille_ai.store as store
 tmp=Path(tempfile.mkdtemp()); monkeypatch.setattr(cfg,'DATA',tmp); monkeypatch.setattr(store,'DATA',tmp)
 store.init(); cid=store.new_chat('Тест'); store.add_message(cid,'user','Привет')
 assert store.messages(cid)[0]['content']=='Привет'
 store.add_memory('Русский язык'); assert len(store.memories())==1
