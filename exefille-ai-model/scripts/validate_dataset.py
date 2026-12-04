import argparse
import json
from pathlib import Path

ALLOWED_ROLES = {"system", "user", "assistant"}

def validate(path: Path) -> tuple[int, list[str]]:
    errors: list[str] = []
    count = 0
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append(f"Строка {line_no}: некорректный JSON: {exc}")
            continue
        messages = row.get("messages")
        if not isinstance(messages, list) or len(messages) < 2:
            errors.append(f"Строка {line_no}: требуется messages минимум из 2 сообщений")
            continue
        if any(not isinstance(m, dict) or m.get("role") not in ALLOWED_ROLES or not isinstance(m.get("content"), str) or not m["content"].strip() for m in messages):
            errors.append(f"Строка {line_no}: неверная роль или пустой content")
            continue
        roles = [m["role"] for m in messages]
        if "user" not in roles or "assistant" not in roles:
            errors.append(f"Строка {line_no}: нужны сообщения user и assistant")
            continue
        count += 1
    return count, errors

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Проверка датасета Exefille AI")
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    total, issues = validate(args.file)
    for issue in issues:
        print(issue)
    print(f"Проверено диалогов: {total}; ошибок: {len(issues)}")
    raise SystemExit(1 if issues else 0)
