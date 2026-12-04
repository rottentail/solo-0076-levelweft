from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import BoundedSemaphore
from urllib.parse import urlsplit

from .errors import InputError
from .routes import get_json, post
from .web_assets import asset
from .wire import MAX_BODY, encode_document, load_document


class StudioServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, address):
        super().__init__(address, Handler)
        self.render_slots = BoundedSemaphore(2)

    def get_request(self):
        connection, address = super().get_request()
        connection.settimeout(12)
        return connection, address


class Handler(BaseHTTPRequestHandler):
    def path_only(self):
        return urlsplit(self.path).path

    def send_body(self, status, content_type, data, extra=None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' blob:; style-src 'self'; object-src 'none'")
        for key, value in (extra or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(data)

    def send_json(self, status, payload, extra=None):
        self.send_body(status, "application/json; charset=utf-8", encode_document(payload), extra)

    def do_GET(self):
        try:
            path = self.path_only()
            entry = asset(path)
            if entry is not None:
                self.send_body(200, *entry)
                return
            payload = get_json(path)
            if payload is None:
                self.send_json(404, {"message": "找不到这个入口。"})
            else:
                self.send_json(200, payload)
        except (InputError, ValueError):
            self.send_json(404, {"message": "没有这项资源。"})

    def body(self):
        if self.headers.get_content_type() != "application/json" or self.headers.get("Transfer-Encoding"):
            raise InputError("body", "需要指定长度的 application/json。")
        length = self.headers.get("Content-Length", "")
        if not length.isascii() or not length.isdecimal() or len(length) > 6 or not 0 < int(length) <= MAX_BODY:
            raise InputError("body", "请求长度须在 1 至 32768 字节之间。")
        raw = self.rfile.read(int(length))
        if len(raw) != int(length):
            raise InputError("body", "请求未接收完整。")
        return load_document(raw)

    def do_POST(self):
        try:
            data = self.body()
            if not self.server.render_slots.acquire(blocking=False):
                self.send_json(503, {"message": "有两份图版正在处理，请稍后重试。"}, {"Retry-After": "1"})
                return
            try:
                result = post(self.path_only(), data)
            finally:
                self.server.render_slots.release()
            if result is None:
                self.send_json(404, {"message": "找不到这个入口。"})
            else:
                kind, body, headers = result
                if kind == "application/json":
                    self.send_json(200, body, headers)
                else:
                    self.send_body(200, kind, body, headers)
        except InputError as exc:
            self.send_json(422, exc.payload())
        except ValueError:
            self.send_json(400, {"message": "入口地址无效。"})
        except TimeoutError:
            self.close_connection = True


def serve(host, port):
    with StudioServer((host, port)) as server:
        print(f"等纹工作台 http://{host}:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
