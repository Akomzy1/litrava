"""Serve an in-memory snapshot of only the built site, on loopback."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from mimetypes import guess_type
from urllib.parse import urlsplit

from build_site import OUTPUT, PUBLIC, build, validate


def server(folder=OUTPUT, port=4500):
    validate(folder)
    files = {"/" + name: (folder / name).read_bytes() for name in PUBLIC}

    class Preview(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def do_GET(self):
            self.send_page(body=True)

        def do_HEAD(self):
            self.send_page(body=False)

        def send_page(self, body):
            path = urlsplit(self.path).path
            if path == "/":
                path = "/index.html"
            found = path in files
            if not found:
                path = "/404.html"
            data = files[path]
            mime = guess_type(path)[0] or "application/octet-stream"
            if path.endswith(".js"):
                mime = "text/javascript"
            if mime.startswith("text/"):
                mime += "; charset=utf-8"
            self.send_response(200 if found else 404)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("X-Robots-Tag", "noindex, nofollow")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            if body:
                chunk = 64 * 1024
                for offset in range(0, len(data), chunk):
                    self.wfile.write(data[offset:offset + chunk])

    return ThreadingHTTPServer(("127.0.0.1", port), Preview)


if __name__ == "__main__":
    build()
    with server() as preview:
        print("LitravaEnergies preview at http://127.0.0.1:4500/ (Ctrl+C to stop)", flush=True)
        try:
            preview.serve_forever()
        except KeyboardInterrupt:
            pass
