import React from "react";
import { CheckSquare, Square } from "lucide-react";
import type { DocMeta, ProgressData } from "../types";

export const BeginnerPage: React.FC<{
  route: DocMeta[];
  progress: ProgressData | null;
  doneMap: Record<string, boolean>;
  onToggle: (p: string) => void;
  onOpenDoc: (p: string) => void;
}> = ({ route, progress, doneMap, onToggle, onOpenDoc }) => {
  const checked = route.filter((r) => doneMap[r.path]).length;
  const hasProgress = Boolean(progress?.available);

  return (
    <div>
      <div className="rounded-2xl border border-slate-200/80 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 mb-6 shadow-soft">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-xl font-bold">零基础路线</h1>
            <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
              按顺序阅读，不需要提前理解协议名词。勾选框保存在本机浏览器中。
            </p>
          </div>
          <span className="text-sm font-semibold text-blue-600 dark:text-blue-400">
            已勾选 {checked} / {route.length}
          </span>
        </div>
        <div className="mt-4 rounded-xl bg-blue-50/70 dark:bg-blue-950/30 border border-blue-100 dark:border-blue-900/60 p-3.5 text-xs text-slate-700 dark:text-slate-300">
          {hasProgress && progress ? (
            <>
              本机进度记录：入门课已完成{" "}
              <strong className="text-slate-900 dark:text-white">
                {progress.intro_completed} / {progress.intro_total} 节
              </strong>
              ，个人实验{" "}
              <strong className="text-slate-900 dark:text-white">{progress.experiments_done} 次</strong>
              ；下方勾选仅作浏览器端阅读辅助。
            </>
          ) : (
            "未检测到本机私有进度记录文件，下方勾选仅保存在当前浏览器中，作为阅读辅助。"
          )}
        </div>
      </div>

      <div className="space-y-3">
        {route.map((d, i) => (
          <div
            key={d.path}
            className="rounded-2xl border border-slate-200/80 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 flex items-start gap-3.5 shadow-soft"
          >
            <button
              onClick={() => onToggle(d.path)}
              className="mt-0.5 text-slate-300 hover:text-blue-600 dark:text-slate-600 dark:hover:text-blue-400 shrink-0"
              title="切换本机勾选"
            >
              {doneMap[d.path] ? <CheckSquare size={22} className="text-blue-600 dark:text-blue-400" /> : <Square size={22} />}
            </button>
            <div className="w-7 h-7 rounded-lg bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 text-xs font-bold flex items-center justify-center shrink-0">
              {i + 1}
            </div>
            <div className="flex-1 min-w-0">
              <button
                onClick={() => onOpenDoc(d.path)}
                className="font-semibold text-[15px] text-left hover:text-blue-600 dark:hover:text-blue-400"
              >
                {d.title}
              </button>
              {d.snippet && <p className="text-xs text-slate-500 dark:text-slate-400 mt-1 line-clamp-2">{d.snippet}</p>}
            </div>
            <button onClick={() => onOpenDoc(d.path)} className="text-xs font-medium text-blue-600 dark:text-blue-400 shrink-0 self-center">
              阅读 →
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};
