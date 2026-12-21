// Site-wide singletons (identity, contact, social, navigation).
// Kept here rather than in a content collection so layout components can
// import them directly.
//
// ⚙️  EDIT THIS FIRST: replace every placeholder below with your lab's details.
//    (Tip: ask Claude to "fill in src/data/site.ts for my lab" and paste your
//    name, institution, and a one-line mission.)

export interface NavItem {
  label: string;
  href: string;
}

export interface SiteConfig {
  name: string;
  shortName: string;
  // One line under the name in the logo lockup on the homepage.
  tagline: string;
  pi: string;
  institution: string;
  // Web page of the institution (linked in the footer).
  institutionUrl?: string;
  // Short form used in the logo lockup ("CMVS · University of Oulu").
  institutionShort: string;
  university: string;
  url: string;
  description: string;
  email: string;
  phone: string;
  address: string[];
  mapQuery: string;
  // Share link of the Microsoft Forms "Team profile" form (docs/profile-form.md).
  // When set, profile pages show an "Update your profile" link.
  profileFormUrl?: string;
  social: {
    scholar?: string;
    twitter?: string;
    github?: string;
  };
  nav: NavItem[];
}

export const site: SiteConfig = {
  name: "Mourad Oussalah Research Group",
  shortName: "Oussalah Group",
  tagline: "Trustworthy AI for language, images and sensor data",
  pi: "Prof. Mourad Oussalah",
  institution: "Centre for Machine Vision and Signal Analysis (CMVS)",
  institutionUrl: "https://www.oulu.fi/en/research-groups/centre-for-machine-vision-and-signal-analysis",
  institutionShort: "CMVS",
  university: "University of Oulu",
  // Your production URL (used for canonical links + sitemap). Set your domain.
  url: "https://mourad-team.github.io",
  description:
    "We develop trustworthy AI that understands language, images and sensor data, from large language models for clinical text and social media analysis to computer vision, remote sensing and data fusion, with applications in health, crisis response and environmental resilience.",
  // Leave email/phone empty to hide them on the site.
  email: "",
  phone: "",
  address: [
    "Centre for Machine Vision and Signal Analysis (CMVS)",
    "University of Oulu",
    "Pentti Kaiteran katu 1",
    "90570 Oulu, Finland",
  ],
  mapQuery: "University of Oulu, Pentti Kaiteran katu 1, 90570 Oulu, Finland",
  // Paste the form's share link here once it exists (see docs/profile-form.md).
  profileFormUrl: "",
  social: {
    scholar: "https://scholar.google.com/citations?user=X3E7Aj0AAAAJ&hl=en",
    // twitter: "https://twitter.com/yourhandle",
    // github: "https://github.com/yourorg",
  },
  nav: [
    { label: "People", href: "/people" },
    { label: "Research", href: "/research" },
    { label: "Publications", href: "/publications" },
    { label: "Datasets", href: "/datasets" },
    { label: "Workshops", href: "/workshops" },
    { label: "Lab Life", href: "/lab-life" },
    // Add back when there is content: { label: "Figures", href: "/figures" },
    { label: "Contact", href: "/contact" },
  ],
};
