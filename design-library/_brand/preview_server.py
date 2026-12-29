"""Local preview server for the RuleProof site.

Serves the repo folder like `python -m http.server 8765`, and also saves the
skill ticks from _brand-guidelines.html to design-library/_brand/skill-picks.json
so Claude can read them. Listens on this computer only (127.0.0.1).
Run from the repo root: python design-library/_brand/preview_server.py
"""
import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PICKS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'skill-picks.json')


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def do_POST(self):
        if self.path != '/__picks':
            self.send_error(404)
            return
        n = int(self.headers.get('Content-Length') or 0)
        if n > 200_000:
            self.send_error(413)
            return
        try:
            data = json.loads(self.rfile.read(n) or b'[]')
            picks = sorted({str(x)[:100] for x in data if isinstance(x, str)})
        except ValueError:
            self.send_error(400)
            return
        with open(PICKS, 'w', encoding='utf-8') as f:
            json.dump({'count': len(picks), 'picks': picks}, f, indent=1)
        self.send_response(204)
        self.end_headers()

    def log_message(self, *a):
        pass


if __name__ == '__main__':
    ThreadingHTTPServer(('127.0.0.1', 8765), Handler).serve_forever()
