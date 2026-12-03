from pathlib import Path

target = Path("pai-hospital-terminal/android/app/src/main/java/ru/paidomen/hospitalterminal/MainActivity.kt")
source = target.read_text(encoding="utf-8")
old = "background = rounded(white,24)"
new = "background = rounded(white,24f)"
if old in source:
    target.write_text(source.replace(old, new, 1), encoding="utf-8")
elif new not in source:
    raise SystemExit("Expected rounded panel radius expression was not found")
