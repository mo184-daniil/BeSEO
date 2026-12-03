"""Общее для тестов BeSEO: маленький http.server с сайтом-заготовкой и запуск скриптов.

Сервер слушает только 127.0.0.1 на свободном порту и работает в потоке. В интернет тесты не ходят.
Сайт-заготовка — папка в tests/fixtures/sites/. Маршруты: / → index.html, /about → about.html или about/index.html,
/robots.txt и другие файлы — как есть. {{BASE}} в файлах заменяется на адрес сервера (http://127.0.0.1:<порт>).
Необязательный _server.json в папке сайта:
    {"delay": {"/slow/": 3}}            — ответ по адресам с этим началом приходит через N секунд;
    {"by_host": {"example.test": "prod"}} — запрос с заголовком Host: example.test берёт файлы из подпапки prod.
"""
from __future__ import annotations

import http.server
import json
import os
import subprocess
import sys
import tempfile
import threading
import time

TESTS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TESTS)
SCRIPTS = os.path.join(ROOT, "scripts")
FIXTURES = os.path.join(TESTS, "fixtures")
SITES = os.path.join(FIXTURES, "sites")

TYPES = {".html": "text/html; charset=utf-8", ".xml": "application/xml", ".txt": "text/plain; charset=utf-8",
         ".png": "image/png"}


class _Handler(http.server.BaseHTTPRequestHandler):
    server: "_Server"

    def log_message(self, *args) -> None:  # без строк доступа в выводе тестов
        pass

    def do_HEAD(self) -> None:
        self.do_GET()

    def do_GET(self) -> None:
        srv = self.server
        with srv.lock:
            srv.active += 1
            srv.max_active = max(srv.max_active, srv.active)
            srv.hits.append(self.path)
        try:
            self._answer()
        finally:
            with srv.lock:
                srv.active -= 1

    def _answer(self) -> None:
        srv = self.server
        path = self.path.split("?", 1)[0]
        for prefix, sec in srv.config.get("delay", {}).items():
            if path.startswith(prefix):
                time.sleep(sec)
        root = srv.root
        host = (self.headers.get("Host") or "").split(":")[0].lower()
        sub = srv.config.get("by_host", {}).get(host)
        if sub:
            root = os.path.join(root, sub)
        name = path.strip("/") or "index"
        for cand in (name, f"{name}.html", os.path.join(name, "index.html")):
            full = os.path.normpath(os.path.join(root, cand))
            if full.startswith(os.path.normpath(root)) and os.path.isfile(full) \
                    and not os.path.basename(full).startswith("_"):
                break
        else:
            return self._send(404, b"<html><body>not found</body></html>", TYPES[".html"])
        with open(full, "rb") as fh:
            body = fh.read().replace(b"{{BASE}}", srv.base.encode())
        self._send(200, body, TYPES.get(os.path.splitext(full)[1], "application/octet-stream"))

    def _send(self, code: int, body: bytes, ctype: str) -> None:
        try:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)
        except OSError:  # клиент уже ушёл по таймауту — это и проверяем
            pass


class _Server(http.server.ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address) -> None:  # обрывы по таймауту — не шум в выводе
        pass


class SiteServer:
    """Сайт-заготовка на 127.0.0.1:<свободный порт>. with SiteServer("basic") as s: s.base → адрес."""

    def __init__(self, site: str):
        self.httpd = _Server(("127.0.0.1", 0), _Handler)
        self.httpd.lock = threading.Lock()
        self.httpd.base = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        self.switch(site)
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)

    def switch(self, site: str) -> None:
        """Другая заготовка на том же адресе — для сравнения двух прогонов."""
        root = os.path.join(SITES, site)
        cfg = os.path.join(root, "_server.json")
        self.httpd.root = root
        self.httpd.config = {}
        if os.path.isfile(cfg):
            with open(cfg, encoding="utf-8") as fh:
                self.httpd.config = json.load(fh)
        self.reset()

    def reset(self) -> None:
        self.httpd.active = self.httpd.max_active = 0
        self.httpd.hits = []

    @property
    def base(self) -> str:
        return self.httpd.base

    @property
    def max_active(self) -> int:
        return self.httpd.max_active

    @property
    def hits(self) -> list[str]:
        return self.httpd.hits

    def __enter__(self) -> "SiteServer":
        self.thread.start()
        return self

    def __exit__(self, *exc) -> None:
        self.httpd.shutdown()
        self.httpd.server_close()


def run(script: str, *args: str, cwd: str | None = None, timeout: float = 120) -> subprocess.CompletedProcess:
    """Запуск scripts/<script> отдельным процессом. Папка запуска по умолчанию — пустая временная:
    чужой .beseo/decisions.md из текущей папки не подхватится."""
    own_tmp = None
    if cwd is None:
        own_tmp = tempfile.TemporaryDirectory()
        cwd = own_tmp.name
    try:
        return subprocess.run([sys.executable, os.path.join(SCRIPTS, script), *args], cwd=cwd, timeout=timeout,
                              capture_output=True, text=True, encoding="utf-8", errors="replace")
    finally:
        if own_tmp is not None:
            own_tmp.cleanup()


def lines_with(out: str, *parts: str) -> list[str]:
    """Строки вывода, где есть все части."""
    return [ln for ln in out.splitlines() if all(p in ln for p in parts)]
