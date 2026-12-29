import { getCollection, type CollectionEntry } from "astro:content";

export type Person = CollectionEntry<"people">;
export type Publication = CollectionEntry<"publications">;
export type Figure = CollectionEntry<"figures">;

// Tag vocabulary (must match the `areas` enum in content.config.ts). A paper may
// carry several — a topic/population, a method/approach, and a publication type.
//
export type AreaSlug =
  | "nlp"
  | "social"
  | "health"
  | "vision"
  | "environment"
  | "recsys"
  | "fusion"
  | "learning"
  | "review"
  | "letter";

export const AREA_LABELS: Record<AreaSlug, string> = {
  nlp: "Natural language processing & LLMs",
  social: "Social media & online harms",
  health: "AI for health & wellbeing",
  vision: "Computer vision & remote sensing",
  environment: "Environment, water & crisis informatics",
  recsys: "Recommender systems & personalization",
  fusion: "Data fusion & uncertainty reasoning",
  learning: "Machine learning & data mining",
  review: "Review",
  letter: "Letter / commentary",
};

// Research-page sections, grouped (topics vs. approaches), with blurbs.
export const RESEARCH_GROUPS: { title: string; areas: { slug: AreaSlug; blurb: string }[] }[] = [
  {
    title: "Research topics",
    areas: [
      { slug: "nlp", blurb: "Language technology from text summarization, paraphrase identification and semantic similarity to large language models, with attention to factual consistency, explainability and low-resource languages such as Arabic and Bengali." },
      { slug: "social", blurb: "Mining social media to detect hate speech, abusive language, radicalization and misinformation, and to understand how communities respond to crises and public events." },
      { slug: "health", blurb: "Trustworthy AI for clinical text, medical imaging and digital health, including discharge summarization with LLMs, disease detection, mental health, and wearable-based digital phenotyping." },
      { slug: "vision", blurb: "Image and video understanding, from object tracking, segmentation and image forensics to satellite and SAR remote sensing for environmental monitoring." },
      { slug: "environment", blurb: "AI for water, climate and disaster resilience: snow and hydrology monitoring, water-quality benchmarks, crisis communication and smart, sustainable cities." },
      { slug: "recsys", blurb: "Personalized and explainable recommender systems, with a focus on health- and sustainability-aware food recommendation and conversational AI for behaviour change." },
      { slug: "fusion", blurb: "Foundations of reasoning under uncertainty, including possibility theory, fuzzy sets, evidence theory and multi-sensor data fusion for tracking, localization and robotics." },
    ],
  },
  {
    title: "Approaches",
    areas: [
      { slug: "learning", blurb: "Machine learning and data mining methods that run through the group's work, from classical classifiers and graph methods to deep learning and ensembles." },
    ],
  },
];

// Publications filter chips, grouped (slugs reference AREA_LABELS).
export const FILTER_GROUPS: { title: string; slugs: AreaSlug[] }[] = [
  { title: "Topic", slugs: ["nlp", "social", "health", "vision", "environment", "recsys", "fusion"] },
  { title: "Approach", slugs: ["learning"] },
  { title: "Type", slugs: ["review"] },
];

/** Research-page groups → each area with its most-recent pubs (capped) + total count. */
export async function getResearchGroups(limit = 4) {
  const pubs = await getPublications();
  return RESEARCH_GROUPS.map((g) => ({
    title: g.title,
    areas: g.areas
      .map((a) => {
        const all = pubs.filter((p) => p.data.areas.includes(a.slug));
        return { slug: a.slug, label: AREA_LABELS[a.slug], blurb: a.blurb, pubs: all.slice(0, limit), total: all.length };
      })
      .filter((a) => a.total > 0),
  })).filter((g) => g.areas.length > 0);
}

/** Count of publications per area slug (for filter-chip labels). */
export async function getAreaCounts() {
  const pubs = await getPublications();
  const counts: Partial<Record<AreaSlug, number>> = {};
  for (const p of pubs) for (const a of p.data.areas as AreaSlug[]) counts[a] = (counts[a] || 0) + 1;
  return counts;
}

// Display order of groups within the People page.
export const GROUP_ORDER = [
  "Faculty",
  "Postdoctoral Researchers",
  "Doctoral Researchers",
  "Project Researchers",
  "Research Assistants",
  "Staff",
  "Affiliates",
  "Alumni",
] as const;

const byOrder = (a: Person, b: Person) => a.data.order - b.data.order;

/** People grouped and ordered: current groups first, then Alumni. */
export async function getGroupedPeople() {
  const people = await getCollection("people");
  return GROUP_ORDER.map((group) => ({
    group,
    people: people.filter((p) => p.data.group === group).sort(byOrder),
  })).filter((g) => g.people.length > 0);
}

/** The name shown next to a person's papers and datasets: their publishing name
 *  (`publishesAs`, e.g. "Getnet Demil") when it differs from their full name. */
export const publishingName = (p: { data: { name: string; publishesAs?: string } }) =>
  p.data.publishesAs ?? p.data.name;

/** Sort key within a year: the publication date, or 0 when it is not known. */
export const pubTime = (p: { data: { date?: Date } }) => p.data.date?.getTime() ?? 0;

/** Publications newest-first: by year, then by publication date within the year. */
export async function getPublications() {
  const pubs = await getCollection("publications");
  return pubs.sort(
    (a, b) =>
      b.data.year - a.data.year || pubTime(b) - pubTime(a) || a.data.title.localeCompare(b.data.title),
  );
}

/** Only rights-confirmed figures may ever be rendered (hard gate). */
export async function getConfirmedFigures() {
  const figs = await getCollection("figures");
  return figs
    .filter((f) => f.data.rightsConfirmed === true)
    .sort((a, b) => a.data.order - b.data.order);
}

/** Rights-confirmed figures grouped by their publication, ordered for display. */
export async function getFiguresByPaper() {
  const figs = await getConfirmedFigures();
  const pubById = new Map((await getCollection("publications")).map((p) => [p.id, p]));
  const groups = new Map<string, { paper: Publication; figures: Figure[]; order: number }>();
  for (const f of figs) {
    const id = f.data.paper.id;
    const paper = pubById.get(id);
    if (!paper) continue;
    if (!groups.has(id)) groups.set(id, { paper, figures: [], order: f.data.order });
    groups.get(id)!.figures.push(f);
  }
  // Order a paper's figures by figure number parsed from the legend (Figure 2,
  // 5, 9, …); a graphical abstract (no number) leads, anything unparsed trails.
  const figNum = (caption: string) => {
    const m = /^\s*fig(?:ure)?\.?\s*(\d+)/i.exec(caption);
    if (m) return Number(m[1]);
    if (/graphical abstract/i.test(caption)) return 0;
    return Number.POSITIVE_INFINITY;
  };
  const arr = [...groups.values()];
  for (const g of arr) g.figures.sort((a, b) => figNum(a.data.caption) - figNum(b.data.caption));
  // Papers chronological, most recent first.
  arr.sort((a, b) => b.paper.data.year - a.paper.data.year || a.order - b.order);
  return arr;
}

// --- author <-> person matching (best-effort, for profile pages) -----------

const normAlpha = (s: string) =>
  s.toLowerCase().normalize("NFKD").replace(/[^a-z]/g, "");

export interface PersonKey {
  initial: string;
  last: string;
}

export function personKey(name: string): PersonKey {
  const base = name.split(",")[0].trim(); // drop trailing credentials
  const toks = base.split(/\s+/);
  return {
    initial: (normAlpha(toks[0])[0] || ""),
    last: normAlpha(toks[toks.length - 1] || ""),
  };
}

/** Does a CV-style author string ("Miller GN", "Ortega-Marquez J") name this person? */
export function authorIsPerson(author: string, pk: PersonKey): boolean {
  if (!pk.last) return false;
  const m = author.trim().match(/^(.*?)\s+([A-Za-z]{1,4})$/);
  const lastPart = m ? m[1] : author;
  const initials = m ? m[2].toLowerCase() : "";
  // Match the whole surname or one of its words ("Mollazadeh Sardroudi" matches
  // "sardroudi"), never a substring: "Kiarostami" must not match "rostami".
  const lastOk =
    normAlpha(lastPart) === pk.last ||
    lastPart.split(/[\s-]+/).some((t) => normAlpha(t) === pk.last);
  const initialOk = !pk.initial || !initials || initials[0] === pk.initial;
  return lastOk && initialOk;
}

/** Name keys for a person: their display name plus any `aliases` used on papers. */
export function personKeys(person: Person): PersonKey[] {
  return [person.data.name, ...(person.data.aliases ?? [])].map(personKey);
}

/** Does an author string match any of a person's name keys? */
export function authorIsAnyKey(author: string, keys: PersonKey[]): boolean {
  return keys.some((k) => authorIsPerson(author, k));
}

/** Is this author string, on this paper, someone outside the group (see `otherAuthors`)? */
export function isOtherAuthor(pub: Publication, author: string): boolean {
  return pub.data.otherAuthors.includes(author);
}

/** Publications authored by a person, newest-first (best-effort name match). */
export function publicationsForPerson(person: Person, pubs: Publication[]) {
  const keys = personKeys(person);
  return pubs.filter((p) =>
    p.data.authors.some((a) => !isOtherAuthor(p, a) && authorIsAnyKey(a, keys)),
  );
}

// Everyone profiled is treated as a "mentee" for the publication badges EXCEPT
// the people listed here (typically the PI and senior faculty/collaborators).
// Use each person's slug = their markdown filename without ".md".
// ⚙️  CUSTOMIZE: list your PI (and any senior faculty) here.
// The lab PI's slug (used to detect PI first/last authorship in PubList).
export const PI_SLUG = "m-oussalah";
export const NON_MENTEE_SLUGS = new Set([PI_SLUG]);

/** Build an `isMentee(authorString)` predicate from the people collection. */
export function menteeMatcher(people: Person[]) {
  const dir = people.map((p) => ({ slug: p.id, keys: personKeys(p) }));
  return (author: string) => {
    const d = dir.find((x) => authorIsAnyKey(author, x.keys));
    return !!d && !NON_MENTEE_SLUGS.has(d.slug);
  };
}

const menteeLed = (p: Publication, isMentee: (a: string) => boolean) =>
  isMentee(p.data.authors[0] ?? "");

/**
 * Featured predicate: a mentee-led paper, or a PI first/senior paper from
 * 2019 on. Mentee status is membership-derived (see menteeMatcher).
 */
export function featuredMatcher(people: Person[]) {
  const isMentee = menteeMatcher(people);
  return (p: Publication) => {
    // Letters and reviews aren't "featured" primary research on the homepage.
    if (p.data.areas.includes("letter") || p.data.areas.includes("review")) return false;
    return menteeLed(p, isMentee) || (p.data.piFirstOrSenior && p.data.year >= 2019);
  };
}

/** Sort featured papers: mentee-led first, then most recent. */
export function featuredSorter(people: Person[]) {
  const isMentee = menteeMatcher(people);
  return (a: Publication, b: Publication) => {
    const diff = Number(menteeLed(b, isMentee)) - Number(menteeLed(a, isMentee));
    return diff || b.data.year - a.data.year;
  };
}
