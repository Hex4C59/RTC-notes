"""Configuration and path constants for the local RTC study server."""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WEB_DIR = ROOT / "tools" / "study-web"
WEB_DIST = WEB_DIR / "dist"
DEMO_DIR = ROOT / "lessons" / "algo-demos"
LESSONS_DIR = ROOT / "lessons"
MEDIA_DEMO_DIR = ROOT / "lessons" / "demos"
MEDIA_DEMO_MANIFEST = MEDIA_DEMO_DIR / "manifest.json"
TEACHING_CARDS_DIR = ROOT / "teaching-cards"
ASSETS_DIR = ROOT / "assets"
ROUTE_FILE = ROOT / "00-知识地图" / "学习路线" / "阅读路线.json"
PROGRESS_FILE = ROOT / "00-知识地图" / "学习路线" / "我的 RTC 学习进度.md"

_env_code_dir = os.environ.get("RTC_CODE_DIR", "").strip()
CODE_DIR = Path(_env_code_dir) if _env_code_dir else Path("E:/Cache/CppPractice")

HOST = os.environ.get("RTC_STUDY_HOST", "127.0.0.1")
try:
    PORT = int(os.environ.get("RTC_STUDY_PORT", "8765"))
except ValueError:
    PORT = 8765

PUBLIC_ROOTS = (
    "00-知识地图",
    "01-音视频基础",
    "02-编解码与画质",
    "03-音频处理与3A",
    "04-媒体处理与播放器",
    "05-网络与传输协议",
    "06-RTC实时通信",
    "07-直播与流媒体分发",
    "08-客户端与跨平台",
    "09-测试与排障",
    "10-课程",
    "11-工程实验",
    "12-验证记录",
)
PRIVATE_PARTS = {"learning-records", ".agents", ".git", "node_modules"}
PRIVATE_FILES = {"00-知识地图/学习路线/我的 RTC 学习进度.md"}
ALLOWED_IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".bmp"}
