"""Compile and run the standalone exercises in trusted Q07 notes, outside the vault."""
import argparse
from contextlib import contextmanager
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
BANK = ROOT / "10-课程" / "岗位与面试" / "面试八股文"
# One line from the public example. Each program also checks boundary cases.
CASES = {
    "01": ("cpp", "10"),
    "02": ("go", "6 7"),
    "03": ("cpp", "1"),
    "04": ("go", "1 2 0 3"),
    "05": ("cpp", "3 5 7 -1"),
    "06": ("cpp", "9 7"),
    "07": ("cpp", "2 3 8"),
    "08": ("cpp go", "8 4"),
    "09": ("cpp", "8 | 3 5 | 1 7"),
    "10": ("go", "2"),
    "11": ("cpp", "5"),
    "12": ("cpp", "20 30 40"),
    "13": ("cpp go", "4 7 closed"),
    "14": ("go", "1-8 10-13 total=10"),
    "15": ("cpp", "5 5 4"),
    "16": ("go", "true true false false true"),
    "17": ("cpp go", "B D E A C"),
}


def sources(n):
    notes = list(BANK.glob(f"07 */Q07-{n} *.md"))
    if len(notes) != 1:
        raise ValueError(f"expected one note for Q07-{n}, found {len(notes)}")
    s = notes[0].read_text(encoding="utf-8-sig")
    # Only fenced examples inside the collapsed solution. Do not evaluate any Markdown.
    blocks = re.findall(r"^> ```(cpp|go)\n((?:>.*\n)*?)^> ```$", s, re.M)
    if sorted(k for k, _ in blocks) != CASES[n][0].split():
        raise ValueError(f"missing or duplicate code for Q07-{n}")
    return {k: "\n".join(line[2:] if line.startswith("> ") else ""
                         for line in code.splitlines()) + "\n" for k, code in blocks}


@contextmanager
def executable(lang, source, opt):
    with tempfile.TemporaryDirectory(prefix="rtc-hand-") as d:
        here = Path(d)
        if here.resolve().is_relative_to(ROOT):
            raise ValueError("Use a temporary directory outside the vault")
        src = here / ("main." + lang)
        src.write_text(source, encoding="utf-8")
        exe = here / ("example.exe" if os.name == "nt" else "example")
        if lang == "cpp":
            cmd = ["g++", "-std=c++17", "-pthread", "-O1", "-Wall", "-Wextra",
                   "-Wpedantic", "-Werror"]
            if opt.sanitize:
                cmd += ["-fsanitize=address,undefined", "-fno-sanitize-recover=all",
                        "-fno-omit-frame-pointer", "-fno-pie", "-no-pie"]
        else:
            cmd = ["go", "build"] + (["-race"] if opt.race else [])
        subprocess.run(cmd + ["-o", str(exe), src.name], cwd=here, check=True,
                       timeout=180, env=dict(os.environ, GOWORK="off", GOPROXY="off",
                                              GOTOOLCHAIN="local"))
        yield exe


def run(n, lang, source, expected, opt):
    with executable(lang, source, opt) as exe:
        for trial in range(opt.repeat):
            run_result = subprocess.run([str(exe)], cwd=exe.parent, text=True, capture_output=True,
                                        timeout=15)
            if (run_result.returncode or run_result.stderr or
                    run_result.stdout.strip() != expected):
                raise RuntimeError(f"Q07-{n} {lang} run {trial + 1}: expected {expected!r}, "
                                   f"got {run_result.stdout!r}, exit {run_result.returncode}, "
                                   f"{run_result.stderr}")
        print(f"PASS Q07-{n} {lang} x{opt.repeat} {expected}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("number", nargs="?", default="all", choices=[*CASES, "all"])
    parser.add_argument("--lang", choices=["cpp", "go"])
    parser.add_argument("--file", type=Path, help="use your standalone .cpp or .go with main")
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--race", action="store_true", help="build Go programs with -race")
    parser.add_argument("--sanitize", action="store_true", help="Linux C++ ASan and UBSan")
    opt = parser.parse_args()
    if not 1 <= opt.repeat <= 1000:
        parser.error("--repeat must be 1..1000")
    if opt.file and (opt.number == "all" or opt.file.suffix not in {".cpp", ".go"}):
        parser.error("--file needs a single number and a .cpp or .go file")
    if opt.sanitize and os.name == "nt":
        parser.error("--sanitize is intended for Linux")
    count = 0
    for number in CASES if opt.number == "all" else [opt.number]:
        code = ({opt.file.suffix[1:]: opt.file.read_text(encoding="utf-8-sig")}
                if opt.file else sources(number))
        for lang, source in code.items():
            if opt.lang and opt.lang != lang:
                continue
            run(number, lang, source, CASES[number][1], opt)
            count += 1
    if not count:
        parser.error("no example matches this language and question")
    print(f"checked {count} program(s)")


if __name__ == "__main__":
    main()
