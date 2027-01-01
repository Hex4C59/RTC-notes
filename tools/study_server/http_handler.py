"""HTTP server and request routing for the local RTC study web app."""
from __future__ import annotations

import json
import mimetypes
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from .catalog import build_interactive_catalog, document_payload, get_catalog_snapshot, refresh_catalog
from .config import (
    ALLOWED_IMAGE_SUFFIXES,
    ASSETS_DIR,
    CODE_DIR,
    DEMO_DIR,
    HOST,
    LESSONS_DIR,
    PORT,
    ROOT,
    RTC_DEMO_DIR,
    TEACHING_CARDS_DIR,
    WEB_DIST,
)
from .progress import parse_local_progress


def _resolve_within(base: Path, rel: str) -> Path | None:
    try:
        base_resolved = base.resolve()
        target = (base_resolved / rel).resolve()
        target.relative_to(base_resolved)
    except (ValueError, OSError):
        return None
    return target


class Handler(BaseHTTPRequestHandler):
    server_version = "RTCStudy/2.0"

    def log_message(self, fmt: str, *args) -> None:
        sys.stderr.write("[study] " + (fmt % args) + "\n")

    def send_bytes(self, data: bytes, content_type: str, status: int = 200) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def send_json(self, payload, status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_bytes(body, "application/json; charset=utf-8", status)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = unquote(parsed.path)

        if path == "/api/catalog":
            catalog, _ = get_catalog_snapshot()
            self.send_json(catalog)
            return

        if path == "/api/refresh":
            catalog = refresh_catalog()
            self.send_json({"ok": True, "count": len(catalog["documents"])})
            return

        if path == "/api/document":
            query = parse_qs(parsed.query)
            payload = document_payload(query.get("path", [""])[0])
            if payload is None:
                self.send_json({"error": "document not found"}, 404)
            else:
                self.send_json(payload)
            return

        if path == "/api/progress":
            self.send_json(parse_local_progress())
            return

        if path == "/api/interactive":
            self.send_json(build_interactive_catalog())
            return

        if path == "/api/code":
            query = parse_qs(parsed.query)
            pid = query.get("id", [""])[0]
            if not pid.isdigit() or not CODE_DIR.exists():
                self.send_json({"error": "code not found"}, 404)
                return
            code_file = _resolve_within(CODE_DIR, f"{pid}.cpp")
            if code_file and code_file.is_file():
                self.send_json({
                    "code": code_file.read_text(encoding="utf-8", errors="replace"),
                    "path": str(code_file),
                })
            else:
                self.send_json({"error": "code not found"}, 404)
            return

        if path == "/asset":
            query = parse_qs(parsed.query)
            rel = query.get("path", [""])[0].replace("\\", "/")
            suffix = Path(rel).suffix.lower()
            target = _resolve_within(ROOT, rel)
            if target is None:
                self.send_bytes(b"forbidden", "text/plain; charset=utf-8", 403)
                return
            if suffix in ALLOWED_IMAGE_SUFFIXES and target.is_file():
                ctype = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
                self.send_bytes(target.read_bytes(), ctype)
            else:
                self.send_bytes(b"not found", "text/plain; charset=utf-8", 404)
            return

        if path.startswith("/lessons/algo-demos/"):
            fname = path.removeprefix("/lessons/algo-demos/")
            if re.fullmatch(r"[A-Za-z0-9_-]+\.html", fname):
                target = _resolve_within(DEMO_DIR, fname)
                if target and target.is_file():
                    self.send_bytes(target.read_bytes(), "text/html; charset=utf-8")
                    return
            self.send_bytes(b"not found", "text/plain; charset=utf-8", 404)
            return

        if path.startswith("/lessons/rtc-demos/"):
            fname = path.removeprefix("/lessons/rtc-demos/")
            if re.fullmatch(r"[A-Za-z0-9_-]+\.html", fname):
                target = _resolve_within(RTC_DEMO_DIR, fname)
                if target and target.is_file():
                    self.send_bytes(target.read_bytes(), "text/html; charset=utf-8")
                    return
            self.send_bytes(b"not found", "text/plain; charset=utf-8", 404)
            return

        if path.startswith("/lessons/"):
            fname = path.removeprefix("/lessons/")
            if re.fullmatch(r"[A-Za-z0-9_-]+\.html", fname):
                target = _resolve_within(LESSONS_DIR, fname)
                if target and target.is_file():
                    self.send_bytes(target.read_bytes(), "text/html; charset=utf-8")
                    return
            self.send_bytes(b"not found", "text/plain; charset=utf-8", 404)
            return

        if path.startswith("/teaching-cards/"):
            fname = path.removeprefix("/teaching-cards/")
            if re.fullmatch(r"[A-Za-z0-9_-]+\.html", fname):
                target = _resolve_within(TEACHING_CARDS_DIR, fname)
                if target and target.is_file():
                    self.send_bytes(target.read_bytes(), "text/html; charset=utf-8")
                    return
            self.send_bytes(b"not found", "text/plain; charset=utf-8", 404)
            return

        if path in ("/", "/index.html"):
            index = WEB_DIST / "index.html"
            if not index.is_file():
                self.send_bytes(
                    "前端产物缺失，请先在 tools/study-web-src 运行 npm run build。".encode("utf-8"),
                    "text/plain; charset=utf-8",
                    503,
                )
                return
            self.send_bytes(index.read_bytes(), "text/html; charset=utf-8")
            return

        if path.startswith("/assets/"):
            rel_asset = path.removeprefix("/assets/")
            if re.fullmatch(r"rtc-[A-Za-z0-9_-]+\.(css|js)", rel_asset):
                rtc_asset = _resolve_within(ASSETS_DIR, rel_asset)
                if rtc_asset and rtc_asset.is_file():
                    ctype = "text/css; charset=utf-8" if rtc_asset.suffix == ".css" else "text/javascript; charset=utf-8"
                    self.send_bytes(rtc_asset.read_bytes(), ctype)
                    return
            asset = _resolve_within(WEB_DIST, path.lstrip("/"))
            if asset is None:
                self.send_bytes(b"forbidden", "text/plain; charset=utf-8", 403)
                return
            if not asset.is_file():
                self.send_bytes(b"not found", "text/plain; charset=utf-8", 404)
                return
            ctype = mimetypes.guess_type(str(asset))[0] or "application/octet-stream"
            if asset.suffix == ".js":
                ctype = "text/javascript; charset=utf-8"
            elif asset.suffix == ".css":
                ctype = "text/css; charset=utf-8"
            self.send_bytes(asset.read_bytes(), ctype)
            return

        self.send_bytes(b"not found", "text/plain; charset=utf-8", 404)


class StudyHTTPServer(ThreadingHTTPServer):
    # Windows 默认开启端口复用会让新旧实例同时监听同一端口、轮流接客；关闭以便重复启动时明确报错。
    allow_reuse_address = False


def main() -> None:
    server = StudyHTTPServer((HOST, PORT), Handler)
    print(f"RTC 学习台已启动: http://{HOST}:{PORT}/")
    print(f"知识库: {ROOT}")
    print(f"练习代码目录: {CODE_DIR} ({'存在' if CODE_DIR.exists() else '未找到'})")
    print("按 Ctrl+C 停止服务")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n服务已停止")
    finally:
        server.server_close()
