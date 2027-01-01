import React from "react";
import { Menu, Moon, Search, Sun, X } from "lucide-react";
import type { Catalog, ProgressData } from "../types";
import { NAV_ITEMS } from "../router";

export interface LayoutProps {
  hash: string;
  catalog: Catalog | null;
  progress: ProgressData | null;
  dark: boolean;
  onToggleDark: () => void;
  query: string;
  onSearch: (val: string) => void;
  onClearSearch: () => void;
  searchRef: React.RefObject<HTMLInputElement | null>;
  mobileNav: boolean;
  onSetMobileNav: (open: boolean) => void;
  onMainClick: (e: React.MouseEvent) => void;
  children: React.ReactNode;
}

export const Layout: React.FC<LayoutProps> = ({
  hash,
  catalog,
  progress,
  dark,
  onToggleDark,
  query,
  onSearch,
  onClearSearch,
  searchRef,
  mobileNav,
  onSetMobileNav,
  onMainClick,
  children,
}) => (
  <div className="min-h-screen bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100 font-sans">
    <aside
      className={`fixed inset-y-0 left-0 z-40 w-60 border-r border-slate-200/80 dark:border-slate-800 bg-white dark:bg-slate-900 flex flex-col transition-transform lg:translate-x-0 ${
        mobileNav ? "translate-x-0" : "-translate-x-full"
      }`}
    >
      <div className="px-5 py-5 border-b border-slate-100 dark:border-slate-800 flex items-center justify-between">
        <div className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-blue-600 to-indigo-600 text-white font-bold text-xs flex items-center justify-center shadow-sm">
            RTC
          </div>
          <div>
            <div className="font-bold text-sm leading-tight">实时通信学习台</div>
            <div className="text-[11px] text-slate-400 mt-0.5">本地只读知识库</div>
          </div>
        </div>
        <button
          onClick={() => onSetMobileNav(false)}
          className="lg:hidden p-1 text-slate-400 hover:text-slate-600 dark:hover:text-slate-200"
          aria-label="关闭菜单"
        >
          <X size={18} />
        </button>
      </div>
      <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1">
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          const active = item.match(hash);
          return (
            <a
              key={item.hash}
              href={item.hash}
              onClick={() => onSetMobileNav(false)}
              className={`flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition ${
                active
                  ? "bg-blue-50 dark:bg-blue-950/70 text-blue-700 dark:text-blue-300 shadow-sm"
                  : "text-slate-600 dark:text-slate-400 hover:bg-slate-50 dark:hover:bg-slate-800/70"
              }`}
            >
              <Icon size={17} className={active ? "text-blue-600 dark:text-blue-400" : "text-slate-400"} />
              {item.label}
            </a>
          );
        })}
      </nav>
      <div className="px-5 py-4 border-t border-slate-100 dark:border-slate-800 text-[11px] text-slate-400 space-y-1">
        {catalog && <div>{catalog.counts.all} 篇可查阅 · 概念 {catalog.counts.concept} 篇</div>}
        <div>进度仅保存在本机</div>
      </div>
    </aside>

    {mobileNav && (
      <div
        className="fixed inset-0 bg-black/40 z-30 lg:hidden"
        onClick={() => onSetMobileNav(false)}
        aria-hidden="true"
      />
    )}

    <div className="lg:pl-60 flex flex-col min-h-screen">
      <header className="sticky top-0 z-20 bg-slate-50/85 dark:bg-slate-950/85 backdrop-blur border-b border-slate-200/70 dark:border-slate-800/80">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-3 flex items-center justify-between gap-3">
          <div className="flex items-center gap-2.5 flex-1 max-w-lg min-w-0">
            <button
              onClick={() => onSetMobileNav(true)}
              className="lg:hidden p-2 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 shrink-0"
              aria-label="打开菜单"
            >
              <Menu size={17} />
            </button>
            <div className="relative flex-1 min-w-0">
              <Search size={15} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400" />
              <input
                ref={searchRef}
                value={query}
                onChange={(e) => onSearch(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Escape") {
                    onClearSearch();
                    (e.target as HTMLInputElement).blur();
                  }
                }}
                placeholder="搜索概念、课程、实验或算法题…"
                className="w-full rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 pl-10 pr-9 py-2 text-sm outline-none focus:border-blue-400 focus:ring-4 focus:ring-blue-500/10 transition"
              />
              <kbd className="hidden sm:block absolute right-3 top-1/2 -translate-y-1/2 text-[10px] font-mono px-1.5 py-0.5 rounded border border-slate-200 dark:border-slate-700 text-slate-400">
                /
              </kbd>
            </div>
          </div>
          <div className="flex items-center gap-2 shrink-0">
            {progress?.available && (
              <span className="hidden md:inline-flex items-center gap-1.5 text-xs font-medium text-emerald-700 dark:text-emerald-300 bg-emerald-50 dark:bg-emerald-950/50 border border-emerald-200/70 dark:border-emerald-900/60 px-3 py-1.5 rounded-full">
                已通过 {progress.solved_ids.length} 题
              </span>
            )}
            <button
              onClick={onToggleDark}
              className="p-2.5 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-600 dark:text-slate-300 hover:border-blue-300 dark:hover:border-blue-700 transition"
              title="切换明暗主题"
              aria-label="切换明暗主题"
            >
              {dark ? <Sun size={17} /> : <Moon size={17} />}
            </button>
          </div>
        </div>
      </header>

      <main className="flex-1 px-4 sm:px-6 lg:px-8 py-6 lg:py-7" onClick={onMainClick}>
        <div className="max-w-7xl mx-auto">{children}</div>
      </main>
    </div>
  </div>
);
