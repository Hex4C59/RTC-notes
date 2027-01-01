#!/usr/bin/env python3
"""Check the interview bank without changing generated pages."""
from pathlib import Path
from collections import Counter
import argparse, json, re

ROOT = Path(__file__).resolve().parents[1]
BANK = ROOT / "10-课程" / "岗位与面试" / "面试八股文"
CATS = {
    "01": "C++ 语言基础、面向对象与内存管理",
    "02": "C++ STL、多线程、并发与现代 C++",
    "03": "Go 语言基础、底层原理与运行时",
    "04": "Go 并发编程与服务端开发",
    "05": "操作系统与 Linux",
    "06": "计算机网络与网络编程",
    "07": "数据结构、算法与手撕代码",
    "08": "MySQL、PostgreSQL、Redis 与数据库原理",
    "09": "分布式系统、高并发与业务后台",
    "10": "音视频基础与编解码原理",
    "11": "FFmpeg、播放器与音画同步",
    "12": "直播协议与流媒体服务器",
    "13": "RTC、WebRTC、实时传输与弱网对抗",
    "14": "Android、Windows、Qt 与跨平台音视频开发",
    "15": "项目深挖、系统设计与实际业务故障排查",
}
ROUTES = [
    "C++ 流媒体服务端岗位复习路线.md",
    "音视频客户端与 RTC岗位复习路线.md",
    "Go 业务后台岗位复习路线.md",
    "桌面与移动多媒体岗位复习路线.md",
]
PRIVATE_WORDS = ("StreamRelay", "LiveMesh", "StreamPlaySDK", "LumenPlay", "remote-desktop")
def heading(text):
    return re.findall(r"^# .+$", text, re.M)
def check():
    errors = []
    pages = {}
    for cat, title in CATS.items():
        folder = BANK / f"{cat} {title}"
        index = folder / f"{cat} {title} 选题.md"
        if not index.is_file():
            errors.append(f"missing index {index}")
        for p in folder.glob("Q*.md"):
            m = re.match(r"Q(\d\d-\d\d) (.+)\.md$", p.name)
            if not m:
                continue
            qid = m.group(1)
            if not qid.startswith(cat + "-"):
                errors.append(f"wrong category {p}")
            if qid in pages:
                errors.append(f"duplicate {qid}")
            pages[qid] = p
            s = p.read_text(encoding="utf-8-sig")
            if s.count("> [!question]- 追问 ") != 3:
                errors.append(f"followups {qid}")
            if s.count("> [!answer]-") < 2:
                errors.append(f"answers {qid}")
            if "面试官通常会怎么问" not in s or "## 换个条件独立答" not in s or "## 复习位置" not in s:
                errors.append(f"sections {qid}")
            if not re.search(r"\[[^]]+\]\(https?://", s):
                errors.append(f"source {qid}")
            if any(word in s for word in PRIVATE_WORDS):
                errors.append(f"private name in public {qid}")
            if s.count("？") < 5:
                errors.append(f"too few questions {qid}")
    expected = {"01":17,"02":18,"03":16,"04":16,"05":14,"06":17,"07":17,"08":17,"09":17,"10":16,"11":16,"12":17,"13":20,"14":17,"15":18}
    for cat,n in expected.items():
        got = sum(k.startswith(cat+"-") for k in pages)
        if got != n: errors.append(f"count {cat} {got} != {n}")
    for route in ROUTES:
        p = BANK / route
        if not p.is_file(): errors.append(f"missing route {route}")
        elif p.read_text(encoding="utf-8-sig").count("第 1 天") != 1: errors.append(f"route body {route}")
    for name in ("面试前速查清单.md","模拟面试总表.md","十五类知识点覆盖与查漏表.md","面试遗漏与验证边界报告.md"):
        if not (BANK/name).is_file(): errors.append(f"missing guide {name}")
    entry = BANK / "技术面试题库.md"
    if entry.is_file():
        s = entry.read_text(encoding="utf-8-sig")
        for route in ROUTES:
            if Path(route).stem not in s: errors.append(f"entry route {route}")
    else: errors.append("missing entry")
    return {"status":"passed" if not errors else "failed",
            "categories":len(CATS),"questions":len(pages),
            "followups":sum(3 for _ in pages),"independent":len(pages),
            "counts":dict(Counter(k[:2] for k in pages)),"errors":errors}
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--json",type=Path)
    args=ap.parse_args()
    report=check()
    if args.json: args.json.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
    raise SystemExit(1 if report["errors"] else 0)
if __name__=="__main__": main()
