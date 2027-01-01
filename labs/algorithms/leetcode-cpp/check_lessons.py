"""Check article links, collapsed sections, source copies and case outputs. No algorithms."""
from pathlib import Path
import re
import sys
from urllib.parse import unquote

from check import HERE, expand


ROOT = HERE.parents[2]
BOOK = ROOT / "10-课程" / "岗位与面试" / "力扣与手撕算法"
FENCE = chr(96) * 3


def read(path):
    return path.read_text(encoding="utf-8")


def code_blocks(article):
    # Obsidian callouts put a '>' on every line, including blank lines.
    clean = re.sub(r"^> ?", "", article, flags=re.MULTILINE)
    pattern = "^" + FENCE + r"(cpp|text)\n(.*?)\n" + FENCE + "$"
    return re.findall(pattern, clean, flags=re.MULTILINE | re.DOTALL)


def check_page(key, page, errors):
    article = read(page)
    def require(ok, reason):
        if not ok:
            errors.append(f"{key} {reason} ({page.name})")

    calls = re.findall(r"^> \[!([a-z-]+)\]- (.*)$", article, re.MULTILINE)
    require(len(calls) >= 11, "missing collapsed callout")
    require([entry[0] for entry in calls[:3]] == ["hint"] * 3, "hint order")
    require(article.count("## 独立思考") == 1, "question section")
    for label in ("数据范围", "自己手算", "先备知识", "从头算一遍", "一轮一轮地看",
                  "为什么能得到答案", "耗时和占用", "变量与参数", "先写骨架",
                  "逐行核对关键动作", "错法", "写完按顺序自测", "面试开场", "追问一",
                  "追问二", "合上重写", "换个条件再试", "变式解答"):
        require(label in article, "missing " + label)
    for phrase in ("显然", "容易想到", "套模板即可", "读者自行推导", "略去实现"):
        require(phrase not in article, "check wording")
    files = {
        "submit": HERE / "submit" / (key + ".hpp"),
        "practice": HERE / "practice" / (key + ".hpp"),
        "examples": HERE / "examples" / (key + ".cpp"),
        "tests": HERE / "tests" / (key + ".cpp"),
        "expected": HERE / "expected" / (key + ".txt"),
    }
    for kind, path in files.items():
        require(path.is_file(), "missing " + str(path))
        if kind != "expected":
            require(f"/{kind}/{path.name})" in article, "missing link to " + kind)
    if not all(p.is_file() for p in files.values()):
        return
    blocks = code_blocks(article)
    solutions = [src.strip() for lang, src in blocks if lang == "cpp"]
    expected = [src.strip() for lang, src in blocks if lang == "text"]
    require(read(files["submit"]).strip() in solutions, "submission differs")
    require(expand(files["examples"]).strip() in solutions, "standalone example differs")
    require(read(files["expected"]).strip() in expected, "expected output differs")
    require("not implemented" in read(files["practice"]), "check blank exercise")
    for kind in ("examples", "tests"):
        require(f'../submit/{key}.hpp' in read(files[kind]), "wrong include in " + kind)
    if key.isnumeric() or key.startswith("LCR"):
        require("https://leetcode.cn/problems/" in article, "official question link")


def main():
    errors = []
    codes = {item.stem for item in (HERE / "tests").glob("*.cpp")}
    mapped = {}
    articles = list(BOOK.rglob("*.md"))
    for page in articles:
        source = read(page)
        for raw in re.findall(r"\]\(([^)\n]+)\)", source):
            if raw.startswith(("./", "../")):
                path = unquote(raw.split("#", 1)[0])
                if not (page.parent / path).is_file():
                    errors.append(f"missing local target {page.name} -> {raw}")
        if page.parent.name != "逐题练习":
            continue
        key = page.stem.split(" ", 1)[0].lstrip("0")
        if key in mapped:
            errors.append(f"duplicate page for {key}")
        mapped[key] = page
        check_page(key, page, errors)
    for key in sorted(codes ^ mapped.keys()):
        errors.append(f"page and test mismatch {key}")
    if not codes:
        errors.append("no exercise files found")
    for message in errors:
        print(message)
    print(f"{len(articles)} documents, {len(mapped)} problem pages, "
          f"{len(codes)} C++ tests, {len(errors)} issue(s)")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
