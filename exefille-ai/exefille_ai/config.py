import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = ROOT.parent
PROMPT_FILE = REPO_ROOT / "exefille-ai-model" / "prompts" / "exefille_system_prompt_ru.md"
DATA = Path(os.getenv("EXEFILLE_AI_DATA", ROOT / "data")).resolve()

DEFAULT = {
    "provider": os.getenv("EXEFILLE_AI_PROVIDER", "ollama"),
    "base_url": os.getenv("EXEFILLE_AI_BASE_URL", "http://127.0.0.1:11434/v1"),
    "model": os.getenv("EXEFILLE_AI_MODEL", "qwen2.5:7b"),
    "vision_model": os.getenv("EXEFILLE_AI_VISION_MODEL", "qwen2.5vl:7b"),
    "api_key": os.getenv("EXEFILLE_AI_API_KEY", ""),
    "temperature": 0.4,
    "system_prompt": "",
    "remember_conversations": True,
}

def canonical_prompt() -> str:
    try:
        return PROMPT_FILE.read_text(encoding="utf-8").strip()
    except OSError:
        return ("Ты — Exefille AI, универсальный ИИ-агент-инженер. Отвечай на русском языке, "
                "если пользователь пишет по-русски. Не выдумывай выполненные действия. "
                "Перед внешними и необратимыми действиями запрашивай подтверждение. "
                "Проверяй входные данные, защищай секреты и выдавай проверяемые результаты.")

def ensure() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / "knowledge").mkdir(exist_ok=True)
    (DATA / "lessons").mkdir(exist_ok=True)

def load() -> dict:
    ensure()
    path = DATA / "config.json"
    try:
        saved = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        saved = {}
    return {**DEFAULT, **saved, "system_prompt": saved.get("system_prompt") or canonical_prompt()}

def save(values: dict) -> dict:
    current = load()
    current.update({key: value for key, value in values.items() if key in DEFAULT})
    if not current.get("system_prompt"):
        current["system_prompt"] = canonical_prompt()
    (DATA / "config.json").write_text(json.dumps(current, ensure_ascii=False, indent=2), encoding="utf-8")
    return current

def public() -> dict:
    config = load()
    fields = ("provider", "base_url", "model", "vision_model", "temperature", "remember_conversations")
    return {key: config[key] for key in fields} | {"has_api_key": bool(config["api_key"]), "system_prompt_loaded": bool(config["system_prompt"])}
