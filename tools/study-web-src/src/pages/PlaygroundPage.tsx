import React, { useEffect, useMemo, useRef, useState } from "react";
import {
  AlertCircle,
  BookOpen,
  CheckCircle2,
  Download,
  ExternalLink,
  FlaskConical,
  Gamepad2,
  HelpCircle,
  Layers,
  PlayCircle,
  Upload,
} from "lucide-react";
import type { InteractiveCatalog } from "../types";
import {
  exportStudyJson,
  importStudyJson,
  type Outcome,
  type StudyState,
} from "../studyState";

type TabKey = "demos" | "incidents" | "lessons" | "cards";

export const PlaygroundPage: React.FC<{
  interactive: InteractiveCatalog | null;
  studyState: StudyState;
  initialTab?: string;
  initialTarget?: string;
  onOutcome: (payload: {
    kind: "demo" | "incident";
    refId: string;
    title: string;
    outcome: Outcome;
    scenario?: string;
    wrongIdea?: string;
    truth?: string;
  }) => void;
  onReplaceState: (next: StudyState) => void;
  onOpenDoc: (path: string) => void;
}> = ({
  interactive,
  studyState,
  initialTab,
  initialTarget,
  onOutcome,
  onReplaceState,
  onOpenDoc,
}) => {
  const validTab = (t?: string): TabKey =>
    t === "incidents" || t === "lessons" || t === "cards" ? t : "demos";

  const [tab, setTab] = useState<TabKey>(validTab(initialTab));
  const [selectedTrack, setSelectedTrack] = useState<string>("all");
  const [selectedDemoId, setSelectedDemoId] = useState<string>(initialTarget || "pipeline-overview");
  const [selectedCaseId, setSelectedCaseId] = useState<string>(
    initialTab === "incidents" && initialTarget ? initialTarget : "01"
  );
  const [selectedExtraUrl, setSelectedExtraUrl] = useState<string>("/lessons/first-room.html");
  const [selectedCardUrl, setSelectedCardUrl] = useState<string>("/teaching-cards/0001-real-time-tradeoff.html");

  const [hookOpen, setHookOpen] = useState(false);
  const [pendingOutcome, setPendingOutcome] = useState<Outcome>("miss");
  const [scenario, setScenario] = useState("");
  const [wrongIdea, setWrongIdea] = useState("");
  const [truth, setTruth] = useState("");
  const [toast, setToast] = useState("");

  const frameRef = useRef<HTMLIFrameElement>(null);
  const fileRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (initialTab) setTab(validTab(initialTab));
    if (initialTab === "demos" && initialTarget) setSelectedDemoId(initialTarget);
    if (initialTab === "incidents" && initialTarget) setSelectedCaseId(initialTarget);
  }, [initialTab, initialTarget]);

  useEffect(() => {
    if (!interactive) return;
    if (interactive.demos.length && !interactive.demos.some((d) => d.id === selectedDemoId)) {
      setSelectedDemoId(interactive.demos[0].id);
    }
    if (interactive.incidents.length && !interactive.incidents.some((c) => c.id === selectedCaseId)) {
      setSelectedCaseId(interactive.incidents[0].id);
    }
    if (interactive.teaching_cards.length && !interactive.teaching_cards.some((c) => c.url === selectedCardUrl)) {
      setSelectedCardUrl(interactive.teaching_cards[0].url);
    }
  }, [interactive, selectedDemoId, selectedCaseId, selectedCardUrl]);

  // 同步 iframe 高度与暗色主题（media-demo 自适应协议）
  useEffect(() => {
    const f = frameRef.current;
    if (!f) return;
    const sendTheme = () => {
      const dark = document.documentElement.classList.contains("dark");
      try {
        f.contentWindow?.postMessage({ type: "media-demo-theme", dark }, "*");
      } catch {
        /* ignore */
      }
    };
    const onMsg = (ev: MessageEvent) => {
      if (!ev.data || ev.data.type !== "media-demo-height" || typeof ev.data.height !== "number") return;
      if (ev.source === f.contentWindow) {
        f.style.height = `${Math.max(440, Math.ceil(ev.data.height) + 8)}px`;
      }
    };
    window.addEventListener("message", onMsg);
    f.addEventListener("load", sendTheme);
    const mo = new MutationObserver(sendTheme);
    mo.observe(document.documentElement, { attributes: true, attributeFilter: ["class"] });
    return () => {
      window.removeEventListener("message", onMsg);
      f.removeEventListener("load", sendTheme);
      mo.disconnect();
    };
  }, [tab, selectedDemoId, selectedCaseId, selectedExtraUrl, selectedCardUrl]);

  const showToast = (msg: string) => {
    setToast(msg);
    setTimeout(() => setToast(""), 2400);
  };

  const visibleDemos = useMemo(
    () =>
      !interactive
        ? []
        : selectedTrack === "all"
        ? interactive.demos
        : interactive.demos.filter((d) => d.track === selectedTrack),
    [interactive, selectedTrack]
  );

  const activeDemo = useMemo(
    () => interactive?.demos.find((d) => d.id === selectedDemoId) || visibleDemos[0] || interactive?.demos[0] || null,
    [interactive, selectedDemoId, visibleDemos]
  );

  const activeCase = useMemo(
    () => interactive?.incidents.find((c) => c.id === selectedCaseId) || interactive?.incidents[0] || null,
    [interactive, selectedCaseId]
  );

  const demosDoneCount = useMemo(
    () => (interactive ? interactive.demos.filter((d) => studyState.demosDone[d.id]).length : 0),
    [interactive, studyState.demosDone]
  );

  const incidentsDoneCount = useMemo(
    () => (interactive ? interactive.incidents.filter((c) => studyState.incidentsDone[c.id]).length : 0),
    [interactive, studyState.incidentsDone]
  );

  const triggerOutcome = (kind: "demo" | "incident", outcome: Outcome) => {
    const title = kind === "demo" ? activeDemo?.title || "" : `案例 ${activeCase?.id} · ${activeCase?.title || ""}`;
    const refId = kind === "demo" ? activeDemo?.id || "" : activeCase?.id || "";
    if (!refId) return;

    if (outcome === "solid") {
      onOutcome({ kind, refId, title, outcome });
      setHookOpen(false);
      setScenario("");
      setWrongIdea("");
      setTruth("");
      showToast("已点亮这一格！如果是复习项，已自动推到下一档。");
      return;
    }

    setPendingOutcome(outcome);
    setScenario(kind === "incident" ? activeCase?.story || "" : activeDemo?.summary || "");
    setWrongIdea("");
    setTruth("");
    setHookOpen(true);
  };

  const submitHook = (kind: "demo" | "incident") => {
    const title = kind === "demo" ? activeDemo?.title || "" : `案例 ${activeCase?.id} · ${activeCase?.title || ""}`;
    const refId = kind === "demo" ? activeDemo?.id || "" : activeCase?.id || "";
    if (!refId) return;
    onOutcome({
      kind,
      refId,
      title,
      outcome: pendingOutcome,
      scenario,
      wrongIdea,
      truth,
    });
    setHookOpen(false);
    showToast("已加入「1 天后重碰」复习队列！");
  };

  const handleExport = () => {
    const blob = new Blob([exportStudyJson(studyState)], { type: "application/json;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "rtc-interactive-progress.json";
    a.click();
    URL.revokeObjectURL(url);
    showToast("已导出本地备份文件");
  };

  const handleImport = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      const next = importStudyJson(String(reader.result || ""));
      if (!next) {
        showToast("文件格式不对，未导入");
        return;
      }
      onReplaceState(next);
      showToast("已恢复闯关与复习记录");
    };
    reader.readAsText(file, "utf-8");
    e.target.value = "";
  };

  if (!interactive) {
    return <div className="py-20 text-center text-sm text-slate-400">正在加载互动资源…</div>;
  }

  return (
    <div className="space-y-5">
      {/* 顶部横幅 */}
      <section className="rounded-2xl sm:rounded-3xl bg-gradient-to-br from-indigo-900 via-blue-900 to-slate-900 text-white p-5 sm:p-6 shadow-lg">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <span className="inline-flex items-center gap-1.5 rounded-full bg-white/10 px-3 py-1 text-[11px] font-medium text-blue-100">
              <Gamepad2 size={13} /> 具象动态图 · 排障闯关 · 1→3→7 天复习
            </span>
            <h1 className="text-2xl font-bold mt-2.5 tracking-tight">音视频与 RTC 互动闯关室</h1>
            <p className="text-blue-100/80 text-xs sm:text-sm mt-1.5 max-w-2xl leading-relaxed">
              不动代码、不背大段定义。先看动态图或真实故障现象，猜一次再揭晓；只有猜错或卡壳的点才会进入待重碰清单。
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2 shrink-0">
            <button
              onClick={handleExport}
              className="inline-flex items-center gap-1.5 rounded-xl bg-white/10 hover:bg-white/20 border border-white/15 px-3 py-2 text-xs font-medium transition"
            >
              <Download size={13} /> 导出记录
            </button>
            <button
              onClick={() => fileRef.current?.click()}
              className="inline-flex items-center gap-1.5 rounded-xl bg-white/10 hover:bg-white/20 border border-white/15 px-3 py-2 text-xs font-medium transition"
            >
              <Upload size={13} /> 导入备份
            </button>
            <input ref={fileRef} type="file" accept=".json,application/json" onChange={handleImport} className="hidden" />
          </div>
        </div>

        <div className="mt-4 flex flex-wrap gap-2">
          {([
            ["demos", `动态原理图 (${demosDoneCount}/${interactive.demos.length})`, PlayCircle],
            ["incidents", `现场排障 (${incidentsDoneCount}/${interactive.incidents.length})`, AlertCircle],
            ["lessons", `互动课与小实验 (${interactive.lessons.length + interactive.mini_labs.length})`, FlaskConical],
            ["cards", `速查卡 (${interactive.teaching_cards.length})`, Layers],
          ] as const).map(([key, label, Icon]) => (
            <button
              key={key}
              onClick={() => {
                setTab(key);
                setHookOpen(false);
              }}
              className={`inline-flex items-center gap-1.5 rounded-xl px-3.5 py-2 text-xs sm:text-sm font-semibold transition ${
                tab === key
                  ? "bg-white text-blue-900 shadow-sm"
                  : "bg-white/10 text-blue-50 hover:bg-white/20"
              }`}
            >
              <Icon size={15} /> {label}
            </button>
          ))}
        </div>
      </section>

      {toast && (
        <div className="rounded-xl bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-200 dark:border-emerald-800 px-4 py-2.5 text-xs font-medium text-emerald-700 dark:text-emerald-300">
          {toast}
        </div>
      )}

      {/* Tab 1: 核心动态图（支持按领域筛选） */}
      {tab === "demos" && activeDemo && (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center gap-2">
            <button
              onClick={() => setSelectedTrack("all")}
              className={`rounded-full px-3 py-1 text-xs font-semibold border transition ${
                selectedTrack === "all"
                  ? "bg-blue-600 text-white border-blue-600"
                  : "bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300 hover:border-blue-400"
              }`}
            >
              全部 ({interactive.demos.length})
            </button>
            {interactive.tracks.map((tr) => {
              const cnt = interactive.demos.filter((d) => d.track === tr.id).length;
              if (!cnt) return null;
              const active = selectedTrack === tr.id;
              return (
                <button
                  key={tr.id}
                  onClick={() => {
                    setSelectedTrack(tr.id);
                    const first = interactive.demos.find((d) => d.track === tr.id);
                    if (first) setSelectedDemoId(first.id);
                    setHookOpen(false);
                  }}
                  className={`rounded-full px-3 py-1 text-xs font-semibold border transition ${
                    active
                      ? "bg-blue-600 text-white border-blue-600"
                      : "bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300 hover:border-blue-400"
                  }`}
                >
                  {tr.label || tr.title || tr.id} ({cnt})
                </button>
              );
            })}
          </div>
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-2.5">
            {visibleDemos.map((d, idx) => {
              const done = Boolean(studyState.demosDone[d.id]);
              const active = d.id === activeDemo.id;
              return (
                <button
                  key={d.id}
                  onClick={() => {
                    setSelectedDemoId(d.id);
                    setHookOpen(false);
                  }}
                  className={`rounded-xl border p-3 text-left transition flex flex-col ${
                    active
                      ? "border-blue-500 ring-2 ring-blue-200/60 dark:ring-blue-900/60 bg-blue-50/70 dark:bg-blue-950/40"
                      : done
                      ? "border-emerald-300 dark:border-emerald-800 bg-emerald-50/60 dark:bg-emerald-950/30"
                      : "border-slate-200/80 dark:border-slate-800 bg-white dark:bg-slate-900 hover:border-blue-300"
                  }`}
                >
                  <div className="flex items-center justify-between text-[11px] font-semibold">
                    <span className={done ? "text-emerald-700 dark:text-emerald-300" : "text-slate-400"}>
                      {d.track_label} · {String(idx + 1).padStart(2, "0")}
                    </span>
                    {done && <CheckCircle2 size={13} className="text-emerald-600 dark:text-emerald-400" />}
                  </div>
                  <div className="text-xs font-bold mt-1 line-clamp-2 text-slate-800 dark:text-slate-100">
                    {d.stage}
                  </div>
                  <div className="text-[11px] text-slate-500 dark:text-slate-400 mt-auto pt-1.5">
                    约 {d.minutes} 分钟
                  </div>
                </button>
              );
            })}
          </div>

          <section className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 shadow-soft overflow-hidden">
            <div className="px-5 py-3.5 border-b border-slate-100 dark:border-slate-800 flex flex-wrap items-center justify-between gap-2">
              <div className="min-w-0">
                <h2 className="text-base font-bold truncate">{activeDemo.title}</h2>
                <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">{activeDemo.summary}</p>
              </div>
              <div className="flex items-center gap-2 shrink-0">
                <button
                  onClick={() => onOpenDoc(activeDemo.concept)}
                  className="inline-flex items-center gap-1 rounded-lg border border-slate-200 dark:border-slate-700 px-2.5 py-1.5 text-xs font-medium hover:border-blue-300 transition"
                >
                  <BookOpen size={13} /> 看对应笔记
                </button>
                <a
                  href={activeDemo.url}
                  target="_blank"
                  rel="noopener"
                  className="inline-flex items-center gap-1 rounded-lg border border-slate-200 dark:border-slate-700 px-2.5 py-1.5 text-xs font-medium text-blue-600 dark:text-blue-400 hover:border-blue-300 transition"
                >
                  新窗口打开 <ExternalLink size={12} />
                </a>
              </div>
            </div>

            <iframe
              ref={frameRef}
              key={activeDemo.url}
              src={activeDemo.url}
              className="w-full block border-0 bg-transparent"
              style={{ minHeight: 500 }}
              title={activeDemo.title}
            />

            <div className="px-5 py-4 border-t border-slate-100 dark:border-slate-800 bg-slate-50/60 dark:bg-slate-950/40">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <span className="text-xs font-semibold text-slate-600 dark:text-slate-300">
                  合上画面自测一下：能用 2 句人话讲清楚吗？
                </span>
                <div className="flex flex-wrap gap-2">
                  <button
                    onClick={() => triggerOutcome("demo", "miss")}
                    className="inline-flex items-center gap-1.5 rounded-xl bg-rose-50 dark:bg-rose-950/50 border border-rose-200 dark:border-rose-900 px-3 py-1.5 text-xs font-semibold text-rose-700 dark:text-rose-300 hover:brightness-95 transition"
                  >
                    <AlertCircle size={13} /> 猜错了 / 没懂
                  </button>
                  <button
                    onClick={() => triggerOutcome("demo", "shaky")}
                    className="inline-flex items-center gap-1.5 rounded-xl bg-amber-50 dark:bg-amber-950/50 border border-amber-200 dark:border-amber-900 px-3 py-1.5 text-xs font-semibold text-amber-700 dark:text-amber-300 hover:brightness-95 transition"
                  >
                    <HelpCircle size={13} /> 懂了但讲卡壳
                  </button>
                  <button
                    onClick={() => triggerOutcome("demo", "solid")}
                    className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-600 px-3.5 py-1.5 text-xs font-semibold text-white hover:bg-emerald-700 transition"
                  >
                    <CheckCircle2 size={13} /> 一口气讲顺（点亮）
                  </button>
                </div>
              </div>

              {hookOpen && (
                <div className="mt-3 rounded-xl border border-blue-200 dark:border-blue-900/70 bg-white dark:bg-slate-900 p-4 space-y-2.5">
                  <p className="text-xs font-semibold text-blue-700 dark:text-blue-300">
                    留 3 行记忆钩子（可选），明天提醒你只重碰这一条：
                  </p>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-2.5">
                    <input
                      value={scenario}
                      onChange={(e) => setScenario(e.target.value)}
                      placeholder="出什么事了（场景）"
                      className="rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-xs outline-none focus:border-blue-400"
                    />
                    <input
                      value={wrongIdea}
                      onChange={(e) => setWrongIdea(e.target.value)}
                      placeholder="我原来以为…"
                      className="rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-xs outline-none focus:border-blue-400"
                    />
                    <input
                      value={truth}
                      onChange={(e) => setTruth(e.target.value)}
                      placeholder="其实是因为（一句话真相）"
                      className="rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-xs outline-none focus:border-blue-400"
                    />
                  </div>
                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => submitHook("demo")}
                      className="rounded-lg bg-blue-600 text-white px-3.5 py-1.5 text-xs font-semibold hover:bg-blue-700 transition"
                    >
                      加入明天重碰
                    </button>
                    <button
                      onClick={() => setHookOpen(false)}
                      className="rounded-lg border border-slate-200 dark:border-slate-700 px-3 py-1.5 text-xs font-medium"
                    >
                      取消
                    </button>
                  </div>
                </div>
              )}
            </div>
          </section>
        </div>
      )}

      {/* Tab 2: 20 关现场排障副本 */}
      {tab === "incidents" && activeCase && (
        <div className="space-y-4">
          <section className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-5 shadow-soft">
            <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
              <div>
                <h2 className="text-sm font-bold">排障副本格子地图</h2>
                <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                  点任意编号直达对应案例，通关后点下面“一口气讲顺”点亮绿格。
                </p>
              </div>
              <span className="text-xs font-semibold text-emerald-700 dark:text-emerald-300 tabular-nums">
                已通关 {incidentsDoneCount} / {interactive.incidents.length}
              </span>
            </div>
            <div className="flex flex-wrap gap-1.5">
              {interactive.incidents.map((c) => {
                const done = Boolean(studyState.incidentsDone[c.id]);
                const active = c.id === activeCase.id;
                return (
                  <button
                    key={c.id}
                    title={`案例 ${c.id} · ${c.area} · ${c.title}`}
                    onClick={() => {
                      setSelectedCaseId(c.id);
                      setHookOpen(false);
                    }}
                    className={`h-8 min-w-10 px-2 rounded-lg text-xs font-mono font-semibold transition ${
                      active
                        ? "bg-blue-50 dark:bg-blue-950 text-blue-700 dark:text-blue-200 border-2 border-blue-500 ring-2 ring-blue-200/50 dark:ring-blue-900/50"
                        : done
                        ? "bg-emerald-500 text-white hover:bg-emerald-600 shadow-sm"
                        : "bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300 hover:border-blue-300"
                    }`}
                  >
                    {c.id}
                  </button>
                );
              })}
            </div>
          </section>

          <section className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 shadow-soft overflow-hidden">
            <div className="px-5 py-3.5 border-b border-slate-100 dark:border-slate-800 flex flex-wrap items-center justify-between gap-2">
              <div className="min-w-0">
                <h2 className="text-base font-bold truncate">
                  案例 {activeCase.id} · {activeCase.title}
                </h2>
                <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5 line-clamp-1">{activeCase.area}</p>
              </div>
              <div className="flex items-center gap-2 shrink-0">
                {activeCase.path && (
                  <button
                    onClick={() => onOpenDoc(activeCase.path)}
                    className="inline-flex items-center gap-1 rounded-lg border border-slate-200 dark:border-slate-700 px-2.5 py-1.5 text-xs font-medium hover:border-blue-300 transition"
                  >
                    <BookOpen size={13} /> 看完整解析
                  </button>
                )}
                <a
                  href={`/lessons/incidents.html#${activeCase.id}`}
                  target="_blank"
                  rel="noopener"
                  className="inline-flex items-center gap-1 rounded-lg border border-slate-200 dark:border-slate-700 px-2.5 py-1.5 text-xs font-medium text-blue-600 dark:text-blue-400 hover:border-blue-300 transition"
                >
                  新窗口打开 <ExternalLink size={12} />
                </a>
              </div>
            </div>

            <iframe
              ref={frameRef}
              key={activeCase.id}
              src={`/lessons/incidents.html#${activeCase.id}`}
              className="w-full block border-0 bg-white dark:bg-slate-950"
              style={{ height: 680 }}
              title={`排障案例 ${activeCase.id}`}
            />

            <div className="px-5 py-4 border-t border-slate-100 dark:border-slate-800 bg-slate-50/60 dark:bg-slate-950/40">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <span className="text-xs font-semibold text-slate-600 dark:text-slate-300">
                  打完这案感觉怎么样？
                </span>
                <div className="flex flex-wrap gap-2">
                  <button
                    onClick={() => triggerOutcome("incident", "miss")}
                    className="inline-flex items-center gap-1.5 rounded-xl bg-rose-50 dark:bg-rose-950/50 border border-rose-200 dark:border-rose-900 px-3 py-1.5 text-xs font-semibold text-rose-700 dark:text-rose-300 hover:brightness-95 transition"
                  >
                    <AlertCircle size={13} /> 猜错了 / 没懂
                  </button>
                  <button
                    onClick={() => triggerOutcome("incident", "shaky")}
                    className="inline-flex items-center gap-1.5 rounded-xl bg-amber-50 dark:bg-amber-950/50 border border-amber-200 dark:border-amber-900 px-3 py-1.5 text-xs font-semibold text-amber-700 dark:text-amber-300 hover:brightness-95 transition"
                  >
                    <HelpCircle size={13} /> 懂了但讲卡壳
                  </button>
                  <button
                    onClick={() => triggerOutcome("incident", "solid")}
                    className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-600 px-3.5 py-1.5 text-xs font-semibold text-white hover:bg-emerald-700 transition"
                  >
                    <CheckCircle2 size={13} /> 一口气讲顺（通关）
                  </button>
                </div>
              </div>

              {hookOpen && (
                <div className="mt-3 rounded-xl border border-blue-200 dark:border-blue-900/70 bg-white dark:bg-slate-900 p-4 space-y-2.5">
                  <p className="text-xs font-semibold text-blue-700 dark:text-blue-300">
                    留 3 行记忆钩子（可选），明天只重碰这一案：
                  </p>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-2.5">
                    <input
                      value={scenario}
                      onChange={(e) => setScenario(e.target.value)}
                      placeholder="出什么事了（场景）"
                      className="rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-xs outline-none focus:border-blue-400"
                    />
                    <input
                      value={wrongIdea}
                      onChange={(e) => setWrongIdea(e.target.value)}
                      placeholder="我原来以为…"
                      className="rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-xs outline-none focus:border-blue-400"
                    />
                    <input
                      value={truth}
                      onChange={(e) => setTruth(e.target.value)}
                      placeholder="其实是因为（一句话真相）"
                      className="rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-xs outline-none focus:border-blue-400"
                    />
                  </div>
                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => submitHook("incident")}
                      className="rounded-lg bg-blue-600 text-white px-3.5 py-1.5 text-xs font-semibold hover:bg-blue-700 transition"
                    >
                      加入明天重碰
                    </button>
                    <button
                      onClick={() => setHookOpen(false)}
                      className="rounded-lg border border-slate-200 dark:border-slate-700 px-3 py-1.5 text-xs font-medium"
                    >
                      取消
                    </button>
                  </div>
                </div>
              )}
            </div>
          </section>
        </div>
      )}

      {/* Tab 3: 现有 14 课互动版 & 2 个小实验 */}
      {tab === "lessons" && (
        <div className="grid grid-cols-1 lg:grid-cols-[320px_minmax(0,1fr)] gap-4 items-start">
          <aside className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-4 shadow-soft space-y-4 max-h-[760px] overflow-y-auto">
            <div>
              <h3 className="text-xs font-bold text-slate-400 uppercase tracking-wider mb-2">专项小实验</h3>
              <div className="space-y-1.5">
                {interactive.mini_labs.map((m) => (
                  <button
                    key={m.id}
                    onClick={() => setSelectedExtraUrl(m.url)}
                    className={`w-full text-left rounded-xl p-2.5 border transition ${
                      selectedExtraUrl === m.url
                        ? "border-blue-400 bg-blue-50/70 dark:bg-blue-950/40"
                        : "border-slate-100 dark:border-slate-800 hover:border-blue-300"
                    }`}
                  >
                    <div className="text-xs font-bold text-slate-800 dark:text-slate-100">{m.title}</div>
                    <div className="text-[11px] text-slate-500 dark:text-slate-400 mt-0.5 line-clamp-2">{m.summary}</div>
                  </button>
                ))}
              </div>
            </div>
            <div>
              <h3 className="text-xs font-bold text-slate-400 uppercase tracking-wider mb-2">零基础 14 课互动版</h3>
              <div className="space-y-1">
                {interactive.lessons.map((l) => (
                  <button
                    key={l.id}
                    onClick={() => setSelectedExtraUrl(l.url)}
                    className={`w-full text-left rounded-lg px-2.5 py-2 text-xs font-medium transition ${
                      selectedExtraUrl === l.url
                        ? "bg-blue-50 dark:bg-blue-950/50 text-blue-700 dark:text-blue-300 font-semibold"
                        : "text-slate-600 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800/60"
                    }`}
                  >
                    {l.title}
                  </button>
                ))}
              </div>
            </div>
          </aside>
          <section className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 shadow-soft overflow-hidden">
            <div className="px-4 py-2.5 border-b border-slate-100 dark:border-slate-800 flex justify-between items-center text-xs">
              <span className="font-mono text-slate-500">{selectedExtraUrl}</span>
              <a
                href={selectedExtraUrl}
                target="_blank"
                rel="noopener"
                className="inline-flex items-center gap-1 text-blue-600 dark:text-blue-400 font-medium"
              >
                新窗口打开 <ExternalLink size={12} />
              </a>
            </div>
            <iframe
              key={selectedExtraUrl}
              src={selectedExtraUrl}
              className="w-full block border-0 bg-white dark:bg-slate-950"
              style={{ height: 700 }}
              title="RTC 互动课程"
            />
          </section>
        </div>
      )}

      {/* Tab 4: 13 张教学速查卡 */}
      {tab === "cards" && (
        <div className="grid grid-cols-1 lg:grid-cols-[300px_minmax(0,1fr)] gap-4 items-start">
          <aside className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-4 shadow-soft space-y-1 max-h-[720px] overflow-y-auto">
            <h3 className="text-xs font-bold text-slate-400 uppercase tracking-wider mb-2">单点速查卡</h3>
            {interactive.teaching_cards.map((c) => (
              <button
                key={c.id}
                onClick={() => setSelectedCardUrl(c.url)}
                className={`w-full text-left rounded-lg px-2.5 py-2 text-xs font-medium transition ${
                  selectedCardUrl === c.url
                    ? "bg-blue-50 dark:bg-blue-950/50 text-blue-700 dark:text-blue-300 font-semibold"
                    : "text-slate-600 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800/60"
                }`}
              >
                <span className="font-mono text-[11px] text-slate-400 mr-1.5">{c.id}</span>
                {c.title}
              </button>
            ))}
          </aside>
          <section className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 shadow-soft overflow-hidden">
            <div className="px-4 py-2.5 border-b border-slate-100 dark:border-slate-800 flex justify-between items-center text-xs">
              <span className="font-mono text-slate-500">{selectedCardUrl}</span>
              <a
                href={selectedCardUrl}
                target="_blank"
                rel="noopener"
                className="inline-flex items-center gap-1 text-blue-600 dark:text-blue-400 font-medium"
              >
                新窗口打开 <ExternalLink size={12} />
              </a>
            </div>
            <iframe
              key={selectedCardUrl}
              src={selectedCardUrl}
              className="w-full block border-0 bg-white dark:bg-slate-950"
              style={{ height: 640 }}
              title="RTC 速查卡"
            />
          </section>
        </div>
      )}
    </div>
  );
};
