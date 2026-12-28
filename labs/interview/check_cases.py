"""给 Q07 的原函数换一批输入。只编译受信任的本地题页，构建目录在库外。

输入行是一个额外参数 k、数组长度、各个整数。每组结果占一行，# 表示一组的起点。
预期结果在 Python 里另算，不从样例输出推断。
"""
import argparse
import itertools
import os
from pathlib import Path
import random
import subprocess

from check_hand import CASES, executable, sources


def batches(number, count, seed):
    """返回 (k, 输入数组, 预期结果)。相同题号和种子在两种语言中复用相同数据。"""
    rng = random.Random(seed * 101 + int(number))
    for j in range(count):
        m = (0, 1, 4, 7)[j] if j < 4 else rng.randrange(25)
        k = rng.randint(-1, m + 2)
        a = [rng.randint(-8, 8) for _ in range(m)]
        if number in ("02", "03", "06", "08", "15"):
            a = list(map(abs, a))
        if j == 2:
            a = [0, 0, 0, 0]
            k = 1

        if number == "01":
            sums = [sum(a[i:i+k]) for i in range(m-k+1)] if k > 0 else []
            result = [max(sums)] if sums else []
        elif number == "02":
            result = [x for i, x in enumerate(a) if x not in a[:i]]
        elif number == "03":
            a.sort()
            k = rng.randint(-10, 10)
            result = [sum(x < k for x in a)]
        elif number == "04":
            result = sorted(range(m), key=lambda i: -a[i])
        elif number in ("05", "12"):
            # -1 表示取。其余非负值表示放入，用普通列表模拟先来先走。
            k = rng.randrange(6)
            a = [rng.choice([-1, -1, 0, 3, 5]) for _ in range(m * 4)]
            q, result = [], []
            for x in a:
                if x < 0:
                    result.append(q.pop(0) if q else -1)
                elif number == "05":
                    q.append(x)
                elif len(q) < k:
                    q.append(x)
                    result.append(1)
                else:
                    result.append(0)
        elif number == "06":
            result = sorted(a, reverse=True)[:max(0, k)]
        elif number == "07":
            result = a[::-1]
        elif number == "08":
            # 从末尾回找不同的编号，避免照抄题中的链表操作。
            result = list(dict.fromkeys(reversed(a)))[:max(0, k)]
        elif number == "09":
            # 用完全二叉树的位置编号，随机留空位。父节点为空时其后代也为空。
            a = []
            for i in range(m * 2):
                skip = i > 0 and (a[(i - 1) // 2] < 0 or rng.randrange(5) == 0)
                a.append(-1 if skip else i)
            result = []
            # 从下标计算层次，每层末尾发 -1，和按层取队列相互对照。
            for _, ids in itertools.groupby((x for x in a if x >= 0),
                                             key=lambda x: (x + 1).bit_length()):
                result.extend([*ids, -1])
        elif number == "10":
            k = rng.randrange(1, 12)
            edges = [(rng.randrange(k), rng.randrange(k)) for _ in range(m)]
            a = [x for edge in edges for x in edge]
            # 枚举路径多走一条边时能到哪些点，最短简单路径不会超过 k-1 条边。
            possible = {0}
            result = [-1]
            for steps in range(k):
                if k - 1 in possible:
                    result = [steps]
                    break
                possible = {v for u, v in edges if u in possible}
        elif number == "11":
            # 控制长度以便逐一枚举全部走法。
            a = [rng.randint(0, 10000) for _ in range(min(m, 14))]

            def brute(i):
                if i == len(a) - 1:
                    return a[i]
                return a[i] + min(brute(j) for j in (i + 1, i + 2) if j < len(a))

            result = [brute(0)] if a else []
        elif number == "13":
            k = rng.randint(1, 6)
            # 启动一个生产者和一个消费者，输出全体交付值与关闭后拒绝写的结果。
            result = [*a, 0]
        elif number == "14":
            # 时长很短，逐个标记覆盖的毫秒，再读出连续区间和并集长度。
            intervals = []
            for _ in range(m):
                start = rng.randrange(32)
                intervals.append((start, start + rng.randint(1, 10)))
            if intervals and j % 7 == 1:
                intervals[0] = rng.choice([(-1, 1), (3, 3), (5, 4)])
            a = [x for pair in intervals for x in pair]
            if any(lo < 0 or lo >= hi for lo, hi in intervals):
                result = [-1]
            else:
                marks = {ms for lo, hi in intervals for ms in range(lo, hi)}
                result = [len(marks)]
                for ms in sorted(marks):
                    if ms - 1 not in marks:
                        result.append(ms)
                    if ms + 1 not in marks:
                        result.append(ms + 1)
        elif number == "15":
            result = [max(a[i:i+k]) for i in range(m-k+1)] if k > 0 else []
        elif number == "16":
            a, result = [], []
            # 不直接模拟余额。允许先用两次，每次成功把下一个正常时刻向后推 500 ms。
            last, due = 0, 0
            for _ in range(m * 3):
                ms = max(0, last + rng.choice([-10, 0, 1, 99, 499, 500, 1000, 10000]))
                a.append(ms)
                ok = ms >= last and ms >= due - 500
                last = max(last, ms)
                if ok:
                    due = max(due, ms) + 500
                result.append(int(ok))
        elif number == "17":
            # 字母与原下标反向。用输入位置打破平局，另查调用者的输入仍未被改变。
            a = [abs(x) for x in a]
            result = [90 - i for i in sorted(range(m), key=lambda i: (a[i], i))]
        else:
            raise ValueError(number)
        yield k, a, result


# 成对读写的驱动只调用题目已有接口，不实现排序、查找或合并。
CPP = {
    "01": "if (auto x = best(a,k)) emit(*x);",
    "03": "emit(lower(a,k));",
    "05": """Queue q;
        for (int x : a) { if (x < 0) emit(q.take()); else q.put(x); }""",
    "06": "for (int x : largest(a,k)) emit(x);",
    "07": """std::vector<Node> nodes(n);
        Node* p = nullptr;
        for (int i = n-1; i >= 0; --i) {
            nodes[i] = {a[i], p};
            p = &nodes[i];
        }
        p = reverse(p);
        for (int i = n-1; i >= 0; --i) {
            if (p != &nodes[i]) return 2;
            emit(p->value);
            p = p->next;
        }
        if (p) return 2;""",
    "08": "for (int x : recent(a,k)) emit(x);",
    "09": """std::vector<Node> nodes(n);
        auto at = [&](int i) {return i<n && a[i]>=0 ? &nodes[i] : nullptr;};
        for (int i=0; i<n; ++i) nodes[i] = {a[i], at(2*i+1), at(2*i+2)};
        for (const auto& level : levels(at(0))) {
            for (int x : level) emit(x);
            emit(-1);
        }""",
    "11": "if (auto x = cost(a)) emit(*x);",
    "12": """Ring q(k);
        for (int x : a) {
            if (x < 0) emit(q.take().value_or(-1));
            else emit(q.put(x) ? 1 : 0);
        }""",
    "13": """Queue q(k);
        std::thread worker([&] {
            for (int x : a) if (!q.put(x)) std::terminate();
            q.close();
        });
        while (auto x = q.take()) emit(*x);
        worker.join();
        q.close();
        emit(q.put(99) ? 1 : 0);""",
    "15": "for (int x : peaks(a,k)) emit(x);",
    "17": """std::vector<Event> data;
        for (int i=0; i<n; ++i) data.push_back({a[i], static_cast<char>(90-i)});
        for (char x : order(data)) emit(static_cast<int>(x));
        for (int i=0; i<n; ++i)
            if (data[i].ms!=a[i] || data[i].id!=90-i) return 2;""",
}

GO = {
    "02": """for _,x := range unique(a) { emit(x) }""",
    "04": """for _,x := range rank(a) { emit(x) }""",
    "08": """for _,x := range recent(a,k) { emit(x) }""",
    "10": """var edges [][2]int
        for i:=0;i<n;i+=2 {edges=append(edges,[2]int{a[i],a[i+1]})}
        emit(hops(k,edges))""",
    "13": """q:=newQueue(k)
        var wg sync.WaitGroup
        wg.Add(1)
        go func(){
            defer wg.Done()
            for _,x:=range a {if !q.put(x) {panic("rejected")}}
            q.close()
        }()
        for {x,ok:=q.take();if !ok{break};emit(x)}
        wg.Wait()
        q.close()
        if q.put(99) {emit(1)} else {emit(0)}""",
    "14": """var intervals [][2]int
        for i:=0;i<n;i+=2 {intervals=append(intervals,[2]int{a[i],a[i+1]})}
        merged,ok:=merge(intervals)
        if !ok {emit(-1)} else {
            emit(total(merged))
            for _,p:=range merged {emit(p[0]);emit(p[1])}
        }
        for i,p:=range intervals {if p!=([2]int{a[2*i],a[2*i+1]}) {panic("changed input")}}""",
    "16": """b:=makeBucket()
        for _,ms:=range a {if b.allow(int64(ms)) {emit(1)} else {emit(0)}}""",
    "17": """var data []event
        for i,ms:=range a {data=append(data,event{ms,byte(90-i)})}
        for _,x:=range []byte(order(data)) {emit(int(x))}
        for i,v:=range data {if v.ms!=a[i] || int(v.id)!=90-i {panic("changed input")}}""",
}


def driver(n, lang, src):
    # 复用相同的函数和类型。测试替换示例 main，原始入口另用 check_hand.py 运行。
    marker = "int main()" if lang == "cpp" else "func main()"
    if src.count(marker) != 1:
        raise ValueError(f"Q07-{n} 的入口需写成 {marker}")
    base = src.partition(marker)[0]
    if lang == "cpp":
        return base + r"""
#include <iostream>
#include <vector>
int main() {
    int n,k;
    while (std::cin >> k >> n) {
        std::vector<int> a(n);
        for (auto& x:a) if (!(std::cin >> x)) return 3;
        std::cout << '#';
        auto emit = [](auto x) {std::cout << ' ' << x;};
        """ + CPP[n] + r"""
        std::cout << '\n';
    }
}
"""
    base = base.replace("package main", 'package main\nimport ("bufio"; "os")', 1)
    return base + r"""
func main() {
    in:=bufio.NewReader(os.Stdin)
    out:=bufio.NewWriter(os.Stdout)
    defer out.Flush()
    for {
        var k,n int
        if _,err:=fmt.Fscan(in,&k,&n); err!=nil{return}
        a:=make([]int,n)
        for i:=range a {if _,err:=fmt.Fscan(in,&a[i]);err!=nil{panic(err)}}
        saved:=append([]int(nil),a...)
        fmt.Fprint(out,"#")
        emit:=func(v int){fmt.Fprint(out," ",v)}
        """ + GO[n] + r"""
        for i:=range a {if saved[i]!=a[i] {panic("changed input")}}
        fmt.Fprintln(out)
    }
}
"""


def data_line(items):
    return " ".join(map(str, items))


def check(n, lang, src, opt):
    cases = list(batches(n, opt.count, opt.seed))
    payload = "".join(data_line([k, len(a), *a]) + "\n" for k, a, _ in cases)
    with executable(lang, driver(n, lang, src), opt) as exe:
        run = subprocess.run([str(exe)], input=payload, capture_output=True, text=True,
                             cwd=exe.parent, timeout=45)
        if run.returncode or run.stderr:
            raise RuntimeError(f"Q07-{n} {lang} 退出码 {run.returncode}\n{run.stderr}")
    lines = run.stdout.splitlines()
    if len(lines) != len(cases):
        raise ValueError(f"Q07-{n} {lang} 输出了 {len(lines)} 行，预期 {len(cases)} 行")
    for i, ((k, a, want), line) in enumerate(zip(cases, lines), 1):
        expected = data_line(["#", *want])
        if line != expected:
            raise ValueError(f"Q07-{n} {lang} seed={opt.seed} 第 {i} 组 k={k} 输入={a}"
                             f"\n预期 {expected}\n收到 {line}")
    print(f"PASS Q07-{n} {lang} seed={opt.seed} cases={len(cases)}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("number", nargs="?", choices=[*CASES, "all"], default="all")
    parser.add_argument("--count", type=int, default=128)
    parser.add_argument("--seed", type=int, default=71)
    parser.add_argument("--race", action="store_true")
    parser.add_argument("--sanitize", action="store_true")
    parser.add_argument("--lang", choices=["cpp", "go"])
    parser.add_argument("--file", type=Path, help="与对应语言题解保持类型、函数签名和入口一致")
    opt = parser.parse_args()
    if not 1 <= opt.count <= 2000:
        parser.error("--count 需在 1 到 2000 之间")
    if opt.sanitize and os.name == "nt":
        parser.error("--sanitize 仅用于 Linux")
    if opt.file and (opt.number == "all" or opt.file.suffix[1:] not in CASES[opt.number][0].split()):
        parser.error("--file 需要一个题号和该题已有语言的 .cpp 或 .go 文件")
    checked = 0
    for n in CASES if opt.number == "all" else [opt.number]:
        programs = ({opt.file.suffix[1:]: opt.file.read_text(encoding="utf-8-sig")}
                    if opt.file else sources(n))
        for lang, src in programs.items():
            if not opt.lang or opt.lang == lang:
                check(n, lang, src, opt)
                checked += 1
    if not checked:
        parser.error("没有对应的题号和语言组合")
    print(f"{checked} 份程序，共核对 {checked * opt.count} 组结果")


if __name__ == "__main__":
    main()
