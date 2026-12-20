# Specification — New Document Types & Variants

All new templates follow the Brigid invariant: `main.tex` remains 10–20 lines with zero preamble clutter, and all styling/content toggles live in `params.tex`.

---

## 1. Conference Poster (`templates/poster` + `core/brigid-poster.cls`)

### Purpose
A0/A1/A2 landscape or portrait research poster grounded in `Presentation_Temp_1`'s accent system (`crimson` `#DC143C` + `accent` `#EC5800`) and `Report_Template_1`'s clean serif/sans clarity.

### Technical Design
- **Base Engine:** `tikzposter` or `tcolorbox` (`poster` library — built into `tcolorbox`, zero external dependency risk, exact control over grids/columns!). Let's compare:
  - `tcolorbox` `[poster]` library (`\tcbposter`) works natively with `geometry` (`a0paper`, `landscape` / `portrait`), inherits `brigid-theme.sty` palettes seamlessly, and avoids `tikzposter` font-scaling quirks!
- **Key Parameters (`\BrigidPosterSetup{...}`):**
  - `size = a0paper | a1paper | a2paper`
  - `orientation = landscape | portrait`
  - `columns = 3 | 4` (landscape) or `2` (portrait)
  - `theme = crimson | navy | forest | slate | classic`
  - `title`, `authors`, `affiliations`, `event`, `logo`, `secondary logo`, `qr url` / `footer note`
- **Layout Zones:**
  - **Header Banner:** Left institutional logo, centered bold title + authors/affiliations, right QR code (`qrcode` or TikZ link badge) / secondary logo.
  - **Multi-Column Poster Grid:** Crisp titled blocks (`posterblock`) with soft tint body (`#FBFBFB` / `brigidBg`), colored/accent headers (`crimson!15` or solid accent), supporting equations, `pgfplots` figures, `booktabs` tables, and compact references.
  - **Footer Strip:** Event name, contact email, repository URL.

---

## 2. Lecture / Formula Notes & Cheat Sheet (`templates/notes` + `brigid.cls [notes]`)

### Purpose
Dense, structured study notes, course lecture summaries, or multi-column exam formula sheets.

### Technical Design
- **Document Option:** `\documentclass[notes]{brigid}` (built on `article` with `compact` margins `0.6in–0.75in`, optional `twocolumn` or `multicol` grid).
- **Modes (`note layout = standard | cheatsheet`):**
  - `standard`: Single-column lecture notes with marginal/header metadata (`Course`, `Lecture #`, `Topic`, `Date`), theorem/definition/example boxes, and compact spacing (`spacing = single`, `paragraph style = skip`).
  - `cheatsheet`: Multi-column (`columns = 2 | 3`, optional `landscape`) dense formula card using tiny crisp headings, compact `tcolorbox` formula cards (`formulabox`), and minimal margins.
- **Included Environments:** `definition`, `theorem`, `lemma`, `example`, `notebox`, `keypoint`, `formulabox`.

---

## 3. Research Proposal / Statement of Purpose (`templates/proposal` + `brigid.cls [proposal]`)

### Purpose
Focused 2–6 page academic research proposal, PhD/Master's synopsis, or Statement of Purpose (SOP) bridging `Report_Template_1` formality with `Double_Helic` compactness.

### Technical Design
- **Document Option:** `\documentclass[proposal]{brigid}`.
- **Title Style (`title style = compact | modern`):** Clean top metadata banner (Applicant/Author, Target Program/Agency, Supervisor/Lab, Date, Optional Institutional Logo) without wasting a separate cover page, followed by optional framed executive summary (`show abstract = true`) and tight section rhythm (`onehalf` or `1.25` stretch).
- **Built-in Helpers:**
  - **Timeline / Milestone Table:** Clean `tabularx` + `booktabs` Gantt-like milestone table (`Phase | Deliverable | Timeline`).
  - **Objectives / Research Questions Box:** Parameterized `keypoint` callout.

---

## 4. Two-Column Journal Preprint (`templates/preprint` or `article` `[twocolumn]` upgrade)

### Purpose
APS Physical Review / IEEE-style two-column scientific preprint with full-width spanning title, author block, and framed abstract.

### Technical Design
- **Spanning Header:** When `twocolumn` is passed to `\documentclass[article,twocolumn]{brigid}`, `\BrigidFrontMatter` wraps `\BrigidTitle` and `\BrigidAbstract` inside `\twocolumn[...]` cleanly (`\@twocolumnfalse` handled transparently) instead of cramming the title into column 1.
- **Wide Float Support:** Documented examples of `figure*`, `table*`, and `widetext` (`cuted` / `multicol` or clean `strip`) for wide equations/tables across both columns.
- **Template Variant:** Either showcase `twocolumn` cleanly inside `templates/article/` (via a commented toggle or `templates/preprint/`) so both single-column chapter and two-column paper workflows are one toggle apart.

---

## 5. Assignment Solution & Grading Toggle (`brigid.cls [assignment]` enhancement)

### Purpose
Allows one assignment source file to build both the **Problem Sheet** (student handout) and the **Solution Key** (submission / TA key).

### Technical Design
- **New Parameter (`brigid-params.sty`):**
  - `show solutions = true | false` (default `true` for student submissions, `false` to print problem statements only).
- **New Environments:**
  - `\begin{solution} ... \end{solution}`: Renders a cleanly styled solution block (`brigidBg`, subtle left accent rule, bold `Solution.` header) when `show solutions = true`, and suppresses content cleanly (`comment` / `environ` capture) when `show solutions = false`.
  - `\marks{5}` / `\points{10}`: Clean right-aligned point badge on problem headings/items (`[10 pts]`), optionally summed or totaled.
