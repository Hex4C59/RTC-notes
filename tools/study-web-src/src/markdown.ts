import { marked } from "marked";

let headingCounter = 0;

export function escapeHtml(s: string): string {
  return String(s ?? "").replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" } as Record<string, string>)[c]!
  );
}

function stripMd(s: string): string {
  return s.replace(/`([^`]+)`/g, "$1").replace(/\*\*([^*]+)\*\*/g, "$1").replace(/\*([^*]+)\*/g, "$1").replace(/\[\[([^\]|]+\|)?([^\]]+)\]\]/g, "$2").trim();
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

const renderer: any = {
  code(token: any) {
    const lang = (token.lang || "code").trim().split(/\s+/)[0];
    const raw = token.text || "";
    if (lang === "algo-demo") {
      const id = raw.trim().split(/\s+/)[0] || "";
      if (/^[A-Za-z0-9_-]+$/.test(id)) {
        return `<div class="algo-demo-wrap my-5 rounded-2xl border border-slate-200 dark:border-slate-800 bg-slate-50/60 dark:bg-slate-950/40 overflow-hidden"><div class="flex flex-wrap items-center justify-between gap-2 px-4 py-2.5 border-b border-slate-200 dark:border-slate-800 text-xs"><span class="font-semibold text-slate-700 dark:text-slate-200">动画演示 · 可切换示例、自定义输入或单步查看</span><a href="/lessons/algo-demos/${id}.html" target="_blank" rel="noopener" class="!no-underline text-blue-600 dark:text-blue-400 hover:underline font-medium">新窗口打开 ↗</a></div><iframe src="/lessons/algo-demos/${id}.html" class="algo-demo-frame w-full block border-0 bg-transparent" style="min-height:520px" loading="lazy" title="力扣 ${escapeHtml(id)} 动画演示"></iframe></div>`;
      }
    }
    return `<div class="my-4 rounded-xl overflow-hidden border border-slate-700/60 bg-slate-900"><div class="flex items-center justify-between px-4 py-2 bg-slate-800/90 text-xs text-slate-300 font-mono"><span>${escapeHtml(lang)}</span><button type="button" class="copy-code-btn px-2 py-0.5 rounded bg-slate-700/70 hover:bg-slate-600 text-slate-200 transition" data-code="${escapeHtml(raw)}">复制</button></div><pre class="!my-0 !rounded-none !bg-slate-900 overflow-x-auto p-4 text-[13px] leading-6 text-slate-100"><code>${escapeHtml(raw)}</code></pre></div>`;
  },
  heading(this: any, token: any) {
    const id = `h-${headingCounter++}`;
    const html = marked.parseInline(token.text) as string;
    return `<h${token.depth} id="${id}">${html}</h${token.depth}>`;
  },
  image(token: any) {
    const src = resolveAsset(currentDocPath, token.href || "");
    return `<img src="${escapeHtml(src)}" alt="${escapeHtml(token.text || "")}" loading="lazy" />`;
  },
};

let currentDocPath = "";

const wikiExtension = {
  name: "obsidianWiki",
  level: "inline",
  start(src: string) { return src.indexOf("[["); },
  tokenizer(src: string) {
    const m = /^\[\[([^\]|]+)(?:\|([^\]]+))?\]\]/.exec(src);
    if (m) {
      return { type: "obsidianWiki", raw: m[0], target: m[1].trim(), label: (m[2] || m[1].split("/").pop() || m[1]).replace(/\.md$/, "").trim() };
    }
  },
  renderer(token: any) {
    return `<a href="#wiki" class="wiki-link" data-wiki="${escapeHtml(token.target)}">${escapeHtml(token.label)}</a>`;
  },
};

const calloutExtension = {
  name: "obsidianCallout",
  level: "block",
  start(src: string) {
    const m = src.match(/^>\s*\[!/m);
    return m ? m.index : undefined;
  },
  tokenizer(this: any, src: string) {
    if (!src.startsWith(">")) return;
    const lines = src.split("\n");
    const first = lines[0].match(/^>\s*\[!([A-Za-z]+)\]([+-])?\s*(.*)$/);
    if (!first) return;
    const bodyLines: string[] = [];
    let consumed = 1;
    for (let i = 1; i < lines.length; i++) {
      const l = lines[i];
      // 同级的新 callout 头（> [!type]）应结束当前 callout，不能被合并进来
      if (/^>\s*\[/i.test(l) && /^>\s*\[![A-Za-z]/i.test(l)) break;
      if (!l.trim()) {
        const nextNonEmpty = lines.slice(i + 1).find((x) => x.trim() !== "");
        if (nextNonEmpty && nextNonEmpty.startsWith(">") && !/^>\s*\[![A-Za-z]/i.test(nextNonEmpty)) {
          bodyLines.push(""); consumed = i + 1; continue;
        }
        break;
      }
      if (l.startsWith(">")) { bodyLines.push(l.replace(/^>\s?/, "")); consumed = i + 1; continue; }
      break;
    }
    const kind = first[1].toLowerCase();
    const collapsed = first[2] === "-";
    const foldable = first[2] === "+" || first[2] === "-";
    const title = first[3].trim() || kind.toUpperCase();
    const inner = marked.parse(bodyLines.join("\n"), { async: false }) as string;
    const titleHtml = marked.parseInline(title, { async: false }) as string;
    const cls = `callout-box callout-${kind}`;
    let html = "";
    if (foldable) {
      html = `<details class="${cls}"${collapsed ? "" : " open"}><summary class="callout-summary">${titleHtml}</summary><div class="callout-content">${inner}</div></details>\n`;
    } else {
      html = `<div class="${cls}"><div class="callout-summary !cursor-default">${titleHtml}</div><div class="callout-content">${inner}</div></div>\n`;
    }
    return { type: "obsidianCallout", raw: lines.slice(0, consumed).join("\n"), html };
  },
  renderer(token: any) {
    return token.html;
  },
};

marked.use({ renderer, extensions: [wikiExtension, calloutExtension] as any });

export interface TocItem { level: number; text: string; id: string; }

export function renderMarkdown(content: string, docPath: string, demoId?: string | null): { html: string; toc: TocItem[] } {
  currentDocPath = docPath;
  headingCounter = 0;
  // 页面顶部已渲染 H1 标题，去掉正文首个重复的 H1；支持 Obsidian ![[图片]] 嵌入。
  let body = content
    .replace(/^\uFEFF?\s*#\s+[^\n]+\n+/, "")
    .replace(/!\[\[([^\]|]+)(?:\|[^\]]*)?\]\]/g, (_, p) => `![](${p})`);

  // 若该题已有生成的动画文件且笔记未手动写 ```algo-demo 占位，自动插入到「独立思考」解法部分开头
  if (demoId && !body.includes("algo-demo")) {
    const fence = "```algo-demo\n" + demoId + "\n```";
    const lines = body.split("\n");
    const hi = lines.findIndex((l) => /^##\s+(独立思考|解法)/.test(l));
    if (hi >= 0) {
      let pos = hi + 1;
      while (pos < lines.length && lines[pos].trim() === "") pos++;
      while (pos < lines.length && lines[pos].trim() !== "" && !lines[pos].trim().startsWith(">") && !lines[pos].trim().startsWith("#")) pos++;
      lines.splice(pos, 0, "", fence, "");
      body = lines.join("\n");
    } else {
      body = fence + "\n\n" + body;
    }
  }

  const html = marked.parse(body, { async: false, gfm: true, breaks: false }) as string;

  const toc: TocItem[] = [];
  let idx = 0;
  let inCode = false;
  for (const line of body.replace(/\r/g, "").split("\n")) {
    if (line.trim().startsWith("```")) { inCode = !inCode; continue; }
    if (inCode) continue;
    const m = line.match(/^(#{1,6})\s+(.+?)\s*$/);
    if (m) {
      const depth = m[1].length;
      if (depth === 2 || depth === 3) toc.push({ level: depth, text: stripMd(m[2]), id: `h-${idx}` });
      idx++;
    }
  }
  return { html, toc };
}
