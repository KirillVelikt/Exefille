from app.services.library import Library

DISCLAIMER = ("Справочная информация, не диагноз и не назначение. "
              "Проверьте первоисточник и локальный протокол.")

class ReferenceAssistant:
    def __init__(self):
        self.library = Library()

    def answer(self, question: str, specialty: str) -> str:
        hits = self.library.search(question, specialty)
        if not hits:
            return ("В локальной библиотеке точного совпадения нет. "
                    "Не буду придумывать клинический ответ без источника.\n\n"
                    + DISCLAIMER)
        parts = []
        for item in hits[:4]:
            parts.append(
                f"• {item['title']}\n{item['body']}\n"
                f"Источник: {item.get('source', 'не указан')} — {item.get('url', '')}"
            )
        return "Найденные материалы локальной библиотеки:\n\n" + "\n\n".join(parts) + "\n\n" + DISCLAIMER
