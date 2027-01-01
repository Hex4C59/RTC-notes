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
    MEDIA_DEMO_DIR,
    MEDIA_DEMO_MANIFEST,
    PRIVATE_FILES,
    PRIVATE_PARTS,
    PUBLIC_ROOTS,
    ROOT,
    ROUTE_FILE,
    TEACHING_CARDS_DIR,
)


def load_demo_manifest() -> dict[str, Any]:
    try:
        data = json.loads(MEDIA_DEMO_MANIFEST.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"tracks": [], "demos": []}
    return data if isinstance(data, dict) else {"tracks": [], "demos": []}


def _build_demo_map(manifest: dict[str, Any]) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for demo in manifest.get("demos", []):
        demo_id = demo.get("id", "")
        if not demo_id:
            continue
        concept = demo.get("concept", "")
        if concept:
            mapping.setdefault(normalize(concept), demo_id)
        for rel in demo.get("related_docs", []):
            if rel:
                mapping.setdefault(normalize(rel), demo_id)
    return mapping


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
    if rel.startswith("10-课程/岗位与面试/力扣与手撕算法"):
        return "algorithm"
    if rel.startswith("11-工程实验"):
        return "experiment"
    if rel.startswith("00-知识地图"):
        return "map"
    if rel.startswith("10-课程/音视频与RTC/专题讲义"):
        return "lesson"
    if meta.get("type") == "concept" or re.match(r"0[1-9]-", rel):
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
        lesson_items = {p for p in all_items if p.startswith("10-课程/工程基础/语言语法专题/")}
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
        "title": "音视频与 RTC 工程知识库学习台",
        "documents": docs,
        "tracks": route.get("tracks", []),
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
    manifest = load_demo_manifest()
    demo_map = _build_demo_map(manifest)
    media_demo_id = demo_map.get(rel) or meta.get("demo") or None
    if media_demo_id and not (MEDIA_DEMO_DIR / f"{media_demo_id}.html").is_file():
        media_demo_id = None
    return {
        "path": rel,
        "title": title_of(rel, body),
        "meta": meta,
        "content": body,
        "previous": chain[index - 1] if index > 0 else None,
        "next": chain[index + 1] if 0 <= index < len(chain) - 1 else None,
        "demo_id": demo_id,
        "media_demo_id": media_demo_id,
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
    manifest = load_demo_manifest()
    tracks = manifest.get("tracks", [])
    track_labels = {t.get("id", ""): t.get("label", "") for t in tracks if isinstance(t, dict)}
    demos = []
    for meta in manifest.get("demos", []):
        demo_id = meta.get("id", "")
        fpath = MEDIA_DEMO_DIR / f"{demo_id}.html"
        if demo_id and fpath.is_file():
            track_id = meta.get("track", "core")
            demos.append({
                "id": demo_id,
                "track": track_id,
                "track_label": track_labels.get(track_id, track_id),
                "stage": meta.get("stage", ""),
                "title": meta.get("title", demo_id),
                "summary": meta.get("summary", ""),
                "concept": meta.get("concept", ""),
                "minutes": str(meta.get("minutes", "3")),
                "url": meta.get("url", f"/lessons/demos/{demo_id}.html"),
            })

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
        "tracks": tracks,
        "demos": demos,
        "mini_labs": mini_labs,
        "incidents": _load_incident_cases(),
        "lessons": lessons_interactive,
        "teaching_cards": teaching_cards,
    }
