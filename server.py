"""Local preview for the work split and API placeholders."""

import argparse
import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from domain.workspace import GET_BY_ID, GET_ROUTES, POST_ROUTES

PRESENTATION = Path(__file__).resolve().parent / "presentation"


class Handler(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(PRESENTATION), **kwargs)

    def do_GET(self):
        path = urlsplit(self.path).path
        if not path.startswith("/api/"):
            super().do_GET()
            return
        action = path.removeprefix("/api/")
        route, slash, ident = action.partition("/")
        handler = GET_BY_ID.get(route) if slash and ident and "/" not in ident else GET_ROUTES.get(action)
        self.api_placeholder(handler)

    def do_POST(self):
        path = urlsplit(self.path).path
        handler = POST_ROUTES.get(path.removeprefix("/api/")) if path.startswith("/api/") else None
        self.api_placeholder(handler)

    def api_placeholder(self, handler):
        if handler is None:
            self.send_error(404)
            return
        body = json.dumps({"error": "Not implemented", "handler": handler}).encode()
        self.send_response(501)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    parser = argparse.ArgumentParser(description="Workblue skeleton preview")
    parser.add_argument("--port", type=int, default=18438)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
        print(f"Workblue skeleton: http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
