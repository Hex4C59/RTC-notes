"""Vault indexing, frontmatter parsing, and thread-safe catalog store."""
from __future__ import annotations

import json
import re
import threading
from pathlib import Path
from typing import Any

from .config import (
    ASSETS_DIR,
    DEMO_DIR,
    LESSONS_DIR,
    PRIVATE_FILES,
    PRIVATE_PARTS,
    PUBLIC_ROOTS,
    ROOT,
    ROUTE_FILE,
    RTC_DEMO_DIR,
    TEACHING_CARDS_DIR,
)

RTC_DEMO_MAP: dict[str, str] = {
    "01-基础/实时媒体链路.md": "pipeline-overview",
    "01-基础/RTC.md": "pipeline-overview",
    "01-基础/端到端延迟.md": "pipeline-overview",
    "10-课程/零基础课程/02 声音从麦克风到扬声器.md": "pipeline-overview",
    "03-媒体传输/抖动缓冲.md": "jitter-buffer",
    "01-基础/播放截止时间.md": "jitter-buffer",
    "10-课程/零基础课程/07 接收缓冲怎样安排播放.md": "jitter-buffer",
    "03-媒体传输/NACK.md": "nack-deadline",
    "03-媒体传输/RTX.md": "nack-deadline",
    "10-课程/零基础课程/09 重传能否赶上播放截止.md": "nack-deadline",
    "03-媒体传输/丢包恢复策略.md": "fec-plc-compare",
    "03-媒体传输/FEC.md": "fec-plc-compare",
    "05-网络质量/弱网对抗.md": "fec-plc-compare",
    "10-课程/零基础课程/08 缺包时的 PLC 替代输出.md": "fec-plc-compare",
    "10-课程/零基础课程/10 Opus 带内 FEC 的条件和代价.md": "fec-plc-compare",
    "05-网络质量/Pacing.md": "pacing-and-queue",
    "05-网络质量/编码器与 BWE-Pacing 联动.md": "pacing-and-queue",
    "10-课程/零基础课程/06 发送队列怎样增长和减少.md": "pacing-and-queue",
    "02-会话与连接/ICE.md": "ice-stun-turn",
    "02-会话与连接/STUN.md": "ice-stun-turn",
    "02-会话与连接/TURN.md": "ice-stun-turn",
    "02-会话与连接/NAT 映射与过滤行为.md": "ice-stun-turn",
    "02-会话与连接/ICE 连通性检查与选路.md": "ice-stun-turn",
    "03-媒体传输/RTP.md": "rtp-reordering-wrap",
    "03-媒体传输/视频 RTP 接收与组帧状态机.md": "rtp-reordering-wrap",
    "10-课程/零基础课程/03 序列号、缺口与乱序.md": "rtp-reordering-wrap",
    "05-网络质量/GCC.md": "gcc-delay-trend",
    "05-网络质量/延迟趋势与过载检测.md": "gcc-delay-trend",
    "05-网络质量/GCC 探测与码率控制状态机.md": "gcc-delay-trend",
    "05-网络质量/拥塞控制.md": "gcc-delay-trend",
    "10-课程/零基础课程/14 从连续记录判断延迟趋势.md": "gcc-delay-trend",
    "10-课程/零基础课程/13 用发送间隔和到达间隔比较耗时.md": "gcc-delay-trend",
    "07-客户端/音视频同步.md": "av-sync",
    "04-编解码与媒体/播放器队列与主时钟.md": "av-sync",
    "01-基础/时钟与时间戳.md": "av-sync",
    "04-编解码与媒体/PTS DTS 与时间基.md": "av-sync",
    "06-服务端/SFU.md": "sfu-simulcast",
    "06-服务端/会议媒体路由与订阅.md": "sfu-simulcast",
    "06-服务端/SFU RTP 改写与反馈翻译.md": "sfu-simulcast",
    "04-编解码与媒体/Simulcast.md": "sfu-simulcast",
    "02-会话与连接/Offer Answer.md": "sdp-offer-answer",
    "02-会话与连接/SDP.md": "sdp-offer-answer",
    "02-会话与连接/WebRTC 会话生命周期.md": "sdp-offer-answer",
    "04-编解码与媒体/GOP 与参考帧.md": "h264-gop-keyframe",
    "04-编解码与媒体/H264.md": "h264-gop-keyframe",
    "04-编解码与媒体/帧内与帧间预测.md": "h264-gop-keyframe",
    "03-媒体传输/PLI 与 FIR.md": "h264-gop-keyframe",
    "03-媒体传输/H264 RTP 负载格式.md": "h264-rtp-fua",
    "03-媒体传输/UDP IP Socket 与 MTU.md": "h264-rtp-fua",
    "02-会话与连接/DTLS.md": "dtls-srtp-handshake",
    "02-会话与连接/SRTP.md": "dtls-srtp-handshake",
    "02-会话与连接/SRTP 与 SRTCP 报文保护.md": "dtls-srtp-handshake",
    "04-编解码与媒体/回声消除.md": "echo-cancel-aec",
    "04-编解码与媒体/RTC 音频预处理状态机.md": "echo-cancel-aec",
}

RTC_DEMO_META: list[dict[str, str]] = [
    {
        "id": "pipeline-overview",
        "stage": "全程总览",
        "title": "一条声音/画面的全程流水线",
        "summary": "看数据包从麦克风走到扬声器，点开任意节点看它负责什么、拆掉会出什么怪事。",
        "concept": "01-基础/实时媒体链路.md",
        "minutes": "3",
    },
    {
        "id": "ice-stun-turn",
        "stage": "建连选路",
        "title": "两个设备怎么找到彼此（ICE / STUN / TURN）",
        "summary": "切换局域网直连、家用路由器打洞、对称 NAT 走中继三种网络，看包流向和代价。",
        "concept": "02-会话与连接/ICE.md",
        "minutes": "4",
    },
    {
        "id": "pacing-and-queue",
        "stage": "发送排队",
        "title": "发送队列与 Pacing 匀速发包",
        "summary": "同屏对比“一帧大包瞬间全发”与“拆开匀速送出”，一眼看懂平均码率没超也会卡。",
        "concept": "05-网络质量/Pacing.md",
        "minutes": "4",
    },
    {
        "id": "jitter-buffer",
        "stage": "接收缓冲",
        "title": "抖动缓冲时间轴（Jitter Buffer）",
        "summary": "拖动缓冲目标滑块，看到达忽快忽慢的包如何排队、哪些错过播放线变红丢弃。",
        "concept": "03-媒体传输/抖动缓冲.md",
        "minutes": "4",
    },
    {
        "id": "nack-deadline",
        "stage": "重传赛跑",
        "title": "重传 NACK 与播放截止赛跑",
        "summary": "调节 RTT 和剩余等待时间，看重传请求和补发包能不能在播放前赶回来。",
        "concept": "03-媒体传输/NACK.md",
        "minutes": "4",
    },
    {
        "id": "fec-plc-compare",
        "stage": "丢包救法",
        "title": "丢包 3 种救法对照（NACK / 带内 FEC / PLC）",
        "summary": "同一段声音单包丢失或连丢 3 包，切换三种策略对比完整性、额外码率与延迟。",
        "concept": "03-媒体传输/丢包恢复策略.md",
        "minutes": "5",
    },
    {
        "id": "rtp-reordering-wrap",
        "stage": "序号回绕",
        "title": "RTP 序号乱序与 16 位回绕",
        "summary": "先分清乱序缺口和真丢包，再用表盘一眼看懂 65535 → 2 为什么不是旧包。",
        "concept": "03-媒体传输/RTP.md",
        "minutes": "4",
    },
    {
        "id": "gcc-delay-trend",
        "stage": "拥塞降码",
        "title": "GCC 延迟趋势与降码率",
        "summary": "手动制造排队拥堵或偶然抖动，看 GCC 怎么在丢包前提前降码率泄洪。",
        "concept": "05-网络质量/GCC.md",
        "minutes": "4",
    },
    {
        "id": "av-sync",
        "stage": "音画同步",
        "title": "音画同步与主时钟对齐",
        "summary": "拖动偏移并制造画面卡晚，看视频怎么追回音频主时钟而不折腾人耳敏感的声音。",
        "concept": "07-客户端/音视频同步.md",
        "minutes": "4",
    },
    {
        "id": "sfu-simulcast",
        "stage": "多人选层",
        "title": "SFU 多人转发与 Simulcast 选层",
        "summary": "切换三层选层、单层 720p 与 MCU 混流，直观对比主播上行、服务器 CPU 与弱网体验。",
        "concept": "06-服务端/SFU.md",
        "minutes": "4",
    },
    {
        "id": "sdp-offer-answer",
        "stage": "协商握手",
        "title": "SDP Offer / Answer 能力协商",
        "summary": "自由勾选 A 和 B 支持的编码与收发方向，看 Offer / Answer 怎么取交集。",
        "concept": "02-会话与连接/Offer Answer.md",
        "minutes": "3",
    },
    {
        "id": "h264-gop-keyframe",
        "stage": "关键帧花屏",
        "title": "I 帧 / P 帧参考链与 PLI 恢复",
        "summary": "点丢任意一帧看参考链怎么连锁花屏，再发 PLI 请求关键帧提前救回。",
        "concept": "04-编解码与媒体/GOP 与参考帧.md",
        "minutes": "3",
    },
    {
        "id": "h264-rtp-fua",
        "stage": "分片 MTU",
        "title": "H.264 视频分片（FU-A）与丢片失败",
        "summary": "拖动帧大小和单包上限看拆片过程，点丢中间一片看为什么整帧拼不出来。",
        "concept": "03-媒体传输/H264 RTP 负载格式.md",
        "minutes": "3",
    },
    {
        "id": "dtls-srtp-handshake",
        "stage": "加密保护",
        "title": "DTLS 握手与 SRTP 加密结构",
        "summary": "三步看清 SDP 指纹、DTLS 算密钥与 SRTP 包头留明文的工程原因。",
        "concept": "02-会话与连接/DTLS.md",
        "minutes": "3",
    },
    {
        "id": "echo-cancel-aec",
        "stage": "回声消除",
        "title": "AEC 回声消除实时波形对比",
        "summary": "切换正常对齐、蓝牙参考错位与关闭 AEC，直接看发给对方的声音波形。",
        "concept": "04-编解码与媒体/回声消除.md",
        "minutes": "3",
    },
]


def normalize(path: str) -> str:
    return path.replace("\\", "/").lstrip("/")


def is_public(rel: str) -> bool:
    parts = Path(rel).parts
    norm = normalize(rel)
    return (
        bool(parts)
        and parts[0] in PUBLIC_ROOTS
        and not any(p in PRIVATE_PARTS for p in parts)
        and norm not in PRIVATE_FILES
    )


def read_frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end < 0:
        return {}, text
    meta: dict[str, str] = {}
    for line in text[3:end].strip().splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip().strip("[]").strip("'\"")
    return meta, text[end + 4:].lstrip("\n")


def title_of(rel: str, body: str) -> str:
    for line in body.splitlines():
        match = re.match(r"^#\s+(.+?)\s*$", line)
        if match:
            return re.sub(r"[`*_]", "", match.group(1)).strip()
    return Path(rel).stem


def clean_inline(text: str) -> str:
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", text)
    text = re.sub(r"\[\[([^\]]+)\]\]", lambda m: Path(m.group(1).removesuffix(".md")).name, text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[!\w+\]", "", text)
    text = re.sub(r"^\s*(?:>+\s*|#+\s*)", "", text)
    text = re.sub(r"~~", "", text)
    text = text.replace("`", "")
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def snippet_of(body: str) -> str:
    teaching = re.search(r"^## 大白话解释[^\n]*\s*$([\s\S]*?)(?=^## |\Z)", body, re.MULTILINE)
    scope = teaching.group(1) if teaching else body
    in_code = False
    result: list[str] = []
    for raw in scope.splitlines():
        line = raw.strip()
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code or not line or line.startswith("#") or line.startswith("|"):
            continue
        cleaned = clean_inline(line)
        if not cleaned:
            continue
        result.append(cleaned)
        if len(" ".join(result)) >= 100:
            break
    return " ".join(result)[:120]


def classify(rel: str, meta: dict[str, str]) -> str:
    if rel.startswith("10-课程/力扣与手撕算法"):
        return "algorithm"
    if rel.startswith("11-工程实验"):
        return "experiment"
    if rel.startswith("00-知识地图"):
        return "map"
    if rel.startswith("10-课程/专题讲义"):
        return "lesson"
    if meta.get("type") == "concept" or re.match(r"0[1-8]-", rel):
        return "concept"
    return "course"


def load_route() -> dict[str, Any]:
    try:
        return json.loads(ROUTE_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def collect_documents() -> list[dict[str, str]]:
    documents: list[dict[str, str]] = []
    for root_name in PUBLIC_ROOTS:
        root = ROOT / root_name
        if not root.exists():
            continue
        for path in root.rglob("*.md"):
            rel = path.relative_to(ROOT).as_posix()
            if not is_public(rel):
                continue
            try:
                raw = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            meta, body = read_frontmatter(raw)
            documents.append({
                "path": rel,
                "title": title_of(rel, body),
                "section": Path(rel).parts[0],
                "kind": classify(rel, meta),
                "type": meta.get("type", ""),
                "status": meta.get("status", ""),
                "snippet": snippet_of(body),
            })
    return sorted(documents, key=lambda x: (x["section"], x["title"], x["path"]))


def build_catalog() -> dict[str, Any]:
    route = load_route()
    docs = collect_documents()
    by_path = {item["path"]: item for item in docs}

    def entries(paths: list[str] | None) -> list[dict[str, str]]:
        return [by_path[p] for p in paths or [] if p in by_path]

    topics = []
    for topic in route.get("topics", []):
        topics.append({
            "id": topic.get("id", ""),
            "title": topic.get("title", ""),
            "overview": topic.get("overview", ""),
            "lesson": topic.get("lesson", ""),
            "concepts": entries(topic.get("concepts", [])),
            "experiments": entries(topic.get("experiments", [])),
            "knowledge_points": topic.get("knowledge_points", 0),
        })

    language_topics = []
    for lt in route.get("language_topics", []):
        modules = [{
            "title": m.get("title", ""),
            "goal": m.get("goal", ""),
            "items": entries(m.get("items", [])),
        } for m in lt.get("modules", [])]
        all_items = {d["path"] for m in modules for d in m["items"]}
        lesson_items = {p for p in all_items if p.startswith("10-课程/语言语法专题/")}
        language_topics.append({
            "id": lt.get("id", ""),
            "lang": lt.get("lang", ""),
            "title": lt.get("title", ""),
            "subtitle": lt.get("subtitle", ""),
            "description": lt.get("description", ""),
            "tags": lt.get("tags", []),
            "overview": lt.get("overview", ""),
            "starter": lt.get("starter", ""),
            "modules": modules,
            "experiments": entries(lt.get("experiments", [])),
            "references": entries(lt.get("references", [])),
            "lesson_count": len(lesson_items),
            "note_count": len(all_items),
        })

    algorithm_cfg = route.get("algorithm_training", {})
    algorithm_docs = [item for item in docs if item["kind"] == "algorithm"]
    review_groups = []
    for group in route.get("review_library", []):
        review_groups.append({
            "id": group.get("id", ""),
            "title": group.get("title", ""),
            "description": group.get("description", ""),
            "entry": by_path.get(group.get("entry", "")),
            "items": entries(group.get("items", [])),
        })

    return {
        "title": "RTC 实时通信知识库学习台",
        "documents": docs,
        "beginner_route": entries(route.get("beginner_route", [])),
        "first_concepts": entries(route.get("first_concepts", [])),
        "concept_order": entries(route.get("concept_order", [])),
        "topics": topics,
        "language_topics": language_topics,
        "experiment_groups": [{
            "title": group.get("title", ""),
            "prerequisites": group.get("prerequisites", ""),
            "items": entries(group.get("items", [])),
        } for group in route.get("experiment_groups", [])],
        "review_library": review_groups,
        "algorithm": {
            "entry": by_path.get(algorithm_cfg.get("entry", "")),
            "official_routes": entries(algorithm_cfg.get("official_routes", [])),
            "practice_routes": entries(algorithm_cfg.get("practice_routes", [])),
            "engineering": entries(algorithm_cfg.get("engineering", [])),
            "categories": algorithm_cfg.get("categories", []),
            "documents": algorithm_docs,
        },
        "counts": {
            "all": len(docs),
            "concept": sum(x["kind"] == "concept" for x in docs),
            "lesson": sum(x["kind"] == "lesson" for x in docs),
            "experiment": sum(x["kind"] == "experiment" for x in docs),
            "algorithm": len(algorithm_docs),
        },
    }


_CATALOG_LOCK = threading.Lock()
_CATALOG: dict[str, Any] = build_catalog()
_BY_PATH: dict[str, dict[str, str]] = {item["path"]: item for item in _CATALOG["documents"]}


def get_catalog_snapshot() -> tuple[dict[str, Any], dict[str, dict[str, str]]]:
    with _CATALOG_LOCK:
        return _CATALOG, _BY_PATH


def refresh_catalog() -> dict[str, Any]:
    global _CATALOG, _BY_PATH
    new_catalog = build_catalog()
    new_by_path = {item["path"]: item for item in new_catalog["documents"]}
    with _CATALOG_LOCK:
        _CATALOG = new_catalog
        _BY_PATH = new_by_path
        return _CATALOG


def resolve_doc_path(rel: str, by_path: dict[str, dict[str, str]] | None = None) -> str:
    if by_path is None:
        _, by_path = get_catalog_snapshot()
    norm = normalize(rel).removesuffix(".md")
    if norm + ".md" in by_path:
        return norm + ".md"
    tail = "/" + norm.split("/")[-1] + ".md"
    for candidate in by_path:
        if candidate.endswith(tail):
            return candidate
    return norm + ".md"


def document_payload(rel: str) -> dict[str, Any] | None:
    rel = normalize(rel)
    catalog, by_path = get_catalog_snapshot()
    if rel not in by_path or not is_public(rel):
        return None
    raw = (ROOT / rel).read_text(encoding="utf-8")
    meta, body = read_frontmatter(raw)
    beginner = catalog.get("beginner_route", [])
    chain = beginner if rel in {x["path"] for x in beginner} else catalog.get("concept_order", [])
    paths = [x["path"] for x in chain]
    try:
        index = paths.index(rel)
    except ValueError:
        index = -1
    demo_id = None
    m_demo = re.match(r"^0*(\d+)(?:\s|$)", Path(rel).stem)
    if m_demo:
        cand = str(int(m_demo.group(1)))
        if (DEMO_DIR / f"{cand}.html").is_file():
            demo_id = cand
    rtc_demo_id = RTC_DEMO_MAP.get(rel)
    if rtc_demo_id and not (RTC_DEMO_DIR / f"{rtc_demo_id}.html").is_file():
        rtc_demo_id = None
    return {
        "path": rel,
        "title": title_of(rel, body),
        "meta": meta,
        "content": body,
        "previous": chain[index - 1] if index > 0 else None,
        "next": chain[index + 1] if 0 <= index < len(chain) - 1 else None,
        "demo_id": demo_id,
        "rtc_demo_id": rtc_demo_id,
    }


def _extract_html_title(file_path: Path) -> str:
    try:
        head = file_path.read_text(encoding="utf-8", errors="ignore")[:2000]
    except OSError:
        return file_path.stem
    m = re.search(r"<title[^>]*>(.*?)</title>", head, re.I | re.S)
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else file_path.stem


def _load_incident_cases() -> list[dict[str, str]]:
    data_file = ASSETS_DIR / "rtc-case-data.js"
    if not data_file.is_file():
        return []
    text = data_file.read_text(encoding="utf-8", errors="ignore")
    eq = text.find("[")
    if eq < 0:
        return []
    raw_json = text[eq:].rstrip().rstrip(";")
    try:
        items = json.loads(raw_json)
    except json.JSONDecodeError:
        return []
    cases: list[dict[str, str]] = []
    for item in items:
        if not isinstance(item, dict):
            continue
        cases.append({
            "id": str(item.get("id", "")),
            "area": str(item.get("area", "")),
            "title": str(item.get("title", "")),
            "story": str(item.get("story", "")),
            "path": str(item.get("path", "")),
        })
    return cases


def build_interactive_catalog() -> dict[str, Any]:
    rtc_demos = []
    for meta in RTC_DEMO_META:
        fpath = RTC_DEMO_DIR / f"{meta['id']}.html"
        if fpath.is_file():
            rtc_demos.append({**meta, "url": f"/lessons/rtc-demos/{meta['id']}.html"})

    lessons_interactive = []
    if LESSONS_DIR.is_dir():
        for f in sorted(LESSONS_DIR.glob("*.html")):
            if not re.match(r"^\d{4}-.*\.html$", f.name):
                continue
            lessons_interactive.append({
                "id": f.stem[:4],
                "file": f.name,
                "title": _extract_html_title(f),
                "url": f"/lessons/{f.name}",
            })

    teaching_cards = []
    if TEACHING_CARDS_DIR.is_dir():
        for f in sorted(TEACHING_CARDS_DIR.glob("*.html")):
            if not re.match(r"^\d{4}-.*\.html$", f.name):
                continue
            teaching_cards.append({
                "id": f.stem[:4],
                "file": f.name,
                "title": _extract_html_title(f),
                "url": f"/teaching-cards/{f.name}",
            })

    mini_labs = []
    for fname, title, desc in [
        ("first-room.html", "第一天 · 下麦后谁还能听谁", "动手点“尝试发言”和“推进阶段”，看清上下行权限为什么分开控制。"),
        ("queue-and-clock.html", "声音停了 80 毫秒，画面什么时候再动", "逐步拖动时间轴，同屏对比三种播放器队列设置的结果。"),
        ("incidents.html", "现场排障练习（20 案合集）", "看第一批脱敏日志，选要查的线索，自己下判断再揭晓修复方案。"),
    ]:
        if (LESSONS_DIR / fname).is_file():
            mini_labs.append({
                "id": fname.removesuffix(".html"),
                "file": fname,
                "title": title,
                "summary": desc,
                "url": f"/lessons/{fname}",
            })

    return {
        "rtc_demos": rtc_demos,
        "mini_labs": mini_labs,
        "incidents": _load_incident_cases(),
        "lessons": lessons_interactive,
        "teaching_cards": teaching_cards,
    }
