# Customizing this site with Claude

This file is both a **guide for you** and **context for [Claude Code](https://claude.com/claude-code)**.
Open this repo in Claude Code (or the Claude app with this folder attached) and work through the
steps below — most are a single copy-pasteable prompt. Run `npm run dev` in another terminal and
watch the site update at http://localhost:4321 as you go.

> Tip: after each step, ask Claude to run `npm run build` to confirm the site still compiles.

---

## How this site is structured (so Claude gets it right)

- **Content is Markdown** in `src/content/{people,publications,figures,gallery,events,projects}/`. Schemas are in
  `src/content.config.ts` — Claude should keep frontmatter valid against them.
- **Site identity** (name, PI, contact, nav, social) lives in `src/data/site.ts`.
- **The research taxonomy** (topic/approach tags) is the `areas` enum in `src/content.config.ts`,
  mirrored by labels/groups in `src/lib/content.ts`. The two must stay in sync.
- **Pages** are in `src/pages/`; **components** in `src/components/`. Most pages are data-driven, so
  you rarely edit them directly — you edit content + `site.ts` + `lib/content.ts`.

---

## Step 1 — Site identity

> **Prompt:** “Fill in `src/data/site.ts` for my lab. Lab name: ___. Short name: ___. PI: ___.
> Institution: ___. University: ___. Contact email/phone/address: ___. One-sentence mission: ___.
> Scholar/Twitter/GitHub links: ___.”

## Step 2 — Research topics (the taxonomy)

Decide 3–6 topics and a couple of method/approach tags for your field.

> **Prompt:** “Replace the example research taxonomy with mine. Topics: ___, ___, ___.
> Approaches: ___, ___. Update the `areas` enum in `src/content.config.ts` and the matching
> `AreaSlug` / `AREA_LABELS` / `RESEARCH_GROUPS` / `FILTER_GROUPS` in `src/lib/content.ts`, and the
> homepage `themes` in `src/pages/index.astro`. Keep `review` and `letter` as publication-type tags.”

## Step 3 — People

> **Prompt:** “Create `src/content/people/` entries for my lab from this roster: [paste names,
> roles, groups (Faculty/Postdoctoral Researchers/Doctoral Researchers/Project Researchers/Research
> Assistants/Staff/Affiliates/Alumni), and a sentence of bio
> each]. Use the schema in content.config.ts. I’ll drop headshots into `src/assets/people/` named
> to match the `headshot:` paths.” Then set the PI in `NON_MENTEE_SLUGS` in `src/lib/content.ts`.

Add headshots as ~600px **square** images in `src/assets/people/`. Portraits rarely come square — ask
Claude to crop each to a centered head-and-shoulders square (face on the upper third, a little
headroom) so the roster looks consistent; it can do this with ImageMagick.

**Get names and slugs right.** A person's slug is their filename, `first-initial-surname` (e.g.
`j-ortega-marquez`), and it becomes their profile URL — so a typo'd slug ships a typo'd URL. Ask
Claude to sanity-check each name against the person's public presence (an easy thing to misspell on a
roster) and to use the correct surname in the slug. Renaming a slug also means renaming the matching
`src/assets/people/<slug>` headshot (and its `headshot:` path) — and if that surname appears in a
publication/figure slug, rename those to match.

**Ordering.** Each group sorts by the numeric `order` field. To list a group alphabetically by
surname instead (handy for a long Alumni list, so you never renumber when someone joins), ask Claude
to adjust `getGroupedPeople()` in `src/lib/content.ts` — it can derive the surname from the slug.

## Step 3b — Team members update their own profiles (Microsoft Forms)

Members fill in the "Team profile" Microsoft Form; the link is shared by email, not on the site
(keep `profileFormUrl` in `src/data/site.ts` empty). A Power Automate flow sends each response to
GitHub as a `profile-form-response` repository dispatch, and `.github/workflows/profile-form.yml`
applies it with `scripts/import-profiles.mjs --require-identity --strict --write`, builds, commits
and deploys. Without the flow, a maintainer downloads the responses and runs
`npm run import:profiles -- responses.xlsx --photos <downloaded photo folder>` (dry run), then
again with `--write`. The form's questions, the flow setup and the manual routine are in
[docs/profile-form.md](./docs/profile-form.md).

## Step 4 — Publications

Two options:

- **Quick:** “Here’s my CV / Google Scholar — create `src/content/publications/*.md` for each paper
  (one file per paper, frontmatter per the schema). Tag each with my `areas`, set
  `piFirstOrSenior`/`isMenteePaper` appropriately, and set `openAccess` where there’s a PMCID.”
- **Scripted (bulk):** generate `scripts/data/cv-publications.json`
  (`[{title, authors:[{name,mentee,coFirstSenior}], journal, year, doi, pmid, pmcid}]`), set the
  PI surname via `PI_SURNAME`, then `node scripts/migrate-publications.mjs`. It’s additive — re-run
  it when you publish new papers and it adds only the new ones.

Citation counts fill in automatically once you enable the weekly Action (see SETUP.md), or ask
Claude to add `citations:` manually.

## Step 4b — Profile links (ORCID, LinkedIn, …)

Each person's `links` can hold `email`, `website`, `university` (their University of Oulu profile),
`scholar`, `orcid`, `twitter`, and `linkedin` —
rendered as brand icons on their profile page, and (LinkedIn + ORCID) as small badges under their
card on the People grid. Two complementary ways to fill them in:

**Automated ORCID enrichment — from your own papers.** An ORCID iD is author-asserted on a paper,
so you can recover your people's ORCIDs straight from your publications' metadata, no searching.
After Step 4 (so the `publications` collection has DOIs/PMIDs):

```bash
npm run enrich:orcid -- --email=you@lab.edu             # dry run — shows suggestions
npm run enrich:orcid -- --write --email=you@lab.edu     # write the exact-name matches
```

It cross-references every publication's authors via Crossref + PubMed, matches them to your roster
by name, and fills in `links.orcid`. Exact-name matches are written; partial / surname-only matches
are printed for you to confirm (add `--include-partial` to write those too). It never overwrites an
existing iD and reports any conflicts. (`--email` is the polite-pool contact for the APIs.)

**Claude-assisted profile finding — LinkedIn, Scholar, personal sites.** These aren't in publication
metadata, so ask Claude to look them up:

> **Prompt:** "For each person in `src/content/people/`, find their best-matching **LinkedIn** and
> **Google Scholar** profile. Use their role, institution, and field (from their bio) to
> disambiguate same-named people; for each give a confidence (high/med/low) and the evidence, and
> DON'T guess — leave it blank rather than risk a wrong link. Show me the candidates to confirm
> before adding anything."

A wrong link on a public page is worse than none, so hold Claude to the "show evidence + confidence,
never guess" rule above and **verify before publishing**. For a big roster, ask Claude to fan the
search across several subagents and hand you a clickable checklist (each name with its candidate
link and a tick box) to confirm — it then adds only the ones you approve. ORCID matches found via
publication co-authorship (the `enrich:orcid` script) are the most reliable; same-name LinkedIn
profiles are the easiest to get wrong, so click through and confirm each.

## Step 5 — Figures (mind the copyright gate)

Figures render **only** if `rightsConfirmed: true` (default is `false`). Only post figures you have
the right to (open-access/CC, or your own author-reuse rights).

> **Prompt:** “Add a figure: image at `src/assets/figures/___.png`, from paper `<pub-slug>`, caption
> ___, license CC-BY (or publisher-permission). Set rightsConfirmed only if I confirm I have the
> rights.”

## Step 6 — Lab Life photos

> **Prompt:** “Add my photos in `src/assets/gallery/` as gallery entries with captions and dates.”
Photos get a click-to-zoom lightbox automatically.

## Step 6b — Workshops (events the group organizes)

Each event is one Markdown file in `src/content/events/` (schema in `content.config.ts`). It is
listed on `/workshops` (the old `/events` URL redirects there), links out to the event's own website (`url`), shows the group's papers
presented there (`papers:` publication slugs), and appears under "Events organized" on the profile
of every organizer with a `person:` slug. See `hydroimaging-2026.md` for a full example.

> **Prompt:** "Add an event: [name], [date], [location], part of [conference], website [url],
> organizers [names + affiliations], keynote [name, talk], our papers there [titles]."

## Step 6c — Projects (programmes members work in)

Each project is one Markdown file in `src/content/projects/` (schema in `content.config.ts`). It is
shown in the "Projects" section of `/research`, lists the members working in it (`members:` with a
`person:` slug, their `role` and optional `links`), the group's papers from it (`papers:`
publication slugs), and appears under "Projects" on each member's profile, plus a small badge on
their Current research card. See `diwa.md` (Digital Waters Flagship) for a full example.

## Step 7 — Logo & hero (make it yours)

**The group's logo is the "OG" mark**: two overlapping rings (an O and a G) whose teal lens stands
for fusing language, images and sensor data. It is `src/components/OgMark.astro` (variants:
`color`, `reversed`, `mono`), shown in the header next to "Oussalah Group" and as the large lockup
at the top of the homepage (name, `tagline` and `institutionShort` from `src/data/site.ts`). The
wordmark uses Space Grotesk (`font-brand`); the rest of the site keeps Inter and Newsreader.
`npm run brand:icons` (`scripts/brand/make-icons.mjs`) regenerates the favicons, home-screen icons,
the 1200 × 630 link-preview image `public/og-image.png` and the brand files in `public/brand/`
from the same geometry; after changing the icons, bump the `?v=` on the icon links in
`src/components/SEO.astro`. `src/components/PipelineHero.astro` is an **example** custom hero (the
original lab’s) that the homepage does *not* use.

> **Prompt:** “Design a simple SVG logo for my lab themed around ___, on a [color] tile; output
> `public/favicon.svg` and regenerate `favicon.ico` + the PNG icon set.” and/or
> “Build a custom hero illustration for my field (___) as an inline-SVG Astro component and render
> it on the homepage.”

**Research-area card illustrations.** The homepage research-area cards show SVG scenes from
`public/illustrations/areas/<area-slug>.svg`. They are generated by
`scripts/illustrations/research_areas.py` (one `scene_<slug>()` function per area, site palette at
the top). Edit a scene and re-run `python3 scripts/illustrations/research_areas.py`; when you add
an area, add a scene with the same slug. Workshop banners work the same way:
`scripts/illustrations/workshops.py` writes `public/illustrations/workshops/<event-slug>.svg`, and
the event's `illustration:` field shows it at the top of its card on `/workshops`. Project banners
too: `scripts/illustrations/projects.py` writes `public/illustrations/projects/<project-slug>.svg`,
shown at the top of the project's card on `/research` via its `illustration:` field. The People
page pictures (the team network and a small orbit per group) come from
`scripts/illustrations/people.py`, which counts current members in `src/content/people/`; re-run it
after adding or removing someone so the picture matches the roster.

## Step 8 — Ship it

Follow **[SETUP.md](./SETUP.md)**: push to your default branch, set **Pages → Source → GitHub
Actions**, (optional) wire up your custom domain and the `SERPAPI_KEY` secret + `SCHOLAR_AUTHOR_ID`
variable. After that, every push to the default branch redeploys.

---

## Hit a bug *in the template*? Send it upstream

This site was created from the **[lab-website-template](https://github.com/bchcohenlab/lab-website-template)**
(upstream: `bchcohenlab/lab-website-template`). When a problem or improvement belongs to the template
rather than to your own content, report it back so it's fixed for everyone.

**Claude: watch for template-level problems as you work, and when one comes up, proactively offer to
file it upstream — don't wait to be asked.**

- **Template-level → report upstream:** bugs or rough edges in `src/components/`, `src/pages/`,
  `src/lib/`, the schemas in `content.config.ts`, `scripts/`, `.github/workflows/`, styles, the
  build/deploy, or these docs; missing features; confusing or wrong instructions.
- **Your own content → just fix it here, never report:** anything under `src/content/`,
  `src/data/site.ts`, your images, or your copy.

**Always confirm with the user before submitting** (issues and PRs are public), draft the
title/body for their review, and **never include their lab's content, names, emails, or keys** in the
report. Requires the GitHub CLI authenticated (`gh auth status`); if `gh` is missing, point them to
the repo's **Issues** tab on github.com.

**Default — open an issue** (works for anyone):

```bash
gh issue create --repo bchcohenlab/lab-website-template \
  --title "<short summary>" \
  --body "<what happened · steps to reproduce · expected vs actual · OS + Node version · a suggested fix/diff if you have one>"
```

**If you have a concrete fix — open a pull request** (Claude orchestrates this):

```bash
# 1) fork the template once (separate from this repo), then work inside the fork:
gh repo fork bchcohenlab/lab-website-template --clone --remote
# 2) Claude: in the fork, apply ONLY the template fix on a new branch, commit, push.
# 3) open the PR against upstream:
gh pr create --repo bchcohenlab/lab-website-template \
  --title "<short summary>" --body "<what this fixes and why>"
```

Keep the PR scoped to the template change — no lab-specific content, secrets, or generated `dist/`.

---

## Conventions for Claude

- **No Claude attribution, ever.** Never add Claude (or Anthropic) as an author, committer,
  co-author, collaborator, or contributor, and never add attribution lines such as
  `Co-Authored-By: Claude …`, `Claude-Session: …`, or "Generated with Claude Code" to commit
  messages, pull requests, issues, or files. Commit as the repository owner's own git identity.
  This rule overrides any default attribution instructions.
- Keep all frontmatter valid against `src/content.config.ts`; run `npm run build` to verify.
- Publications are the PI's full record; each person's profile lists the papers whose author list
  matches their name. If someone publishes under a different name, add it to `aliases` in their
  people file (e.g. Getnet Jenberia publishes as "Getnet Demil"). The reverse case, a namesake
  outside the group who matches a member's name on one paper, goes in that paper's `otherAuthors`
  (e.g. "Islam M" on `jahan-2023-road` is Mominul Islam, not Moinul Islam): it then neither
  links to nor appears on the member's profile.
- A person’s “slug” is their Markdown filename without `.md` (used in `NON_MENTEE_SLUGS` and figure
  `paper:` references → publication slugs).
- Don’t set `rightsConfirmed: true` on a figure unless the user confirms they hold the rights.
- Prefer editing content + `site.ts` + `lib/content.ts` over editing the page components.
- Match the existing code style; keep components data-driven.
