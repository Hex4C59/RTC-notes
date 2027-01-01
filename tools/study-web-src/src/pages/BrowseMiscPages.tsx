import React, { useState } from "react";
import type { Catalog } from "../types";
import { DocCard } from "../components/common";

export const ConceptsPage: React.FC<{ catalog: Catalog; onOpenDoc: (p: string) => void }> = ({ catalog, onOpenDoc }) => {
  const [filter, setFilter] = useState("all");
  const sections = Array.from(new Set(catalog.concept_order.map((d) => d.path.split("/")[0])));
  const list = catalog.concept_order.filter((d) => filter === "all" || d.path.startsWith(filter + "/"));
  return (
    <div>
      <h1 className="text-2xl font-bold">概念查找</h1>
      <p className="text-sm text-slate-500 dark:text-slate-400 mt-1 mb-4">
        按目录筛选，或直接用顶部搜索框查找概念关键词。共 {list.length} 篇。
      </p>
      <div className="flex flex-wrap gap-2 mb-6">
        <button
          onClick={() => setFilter("all")}
          className={`px-3 py-1.5 rounded-xl text-xs font-medium ${
            filter === "all"
              ? "bg-blue-600 text-white"
              : "bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 text-slate-600 dark:text-slate-300"
          }`}
        >
          全部
        </button>
        {sections.map((s) => (
          <button
            key={s}
            onClick={() => setFilter(s)}
            className={`px-3 py-1.5 rounded-xl text-xs font-medium ${
              filter === s
                ? "bg-blue-600 text-white"
                : "bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 text-slate-600 dark:text-slate-300"
            }`}
          >
            {s}
          </button>
        ))}
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {list.map((d) => (
          <DocCard key={d.path} doc={d} onOpen={onOpenDoc} />
        ))}
      </div>
    </div>
  );
};

export const ExperimentsPage: React.FC<{ catalog: Catalog; onOpenDoc: (p: string) => void }> = ({ catalog, onOpenDoc }) => (
  <div className="space-y-8">
    <div>
      <h1 className="text-2xl font-bold">工程实验</h1>
      <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">每个实验先预测结果，再运行代码核对现象，最后记录证据。</p>
    </div>
    {catalog.experiment_groups.map((g) => (
      <section key={g.title}>
        <div className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-5 mb-4">
          <h2 className="font-bold text-base">{g.title}</h2>
          {g.prerequisites && <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">前置：{g.prerequisites}</p>}
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {g.items.map((d) => (
            <DocCard key={d.path} doc={d} onOpen={onOpenDoc} />
          ))}
        </div>
      </section>
    ))}
  </div>
);

export const ReviewPage: React.FC<{ catalog: Catalog; onOpenDoc: (p: string) => void }> = ({ catalog, onOpenDoc }) => (
  <div>
    <h1 className="text-2xl font-bold">基础复习</h1>
    <p className="text-sm text-slate-500 dark:text-slate-400 mt-1 mb-6">五个模块串起基础知识与面试复习入口。</p>
    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
      {catalog.review_library.map((g) => (
        <div
          key={g.id}
          className="rounded-2xl border border-slate-200/80 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-soft flex flex-col"
        >
          <h3 className="font-bold text-base">{g.title}</h3>
          {g.description && <p className="text-xs text-slate-500 dark:text-slate-400 mt-1.5 line-clamp-2">{g.description}</p>}
          <div className="text-xs text-slate-400 mt-3 mb-4">{g.items.length} 篇复习材料</div>
          <div className="mt-auto flex gap-2">
            <button
              onClick={() => { location.hash = `#/review-group/${g.id}`; }}
              className="flex-1 rounded-lg bg-blue-50 dark:bg-blue-950/60 text-blue-700 dark:text-blue-300 text-xs font-semibold py-2"
            >
              进入模块
            </button>
            {g.entry && (
              <button
                onClick={() => onOpenDoc(g.entry!.path)}
                className="rounded-lg border border-slate-200 dark:border-slate-700 text-xs px-3 py-2"
              >
                入口文档
              </button>
            )}
          </div>
        </div>
      ))}
    </div>
  </div>
);

export const ReviewGroupPage: React.FC<{ id: string; catalog: Catalog; onOpenDoc: (p: string) => void }> = ({
  id,
  catalog,
  onOpenDoc,
}) => {
  const g = catalog.review_library.find((x) => x.id === id);
  if (!g) return <div className="py-10 text-slate-500">未找到该复习模块。</div>;
  return (
    <div>
      <button onClick={() => { location.hash = "#/review"; }} className="text-xs text-slate-500 hover:text-blue-600 dark:hover:text-blue-400">
        ← 返回基础复习
      </button>
      <h1 className="text-2xl font-bold mt-2">{g.title}</h1>
      {g.description && <p className="text-sm text-slate-500 dark:text-slate-400 mt-1 mb-6">{g.description}</p>}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {g.items.map((d) => (
          <DocCard key={d.path} doc={d} onOpen={onOpenDoc} />
        ))}
      </div>
    </div>
  );
};

export const SearchPage: React.FC<{ query: string; catalog: Catalog; onOpenDoc: (p: string) => void }> = ({
  query,
  catalog,
  onOpenDoc,
}) => {
  const q = query.trim().toLowerCase();
  const results = q
    ? catalog.documents.filter((d) => `${d.title} ${d.path} ${d.snippet}`.toLowerCase().includes(q))
    : [];
  const titleHits = results.filter((d) => d.title.toLowerCase().includes(q));
  const others = results.filter((d) => !d.title.toLowerCase().includes(q));
  return (
    <div>
      <h1 className="text-xl font-bold">搜索“{query}”</h1>
      <p className="text-sm text-slate-500 dark:text-slate-400 mt-1 mb-6">共找到 {results.length} 篇相关笔记</p>
      {results.length === 0 && <div className="py-16 text-center text-sm text-slate-400">没有找到匹配的笔记，换个关键词试试。</div>}
      {titleHits.length > 0 && (
        <h2 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-3">标题匹配（{titleHits.length}）</h2>
      )}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4 mb-8">
        {titleHits.map((d) => (
          <DocCard key={d.path} doc={d} onOpen={onOpenDoc} />
        ))}
      </div>
      {others.length > 0 && (
        <h2 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-3">正文/路径匹配（{others.length}）</h2>
      )}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {others.map((d) => (
          <DocCard key={d.path} doc={d} onOpen={onOpenDoc} />
        ))}
      </div>
    </div>
  );
};
