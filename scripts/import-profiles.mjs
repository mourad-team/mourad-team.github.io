#!/usr/bin/env node
/**
 * Import profile updates from the Microsoft Forms "Team profile" form.
 *
 *   npm run import:profiles -- <responses.xlsx|.csv> [--photos <folder>] [--write]
 *
 * Without --write it is a dry run: it prints what would change and touches nothing.
 * With --write it updates src/content/people/*.md, crops photos into
 * src/assets/people/<slug>.jpg and regenerates the People page illustrations.
 *
 * Domain model
 *   Response   one row of the Forms export (columns are matched by question title)
 *   Person     one Markdown file in src/content/people/<slug>.md (frontmatter + bio)
 *   Match      a response updates the person whose name or alias equals the "Full name"
 *              answer (or whose name matches the respondent's university email); a
 *              "Create a new profile" response with no match creates a new file
 *   Rules      a blank answer keeps the current value; the answer "remove" deletes it;
 *              when one person answered several times, the latest response wins
 *
 * Photos: Forms stores uploaded files in the form owner's OneDrive
 * ("Apps/Microsoft Forms/<form>/<question>/"). Download that folder and pass it with
 * --photos. A file named <slug>.jpg (or .png) in that folder is also picked up.
 *
 * The form's questions are listed in docs/profile-form.md.
 */

import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { parseDocument } from "yaml";
import ExcelJS from "exceljs";
import sharp from "sharp";

// ------------------------------------------------------------------ config
const GROUPS = [
  "Faculty",
  "Postdoctoral Researchers",
  "Doctoral Researchers",
  "Project Researchers",
  "Research Assistants",
  "Staff",
  "Affiliates",
  "Alumni",
];

// Question titles in the form, matched case-insensitively by their start.
const COLUMNS = {
  fullName: "full name",
  kind: "is this a new profile",
  group: "group",
  role: "role",
  focus: "research focus",
  bio: "short bio",
  interests: "research interests",
  aliases: "other names",
  university: "university of oulu profile",
  orcid: "orcid",
  scholar: "google scholar",
  linkedin: "linkedin",
  website: "personal website",
  twitter: "x / twitter",
  showEmail: "show my university email",
  photo: "photo",
  // Columns Microsoft Forms adds itself.
  email: "email",
  completed: "completion time",
};
const LINK_FIELDS = ["university", "orcid", "scholar", "linkedin", "website", "twitter"];
const PHOTO_SIZE = 600;

// ------------------------------------------------------------------ args
function parseArgs(argv) {
  const args = { file: null, photos: null, write: false, root: process.cwd() };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--write") args.write = true;
    else if (a === "--photos") args.photos = argv[++i];
    else if (a === "--root") args.root = argv[++i];
    else if (a === "-h" || a === "--help") args.help = true;
    else if (!args.file) args.file = a;
    else throw new Error(`unexpected argument: ${a}`);
  }
  return args;
}

// ------------------------------------------------------------------ reading responses
const norm = (s) =>
  String(s ?? "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, " ")
    .trim();

function cellText(v) {
  if (v == null) return "";
  if (v instanceof Date) return v.toISOString();
  if (typeof v === "object") {
    if (v.text != null) return String(v.text);
    if (v.hyperlink) return String(v.hyperlink);
    if (Array.isArray(v.richText)) return v.richText.map((r) => r.text).join("");
    if (v.result != null) return String(v.result);
  }
  return String(v);
}

function parseCsv(text) {
  const rows = [];
  let row = [], field = "", q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) {
      if (c === '"' && text[i + 1] === '"') { field += '"'; i++; }
      else if (c === '"') q = false;
      else field += c;
    } else if (c === '"') q = true;
    else if (c === ",") { row.push(field); field = ""; }
    else if (c === "\n" || c === "\r") {
      if (c === "\r" && text[i + 1] === "\n") i++;
      row.push(field); rows.push(row); row = []; field = "";
    } else field += c;
  }
  if (field || row.length) { row.push(field); rows.push(row); }
  return rows.filter((r) => r.some((x) => x.trim()));
}

async function readTable(file) {
  const ext = path.extname(file).toLowerCase();
  if (ext === ".csv") return parseCsv(fs.readFileSync(file, "utf8").replace(/^\uFEFF/, ""));
  if (ext !== ".xlsx") throw new Error(`expected an .xlsx or .csv file, got ${ext || "no extension"}`);
  const wb = new ExcelJS.Workbook();
  await wb.xlsx.readFile(file);
  const ws = wb.worksheets[0];
  if (!ws) throw new Error("the workbook has no sheets");
  const rows = [];
  ws.eachRow({ includeEmpty: false }, (r) => {
    const vals = [];
    for (let c = 1; c <= ws.columnCount; c++) vals.push(cellText(r.getCell(c).value));
    rows.push(vals);
  });
  return rows;
}

function toResponses(rows) {
  if (rows.length < 2) throw new Error("the export has no responses");
  const header = rows[0].map((h) => norm(h));
  const index = {};
  for (const [key, start] of Object.entries(COLUMNS)) {
    const s = norm(start);
    // Exact match first (system columns such as "Email"), then "starts with".
    let i = header.findIndex((h) => h === s);
    if (i < 0) i = header.findIndex((h) => h.startsWith(s));
    if (i >= 0) index[key] = i;
  }
  for (const need of ["fullName", "kind"]) {
    if (index[need] == null) {
      throw new Error(`no column for "${COLUMNS[need]}". Headers found: ${rows[0].join(" | ")}`);
    }
  }
  const out = rows.slice(1).map((r, n) => {
    const o = { _row: n + 2 };
    for (const [key, i] of Object.entries(index)) o[key] = String(r[i] ?? "").trim();
    return o;
  });
  // Oldest first, so the latest response for a person is applied last and wins.
  out.sort((a, b) => (Date.parse(a.completed) || 0) - (Date.parse(b.completed) || 0));
  console.log(`read ${out.length} response(s); matched ${Object.keys(index).length} of ${Object.keys(COLUMNS).length} columns`);
  return out;
}

// ------------------------------------------------------------------ people
function loadPeople(dir) {
  return fs
    .readdirSync(dir)
    .filter((f) => f.endsWith(".md"))
    .map((f) => {
      const file = path.join(dir, f);
      const raw = fs.readFileSync(file, "utf8");
      const m = raw.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?([\s\S]*)$/);
      if (!m) throw new Error(`${f}: no frontmatter`);
      const doc = parseDocument(m[1]);
      if (doc.errors.length) throw new Error(`${f}: ${doc.errors[0].message}`);
      return { slug: f.replace(/\.md$/, ""), file, doc, body: m[2] };
    });
}

function findPerson(people, r) {
  const want = norm(r.fullName);
  const byName = people.find((p) => {
    const names = [p.doc.get("name"), ...(p.doc.toJS().aliases ?? [])].map(norm);
    return names.includes(want);
  });
  if (byName) return byName;
  // Fall back to the respondent's university email, e.g. first.last@oulu.fi.
  const local = norm((r.email || "").split("@")[0]);
  if (local) return people.find((p) => [p.doc.get("name"), ...(p.doc.toJS().aliases ?? [])].map(norm).includes(local));
  return undefined;
}

function newSlug(name, people) {
  const parts = norm(name).split(" ").filter(Boolean);
  if (parts.length < 2) throw new Error(`"${name}": give first name and surname`);
  const taken = new Set(people.map((p) => p.slug));
  let slug = `${parts[0][0]}-${parts.at(-1)}`;
  if (taken.has(slug)) slug = `${parts[0][0]}${parts[1][0]}-${parts.at(-1)}`;
  if (taken.has(slug)) throw new Error(`"${name}": slug ${slug} is already taken; add the file by hand`);
  return slug;
}

// ------------------------------------------------------------------ validation
const isRemove = (v) => /^(remove|delete|-)$/i.test(v.trim());

function checkUrl(field, v) {
  let u;
  try { u = new URL(v); } catch { throw new Error(`${field}: "${v}" is not a full web address (start with https://)`); }
  if (!/^https?:$/.test(u.protocol)) throw new Error(`${field}: "${v}" must start with https://`);
  const hosts = {
    orcid: /(^|\.)orcid\.org$/, scholar: /(^|\.)scholar\.google\./, linkedin: /(^|\.)linkedin\.com$/,
    twitter: /(^|\.)(x|twitter)\.com$/, university: /(^|\.)oulu\.fi$/,
  };
  if (hosts[field] && !hosts[field].test(u.hostname)) throw new Error(`${field}: "${v}" is not a ${field} address`);
  return u.toString();
}

function orcidUrl(v) {
  const m = v.match(/(\d{4}-\d{4}-\d{4}-\d{3}[\dX])/i);
  if (!m) throw new Error(`orcid: "${v}" is not an ORCID iD (0000-0000-0000-0000)`);
  return `https://orcid.org/${m[1].toUpperCase()}`;
}

const splitList = (v) => v.split(/[,;·\n]/).map((s) => s.trim()).filter(Boolean);

// ------------------------------------------------------------------ apply one response
function plan(r, people) {
  const changes = [];
  const isNew = /new/i.test(r.kind);
  let person = findPerson(people, r);
  if (isNew && person) changes.push(`note: "${r.fullName}" already has a profile (${person.slug}); updating it instead`);
  if (!isNew && !person) {
    throw new Error(`"${r.fullName}" asked for an update, but no profile has that name. ` +
      `Check the spelling, or answer "Create a new profile".`);
  }

  if (!person) {
    const slug = newSlug(r.fullName, people);
    const doc = parseDocument("name: x\nstatus: current\ngroup: x\nrole: x\norder: 0\nfeatured: false\n");
    person = { slug, file: null, doc, body: "", created: true };
    doc.set("name", r.fullName);
    changes.push(`create ${slug}`);
    if (!r.group) throw new Error(`new profile "${r.fullName}": the Group answer is required`);
    if (!r.role) throw new Error(`new profile "${r.fullName}": the Role answer is required`);
  }
  const d = person.doc;
  const set = (key, value, label = key) => {
    const before = JSON.stringify(d.getIn(Array.isArray(key) ? key : [key]) ?? null);
    if (value === undefined) {
      if (before !== "null") { d.deleteIn(Array.isArray(key) ? key : [key]); changes.push(`remove ${label}`); }
      return;
    }
    if (before !== JSON.stringify(value)) {
      d.setIn(Array.isArray(key) ? key : [key], value);
      changes.push(`${label}: ${JSON.stringify(value).slice(0, 90)}`);
    }
  };

  if (!person.created && r.fullName && norm(r.fullName) !== norm(d.get("name"))) {
    // Matched through an alias or email: keep the site name, do not rename silently.
    changes.push(`note: answered as "${r.fullName}", profile name stays "${d.get("name")}"`);
  }
  if (r.group) {
    const g = GROUPS.find((x) => norm(r.group).startsWith(norm(x)));
    if (!g) throw new Error(`group: "${r.group}" is not one of ${GROUPS.join(", ")}`);
    if (g !== d.get("group")) {
      const same = people.filter((p) => p.doc.get("group") === g).map((p) => Number(p.doc.get("order")) || 0);
      set("order", (same.length ? Math.max(...same) : 0) + 1);
    }
    set("group", g);
    set("status", g === "Alumni" ? "alumni" : "current");
  }
  if (r.role) set("role", isRemove(r.role) ? undefined : r.role);
  if (r.focus) set("focus", isRemove(r.focus) ? undefined : r.focus);
  if (r.aliases) set("aliases", isRemove(r.aliases) ? undefined : splitList(r.aliases));

  for (const f of LINK_FIELDS) {
    const v = r[f];
    if (!v) continue;
    if (isRemove(v)) set(["links", f], undefined, `links.${f}`);
    else set(["links", f], f === "orcid" ? orcidUrl(v) : checkUrl(f, v), `links.${f}`);
  }
  if (r.showEmail) {
    if (/^y/i.test(r.showEmail)) {
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(r.email || "")) {
        changes.push("note: asked to show email, but the export has no respondent email (turn on \"Record name\" in Forms)");
      } else set(["links", "email"], r.email.toLowerCase(), "links.email");
    } else if (/^n/i.test(r.showEmail)) set(["links", "email"], undefined, "links.email");
  }

  // Body: bio paragraph(s) + "**Research interests:** a · b · c".
  const INT = /^\*\*Research interests:\*\*.*$/m;
  let body = person.body.trim();
  if (r.bio) {
    const keep = body.match(INT)?.[0];
    const bio = isRemove(r.bio) ? "" : r.bio.replace(/\r/g, "").trim();
    body = [bio, keep].filter(Boolean).join("\n\n");
    changes.push(isRemove(r.bio) ? "remove bio" : "bio updated");
  }
  if (r.interests) {
    const line = isRemove(r.interests) ? "" : `**Research interests:** ${splitList(r.interests).join(" · ")}`;
    body = INT.test(body) ? body.replace(INT, line).trim() : [body, line].filter(Boolean).join("\n\n");
    changes.push(isRemove(r.interests) ? "remove research interests" : "research interests updated");
  }
  person.body = body ? `\n${body}\n` : "";
  return { person, changes };
}

// ------------------------------------------------------------------ photos
function photoNames(cell) {
  if (!cell) return [];
  try {
    const arr = JSON.parse(cell);
    if (Array.isArray(arr)) return arr.map((x) => x.name || path.basename(new URL(x.link).pathname));
  } catch { /* not JSON */ }
  return cell.split(/[;\n]/).map((s) => s.trim()).filter(Boolean).map((s) => {
    try { return decodeURIComponent(path.basename(new URL(s).pathname)); } catch { return path.basename(s); }
  });
}

function findPhoto(dir, r, slug) {
  if (!dir) return null;
  const files = fs.readdirSync(dir, { recursive: true }).map(String)
    .filter((f) => /\.(jpe?g|png|webp|heic|tiff?)$/i.test(f));
  const wanted = photoNames(r.photo);
  for (const w of wanted) {
    const hit = files.find((f) => path.basename(f) === w) ?? files.find((f) => norm(path.basename(f)) === norm(w));
    if (hit) return path.join(dir, hit);
  }
  const bySlug = files.find((f) => path.basename(f).replace(/\.[^.]+$/, "") === slug);
  if (bySlug) return path.join(dir, bySlug);
  const n = norm(r.fullName);
  const byName = files.filter((f) => norm(path.basename(f)).includes(n));
  return byName.length === 1 ? path.join(dir, byName[0]) : null;
}

// ------------------------------------------------------------------ main
async function main() {
  const args = parseArgs(process.argv.slice(2));
  if (args.help || !args.file) {
    console.log("usage: npm run import:profiles -- <responses.xlsx|.csv> [--photos <folder>] [--write]");
    process.exit(args.help ? 0 : 1);
  }
  const peopleDir = path.join(args.root, "src", "content", "people");
  const assetDir = path.join(args.root, "src", "assets", "people");
  if (args.photos && !fs.existsSync(args.photos)) throw new Error(`photo folder not found: ${args.photos}`);

  const people = loadPeople(peopleDir);
  const responses = toResponses(await readTable(args.file));

  const results = new Map(); // slug -> { person, changes, photo }
  const problems = [];
  for (const r of responses) {
    try {
      const { person, changes } = plan(r, people);
      if (person.created && !people.includes(person)) people.push(person);
      const photo = r.photo || args.photos ? findPhoto(args.photos, r, person.slug) : null;
      if (r.photo && !photo) {
        changes.push(args.photos
          ? `note: photo "${photoNames(r.photo).join(", ")}" not found in ${args.photos}`
          : "note: a photo was uploaded; pass the downloaded folder with --photos to use it");
      }
      const prev = results.get(person.slug);
      results.set(person.slug, {
        person,
        changes: [...(prev?.changes ?? []), ...changes],
        photo: photo ?? prev?.photo ?? null,
      });
    } catch (e) {
      problems.push(`row ${r._row} (${r.fullName || "no name"}): ${e.message}`);
    }
  }

  for (const [slug, { changes, photo }] of results) {
    console.log(`\n${slug}`);
    for (const c of changes) console.log(`  - ${c}`);
    if (photo) console.log(`  - photo: ${path.relative(process.cwd(), photo)} -> src/assets/people/${slug}.jpg`);
    if (!changes.length && !photo) console.log("  (no changes)");
  }
  if (problems.length) {
    console.log("\nSkipped (fix the answer in Forms or edit the file by hand):");
    for (const p of problems) console.log(`  ! ${p}`);
  }

  if (!args.write) {
    console.log("\nDry run: nothing was written. Re-run with --write to apply.");
    return;
  }

  for (const [slug, { person, photo }] of results) {
    if (photo) {
      await sharp(photo).rotate().resize(PHOTO_SIZE, PHOTO_SIZE, { fit: "cover", position: "attention" })
        .jpeg({ quality: 86, mozjpeg: true }).toFile(path.join(assetDir, `${slug}.jpg`));
      person.doc.set("headshot", `../../assets/people/${slug}.jpg`);
    }
    const file = person.file ?? path.join(peopleDir, `${slug}.md`);
    fs.writeFileSync(file, `---\n${String(person.doc).trimEnd()}\n---\n${person.body}`);
  }
  console.log(`\nWrote ${results.size} profile(s).`);

  const gen = path.join(args.root, "scripts", "illustrations", "people.py");
  if (fs.existsSync(gen)) {
    try {
      execFileSync("python3", ["-B", gen], { stdio: "inherit" });
    } catch (e) {
      console.warn(`warning: could not refresh the People illustrations (${e.message}); run: python3 -B ${gen}`);
    }
  }
  console.log("\nNext: npm run build, look over the changes, then commit and push.");
}

main().catch((e) => {
  // Debugging block: say what failed and where.
  console.error(`[import-profiles] ${e.name}: ${e.message}`);
  if (process.env.DEBUG) console.error(e.stack);
  else console.error("(set DEBUG=1 for the full stack trace)");
  process.exit(1);
});
