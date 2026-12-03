import json
from app.paths import resource_path

class Library:
    def __init__(self):
        path = resource_path("content/library.json")
        self.data = json.loads(path.read_text(encoding="utf-8"))
        self.materials = self.data.get("materials", [])

    def search(self, query: str, specialty: str | None = None):
        terms = [part.casefold() for part in query.split() if part.strip()]
        found = []
        for item in self.materials:
            allowed = item.get("specialties", [])
            if specialty and specialty not in allowed:
                continue
            haystack = " ".join([
                item.get("title", ""), item.get("category", ""),
                item.get("body", ""), " ".join(item.get("tags", []))
            ]).casefold()
            score = sum(3 if term in item.get("title", "").casefold() else 1
                        for term in terms if term in haystack)
            if score:
                found.append((score, item))
        found.sort(key=lambda pair: pair[0], reverse=True)
        return [item for _, item in found]
