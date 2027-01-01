import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { Catalog, InteractiveCatalog, ProgressData } from "./types";
import { fetchCatalog, fetchInteractive, fetchProgress } from "./api";
import { parseRoute, safeDecode } from "./router";
import { Layout } from "./components/Layout";
import { DashboardPage } from "./pages/DashboardPage";
import { AlgorithmsPage } from "./pages/AlgorithmsPage";
import { HomePage } from "./pages/HomePage";
import { BeginnerPage } from "./pages/BeginnerPage";
import { PlaygroundPage } from "./pages/PlaygroundPage";
import { LanguageTopicDetailPage, TopicDetailPage, TopicsPage } from "./pages/TopicsPage";
import { ConceptsPage, ExperimentsPage, ReviewGroupPage, ReviewPage, SearchPage } from "./pages/BrowseMiscPages";
import { DocPage } from "./pages/DocPage";
import {
  advanceReviewItem,
  applyOutcome,
  readStudyState,
  removeReviewItem,
  saveStudyState,
  type Outcome,
  type StudyState,
} from "./studyState";

const PROGRESS_KEY = "rtc-study-progress-v1";

const readLocal = (): Record<string, boolean> => {
  try {
    return JSON.parse(localStorage.getItem(PROGRESS_KEY) || "{}");
  } catch {
    return {};
  }
};

export const App: React.FC = () => {
  const [hash, setHash] = useState(location.hash || "#/dashboard");
  const [catalog, setCatalog] = useState<Catalog | null>(null);
  const [interactive, setInteractive] = useState<InteractiveCatalog | null>(null);
  const [progress, setProgress] = useState<ProgressData | null>(null);
  const [studyState, setStudyState] = useState<StudyState>(readStudyState);
  const [dark, setDark] = useState(() => localStorage.getItem("rtc-study-theme") === "dark");
  const [query, setQuery] = useState("");
  const [doneMap, setDoneMap] = useState<Record<string, boolean>>(readLocal);
  const [refreshing, setRefreshing] = useState(false);
  const [mobileNav, setMobileNav] = useState(false);
  const searchRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    fetchCatalog().then(setCatalog).catch(() => setCatalog(null));
    fetchProgress().then(setProgress).catch(() => setProgress(null));
    fetchInteractive().then(setInteractive).catch(() => setInteractive(null));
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

  const updateStudy = useCallback((updater: (prev: StudyState) => StudyState) => {
    setStudyState((prev) => {
      const next = updater(prev);
      saveStudyState(next);
      return next;
    });
  }, []);

  const handleOutcome = useCallback(
    (payload: {
      kind: "demo" | "incident";
      refId: string;
      title: string;
      outcome: Outcome;
      scenario?: string;
      wrongIdea?: string;
      truth?: string;
    }) => {
      updateStudy((prev) => applyOutcome(prev, payload));
    },
    [updateStudy]
  );

  const handleReviewDecision = useCallback(
    (key: string, passed: boolean) => updateStudy((prev) => advanceReviewItem(prev, key, passed)),
    [updateStudy]
  );

  const handleRemoveReview = useCallback(
    (key: string) => updateStudy((prev) => removeReviewItem(prev, key)),
    [updateStudy]
  );

  const goPlayground = useCallback((tab?: string, target?: string) => {
    if (!tab) location.hash = "#/playground";
    else if (!target) location.hash = `#/playground/${encodeURIComponent(tab)}`;
    else location.hash = `#/playground/${encodeURIComponent(tab)}/${encodeURIComponent(target)}`;
  }, []);

  const toggleDone = useCallback((p: string) => {
    setDoneMap((prev) => {
      const next = { ...prev, [p]: !prev[p] };
      localStorage.setItem(PROGRESS_KEY, JSON.stringify(next));
      return next;
    });
  }, []);

  const openDoc = useCallback((path: string) => {
    const nextHash = `#/doc/${encodeURIComponent(path)}`;
    location.hash = nextHash;
    setHash(nextHash);
  }, []);

  const go = useCallback((h: string) => {
    location.hash = h;
  }, []);

  const findWiki = useCallback(
    (target: string) => {
      if (!catalog) return;
      const clean = safeDecode(target).replace(/\.md$/, "").trim();
      const exact = catalog.documents.find(
        (d) => d.path === clean || d.path === clean + ".md" || d.path.endsWith("/" + clean + ".md")
      );
      const byTitle =
        exact || catalog.documents.find((d) => d.title === clean || clean.endsWith(d.title) || d.title.startsWith(clean));
      if (byTitle) openDoc(byTitle.path);
      else {
        setQuery(clean);
        location.hash = `#/search/${encodeURIComponent(clean)}`;
      }
    },
    [catalog, openDoc]
  );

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
      setTimeout(() => {
        copyBtn.textContent = old;
      }, 1400);
    }
  };

  const refreshProgress = async () => {
    setRefreshing(true);
    try {
      setProgress(await fetchProgress());
    } finally {
      setRefreshing(false);
    }
  };

  const onSearch = (val: string) => {
    setQuery(val);
    if (val.trim()) location.hash = `#/search/${encodeURIComponent(val.trim())}`;
  };

  const route = useMemo(() => parseRoute(hash), [hash]);

  let page: React.ReactNode = (
    <div className="py-20 text-center text-sm text-slate-400">{catalog ? "页面不存在" : "正在加载学习路线…"}</div>
  );

  if (catalog) {
    switch (route.name) {
      case "dashboard":
        page = (
          <DashboardPage
            progress={progress}
            interactive={interactive}
            studyState={studyState}
            onReviewDecision={handleReviewDecision}
            onRemoveReview={handleRemoveReview}
            onGoPlayground={goPlayground}
            onOpenDoc={openDoc}
            onRefresh={refreshProgress}
            refreshing={refreshing}
          />
        );
        break;
      case "playground":
        page = (
          <PlaygroundPage
            interactive={interactive}
            studyState={studyState}
            initialTab={route.tab}
            initialTarget={route.target}
            onOutcome={handleOutcome}
            onReplaceState={(next) => {
              saveStudyState(next);
              setStudyState(next);
            }}
            onOpenDoc={openDoc}
          />
        );
        break;
      case "home":
        page = <HomePage catalog={catalog} onOpenDoc={openDoc} go={go} />;
        break;
      case "beginner":
        page = (
          <BeginnerPage
            route={catalog.beginner_route}
            progress={progress}
            doneMap={doneMap}
            onToggle={toggleDone}
            onOpenDoc={openDoc}
          />
        );
        break;
      case "topics":
        page = <TopicsPage catalog={catalog} onOpenDoc={openDoc} />;
        break;
      case "lang-topic":
        page = (
          <LanguageTopicDetailPage
            id={route.id}
            catalog={catalog}
            doneMap={doneMap}
            onToggle={toggleDone}
            onOpenDoc={openDoc}
          />
        );
        break;
      case "topic":
        page = <TopicDetailPage id={route.id} catalog={catalog} onOpenDoc={openDoc} />;
        break;
      case "concepts":
        page = <ConceptsPage catalog={catalog} onOpenDoc={openDoc} />;
        break;
      case "experiments":
        page = <ExperimentsPage catalog={catalog} onOpenDoc={openDoc} />;
        break;
      case "review":
        page = <ReviewPage catalog={catalog} onOpenDoc={openDoc} />;
        break;
      case "review-group":
        page = <ReviewGroupPage id={route.id} catalog={catalog} onOpenDoc={openDoc} />;
        break;
      case "algorithms":
        page = <AlgorithmsPage catalog={catalog} progress={progress} onOpenDoc={openDoc} />;
        break;
      case "doc":
        page = (
          <DocPage
            path={route.path}
            catalog={catalog}
            onOpenDoc={openDoc}
            doneMap={doneMap}
            onToggleDone={toggleDone}
          />
        );
        break;
      case "search":
        page = <SearchPage query={query || route.query} catalog={catalog} onOpenDoc={openDoc} />;
        break;
      default:
        page = <div className="py-20 text-center text-sm text-slate-400">页面不存在</div>;
    }
  }

  return (
    <Layout
      hash={hash}
      catalog={catalog}
      progress={progress}
      dark={dark}
      onToggleDark={() => setDark((d) => !d)}
      query={query}
      onSearch={onSearch}
      onClearSearch={() => setQuery("")}
      searchRef={searchRef}
      mobileNav={mobileNav}
      onSetMobileNav={setMobileNav}
      onMainClick={onMainClick}
    >
      {page}
    </Layout>
  );
};
