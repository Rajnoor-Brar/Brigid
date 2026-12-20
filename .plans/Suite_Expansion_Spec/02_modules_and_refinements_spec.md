# Specification — Opt-In Feature Modules & Existing Template Refinements

## 1. Opt-In Feature Module System (`core/brigid-modules.sty`)

### Goal
Allow users to enable heavy or specialized LaTeX toolkits cleanly from `params.tex` with **zero preamble clutter** in `main.tex` and **zero compile overhead** when disabled.

### Proposed Interface in `params.tex`
```latex
\BrigidSetup{
  modules = {code, plots, units, algorithms, draft}
}
```
(Or modular keys in `\BrigidSetup`: `use units = true`, `use algorithms = true`, `use draft = true`, `code engine = listings | minted`, `use csv tables = true`.)

### Module Breakdown

| Module | Packages Loaded | Purpose & Guard Behavior |
| :--- | :--- | :--- |
| **`code`** (`code engine = listings \| minted`) | `listings` (always) or `minted` (when requested & `-shell-escape` + `pygmentize` present) | Unified `brigidcode` styling (`#FAFAFA` bg, `frame=lines`); `minted` unlocks Pygments AST highlighting for Python, C++, MATLAB, Bash, Rust, LaTeX |
| **`plots`** | `pgfplots`, `pgfplotstable` | Direct `.csv` / `.tsv` data ingestion into `booktabs` tables (`\pgfplotstabletypeset`) and `pgfplots` axes (`\addplot table[col sep=comma]`) |
| **`units`** | `siunitx` (guarded with `\IfFileExists{siunitx.sty}`) | `\qty{13.6}{\TeV}`, `\unit{\micro\meter}`, `\num{1.42e-3}`, `S` decimal-aligned table columns; falls back cleanly with package warning if `siunitx` is absent |
| **`algorithms`** | `algorithm`, `algpseudocode` | Clean pseudocode floats (`\begin{algorithm}...\begin{algorithmic}`) styled to match `booktabs` rules and `cleveref` (`\crefname{algorithm}{Algorithm}{Algorithms}`) |
| **`draft`** | `lineno`, `todonotes` (or lightweight margin/inline `\BrigidTodo{...}` box), `background`/`eso-pic` | Optional line numbering (`\linenumbers`), subtle `"DRAFT — \today"` header/margin stamp, and colored inline/margin TODO badges toggled off by `draft = false` for final submission |

---

## 2. Refinements to Existing Templates

### A. Two-Column `article` Spanning Title & Abstract
- **Current gap:** Passing `twocolumn` to `\documentclass[article,twocolumn]{brigid}` places `\BrigidTitle` and `\BrigidAbstract` inside the left column only.
- **Planned fix (`brigid-frontmatter.sty`):**
  ```latex
  \if@twocolumn
    \twocolumn[\BrigidTitle\ifbool{brigid@b@show abstract}{\BrigidAbstract}{}\vspace{1em}]%
  \else
    ...
  \fi
  ```
- Note: Inside `\BrigidAbstract` for `twocolumn`, ensure `tcolorbox` avoids `breakable` inside the `[]` argument of `\twocolumn[...]` (which is a non-breakable box!).

### B. Academic CV Enhancements (`core/brigid-cv.cls`)
- Add dedicated environments mirroring [`base/Curriculum_Vitae/`](file:///home/rajnoor/Github/Brigid/base/Curriculum_Vitae):
  - `cvPublication`: Formats journal/conference entries cleanly (`Authors`, `Title`, `Venue`, `Year`, `DOI/URL`), matching `03_Publications.tex`.
  - `cvCertificate`: Formats credential name, issuer, date, and right-aligned `\texttt{[Link]}` / credential code, matching `06_Certificates.tex`.
  - Optional BibTeX/BibLaTeX publication auto-listing (`\BrigidCVPublications{pubs.bib}`) for multi-page academic CVs.
- Add CV variant key `cv style = compact | academic` (1-page tight resume vs multi-page academic CV with running page numbers `Page X / Y`).

### C. Thesis & Report Workflow Polish (`templates/thesis`, `templates/report`)
- **Chapter-level `\include` + `\includeonly`:** Switch `templates/thesis/main.tex` to use `\include{chapters/...}` with a commented `\includeonly{chapters/02-modeling}` line so large theses rebuild a single chapter in <1s while preserving cross-references and page numbers.
- **Nomenclature & Tables Showcase:** Add a real `\begin{BrigidNomenclature}` example and a `threeparttable` (with `\tnote` footnotes) / `longtable` multi-page table example in `templates/thesis/`.
- **Per-Chapter Bibliography (`refsection`) Demo:** Document and verify `bib engine = biblatex` with `refsection` support (matching the commented intent in `base/q_Gaussian_in_Collisional_Plasma_Channel/main.tex`).
