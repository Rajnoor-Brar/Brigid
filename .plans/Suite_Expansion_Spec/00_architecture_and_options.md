# Brigid v2 Expansion Spec — Architecture & Locked Decisions

This specification captures the final design decisions for Brigid v2 prior to implementation.

## 1. Confirmed Scope

1. **New Document Types & Variants:**
   - Conference Poster (`templates/poster` + `core/brigid-poster.cls`)
   - Lecture / Formula Notes & Cheat Sheet (`templates/notes` + `brigid.cls [notes]`)
   - Research Proposal / Statement of Purpose (`templates/proposal` + `brigid.cls [proposal]`)
   - Two-Column Journal Preprint mode (`article` with `twocolumn` spanning title & abstract)
   - Assignment Solution / Grading Toggle (`show solutions = true | false`, `\begin{solution}`, `\marks{...}`)
2. **Opt-In Feature Modules (`modules = {...}` via `core/brigid-modules.sty`):**
   - `code` (`listings` default or `minted`/Pygments engine option)
   - `plots` (`pgfplots` + `pgfplotstable` CSV ingestion)
   - `units` (`siunitx` physical quantities & uncertainty formatting)
   - `algorithms` (`algorithm` + `algpseudocode`)
   - `draft` (`lineno`, draft header/stamp, inline `\BrigidTodo{}` badges)
3. **Existing Template Refinements:**
   - Full-width spanning `\BrigidTitle` + `\BrigidAbstract` in `twocolumn` articles.
   - Academic CV helpers (`cvPublication`, `cvCertificate`, optional BibTeX publication section, `cv style = compact | academic`).
   - Thesis `\include` + `\includeonly` fast-build scaffolding + `BrigidNomenclature` + `threeparttable`/`longtable` examples.
4. **Tooling, Workflow & Verification (Locked):**
   - **External Projects Workflow (Option 4 Hybrid):** Projects live outside `Brigid/`. Supports both **Standalone** (default: single amalgamated `brigid*.cls` + `assets/` + `project.json`) and **Linked** (`--linked` via `TEXMFHOME`), with `vendor`, `upgrade`, `zip`, `doctor`, `check`, and `gallery` commands.
   - **CLI Implementation Language:** Zero-dependency **Python 3** (stdlib only: `argparse`, `pathlib`, `shutil`, `re`, `json`, `zipfile`, `subprocess`).
   - **Verification:** **100% local** (`brigid check` + `oleafly-cli` + `Makefile`). No GitHub Actions CI.

---

## 2. Visual Continuity Invariant

Every addition adheres strictly to [`.plans/Visual_Language/`](file:///home/rajnoor/Github/Brigid/.plans/Visual_Language/00_overview.md):
- **Default Academic Stance:** `classic` ink palette (`allcolors=Black` / `DarkSlateGray`), `lmodern` (11pt), restrained headings, `frame=lines` `#FAFAFA` code blocks, `booktabs` tables.
- **Default CV Stance:** `darkgray` (`cmyk{0.5,0.7,1,0.8}`), `CormorantGaramond` + `Quattrocento` (LuaLaTeX) / `tgpagella` + `lmodern` (pdfLaTeX), black `\hrule` dividers.
- **Default Slide/Poster Stance:** `crimson` (`#DC143C`) + `accent` (`#EC5800`) + `softgray` (`#FBFBFB`) on white (`#FFFFFF`), with `classic`/`navy`/`slate` themes selectable via `params.tex`.

---

## 3. Architecture Diagram

```mermaid
flowchart LR
  P["params.tex (BrigidSetup + modules)"] --> C["core/brigid*.cls"]
  C --> M["Core Modules (theme, typography, layout, title)"]
  P -->|"modules = {code, plots, units, algorithms, draft}"| O["core/brigid-modules.sty (guarded)"]
  CLI["scripts/brigid (Python 3 stdlib)"] -->|"new --standalone (default)"| EX["External Dir + amalgamated brigid*.cls + project.json"]
  CLI -->|"new --linked"| TX["External Dir using TEXMFHOME"]
  CLI -->|"vendor / upgrade / zip"| EX
  CLI -->|"check / doctor / gallery"| VER["Local Verification & Preview PNGs"]
```

### Finalized Design Decisions
- **Class & Module Organization:** Unified `brigid.cls` supporting `[assignment, report, thesis, article, letter, notes, proposal]` + standalone `brigid-poster.cls`, `brigid-slides.cls`, `brigid-cv.cls`. Heavy packages load only via `modules = {...}`.
- **Engine & Portability:** Target full TeX Live / `oleafly-cli` / Overleaf while guarding optional packages (`siunitx`, `minted`, `algpseudocode`, `biblatex`) with `\IfFileExists` fallback warnings so minimal setups degrade cleanly.
- **Standalone Export Amalgamation:** When exporting standalone projects, the Python CLI amalgamates `core/brigid*.cls` + `core/*.sty` into a single `brigid*.cls` in the destination root—eliminating `.sty` clutter while ensuring out-of-the-box compatibility with `oleafly-cli build`, `latexmk`, `tectonic`, and Overleaf.
