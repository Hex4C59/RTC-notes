import type { Catalog, DocPayload, InteractiveCatalog, ProgressData } from "./types";

export async function fetchCatalog(): Promise<Catalog> {
  const res = await fetch("/api/catalog");
  if (!res.ok) throw new Error("无法读取路线数据");
  return res.json();
}

export async function fetchProgress(): Promise<ProgressData> {
  const res = await fetch("/api/progress");
  if (!res.ok) throw new Error("无法读取本地进度");
  return res.json();
}

export async function fetchInteractive(): Promise<InteractiveCatalog> {
  const res = await fetch("/api/interactive");
  if (!res.ok) throw new Error("无法读取互动资源列表");
  return res.json();
}

export async function fetchDoc(path: string): Promise<DocPayload> {
  const res = await fetch(`/api/document?path=${encodeURIComponent(path)}`);
  if (!res.ok) throw new Error("暂时无法读取这篇笔记");
  return res.json();
}

export async function fetchCode(id: string): Promise<{ code: string; path: string }> {
  const res = await fetch(`/api/code?id=${encodeURIComponent(id)}`);
  if (!res.ok) throw new Error("未找到对应的本地代码文件");
  return res.json();
}
