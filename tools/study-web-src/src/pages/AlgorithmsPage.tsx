import React, { useMemo, useState } from "react";
import { CheckCircle2, Circle, ArrowRight, Search, BookOpen, Sparkles } from "lucide-react";
import type { Catalog, ProgressData, ProblemItem } from "../types";
import { DocCard } from "../components/common";

const extractProblemId = (path: string): string => {
  const fname = path.split("/").pop() || "";
  const m = fname.match(/^0*(\d+)(?:\s|$)/);
  return m ? m[1] : "";
};

const RouteList: React.FC<{
  items: ProblemItem[];
  onOpenDoc: (p: string) => void;
}> = ({ items, onOpenDoc }) => {
  const [filter, setFilter] = useState<"all" | "solved" | "todo">("all");
  const [kw, setKw] = useState("");
  const [showLimit, setShowLimit] = useState(true);

  const groups = useMemo(() => {
    const m = new Map<string, ProblemItem[]>();
    for (const p of items) {
      if (filter === "solved" && !p.solved) continue;
      if (filter === "todo" && p.solved) continue;
      if (kw.trim() && !(p.label.includes(kw.trim()) || p.id === kw.trim() || p.title.includes(kw.trim()))) continue;
      if (!m.has(p.group)) m.set(p.group, []);
      m.get(p.group)!.push(p);
    }
    return Array.from(m.entries());
  }, [items, filter, kw]);

  const shownGroups = showLimit && filter === "all" && !kw.trim() ? groups.slice(0, 4) : groups;

  return (
    <div>
      <div className="flex flex-wrap items-center justify-between gap-3 mb-5">
        <div className="flex items-center gap-1.5 rounded-xl bg-slate-100 dark:bg-slate-800 p-1">
          {([["all", "全部"], ["solved", "已通过"], ["todo", "未通过"]] as const).map(([v, label]) => (
            <button key={v} onClick={() => { setFilter(v); setShowLimit(false); }} className={`px-3 py-1.5 rounded-lg text-xs font-medium transition ${filter === v ? "bg-white dark:bg-slate-900 shadow-sm text-blue-600 dark:text-blue-400" : "text-slate-500 hover:text-slate-800 dark:hover:text-slate-200"}`}>
              {label}
            </button>
          ))}
        </div>
        <div className="relative">
          <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
          <input value={kw} onChange={(e) => setKw(e.target.value)} placeholder="按题号或名称筛选…" className="pl-8 pr-3 py-2 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-sm w-56 outline-none focus:border-blue-400" />
        </div>
      </div>

      <div className="space-y-6">
        {shownGroups.map(([group, list]) => (
          <div key={group}>
            <div className="flex items-center justify-between mb-2">
              <h3 className="text-sm font-bold text-slate-700 dark:text-slate-200">{group}</h3>
              <span className="text-xs text-slate-400">{list.filter((x) => x.solved).length} / {list.length} 已通过</span>
            </div>
            <div className="rounded-2xl border border-slate-200/80 dark:border-slate-800 bg-white dark:bg-slate-900 divide-y divide-slate-100 dark:divide-slate-800 overflow-hidden shadow-soft">
              {list.map((p) => (
                <button key={p.id} onClick={() => onOpenDoc(p.path)} className={`w-full flex items-center gap-3.5 px-4 py-3 text-left transition hover:bg-blue-50/60 dark:hover:bg-slate-800/60 ${p.next ? "bg-blue-50/70 dark:bg-blue-950/30" : ""}`}>
                  <span className={`w-11 h-9 rounded-lg font-mono text-xs font-bold flex items-center justify-center shrink-0 ${p.solved ? "bg-emerald-100 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300" : "bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300"}`}>
                    {p.id}
                  </span>
                  <span className="flex-1 min-w-0">
                    <span className="block text-sm font-medium text-slate-900 dark:text-slate-100 truncate">{p.title}</span>
                    <span className="block text-[11px] text-slate-400 truncate mt-0.5">题单位置 #{p.order} · 点击查看题解</span>
                  </span>
                  {p.solved ? (
                    <span className="inline-flex items-center gap-1 text-xs font-medium text-emerald-600 shrink-0"><CheckCircle2 size={15} /> 已通过</span>
                  ) : p.next ? (
                    <span className="inline-flex items-center gap-1 text-xs font-semibold text-blue-600 bg-blue-100 dark:bg-blue-900/60 px-2.5 py-1 rounded-full shrink-0"><Sparkles size={12} /> 下一题</span>
                  ) : (
                    <Circle size={16} className="text-slate-300 dark:text-slate-700 shrink-0" />
                  )}
                  <ArrowRight size={15} className="text-slate-300 shrink-0" />
                </button>
              ))}
            </div>
          </div>
        ))}
        {groups.length === 0 && <div className="py-12 text-center text-sm text-slate-400">没有匹配的题目</div>}
      </div>

      {showLimit && groups.length > shownGroups.length && (
        <button onClick={() => setShowLimit(false)} className="mt-5 w-full py-2.5 rounded-xl border border-dashed border-slate-300 dark:border-slate-700 text-xs font-medium text-slate-500 hover:text-blue-600 hover:border-blue-300 transition">
          展开全部 {groups.length} 个分组（共 {items.length} 题）
        </button>
      )}
    </div>
  );
};

export const AlgorithmsPage: React.FC<{
  catalog: Catalog;
  progress: ProgressData | null;
  onOpenDoc: (p: string) => void;
}> = ({ catalog, progress, onOpenDoc }) => {
  const [tab, setTab] = useState<"150" | "hot100" | "guides" | "all">("150");
  const [kw, setKw] = useState("");
  const [limit, setLimit] = useState(48);
  const a = catalog.algorithm;
  const solvedSet = useMemo(() => new Set(progress?.solved_ids || []), [progress]);

  const problemDocs = useMemo(() => {
    const all = a.documents.filter((d) => d.path.includes("/逐题练习/"));
    if (!kw.trim()) return all;
    return all.filter((d) => `${d.title} ${d.path} ${d.snippet}`.toLowerCase().includes(kw.toLowerCase()));
  }, [a.documents, kw]);

  return (
    <div className="space-y-6">
      <section className="rounded-3xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-6 sm:p-7 shadow-soft">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <span className="text-xs font-semibold text-blue-600 dark:text-blue-400 uppercase tracking-wider">C++17 · ACM 模式</span>
            <h1 className="text-2xl font-bold mt-1">C++ 力扣与手撕算法训练</h1>
            <p className="text-sm text-slate-500 dark:text-slate-400 mt-2 max-w-2xl">按题单顺序推进，优先完成标记的下一题；每道题在本地手写 <code>main</code> 和测试，再回到这里查看对应题解。</p>
          </div>
          {a.entry && (
            <button onClick={() => onOpenDoc(a.entry!.path)} className="inline-flex items-center gap-2 rounded-xl bg-blue-600 text-white px-4 py-2.5 text-sm font-medium hover:bg-blue-700 shadow-sm transition">
              <BookOpen size={16} /> 算法学习入口
            </button>
          )}
        </div>

        <div className="flex flex-wrap gap-2 mt-6 border-b border-slate-200 dark:border-slate-800 -mb-7 pb-3">
          {([["150", "面试经典 150 题单"], ["hot100", "Hot 100 题单"], ["guides", "训练路线与方法"], ["all", "逐题题解库"]] as const).map(([key, label]) => (
            <button key={key} onClick={() => setTab(key)} className={`px-4 py-2 rounded-xl text-sm font-medium transition ${tab === key ? "bg-blue-600 text-white shadow-sm" : "bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 hover:bg-slate-200 dark:hover:bg-slate-700"}`}>
              {label}
            </button>
          ))}
        </div>
      </section>

      {tab === "150" && (progress ? <RouteList items={progress.route150} onOpenDoc={onOpenDoc} /> : <p className="text-slate-400 text-sm">加载进度…</p>)}
      {tab === "hot100" && (progress ? <RouteList items={progress.hot100} onOpenDoc={onOpenDoc} /> : <p className="text-slate-400 text-sm">加载进度…</p>)}
      {tab === "guides" && (
        <div className="space-y-8">
          <section>
            <h2 className="text-base font-bold mb-3">一、先建立学习顺序</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
              {a.entry && <DocCard doc={a.entry} onOpen={onOpenDoc} />}
            </div>
          </section>
          <section>
            <h2 className="text-base font-bold mb-3">二、官方题单路线</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
              {a.official_routes.map((d) => <DocCard key={d.path} doc={d} onOpen={onOpenDoc} />)}
            </div>
          </section>
          <section>
            <h2 className="text-base font-bold mb-3">三、核心练习与模拟面试</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
              {a.practice_routes.map((d) => <DocCard key={d.path} doc={d} onOpen={onOpenDoc} />)}
            </div>
          </section>
          <section>
            <h2 className="text-base font-bold mb-3">四、工程手写与复习</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
              {a.engineering.map((d) => <DocCard key={d.path} doc={d} onOpen={onOpenDoc} />)}
            </div>
          </section>
        </div>
      )}
      {tab === "all" && (
        <div>
          <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
            <p className="text-sm text-slate-500">逐题题解共 {problemDocs.length} 篇（算法目录下全部材料 {a.documents.length} 篇）</p>
            <div className="relative">
              <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
              <input value={kw} onChange={(e) => { setKw(e.target.value); setLimit(48); }} placeholder="题号、名称、知识点…" className="pl-8 pr-3 py-2 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-sm w-64 outline-none focus:border-blue-400" />
            </div>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
            {problemDocs.slice(0, limit).map((d) => {
              const pid = extractProblemId(d.path);
              return <DocCard key={d.path} doc={d} onOpen={onOpenDoc} extraTag={pid && solvedSet.has(pid) ? "已通过" : undefined} />;
            })}
          </div>
          {limit < problemDocs.length && (
            <button onClick={() => setLimit(limit + 48)} className="mt-6 w-full py-3 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-sm font-medium text-slate-600 hover:text-blue-600">
              加载更多（已显示 {Math.min(limit, problemDocs.length)} / {problemDocs.length}）
            </button>
          )}
        </div>
      )}
    </div>
  );
};
