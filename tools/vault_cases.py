"""Build the offline incident reader's data directly from the Obsidian lessons."""
from pathlib import Path
import json
import re

SOURCE = "10-课程/音视频与RTC/现场排障"
TARGET = "assets/rtc-case-data.js"

def plain(s):
    # Keep link text in the practice UI. The Markdown has the complete clickable paths.
    s = re.sub(r"\[\[([^|\]]*)\|([^\]]+)\]\]", r"\2", s)
    s = re.sub(r"\[\[([^\]]+)\]\]", r"\1", s)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    return s.replace("`","").replace("**","").strip()

def parse(text, path):
    text = text.split("\n## 阅读导航\n",1)[0]
    def must(pattern):
        match = re.search(pattern,text,flags=re.S|re.M)
        if not match:
            raise ValueError(f"{path}: missing {pattern}")
        return tuple(plain(t) for t in match.groups())
    number,area=must(r'^case_id: "(\d\d)"\narea: ([^\n]+)$')
    title,story,source=must(r"^# 排障 "+number+r" ([^\n]+)\n\n(.+?)\n\n\*\*证据范围\*\*　(.+?)\n\n## 第一批记录")
    logs,prompt=must(r"^```text\n(.+?)\n```\n\n(.+?)\n\n## 先选一项检查")
    change,answer=must(r"^## 换个条件独立判断\n\n(.+?)\n\n> \[!success\]- 核对新条件\n> (.+?)\n\n")
    cards=[(plain(key),plain(val)) for key,val in re.findall(
        r"^> \[!(?:question|answer|warning|example)\]- ([^\n]+)\n> ([^\n]+)$",text,re.M)]
    labels=[k for k,_ in cards]
    if (len(cards)!=10 or [s[0] for s in labels[:3]]!=list("甲乙丙") or
        labels[3:]!=["先控制影响","能确认到哪一步","怎样复现","准备怎样改","回归要留下什么","如何早点发现","给同事的通报"] or
        len(set(v for _,v in cards))!=len(cards) or
        Path(path).stem!=f"排障 {number} {title}"):
        raise ValueError(f"{path}: check incident sections, identity and evidence")
    return dict(id=number,area=area,title=title,story=story,source=source,logs=logs,
                prompt=prompt,choices=cards[:3],actions=cards[3:],change=change,
                answer=answer,path=path)

def render(root, ordered_paths):
    found = {p.relative_to(root).as_posix() for p in (root/SOURCE).glob("排障 *.md")}
    if found != set(ordered_paths) or len(found)!=len(ordered_paths) or not found:
        raise ValueError(f"incident route has missing or duplicate paths: {found ^ set(ordered_paths)}")
    rows=[parse((root/p).read_text(encoding="utf-8-sig"), p) for p in ordered_paths]
    if len({item["id"] for item in rows})!=len(rows):
        raise ValueError("duplicate incident ID")
    return ("// Generated from the incident lessons. Use tools/vault_structure.py --sync --check.\n"
            +"globalThis.RTC_CASES = "+json.dumps(rows,ensure_ascii=False,indent=1)+";\n")
