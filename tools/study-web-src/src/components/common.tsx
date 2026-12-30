import React, { useState } from "react";
import { X, Copy, Check, FileCode2 } from "lucide-react";
import type { DocMeta } from "../types";
import { fetchCode } from "../api";

export const kindLabel = (k: string) =>
  ({ concept: "概念", map: "地图", lesson: "专题讲义", algorithm: "算法", experiment: "实验", course: "课程" } as Record<string, string>)[k] || "笔记";

export const statusLabel = (s: string) =>
  ({ seed: "入门骨架", growing: "可读正文", stable: "完整笔记" } as Record<string, string>)[s] || s;

export const DocCard: React.FC<{ doc: DocMeta; onOpen: (p: string) => void; extraTag?: string }> = ({ doc, onOpen, extraTag }) => (
  <div className="group rounded-2xl border border-slate-200/90 bg-white p-5 shadow-soft transition hover:border-blue-300 hover:shadow-md dark:border-slate-800 dark:bg-slate-900 dark:hover:border-blue-700 flex flex-col">
    <div className="flex items-start justify-between gap-2 mb-2">
      <h3 className="font-semibold text-[15px] leading-snug text-slate-900 dark:text-white group-hover:text-blue-600 dark:group-hover:text-blue-400 cursor-pointer line-clamp-2" onClick={() => onOpen(doc.path)}>
        {doc.title}
      </h3>
    </div>
    {doc.snippet && <p className="text-[13px] leading-relaxed text-slate-500 dark:text-slate-400 line-clamp-2 mb-4">{doc.snippet}</p>}
    <div className="mt-auto flex items-center justify-between gap-2 pt-2">
      <div className="flex items-center gap-1.5 flex-wrap">
        <span className="rounded-md bg-slate-100 dark:bg-slate-800 px-2 py-0.5 text-[11px] font-medium text-slate-600 dark:text-slate-300">{kindLabel(doc.kind)}</span>
        {doc.status && <span className="rounded-md bg-blue-50 dark:bg-blue-950/60 px-2 py-0.5 text-[11px] text-blue-700 dark:text-blue-300">{statusLabel(doc.status)}</span>}
        {extraTag && <span className="rounded-md bg-emerald-50 dark:bg-emerald-950/60 px-2 py-0.5 text-[11px] text-emerald-700 dark:text-emerald-300">{extraTag}</span>}
      </div>
      <button onClick={() => onOpen(doc.path)} className="text-xs font-medium text-blue-600 hover:text-blue-700 dark:text-blue-400 shrink-0">
        打开 →
      </button>
    </div>
  </div>
);

export const CodeModal: React.FC<{ problemId: string; title: string; onClose: () => void }> = ({ problemId, title, onClose }) => {
  const [data, setData] = useState<{ code: string; path: string } | null>(null);
  const [err, setErr] = useState("");
  const [copied, setCopied] = useState(false);

  React.useEffect(() => {
    fetchCode(problemId).then(setData).catch((e) => setErr(e.message));
    const onKey = (e: KeyboardEvent) => { if (e.key === "Escape") onClose(); };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [problemId]);

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/45 backdrop-blur-sm p-4" onClick={onClose}>
      <div className="w-full max-w-3xl rounded-2xl bg-white dark:bg-slate-900 shadow-2xl border border-slate-200 dark:border-slate-700 overflow-hidden" onClick={(e) => e.stopPropagation()}>
        <div className="flex items-center justify-between px-5 py-4 border-b border-slate-200 dark:border-slate-800">
          <div className="flex items-center gap-2 font-semibold">
            <FileCode2 size={18} className="text-emerald-600" />
            <span>{problemId} {title} · 我的代码</span>
          </div>
          <div className="flex items-center gap-2">
            {data && (
              <button
                onClick={() => { navigator.clipboard?.writeText(data.code); setCopied(true); setTimeout(() => setCopied(false), 1200); }}
                className="flex items-center gap-1 rounded-lg border border-slate-200 dark:border-slate-700 px-2.5 py-1 text-xs hover:bg-slate-50 dark:hover:bg-slate-800"
              >
                {copied ? <Check size={13} /> : <Copy size={13} />} {copied ? "已复制" : "复制代码"}
              </button>
            )}
            <button onClick={onClose} className="rounded-lg p-1 hover:bg-slate-100 dark:hover:bg-slate-800"><X size={18} /></button>
          </div>
        </div>
        <div className="max-h-[70vh] overflow-auto bg-slate-900 p-5">
          {err && <p className="text-red-400 text-sm">{err}</p>}
          {!data && !err && <p className="text-slate-400 text-sm">读取中…</p>}
          {data && <>
            <div className="text-xs text-slate-400 font-mono mb-3">{data.path}</div>
            <pre className="font-mono text-[13px] leading-6 text-slate-100 whitespace-pre">{data.code}</pre>
          </>}
        </div>
      </div>
    </div>
  );
};
