import {
  LayoutDashboard,
  Home,
  Compass,
  Gamepad2,
  LayoutGrid,
  BookMarked,
  FlaskConical,
  Repeat2,
  Code2,
  type LucideIcon,
} from "lucide-react";

export interface NavItem {
  hash: string;
  label: string;
  icon: LucideIcon;
  match: (hash: string) => boolean;
}

export const NAV_ITEMS: NavItem[] = [
  {
    hash: "#/dashboard",
    label: "进度看板",
    icon: LayoutDashboard,
    match: (h) => h === "#/dashboard" || h === "#" || h === "",
  },
  {
    hash: "#/home",
    label: "学习首页",
    icon: Home,
    match: (h) => h === "#/home",
  },
  {
    hash: "#/beginner",
    label: "零基础路线",
    icon: Compass,
    match: (h) => h === "#/beginner",
  },
  {
    hash: "#/playground",
    label: "互动闯关",
    icon: Gamepad2,
    match: (h) => h.startsWith("#/playground"),
  },
  {
    hash: "#/topics",
    label: "专题与语言",
    icon: LayoutGrid,
    match: (h) => h.startsWith("#/topic") || h.startsWith("#/lang-topic"),
  },
  {
    hash: "#/concepts",
    label: "概念查找",
    icon: BookMarked,
    match: (h) => h === "#/concepts",
  },
  {
    hash: "#/experiments",
    label: "工程实验",
    icon: FlaskConical,
    match: (h) => h === "#/experiments",
  },
  {
    hash: "#/review",
    label: "基础复习",
    icon: Repeat2,
    match: (h) => h.startsWith("#/review"),
  },
  {
    hash: "#/algorithms",
    label: "算法训练",
    icon: Code2,
    match: (h) => h === "#/algorithms",
  },
];

export const ROUTE_PREFIXES = {
  playground: "#/playground/",
  langTopic: "#/lang-topic/",
  topic: "#/topic/",
  reviewGroup: "#/review-group/",
  doc: "#/doc/",
  search: "#/search/",
} as const;

export type AppRoute =
  | { name: "dashboard" }
  | { name: "home" }
  | { name: "beginner" }
  | { name: "playground"; tab?: string; target?: string }
  | { name: "topics" }
  | { name: "lang-topic"; id: string }
  | { name: "topic"; id: string }
  | { name: "concepts" }
  | { name: "experiments" }
  | { name: "review" }
  | { name: "review-group"; id: string }
  | { name: "algorithms" }
  | { name: "doc"; path: string }
  | { name: "search"; query: string }
  | { name: "not-found" };

export function safeDecode(value: string): string {
  try {
    return decodeURIComponent(value);
  } catch {
    return value;
  }
}

export function parseRoute(rawHash: string): AppRoute {
  const hash = rawHash || "#/dashboard";
  if (hash === "#/dashboard" || hash === "#" || hash === "") return { name: "dashboard" };
  if (hash === "#/home") return { name: "home" };
  if (hash === "#/beginner") return { name: "beginner" };
  if (hash === "#/playground") return { name: "playground" };
  if (hash.startsWith(ROUTE_PREFIXES.playground)) {
    const rest = hash.slice(ROUTE_PREFIXES.playground.length);
    const [tab, target] = rest.split("/");
    return { name: "playground", tab: safeDecode(tab || ""), target: target ? safeDecode(target) : undefined };
  }
  if (hash === "#/topics") return { name: "topics" };
  if (hash.startsWith(ROUTE_PREFIXES.langTopic)) {
    return { name: "lang-topic", id: safeDecode(hash.slice(ROUTE_PREFIXES.langTopic.length)) };
  }
  if (hash.startsWith(ROUTE_PREFIXES.topic)) {
    return { name: "topic", id: safeDecode(hash.slice(ROUTE_PREFIXES.topic.length)) };
  }
  if (hash === "#/concepts") return { name: "concepts" };
  if (hash === "#/experiments") return { name: "experiments" };
  if (hash === "#/review") return { name: "review" };
  if (hash.startsWith(ROUTE_PREFIXES.reviewGroup)) {
    return { name: "review-group", id: safeDecode(hash.slice(ROUTE_PREFIXES.reviewGroup.length)) };
  }
  if (hash === "#/algorithms") return { name: "algorithms" };
  if (hash.startsWith(ROUTE_PREFIXES.doc)) {
    return { name: "doc", path: safeDecode(hash.slice(ROUTE_PREFIXES.doc.length)) };
  }
  if (hash === "#/search") return { name: "search", query: "" };
  if (hash.startsWith(ROUTE_PREFIXES.search)) {
    return { name: "search", query: safeDecode(hash.slice(ROUTE_PREFIXES.search.length)) };
  }
  return { name: "not-found" };
}
