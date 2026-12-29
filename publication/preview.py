"""Serve connected copies of all three site builds on loopback, never production."""
import argparse
import functools
import json
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

SITES = ("standards", "handbook", "anki")


class Handler(SimpleHTTPRequestHandler):
    """Map only resource links. Preserve canonical metadata and release downloads."""

    def __init__(self, *args, origins, policy, **kwargs):
        self.origins = origins
        self.policy = policy
        super().__init__(*args, **kwargs)

    def localize(self, value):
        for site, origin in self.origins.items():
            value = value.replace(f"https://{site}.hypertrial.ai", origin)
        return value

    def end_headers(self):
        self.send_header("Content-Security-Policy", self.localize(self.policy))
        self.send_header("Cache-Control", "no-store")
        if urlsplit(self.path).path == "/resources-search/v1.json":
            origin = self.headers.get("Origin")
            if origin in self.origins.values():
                self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
        super().end_headers()

    def send_head(self):
        path = Path(self.translate_path(self.path))
        if not path.resolve().is_relative_to(Path(self.directory).resolve()):
            return self.send_error(403)
        if path.is_dir():
            if not urlsplit(self.path).path.endswith("/"):
                return super().send_head()
            path = path / "index.html"
        if path.suffix != ".html" or not path.is_file():
            return super().send_head()
        head, sep, body = path.read_text().partition("<body>")
        data = (head + sep + self.localize(body)).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        from io import BytesIO
        return BytesIO(data)

    def list_directory(self, path):
        self.send_error(404)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8310)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    origins = {site: f"http://127.0.0.1:{args.port+i}" for i, site in enumerate(SITES)}
    servers = []
    for i, site in enumerate(SITES):
        repo = args.root / ("anki-cards" if site == "anki" else site)
        directory = repo / "dist/site"
        if not (directory / "index.html").is_file():
            raise SystemExit(f"Missing publication build in {directory}")
        headers = json.loads((repo / "vercel.json").read_text())["headers"][0]["headers"]
        policy = next(h["value"] for h in headers if h["key"] == "Content-Security-Policy")
        handler = functools.partial(Handler, directory=str(directory), origins=origins, policy=policy)
        servers.append(ThreadingHTTPServer(("127.0.0.1", args.port+i), handler))
    for site, server in zip(SITES, servers, strict=True):
        print(site, origins[site], flush=True)
        threading.Thread(target=server.serve_forever, daemon=True).start()
    threading.Event().wait()


if __name__ == "__main__":
    main()
