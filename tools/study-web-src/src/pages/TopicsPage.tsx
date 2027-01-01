import React from "react";
import { ArrowRight, CheckSquare, Square } from "lucide-react";
import type { Catalog } from "../types";
import { DocCard, kindLabel } from "../components/common";

export const TopicsPage: React.FC<{ catalog: Catalog; onOpenDoc: (p: string) => void }> = ({ catalog, onOpenDoc }) => {
  const languageTopics = catalog.language_topics || [];
  return (
    <div className="space-y-10">
      {languageTopics.length > 0 && (
        <section>
          <div className="flex flex-wrap items-end justify-between gap-2 mb-4">
            <div>
              <h2 className="text-lg font-bold">语言语法专题（C++ / Go）</h2>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
                语言工具基础平行专题：每门语言 8 课完整可运行讲义，串联已有面试八股、实验与岗位路线；不影响下方 16 个 RTC 主专题。
              </p>
            </div>
            <button
              onClick={() => onOpenDoc("10-课程/工程基础/开发基础/语言语法与 RTC 代码路线.md")}
              className="text-xs font-medium text-blue-600 dark:text-blue-400 hover:underline"
            >
              语言语法与 RTC 代码路线 →
            </button>
          </div>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            {languageTopics.map((lt, i) => {
              const isCpp = lt.lang.toLowerCase().startsWith("c");
              return (
                <div
                  key={lt.id}
                  className={`rounded-2xl border p-6 shadow-soft flex flex-col transition hover:shadow-md bg-white dark:bg-slate-900 ${
                    isCpp
                      ? "border-indigo-200 dark:border-indigo-900/70 hover:border-indigo-400"
                      : "border-sky-200 dark:border-sky-900/70 hover:border-sky-400"
                  }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span
                      className={`text-xs font-mono font-bold px-2.5 py-1 rounded-lg ${
                        isCpp
                          ? "bg-indigo-50 text-indigo-700 dark:bg-indigo-950/70 dark:text-indigo-300"
                          : "bg-sky-50 text-sky-700 dark:bg-sky-950/70 dark:text-sky-300"
                      }`}
                    >
                      {lt.lang} · {isCpp ? "C++17 / C++20" : "Go 1.22+"}
                    </span>
                    <span className="text-xs text-slate-400">语言专题 {i + 1}</span>
                  </div>
                  <h3 className="text-xl font-bold mt-4">{lt.title}</h3>
                  <p className="text-xs font-medium text-slate-500 dark:text-slate-400 mt-1">{lt.subtitle}</p>
                  <p className="text-sm text-slate-600 dark:text-slate-300 leading-relaxed mt-3">{lt.description}</p>
                  <div className="flex flex-wrap gap-1.5 mt-4 mb-5">
                    {lt.tags.map((tag) => (
                      <span
                        key={tag}
                        className="text-[11px] rounded-md bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 px-2 py-0.5"
                      >
                        {tag}
                      </span>
                    ))}
                  </div>
                  <div className="flex flex-wrap gap-2 text-[11px] text-slate-500 dark:text-slate-400 mt-auto mb-4">
                    <span className="bg-slate-100 dark:bg-slate-800 px-2 py-1 rounded-md">{lt.lesson_count} 课语法讲义</span>
                    <span className="bg-slate-100 dark:bg-slate-800 px-2 py-1 rounded-md">{lt.modules.length} 个模块</span>
                    <span className="bg-slate-100 dark:bg-slate-800 px-2 py-1 rounded-md">共串联 {lt.note_count} 篇笔记</span>
                    <span className="bg-slate-100 dark:bg-slate-800 px-2 py-1 rounded-md">{lt.experiments.length} 个配套实验</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => { location.hash = `#/lang-topic/${lt.id}`; }}
                      className={`flex-1 rounded-xl text-white text-xs font-semibold py-2.5 transition ${
                        isCpp ? "bg-indigo-600 hover:bg-indigo-700" : "bg-sky-600 hover:bg-sky-700"
                      }`}
                    >
                      进入{lt.title}
                    </button>
                    {lt.starter && (
                      <button
                        onClick={() => onOpenDoc(lt.starter)}
                        className="rounded-xl border border-slate-200 dark:border-slate-700 text-xs px-3 py-2.5 hover:bg-slate-50 dark:hover:bg-slate-800"
                      >
                        快速起步
                      </button>
                    )}
                    {lt.overview && (
                      <button
                        onClick={() => onOpenDoc(lt.overview)}
                        className="rounded-xl border border-slate-200 dark:border-slate-700 text-xs px-3 py-2.5 hover:bg-slate-50 dark:hover:bg-slate-800"
                      >
                        范围说明
                      </button>
                    )}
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
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">先读专题讲义，再按讲义顺序进入概念和实验。</p>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
          {catalog.topics.map((t, idx) => (
            <div
              key={t.id}
              className="rounded-2xl border border-slate-200/80 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-soft flex flex-col hover:border-blue-300 dark:hover:border-blue-700 transition"
            >
              <div className="text-xs font-mono font-semibold text-blue-600 dark:text-blue-400">
                专题 {t.id || String(idx + 1).padStart(2, "0")}
              </div>
              <h3 className="font-bold text-base mt-1.5">{t.title}</h3>
              <div className="flex flex-wrap gap-2 text-[11px] text-slate-500 dark:text-slate-400 mt-3 mb-4">
                <span className="bg-slate-100 dark:bg-slate-800 px-2 py-0.5 rounded-md">{t.concepts.length} 篇概念</span>
                <span className="bg-slate-100 dark:bg-slate-800 px-2 py-0.5 rounded-md">{t.experiments.length} 个实验</span>
              </div>
              <div className="mt-auto flex items-center gap-2">
                <button
                  onClick={() => { location.hash = `#/topic/${t.id}`; }}
                  className="flex-1 rounded-lg bg-blue-50 dark:bg-blue-950/60 text-blue-700 dark:text-blue-300 text-xs font-semibold py-2 hover:bg-blue-100 dark:hover:bg-blue-950 transition"
                >
                  查看专题
                </button>
                {t.lesson && (
                  <button
                    onClick={() => onOpenDoc(t.lesson)}
                    className="rounded-lg border border-slate-200 dark:border-slate-700 text-xs px-3 py-2 hover:bg-slate-50 dark:hover:bg-slate-800"
                  >
                    讲义
                  </button>
                )}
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
  if (!lt) {
    return (
      <div className="text-slate-500 py-10">
        未找到该语言专题。
        <button onClick={() => { location.hash = "#/topics"; }} className="text-blue-600 dark:text-blue-400 ml-2">
          返回专题与语言
        </button>
      </div>
    );
  }

  const distinctPaths = Array.from(new Set(lt.modules.flatMap((m) => m.items.map((d) => d.path))));
  const doneCount = distinctPaths.filter((p) => doneMap[p]).length;
  const firstLesson = lt.modules[0]?.items[0];

  return (
    <div className="space-y-8">
      <div className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-6 shadow-soft">
        <button onClick={() => { location.hash = "#/topics"; }} className="text-xs text-slate-500 hover:text-blue-600 dark:hover:text-blue-400">
          ← 返回 专题与语言
        </button>
        <div className="flex flex-wrap items-end justify-between gap-4 mt-3">
          <div>
            <div className="text-xs font-mono font-bold text-blue-600 dark:text-blue-400">{lt.lang} 语言语法专题</div>
            <h1 className="text-2xl font-bold mt-1">{lt.title}</h1>
            <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">{lt.subtitle}</p>
            <p className="text-sm text-slate-600 dark:text-slate-300 mt-3 max-w-3xl leading-relaxed">{lt.description}</p>
          </div>
          <div className="flex flex-wrap gap-2">
            {firstLesson && (
              <button onClick={() => onOpenDoc(firstLesson.path)} className="rounded-xl bg-blue-600 text-white px-4 py-2 text-xs font-semibold hover:bg-blue-700">
                读第一课
              </button>
            )}
            {lt.starter && (
              <button onClick={() => onOpenDoc(lt.starter)} className="rounded-xl border border-slate-200 dark:border-slate-700 px-4 py-2 text-xs font-medium hover:bg-slate-50 dark:hover:bg-slate-800">
                快速起步
              </button>
            )}
            {lt.overview && (
              <button onClick={() => onOpenDoc(lt.overview)} className="rounded-xl border border-slate-200 dark:border-slate-700 px-4 py-2 text-xs font-medium hover:bg-slate-50 dark:hover:bg-slate-800">
                范围说明
              </button>
            )}
          </div>
        </div>
        <div className="mt-5 pt-4 border-t border-slate-100 dark:border-slate-800 flex flex-wrap items-center justify-between gap-2 text-xs">
          <span className="text-slate-500 dark:text-slate-400">
            {lt.lesson_count} 课完整可运行讲义 · 串联 {lt.note_count} 篇讲义/八股笔记 · 勾选记录保存在本机浏览器
          </span>
          <span className="font-semibold text-blue-600 dark:text-blue-400">
            已勾选 {doneCount} / {distinctPaths.length}
          </span>
        </div>
      </div>

      {lt.modules.map((m, mi) => {
        const modDone = m.items.filter((d) => doneMap[d.path]).length;
        return (
          <section key={m.title} className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-5 shadow-soft">
            <div className="flex flex-wrap items-baseline justify-between gap-2 mb-4">
              <div>
                <h2 className="text-base font-bold">{m.title}</h2>
                {m.goal && <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">{m.goal}</p>}
              </div>
              <span className="text-xs text-slate-500 dark:text-slate-400 font-medium">
                {modDone} / {m.items.length} 已读
              </span>
            </div>
            <div className="space-y-2.5">
              {m.items.map((d, i) => {
                const isCoreLesson = d.path.startsWith("10-课程/工程基础/语言语法专题/");
                return (
                  <div
                    key={d.path}
                    className={`rounded-xl border p-3.5 flex items-start gap-3 transition ${
                      isCoreLesson
                        ? "border-blue-100 dark:border-blue-950 bg-blue-50/30 dark:bg-blue-950/10"
                        : "border-slate-100 dark:border-slate-800/80"
                    }`}
                  >
                    <button
                      onClick={() => onToggle(d.path)}
                      className="mt-0.5 text-slate-300 hover:text-blue-600 dark:text-slate-600 dark:hover:text-blue-400 shrink-0"
                      title="切换本机阅读勾选"
                    >
                      {doneMap[d.path] ? <CheckSquare size={20} className="text-blue-600 dark:text-blue-400" /> : <Square size={20} />}
                    </button>
                    <div
                      className={`w-7 h-7 rounded-lg text-xs font-bold flex items-center justify-center shrink-0 ${
                        isCoreLesson ? "bg-blue-600 text-white" : "bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300"
                      }`}
                    >
                      {mi + 1}.{i + 1}
                    </div>
                    <div className="flex-1 min-w-0">
                      <button onClick={() => onOpenDoc(d.path)} className="font-semibold text-sm text-left hover:text-blue-600 dark:hover:text-blue-400">
                        {d.title}
                      </button>
                      {d.snippet && <p className="text-xs text-slate-500 dark:text-slate-400 mt-1 line-clamp-2">{d.snippet}</p>}
                    </div>
                    <span
                      className={`text-[10px] px-2 py-0.5 rounded-md shrink-0 mt-1 ${
                        isCoreLesson
                          ? "bg-blue-100 dark:bg-blue-950 text-blue-700 dark:text-blue-300 font-semibold"
                          : "bg-slate-100 dark:bg-slate-800 text-slate-500 dark:text-slate-400"
                      }`}
                    >
                      {isCoreLesson ? "本专题讲义" : kindLabel(d.kind)}
                    </span>
                    <button onClick={() => onOpenDoc(d.path)} className="text-xs font-medium text-blue-600 dark:text-blue-400 shrink-0 self-center ml-2">
                      阅读 →
                    </button>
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
            {lt.experiments.map((d) => (
              <DocCard key={d.path} doc={d} onOpen={onOpenDoc} />
            ))}
          </div>
        </section>
      )}

      {lt.references.length > 0 && (
        <section>
          <h2 className="text-base font-bold mb-3">工程入口与岗位进阶路线（{lt.references.length}）</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {lt.references.map((d) => (
              <button
                key={d.path}
                onClick={() => onOpenDoc(d.path)}
                className="text-left rounded-xl border border-slate-200/80 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 hover:border-blue-300 dark:hover:border-blue-700 transition flex items-center justify-between gap-3"
              >
                <span>
                  <span className="font-semibold text-sm block">{d.title}</span>
                  <span className="text-xs text-slate-500 dark:text-slate-400 line-clamp-1 block mt-0.5">{d.path}</span>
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

export const TopicDetailPage: React.FC<{ id: string; catalog: Catalog; onOpenDoc: (p: string) => void }> = ({
  id,
  catalog,
  onOpenDoc,
}) => {
  const t = catalog.topics.find((x) => x.id === id);
  if (!t) {
    return (
      <div className="text-slate-500 py-10">
        未找到该专题。
        <button onClick={() => { location.hash = "#/topics"; }} className="text-blue-600 dark:text-blue-400 ml-2">
          返回专题列表
        </button>
      </div>
    );
  }
  return (
    <div className="space-y-8">
      <div className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-6 shadow-soft">
        <button onClick={() => { location.hash = "#/topics"; }} className="text-xs text-slate-500 hover:text-blue-600 dark:hover:text-blue-400">
          ← 返回 16 个专题
        </button>
        <div className="flex flex-wrap items-end justify-between gap-4 mt-3">
          <div>
            <h1 className="text-2xl font-bold">{t.title}</h1>
            <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
              {t.concepts.length} 篇概念 · {t.experiments.length} 个工程实验
            </p>
          </div>
          <div className="flex gap-2">
            {t.lesson && (
              <button onClick={() => onOpenDoc(t.lesson)} className="rounded-xl bg-blue-600 text-white px-4 py-2 text-xs font-semibold hover:bg-blue-700">
                读专题讲义
              </button>
            )}
            {t.overview && (
              <button onClick={() => onOpenDoc(t.overview)} className="rounded-xl border border-slate-200 dark:border-slate-700 px-4 py-2 text-xs font-medium hover:bg-slate-50 dark:hover:bg-slate-800">
                范围说明
              </button>
            )}
          </div>
        </div>
      </div>
      <section>
        <h2 className="text-base font-bold mb-3">专题概念（{t.concepts.length}）</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {t.concepts.map((d) => (
            <DocCard key={d.path} doc={d} onOpen={onOpenDoc} />
          ))}
        </div>
      </section>
      {t.experiments.length > 0 && (
        <section>
          <h2 className="text-base font-bold mb-3">配套实验（{t.experiments.length}）</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
            {t.experiments.map((d) => (
              <DocCard key={d.path} doc={d} onOpen={onOpenDoc} />
            ))}
          </div>
        </section>
      )}
    </div>
  );
};
