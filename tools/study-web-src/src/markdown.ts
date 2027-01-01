import { Marked, type RendererObject, type TokenizerAndRendererExtension } from "marked";

export interface TocItem {
  level: number;
  text: string;
  id: string;
}

export function escapeHtml(s: string): string {
  return String(s ?? "").replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" } as Record<string, string>)[c]!
  );
}

function stripMd(s: string): string {
  return s
    .replace(/`([^`]+)`/g, "$1")
    .replace(/\*\*([^*]+)\*\*/g, "$1")
    .replace(/\*([^*]+)\*/g, "$1")
    .replace(/\[\[([^\]|]+\|)?([^\]]+)\]\]/g, "$2")
    .trim();
}

function resolveAsset(docPath: string, src: string): string {
  if (/^(https?:|data:|\/asset)/i.test(src)) return src;
  const base = docPath.split("/").slice(0, -1).join("/");
  const parts = (base ? base.split("/") : []).concat(src.split("/"));
  const out: string[] = [];
  for (const p of parts) {
    if (!p || p === ".") continue;
    if (p === "..") out.pop();
    else out.push(p);
  }
  return `/asset?path=${encodeURIComponent(out.join("/"))}`;
}

function createWikiExtension(): TokenizerAndRendererExtension {
  return {
    name: "obsidianWiki",
    level: "inline",
    start(src: string) {
      return src.indexOf("[[");
    },
    tokenizer(src: string) {
      const m = /^\[\[([^\]|]+)(?:\|([^\]]+))?\]\]/.exec(src);
      if (m) {
        return {
          type: "obsidianWiki",
          raw: m[0],
          target: m[1].trim(),
          label: (m[2] || m[1].split("/").pop() || m[1]).replace(/\.md$/, "").trim(),
        };
      }
      return undefined;
    },
    renderer(token) {
      const target = String(token.target ?? "");
      const label = String(token.label ?? "");
      return `<a href="#wiki" class="wiki-link" data-wiki="${escapeHtml(target)}">${escapeHtml(label)}</a>`;
    },
  };
}

function createCalloutExtension(
  instance: Marked,
  onEnter: () => void,
  onExit: () => void
): TokenizerAndRendererExtension {
  return {
    name: "obsidianCallout",
    level: "block",
    start(src: string) {
      const m = src.match(/^>\s*\[!/m);
      return m ? m.index : undefined;
    },
    tokenizer(src: string) {
      if (!src.startsWith(">")) return undefined;
      const lines = src.split("\n");
      const first = lines[0].match(/^>\s*\[!([A-Za-z]+)\]([+-])?\s*(.*)$/);
      if (!first) return undefined;
      const bodyLines: string[] = [];
      let consumed = 1;
      for (let i = 1; i < lines.length; i++) {
        const l = lines[i];
        // 同级的新 callout 头（> [!type]）应结束当前 callout，不能被合并进来
        if (/^>\s*\[![A-Za-z]/i.test(l)) break;
        if (!l.trim()) {
          const nextNonEmpty = lines.slice(i + 1).find((x) => x.trim() !== "");
          if (nextNonEmpty && nextNonEmpty.startsWith(">") && !/^>\s*\[![A-Za-z]/i.test(nextNonEmpty)) {
            bodyLines.push("");
            consumed = i + 1;
            continue;
          }
          break;
        }
        if (l.startsWith(">")) {
          bodyLines.push(l.replace(/^>\s?/, ""));
          consumed = i + 1;
          continue;
        }
        break;
      }
      const kind = first[1].toLowerCase();
      const collapsed = first[2] === "-";
      const foldable = first[2] === "+" || first[2] === "-";
      const title = first[3].trim() || kind.toUpperCase();
      onEnter();
      let inner = "";
      let titleHtml = "";
      try {
        inner = instance.parse(bodyLines.join("\n"), { async: false }) as string;
        titleHtml = instance.parseInline(title, { async: false }) as string;
      } finally {
        onExit();
      }
      const cls = `callout-box callout-${kind}`;
      const html = foldable
        ? `<details class="${cls}"${collapsed ? "" : " open"}><summary class="callout-summary">${titleHtml}</summary><div class="callout-content">${inner}</div></details>\n`
        : `<div class="${cls}"><div class="callout-summary !cursor-default">${titleHtml}</div><div class="callout-content">${inner}</div></div>\n`;
      return { type: "obsidianCallout", raw: lines.slice(0, consumed).join("\n"), html };
    },
    renderer(token) {
      return String(token.html ?? "");
    },
  };
}

function createMarkdownParser(docPath: string, toc: TocItem[]): Marked {
  let headingCounter = 0;
  let inCalloutDepth = 0;

  const instance = new Marked({ gfm: true, breaks: false });

  const renderer: RendererObject = {
    code({ lang, text }) {
      const cleanLang = (lang || "code").trim().split(/\s+/)[0];
      const raw = text || "";
      if (cleanLang === "algo-demo") {
        const id = raw.trim().split(/\s+/)[0] || "";
        if (/^[A-Za-z0-9_-]+$/.test(id)) {
          return `<div class="algo-demo-wrap my-5 rounded-2xl border border-slate-200 dark:border-slate-800 bg-slate-50/60 dark:bg-slate-950/40 overflow-hidden"><div class="flex flex-wrap items-center justify-between gap-2 px-4 py-2.5 border-b border-slate-200 dark:border-slate-800 text-xs"><span class="font-semibold text-slate-700 dark:text-slate-200">动画演示 · 可切换示例、自定义输入或单步查看</span><a href="/lessons/algo-demos/${id}.html" target="_blank" rel="noopener" class="!no-underline text-blue-600 dark:text-blue-400 hover:underline font-medium">新窗口打开 ↗</a></div><iframe src="/lessons/algo-demos/${id}.html" class="algo-demo-frame w-full block border-0 bg-transparent" style="min-height:520px" loading="lazy" title="力扣 ${escapeHtml(id)} 动画演示"></iframe></div>`;
        }
      }
      if (cleanLang === "media-demo") {
        const id = raw.trim().split(/\s+/)[0] || "";
        if (/^[A-Za-z0-9_-]+$/.test(id)) {
          return `<div class="media-demo-wrap my-5 rounded-2xl border border-blue-200/80 dark:border-blue-900/60 bg-blue-50/30 dark:bg-slate-950/50 overflow-hidden"><div class="flex flex-wrap items-center justify-between gap-2 px-4 py-2.5 border-b border-blue-200/70 dark:border-blue-900/60 text-xs"><span class="font-semibold text-blue-700 dark:text-blue-300">动态图演示 · 可播放、单步或拖动滑块观察变化</span><a href="/lessons/demos/${id}.html" target="_blank" rel="noopener" class="!no-underline text-blue-600 dark:text-blue-400 hover:underline font-medium">新窗口打开 ↗</a></div><iframe src="/lessons/demos/${id}.html" class="media-demo-frame w-full block border-0 bg-transparent" style="min-height:460px" loading="lazy" title="${escapeHtml(id)} 动态图演示"></iframe></div>`;
        }
      }
      if (cleanLang === "mermaid") {
        const encoded = encodeURIComponent(raw);
        return `<div class="mermaid-block my-5 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/70 overflow-hidden" data-mermaid="${encoded}"><div class="flex items-center justify-between gap-2 px-4 py-2 border-b border-slate-100 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-900 text-xs text-slate-500 dark:text-slate-400"><span class="font-semibold">Mermaid 图表</span><button type="button" class="copy-code-btn px-2 py-0.5 rounded bg-slate-200/70 dark:bg-slate-800 hover:bg-slate-300/70 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 transition" data-code="${escapeHtml(raw)}">复制源码</button></div><div class="mermaid-canvas p-4 overflow-x-auto text-center text-xs text-slate-400">正在渲染图表…</div><details class="border-t border-slate-100 dark:border-slate-800 bg-slate-50/40 dark:bg-slate-950/30"><summary class="px-4 py-1.5 text-[11px] text-slate-500 dark:text-slate-400 cursor-pointer select-none">查看图表源码</summary><pre class="!my-0 !rounded-none overflow-x-auto p-4 text-[12px] leading-5"><code>${escapeHtml(raw)}</code></pre></details></div>`;
      }
      return `<div class="my-4 rounded-xl overflow-hidden border border-slate-700/60 bg-slate-900"><div class="flex items-center justify-between px-4 py-2 bg-slate-800/90 text-xs text-slate-300 font-mono"><span>${escapeHtml(cleanLang)}</span><button type="button" class="copy-code-btn px-2 py-0.5 rounded bg-slate-700/70 hover:bg-slate-600 text-slate-200 transition" data-code="${escapeHtml(raw)}">复制</button></div><pre class="!my-0 !rounded-none !bg-slate-900 overflow-x-auto p-4 text-[13px] leading-6 text-slate-100"><code>${escapeHtml(raw)}</code></pre></div>`;
    },
    heading({ depth, text }) {
      const id = `h-${headingCounter++}`;
      const html = instance.parseInline(text, { async: false }) as string;
      if (inCalloutDepth === 0 && (depth === 2 || depth === 3)) {
        toc.push({ level: depth, text: stripMd(text), id });
      }
      return `<h${depth} id="${id}">${html}</h${depth}>`;
    },
    image({ href, text }) {
      const src = resolveAsset(docPath, href || "");
      return `<img src="${escapeHtml(src)}" alt="${escapeHtml(text || "")}" loading="lazy" />`;
    },
  };

  const calloutExt = createCalloutExtension(
    instance,
    () => { inCalloutDepth++; },
    () => { inCalloutDepth--; }
  );

  instance.use({ renderer, extensions: [createWikiExtension(), calloutExt] });
  return instance;
}

export function renderMarkdown(
  content: string,
  docPath: string,
  demoId?: string | null,
  mediaDemoId?: string | null
): { html: string; toc: TocItem[] } {
  // 页面顶部已渲染 H1 标题，去掉正文首个重复的 H1；支持 Obsidian ![[图片]] 嵌入。
  let body = content
    .replace(/^\uFEFF?\s*#\s+[^\n]+\n+/, "")
    .replace(/!\[\[([^\]|]+)(?:\|[^\]]*)?\]\]/g, (_, p: string) => `![](${p})`);

  // 若该概念/课程命中交互动图清单且正文未手动写 ```media-demo，自动插入到核心机制或文档开头
  if (mediaDemoId && !body.includes("media-demo")) {
    const fence = "```media-demo\n" + mediaDemoId + "\n```";
    const lines = body.split("\n");
    const hi = lines.findIndex((l) => /^##\s+(核心机制|一句话说明|先看场景|工作流程)/.test(l));
    if (hi >= 0) {
      let pos = hi + 1;
      while (pos < lines.length && lines[pos].trim() === "") pos++;
      while (
        pos < lines.length &&
        lines[pos].trim() !== "" &&
        !lines[pos].trim().startsWith(">") &&
        !lines[pos].trim().startsWith("#")
      ) {
        pos++;
      }
      lines.splice(pos, 0, "", fence, "");
      body = lines.join("\n");
    } else {
      body = fence + "\n\n" + body;
    }
  }

  // 若该题已有生成的动画文件且笔记未手动写 ```algo-demo 占位，自动插入到「独立思考」解法部分开头
  if (demoId && !body.includes("algo-demo")) {
    const fence = "```algo-demo\n" + demoId + "\n```";
    const lines = body.split("\n");
    const hi = lines.findIndex((l) => /^##\s+(独立思考|解法)/.test(l));
    if (hi >= 0) {
      let pos = hi + 1;
      while (pos < lines.length && lines[pos].trim() === "") pos++;
      while (
        pos < lines.length &&
        lines[pos].trim() !== "" &&
        !lines[pos].trim().startsWith(">") &&
        !lines[pos].trim().startsWith("#")
      ) {
        pos++;
      }
      lines.splice(pos, 0, "", fence, "");
      body = lines.join("\n");
    } else {
      body = fence + "\n\n" + body;
    }
  }

  const toc: TocItem[] = [];
  const parser = createMarkdownParser(docPath, toc);
  const html = parser.parse(body, { async: false }) as string;
  return { html, toc };
}
