import json
from app.paths import user_dir

class LocalStore:
    """Stores settings locally in JSON; no database or cloud sync."""
    def __init__(self):
        self.path = user_dir() / "profile.json"
        self.data = {"specialty": "trauma", "setup_done": False, "favorites": [], "notes": []}
        if self.path.exists():
            try:
                self.data.update(json.loads(self.path.read_text(encoding="utf-8")))
            except (OSError, ValueError):
                pass

    def save(self) -> None:
        self.path.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")
