from pathlib import Path
import sys

def resource_path(relative: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[1]))
    return base / relative

def user_dir() -> Path:
    path = Path.home() / "AppData" / "Local" / "TRAUMA_PRO"
    path.mkdir(parents=True, exist_ok=True)
    return path
