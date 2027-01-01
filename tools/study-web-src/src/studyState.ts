export type ReviewLevel = 0 | 1 | 2 | 3; // 0=1天后, 1=3天后, 2=7天后, 3=已毕业
export type Outcome = "miss" | "shaky" | "solid";

export interface ReviewItem {
  key: string;
  kind: "demo" | "incident";
  refId: string;
  title: string;
  level: ReviewLevel;
  nextAt: number;
  scenario: string;
  wrongIdea: string;
  truth: string;
  updatedAt: number;
}

export interface StudyState {
  version: 1;
  demosDone: Record<string, boolean>;
  incidentsDone: Record<string, boolean>;
  reviewQueue: ReviewItem[];
}

const STORAGE_KEY = "rtc-interactive-state-v1";
const DAY_MS = 24 * 60 * 60 * 1000;
export const INTERVAL_DAYS: Record<ReviewLevel, number> = {
  0: 1,
  1: 3,
  2: 7,
  3: 0,
};

export const LEVEL_LABELS: Record<ReviewLevel, string> = {
  0: "1 天后重碰",
  1: "3 天后重碰",
  2: "7 天后重碰",
  3: "已记住",
};

export function emptyStudyState(): StudyState {
  return { version: 1, demosDone: {}, incidentsDone: {}, reviewQueue: [] };
}

export function readStudyState(): StudyState {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return emptyStudyState();
    const parsed = JSON.parse(raw) as Partial<StudyState>;
    return {
      version: 1,
      demosDone: parsed.demosDone && typeof parsed.demosDone === "object" ? parsed.demosDone : {},
      incidentsDone: parsed.incidentsDone && typeof parsed.incidentsDone === "object" ? parsed.incidentsDone : {},
      reviewQueue: Array.isArray(parsed.reviewQueue) ? parsed.reviewQueue : [],
    };
  } catch {
    return emptyStudyState();
  }
}

export function saveStudyState(state: StudyState): void {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  } catch {
    /* ignore quota errors */
  }
}

export function applyOutcome(
  prev: StudyState,
  payload: {
    kind: "demo" | "incident";
    refId: string;
    title: string;
    outcome: Outcome;
    scenario?: string;
    wrongIdea?: string;
    truth?: string;
  }
): StudyState {
  const key = `${payload.kind}:${payload.refId}`;
  const now = Date.now();
  const demosDone = { ...prev.demosDone };
  const incidentsDone = { ...prev.incidentsDone };

  if (payload.outcome === "solid") {
    if (payload.kind === "demo") demosDone[payload.refId] = true;
    else incidentsDone[payload.refId] = true;
  }

  const nextQueue = prev.reviewQueue.filter((item) => item.key !== key);
  const existing = prev.reviewQueue.find((item) => item.key === key);

  if (payload.outcome === "miss" || payload.outcome === "shaky") {
    const nextLevel: ReviewLevel = 0;
    nextQueue.unshift({
      key,
      kind: payload.kind,
      refId: payload.refId,
      title: payload.title,
      level: nextLevel,
      nextAt: now + INTERVAL_DAYS[nextLevel] * DAY_MS,
      scenario: payload.scenario?.trim() || existing?.scenario || "",
      wrongIdea: payload.wrongIdea?.trim() || existing?.wrongIdea || "",
      truth: payload.truth?.trim() || existing?.truth || "",
      updatedAt: now,
    });
  } else if (existing && existing.level < 3) {
    const bumped = (existing.level + 1) as ReviewLevel;
    nextQueue.push({
      ...existing,
      level: bumped,
      nextAt: bumped === 3 ? now : now + INTERVAL_DAYS[bumped] * DAY_MS,
      updatedAt: now,
    });
  }

  return { version: 1, demosDone, incidentsDone, reviewQueue: nextQueue };
}

export function advanceReviewItem(prev: StudyState, key: string, passed: boolean): StudyState {
  const now = Date.now();
  const demosDone = { ...prev.demosDone };
  const incidentsDone = { ...prev.incidentsDone };
  const nextQueue = prev.reviewQueue.map((item) => {
    if (item.key !== key) return item;
    if (!passed) {
      return { ...item, level: 0 as ReviewLevel, nextAt: now + DAY_MS, updatedAt: now };
    }
    const nextLevel = Math.min(3, item.level + 1) as ReviewLevel;
    if (nextLevel === 3) {
      if (item.kind === "demo") demosDone[item.refId] = true;
      else incidentsDone[item.refId] = true;
    }
    return {
      ...item,
      level: nextLevel,
      nextAt: nextLevel === 3 ? now : now + INTERVAL_DAYS[nextLevel] * DAY_MS,
      updatedAt: now,
    };
  });
  return { ...prev, demosDone, incidentsDone, reviewQueue: nextQueue };
}

export function removeReviewItem(prev: StudyState, key: string): StudyState {
  return { ...prev, reviewQueue: prev.reviewQueue.filter((item) => item.key !== key) };
}

export function getDueReviews(state: StudyState, now = Date.now()): ReviewItem[] {
  return state.reviewQueue
    .filter((item) => item.level < 3 && item.nextAt <= now)
    .sort((a, b) => a.nextAt - b.nextAt);
}

export function getUpcomingReviews(state: StudyState, now = Date.now()): ReviewItem[] {
  return state.reviewQueue
    .filter((item) => item.level < 3 && item.nextAt > now)
    .sort((a, b) => a.nextAt - b.nextAt);
}

export function formatDueLabel(nextAt: number, now = Date.now()): string {
  const diff = nextAt - now;
  if (diff <= 0) return "今天待重碰";
  const hours = Math.ceil(diff / (60 * 60 * 1000));
  if (hours < 24) return `约 ${hours} 小时后`;
  const days = Math.ceil(diff / DAY_MS);
  return `${days} 天后`;
}

export function exportStudyJson(state: StudyState): string {
  return JSON.stringify(state, null, 2);
}

export function importStudyJson(raw: string): StudyState | null {
  try {
    const parsed = JSON.parse(raw) as Partial<StudyState>;
    if (!parsed || typeof parsed !== "object") return null;
    return {
      version: 1,
      demosDone: parsed.demosDone && typeof parsed.demosDone === "object" ? parsed.demosDone : {},
      incidentsDone: parsed.incidentsDone && typeof parsed.incidentsDone === "object" ? parsed.incidentsDone : {},
      reviewQueue: Array.isArray(parsed.reviewQueue) ? parsed.reviewQueue : [],
    };
  } catch {
    return null;
  }
}
