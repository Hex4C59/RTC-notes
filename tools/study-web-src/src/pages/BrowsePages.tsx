import React, { useState } from "react";
import { BookOpen, Compass, FlaskConical, LayoutGrid, CheckSquare, Square, ArrowRight, Search } from "lucide-react";
import type { Catalog, ProgressData } from "../types";
import { DocCard, kindLabel } from "../components/common";

export const HomePage: React.FC<{ catalog: Catalog; progress: ProgressData | null; onOpenDoc: (p: string) => void; go: (hash: string) => void }> = ({ catalog, progress, onOpenDoc, go }) => {
  const cards = [
    { icon: <Compass size={20} />, color: "bg-blue-50 text-blue-600 dark:bg-blue-950/60 dark:text-blue-400", title: "零基础入门路线", desc: "从设备、数据单位和第一通电话讲起，17 个步骤按顺序推进。", action: () => go("#/beginner"), actionText: "进入路线" },
    { icon: <LayoutGrid size={20} />, color: "bg-indigo-50 text-indigo-600 dark:bg-indigo-950/60 dark:text-indigo-400", title: "RTC 专题与语言语法", desc: "16 个 RTC 主专题，外加 C++ 和 Go 两套语言语法专题与面试八股串联。", action: () => go("#/topics"), actionText: "浏览专题" },
    { icon: <FlaskConical size={20} />, color: "bg-emerald-50 text-emerald-600 dark:bg-emerald-950/60 dark:text-emerald-400", title: "工程实验与验证", desc: "用可运行的实验验证理论预测，区分口头理解与动手证据。", action: () => go("#/experiments"), actionText: "查看实验" },
    { icon: <BookOpen size={20} />, color: "bg-amber-50 text-amber-600 dark:bg-amber-950/60 dark:text-amber-400", title: "算法与 C++ 手撕", desc: "面试经典 150 与 Hot 100 题单，配合本地手写代码练习。", action: () => go("#/algorithms"), actionText: "进入算法训练" },
  ];
  return (
    <div className="space-y-8">
      <section className="rounded-3xl bg-gradient-to-br from-blue-600 to-indigo-700 text-white p-8 shadow-lg">
        <p className="text-xs font-semibold uppercase tracking-widest text-blue-100">RTC 实时通信知识库</p>
        <h1 className="text-3xl font-bold mt-2">把原理学明白，把代码写扎实</h1>
        <p className="text-blue-50/90 text-sm mt-3 max-w-2xl leading-relaxed">
          这里收录了 {catalog.counts.all} 篇可查阅笔记，涵盖概念机制、专题讲义、工程实验与算法题解。推荐从“进度看板”查看当前真实进度，或沿零基础路线继续推进。
        </p>
        <div className="mt-6 flex flex-wrap gap-3">
          <button onClick={() => go("#/dashboard")} className="rounded-xl bg-white text-blue-700 px-4 py-2.5 text-sm font-semibold shadow-sm hover:bg-blue-50 transition">打开我的进度看板</button>
          <button onClick={() => go("#/concepts")} className="rounded-xl bg-white/15 text-white px-4 py-2.5 text-sm font-medium hover:bg-white/25 transition">按主链顺序读概念</button>
        </div>
      </section>

      <section className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {cards.map((c) => (
          <div key={c.title} className="rounded-2xl border border-slate-200/80 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-soft flex flex-col">
            <div className={`w-11 h-11 rounded-2xl flex items-center justify-center ${c.color}`}>{c.icon}</div>
            <h3 className="text-lg font-bold mt-4">{c.title}</h3>
            <p className="text-sm text-slate-500 dark:text-slate-400 mt-2 flex-1">{c.desc}</p>
            <button onClick={c.action} className="mt-4 inline-flex items-center gap-1.5 text-sm font-medium text-blue-600 dark:text-blue-400 hover:gap-2.5 transition-all self-start">
              {c.actionText} <ArrowRight size={15} />
            </button>
          </div>
        ))}
      </section>

      <section>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-bold">首次阅读概念主链</h2>
          <button onClick={() => go("#/concepts")} className="text-xs font-medium text-blue-600 hover:underline">查看全部 {catalog.concept_order.length} 篇 →</button>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {catalog.first_concepts.map((d) => <DocCard key={d.path} doc={d} onOpen={onOpenDoc} />)}
        </div>
      </section>
    </div>
  );
};

export const BeginnerPage: React.FC<{ route: { path: string; title: string; snippet: string }[]; doneMap: Record<string, boolean>; onToggle: (p: string) => void; onOpenDoc: (p: string) => void }> = ({ route, doneMap, onToggle, onOpenDoc }) => {
  const checked = route.filter((r) => doneMap[r.path]).length;
  return (
    <div>
      <div className="rounded-2xl border border-slate-200/80 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 mb-6 shadow-soft">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-xl font-bold">零基础路线</h1>
            <p className="text-sm text-slate-500 mt-1">按顺序阅读，不需要提前理解协议名词。勾选框保存在本机浏览器中。</p>
          </div>
          <span className="text-sm font-semibold text-blue-600">已勾选 {checked} / {route.length}</span>
        </div>
        <div className="mt-4 rounded-xl bg-emerald-50 dark:bg-emerald-950/30 border border-emerald-100 dark:border-emerald-900 p-3.5 text-xs text-emerald-800 dark:text-emerald-200">
          真实学习记录提示：你的进度文件显示<strong>前 14 节入门课已完成口头练习</strong>（个人实验尚未开展），请以你的真实作答情况为准，勾选仅作阅读辅助。
        </div>
      </div>
      <div className="space-y-3">
        {route.map((d, i) => (
          <div key={d.path} className="rounded-2xl border border-slate-200/80 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 flex items-start gap-3.5 shadow-soft">
            <button onClick={() => onToggle(d.path)} className="mt-0.5 text-slate-300 hover:text-blue-600 dark:text-slate-600 shrink-0" title="切换本机勾选">
              {doneMap[d.path] ? <CheckSquare size={22} className="text-blue-600" /> : <Square size={22} />}
            </button>
            <div className="w-7 h-7 rounded-lg bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 text-xs font-bold flex items-center justify-center shrink-0">{i + 1}</div>
            <div className="flex-1 min-w-0">
              <button onClick={() => onOpenDoc(d.path)} className="font-semibold text-[15px] text-left hover:text-blue-600 dark:hover:text-blue-400">{d.title}</button>
              {d.snippet && <p className="text-xs text-slate-500 mt-1 line-clamp-2">{d.snippet}</p>}
            </div>
            <button onClick={() => onOpenDoc(d.path)} className="text-xs font-medium text-blue-600 shrink-0 self-center">阅读 →</button>
          </div>
        ))}
      </div>
    </div>
  );
};

export const TopicsPage: React.FC<{ catalog: Catalog; onOpenDoc: (p: string) => void }> = ({ catalog, onOpenDoc }) => {
  const languageTopics = catalog.language_topics || [];
  return (
    <div className="space-y-10">
      {languageTopics.length > 0 && (
        <section>
          <div className="flex flex-wrap items-end justify-between gap-2 mb-4">
            <div>
              <h2 className="text-lg font-bold">语言语法专题（C++ / Go）</h2>
              <p className="text-xs text-slate-500 mt-1">语言工具基础平行专题：每门语言 8 课完整可运行讲义，串联已有面试八股、实验与岗位路线；不影响下方 16 个 RTC 主专题。</p>
            </div>
            <button onClick={() => onOpenDoc("10-课程/开发基础/语言语法与 RTC 代码路线.md")} className="text-xs font-medium text-blue-600 hover:underline">语言语法与 RTC 代码路线 →</button>
          </div>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            {languageTopics.map((lt, i) => {
              const isCpp = lt.lang.toLowerCase().startsWith("c");
              return (
                <div key={lt.id} className={`rounded-2xl border p-6 shadow-soft flex flex-col transition hover:shadow-md bg-white dark:bg-slate-900 ${isCpp ? "border-indigo-200 dark:border-indigo-900/70 hover:border-indigo-400" : "border-sky-200 dark:border-sky-900/70 hover:border-sky-400"}`}>
                  <div className="flex items-center justify-between gap-2">
                    <span className={`text-xs font-mono font-bold px-2.5 py-1 rounded-lg ${isCpp ? "bg-indigo-50 text-indigo-700 dark:bg-indigo-950/70 dark:text-indigo-300" : "bg-sky-50 text-sky-700 dark:bg-sky-950/70 dark:text-sky-300"}`}>
                      {lt.lang} · {isCpp ? "C++17 / C++20" : "Go 1.22+"}
                    </span>
                    <span className="text-xs text-slate-400">语言专题 {i + 1}</span>
                  </div>
                  <h3 className="text-xl font-bold mt-4">{lt.title}</h3>
                  <p className="text-xs font-medium text-slate-500 dark:text-slate-400 mt-1">{lt.subtitle}</p>
                  <p className="text-sm text-slate-600 dark:text-slate-300 leading-relaxed mt-3">{lt.description}</p>
                  <div className="flex flex-wrap gap-1.5 mt-4 mb-5">
                    {lt.tags.map((tag) => (
                      <span key={tag} className="text-[11px] rounded-md bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 px-2 py-0.5">{tag}</span>
                    ))}
                  </div>
                  <div className="flex flex-wrap gap-2 text-[11px] text-slate-500 mt-auto mb-4">
                    <span className="bg-slate-100 dark:bg-slate-800 px-2 py-1 rounded-md">{lt.lesson_count} 课语法讲义</span>
                    <span className="bg-slate-100 dark:bg-slate-800 px-2 py-1 rounded-md">{lt.modules.length} 个模块</span>
                    <span className="bg-slate-100 dark:bg-slate-800 px-2 py-1 rounded-md">共串联 {lt.note_count} 篇笔记</span>
                    <span className="bg-slate-100 dark:bg-slate-800 px-2 py-1 rounded-md">{lt.experiments.length} 个配套实验</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <button onClick={() => location.hash = `#/lang-topic/${lt.id}`} className={`flex-1 rounded-xl text-white text-xs font-semibold py-2.5 transition ${isCpp ? "bg-indigo-600 hover:bg-indigo-700" : "bg-sky-600 hover:bg-sky-700"}`}>进入{lt.title}</button>
                    {lt.starter && <button onClick={() => onOpenDoc(lt.starter)} className="rounded-xl border border-slate-200 dark:border-slate-700 text-xs px-3 py-2.5 hover:bg-slate-50 dark:hover:bg-slate-800">快速起步</button>}
                    {lt.overview && <button onClick={() => onOpenDoc(lt.overview)} className="rounded-xl border border-slate-200 dark:border-slate-700 text-xs px-3 py-2.5 hover:bg-slate-50 dark:hover:bg-slate-800">范围说明</button>}
                  </div>
                </div>
              );
            })}
          </div>
        </section>
      )}

      <section>
        <div className="mb-4">
          <h2 className="text-lg font-bold">16 个 RTC 专题</h2>
          <p className="text-xs text-slate-500 mt-1">先读专题讲义，再按讲义顺序进入概念和实验。</p>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
          {catalog.topics.map((t, idx) => (
            <div key={t.id} className="rounded-2xl border border-slate-200/80 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-soft flex flex-col hover:border-blue-300 transition">
              <div className="text-xs font-mono font-semibold text-blue-600">专题 {t.id || String(idx + 1).padStart(2, "0")}</div>
              <h3 className="font-bold text-base mt-1.5">{t.title}</h3>
              <div className="flex flex-wrap gap-2 text-[11px] text-slate-500 mt-3 mb-4">
                <span className="bg-slate-100 dark:bg-slate-800 px-2 py-0.5 rounded-md">{t.concepts.length} 篇概念</span>
                <span className="bg-slate-100 dark:bg-slate-800 px-2 py-0.5 rounded-md">{t.experiments.length} 个实验</span>
              </div>
              <div className="mt-auto flex items-center gap-2">
                <button onClick={() => location.hash = `#/topic/${t.id}`} className="flex-1 rounded-lg bg-blue-50 dark:bg-blue-950/60 text-blue-700 dark:text-blue-300 text-xs font-semibold py-2 hover:bg-blue-100 transition">查看专题</button>
                {t.lesson && <button onClick={() => onOpenDoc(t.lesson)} className="rounded-lg border border-slate-200 dark:border-slate-700 text-xs px-3 py-2 hover:bg-slate-50 dark:hover:bg-slate-800">讲义</button>}
              </div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
};

export const LanguageTopicDetailPage: React.FC<{
  id: string;
  catalog: Catalog;
  doneMap: Record<string, boolean>;
  onToggle: (p: string) => void;
  onOpenDoc: (p: string) => void;
}> = ({ id, catalog, doneMap, onToggle, onOpenDoc }) => {
  const lt = (catalog.language_topics || []).find((x) => x.id === id);
  if (!lt) return <div className="text-slate-500 py-10">未找到该语言专题。<button onClick={() => location.hash = "#/topics"} className="text-blue-600 ml-2">返回专题与语言</button></div>;

  const distinctPaths = Array.from(new Set(lt.modules.flatMap((m) => m.items.map((d) => d.path))));
  const doneCount = distinctPaths.filter((p) => doneMap[p]).length;
  const firstLesson = lt.modules[0]?.items[0];

  return (
    <div className="space-y-8">
      <div className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-6 shadow-soft">
        <button onClick={() => location.hash = "#/topics"} className="text-xs text-slate-500 hover:text-blue-600">← 返回 专题与语言</button>
        <div className="flex flex-wrap items-end justify-between gap-4 mt-3">
          <div>
            <div className="text-xs font-mono font-bold text-blue-600">{lt.lang} 语言语法专题</div>
            <h1 className="text-2xl font-bold mt-1">{lt.title}</h1>
            <p className="text-sm text-slate-500 mt-1">{lt.subtitle}</p>
            <p className="text-sm text-slate-600 dark:text-slate-300 mt-3 max-w-3xl leading-relaxed">{lt.description}</p>
          </div>
          <div className="flex flex-wrap gap-2">
            {firstLesson && <button onClick={() => onOpenDoc(firstLesson.path)} className="rounded-xl bg-blue-600 text-white px-4 py-2 text-xs font-semibold hover:bg-blue-700">读第一课</button>}
            {lt.starter && <button onClick={() => onOpenDoc(lt.starter)} className="rounded-xl border border-slate-200 dark:border-slate-700 px-4 py-2 text-xs font-medium hover:bg-slate-50 dark:hover:bg-slate-800">快速起步</button>}
            {lt.overview && <button onClick={() => onOpenDoc(lt.overview)} className="rounded-xl border border-slate-200 dark:border-slate-700 px-4 py-2 text-xs font-medium hover:bg-slate-50 dark:hover:bg-slate-800">范围说明</button>}
          </div>
        </div>
        <div className="mt-5 pt-4 border-t border-slate-100 dark:border-slate-800 flex flex-wrap items-center justify-between gap-2 text-xs">
          <span className="text-slate-500">{lt.lesson_count} 课完整可运行讲义 · 串联 {lt.note_count} 篇讲义/八股笔记 · 勾选记录保存在本机浏览器</span>
          <span className="font-semibold text-blue-600">已勾选 {doneCount} / {distinctPaths.length}</span>
        </div>
      </div>

      {lt.modules.map((m, mi) => {
        const modDone = m.items.filter((d) => doneMap[d.path]).length;
        return (
          <section key={m.title} className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-5 shadow-soft">
            <div className="flex flex-wrap items-baseline justify-between gap-2 mb-4">
              <div>
                <h2 className="text-base font-bold">{m.title}</h2>
                {m.goal && <p className="text-xs text-slate-500 mt-1">{m.goal}</p>}
              </div>
              <span className="text-xs text-slate-500 font-medium">{modDone} / {m.items.length} 已读</span>
            </div>
            <div className="space-y-2.5">
              {m.items.map((d, i) => {
                const isCoreLesson = d.path.startsWith("10-课程/语言语法专题/");
                return (
                  <div key={d.path} className={`rounded-xl border p-3.5 flex items-start gap-3 transition ${isCoreLesson ? "border-blue-100 dark:border-blue-950 bg-blue-50/30 dark:bg-blue-950/10" : "border-slate-100 dark:border-slate-800/80"}`}>
                    <button onClick={() => onToggle(d.path)} className="mt-0.5 text-slate-300 hover:text-blue-600 dark:text-slate-600 shrink-0" title="切换本机阅读勾选">
                      {doneMap[d.path] ? <CheckSquare size={20} className="text-blue-600" /> : <Square size={20} />}
                    </button>
                    <div className={`w-7 h-7 rounded-lg text-xs font-bold flex items-center justify-center shrink-0 ${isCoreLesson ? "bg-blue-600 text-white" : "bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300"}`}>
                      {mi + 1}.{i + 1}
                    </div>
                    <div className="flex-1 min-w-0">
                      <button onClick={() => onOpenDoc(d.path)} className="font-semibold text-sm text-left hover:text-blue-600 dark:hover:text-blue-400">{d.title}</button>
                      {d.snippet && <p className="text-xs text-slate-500 mt-1 line-clamp-2">{d.snippet}</p>}
                    </div>
                    <span className={`text-[10px] px-2 py-0.5 rounded-md shrink-0 mt-1 ${isCoreLesson ? "bg-blue-100 dark:bg-blue-950 text-blue-700 dark:text-blue-300 font-semibold" : "bg-slate-100 dark:bg-slate-800 text-slate-500 dark:text-slate-400"}`}>
                      {isCoreLesson ? "本专题讲义" : kindLabel(d.kind)}
                    </span>
                    <button onClick={() => onOpenDoc(d.path)} className="text-xs font-medium text-blue-600 shrink-0 self-center ml-2">阅读 →</button>
                  </div>
                );
              })}
            </div>
          </section>
        );
      })}

      {lt.experiments.length > 0 && (
        <section>
          <h2 className="text-base font-bold mb-3">配套动手实验（{lt.experiments.length}）</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
            {lt.experiments.map((d) => <DocCard key={d.path} doc={d} onOpen={onOpenDoc} />)}
          </div>
        </section>
      )}

      {lt.references.length > 0 && (
        <section>
          <h2 className="text-base font-bold mb-3">工程入口与岗位进阶路线（{lt.references.length}）</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {lt.references.map((d) => (
              <button key={d.path} onClick={() => onOpenDoc(d.path)} className="text-left rounded-xl border border-slate-200/80 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 hover:border-blue-300 transition flex items-center justify-between gap-3">
                <span>
                  <span className="font-semibold text-sm block">{d.title}</span>
                  <span className="text-xs text-slate-500 line-clamp-1 block mt-0.5">{d.path}</span>
                </span>
                <ArrowRight size={16} className="text-blue-500 shrink-0" />
              </button>
            ))}
          </div>
        </section>
      )}
    </div>
  );
};

export const TopicDetailPage: React.FC<{ id: string; catalog: Catalog; onOpenDoc: (p: string) => void }> = ({ id, catalog, onOpenDoc }) => {
  const t = catalog.topics.find((x) => x.id === id);
  if (!t) return <div className="text-slate-500 py-10">未找到该专题。<button onClick={() => location.hash = "#/topics"} className="text-blue-600 ml-2">返回专题列表</button></div>;
  return (
    <div className="space-y-8">
      <div className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-6 shadow-soft">
        <button onClick={() => location.hash = "#/topics"} className="text-xs text-slate-500 hover:text-blue-600">← 返回 16 个专题</button>
        <div className="flex flex-wrap items-end justify-between gap-4 mt-3">
          <div>
            <h1 className="text-2xl font-bold">{t.title}</h1>
            <p className="text-sm text-slate-500 mt-1">{t.concepts.length} 篇概念 · {t.experiments.length} 个工程实验</p>
          </div>
          <div className="flex gap-2">
            {t.lesson && <button onClick={() => onOpenDoc(t.lesson)} className="rounded-xl bg-blue-600 text-white px-4 py-2 text-xs font-semibold hover:bg-blue-700">读专题讲义</button>}
            {t.overview && <button onClick={() => onOpenDoc(t.overview)} className="rounded-xl border border-slate-200 dark:border-slate-700 px-4 py-2 text-xs font-medium hover:bg-slate-50 dark:hover:bg-slate-800">范围说明</button>}
          </div>
        </div>
      </div>
      <section>
        <h2 className="text-base font-bold mb-3">专题概念（{t.concepts.length}）</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {t.concepts.map((d) => <DocCard key={d.path} doc={d} onOpen={onOpenDoc} />)}
        </div>
      </section>
      {t.experiments.length > 0 && (
        <section>
          <h2 className="text-base font-bold mb-3">配套实验（{t.experiments.length}）</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
            {t.experiments.map((d) => <DocCard key={d.path} doc={d} onOpen={onOpenDoc} />)}
          </div>
        </section>
      )}
    </div>
  );
};

export const ConceptsPage: React.FC<{ catalog: Catalog; onOpenDoc: (p: string) => void }> = ({ catalog, onOpenDoc }) => {
  const [filter, setFilter] = useState("all");
  const sections = Array.from(new Set(catalog.concept_order.map((d) => d.path.split("/")[0])));
  const list = catalog.concept_order.filter((d) => filter === "all" || d.path.startsWith(filter + "/"));
  return (
    <div>
      <h1 className="text-2xl font-bold">概念查找</h1>
      <p className="text-sm text-slate-500 mt-1 mb-4">按目录筛选，或直接用顶部搜索框查找概念关键词。共 {list.length} 篇。</p>
      <div className="flex flex-wrap gap-2 mb-6">
        <button onClick={() => setFilter("all")} className={`px-3 py-1.5 rounded-xl text-xs font-medium ${filter === "all" ? "bg-blue-600 text-white" : "bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 text-slate-600 dark:text-slate-300"}`}>全部</button>
        {sections.map((s) => (
          <button key={s} onClick={() => setFilter(s)} className={`px-3 py-1.5 rounded-xl text-xs font-medium ${filter === s ? "bg-blue-600 text-white" : "bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 text-slate-600 dark:text-slate-300"}`}>{s}</button>
        ))}
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {list.map((d) => <DocCard key={d.path} doc={d} onOpen={onOpenDoc} />)}
      </div>
    </div>
  );
};

export const ExperimentsPage: React.FC<{ catalog: Catalog; onOpenDoc: (p: string) => void }> = ({ catalog, onOpenDoc }) => (
  <div className="space-y-8">
    <div>
      <h1 className="text-2xl font-bold">工程实验</h1>
      <p className="text-sm text-slate-500 mt-1">每个实验先预测结果，再运行代码核对现象，最后记录证据。</p>
    </div>
    {catalog.experiment_groups.map((g) => (
      <section key={g.title}>
        <div className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-5 mb-4">
          <h2 className="font-bold text-base">{g.title}</h2>
          {g.prerequisites && <p className="text-xs text-slate-500 mt-1">前置：{g.prerequisites}</p>}
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {g.items.map((d) => <DocCard key={d.path} doc={d} onOpen={onOpenDoc} />)}
        </div>
      </section>
    ))}
  </div>
);

export const ReviewPage: React.FC<{ catalog: Catalog; onOpenDoc: (p: string) => void }> = ({ catalog, onOpenDoc }) => (
  <div>
    <h1 className="text-2xl font-bold">基础复习</h1>
    <p className="text-sm text-slate-500 mt-1 mb-6">五个模块串起基础知识与面试复习入口。</p>
    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
      {catalog.review_library.map((g) => (
        <div key={g.id} className="rounded-2xl border border-slate-200/80 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-soft flex flex-col">
          <h3 className="font-bold text-base">{g.title}</h3>
          {g.description && <p className="text-xs text-slate-500 mt-1.5 line-clamp-2">{g.description}</p>}
          <div className="text-xs text-slate-400 mt-3 mb-4">{g.items.length} 篇复习材料</div>
          <div className="mt-auto flex gap-2">
            <button onClick={() => location.hash = `#/review-group/${g.id}`} className="flex-1 rounded-lg bg-blue-50 dark:bg-blue-950/60 text-blue-700 dark:text-blue-300 text-xs font-semibold py-2">进入模块</button>
            {g.entry && <button onClick={() => onOpenDoc(g.entry!.path)} className="rounded-lg border border-slate-200 dark:border-slate-700 text-xs px-3 py-2">入口文档</button>}
          </div>
        </div>
      ))}
    </div>
  </div>
);

export const ReviewGroupPage: React.FC<{ id: string; catalog: Catalog; onOpenDoc: (p: string) => void }> = ({ id, catalog, onOpenDoc }) => {
  const g = catalog.review_library.find((x) => x.id === id);
  if (!g) return <div className="py-10 text-slate-500">未找到该复习模块。</div>;
  return (
    <div>
      <button onClick={() => location.hash = "#/review"} className="text-xs text-slate-500 hover:text-blue-600">← 返回基础复习</button>
      <h1 className="text-2xl font-bold mt-2">{g.title}</h1>
      {g.description && <p className="text-sm text-slate-500 mt-1 mb-6">{g.description}</p>}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {g.items.map((d) => <DocCard key={d.path} doc={d} onOpen={onOpenDoc} />)}
      </div>
    </div>
  );
};

export const SearchPage: React.FC<{ query: string; catalog: Catalog; onOpenDoc: (p: string) => void }> = ({ query, catalog, onOpenDoc }) => {
  const q = query.trim().toLowerCase();
  const results = q
    ? catalog.documents.filter((d) => `${d.title} ${d.path} ${d.snippet}`.toLowerCase().includes(q))
    : [];
  const titleHits = results.filter((d) => d.title.toLowerCase().includes(q));
  const others = results.filter((d) => !d.title.toLowerCase().includes(q));
  return (
    <div>
      <h1 className="text-xl font-bold">搜索“{query}”</h1>
      <p className="text-sm text-slate-500 mt-1 mb-6">共找到 {results.length} 篇相关笔记</p>
      {results.length === 0 && <div className="py-16 text-center text-sm text-slate-400">没有找到匹配的笔记，换个关键词试试。</div>}
      {titleHits.length > 0 && <h2 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-3">标题匹配（{titleHits.length}）</h2>}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4 mb-8">
        {titleHits.map((d) => <DocCard key={d.path} doc={d} onOpen={onOpenDoc} />)}
      </div>
      {others.length > 0 && <h2 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-3">正文/路径匹配（{others.length}）</h2>}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {others.map((d) => <DocCard key={d.path} doc={d} onOpen={onOpenDoc} />)}
      </div>
    </div>
  );
};
