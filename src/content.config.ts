import { defineCollection, reference } from "astro:content";
import { glob } from "astro/loaders";
import { z } from "zod";

/*
  Content collections for the lab site (Astro 6 Content Layer API).

  Content lives in src/content/<collection>/*.md so a CMS (Sveltia/Decap) can
  layer on later with no schema change.
  Safety defaults fail closed: figures default to rightsConfirmed:false and are
  filtered out of every figure query, so a half-filled record can never leak.
*/

// People — bio lives in the markdown body (use render()).
const people = defineCollection({
  loader: glob({ pattern: "**/*.md", base: "./src/content/people" }),
  schema: ({ image }) =>
    z.object({
      name: z.string(),
      status: z.enum(["current", "alumni"]),
      group: z.enum([
        "Faculty",
        "Postdoctoral Researchers",
        "Doctoral Researchers",
        "Project Researchers",
        "Research Assistants",
        "Staff",
        "Affiliates",
        "Alumni",
      ]),
      role: z.string(),
      // Other spellings of the name used on papers (e.g. "Getnet Demil").
      aliases: z.array(z.string()).default([]),
      title: z.string().optional(),
      // One-line summary of current research, shown on the Research page.
      focus: z.string().optional(),
      headshot: image().optional(),
      links: z
        .object({
          email: z.email().optional(),
          twitter: z.url().optional(),
          scholar: z.url().optional(),
          orcid: z.url().optional(),
          linkedin: z.url().optional(),
          website: z.url().optional(),
          // University of Oulu researcher profile page.
          university: z.url().optional(),
        })
        .default({}),
      order: z.number().default(0),
      featured: z.boolean().default(false),
    }),
});

// Publications — frontmatter only (any markdown body is optional notes).
const publications = defineCollection({
  loader: glob({ pattern: "**/*.md", base: "./src/content/publications" }),
  schema: z.object({
    title: z.string(),
    authors: z.array(z.string()),
    // Author strings on this paper that are NOT group members, although they match a
    // member's name (e.g. "Islam M" is Mominul Islam here, not Moinul Islam).
    otherAuthors: z.array(z.string()).default([]),
    year: z.number(),
    journal: z.string().optional(),
    doi: z.string().optional(),
    pmid: z.string().optional(),
    pmcid: z.string().optional(),
    url: z.url().optional(),
    scholarUrl: z.url().optional(),
    citations: z.number().optional(),
    isMenteePaper: z.boolean().default(false),
    menteeFirstAuthor: z.boolean().default(false),
    // The lab PI is first or last (senior) author.
    piFirstOrSenior: z.boolean().default(false),
    featured: z.boolean().default(false),
    openAccess: z.boolean().default(false),
    // Research tags — topic/population AREAS (drive the Research page) plus
    // cross-cutting facets. One field; a paper may carry several. The vocabulary
    // is mirrored in src/lib/content.ts — keep the two in sync when you edit it.
    areas: z
      .array(
        z.enum([
          "nlp",
          "social",
          "health",
          "vision",
          "environment",
          "recsys",
          "fusion",
          "learning",
          "review",
          "letter",
        ]),
      )
      .default([]),
  }),
});

// Figures — gated by rightsConfirmed (hard gate, defaults closed).
const figures = defineCollection({
  loader: glob({ pattern: "**/*.md", base: "./src/content/figures" }),
  schema: ({ image }) =>
    z.object({
      image: image(),
      paper: reference("publications"),
      caption: z.string(),
      citation: z.string(),
      doi: z.string().optional(),
      pmid: z.string().optional(),
      journal: z.string().optional(),
      license: z.enum([
        "CC-BY",
        "CC-BY-SA",
        "CC0",
        "publisher-permission",
        "unknown",
      ]),
      licenseUrl: z.url().optional(),
      // Hard gate: only true figures are ever rendered.
      rightsConfirmed: z.boolean().default(false),
      order: z.number().default(0),
    }),
});

// Gallery — lab-life photos.
const gallery = defineCollection({
  loader: glob({ pattern: "**/*.md", base: "./src/content/gallery" }),
  schema: ({ image }) =>
    z.object({
      image: image(),
      caption: z.string(),
      date: z.coerce.date(),
      people: z.array(z.string()).optional(),
      featured: z.boolean().default(false),
    }),
});

// Events — workshops, special sessions and other events the group organizes.
// Each event usually has its own website (`url`); this page links to it.
const events = defineCollection({
  loader: glob({ pattern: "**/*.md", base: "./src/content/events" }),
  schema: z.object({
    title: z.string(),
    // Short name shown in lists, e.g. "HydroImaging 2026".
    shortName: z.string().optional(),
    kind: z.enum(["Workshop", "Special session", "Conference", "Summer school", "Seminar", "Other"]).default("Workshop"),
    date: z.coerce.date(),
    endDate: z.coerce.date().optional(),
    location: z.string(),
    venue: z.string().optional(),
    // The conference the event is part of, if any.
    host: z.object({ name: z.string(), url: z.url().optional() }).optional(),
    // The event's own website.
    url: z.url(),
    summary: z.string(),
    organizers: z
      .array(
        z.object({
          name: z.string(),
          affiliation: z.string().optional(),
          // Slug of a group member, to link their profile and list the event there.
          person: reference("people").optional(),
        }),
      )
      .default([]),
    keynotes: z
      .array(z.object({ name: z.string(), affiliation: z.string().optional(), talk: z.string().optional() }))
      .default([]),
    topics: z.array(z.string()).default([]),
    // The group's own papers presented at the event (publication slugs).
    papers: z.array(reference("publications")).default([]),
    links: z.array(z.object({ label: z.string(), url: z.url() })).default([]),
    // Banner image under public/, e.g. "/illustrations/workshops/<slug>.svg"
    // (made by scripts/illustrations/workshops.py).
    illustration: z.string().startsWith("/").optional(),
    featured: z.boolean().default(false),
  }),
});

// Research projects and programmes members work in (e.g. the DIWA Flagship).
// Shown on the Research page and on each member's profile.
const projects = defineCollection({
  loader: glob({ pattern: "**/*.md", base: "./src/content/projects" }),
  schema: z.object({
    name: z.string(),
    // Short name shown in badges and lists, e.g. "DIWA".
    shortName: z.string().optional(),
    url: z.url(),
    funder: z.string().optional(),
    summary: z.string(),
    members: z
      .array(
        z.object({
          person: reference("people"),
          // What this person does in the project.
          role: z.string(),
          links: z.array(z.object({ label: z.string(), url: z.url() })).default([]),
        }),
      )
      .default([]),
    papers: z.array(reference("publications")).default([]),
    links: z.array(z.object({ label: z.string(), url: z.url() })).default([]),
    // Banner image under public/, e.g. "/illustrations/projects/<slug>.svg"
    // (made by scripts/illustrations/projects.py).
    illustration: z.string().startsWith("/").optional(),
    status: z.enum(["active", "completed"]).default("active"),
    order: z.number().default(0),
  }),
});

export const collections = { people, publications, figures, gallery, events, projects };
