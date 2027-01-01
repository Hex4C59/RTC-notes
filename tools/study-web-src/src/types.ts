export interface DocMeta {
  path: string;
  title: string;
  section: string;
  kind: string;
  type: string;
  status: string;
  snippet: string;
}

export interface Topic {
  id: string;
  title: string;
  overview: string;
  lesson: string;
  concepts: DocMeta[];
  experiments: DocMeta[];
  knowledge_points: number;
}

export interface LanguageTopicModule {
  title: string;
  goal: string;
  items: DocMeta[];
}

export interface LanguageTopic {
  id: string;
  lang: string;
  title: string;
  subtitle: string;
  description: string;
  tags: string[];
  overview: string;
  starter: string;
  modules: LanguageTopicModule[];
  experiments: DocMeta[];
  references: DocMeta[];
  lesson_count: number;
  note_count: number;
}

export interface ReviewGroup {
  id: string;
  title: string;
  description: string;
  entry: DocMeta | null;
  items: DocMeta[];
}

export interface TrackMeta {
  id: string;
  title?: string;
  label?: string;
  dir: string;
  desc?: string;
}

export interface Catalog {
  title: string;
  tracks: TrackMeta[];
  documents: DocMeta[];
  beginner_route: DocMeta[];
  first_concepts: DocMeta[];
  concept_order: DocMeta[];
  topics: Topic[];
  language_topics: LanguageTopic[];
  experiment_groups: { title: string; prerequisites: string; items: DocMeta[] }[];
  review_library: ReviewGroup[];
  algorithm: {
    entry: DocMeta | null;
    official_routes: DocMeta[];
    practice_routes: DocMeta[];
    engineering: DocMeta[];
    categories: string[];
    documents: DocMeta[];
  };
  counts: { all: number; concept: number; lesson: number; experiment: number; algorithm: number };
}

export interface ProblemItem {
  order: number;
  id: string;
  title: string;
  label: string;
  group: string;
  path: string;
  solved: boolean;
  next: boolean;
}

export interface SolvedItem {
  id: string;
  title: string;
  date: string;
  code_path: string;
  has_code: boolean;
}

export interface StageItem {
  id: string;
  name: string;
  reading: string;
  review: string;
  lab: string;
  next: string;
}

export interface PlanRow {
  day: number;
  theory: string;
  lab: string;
  algo_text: string;
  algo_ids: string[];
}

export interface ProgressData {
  available: boolean;
  intro_completed: number;
  intro_total: number;
  experiments_done: number;
  stages: StageItem[];
  plan_rows: PlanRow[];
  solved: SolvedItem[];
  solved_ids: string[];
  route150: ProblemItem[];
  hot100: ProblemItem[];
  next_lc_id: string;
  next_text: string;
  syntax_summary: string;
}

export interface DocPayload {
  path: string;
  title: string;
  meta: Record<string, string>;
  content: string;
  previous: DocMeta | null;
  next: DocMeta | null;
  demo_id?: string | null;
  media_demo_id?: string | null;
}

export interface MediaDemoMeta {
  id: string;
  track: string;
  track_label: string;
  stage: string;
  title: string;
  summary: string;
  concept: string;
  minutes: string;
  url: string;
}

export interface MiniLabMeta {
  id: string;
  file: string;
  title: string;
  summary: string;
  url: string;
}

export interface IncidentMeta {
  id: string;
  area: string;
  title: string;
  story: string;
  path: string;
}

export interface InteractiveLessonMeta {
  id: string;
  file: string;
  title: string;
  url: string;
}

export interface InteractiveCatalog {
  tracks: TrackMeta[];
  demos: MediaDemoMeta[];
  mini_labs: MiniLabMeta[];
  incidents: IncidentMeta[];
  lessons: InteractiveLessonMeta[];
  teaching_cards: InteractiveLessonMeta[];
}
