#!/usr/bin/env node
/**
 * Add Prof. Oussalah's new publications from OpenAlex (https://openalex.org).
 *
 *   npm run sync:publications              # dry run: list what would be added
 *   npm run sync:publications -- --write   # write src/content/publications/*.md
 *
 * Runs weekly in .github/workflows/sync-publications.yml. It asks OpenAlex for
 * every work linked to the PI's ORCID iD, drops the ones already on the site
 * (same DOI, or the same title give or take small wording changes), drops
 * non-papers (corrections, abstracts, repository copies), and keeps only papers
 * from this year or last year: older gaps are history and are left to a
 * maintainer. Each new paper gets a publication file with full author names in
 * the site's "Surname Initials" style, its venue, DOI, open-access status, the
 * PI first/last flag and suggested research areas (from its title, venue and
 * OpenAlex topics; check them).
 *
 * It also keeps the site current: a preprint on the site whose published
 * version has appeared is moved to that version (venue, DOI, year, date), and
 * any paper without a `date` gets its publication date, which orders papers
 * within a year on the Publications page.
 *
 * scripts/data/openalex-sync.json remembers what was added, so a paper deleted
 * by hand is never added again, and holds an `ignore` list of OpenAlex ids
 * (e.g. "W4400000000") that must never be added.
 *
 * Env:
 *   OPENALEX_API_KEY   free key from https://openalex.org/settings/api.
 *                      Without it, requests share a small daily allowance with
 *                      everyone on the same network and may be refused.
 *   OPENALEX_FIXTURE   path to a JSON array of works, used instead of the
 *                      network (for testing).
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { parse as parseYaml } from "yaml";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const PUBS = path.join(ROOT, "src", "content", "publications");
const PEOPLE = path.join(ROOT, "src", "content", "people");
const STATE = path.join(ROOT, "scripts", "data", "openalex-sync.json");

const PI_SLUG = "m-oussalah";
const PI_ORCID = "0000-0002-4422-8723";
// OpenAlex work types that are papers. Left out: erratum, paratext, editorial,
// peer-review, retraction, grant, conference-abstract, supplementary material
// and "other" (mostly repository copies).
const PAPER_TYPES = new Set([
  "article", "conference-paper", "preprint", "review", "book-chapter", "book",
  "dataset", "letter", "dissertation", "report",
]);
const SELECT = [
  "id", "doi", "title", "publication_year", "publication_date", "type",
  "primary_location", "authorships", "cited_by_count", "open_access", "topics", "keywords",
].join(",");

// --------------------------------------------------------------- helpers
const STOP = new Set(
  "a an the of for and in on with to from by using via based towards toward its at as is are into new".split(" "),
);
const ascii = (s) => String(s ?? "").normalize("NFKD").replace(/[\u0300-\u036f]/g, "");
const norm = (s) => ascii(s).toLowerCase().replace(/[^a-z0-9]/g, "");
const tokens = (s) =>
  new Set(ascii(s).toLowerCase().match(/[a-z0-9]+/g)?.filter((w) => w.length > 1 && !STOP.has(w)) ?? []);
const cleanTitle = (s) => String(s ?? "").replace(/<[^>]+>/g, "").replace(/\s+/g, " ").trim();
const bareDoi = (d) => String(d ?? "").replace(/^https?:\/\/(dx\.)?doi\.org\//i, "").trim().toLowerCase();

/** Same paper under slightly different wording ("... : D.-R. Beddiar et al.", "[Dataset]"). */
function sameTitle(a, b, loose = false) {
  const A = tokens(a), B = tokens(b);
  if (!A.size || !B.size) return false;
  let both = 0;
  for (const w of A) if (B.has(w)) both++;
  const jaccard = both / (A.size + B.size - both);
  const contain = both / Math.min(A.size, B.size);
  const na = norm(a), nb = norm(b);
  return (
    jaccard >= 0.8 ||
    (contain >= (loose ? 0.75 : 0.9) && Math.min(A.size, B.size) >= 5) ||
    (Math.min(na.length, nb.length) >= 30 && (na.includes(nb) || nb.includes(na)))
  );
}

/** "Md Saroar Jahan" -> "Jahan MS", "M. Oussalah" -> "Oussalah M" (the site's author style). */
// Surname particles stay with the surname: "Giulia Del Cioppo" -> "Del Cioppo G".
const PARTICLES = new Set(["al", "bin", "da", "das", "de", "del", "della", "der", "di", "dos", "du", "el", "la", "le", "van", "von"]);
function citeName(displayName) {
  const parts = ascii(displayName).replace(/[.,]/g, " ").split(/\s+/).filter(Boolean);
  if (parts.length < 2) return parts[0] ?? "";
  let cut = parts.length - 1;
  while (cut > 1 && PARTICLES.has(parts[cut - 1].toLowerCase())) cut--;
  const last = parts.slice(cut).join(" ");
  const initials = parts.slice(0, cut).flatMap((p) => p.split("-")).map((p) => p[0]?.toUpperCase() ?? "").join("");
  return `${last} ${initials}`;
}

/** Prefer the name as printed on the paper when it marks the surname ("Del Cioppo, Giorgia"). */
function authorName(a) {
  const raw = ascii(a.raw_author_name ?? "").trim();
  const m = raw.match(/^([A-Za-z' -]+),\s*([A-Za-z' .-]+)$/);
  if (m) {
    const initials = m[2].replace(/\./g, " ").split(/[\s-]+/).filter(Boolean).map((p) => p[0].toUpperCase()).join("");
    return `${m[1].trim()} ${initials}`;
  }
  return citeName(a.author?.display_name ?? raw);
}

// Same rule as src/lib/content.ts: surname (or one of its words) + first initial.
function personKey(name) {
  const toks = name.split(",")[0].trim().split(/\s+/);
  return { initial: norm(toks[0])[0] ?? "", last: norm(toks.at(-1)) };
}
function authorIsPerson(author, pk) {
  if (!pk.last) return false;
  const m = author.trim().match(/^(.*?)\s+([A-Za-z]{1,4})$/);
  const lastPart = m ? m[1] : author;
  const initials = m ? m[2].toLowerCase() : "";
  const lastOk = norm(lastPart) === pk.last || lastPart.split(/[\s-]+/).some((t) => norm(t) === pk.last);
  return lastOk && (!pk.initial || !initials || initials[0] === pk.initial);
}

// Suggested research areas: keyword rules over title + venue + OpenAlex topics/keywords.
const AREA_RULES = {
  nlp: /\b(language models?|llms?|nlp|natural language|text(ual)?|summari[sz]|sentiment|semantic|paraphras|question answering|chatbot|conversational|word embedding|word senses?|named entit|translation|corpus|arabic|knowledge graph|retrieval[- ]augmented|discourse|lexic|linguistic|bert|wikipedia|hate speech|(offensive|abusive) language|documents?)/,
  social: /\b(social media|social networks?|twitter|tweets?|hashtags?|reddit|hate speech|abusive|offensive|misinformation|fake news|crisis|public (opinion|discourse|communication)|online (harm|communit|radicali)|radicali[sz]|terror|cyberbully|news articles?|crowd ?sourc|citizen science|disaster response|emergency communication)/,
  health: /\b(health|medical|clinical|patients?|diseases?|diabet|glucose|cancer|mental|depress|wearable|ecg|eeg|hospital|biomedical|phenotyp|drugs?|genes?|discharge|radiolog|wellbeing|well-being)/,
  vision: /\b(images?|imagery|video|vision|visual|camera|segmentation|object detection|tracking|face|faces|facial|satellite|sentinel|remote sensing|sar\b|captioning|pose|fall detection|action recognition|forensic|optical|pixel)/,
  environment: /\b(snow|hydrolog|water|flood|climate|environment|weather|crops?|agricultur|potato|blight|smart cit|energy|air quality|drought|ice\b|river|lake|forest|earth observation)/,
  recsys: /\b(recommend|personali[sz]|collaborative filtering|ratings?)/,
  fusion: /\b(fusion|fuzzy|possibilit|evidence theory|dempster|uncertain|belief functions?|multi-?sensor|rough sets?|robot|localization|kalman|data association|aggregation)/,
  learning: /\b(machine learning|deep learning|transfer learning|neural networks?|classification|classifier|clustering|svm|support vector|ensemble|graph neural|feature selection|(data|text|opinion) mining|lstm|cnn|transformer|instruction tuning|federated|attention network)/,
};
function suggestAreas(work, venue) {
  const text = [
    work.title,
    venue,
    ...(work.topics ?? []).slice(0, 3).map((t) => t.display_name),
    ...(work.keywords ?? []).map((k) => k.display_name),
  ].join(" ").toLowerCase();
  const areas = Object.keys(AREA_RULES).filter((a) => AREA_RULES[a].test(text));
  // "Disease" in crop and plant papers (blight, leaf, potato) is not human health.
  const plants = /\b(plants?|crops?|leaf|leaves|potato|blight|wheat|maize|agricultur)/.test(text);
  if (plants && !/\b(patients?|clinical|medical|hospital|mental)/.test(text)) {
    const i = areas.indexOf("health");
    if (i >= 0) areas.splice(i, 1);
  }
  if (work.type === "review" || /\b(review|survey)\b/i.test(work.title)) areas.push("review");
  if (work.type === "letter") areas.push("letter");
  return areas;
}

function venueOf(work) {
  const src = work.primary_location?.source?.display_name ?? "";
  if (/arxiv/i.test(src)) return "arXiv preprint";
  if (/zenodo/i.test(src)) return "Zenodo";
  return src || (work.type === "preprint" ? "Preprint" : "");
}

// --------------------------------------------------------------- data
async function fetchWorks() {
  if (process.env.OPENALEX_FIXTURE) return JSON.parse(fs.readFileSync(process.env.OPENALEX_FIXTURE, "utf8"));
  const key = process.env.OPENALEX_API_KEY ?? "";
  const works = [];
  // page= paging (not cursor=): it also works without a key.
  for (let page = 1; page <= 20; page++) {
    const url = new URL("https://api.openalex.org/works");
    url.searchParams.set("filter", `author.orcid:${PI_ORCID}`);
    url.searchParams.set("per_page", "200");
    url.searchParams.set("page", String(page));
    url.searchParams.set("select", SELECT);
    if (key) url.searchParams.set("api_key", key);
    const data = await getJson(url, Boolean(key));
    works.push(...data.results);
    if (works.length >= data.meta.count || !data.results.length) break;
  }
  return works;
}

async function getJson(url, hasKey) {
  let last = "";
  for (let attempt = 1; attempt <= 4; attempt++) {
    const res = await fetch(url, {
      headers: { "User-Agent": "mourad-team.github.io publication sync (+https://github.com/mourad-team/mourad-team.github.io)" },
    });
    if (res.ok) return res.json();
    last = `HTTP ${res.status}: ${(await res.text()).slice(0, 200)}`;
    if (![401, 403, 429, 500, 502, 503, 504].includes(res.status)) break;
    await new Promise((r) => setTimeout(r, 5000 * attempt));
  }
  throw new Error(
    `OpenAlex refused the request (${last}).` +
      (hasKey ? "" : " Add a free OPENALEX_API_KEY (https://openalex.org/settings/api) as a repository secret."),
  );
}

function loadSite() {
  const pubs = [];
  for (const f of fs.readdirSync(PUBS).filter((f) => f.endsWith(".md"))) {
    const text = fs.readFileSync(path.join(PUBS, f), "utf8");
    const fm = parseYaml(text.split(/^---$/m)[1] ?? "") ?? {};
    pubs.push({
      slug: f.slice(0, -3),
      title: fm.title ?? "",
      year: fm.year,
      doi: bareDoi(fm.doi),
      hasDate: fm.date != null,
      type: /arxiv|preprint|ssrn|research square|techrxiv/i.test(fm.journal ?? "") ? "preprint" : "",
    });
  }
  const people = fs.readdirSync(PEOPLE).filter((f) => f.endsWith(".md")).map((f) => {
    const fm = parseYaml(fs.readFileSync(path.join(PEOPLE, f), "utf8").split(/^---$/m)[1] ?? "") ?? {};
    return {
      slug: f.slice(0, -3),
      keys: [fm.name, ...(fm.aliases ?? [])].filter(Boolean).map(personKey),
      orcid: String(fm.links?.orcid ?? "").replace(/^https?:\/\/orcid\.org\//, ""),
    };
  });
  return { pubs, people };
}

function loadState() {
  try {
    return { added: {}, ignore: [], ...JSON.parse(fs.readFileSync(STATE, "utf8")) };
  } catch {
    return { added: {}, ignore: [] };
  }
}

// --------------------------------------------------------------- build one file
function toPublication(work, people, slugs) {
  const venue = venueOf(work);
  const year = work.publication_year;
  const authorships = work.authorships ?? [];
  const authors = authorships.map(authorName).filter(Boolean);

  // Who on the paper is in the group? A name match whose ORCID differs from the
  // member's is a namesake: list it in otherAuthors.
  const memberAt = authorships.map((a, i) => {
    const p = people.find((x) => x.keys.some((k) => authorIsPerson(authors[i] ?? "", k)));
    if (!p) return null;
    const bare = (o) => String(o ?? "").replace(/^https?:\/\/orcid\.org\//, "");
    const orcid = bare(a.author?.orcid);
    // OpenAlex sometimes merges several people with the same name into one author
    // record; it then lists many observed ORCIDs and the main one is unreliable.
    const observed = (a.author?.observed_orcids ?? []).map(bare);
    const merged = observed.length > 1;
    const namesake = p.orcid && orcid && p.orcid !== orcid && !observed.includes(p.orcid) && !merged;
    return namesake ? { namesake: authors[i] } : p;
  });
  const otherAuthors = memberAt.filter((m) => m?.namesake).map((m) => m.namesake);
  const members = memberAt.filter((m) => m && !m.namesake);
  const isPi = (m) => m && !m.namesake && m.slug === PI_SLUG;
  const isMentee = (m) => m && !m.namesake && m.slug !== PI_SLUG;
  const piFirstOrSenior = isPi(memberAt[0]) || isPi(memberAt.at(-1));
  const menteeFirstAuthor = isMentee(memberAt[0]);
  const areas = suggestAreas(work, venue);

  const first = authors[0]?.split(" ").slice(0, -1).join(" ") || "paper";
  const word = [...tokens(cleanTitle(work.title))][0] ?? "paper";
  let slug = `${norm(first)}-${year}-${word}`;
  for (let n = 2; slugs.has(slug); n++) slug = `${norm(first)}-${year}-${word}-${n}`;
  slugs.add(slug);

  const doi = bareDoi(work.doi);
  const url = doi ? `https://doi.org/${doi}` : work.primary_location?.landing_page_url || work.id;
  const q = (s) => JSON.stringify(String(s)); // a JSON string is a valid YAML scalar
  const lines = [
    "---",
    `# Added automatically from OpenAlex (${work.id.replace("https://openalex.org/", "")}) on ${new Date().toISOString().slice(0, 10)}.`,
    "# Check the suggested areas.",
    `title: ${q(cleanTitle(work.title))}`,
    "authors:",
    ...authors.map((a) => `  - ${q(a)}`),
    ...(otherAuthors.length ? ["otherAuthors:", ...otherAuthors.map((a) => `  - ${q(a)}`)] : []),
    `year: ${year}`,
    ...(work.publication_date ? [`date: ${work.publication_date}`] : []),
    ...(venue ? [`journal: ${q(venue)}`] : []),
    ...(doi ? [`doi: ${q(doi)}`] : []),
    `url: ${q(url)}`,
    `citations: ${work.cited_by_count ?? 0}`,
    `isMenteePaper: ${members.some(isMentee)}`,
    `menteeFirstAuthor: ${Boolean(menteeFirstAuthor)}`,
    `piFirstOrSenior: ${Boolean(piFirstOrSenior)}`,
    `featured: ${!areas.includes("review") && !areas.includes("letter") && Boolean(menteeFirstAuthor || (piFirstOrSenior && year >= 2019))}`,
    `openAccess: ${Boolean(work.open_access?.is_oa)}`,
    `areas: [${areas.map(q).join(", ")}]`,
    "---",
    "",
  ];
  return { slug, text: lines.join("\n"), title: cleanTitle(work.title), venue, year, areas, url };
}

// Set a frontmatter key, or add it on the line after `after` (only the first
// frontmatter block is touched).
function setAfter(text, key, value, after) {
  const [head, ...rest] = text.split(/^---$/m).slice(1);
  const re = new RegExp(`^${key}:.*$`, "m");
  const fm = re.test(head)
    ? head.replace(re, `${key}: ${value}`)
    : head.replace(new RegExp(`^${after}:.*$`, "m"), (t) => `${t}\n${key}: ${value}`);
  return ["", fm, ...rest].join("---");
}

// --------------------------------------------------------------- main
async function main() {
  const write = process.argv.includes("--write");
  const thisYear = new Date().getFullYear();
  const { pubs, people } = loadSite();
  const state = loadState();
  const works = await fetchWorks();
  console.log(`OpenAlex lists ${works.length} works for ORCID ${PI_ORCID}; the site has ${pubs.length}.`);

  const siteDois = new Set(pubs.map((p) => p.doi).filter(Boolean));
  const id = (w) => w.id.replace("https://openalex.org/", "");

  // A preprint on the site (added by this script or imported from Google Scholar)
  // may since have been published: move its file to the published version (venue,
  // DOI, link, year, date) instead of adding a twin. Skipped when the published
  // version is already on the site as its own entry.
  const upgrades = [];
  for (const w of works) {
    if (w.type === "preprint" || !PAPER_TYPES.has(w.type) || !w.title) continue;
    if (state.ignore.includes(id(w)) || state.added[id(w)]) continue;
    if (bareDoi(w.doi) && siteDois.has(bareDoi(w.doi))) continue;
    if (pubs.some((p) => p.type !== "preprint" && sameTitle(w.title, p.title))) continue;
    const pre = pubs.find((p) => p.type === "preprint" && sameTitle(w.title, p.title, true));
    if (pre && !upgrades.some((u) => u.slug === pre.slug)) upgrades.push({ slug: pre.slug, work: w });
  }
  const upgradedIds = new Set(upgrades.map((u) => id(u.work)));
  const upgradedSlugs = new Set(upgrades.map((u) => u.slug));

  // Publication dates order papers within a year (newest first). Fill in the date
  // of any site paper that lacks one, from its OpenAlex record: same DOI, or the
  // same title and year.
  const dates = [];
  for (const p of pubs) {
    if (p.hasDate || upgradedSlugs.has(p.slug)) continue;
    const w =
      (p.doi && works.find((x) => bareDoi(x.doi) === p.doi)) ||
      works.find((x) => x.publication_year === p.year && sameTitle(x.title, p.title));
    if (w?.publication_date && w.publication_year === p.year) dates.push({ slug: p.slug, date: w.publication_date });
  }

  const candidates = works
    .filter((w) => PAPER_TYPES.has(w.type) && w.title && w.publication_year >= thisYear - 1)
    .filter((w) => !state.ignore.includes(id(w)) && !state.added[id(w)] && !upgradedIds.has(id(w)))
    .filter((w) => !(bareDoi(w.doi) && siteDois.has(bareDoi(w.doi))))
    .filter((w) => !pubs.some((p) => sameTitle(w.title, p.title, w.type === "preprint" || p.type === "preprint")))
    // Published version first, so its preprint twin is dropped below.
    .sort((a, b) => Number(a.type === "preprint") - Number(b.type === "preprint"));

  const picked = [];
  for (const w of candidates) {
    if (picked.some((p) => sameTitle(p.title, w.title, true))) continue;
    picked.push(w);
  }

  const slugs = new Set(pubs.map((p) => p.slug));
  const added = picked.map((w) => ({ work: w, ...toPublication(w, people, slugs) }));

  const lines = added.length
    ? [`### ${added.length} new publication${added.length > 1 ? "s" : ""} from OpenAlex`, "",
       ...added.map((a) => `- **${a.title}** (${a.venue || "no venue"}, ${a.year}): \`${a.slug}\`, areas: ${a.areas.join(", ") || "none (add some)"}`)]
    : ["No new publications on OpenAlex."];
  if (upgrades.length) {
    lines.push("", "### Preprints now published", "",
      ...upgrades.map((u) => `- \`${u.slug}\`: now in ${venueOf(u.work) || "a journal"} (${u.work.publication_year})`));
  }
  if (dates.length) lines.push("", `Publication dates filled in for ${dates.length} paper(s).`);
  console.log(lines.join("\n"));
  if (process.env.GITHUB_STEP_SUMMARY) fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY, lines.join("\n") + "\n");

  if (!write) {
    if (added.length || upgrades.length || dates.length) console.log("\nDry run: nothing was written. Re-run with --write to apply.");
    return;
  }
  for (const u of upgrades) {
    const file = path.join(PUBS, `${u.slug}.md`);
    const doi = bareDoi(u.work.doi);
    const set = (text, key, value) =>
      new RegExp(`^${key}:.*$`, "m").test(text)
        ? text.replace(new RegExp(`^${key}:.*$`, "m"), `${key}: ${value}`)
        : text.replace(/^title:.*$/m, (t) => `${t}\n${key}: ${value}`);
    let text = fs.readFileSync(file, "utf8");
    text = set(text, "year", u.work.publication_year);
    if (u.work.publication_date) text = setAfter(text, "date", u.work.publication_date, "year");
    if (venueOf(u.work)) text = set(text, "journal", JSON.stringify(venueOf(u.work)));
    if (doi) {
      text = set(text, "doi", JSON.stringify(doi));
      text = set(text, "url", JSON.stringify(`https://doi.org/${doi}`));
    }
    text = set(text, "openAccess", Boolean(u.work.open_access?.is_oa));
    fs.writeFileSync(file, text);
    state.added[id(u.work)] = u.slug;
  }
  for (const d of dates) {
    const file = path.join(PUBS, `${d.slug}.md`);
    fs.writeFileSync(file, setAfter(fs.readFileSync(file, "utf8"), "date", d.date, "year"));
  }
  for (const a of added) {
    fs.writeFileSync(path.join(PUBS, `${a.slug}.md`), a.text);
    state.added[id(a.work)] = a.slug;
  }
  if (dates.length) console.log(`Filled in ${dates.length} publication date(s).`);
  if (added.length || upgrades.length) {
    fs.writeFileSync(STATE, JSON.stringify({ orcid: PI_ORCID, ...state }, null, 2) + "\n");
    console.log(`\nWrote ${added.length} new and ${upgrades.length} updated file(s) in src/content/publications/.`);
  }
}

export { sameTitle, citeName, suggestAreas, venueOf, toPublication, loadSite, loadState };

// Run only when called as a script (the helpers above can be imported for tests).
if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) main().catch((e) => {
  // Debugging block: say what failed and where.
  console.error(`[sync-openalex] ${e.name}: ${e.message}`);
  if (process.env.DEBUG) console.error(e.stack);
  else console.error("(set DEBUG=1 for the full stack trace)");
  process.exit(1);
});
