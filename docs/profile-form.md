# Team profile form (Microsoft Forms)

Team members update their own People page profile through a Microsoft Form. A
maintainer downloads the answers and runs one command that writes them into the site.

```
member fills in the form ──► Forms keeps the answers (Excel) and photos (OneDrive)
                                         │
maintainer downloads both ──► npm run import:profiles ──► review ──► commit & push ──► live
```

## 1. Create the form (once, about 10 minutes)

**Quickest route:** in [forms.office.com](https://forms.office.com), choose **Quick import**
and upload [team-profile-form.docx](team-profile-form.docx). Forms builds all 16 questions from
it. Then make the fixes Quick Import cannot do (listed after the table) and apply the settings
below.

**By hand:** in [forms.office.com](https://forms.office.com), signed in with your University of
Oulu account, create a new form called **Team profile** with this description:

> Use this form to create or update your profile on the Mourad Oussalah Research Group
> website. Leave a question blank to keep what is already on the site. Type **remove** to
> delete something.

Add these questions **in this order, with these exact titles** (the importer finds the
answers by title, so the wording before any brackets must match):

| # | Title | Type | Required | Notes for the subtitle |
|---|---|---|---|---|
| 1 | Full name | Text | Yes | As it should appear on the website, e.g. "Getnet Jenberia". For updates, use the name already on the site. |
| 2 | Is this a new profile or an update? | Choice | Yes | Options: **Update my existing profile**, **Create a new profile** |
| 3 | Group | Choice | No (required for new profiles) | Options: Faculty, Postdoctoral Researchers, Doctoral Researchers, Project Researchers, Research Assistants, Staff, Affiliates, Alumni (I have left the group) |
| 4 | Role / job title | Text | No (required for new profiles) | e.g. "Doctoral Researcher" |
| 5 | Research focus (one line) | Text | No | One sentence shown on the Research page. |
| 6 | Short bio | Text, **Long answer** | No | 2 to 5 sentences, written in the third person. |
| 7 | Research interests | Text | No | Separate with commas, e.g. "Remote sensing, Snow hydrology". |
| 8 | Other names you publish under | Text | No | Separate with commas, e.g. "Getnet Demil". Lets the site find your papers. |
| 9 | University of Oulu profile page | Text | No | Full address, https://www.oulu.fi/en/researchers/... |
| 10 | ORCID iD | Text | No | e.g. 0000-0002-1825-0097 |
| 11 | Google Scholar profile | Text | No | Full address |
| 12 | LinkedIn profile | Text | No | Full address |
| 13 | Personal website | Text | No | Full address |
| 14 | X / Twitter profile | Text | No | Full address |
| 15 | Show my university email on the website? | Choice | No | Options: **Yes**, **No** |
| 16 | Photo | File upload | No | 1 file, up to 10 MB, image types. A clear head-and-shoulders photo; it is cropped to a square automatically. |

After a Quick Import, check these, because the Word file cannot set them:

- **Photo** (question 16): change its type to **File upload** (1 file, 10 MB, image types).
- **Short bio** (question 6): turn on **Long answer**.
- **Required:** turn it on for **Full name** and **Is this a new profile or an update?**
- Choice questions (2, 3 and 15) should show their options as choices. If one came in as a text
  question, change it to **Choice** and add the options from the table.
- Question titles may keep the short hints in brackets; the importer only needs the start of
  each title to match the table.

Then open **Settings** (the "…" menu, then Settings) and set:

- **Who can fill out this form:** Only people in my organization (needed for the photo upload).
- **Record name:** on. This adds the respondent's university email to the answers, used for
  "Show my university email" and to recognise people who type their name differently.
- **One response per person:** off, so people can send corrections later.

Copy the form's share link and put it in `src/data/site.ts` as `profileFormUrl`. Every profile
page then shows an "Update your profile" link, and the People page links to the form for new
members.

## 2. Import the answers (whenever new responses arrive)

1. In Forms, open **Responses** and choose **Open results in Excel**. Save the file, e.g.
   `responses.xlsx`. (A CSV saved from Excel works too.)
2. If anyone uploaded a photo, download the photo folder from your OneDrive:
   **My files › Apps › Microsoft Forms › Team profile › Photo**.
3. From the website folder, preview what would change (nothing is written yet):

   ```bash
   npm run import:profiles -- responses.xlsx --photos ~/Downloads/Photo
   ```

4. If the summary looks right, apply it:

   ```bash
   npm run import:profiles -- responses.xlsx --photos ~/Downloads/Photo --write
   ```

   This updates `src/content/people/`, crops photos to 600 × 600 in `src/assets/people/`, and
   redraws the People page illustrations.
5. Run `npm run build`, look over the changes, then commit and push. The site updates a minute
   later.

You can import the full export every time: unchanged answers produce no changes, and when one
person answered several times the latest answer wins.

### What the importer checks

- An **update** must match an existing profile by name or by an alias (or by the respondent's
  university email). Otherwise that response is skipped and listed with the reason.
- Web addresses must be complete (https://...) and point to the right site (ORCID, LinkedIn,
  Google Scholar, oulu.fi). ORCID iDs may be typed with or without the https://orcid.org/ part.
- A response with any invalid answer is skipped as a whole and listed at the end, so a typo
  never reaches the website. Fix it in Forms (or by hand) and run the import again.
- New profiles get a web address like `/people/a-virtanen` (first initial and surname) and are
  placed last in their group; change `order:` in the file to move them.
