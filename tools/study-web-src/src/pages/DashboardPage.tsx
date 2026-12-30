import React, { useMemo, useState } from "react";
import { CheckCircle2, CircleDot, Code2, FlaskConical, BookOpen, RefreshCw, ArrowRight, Layers } from "lucide-react";
import type { ProgressData } from "../types";
import { CodeModal } from "../components/common";

export const DashboardPage: React.FC<{
  progress: ProgressData | null;
  onOpenDoc: (p: string) => void;
  onRefresh: () => void;
  refreshing: boolean;
}> = ({ progress, onOpenDoc, onRefresh, refreshing }) => {
  const [modal, setModal] = useState<{ id: string; title: string } | null>(null);

  const stats = useMemo(() => {
    if (!progress) return null;
    const total = progress.route150.length || 150;
    const solvedCount = progress.solved_ids.length;
    const pct = Math.round((solvedCount / total) * 100);
    const currentStage = progress.stages.find((s) => s.reading.includes("进行中"));
    return { total, solvedCount, pct, currentStage };
  }, [progress]);

  if (!progress) {
    return <div className="py-20 text-center text-slate-500">正在读取本地学习进度…</div>;
  }
  const s = stats!;
  const nextProblem = progress.route150.find((p) => p.next) || progress.route150.find((p) => !p.solved);
  const solvedGroups = new Map<string, typeof progress.route150>();
  for (const p of progress.route150) {
    if (!solvedGroups.has(p.group)) solvedGroups.set(p.group, []);
    solvedGroups.get(p.group)!.push(p);
  }

  return (
    <div className="space-y-6">
      {/* 顶部横幅 */}
      <section className="rounded-3xl bg-gradient-to-br from-slate-900 via-blue-950 to-blue-900 text-white p-7 shadow-lg relative overflow-hidden">
        <div className="absolute right-0 top-0 w-72 h-72 bg-blue-500/10 rounded-full blur-3xl pointer-events-none" />
        <div className="relative flex flex-wrap items-start justify-between gap-6">
          <div className="max-w-2xl">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-white/10 px-3 py-1 text-xs font-medium text-blue-100">
              <CircleDot size={12} /> 本地真实进度 · 自动同步学习记录
            </span>
            <h1 className="text-2xl sm:text-3xl font-bold mt-3">我的 RTC 学习进度</h1>
            <p className="text-blue-100/80 text-sm mt-2 leading-relaxed">
              数据来自本机私有记录 <code className="bg-white/10 px-1.5 py-0.5 rounded text-blue-50">我的 RTC 学习进度.md</code> 与练习代码目录。每通过一道新题，点右上角刷新即可更新。
            </p>
            {progress.next_text && (
              <div className="mt-4 text-xs text-blue-100/90 bg-white/10 rounded-xl px-3.5 py-2.5 inline-block">
                <span className="font-semibold text-white">记录中的下一步：</span>{progress.next_text}
              </div>
            )}
          </div>
          <div className="flex flex-col sm:items-end gap-3">
            <div className="flex items-center gap-2">
              <button onClick={onRefresh} className="inline-flex items-center gap-1.5 rounded-xl bg-white/10 hover:bg-white/20 px-3.5 py-2 text-sm font-medium transition">
                <RefreshCw size={14} className={refreshing ? "animate-spin" : ""} /> 刷新进度
              </button>
            </div>
            {nextProblem && (
              <button
                onClick={() => onOpenDoc(nextProblem.path)}
                className="group inline-flex items-center gap-2 rounded-xl bg-white text-blue-950 px-5 py-3 text-sm font-semibold shadow-md hover:bg-blue-50 transition"
              >
                继续下一题：{nextProblem.id} {nextProblem.title}
                <ArrowRight size={16} className="transition group-hover:translate-x-0.5" />
              </button>
            )}
          </div>
        </div>
      </section>

      {/* KPI 卡片 */}
      <section className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <div className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-5 shadow-soft">
          <div className="flex items-center justify-between text-xs font-medium text-slate-500 dark:text-slate-400">
            <span>算法题已通过</span>
            <span className="p-2 rounded-xl bg-emerald-50 text-emerald-600 dark:bg-emerald-950/60 dark:text-emerald-400"><CheckCircle2 size={16} /></span>
          </div>
          <div className="mt-3 text-3xl font-bold tracking-tight">{s.solvedCount} <span className="text-base font-medium text-slate-400">道</span></div>
          <div className="mt-2 text-xs text-slate-500">面试经典 150 已覆盖 {s.pct}%</div>
          <div className="mt-2.5 h-1.5 rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden">
            <div className="h-full bg-emerald-500 rounded-full" style={{ width: `${Math.max(s.pct, 2)}%` }} />
          </div>
        </div>
        <div className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-5 shadow-soft">
          <div className="flex items-center justify-between text-xs font-medium text-slate-500 dark:text-slate-400">
            <span>零基础入门课</span>
            <span className="p-2 rounded-xl bg-blue-50 text-blue-600 dark:bg-blue-950/60 dark:text-blue-400"><BookOpen size={16} /></span>
          </div>
          <div className="mt-3 text-3xl font-bold tracking-tight">{progress.intro_completed} <span className="text-base font-medium text-slate-400">/ {progress.intro_total} 节</span></div>
          <div className="mt-2 text-xs text-slate-500">已完成口头练习，个人音频实验待补</div>
          <div className="mt-2.5 h-1.5 rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden">
            <div className="h-full bg-blue-500 rounded-full" style={{ width: `${progress.intro_total ? (progress.intro_completed / progress.intro_total) * 100 : 0}%` }} />
          </div>
        </div>
        <div className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-5 shadow-soft">
          <div className="flex items-center justify-between text-xs font-medium text-slate-500 dark:text-slate-400">
            <span>个人工程实验</span>
            <span className="p-2 rounded-xl bg-amber-50 text-amber-600 dark:bg-amber-950/60 dark:text-amber-400"><FlaskConical size={16} /></span>
          </div>
          <div className="mt-3 text-3xl font-bold tracking-tight">{progress.experiments_done} <span className="text-base font-medium text-slate-400">次</span></div>
          <div className="mt-2 text-xs text-slate-500">助手验证环境 ≠ 个人实验记录</div>
        </div>
        <div className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-5 shadow-soft">
          <div className="flex items-center justify-between text-xs font-medium text-slate-500 dark:text-slate-400">
            <span>当前阶段</span>
            <span className="p-2 rounded-xl bg-indigo-50 text-indigo-600 dark:bg-indigo-950/60 dark:text-indigo-400"><Layers size={16} /></span>
          </div>
          <div className="mt-3 text-xl font-bold tracking-tight leading-snug">{s.currentStage ? `${s.currentStage.id} ${s.currentStage.name}` : "未记录"}</div>
          <div className="mt-2 text-xs text-amber-600 dark:text-amber-400 font-medium">{s.currentStage ? s.currentStage.reading : "阶段 01 进行中"}</div>
        </div>
      </section>

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <div className="xl:col-span-2 space-y-6">
          {/* 150 题热力图 */}
          <section className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-6 shadow-soft">
            <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
              <div>
                <h2 className="text-base font-bold">面试经典 150 · 题单地图</h2>
                <p className="text-xs text-slate-500 mt-0.5">点击任意小方块直接打开该题的题解页面</p>
              </div>
              <div className="flex items-center gap-4 text-xs text-slate-500">
                <span className="flex items-center gap-1.5"><i className="w-3 h-3 rounded bg-emerald-500 inline-block" />已通过</span>
                <span className="flex items-center gap-1.5"><i className="w-3 h-3 rounded border-2 border-blue-500 bg-blue-50 inline-block" />下一题</span>
                <span className="flex items-center gap-1.5"><i className="w-3 h-3 rounded bg-slate-100 dark:bg-slate-800 inline-block" />未开始</span>
              </div>
            </div>
            <div className="space-y-4">
              {Array.from(solvedGroups.entries()).map(([group, list]) => (
                <div key={group}>
                  <div className="text-xs font-medium text-slate-500 dark:text-slate-400 mb-2 flex items-center justify-between">
                    <span>{group}</span>
                    <span>{list.filter((x) => x.solved).length}/{list.length}</span>
                  </div>
                  <div className="flex flex-wrap gap-1.5">
                    {list.map((p) => (
                      <button
                        key={p.id}
                        title={`第 ${p.order} 位 · ${p.label}${p.solved ? "（已通过）" : p.next ? "（下一题）" : ""}`}
                        onClick={() => onOpenDoc(p.path)}
                        className={`h-9 min-w-9 px-1.5 rounded-lg text-[11px] font-semibold font-mono transition flex items-center justify-center ${
                          p.solved
                            ? "bg-emerald-500 text-white hover:bg-emerald-600 shadow-sm"
                            : p.next
                            ? "bg-blue-50 dark:bg-blue-950 text-blue-700 dark:text-blue-200 border-2 border-blue-500 ring-2 ring-blue-200/50"
                            : "bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 hover:bg-slate-200 dark:hover:bg-slate-700"
                        }`}
                      >
                        {p.id}
                      </button>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </section>

          {/* 两周计划 */}
          {progress.plan_rows.length > 0 && (
            <section className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-6 shadow-soft overflow-hidden">
              <h2 className="text-base font-bold">两周计划 · 对照实际记录</h2>
              <p className="text-xs text-slate-500 mt-1 mb-4">算法题自动按真实通过记录标记，理论和实验保持原计划未标记状态。</p>
              <div className="overflow-x-auto -mx-2 px-2">
                <table className="w-full text-xs sm:text-[13px] border-collapse">
                  <thead>
                    <tr className="text-left text-slate-500 border-b border-slate-200 dark:border-slate-800">
                      <th className="py-2.5 pr-3 font-medium w-14">天数</th>
                      <th className="py-2.5 px-3 font-medium">理论</th>
                      <th className="py-2.5 px-3 font-medium">实验</th>
                      <th className="py-2.5 pl-3 font-medium w-36">算法</th>
                    </tr>
                  </thead>
                  <tbody>
                    {progress.plan_rows.slice(0, 8).map((row) => {
                      const allAlgoDone = row.algo_ids.length > 0 && row.algo_ids.every((id) => progress.solved_ids.includes(id));
                      const hasNext = row.algo_ids.includes(progress.next_lc_id) && !allAlgoDone;
                      return (
                        <tr key={row.day} className={`border-b border-slate-100 dark:border-slate-800/70 ${hasNext ? "bg-blue-50/50 dark:bg-blue-950/20" : ""}`}>
                          <td className="py-3 pr-3 font-semibold whitespace-nowrap">第 {row.day} 天</td>
                          <td className="py-3 px-3 text-slate-600 dark:text-slate-300 min-w-44">{row.theory}</td>
                          <td className="py-3 px-3 text-slate-600 dark:text-slate-300 min-w-44">{row.lab}</td>
                          <td className="py-3 pl-3">
                            <div className="flex flex-wrap gap-1.5">
                              {row.algo_ids.map((id) => {
                                const item = progress.route150.find((x) => x.id === id);
                                const done = progress.solved_ids.includes(id);
                                return (
                                  <button
                                    key={id}
                                    onClick={() => item && onOpenDoc(item.path)}
                                    className={`px-2 py-1 rounded-md font-semibold text-xs transition ${done ? "bg-emerald-100 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300 hover:brightness-95" : "bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 hover:bg-blue-100 hover:text-blue-700"}`}
                                  >
                                    {id} {done ? "✓" : "→"}
                                  </button>
                                );
                              })}
                            </div>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </section>
          )}
        </div>

        {/* 右侧栏 */}
        <div className="space-y-6">
          <section className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-5 shadow-soft">
            <div className="flex items-center justify-between mb-3">
              <h2 className="text-base font-bold">我手写的题目代码</h2>
              <Code2 size={18} className="text-slate-400" />
            </div>
            <div className="space-y-2.5">
              {progress.solved.map((p) => (
                <div key={p.id} className="flex items-center justify-between rounded-xl border border-slate-100 dark:border-slate-800 bg-slate-50/60 dark:bg-slate-800/40 px-3.5 py-3">
                  <div>
                    <div className="text-sm font-semibold text-slate-800 dark:text-slate-100"><span className="text-emerald-600 dark:text-emerald-400 font-mono mr-1.5">{p.id}</span>{p.title}</div>
                    <div className="text-[11px] text-slate-500 mt-0.5">通过日期 {p.date}</div>
                  </div>
                  <div className="flex items-center gap-2">
                    {p.has_code && (
                      <button onClick={() => setModal({ id: p.id, title: p.title })} className="text-xs font-medium rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 px-2.5 py-1.5 hover:border-blue-300 hover:text-blue-600 transition">
                        看代码
                      </button>
                    )}
                  </div>
                </div>
              ))}
            </div>
            {progress.syntax_summary && (
              <div className="mt-4 rounded-xl bg-blue-50/70 dark:bg-blue-950/30 p-3.5 text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
                <span className="font-semibold text-blue-700 dark:text-blue-300">已补 C++ 语法：</span>{progress.syntax_summary}
              </div>
            )}
          </section>

          <section className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-5 shadow-soft">
            <h2 className="text-base font-bold mb-3">RTC 阶段记录</h2>
            <ul className="space-y-2.5">
              {progress.stages.map((st) => {
                const doing = st.reading.includes("进行中");
                const done = st.reading.includes("完成") && !doing;
                return (
                  <li key={st.id} className={`rounded-xl border p-3 ${doing ? "border-amber-200 bg-amber-50/50 dark:border-amber-900/60 dark:bg-amber-950/20" : "border-slate-100 dark:border-slate-800"}`}>
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-xs font-semibold">{st.id} {st.name}</span>
                      <span className={`text-[11px] px-2 py-0.5 rounded-full font-medium ${doing ? "bg-amber-100 text-amber-700 dark:bg-amber-900/60 dark:text-amber-300" : done ? "bg-emerald-100 text-emerald-700" : "bg-slate-100 text-slate-500 dark:bg-slate-800 dark:text-slate-400"}`}>
                        {doing ? "进行中" : done ? "完成" : "未记录"}
                      </span>
                    </div>
                    {doing && st.next && <div className="text-[11px] text-slate-500 dark:text-slate-400 mt-1.5">下一步：{st.next}</div>}
                  </li>
                );
              })}
            </ul>
          </section>
        </div>
      </div>

      {modal && <CodeModal problemId={modal.id} title={modal.title} onClose={() => setModal(null)} />}
    </div>
  );
};
