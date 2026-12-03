from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import secrets, threading, urllib.parse
from app.paths import user_dir

class TransferService:
    """Short-lived LAN receiver; starts only after explicit user action."""
    def __init__(self, port: int = 8765):
        self.port = port
        self.token = secrets.token_urlsafe(8)
        self.server = None
        self.thread = None

    def start(self) -> str:
        owner = self
        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                parsed = urllib.parse.urlparse(self.path)
                params = urllib.parse.parse_qs(parsed.query)
                if parsed.path != "/upload" or params.get("token", [""])[0] != owner.token:
                    self.send_error(403)
                    return
                try:
                    length = int(self.headers.get("Content-Length", "0"))
                except ValueError:
                    self.send_error(400)
                    return
                if length < 1 or length > 25 * 1024 * 1024:
                    self.send_error(413)
                    return
                name = Path(self.headers.get("X-Filename", "mobile-photo.jpg")).name
                suffix = Path(name).suffix.lower()
                if suffix not in {".jpg", ".jpeg", ".png", ".webp"}:
                    self.send_error(415)
                    return
                folder = user_dir() / "mobile_imports"
                folder.mkdir(parents=True, exist_ok=True)
                safe = "".join(c for c in name if c.isalnum() or c in "._-")[:80] or "image.jpg"
                target = folder / safe
                if target.exists():
                    target = folder / f"{target.stem}_{secrets.token_hex(3)}{target.suffix}"
                target.write_bytes(self.rfile.read(length))
                self.send_response(201)
                self.send_header("Content-Length", "2")
                self.end_headers()
                self.wfile.write(b"OK")
            def log_message(self, *_args):
                pass
        self.server = ThreadingHTTPServer(("0.0.0.0", self.port), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        return self.token

    def stop(self):
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            self.server = None
