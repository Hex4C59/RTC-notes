import React, { useMemo, useState } from "react";
import {
  ArrowRight,
  BookOpen,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  CircleDot,
  Code2,
  FlaskConical,
  Gamepad2,
  Layers,
  RefreshCw,
  RotateCcw,
} from "lucide-react";
import type { InteractiveCatalog, ProblemItem, ProgressData } from "../types";
import { CodeModal } from "../components/common";
import {
  LEVEL_LABELS,
  formatDueLabel,
  getDueReviews,
  getUpcomingReviews,
  type StudyState,
} from "../studyState";

type MapFilter = "all" | "solved" | "todo";
type MapListKey = "route150" | "hot100";

function groupProblems(items: ProblemItem[], filter: MapFilter) {
  const map = new Map<string, { all: ProblemItem[]; shown: ProblemItem[] }>();
  for (const p of items) {
    if (!map.has(p.group)) map.set(p.group, { all: [], shown: [] });
    const bucket = map.get(p.group)!;
    bucket.all.push(p);
    if (filter === "solved" && !p.solved) continue;
    if (filter === "todo" && p.solved) continue;
    bucket.shown.push(p);
  }
  return Array.from(map.entries()).filter(([, b]) => b.shown.length > 0);
}

export const DashboardPage: React.FC<{
  progress: ProgressData | null;
  interactive: InteractiveCatalog | null;
  studyState: StudyState;
  onReviewDecision: (key: string, passed: boolean) => void;
  onRemoveReview: (key: string) => void;
  onGoPlayground: (tab?: string, target?: string) => void;
  onOpenDoc: (p: string) => void;
  onRefresh: () => void;
  refreshing: boolean;
}> = ({
  progress,
  interactive,
  studyState,
  onReviewDecision,
  onRemoveReview,
  onGoPlayground,
  onOpenDoc,
  onRefresh,
  refreshing,
}) => {
  const [modal, setModal] = useState<{ id: string; title: string } | null>(null);
  const [mapList, setMapList] = useState<MapListKey>("route150");
  const [mapFilter, setMapFilter] = useState<MapFilter>("all");
  const [mapCollapsed, setMapCollapsed] = useState(false);
  const [codeExpanded, setCodeExpanded] = useState(false);
  const [showAllPlan, setShowAllPlan] = useState(true);
  const [revealedKey, setRevealedKey] = useState<string | null>(null);

  const dueReviews = useMemo(() => getDueReviews(studyState), [studyState]);
  const upcomingReviews = useMemo(() => getUpcomingReviews(studyState), [studyState]);
  const rtcDemoDoneCount = useMemo(
    () => (interactive ? interactive.rtc_demos.filter((d) => studyState.demosDone[d.id]).length : 0),
    [interactive, studyState.demosDone]
  );
  const incidentDoneCount = useMemo(
    () => (interactive ? interactive.incidents.filter((c) => studyState.incidentsDone[c.id]).length : 0),
    [interactive, studyState.incidentsDone]
  );

  const stats = useMemo(() => {
    if (!progress) return null;
    const solvedSet = new Set(progress.solved_ids);
    const route150Total = progress.route150.length;
    const route150Solved = progress.route150.filter((p) => p.solved).length;
    const route150Pct = route150Total > 0 ? Math.round((route150Solved / route150Total) * 100) : 0;

    const hot100Total = progress.hot100.length;
    const hot100Solved = progress.hot100.filter((p) => p.solved).length;
    const hot100Pct = hot100Total > 0 ? Math.round((hot100Solved / hot100Total) * 100) : 0;

    const introPct =
      progress.intro_total > 0 ? Math.min(100, Math.round((progress.intro_completed / progress.intro_total) * 100)) : 0;

    const currentStage = progress.stages.find((s) => s.reading.includes("进行中"));
    const doneStages = progress.stages.filter((s) => s.reading.includes("完成") && !s.reading.includes("进行中")).length;
    const stagePct = progress.stages.length > 0 ? Math.round((doneStages / progress.stages.length) * 100) : 0;

    const problemById = new Map<string, ProblemItem>();
    for (const p of progress.route150) problemById.set(p.id, p);
    for (const p of progress.hot100) {
      if (!problemById.has(p.id)) problemById.set(p.id, p);
    }

    const nextProblem =
      progress.route150.find((p) => p.next) ||
      progress.hot100.find((p) => p.next) ||
      progress.route150.find((p) => !p.solved) ||
      progress.hot100.find((p) => !p.solved) ||
      null;

    return {
      solvedSet,
      totalSolved: progress.solved_ids.length,
      route150Total,
      route150Solved,
      route150Pct,
      hot100Total,
      hot100Solved,
      hot100Pct,
      introPct,
      currentStage,
      doneStages,
      stagePct,
      problemById,
      nextProblem,
    };
  }, [progress]);

  const activeItems = useMemo(() => {
    if (!progress) return [];
    return mapList === "route150" ? progress.route150 : progress.hot100;
  }, [progress, mapList]);

  const groupedProblems = useMemo(() => groupProblems(activeItems, mapFilter), [activeItems, mapFilter]);

  const visiblePlanRows = useMemo(() => {
    if (!progress) return [];
    if (showAllPlan || progress.plan_rows.length <= 8) return progress.plan_rows;
    const base = progress.plan_rows.slice(0, 8);
    const nextRow = progress.plan_rows.find(
      (r) => progress.next_lc_id && r.algo_ids.includes(progress.next_lc_id)
    );
    if (nextRow && !base.some((r) => r.day === nextRow.day)) {
      return [...base, nextRow].sort((a, b) => a.day - b.day);
    }
    return base;
  }, [progress, showAllPlan]);

  if (!progress || !stats) {
    return <div className="py-20 text-center text-slate-500 dark:text-slate-400">正在读取本地学习进度…</div>;
  }

  const introSubtitle = !progress.available
    ? "未检测到本机进度记录"
    : progress.intro_completed === 0
    ? "尚未记录入门课完成情况"
    : progress.intro_completed >= progress.intro_total
    ? "全部入门课已记录完成"
    : `已完成 ${stats.introPct}% · 可继续按路线推进`;

  const stageSubtitle = stats.currentStage
    ? stats.currentStage.reading
    : progress.available
    ? "进度表中暂无“进行中”阶段"
    : "未检测到本机进度记录";

  return (
    <div className="space-y-5">
      {/* 第一行：顶部横幅（lg+ 固定双列，右侧操作按钮稳固对齐，高度紧凑） */}
      <section className="rounded-2xl sm:rounded-3xl bg-gradient-to-br from-slate-900 via-blue-950 to-blue-900 text-white p-5 sm:p-6 shadow-lg relative overflow-hidden">
        <div className="absolute right-0 top-0 w-72 h-72 bg-blue-500/15 rounded-full blur-3xl pointer-events-none" />
        <div className="relative grid grid-cols-1 lg:grid-cols-[minmax(0,1fr)_auto] lg:items-center gap-4 lg:gap-6">
          <div className="min-w-0">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-white/10 px-3 py-1 text-[11px] font-medium text-blue-100">
              <CircleDot size={12} />
              {progress.available ? "本地真实进度 · 自动同步学习记录" : "公开模式 · 未检测到本机私有进度文件"}
            </span>
            <h1 className="text-2xl sm:text-[26px] font-bold mt-2.5 tracking-tight">RTC 学习进度看板</h1>
            <p className="text-blue-100/80 text-xs sm:text-sm mt-1.5 leading-relaxed">
              {progress.available
                ? "数据来自本机私有记录文件与练习代码目录；更新记录后点右侧“刷新进度”同步。"
                : "当前展示题单与课程结构；在本地创建私有进度文件后，刷新即可同步个人统计。"}
            </p>
            {progress.next_text && (
              <div className="mt-3 text-xs text-blue-100/95 bg-white/10 border border-white/10 rounded-xl px-3 py-2 inline-flex flex-wrap items-center gap-1 max-w-full">
                <span className="font-semibold text-white shrink-0">记录中的下一步：</span>
                <span className="break-words">{progress.next_text}</span>
              </div>
            )}
          </div>

          <div className="flex flex-col sm:flex-row lg:flex-col items-stretch sm:items-center lg:items-end gap-2.5 shrink-0">
            <button
              onClick={onRefresh}
              className="inline-flex items-center justify-center gap-1.5 rounded-xl bg-white/10 hover:bg-white/20 border border-white/10 px-3.5 py-2 text-xs sm:text-sm font-medium whitespace-nowrap transition"
            >
              <RefreshCw size={14} className={refreshing ? "animate-spin" : ""} /> 刷新进度
            </button>
            {stats.nextProblem && (
              <button
                onClick={() => onOpenDoc(stats.nextProblem!.path)}
                className="group inline-flex items-center justify-center gap-2 rounded-xl bg-white text-blue-950 px-4 py-2.5 text-xs sm:text-sm font-semibold shadow-md hover:bg-blue-50 whitespace-nowrap transition"
              >
                <span className="truncate max-w-[220px] sm:max-w-[260px]">
                  继续下一题：{stats.nextProblem.id} {stats.nextProblem.title}
                </span>
                <ArrowRight size={15} className="shrink-0 transition group-hover:translate-x-0.5" />
              </button>
            )}
          </div>
        </div>
      </section>

      {/* 第二行：4 张等高 KPI 卡片（统一底部视觉基线） */}
      <section className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4 items-stretch">
        <div className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-5 shadow-soft flex flex-col h-full">
          <div className="flex items-center justify-between text-xs font-medium text-slate-500 dark:text-slate-400">
            <span>算法题已通过</span>
            <span className="p-2 rounded-xl bg-emerald-50 text-emerald-600 dark:bg-emerald-950/60 dark:text-emerald-400">
              <CheckCircle2 size={16} />
            </span>
          </div>
          <div className="mt-2.5 text-3xl font-bold tracking-tight tabular-nums">
            {stats.totalSolved} <span className="text-sm font-medium text-slate-400">道</span>
          </div>
          <div className="mt-auto pt-3">
            <div className="text-xs text-slate-500 dark:text-slate-400 flex flex-wrap items-center gap-x-2 gap-y-0.5">
              <span className="whitespace-nowrap">
                150 题 {stats.route150Pct}%（{stats.route150Solved}/{stats.route150Total}）
              </span>
              <span className="text-slate-300 dark:text-slate-700" aria-hidden="true">·</span>
              <span className="whitespace-nowrap">
                Hot 100（{stats.hot100Solved}/{stats.hot100Total}）
              </span>
            </div>
            <div className="mt-2 h-1.5 rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden">
              <div className="h-full bg-emerald-500 rounded-full transition-all" style={{ width: `${stats.route150Pct}%` }} />
            </div>
          </div>
        </div>

        <div className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-5 shadow-soft flex flex-col h-full">
          <div className="flex items-center justify-between text-xs font-medium text-slate-500 dark:text-slate-400">
            <span>零基础入门课</span>
            <span className="p-2 rounded-xl bg-blue-50 text-blue-600 dark:bg-blue-950/60 dark:text-blue-400">
              <BookOpen size={16} />
            </span>
          </div>
          <div className="mt-2.5 text-3xl font-bold tracking-tight tabular-nums">
            {progress.intro_completed} <span className="text-sm font-medium text-slate-400">/ {progress.intro_total} 节</span>
          </div>
          <div className="mt-auto pt-3">
            <div className="text-xs text-slate-500 dark:text-slate-400">{introSubtitle}</div>
            <div className="mt-2 h-1.5 rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden">
              <div className="h-full bg-blue-500 rounded-full transition-all" style={{ width: `${stats.introPct}%` }} />
            </div>
          </div>
        </div>

        <div className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-5 shadow-soft flex flex-col h-full">
          <div className="flex items-center justify-between text-xs font-medium text-slate-500 dark:text-slate-400">
            <span>个人工程实验</span>
            <span className="p-2 rounded-xl bg-amber-50 text-amber-600 dark:bg-amber-950/60 dark:text-amber-400">
              <FlaskConical size={16} />
            </span>
          </div>
          <div className="mt-2.5 text-3xl font-bold tracking-tight tabular-nums">
            {progress.experiments_done} <span className="text-sm font-medium text-slate-400">次</span>
          </div>
          <div className="mt-auto pt-3">
            <div className="text-xs text-slate-500 dark:text-slate-400">助手验证环境 ≠ 个人实验记录</div>
            <div className="mt-2 h-1.5 rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden">
              <div
                className="h-full bg-amber-500 rounded-full transition-all"
                style={{ width: progress.experiments_done > 0 ? "100%" : "0%" }}
              />
            </div>
          </div>
        </div>

        <div className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-5 shadow-soft flex flex-col h-full">
          <div className="flex items-center justify-between text-xs font-medium text-slate-500 dark:text-slate-400">
            <span>当前阶段</span>
            <span className="p-2 rounded-xl bg-indigo-50 text-indigo-600 dark:bg-indigo-950/60 dark:text-indigo-400">
              <Layers size={16} />
            </span>
          </div>
          <div className="mt-2.5 text-xl font-bold tracking-tight leading-snug line-clamp-1">
            {stats.currentStage ? `${stats.currentStage.id} ${stats.currentStage.name}` : "未记录"}
          </div>
          <div className="mt-auto pt-3">
            <div className={`text-xs font-medium truncate ${stats.currentStage ? "text-amber-600 dark:text-amber-400" : "text-slate-500 dark:text-slate-400"}`}>
              {stageSubtitle}
            </div>
            <div className="mt-2 h-1.5 rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden">
              <div className="h-full bg-indigo-500 rounded-full transition-all" style={{ width: `${stats.stagePct}%` }} />
            </div>
          </div>
        </div>
      </section>

      {/* RTC 游戏化格子地图 + 1→3→7 天待重碰 */}
      {interactive && (
        <section className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-5 sm:p-6 shadow-soft space-y-5">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-base font-bold flex items-center gap-2">
                <Gamepad2 size={18} className="text-blue-600 dark:text-blue-400" />
                RTC 闯关地图（动态图 + 排障副本）
              </h2>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
                像算法地图一样点亮格子；只有猜错或卡壳的点会进入 1→3→7 天轻量重碰队列。
              </p>
            </div>
            <button
              onClick={() => onGoPlayground("demos")}
              className="inline-flex items-center gap-1.5 rounded-xl bg-blue-600 text-white px-3.5 py-2 text-xs font-semibold hover:bg-blue-700 transition"
            >
              进入互动闯关 <ArrowRight size={14} />
            </button>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            <div className="rounded-xl border border-slate-100 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-800/30 p-4">
              <div className="flex items-center justify-between text-xs font-semibold mb-2.5">
                <span>{interactive.rtc_demos.length} 个核心动态原理图</span>
                <span className="text-emerald-600 dark:text-emerald-400 tabular-nums">
                  {rtcDemoDoneCount} / {interactive.rtc_demos.length}
                </span>
              </div>
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
                {interactive.rtc_demos.map((d, idx) => {
                  const done = Boolean(studyState.demosDone[d.id]);
                  return (
                    <button
                      key={d.id}
                      onClick={() => onGoPlayground("demos", d.id)}
                      className={`rounded-lg px-2.5 py-2 text-left text-xs transition border ${
                        done
                          ? "bg-emerald-500 text-white border-emerald-500 shadow-sm hover:bg-emerald-600"
                          : "bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-700 text-slate-700 dark:text-slate-200 hover:border-blue-400"
                      }`}
                    >
                      <span className={`block text-[10px] font-mono ${done ? "text-emerald-50" : "text-slate-400"}`}>
                        {String(idx + 1).padStart(2, "0")} · {d.minutes}分钟
                      </span>
                      <span className="font-semibold line-clamp-1 mt-0.5">{d.stage}</span>
                    </button>
                  );
                })}
              </div>
            </div>

            <div className="rounded-xl border border-slate-100 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-800/30 p-4">
              <div className="flex items-center justify-between text-xs font-semibold mb-2.5">
                <span>20 个现场排障副本</span>
                <span className="text-emerald-600 dark:text-emerald-400 tabular-nums">
                  {incidentDoneCount} / {interactive.incidents.length}
                </span>
              </div>
              <div className="flex flex-wrap gap-1.5">
                {interactive.incidents.map((c) => {
                  const done = Boolean(studyState.incidentsDone[c.id]);
                  return (
                    <button
                      key={c.id}
                      title={`案例 ${c.id} · ${c.title}`}
                      onClick={() => onGoPlayground("incidents", c.id)}
                      className={`h-8 min-w-9 px-1.5 rounded-md text-[11px] font-mono font-semibold transition ${
                        done
                          ? "bg-emerald-500 text-white hover:bg-emerald-600 shadow-sm"
                          : "bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300 hover:border-blue-400"
                      }`}
                    >
                      {c.id}
                    </button>
                  );
                })}
              </div>
            </div>
          </div>

          <div className="rounded-xl border border-amber-200/80 dark:border-amber-900/60 bg-amber-50/50 dark:bg-amber-950/20 p-4">
            <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
              <h3 className="text-xs font-bold text-amber-800 dark:text-amber-300 flex items-center gap-1.5">
                <RotateCcw size={14} /> 1→3→7 天待重碰清单（只收猜错或卡壳的点）
              </h3>
              <span className="text-[11px] text-amber-700/80 dark:text-amber-300/80 tabular-nums">
                今天到期 {dueReviews.length} 条{dueReviews.length > 3 ? "（先显示前 3 条）" : ""} · 排队中 {upcomingReviews.length} 条
              </span>
            </div>
            {dueReviews.length === 0 ? (
              <p className="text-xs text-slate-600 dark:text-slate-400">
                今天没有到期要重碰的卡壳点。去“互动闯关”玩一关，点“猜错了 / 懂了但讲卡壳”就会自动记到这里。
              </p>
            ) : (
              <div className="space-y-2 mt-2">
                {dueReviews.slice(0, 3).map((item) => {
                  const open = revealedKey === item.key;
                  return (
                    <div
                      key={item.key}
                      className="rounded-xl bg-white dark:bg-slate-900 border border-amber-200/70 dark:border-amber-900/50 p-3 text-xs space-y-2"
                    >
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <div className="font-semibold text-slate-800 dark:text-slate-100">
                          <span className="mr-1.5 text-[10px] px-1.5 py-0.5 rounded bg-amber-100 dark:bg-amber-900/60 text-amber-700 dark:text-amber-300">
                            {LEVEL_LABELS[item.level]}
                          </span>
                          {item.title}
                        </div>
                        <span className="text-[11px] text-slate-400">{formatDueLabel(item.nextAt)}</span>
                      </div>
                      {item.scenario && <p className="text-slate-600 dark:text-slate-300">场景：{item.scenario}</p>}
                      {!open ? (
                        <div className="flex flex-wrap gap-2">
                          <button
                            onClick={() => setRevealedKey(item.key)}
                            className="rounded-lg bg-blue-600 text-white px-3 py-1 font-semibold hover:bg-blue-700 transition"
                          >
                            合书想完，揭晓真相
                          </button>
                          <button
                            onClick={() => onGoPlayground(item.kind === "demo" ? "demos" : "incidents", item.refId)}
                            className="rounded-lg border border-slate-200 dark:border-slate-700 px-2.5 py-1 font-medium"
                          >
                            重开这一关
                          </button>
                        </div>
                      ) : (
                        <div className="space-y-2 pt-1 border-t border-slate-100 dark:border-slate-800">
                          {item.wrongIdea && (
                            <p className="text-rose-600 dark:text-rose-400">上次误以为：{item.wrongIdea}</p>
                          )}
                          <p className="text-emerald-700 dark:text-emerald-300 font-medium">
                            真相：{item.truth || "回到原关卡再看一遍因果链即可。"}
                          </p>
                          <div className="flex flex-wrap gap-2">
                            <button
                              onClick={() => {
                                onReviewDecision(item.key, true);
                                setRevealedKey(null);
                              }}
                              className="rounded-lg bg-emerald-600 text-white px-3 py-1 font-semibold hover:bg-emerald-700"
                            >
                              这次讲顺了 → 推进下一档
                            </button>
                            <button
                              onClick={() => {
                                onReviewDecision(item.key, false);
                                setRevealedKey(null);
                              }}
                              className="rounded-lg border border-rose-300 dark:border-rose-800 text-rose-600 dark:text-rose-300 px-2.5 py-1 font-medium"
                            >
                              又卡壳了 → 明天再来
                            </button>
                            <button
                              onClick={() => onRemoveReview(item.key)}
                              className="rounded-lg text-slate-400 hover:text-slate-600 px-2 py-1"
                            >
                              移除
                            </button>
                          </div>
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        </section>
      )}

      {/* 第三行：左右均衡双栏（RTC 阶段记录 + 手写题目代码内部滚动/折叠） */}
      <section className="grid grid-cols-1 lg:grid-cols-2 gap-5 items-stretch">
        <div className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-5 shadow-soft flex flex-col">
          <div className="flex items-center justify-between gap-2 mb-3">
            <h2 className="text-base font-bold">RTC 阶段记录</h2>
            <span className="text-xs text-slate-400 tabular-nums">
              {stats.doneStages} / {progress.stages.length} 完成
            </span>
          </div>
          {progress.stages.length === 0 ? (
            <div className="py-10 text-center text-xs text-slate-400">暂无阶段记录数据</div>
          ) : (
            <ul className={`space-y-2 pr-1 ${progress.stages.length > 8 ? "overflow-y-auto max-h-[420px]" : ""}`}>
              {progress.stages.map((st) => {
                const doing = st.reading.includes("进行中");
                const done = st.reading.includes("完成") && !doing;
                return (
                  <li
                    key={st.id}
                    className={`rounded-xl border p-3 ${
                      doing
                        ? "border-amber-200 bg-amber-50/60 dark:border-amber-800/70 dark:bg-amber-950/25"
                        : "border-slate-100 dark:border-slate-800 bg-slate-50/40 dark:bg-slate-800/30"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-xs font-semibold text-slate-800 dark:text-slate-100">
                        {st.id} {st.name}
                      </span>
                      <span
                        className={`text-[11px] px-2 py-0.5 rounded-full font-medium shrink-0 ${
                          doing
                            ? "bg-amber-100 text-amber-700 dark:bg-amber-900/60 dark:text-amber-300"
                            : done
                            ? "bg-emerald-100 text-emerald-700 dark:bg-emerald-950/70 dark:text-emerald-300"
                            : "bg-slate-100 text-slate-500 dark:bg-slate-800 dark:text-slate-400"
                        }`}
                      >
                        {doing ? "进行中" : done ? "完成" : "未记录"}
                      </span>
                    </div>
                    {doing && st.next && (
                      <div className="text-[11px] text-slate-500 dark:text-slate-400 mt-1.5 leading-relaxed">
                        下一步：{st.next}
                      </div>
                    )}
                  </li>
                );
              })}
            </ul>
          )}
        </div>

        <div className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-5 shadow-soft flex flex-col">
          <div className="flex items-center justify-between gap-2 mb-3">
            <div className="flex items-center gap-2">
              <h2 className="text-base font-bold">我手写的题目代码</h2>
              <span className="text-xs text-slate-400 tabular-nums">{progress.solved.length} 题</span>
            </div>
            <div className="flex items-center gap-2">
              {progress.solved.length > 5 && (
                <button
                  onClick={() => setCodeExpanded((v) => !v)}
                  className="text-xs font-medium text-blue-600 dark:text-blue-400 hover:underline"
                >
                  {codeExpanded ? "收起滚动" : "展开全部"}
                </button>
              )}
              <Code2 size={17} className="text-slate-400" />
            </div>
          </div>
          {progress.solved.length === 0 ? (
            <div className="py-10 text-center text-xs text-slate-400">暂无已记录的通过题目</div>
          ) : (
            <div className={`space-y-2 pr-1 ${codeExpanded ? "" : "max-h-[300px] overflow-y-auto"}`}>
              {progress.solved.map((p) => {
                const docItem = stats.problemById.get(p.id);
                return (
                  <div
                    key={p.id}
                    className="flex items-center justify-between gap-3 rounded-xl border border-slate-100 dark:border-slate-800 bg-slate-50/60 dark:bg-slate-800/40 px-3.5 py-2.5"
                  >
                    <div className="min-w-0">
                      <div className="text-sm font-semibold text-slate-800 dark:text-slate-100 truncate">
                        <span className="text-emerald-600 dark:text-emerald-400 font-mono mr-1.5">{p.id}</span>
                        {docItem ? (
                          <button
                            onClick={() => onOpenDoc(docItem.path)}
                            className="hover:text-blue-600 dark:hover:text-blue-400 text-left"
                          >
                            {p.title}
                          </button>
                        ) : (
                          p.title
                        )}
                      </div>
                      <div className="text-[11px] text-slate-500 dark:text-slate-400 mt-0.5">通过日期 {p.date || "未记录"}</div>
                    </div>
                    <div className="flex items-center gap-1.5 shrink-0">
                      {p.has_code && (
                        <button
                          onClick={() => setModal({ id: p.id, title: p.title })}
                          className="text-xs font-medium rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 px-2.5 py-1.5 hover:border-blue-300 dark:hover:border-blue-700 hover:text-blue-600 dark:hover:text-blue-400 transition whitespace-nowrap"
                        >
                          看代码
                        </button>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          )}
          {progress.syntax_summary && (
            <div className="mt-auto pt-3">
              <div className="rounded-xl bg-blue-50/80 dark:bg-blue-950/40 border border-blue-100/80 dark:border-blue-900/50 p-3 text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
                <span className="font-semibold text-blue-700 dark:text-blue-300">已补 C++ 语法：</span>
                {progress.syntax_summary}
              </div>
            </div>
          )}
        </div>
      </section>

      {/* 第四行：题单地图（150 / Hot 100 切换 + 状态筛选 + 折叠 + 高密度网格） */}
      <section className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-5 sm:p-6 shadow-soft">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <h2 className="text-base font-bold">题单地图</h2>
              <div className="inline-flex rounded-xl bg-slate-100 dark:bg-slate-800 p-0.5 text-xs">
                <button
                  onClick={() => setMapList("route150")}
                  className={`px-2.5 py-1 rounded-lg font-medium transition ${
                    mapList === "route150"
                      ? "bg-white dark:bg-slate-900 text-blue-600 dark:text-blue-400 shadow-sm"
                      : "text-slate-500 dark:text-slate-400 hover:text-slate-800 dark:hover:text-slate-200"
                  }`}
                >
                  面试经典 150 ({stats.route150Solved}/{stats.route150Total})
                </button>
                <button
                  onClick={() => setMapList("hot100")}
                  className={`px-2.5 py-1 rounded-lg font-medium transition ${
                    mapList === "hot100"
                      ? "bg-white dark:bg-slate-900 text-blue-600 dark:text-blue-400 shadow-sm"
                      : "text-slate-500 dark:text-slate-400 hover:text-slate-800 dark:hover:text-slate-200"
                  }`}
                >
                  Hot 100 ({stats.hot100Solved}/{stats.hot100Total})
                </button>
              </div>
            </div>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
              点击任意题号方块打开对应题解页面；按分组展示进度条。
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <div className="inline-flex rounded-xl bg-slate-100 dark:bg-slate-800 p-0.5 text-xs">
              {([
                ["all", "全部"],
                ["solved", "已通过"],
                ["todo", "未开始"],
              ] as const).map(([value, label]) => (
                <button
                  key={value}
                  onClick={() => {
                    setMapFilter(value);
                    setMapCollapsed(false);
                  }}
                  className={`px-2.5 py-1 rounded-lg font-medium transition ${
                    mapFilter === value
                      ? "bg-white dark:bg-slate-900 text-slate-900 dark:text-white shadow-sm"
                      : "text-slate-500 dark:text-slate-400 hover:text-slate-800 dark:hover:text-slate-200"
                  }`}
                >
                  {label}
                </button>
              ))}
            </div>
            <button
              onClick={() => setMapCollapsed((v) => !v)}
              className="inline-flex items-center gap-1 rounded-lg border border-slate-200 dark:border-slate-700 px-2.5 py-1 text-xs font-medium text-slate-600 dark:text-slate-300 hover:border-blue-300 dark:hover:border-blue-700 transition"
            >
              {mapCollapsed ? <ChevronDown size={14} /> : <ChevronUp size={14} />}
              {mapCollapsed ? "展开地图" : "收起地图"}
            </button>
          </div>
        </div>

        <div className="mt-3 flex flex-wrap items-center gap-4 text-xs text-slate-500 dark:text-slate-400">
          <span className="flex items-center gap-1.5">
            <i className="w-3 h-3 rounded bg-emerald-500 inline-block" />
            已通过
          </span>
          <span className="flex items-center gap-1.5">
            <i className="w-3 h-3 rounded border-2 border-blue-500 bg-blue-50 dark:bg-blue-950/70 inline-block" />
            下一题
          </span>
          <span className="flex items-center gap-1.5">
            <i className="w-3 h-3 rounded bg-slate-100 dark:bg-slate-800 inline-block" />
            未开始
          </span>
        </div>

        {!mapCollapsed && (
          <div className="mt-4">
            {groupedProblems.length === 0 ? (
              <div className="py-10 text-center text-sm text-slate-400">当前筛选条件下没有题目</div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3">
                {groupedProblems.map(([group, bucket]) => {
                  const groupSolved = bucket.all.filter((x) => x.solved).length;
                  const groupTotal = bucket.all.length;
                  const groupPct = groupTotal > 0 ? Math.round((groupSolved / groupTotal) * 100) : 0;
                  return (
                    <div
                      key={group}
                      className="rounded-xl border border-slate-100 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-800/30 p-3 flex flex-col"
                    >
                      <div className="flex items-center justify-between gap-2 text-xs font-medium text-slate-700 dark:text-slate-200">
                        <span className="truncate" title={group}>
                          {group}
                        </span>
                        <span className="text-[11px] text-slate-500 dark:text-slate-400 tabular-nums shrink-0">
                          {groupSolved}/{groupTotal}
                        </span>
                      </div>
                      <div className="mt-1.5 mb-2.5 h-1 rounded-full bg-slate-200/80 dark:bg-slate-700/70 overflow-hidden">
                        <div className="h-full bg-emerald-500 rounded-full" style={{ width: `${groupPct}%` }} />
                      </div>
                      <div className="flex flex-wrap gap-1">
                        {bucket.shown.map((p) => (
                          <button
                            key={p.id}
                            title={`第 ${p.order} 位 · ${p.label}${p.solved ? "（已通过）" : p.next ? "（下一题）" : ""}`}
                            onClick={() => onOpenDoc(p.path)}
                            className={`h-7 min-w-7 px-1.5 rounded-md text-[10.5px] font-semibold font-mono transition flex items-center justify-center ${
                              p.solved
                                ? "bg-emerald-500 text-white hover:bg-emerald-600 shadow-sm"
                                : p.next
                                ? "bg-blue-50 dark:bg-blue-950 text-blue-700 dark:text-blue-200 border-2 border-blue-500 ring-2 ring-blue-200/50 dark:ring-blue-900/50"
                                : "bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-700 text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-700"
                            }`}
                          >
                            {p.id}
                          </button>
                        ))}
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        )}
      </section>

      {/* 第五行：两周计划（通栏全宽表格，默认展示全部 14 天） */}
      {progress.plan_rows.length > 0 && (
        <section className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-5 sm:p-6 shadow-soft overflow-hidden">
          <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
            <div>
              <h2 className="text-base font-bold">两周计划 · 对照实际记录</h2>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
                算法题自动按真实通过记录标记；共 {progress.plan_rows.length} 天，理论与实验保持原计划状态。
              </p>
            </div>
            {progress.plan_rows.length > 8 && (
              <button
                onClick={() => setShowAllPlan((v) => !v)}
                className="rounded-lg border border-slate-200 dark:border-slate-700 px-3 py-1.5 text-xs font-medium text-slate-600 dark:text-slate-300 hover:border-blue-300 dark:hover:border-blue-700 transition"
              >
                {showAllPlan ? "收起至前 8 天" : `展开全部 ${progress.plan_rows.length} 天`}
              </button>
            )}
          </div>

          <div className="overflow-x-auto -mx-2 px-2">
            <table className="w-full min-w-[640px] text-xs sm:text-[13px] border-collapse">
              <thead>
                <tr className="text-left text-slate-500 dark:text-slate-400 border-b border-slate-200 dark:border-slate-800">
                  <th className="py-2.5 pr-3 font-medium w-24">天数</th>
                  <th className="py-2.5 px-3 font-medium">理论</th>
                  <th className="py-2.5 px-3 font-medium">实验</th>
                  <th className="py-2.5 pl-3 font-medium w-44">算法</th>
                </tr>
              </thead>
              <tbody>
                {visiblePlanRows.map((row) => {
                  const allAlgoDone = row.algo_ids.length > 0 && row.algo_ids.every((id) => stats.solvedSet.has(id));
                  const hasNext = Boolean(progress.next_lc_id) && row.algo_ids.includes(progress.next_lc_id) && !allAlgoDone;
                  return (
                    <tr
                      key={row.day}
                      className={`border-b border-slate-100 dark:border-slate-800/70 ${
                        hasNext ? "bg-blue-50/60 dark:bg-blue-950/30" : "hover:bg-slate-50/60 dark:hover:bg-slate-800/30"
                      }`}
                    >
                      <td className="py-2.5 pr-3 font-semibold whitespace-nowrap">
                        <div className="flex items-center gap-1.5">
                          <span>第 {row.day} 天</span>
                          {hasNext && (
                            <span className="text-[10px] font-medium px-1.5 py-0.5 rounded bg-blue-100 text-blue-700 dark:bg-blue-900/70 dark:text-blue-200">
                              下一步
                            </span>
                          )}
                        </div>
                      </td>
                      <td className="py-2.5 px-3 text-slate-600 dark:text-slate-300 leading-relaxed">{row.theory}</td>
                      <td className="py-2.5 px-3 text-slate-600 dark:text-slate-300 leading-relaxed">{row.lab}</td>
                      <td className="py-2.5 pl-3">
                        <div className="flex flex-wrap gap-1.5">
                          {row.algo_ids.map((id) => {
                            const item = stats.problemById.get(id);
                            const done = stats.solvedSet.has(id);
                            const isNext = id === progress.next_lc_id && !done;
                            return (
                              <button
                                key={id}
                                onClick={() => item && onOpenDoc(item.path)}
                                disabled={!item}
                                className={`px-2 py-1 rounded-md font-semibold text-xs font-mono transition ${
                                  done
                                    ? "bg-emerald-100 text-emerald-700 dark:bg-emerald-950/70 dark:text-emerald-300 hover:brightness-95"
                                    : isNext
                                    ? "bg-blue-100 text-blue-700 dark:bg-blue-900/70 dark:text-blue-200 border border-blue-400/70 hover:brightness-95"
                                    : "bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 hover:bg-blue-100 dark:hover:bg-blue-950 hover:text-blue-700 dark:hover:text-blue-300"
                                } ${!item ? "opacity-60 cursor-default" : ""}`}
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

      {modal && <CodeModal problemId={modal.id} title={modal.title} onClose={() => setModal(null)} />}
    </div>
  );
};
