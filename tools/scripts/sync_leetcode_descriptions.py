#!/usr/bin/env python3
"""同步逐题练习中的力扣官方中文题面。

默认只检查并显示摘要。加 --apply 才会改写 Markdown。原有教学讲解会保留，
被放到“## 大白话解释”下面，官方题面放在它前面。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path
from typing import Iterable

import requests
from bs4 import BeautifulSoup, NavigableString, Tag

ROOT = Path(__file__).resolve().parents[2]
NOTE_DIR = ROOT / "10-课程" / "岗位与面试" / "力扣与手撕算法" / "逐题练习"
CACHE_PATH = ROOT / ".codex-recovery" / "leetcode-content-cache.json"
API = "https://leetcode.cn/graphql"
QUERY = """query questionContent($titleSlug: String!) {
  question(titleSlug: $titleSlug) {
    questionId titleSlug translatedTitle translatedContent difficulty
  }
}"""


def normalize_inline_text(value: str) -> str:
    value = value.replace("\xa0", " ")
    value = re.sub(r"[ \t\r\n]+", " ", value)
    value = re.sub(r"(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])", "", value)
    return value.strip()


def inline_markdown(node: object) -> str:
    if isinstance(node, NavigableString):
        return str(node).replace("\xa0", " ")
    if not isinstance(node, Tag):
        return ""
    name = node.name.lower()
    inner = "".join(inline_markdown(child) for child in node.children)
    if name == "code":
        return f"`{normalize_inline_text(inner)}`"
    # 力扣页面把同一句话拆成 strong/em/code 多层标签。这里去掉装饰性粗体，
    # 但保留标签文字两侧的空格，避免“目标值target”这类粘连。
    if name in {"strong", "b", "em", "i"}:
        return inner
    if name == "sup":
        return f"^{normalize_inline_text(inner)}"
    if name == "br":
        return "\n"
    if name == "a":
        label = normalize_inline_text(inner)
        href = node.get("href", "")
        return f"[{label}]({href})" if href else label
    return inner


def html_to_markdown(html: str) -> str:
    soup = BeautifulSoup(html or "", "html.parser")
    blocks: list[str] = []
    for node in soup.contents:
        if isinstance(node, NavigableString):
            value = normalize_inline_text(str(node))
            if value:
                blocks.append(value)
            continue
        if not isinstance(node, Tag):
            continue
        name = node.name.lower()
        if name == "p":
            value = normalize_inline_text(inline_markdown(node))
            if value:
                blocks.append(value)
        elif name == "pre":
            value = node.get_text("\n").replace("\xa0", " ")
            value = "\n".join(line.strip() for line in value.splitlines() if line.strip())
            if value:
                blocks.append(f"```text\n{value}\n```")
        elif name in {"ul", "ol"}:
            items: list[str] = []
            for li in node.find_all("li", recursive=False):
                value = normalize_inline_text(inline_markdown(li))
                if value:
                    items.append(("- " if name == "ul" else "1. ") + value)
            if items:
                blocks.append("\n".join(items))
        elif name in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            value = normalize_inline_text(inline_markdown(node))
            if value:
                blocks.append(f"{'#' * int(name[1:])} {value}")
        else:
            value = normalize_inline_text(inline_markdown(node))
            if value:
                blocks.append(value)
    markdown = "\n\n".join(blocks).strip()
    # 题面中的二维数组会出现 [[...]]。Obsidian 会把它误认成双向链接，
    # 仅在代码块外转义方括号，浏览器仍会显示原来的数组。
    escaped: list[str] = []
    in_code = False
    for line in markdown.splitlines():
        if line.startswith("```"):
            in_code = not in_code
        if not in_code:
            line = line.replace("[[", r"\[\[")
        escaped.append(line)
    markdown = "\n".join(escaped)
    markdown = re.sub(r"\[([^\]]+)\]\(/faq/[^)]*\)", r"\1", markdown)
    return markdown


def read_cache() -> dict[str, dict]:
    if not CACHE_PATH.exists():
        return {}
    try:
        return json.loads(CACHE_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}


def write_cache(cache: dict[str, dict]) -> None:
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    CACHE_PATH.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")


def query_question(slug: str, cache: dict[str, dict]) -> dict | None:
    if slug in cache:
        return cache[slug]
    response = requests.post(API, json={"query": QUERY, "variables": {"titleSlug": slug}}, timeout=30)
    response.raise_for_status()
    question = ((response.json().get("data") or {}).get("question"))
    if not question or not question.get("translatedContent"):
        return None
    cache[slug] = question
    time.sleep(0.08)
    return question


def official_slug(text: str) -> str | None:
    match = re.search(r"https?://leetcode\.cn/problems/([^/?#)]+)", text)
    return match.group(1) if match else None


def rewrite_note(text: str, official: str) -> str:
    if "## 题目描述（力扣原题）" in text:
        start = text.find("## 题目描述（力扣原题）")
        end = text.find("\n## 大白话解释", start)
        if start >= 0 and end >= 0:
            replacement = (
                "## 题目描述（力扣原题）\n\n"
                "以下内容按力扣官方题面整理，示例、限制条件和进阶要求以原题为准。\n\n"
                f"{official.strip()}\n"
            )
            return text[:start] + replacement + text[end:]
        return text
    if "## 题目描述" in text:
        return text
    marker = "## 先读问题"
    next_marker = "\n## 独立思考"
    start = text.find(marker)
    if start < 0:
        return text
    body_start = start + len(marker)
    end = text.find(next_marker, body_start)
    if end < 0:
        return text
    teaching = text[body_start:end].strip()
    replacement = (
        "## 题目描述（力扣原题）\n\n"
        "以下内容按力扣官方题面整理，示例、限制条件和进阶要求以原题为准。\n\n"
        f"{official.strip()}\n\n"
        "## 大白话解释\n\n"
        f"{teaching}\n"
    )
    return text[:start] + replacement + text[end:]


def iter_notes(refresh: bool = False) -> Iterable[tuple[Path, str, str]]:
    for path in sorted(NOTE_DIR.glob("*.md")):
        # 剑指 Offer 的旧题 slug 在力扣迁移到 LCR 后被复用，
        # 例如 ti-huan-kong-ge-lcof 现在指向“路径加密”。这些文件单独核对，
        # 不让批量同步把旧题面换成新题面。
        if path.name.startswith("OF"):
            continue
        text = path.read_text(encoding="utf-8")
        slug = official_slug(text)
        if slug and (refresh or "## 题目描述" not in text):
            yield path, text, slug


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="写回 Markdown")
    parser.add_argument("--limit", type=int, default=0, help="只处理前 N 篇，用于预览")
    parser.add_argument("--refresh", action="store_true", help="刷新已经插入的标准力扣题面")
    args = parser.parse_args()
    cache = read_cache()
    candidates = list(iter_notes(args.refresh))
    if args.limit:
        candidates = candidates[: args.limit]
    changed = 0
    failed: list[tuple[str, str]] = []
    for index, (path, text, slug) in enumerate(candidates, 1):
        try:
            question = query_question(slug, cache)
            if not question:
                failed.append((path.name, slug))
                continue
            official = html_to_markdown(question["translatedContent"])
            if not official:
                failed.append((path.name, slug))
                continue
            new_text = rewrite_note(text, official)
            if new_text == text:
                continue
            changed += 1
            print(f"[{index}/{len(candidates)}] {path.name} <- {question.get('questionId')} {question.get('translatedTitle')}")
            if args.apply:
                path.write_text(new_text, encoding="utf-8")
        except Exception as exc:
            failed.append((path.name, f"{slug}: {exc}"))
            print(f"ERROR {path.name}: {exc}", file=sys.stderr)
    write_cache(cache)
    print(f"候选 {len(candidates)} 篇，准备更新 {changed} 篇，失败 {len(failed)} 篇，模式={'写回' if args.apply else '预览'}")
    if failed:
        print("失败列表：")
        for item in failed:
            print("-", item[0], item[1])
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
