# Feature and expansion recommendations

Priority reflects my judgment of user value, reuse across templates, and maintenance cost. Effort is relative, not a calendar estimate: small is a bounded change, medium spans several components, and large requires a new contract or substantial verification.

## Features I would invest in

| Recommendation | Priority / effort | Why I recommend it | Completion criterion |
| --- | --- | --- | --- |
| Starter and showcase variants | Next / small–medium | Makes the first document easier to write while retaining rich examples for learning. | Every template offers a minimal compiling starter and a separately verified showcase. |
| Parameter reference and fresh preview gallery | Next / medium | Makes the existing suite discoverable; directly helps users choose and customize. | All public keys have defaults/examples; previews are tied to the reviewed source revision. |
| Institution/lab profiles | Soon / medium | Reuses branding and frontmatter conventions across multiple document types. | A local profile supplies metadata/assets/style defaults, project overrides win, and export includes selected profile assets. |
| Draft, review, and final profiles | Soon / medium | Authors repeatedly need line numbers, annotations, and clean final output. | Each mode builds from one source, with tested metadata and annotation behavior. |
| Structured author and affiliation records | Soon / medium–large | Supports multiple authors more clearly than manually formatted strings. | Single/multiple authors and affiliations render correctly in article, slide, and poster adapters. |
| Better teaching workflow | Soon / medium | Assignment and notes support already provide a useful foundation. | Problem numbering, optional points, solutions, and handout/key builds work together. |
| Long-document components | Soon / medium | Tables, appendices, symbols, and chapter workflows are common sources of manual repair. | Real multi-page examples compile with references, captions, and bibliography output intact. |
| Poster size and density profiles | Soon / medium | Fixed dimensions do not establish readable layouts across A0/A1/A2 and orientations. | Each supported profile is visually inspected with short and dense sample content. |
| Presentation delivery variants | Later / medium | Handouts, speaker notes, and backup slides extend an existing workflow. | Documented variants preserve numbering, source notes, and usable print output. |
| Localization | Later / large | The stored language key currently has limited practical value. | A deliberately small supported language set controls labels, hyphenation, dates, and engine/font requirements. |
| Accessibility-oriented output work | Later / large | Reading order, extraction, contrast, and semantic structure matter across the suite. | Named checks and limitations are documented for tested outputs; no blanket conformance claim. |

## Teaching: my preferred first workflow expansion

Add a semantic `problem` environment with an optional title, points, label, and solution block. Allow total points to be computed using a clear numbering policy. Build student and instructor PDFs from one source using explicit output profiles.

The important design issue is distribution. Hiding solutions in the rendered PDF does not remove them from the TeX source. A student-facing source export must either omit solution content through a supported transformation or clearly remain an instructor source bundle. Do not treat the existing visual toggle as source redaction.

Support worked examples and answer-space layouts before randomized question banks. Randomization brings reproducibility, variant tracking, and grading concerns that deserve a separate design.

## Research documents: deepen what exists

For articles and theses, prioritize multi-author metadata, bibliography defaults, long tables with notes, glossary/nomenclature options, appendix numbering, and realistic wide-float examples. Preserve the ability to use ordinary LaTeX environments directly.

A review/anonymized profile is useful, but its contract must cover PDF metadata and visible author fields. It should also provide a checklist for acknowledgements, filenames, bibliography self-identification, and linked assets. Automatic removal of every identifying clue should not be promised.

Per-chapter bibliographies should be a documented opt-in workflow with a tested example. Do not introduce it as a default that complicates every thesis project.

For venue submissions, I would prefer an optional utility package compatible with a small tested set of official classes over imitating journal layouts inside `brigid.cls`. Venue requirements change; current rules must be checked when a particular adapter is implemented.

## Posters and slides: prioritize readability

Poster size profiles should control a coherent set of body/title sizes, spacing, margins, logo dimensions, and column defaults. Let authors adjust density, but provide examples of the practical content capacity. Long affiliations and titles belong in the visual test fixtures.

For slides, add a few strong composition helpers: a two-column figure/text layout, a result figure with a takeaway, and a comparison layout. Keep normal Beamer frames available. A large catalog of decorative slide types would be harder to maintain and less useful.

## CVs and applications: useful but bounded

Add a plain CV profile with conservative text flow and verify PDF text extraction. Call it a plain or machine-readable profile; do not promise universal ATS compatibility.

Improve publication entries and bibliography integration before expanding into a comprehensive career-management system. A statement-of-purpose profile and matching cover letter are reasonable additions because they reuse existing classes and metadata.

## Template candidates, ranked

| Candidate | Recommendation | Reason |
| --- | --- | --- |
| Lab/practical report | Build as a report profile | Strong overlap with existing report sections and scientific components. |
| Technical memo or project brief | Build as a compact report/proposal profile | Useful short-document workflow without a new class. |
| Statement of purpose | Build as a proposal profile | Existing proposal structure is close; simplify branding/frontmatter. |
| Course handout/workbook | Extend notes and assignment first | Shared problem/example components provide most of the value. |
| Reviewer response letter | Consider later as a distinct template | Comment/response/change-location structure is meaningfully different. |
| Dissertation/book | Extend thesis only after long-document verification | Indexing, parts, frontmatter, and print layout increase the support burden. |
| Invoice, brochure, newsletter | Defer | Weak fit with the current academic/technical purpose. |
| Generic journal clone collection | Avoid as a core direction | High maintenance and a risk of confusing visual similarity with submission compliance. |

## Capabilities I would deliberately postpone

A web configurator, graphical editor, remote template registry, executable plugins, automatic citation enrichment, and a second rendering backend are all plausible future directions. None currently solves the most consequential gaps in the local workflow.

A Typst backend in particular should be treated as a separate product investment with its own layout implementations, compatibility rules, and tests. It should not be a thin exporter added before the LaTeX suite has a stable public contract.
