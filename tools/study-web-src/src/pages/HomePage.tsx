import React from "react";
import { ArrowRight, BookOpen, Compass, FlaskConical, LayoutGrid } from "lucide-react";
import type { Catalog } from "../types";
import { DocCard } from "../components/common";

export const HomePage: React.FC<{
  catalog: Catalog;
  onOpenDoc: (p: string) => void;
  go: (hash: string) => void;
}> = ({ catalog, onOpenDoc, go }) => {
  const cards = [
    {
      icon: <Compass size={20} />,
      color: "bg-blue-50 text-blue-600 dark:bg-blue-950/60 dark:text-blue-400",
      title: "零基础入门路线",
      desc: "从设备、数据单位和第一通电话讲起，17 个步骤按顺序推进。",
      action: () => go("#/beginner"),
      actionText: "进入路线",
    },
    {
      icon: <LayoutGrid size={20} />,
      color: "bg-indigo-50 text-indigo-600 dark:bg-indigo-950/60 dark:text-indigo-400",
      title: "RTC 专题与语言语法",
      desc: "16 个 RTC 主专题，外加 C++ 和 Go 两套语言语法专题与面试八股串联。",
      action: () => go("#/topics"),
      actionText: "浏览专题",
    },
    {
      icon: <FlaskConical size={20} />,
      color: "bg-emerald-50 text-emerald-600 dark:bg-emerald-950/60 dark:text-emerald-400",
      title: "工程实验与验证",
      desc: "用可运行的实验验证理论预测，区分口头理解与动手证据。",
      action: () => go("#/experiments"),
      actionText: "查看实验",
    },
    {
      icon: <BookOpen size={20} />,
      color: "bg-amber-50 text-amber-600 dark:bg-amber-950/60 dark:text-amber-400",
      title: "算法与 C++ 手撕",
      desc: "面试经典 150 与 Hot 100 题单，配合本地手写代码练习。",
      action: () => go("#/algorithms"),
      actionText: "进入算法训练",
    },
  ];

  return (
    <div className="space-y-8">
      <section className="rounded-3xl bg-gradient-to-br from-blue-600 to-indigo-700 text-white p-7 sm:p-8 shadow-lg">
        <p className="text-xs font-semibold uppercase tracking-widest text-blue-100">音视频与 RTC 工程知识库</p>
        <h1 className="text-2xl sm:text-3xl font-bold mt-2">把原理学明白，把代码写扎实</h1>
        <p className="text-blue-50/90 text-sm mt-3 max-w-2xl leading-relaxed">
          收录 {catalog.counts.all} 篇可查阅笔记，按 9 大音视频工程领域（基础 / 编解码 / 音频 3A / 播放器 / 传输 / RTC / 直播 / 客户端 / 排障）分层组织。
        </p>
        <div className="mt-6 flex flex-wrap gap-3">
          <button
            onClick={() => go("#/dashboard")}
            className="rounded-xl bg-white text-blue-700 px-4 py-2.5 text-sm font-semibold shadow-sm hover:bg-blue-50 transition"
          >
            打开进度看板
          </button>
          <button
            onClick={() => go("#/playground")}
            className="rounded-xl bg-emerald-400/95 text-slate-950 px-4 py-2.5 text-sm font-semibold shadow-sm hover:bg-emerald-300 transition"
          >
            进入互动闯关室（动态图 + 排障）
          </button>
          <button
            onClick={() => go("#/concepts")}
            className="rounded-xl bg-white/15 text-white px-4 py-2.5 text-sm font-medium hover:bg-white/25 transition"
          >
            按主链顺序读概念
          </button>
        </div>
      </section>

      <section className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {cards.map((c) => (
          <div
            key={c.title}
            className="rounded-2xl border border-slate-200/80 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-soft flex flex-col"
          >
            <div className={`w-11 h-11 rounded-2xl flex items-center justify-center ${c.color}`}>{c.icon}</div>
            <h3 className="text-lg font-bold mt-4">{c.title}</h3>
            <p className="text-sm text-slate-500 dark:text-slate-400 mt-2 flex-1">{c.desc}</p>
            <button
              onClick={c.action}
              className="mt-4 inline-flex items-center gap-1.5 text-sm font-medium text-blue-600 dark:text-blue-400 hover:gap-2.5 transition-all self-start"
            >
              {c.actionText} <ArrowRight size={15} />
            </button>
          </div>
        ))}
      </section>

      {catalog.tracks?.length > 0 && (
        <section>
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-bold">9 大音视频工程领域</h2>
            <button onClick={() => go("#/concepts")} className="text-xs font-medium text-blue-600 dark:text-blue-400 hover:underline">
              按领域浏览全部概念 →
            </button>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
            {catalog.tracks.map((tr) => (
              <button
                key={tr.id}
                onClick={() => go(`#/search/${encodeURIComponent(tr.dir)}`)}
                className="rounded-2xl border border-slate-200/80 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 text-left shadow-soft hover:border-blue-400 transition"
              >
                <div className="text-sm font-bold text-slate-900 dark:text-white">{tr.title}</div>
                <div className="text-xs text-slate-500 dark:text-slate-400 mt-1 line-clamp-2">{tr.desc}</div>
                <div className="text-[11px] font-mono text-blue-600 dark:text-blue-400 mt-2">{tr.dir}/</div>
              </button>
            ))}
          </div>
        </section>
      )}

      <section>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-bold">首次阅读概念主链</h2>
          <button onClick={() => go("#/concepts")} className="text-xs font-medium text-blue-600 dark:text-blue-400 hover:underline">
            查看全部 {catalog.concept_order.length} 篇 →
          </button>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {catalog.first_concepts.map((d) => (
            <DocCard key={d.path} doc={d} onOpen={onOpenDoc} />
          ))}
        </div>
      </section>
    </div>
  );
};
