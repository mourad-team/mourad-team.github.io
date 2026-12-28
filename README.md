# Mourad Oussalah Research Group

Source code for the website of the **Mourad Oussalah Research Group** at the
[Centre for Machine Vision and Signal Analysis (CMVS)](https://www.oulu.fi/en/research-groups/centre-for-machine-vision-and-signal-analysis),
University of Oulu, Finland. The group is led by **Prof. Mourad Oussalah**.

### 🌐 Live site: **[mourad-team.github.io](https://mourad-team.github.io)**

## Research areas

- **Natural language processing & LLMs**: summarization, semantic similarity, factual consistency and explainable large language models
- **Social media & online harms**: hate speech, abusive language, radicalization and misinformation detection
- **AI for health & wellbeing**: clinical text, medical imaging, mental health and wearable digital phenotyping
- **Computer vision & remote sensing**: tracking, segmentation, image forensics, satellite and SAR imagery
- **Environment, water & crisis informatics**: hydrology and snow monitoring, water quality, crisis communication
- **Recommender systems & personalization**: explainable, health- and sustainability-aware recommendation
- **Data fusion & uncertainty reasoning**: possibility theory, fuzzy sets, evidence theory, multi-sensor fusion

The [Publications](https://mourad-team.github.io/publications) page lists the group's full record
(376 papers, imported from [Prof. Oussalah's Google Scholar profile](https://scholar.google.com/citations?user=X3E7Aj0AAAAJ&hl=en)),
and each member's profile page lists their own papers from that record.

## The team

| Name | Role |
| :--- | :--- |
| **Mourad Oussalah** | Professor, Principal Investigator |
| Mehrdad Rostami | Postdoctoral Researcher |
| Aleka Ayalew | Doctoral Researcher |
| Rabiul Hasan | Doctoral Researcher |
| Moinul Islam | Doctoral Researcher |
| Getnet Demil Jenberia | Doctoral Researcher |
| Vishal Kumar | Doctoral Researcher |
| Maryam Munawar | Doctoral Researcher |
| Fuzel Shaik | Doctoral Researcher |
| Fahim Istiak | Project Researcher |
| Nour Mitiche | Project Researcher |
| Amir Mollazadeh Sardroudi | Research Assistant |
| Syed Mahim | Research Assistant |

Each member has a profile page at `https://mourad-team.github.io/people/<slug>`, where the slug is
the file name in `src/content/people/` (for example `m-oussalah`).

## Contact

Centre for Machine Vision and Signal Analysis (CMVS)
University of Oulu
Pentti Kaiteran katu 1
90570 Oulu, Finland

## Updating the website

The site is built with [Astro](https://astro.build) and [Tailwind CSS](https://tailwindcss.com).
All content is plain Markdown, so most updates mean adding or editing a single file:

**Team members:** you can add or update your own profile through the group's Microsoft Form
(the link is sent to the team by email). Each response updates the website automatically
through a Power Automate flow and the "Profile form response" GitHub Action; see
[docs/profile-form.md](docs/profile-form.md).

**New publications** are added automatically every Monday by the "Sync publications from
OpenAlex" GitHub Action: it adds Prof. Oussalah's new papers listed on
[OpenAlex](https://openalex.org) under his ORCID iD, with suggested research areas to check
(each new file says it was added automatically). It needs the repository secret
`OPENALEX_API_KEY`, a free key from openalex.org/settings/api. To block a paper, delete its file
or put its OpenAlex id in the `ignore` list of `scripts/data/openalex-sync.json`. Details are at
the top of `scripts/sync-openalex.mjs`; try it locally with `npm run sync:publications`.
The same run moves a preprint to its published version once that appears, and fills in each
paper's `date` (when it became available online), which orders papers within a year. A date
can be set by hand, e.g. to the IEEE Xplore date when the conference date is much earlier.


| What to change | Where |
| :--- | :--- |
| Group name, PI, contact details, navigation | `src/data/site.ts` |
| Team members (one file per person) | `src/content/people/` |
| Headshots (square, about 600 px) | `src/assets/people/` |
| Publications (one file per paper) | `src/content/publications/` |
| Datasets (one file per dataset; banner from `scripts/illustrations/datasets.py`) | `src/content/datasets/` |
| Research topics used to group papers | `src/content.config.ts` and `src/lib/content.ts` (keep both in sync) |
| Figures from papers (shown only when `rightsConfirmed: true`) | `src/content/figures/` |
| Group photos for the Lab Life page | `src/content/gallery/` and `src/assets/gallery/` |

### Run it locally

Requires Node.js 22.12 or newer.

```bash
npm install
npm run dev        # http://localhost:4321
```

| Command           | Action                                            |
| :---------------- | :------------------------------------------------ |
| `npm install`     | Install dependencies                              |
| `npm run dev`     | Start the local dev server at `localhost:4321`    |
| `npm run build`   | Build the production site to `./dist/`            |
| `npm run preview` | Preview the production build locally              |
| `npx astro check` | Type-check `.astro` files and content frontmatter |

Run `npm run build` before pushing to make sure every content file is valid.

### Publishing

Every push to `main` rebuilds the site and publishes it to GitHub Pages through
`.github/workflows/deploy.yml`. Progress is visible in the repository's **Actions** tab, and the
live site updates within a couple of minutes. See [SETUP.md](./SETUP.md) for Pages settings, a
custom domain and the optional weekly citation refresh.

### A note on figure copyright

A figure is shown only if its file sets `rightsConfirmed: true` (the default is `false`). Only
mark figures you have the right to post, such as open-access or CC-licensed figures, or your own
author-reuse rights.

## Credits and license

Built on the open-source
[lab-website-template](https://github.com/bchcohenlab/lab-website-template) by the Cohen
Laboratory of Translational Neuroimaging, released under the MIT License. See [LICENSE](./LICENSE).

Topic icons are from [Lucide](https://lucide.dev) (ISC License). Type is set in
[Newsreader](https://github.com/productiontype/Newsreader) and [Inter](https://rsms.me/inter/)
(SIL Open Font License).
