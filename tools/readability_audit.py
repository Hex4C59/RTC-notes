#!/usr/bin/env python3
"""检查 RTC 教材主线是否保留零基础阅读所需的入口结构。"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


BEGINNER_REQUIRED = ["## 先读这一页", "三个新词", "完成标准"]
EASY_REQUIRED = ["只记住三件事", "自己做", "参考答案", "做完标准"]
TOPIC_REQUIRED = ["> [!example] 先看一个真实场景", "换条件"]


def check_files(root: Path) -> dict:
    errors: list[str] = []
    checked = {"beginner": 0, "easy": 0, "topic_01_16": 0, "integrated_recap": 0}

    beginner_dir = root / "10-课程" / "音视频与RTC" / "零基础课程"
    for path in sorted(beginner_dir.glob("[0-9][0-9] *.md")):
        text = path.read_text(encoding="utf-8")
        checked["beginner"] += 1
        for marker in BEGINNER_REQUIRED:
            if marker not in text:
                errors.append(f"{path.relative_to(root)} 缺少 {marker}")
        if "本课首屏约" in text:
            errors.append(f"{path.relative_to(root)} 仍使用未解释的词语“首屏”")

    easy_dir = beginner_dir / "易读版"
    for path in sorted(easy_dir.glob("易读0[1-8] *.md")):
        text = path.read_text(encoding="utf-8")
        checked["easy"] += 1
        for marker in EASY_REQUIRED:
            if marker not in text:
                errors.append(f"{path.relative_to(root)} 缺少 {marker}")

    topic_dir = root / "10-课程" / "音视频与RTC" / "专题讲义"
    for number in range(1, 17):
        paths = sorted(topic_dir.glob(f"{number:02d} *.md"))
        if len(paths) != 1:
            errors.append(f"专题 {number:02d} 文件数为 {len(paths)}")
            continue
        path = paths[0]
        text = path.read_text(encoding="utf-8")
        checked["topic_01_16"] += 1
        scenario_marker = "**现在动手。**" if number <= 7 else "> [!example] 先看一个真实场景"
        if scenario_marker not in text:
            errors.append(f"{path.relative_to(root)} 缺少场景引导 {scenario_marker}")
        if number >= 8:
            for marker in TOPIC_REQUIRED:
                if marker not in text:
                    errors.append(f"{path.relative_to(root)} 缺少 {marker}")
        if "核对理由" not in text and "参考答案与推导" not in text:
            errors.append(f"{path.relative_to(root)} 缺少答案核对区块")
        if r"\n\n" in text:
            errors.append(f"{path.relative_to(root)} 含字面 \\n\\n")

    recap = root / "10-课程" / "音视频与RTC" / "练习与总结" / "零基础整条链复述.md"
    if not recap.is_file():
        errors.append(f"缺少 {recap.relative_to(root)}")
    else:
        checked["integrated_recap"] += 1
        recap_text = recap.read_text(encoding="utf-8")
        for marker in ["## 先用一句话说完整过程", "## 第七层", "## 最后一次不看答案复述", "## 阅读导航"]:
            if marker not in recap_text:
                errors.append(f"{recap.relative_to(root)} 缺少 {marker}")

    return {"status": "passed" if not errors else "failed", "checked": checked, "errors": errors}


def main() -> int:
    parser = argparse.ArgumentParser(description="检查 RTC 教材主线的零基础入口结构")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    result = check_files(args.root.resolve())
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())

