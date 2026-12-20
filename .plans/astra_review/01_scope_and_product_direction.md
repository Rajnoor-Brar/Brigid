# Scope and product direction

## What I think Brigid should become

Brigid should let an author start a document, apply a familiar visual system, build it predictably, and share an editable project with minimal setup. Its quality should be judged across that whole journey.

The project currently combines three products: LaTeX classes and packages, starter documents, and a project-management CLI. That combination is useful. It also means a good-looking PDF is only one part of correctness: the generator, dependency handling, export, and upgrade behavior are equally important.

I would make these promises central:

- Content remains ordinary editable LaTeX.
- Common styling changes have documented configuration keys.
- A declared standalone project contains its Brigid files and required local assets; it still needs the documented TeX dependencies.
- Builds identify missing requirements and unsupported combinations clearly.
- Library updates have a predictable compatibility policy.

“Zero preamble clutter” is a useful design goal, but I would stop treating a 10–20-line `main.tex` as a hard quality metric. A clear 30-line file is better than hiding document structure behind increasingly complicated commands. Preserve direct access to LaTeX for advanced users.

## Intended users

| User | Main task | What Brigid should optimize |
| --- | --- | --- |
| Student | Assignments, reports, notes, applications | Quick start, understandable examples, readable defaults |
| Researcher | Thesis, preprint, talk, poster | Long-document reliability, bibliography choices, stable references, portability |
| Instructor | Problem sheets, solutions, course materials | Reuse of one source, explicit output variants, predictable numbering |
| Lab or department maintainer | Shared document conventions | Versioned profiles, documented overrides, upgrade guidance |

I would prioritize students and individual researchers first. Institutional adoption becomes easier after the configuration and versioning contracts are stable. Enterprise administration is unnecessary for these initial users.

## Product boundaries

### Core scope

- Shared design primitives, document classes, and tested template examples.
- Metadata, typography, frontmatter, bibliographies, reusable content components, and layout profiles.
- Local creation, diagnostics, compilation checks, vendoring, upgrades, and export.
- PDF previews and practical documentation.
- Explicitly tested integrations with selected build tools and editing environments.

### Adjacent scope, after the foundation is stable

- Institution and lab profiles distributed as local files.
- Teaching variants and a reusable problem format.
- Research-document profiles such as thesis, preprint, and review copy.
- An optional preview/configuration interface that uses the same underlying CLI.
- Carefully scoped adapters to official publisher classes, where they can coexist without layout conflicts.

### Defer or exclude

- A hosted editor, real-time collaboration platform, accounts, or document storage service.
- A general research assistant, literature database, citation-verification service, or scientific analysis engine.
- Automatic conversion between arbitrary LaTeX, Word, HTML, and Typst with a promise of fidelity.
- Automatic compliance claims for journals, thesis offices, accessibility standards, or CV screening systems.
- A large third-party plugin marketplace before there is a stable extension boundary.

These would multiply maintenance responsibilities and distract from the existing strengths. Integration with a tool that already does a job well is preferable to owning its entire feature set.

## My opinions on growth

**Depth should precede breadth.** A report that handles long titles, missing metadata, large tables, figures, and two bibliography engines is more valuable than several additional shallow templates.

**Profiles should precede template proliferation.** A statement of purpose can be a proposal profile; a formula sheet can be a notes profile; a technical memo can be a report variant. Create a separate template when structure, authoring workflow, or verification requirements differ substantially.

**Keep recognizable defaults, allow precise overrides.** A common design vocabulary should coexist with the different needs of a thesis, slide, poster, and CV. Forcing identical font sizes or spacing rules across them would reduce quality.

**Generalize beyond physics through optional domain packages.** The current examples and helper macros lean toward physics. Preserve that useful specialization as a documented option while making the general suite approachable to engineering, computing, and other disciplines.

**Treat integrations as adapters.** Oleafly and Overleaf support should complement an independently usable local workflow. Document the tested route for each integration, including what configuration it honors.

## Definition of success

The next stable milestone should let a new user select a template from previews, create it with one command, make common changes from a reference page, build it, and share a source archive that builds outside the original checkout. An existing user should be able to inspect and apply an upgrade without losing custom work.

Measure this with repeatable tasks and recorded build results before inventing adoption targets. Useful measures include successful standalone builds, required manual edits, unresolved diagnostics, archive completeness, and whether representative users can complete the documented quick start.
