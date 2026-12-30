import React, { useCallback, useEffect, useRef, useState } from "react";
import { LayoutDashboard, Home, Compass, LayoutGrid, BookMarked, FlaskConical, Repeat2, Code2, Search, Sun, Moon, Menu, X } from "lucide-react";
import type { Catalog, ProgressData } from "./types";
import { fetchCatalog, fetchProgress } from "./api";
import { DashboardPage } from "./pages/DashboardPage";
import { AlgorithmsPage } from "./pages/AlgorithmsPage";
import { HomePage, BeginnerPage, TopicsPage, TopicDetailPage, LanguageTopicDetailPage, ConceptsPage, ExperimentsPage, ReviewPage, ReviewGroupPage, SearchPage } from "./pages/BrowsePages";
import { DocPage } from "./pages/DocPage";

const progressKey = "rtc-study-progress-v1";
const readLocal = (): Record<string, boolean> => {
  try { return JSON.parse(localStorage.getItem(progressKey) || "{}"); } catch { return {}; }
};

const navItems = [
  { hash: "#/dashboard", label: "进度看板", icon: LayoutDashboard, match: (h: string) => h === "#/dashboard" || h === "#" || h === "" },
  { hash: "#/home", label: "学习首页", icon: Home, match: (h: string) => h === "#/home" },
  { hash: "#/beginner", label: "零基础路线", icon: Compass, match: (h: string) => h === "#/beginner" },
  { hash: "#/topics", label: "专题与语言", icon: LayoutGrid, match: (h: string) => h.startsWith("#/topic") || h.startsWith("#/lang-topic") },
  { hash: "#/concepts", label: "概念查找", icon: BookMarked, match: (h: string) => h === "#/concepts" },
  { hash: "#/experiments", label: "工程实验", icon: FlaskConical, match: (h: string) => h === "#/experiments" },
  { hash: "#/review", label: "基础复习", icon: Repeat2, match: (h: string) => h.startsWith("#/review") },
  { hash: "#/algorithms", label: "算法训练", icon: Code2, match: (h: string) => h === "#/algorithms" },
];

export const App: React.FC = () => {
  const [hash, setHash] = useState(location.hash || "#/dashboard");
  const [catalog, setCatalog] = useState<Catalog | null>(null);
  const [progress, setProgress] = useState<ProgressData | null>(null);
  const [dark, setDark] = useState(() => localStorage.getItem("rtc-study-theme") === "dark");
  const [query, setQuery] = useState("");
  const [doneMap, setDoneMap] = useState<Record<string, boolean>>(readLocal);
  const [refreshing, setRefreshing] = useState(false);
  const [mobileNav, setMobileNav] = useState(false);
  const searchRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    fetchCatalog().then(setCatalog);
    fetchProgress().then(setProgress).catch(() => setProgress(null));
  }, []);

  useEffect(() => {
    const onHash = () => {
      setHash(location.hash || "#/dashboard");
      setMobileNav(false);
      window.scrollTo(0, 0);
    };
    window.addEventListener("hashchange", onHash);
    return () => window.removeEventListener("hashchange", onHash);
  }, []);

  useEffect(() => {
    document.documentElement.classList.toggle("dark", dark);
    localStorage.setItem("rtc-study-theme", dark ? "dark" : "light");
  }, [dark]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "/" && !["INPUT", "TEXTAREA"].includes((e.target as HTMLElement)?.tagName)) {
        e.preventDefault();
        searchRef.current?.focus();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const toggleDone = useCallback((p: string) => {
    setDoneMap((prev) => {
      const next = { ...prev, [p]: !prev[p] };
      localStorage.setItem(progressKey, JSON.stringify(next));
      return next;
    });
  }, []);

  const openDoc = useCallback((path: string) => {
    const enc = encodeURIComponent(path);
    location.hash = `#/doc/${enc}`;
    setHash(location.hash);
  }, []);

  const go = useCallback((h: string) => { location.hash = h; }, []);

  const findWiki = useCallback((target: string) => {
    if (!catalog) return;
    const clean = decodeURIComponent(target).replace(/\.md$/, "").trim();
    const exact = catalog.documents.find((d) => d.path === clean || d.path === clean + ".md" || d.path.endsWith("/" + clean + ".md"));
    const byTitle = exact || catalog.documents.find((d) => d.title === clean || clean.endsWith(d.title) || d.title.startsWith(clean));
    if (byTitle) openDoc(byTitle.path);
    else {
      setQuery(clean);
      location.hash = `#/search/${encodeURIComponent(clean)}`;
    }
  }, [catalog, openDoc]);

  const onMainClick = (e: React.MouseEvent) => {
    const target = e.target as HTMLElement;
    const wiki = target.closest("[data-wiki]") as HTMLElement | null;
    if (wiki) {
      e.preventDefault();
      findWiki(wiki.getAttribute("data-wiki") || "");
      return;
    }
    const copyBtn = target.closest(".copy-code-btn") as HTMLButtonElement | null;
    if (copyBtn) {
      e.preventDefault();
      const code = copyBtn.getAttribute("data-code") || "";
      navigator.clipboard?.writeText(code);
      const old = copyBtn.textContent;
      copyBtn.textContent = "已复制 ✓";
      setTimeout(() => { copyBtn.textContent = old; }, 1400);
    }
  };

  const refreshProgress = async () => {
    setRefreshing(true);
    try { setProgress(await fetchProgress()); } finally { setRefreshing(false); }
  };

  let page: React.ReactNode = <div className="py-20 text-center text-sm text-slate-400">{catalog ? "页面不存在" : "正在加载学习路线…"}</div>;
  if (catalog) {
    if (hash === "#/dashboard" || hash === "#" || hash === "") page = <DashboardPage progress={progress} onOpenDoc={openDoc} onRefresh={refreshProgress} refreshing={refreshing} />;
    else if (hash === "#/home") page = <HomePage catalog={catalog} progress={progress} onOpenDoc={openDoc} go={go} />;
    else if (hash === "#/beginner") page = <BeginnerPage route={catalog.beginner_route} doneMap={doneMap} onToggle={toggleDone} onOpenDoc={openDoc} />;
    else if (hash === "#/topics") page = <TopicsPage catalog={catalog} onOpenDoc={openDoc} />;
    else if (hash.startsWith("#/lang-topic/")) page = <LanguageTopicDetailPage id={hash.slice("#/lang-topic/".length)} catalog={catalog} doneMap={doneMap} onToggle={toggleDone} onOpenDoc={openDoc} />;
    else if (hash.startsWith("#/topic/")) page = <TopicDetailPage id={hash.slice(8)} catalog={catalog} onOpenDoc={openDoc} />;
    else if (hash === "#/concepts") page = <ConceptsPage catalog={catalog} onOpenDoc={openDoc} />;
    else if (hash === "#/experiments") page = <ExperimentsPage catalog={catalog} onOpenDoc={openDoc} />;
    else if (hash === "#/review") page = <ReviewPage catalog={catalog} onOpenDoc={openDoc} />;
    else if (hash.startsWith("#/review-group/")) page = <ReviewGroupPage id={hash.slice(14)} catalog={catalog} onOpenDoc={openDoc} />;
    else if (hash === "#/algorithms") page = <AlgorithmsPage catalog={catalog} progress={progress} onOpenDoc={openDoc} />;
    else if (hash.startsWith("#/doc/")) {
      page = <DocPage path={decodeURIComponent(hash.slice(6))} catalog={catalog} onOpenDoc={openDoc} doneMap={doneMap} onToggleDone={toggleDone} />;
    } else if (hash.startsWith("#/search")) {
      const q = query || (hash.includes("/") ? decodeURIComponent(hash.split("/").slice(2).join("/")) : "");
      page = <SearchPage query={q} catalog={catalog} onOpenDoc={openDoc} />;
    }
  }

  const onSearch = (val: string) => {
    setQuery(val);
    if (val.trim()) location.hash = `#/search/${encodeURIComponent(val.trim())}`;
  };

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100 font-sans">
      <aside className={`fixed inset-y-0 left-0 z-40 w-60 border-r border-slate-200/80 dark:border-slate-800 bg-white dark:bg-slate-900 flex flex-col transition-transform lg:translate-x-0 ${mobileNav ? "translate-x-0" : "-translate-x-full"}`}>
        <div className="px-5 py-5 border-b border-slate-100 dark:border-slate-800 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-blue-600 to-indigo-600 text-white font-bold text-xs flex items-center justify-center shadow-sm">RTC</div>
            <div>
              <div className="font-bold text-sm leading-tight">实时通信学习台</div>
              <div className="text-[11px] text-slate-400 mt-0.5">本地只读知识库</div>
            </div>
          </div>
          <button onClick={() => setMobileNav(false)} className="lg:hidden p-1 text-slate-400"><X size={18} /></button>
        </div>
        <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1">
          {navItems.map((item) => {
            const Icon = item.icon;
            const active = item.match(hash);
            return (
              <a key={item.hash} href={item.hash} onClick={() => setMobileNav(false)} className={`flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition ${active ? "bg-blue-50 dark:bg-blue-950/70 text-blue-700 dark:text-blue-300 shadow-sm" : "text-slate-600 dark:text-slate-400 hover:bg-slate-50 dark:hover:bg-slate-800/70"}`}>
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
      {mobileNav && <div className="fixed inset-0 bg-black/30 z-30 lg:hidden" onClick={() => setMobileNav(false)} />}

      <div className="lg:pl-60 flex flex-col min-h-screen">
        <header className="sticky top-0 z-20 bg-slate-50/85 dark:bg-slate-950/85 backdrop-blur border-b border-slate-200/70 dark:border-slate-800/80 px-4 sm:px-8 py-3 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3 flex-1 max-w-lg">
            <button onClick={() => setMobileNav(true)} className="lg:hidden p-2 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900"><Menu size={17} /></button>
            <div className="relative flex-1">
              <Search size={15} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400" />
              <input
                ref={searchRef}
                value={query}
                onChange={(e) => onSearch(e.target.value)}
                onKeyDown={(e) => { if (e.key === "Escape") { setQuery(""); (e.target as HTMLInputElement).blur(); } }}
                placeholder="搜索概念、课程、实验或算法题…"
                className="w-full rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 pl-10 pr-10 py-2 text-sm outline-none focus:border-blue-400 focus:ring-4 focus:ring-blue-500/10 transition"
              />
              <kbd className="hidden sm:block absolute right-3 top-1/2 -translate-y-1/2 text-[10px] font-mono px-1.5 py-0.5 rounded border border-slate-200 dark:border-slate-700 text-slate-400">/</kbd>
            </div>
          </div>
          <div className="flex items-center gap-2">
            {progress && (
              <span className="hidden md:inline-flex items-center gap-1.5 text-xs font-medium text-emerald-700 dark:text-emerald-300 bg-emerald-50 dark:bg-emerald-950/50 px-3 py-1.5 rounded-full">
                已通过 {progress.solved_ids.length} 题
              </span>
            )}
            <button onClick={() => setDark(!dark)} className="p-2.5 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-600 dark:text-slate-300 hover:border-blue-300 transition" title="切换明暗主题">
              {dark ? <Sun size={17} /> : <Moon size={17} />}
            </button>
          </div>
        </header>

        <main className="flex-1 px-4 sm:px-8 py-7" onClick={onMainClick}>
          {page}
        </main>
      </div>
    </div>
  );
};
