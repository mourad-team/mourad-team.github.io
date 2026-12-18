# Team profile form (Microsoft Forms)

Team members update their own People page profile through a Microsoft Form. The form link is
**not published on the website**: send it to the team by email. Each submitted response updates
the website by itself, a few minutes later.

```
member submits the form ──► Power Automate flow ──► GitHub Action "Profile form response"
                                                     │  checks the answers and the sender
                                                     │  writes src/content/people/<slug>.md
                                                     └► builds, commits and deploys ──► live
```

If the automation is not set up (or for a batch of old responses), the manual import in
section 2 does the same job from the Excel export.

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

Copy the form's share link and send it to the team by email. Keep `profileFormUrl` in
`src/data/site.ts` empty so the link stays off the public website (if it is ever set, every
profile page shows an "Update your profile" link to it).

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

## 3. Automatic updates with Power Automate (once, about 15 minutes)

A Power Automate flow sends every new response to GitHub, where the workflow
`.github/workflows/profile-form.yml` runs the same importer as section 2 and publishes the
result. It uses only standard connectors (Microsoft Forms, OneDrive for Business, GitHub), so no
premium licence is needed.

### What you need

- The form from section 1, owned by your University of Oulu account.
- A GitHub account with **write access** to `mourad-team/mourad-team.github.io`. The flow acts as
  this account, so a maintainer's account is the right choice.

### Build the flow

In [make.powerautomate.com](https://make.powerautomate.com), choose **Create › Automated cloud
flow**, name it "Team profile to website", pick the trigger **When a new response is submitted
(Microsoft Forms)** and add these steps:

1. **When a new response is submitted**: Form Id = *Team profile*.
2. **Get response details** (Microsoft Forms): Form Id = *Team profile*, Response Id = *Response Id*
   from step 1.
3. **Initialize variable**: Name `photoUrl`, Type *String*, Value empty.
4. **Condition**: left value the expression `empty(<Photo>)` (click **fx**, type `empty(`,
   pick *Photo* on the Dynamic content tab, type `)`), **is equal to**, right value the
   expression `false`. `empty()` also covers an answer that comes back as nothing at all.
   In the **True** branch:
   1. **Create share link** (OneDrive for Business). For *File*, switch to an expression and
      enter `first(json(<Photo>))?['id']`, where `<Photo>` is the *Photo* answer picked from the
      dynamic content list. Link type *View*, Link scope *Anyone*.
   2. **Set variable**: `photoUrl` = *Web URL* from the share link step.

   Leave the **False** branch empty.
5. **Compose**: paste the template below, then replace each `<...>` placeholder (keep the quotes around it)
   with the matching answer from the dynamic content list of
   step 2. Use *Responders' Email* and *Submission time* for the last two fields and the
   `photoUrl` variable for the photo link.

   ```json
   {
     "answers": {
       "fullName": "<Full name>",
       "kind": "<Is this a new profile or an update?>",
       "group": "<Group>",
       "role": "<Role / job title>",
       "focus": "<Research focus (one line)>",
       "bio": "<Short bio>",
       "interests": "<Research interests>",
       "aliases": "<Other names you publish under>",
       "university": "<University of Oulu profile page>",
       "orcid": "<ORCID iD>",
       "scholar": "<Google Scholar profile>",
       "linkedin": "<LinkedIn profile>",
       "website": "<Personal website>",
       "twitter": "<X / Twitter profile>",
       "showEmail": "<Show my university email on the website?>",
       "photo": "<Photo>"
     },
     "email": "<Responders' Email>",
     "submitted": "<Submission time>",
     "photoUrl": "<photoUrl variable>"
   }
   ```

6. **Create a repository dispatch event** (GitHub). Sign in with the GitHub account above when
   asked; on GitHub's authorization page click **Grant** next to **mourad-team** under
   *Organization access* before **Authorize**, or the step later fails with 404. Repository owner `mourad-team`, Repository name `mourad-team.github.io`, Event type
   `profile-form-response`, Client payload = *Outputs* of the Compose step.

Save the flow, then submit a test response to the form as yourself (for example, an unchanged
update of your own profile) and check both sides:

- Power Automate: **My flows › Team profile to website › Run history** shows *Succeeded*.
- GitHub: the **Actions** tab shows a "Profile form response" run. An unchanged profile ends
  green with "No changes to the site".

### Things that can go wrong

- **The GitHub step fails with 404 or "Resource not accessible".** The GitHub account has no
  write access to the repository, or the `mourad-team` organization restricts third-party apps.
  An organization owner can allow the app under **GitHub › mourad-team › Settings › Third-party
  access › OAuth app policy**.
- **The photo step fails, or the run says "the photo was not"**. The university may not allow
  *Anyone* links. The profile text is still published; download the photo from
  **OneDrive › Apps › Microsoft Forms › Team profile** and import it by hand (section 2,
  `--photos`), or ask IT to allow anonymous view links for this folder.
- **Compose shows the payload as one long string with backslashes.** The template was pasted
  with a typo, so it was not read as JSON. Paste it again and only replace the placeholders.

### What the workflow does with a response

- It runs `import-profiles.mjs` with `--require-identity`: a response is applied only when the
  respondent's university email matches the profile (every part of the email's name before
  the @ appears in the profile's name or its aliases, or it is the email stored on the profile).
  So people can create and update only their own profile. Anything else is refused, and a
  maintainer can import it by hand.
- It builds the site, commits the change to `main` as `github-actions[bot]` with the message
  "Update profile from the team form: <slug>", and starts the deployment.
- If part of a response was refused (wrong person, invalid link, unreachable photo), everything
  valid is still published and the run is marked as failed. GitHub emails a failed run to the
  account that set up the flow, and the **Apply the response** step of that run explains why.
- The Actions log is public. It lists the changes made to the profile (which go on the website
  anyway) but never the respondent's email address, and that email only appears on the website
  if they chose "Show my university email".
