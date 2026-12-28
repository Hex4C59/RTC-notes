"""删除概念笔记中重复的模板化开场，保留每篇自己的正式说明和工程例子。"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
folders = [
    "01-基础", "02-会话与连接", "03-媒体传输", "04-编解码与媒体",
    "05-网络质量", "06-服务端", "07-客户端", "08-测试与排障",
]
pattern = re.compile(r"\n## 第一次遇到这个概念\n\n.*?(?=\n# )", re.S)

changed = []
for folder in folders:
    for path in (ROOT / folder).glob("*.md"):
        text = path.read_text(encoding="utf-8")
        candidate = pattern.search(text)
        count = 1 if candidate and "在一次 RTC 通话里，你会看到" in candidate.group(0) else 0
        new_text = pattern.sub("\n", text, count=1) if count else text
        if count:
            path.write_text(new_text, encoding="utf-8")
            changed.append(path)
print(f"删除重复开场 {len(changed)} 篇")
for path in changed:
    print("-", path.relative_to(ROOT))
