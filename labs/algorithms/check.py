"""Compare a C++ or Go function against a small, independent oracle."""
import argparse
import os
import random
import shutil
import subprocess
import tempfile
from pathlib import Path

examples = {
    "window": (3, [2, 0, 5, 4, 1]), "unique": (0, [6, 6, 7, 6]),
    "lower": (20, [10, 20, 20, 40]), "rank": (0, [5, 9, 9, 2]),
    "fifo": (0, [3, 5, -1, 7, -1, -1, -1]), "top": (2, [7, 3, 9, 7]),
    "reverse": (0, [8, 3, 2]), "lru": (2, [4, 7, 4, 8]),
    "tree": (11, [4, 10, 15, 10]), "hops": (4, [0, 1, 0, 2, 1, 3, 2, 0]),
    "cost": (0, [1, 6, 2, 3, 2]),
}


def expected(name, k, a):
    n = len(a)
    if name == "window":
        return [] if k <= 0 or k > n else [max(sum(a[i:i+k]) for i in range(n-k+1))]
    if name == "unique":
        return list(dict.fromkeys(a))
    if name == "lower":
        return [sum(x < k for x in a)]
    if name == "rank":
        return sorted(range(n), key=lambda i: (-a[i], i))
    if name == "fifo":
        q, ans = [], []
        for x in a:
            if x == -1:
                ans.append(q.pop(0) if q else -1)
            else:
                q.append(x)
        return ans
    if name == "top":
        return sorted(a, reverse=True)[:max(k, 0)]
    if name == "reverse":
        return a[::-1]
    if name == "lru":
        return list(dict.fromkeys(reversed(a)))[:max(k, 0)]
    if name == "tree":
        matches = [x for x in a if x <= k]
        return [max(matches), matches.count(max(matches))] if matches else []
    if name == "hops":
        if k < 1 or n % 2 or any(x < 0 or x >= k for x in a):
            return [-1]
        # Repeatedly relax all directed edges, rather than using a BFS queue.
        dist = [0] + [k] * (k-1)
        for _ in range(k-1):
            for i in range(0, n, 2):
                x, y = a[i:i+2]
                dist[y] = min(dist[y], dist[x] + 1)
        return [-1 if dist[-1] == k else dist[-1]]
    if name == "cost":
        # Enumerate all legal paths on very small instances.
        def visit(pos):
            if pos == n-1:
                return a[pos]
            return a[pos] + min(visit(j) for j in (pos+1, pos+2) if j < n)
        return [visit(0)] if a else []
    raise ValueError(name)


def build_cases(name, seed):
    rng = random.Random(seed)
    yield examples[name]
    if name == "hops":
        yield from [(1, []), (0, []), (3, [0]), (4, [0, 4]), (3, [2, 0]),
                    (2, [0, 0, 0, 1, 0, 1]), (3, [0, 1, 1, 0])]
    else:
        yield from [(0, []), (1, []), (0, [0]), (1, [2]), (2, [0, 0, 0]),
                    (10, [1, 2, 3]), (3, [1, 3, 3, 3]), (1, [10000, 10000])]
    for _ in range(64):
        if name == "hops":
            k = rng.randint(1, 10)
            yield k, [rng.randrange(k) for _ in range(2*rng.randrange(20))]
        else:
            a = [rng.randrange(12) for _ in range(rng.randrange(12))]
            if name == "fifo":
                a = [(-1 if v < 5 else v) for v in a]
            if name == "lower":
                a.sort()
            yield rng.randrange(14), a


def compile_exercise(args, work):
    root = Path(__file__).resolve().parent / args.lang
    ext = args.lang
    chosen = args.file or root / (("start" if args.student else "solution") + "." + ext)
    shutil.copyfile(chosen, work / ("work." + ext))
    shutil.copyfile(root / ("runner." + ext), work / ("runner." + ext))
    exe = work / ("run.exe" if os.name == "nt" else "run")
    if args.lang == "go":
        cmd = ["go", "build", "-o", str(exe), "runner.go", "work.go"]
    else:
        cmd = ["g++", "-std=c++17", "-O1", "-Wall", "-Wextra"]
        if args.sanitize:
            cmd += ["-fsanitize=address,undefined", "-fno-sanitize-recover=all",
                    "-fno-omit-frame-pointer", "-fno-pie", "-no-pie"]
        cmd += ["runner.cpp", "work.cpp", "-o", str(exe)]
    subprocess.run(cmd, cwd=work, check=True, timeout=150,
                   env=dict(os.environ, GOWORK="off", GOPROXY="off"))
    return exe


def main():
    p = argparse.ArgumentParser()
    p.add_argument("lang", choices=["cpp", "go"])
    p.add_argument("kind", choices=[*examples, "all"], default="all", nargs="?")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--student", action="store_true")
    g.add_argument("--file", type=Path)
    p.add_argument("--seed", type=int, default=814)
    p.add_argument("--sanitize", action="store_true")
    args = p.parse_args()
    if args.lang == "go" and args.sanitize:
        p.error("--sanitize is for Linux C++ only")
    with tempfile.TemporaryDirectory(prefix="alg-study-") as work:
        exe = compile_exercise(args, Path(work))
        for name in (examples if args.kind == "all" else [args.kind]):
            cases = list(build_cases(name, args.seed))
            payload = "".join(f"{name} {k} {len(a)} " + " ".join(map(str, a)) + "\n"
                              for k, a in cases)
            run = subprocess.run([str(exe)], cwd=work, input=payload,
                                 capture_output=True, text=True, timeout=10)
            if run.returncode or run.stderr:
                raise SystemExit(f"{name}: exit={run.returncode} {run.stderr}")
            rows = run.stdout.splitlines()
            if len(rows) != len(cases):
                raise SystemExit(f"{name}: expected {len(cases)} lines; got {len(rows)}")
            for (k, a), line in zip(cases, rows):
                result = list(map(int, line.split()))
                want = expected(name, k, a)
                if result != [len(want), *want]:
                    raise SystemExit(f"FAIL {name}: k={k} a={a} want={want} got={result[1:]}")
            print(f"PASS {name} {len(rows)} cases seed={args.seed}")


if __name__ == "__main__":
    main()
