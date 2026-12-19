"""Serve gen/refs on http://localhost:8777 with CORS, so a browser page can fetch the start pictures. Local only.

python gen/serve_refs.py     (from the studio folder; stop it with Ctrl+C or by ending the process)
"""
import functools, http.server, pathlib

ROOT = pathlib.Path(__file__).parent / 'refs'


class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Private-Network', 'true')
        super().end_headers()

    def log_message(self, *a):
        pass


http.server.ThreadingHTTPServer(('127.0.0.1', 8777), functools.partial(H, directory=str(ROOT))).serve_forever()
