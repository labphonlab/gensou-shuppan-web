#!/usr/bin/env python3
"""手元での確認用。GitHub Pages と同じく /gensou-shuppan-web/ の下に配信する。
python3 tools/serve.py → http://localhost:8765/gensou-shuppan-web/"""
import functools, http.server, os
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        prefix = "/gensou-shuppan-web"
        if path.startswith(prefix):
            path = path[len(prefix):] or "/"
        return super().translate_path(path)
    def send_error(self, code, message=None, explain=None):
        if code == 404:
            body = (ROOT / "404.html").read_bytes()
            self.send_response(404); self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
            return
        super().send_error(code, message, explain)
http.server.ThreadingHTTPServer(("127.0.0.1", 8765), functools.partial(H, directory=str(ROOT))).serve_forever()
