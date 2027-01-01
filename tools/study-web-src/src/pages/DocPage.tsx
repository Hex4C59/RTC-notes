import React, { useEffect, useMemo, useState } from "react";
import { ArrowLeft, Copy, Check, BookOpen } from "lucide-react";
import type { Catalog, DocMeta, DocPayload } from "../types";
import { fetchDoc } from "../api";
import { renderMarkdown } from "../markdown";
import { kindLabel, statusLabel } from "../components/common";

export const DocPage: React.FC<{
  path: string;
  catalog: Catalog;
  onOpenDoc: (p: string) => void;
  doneMap: Record<string, boolean>;
  onToggleDone: (p: string) => void;
}> = ({ path, catalog, onOpenDoc, doneMap, onToggleDone }) => {
  const [doc, setDoc] = useState<DocPayload | null>(null);
  const [err, setErr] = useState("");
  const [copied, setCopied] = useState(false);
  const [activeHeading, setActiveHeading] = useState("");

  useEffect(() => {
    setDoc(null);
    setErr("");
    fetchDoc(path).then(setDoc).catch((e) => setErr(e.message));
  }, [path]);

  const rendered = useMemo(
    () => (doc ? renderMarkdown(doc.content, doc.path, doc.demo_id, doc.rtc_demo_id) : null),
    [doc]
  );

  // 嵌入的动画 iframe（算法动画 / RTC 动态图）自动调整高度并同步明暗主题
  useEffect(() => {
    if (!rendered) return;
    const frames = Array.from(
      document.querySelectorAll<HTMLIFrameElement>(".algo-demo-frame, .rtc-demo-frame")
    );
    if (!frames.length) return;
    const sendTheme = (f: HTMLIFrameElement) => {
      const dark = document.documentElement.classList.contains("dark");
      const msgType = f.classList.contains("rtc-demo-frame") ? "rtc-demo-theme" : "algo-demo-theme";
      try {
        f.contentWindow?.postMessage({ type: msgType, dark }, "*");
      } catch {
        /* ignore */
      }
    };
    const onMsg = (ev: MessageEvent) => {
      if (
        !ev.data ||
        (ev.data.type !== "algo-demo-height" && ev.data.type !== "rtc-demo-height") ||
        typeof ev.data.height !== "number"
      ) {
        return;
      }
      const target = frames.find((f) => f.contentWindow === ev.source);
      if (target) {
        target.style.height = `${Math.max(400, Math.ceil(ev.data.height) + 6)}px`;
      }
    };
    window.addEventListener("message", onMsg);
    const cleanups = frames.map((f) => {
      const onLoad = () => sendTheme(f);
      f.addEventListener("load", onLoad);
      return () => f.removeEventListener("load", onLoad);
    });
    const mo = new MutationObserver(() => frames.forEach(sendTheme));
    mo.observe(document.documentElement, { attributes: true, attributeFilter: ["class"] });
    return () => {
      window.removeEventListener("message", onMsg);
      cleanups.forEach((fn) => fn());
      mo.disconnect();
    };
  }, [rendered]);
  // 渲染正文中的 Mermaid 图表，并在明暗主题切换时自动重绘
  useEffect(() => {
    if (!rendered) return;
    const blocks = Array.from(document.querySelectorAll<HTMLElement>(".mermaid-block"));
    if (!blocks.length) return;
    let cancelled = false;
    let renderSeq = 0;

    const renderAll = async () => {
      const dark = document.documentElement.classList.contains("dark");
      const { default: mermaid } = await import("mermaid");
      if (cancelled) return;
      mermaid.initialize({
        startOnLoad: false,
        securityLevel: "strict",
        theme: dark ? "dark" : "default",
        fontFamily: 'system-ui, -apple-system, "Microsoft YaHei", sans-serif',
        flowchart: { useMaxWidth: false, htmlLabels: true },
        sequence: { useMaxWidth: false },
      });
      const seq = ++renderSeq;
      for (let i = 0; i < blocks.length; i++) {
        if (cancelled || seq !== renderSeq) return;
        const block = blocks[i];
        const canvas = block.querySelector<HTMLElement>(".mermaid-canvas");
        if (!canvas) continue;
        const encoded = block.getAttribute("data-mermaid") || "";
        let src = "";
        try {
          src = decodeURIComponent(encoded);
        } catch {
          src = encoded;
        }
        try {
          const id = `rtc-mermaid-${Date.now()}-${seq}-${i}`;
          const { svg } = await mermaid.render(id, src);
          if (cancelled || seq !== renderSeq) return;
          canvas.innerHTML = svg;
          canvas.classList.remove("text-xs", "text-slate-400", "text-rose-500");
        } catch (e) {
          if (cancelled || seq !== renderSeq) return;
          const msg = e instanceof Error ? e.message : String(e);
          canvas.textContent = `图表渲染失败：${msg}（可展开下方源码查看）`;
          canvas.classList.add("text-rose-500");
          const details = block.querySelector("details");
          if (details) details.open = true;
        }
      }
    };

    void renderAll();
    const mo = new MutationObserver(() => { void renderAll(); });
    mo.observe(document.documentElement, { attributes: true, attributeFilter: ["class"] });
    return () => {
      cancelled = true;
      mo.disconnect();
    };
  }, [rendered]);

  const docKind = useMemo(() => catalog.documents.find((d) => d.path === path)?.kind || doc?.meta?.kind || "", [catalog, path, doc]);

  useEffect(() => {
    if (!rendered) return;
    const els = rendered.toc.map((t) => document.getElementById(t.id)).filter(Boolean) as HTMLElement[];
    const obs = new IntersectionObserver((entries) => {
      const visible = entries.filter((e) => e.isIntersecting);
      if (visible[0]) setActiveHeading(visible[0].target.id);
    }, { rootMargin: "-80px 0px -70% 0px" });
    els.forEach((el) => obs.observe(el));
    return () => obs.disconnect();
  }, [rendered]);

  const siblings = useMemo(() => {
    const inRoute = catalog.concept_order.findIndex((x) => x.path === path);
    if (inRoute >= 0) {
      return { prev: catalog.concept_order[inRoute - 1], next: catalog.concept_order[inRoute + 1] };
    }
    return { prev: undefined as DocMeta | undefined, next: undefined as DocMeta | undefined };
  }, [catalog, path]);

  return (
    <div className="max-w-6xl mx-auto">
      <button onClick={() => { if (history.length > 1) history.back(); else location.hash = "#/dashboard"; }} className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-500 hover:text-blue-600 mb-4">
        <ArrowLeft size={14} /> 返回上一页
      </button>

      {err && <div className="rounded-2xl bg-red-50 dark:bg-red-950/40 border border-red-200 dark:border-red-900 p-6 text-sm text-red-700 dark:text-red-300">文档加载失败：{err}<div className="mt-2 text-xs opacity-80">{path}</div></div>}
      {!doc && !err && <div className="py-20 text-center text-slate-400 text-sm">正在加载笔记…</div>}

      {doc && rendered && (
        <div className="grid grid-cols-1 xl:grid-cols-[minmax(0,1fr)_230px] gap-6 items-start">
          <article className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 shadow-soft overflow-hidden">
            <header className="px-7 py-6 border-b border-slate-100 dark:border-slate-800">
              <div className="flex flex-wrap items-center gap-2 mb-3">
                <span className="rounded-md bg-blue-50 dark:bg-blue-950 text-blue-700 dark:text-blue-300 px-2.5 py-1 text-[11px] font-semibold">{kindLabel(docKind)}</span>
                {doc.meta.status && <span className="rounded-md bg-slate-100 dark:bg-slate-800 text-slate-500 dark:text-slate-400 px-2.5 py-1 text-[11px]">{statusLabel(doc.meta.status)}</span>}
              </div>
              <h1 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">{doc.title}</h1>
              <div className="mt-3 flex flex-wrap items-center justify-between gap-3">
                <span className="text-xs text-slate-400 font-mono break-all">{doc.path}</span>
                <div className="flex items-center gap-2">
                  <button
                    onClick={() => { navigator.clipboard?.writeText(doc.path); setCopied(true); setTimeout(() => setCopied(false), 1200); }}
                    className="inline-flex items-center gap-1 rounded-lg border border-slate-200 dark:border-slate-700 px-2.5 py-1.5 text-xs hover:bg-slate-50 dark:hover:bg-slate-800"
                  >
                    {copied ? <Check size={12} className="text-emerald-600" /> : <Copy size={12} />} {copied ? "已复制" : "复制路径"}
                  </button>
                  <button
                    onClick={() => onToggleDone(doc.path)}
                    className={`inline-flex items-center gap-1 rounded-lg px-2.5 py-1.5 text-xs font-medium border ${doneMap[doc.path] ? "bg-emerald-50 text-emerald-700 border-emerald-200 dark:bg-emerald-950/50 dark:border-emerald-900" : "border-slate-200 dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-800"}`}
                  >
                    <BookOpen size={12} /> {doneMap[doc.path] ? "已标记读完" : "标记已读"}
                  </button>
                </div>
              </div>
            </header>

            <div className="px-7 py-6 prose-body" dangerouslySetInnerHTML={{ __html: rendered.html }} />

            {(siblings.prev || siblings.next) && (
              <footer className="px-7 py-5 border-t border-slate-100 dark:border-slate-800 grid grid-cols-1 sm:grid-cols-2 gap-3">
                {siblings.prev ? (
                  <button onClick={() => onOpenDoc(siblings.prev!.path)} className="rounded-xl border border-slate-200 dark:border-slate-800 p-3 text-left hover:border-blue-300 transition">
                    <span className="block text-[11px] text-slate-400">← 上一篇</span>
                    <span className="text-sm font-medium line-clamp-1">{siblings.prev.title}</span>
                  </button>
                ) : <div />}
                {siblings.next ? (
                  <button onClick={() => onOpenDoc(siblings.next!.path)} className="rounded-xl border border-slate-200 dark:border-slate-800 p-3 text-right hover:border-blue-300 transition sm:col-start-2">
                    <span className="block text-[11px] text-slate-400">下一篇 →</span>
                    <span className="text-sm font-medium line-clamp-1">{siblings.next.title}</span>
                  </button>
                ) : null}
              </footer>
            )}
          </article>

          {rendered.toc.length > 0 && (
            <aside className="hidden xl:block sticky top-20 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 p-4 shadow-soft max-h-[80vh] overflow-auto">
              <p className="text-xs font-bold text-slate-500 dark:text-slate-400 mb-3">本文目录</p>
              <nav className="space-y-1">
                {rendered.toc.map((t) => (
                  <a
                    key={t.id}
                    href={`#${t.id}`}
                    onClick={(e) => {
                      e.preventDefault();
                      document.getElementById(t.id)?.scrollIntoView({ behavior: "smooth", block: "start" });
                    }}
                    className={`block text-xs leading-5 py-1 px-2 rounded-md transition ${t.level === 3 ? "pl-5" : ""} ${activeHeading === t.id ? "bg-blue-50 dark:bg-blue-950/50 text-blue-600 font-semibold" : "text-slate-500 hover:text-slate-900 dark:hover:text-slate-200"}`}
                  >
                    {t.text}
                  </a>
                ))}
              </nav>
            </aside>
          )}
        </div>
      )}
    </div>
  );
};
