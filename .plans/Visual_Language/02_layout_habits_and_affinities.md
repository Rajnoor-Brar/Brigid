# Layout Habits, Structural Idioms & Domain Affinities

## 1. Modularity & Separation of Concerns

The user strongly favors **separating configuration from document structure and prose**:

- **`Report_Template_1(1)` & `Particle_Assignment` pattern:**
  - `__prime.tex` — orchestration skeleton (`\input{__preamble}`, titlepage, roman frontmatter, TOC, arabic content, bibliography, PDF append).
  - `__preamble.tex` — package imports, `fancyhdr` setup, `hypersetup`, spacing.
  - `__parameters.tex` — parameterized metadata (`\paperType`, `\paperTitle`, `\paperSubTitle`, `\logoName`, `\paperAuthor`, `\facultyRole`, `\facultyName`, `\fPrnonSub`/`\fPrnonObj`, `\fulfilment` boolean, etc.).
  - `_title.tex`, `_acknowledgement.tex`, `Abstract.tex`, `Content.tex` — isolated content blocks.
- **`Curriculum_Vitae` pattern:**
  - `_CV.tex` + `resume.cls` + numbered section partials (`01_About.tex` … `07_Other_Skills.tex`) + `_PostAppend.tex` for appended official PDFs.
- **`Presentation_Temp_1` pattern:**
  - `main.tex` + `commands.tex` (packages & domain macros) + `format.tex` (colors, Beamer templates, `\source{}`).

**Implication for Brigid:** Keeping `main.tex` to ~10–15 lines and placing all toggles and metadata in a single `params.tex` (`\BrigidSetup{...}`) directly honors and refines this exact workflow.

---

## 2. Title Page & Frontmatter Placement Habits

Inspecting [`Report_Template_1(1)/_title.tex`](file:///home/rajnoor/Github/Brigid/base/Report_Template_1(1)/_title.tex), [`Particle_Assignment/Report.pdf`](file:///home/rajnoor/Github/Brigid/base/Particle_Assignment/Report.pdf), and [`q_Gaussian/title.tex`](file:///home/rajnoor/Github/Brigid/base/q_Gaussian_in_Collisional_Plasma_Channel/title.tex):

1. **Top-to-Bottom Centered Vertical Rhythm:**
   `Document Type` → `Title` → `(Optional Subtitle)` → `Centered Logo (0.35–0.45\linewidth)` → `Submitted by + Author(s)` → `\vfill` → `Submitted to / Supervised by + Faculty Details` → `Fulfilment Statement` → `Date`.
2. **Group / Team Author Habit:**
   In `Particle_Assignment/Report.pdf` (page 2), group submissions format authors as a clean centered two-column list with IDs left-aligned/right-aligned next to bold names (`V25034  Rajnoor Singh`). Supporting both single-author strings and `&`-delimited tabular rows in `\BrigidTitle` preserves this exact habit.
3. **Pronoun-Parameterized Acknowledgements:**
   [`Report_Template_1(1)/__parameters.tex`](file:///home/rajnoor/Github/Brigid/base/Report_Template_1(1)/__parameters.tex#L19-L20) defines `\fPrnonSub` and `\fPrnonObj` with `\xcapitalisewords` (`mfirstuc`) so acknowledgement templates grammatically adapt to any supervisor.
4. **Roman → Arabic Numbering Discipline:**
   Title page unnumbered (`titlepage`), frontmatter (`Declaration`, `Certificate`, `Acknowledgement`/`Validation`, `Abstract` + `Keywords`, `TOC`, `LOF`) numbered in lowercase Roman numerals (`\pagenumbering{roman}`), and main body starting at page `1` in Arabic numerals (`\pagenumbering{arabic}`).
5. **Running Headers (`fancyhdr`):**
   Left header = `\leftmark` (section/chapter title); Right header = `\thepage`; no footer clutter on content pages. Plain style on title/chapter pages suppresses the header line.
6. **PDF Appendix Attachment Habit:**
   All three major archetypes (`Report_Template_1(1)`, `q_Gaussian`, `Curriculum_Vitae`) rely on `pdfpages` (`\includepdf`) to attach external reports, topic-approval proformas, transcripts, and certificates cleanly at the end or in frontmatter.

---

## 3. Domain & Content Affinities

Across `base/`, recurring scholarly and technical patterns appear consistently:

- **Physics & Applied Mathematics:**
  - Frequent use of Dirac notation (`\bra`, `\ket`, `\braket`), differentials/derivatives, bold vectors (`\bm`), `\( ... \)` inline math delimiters alongside `$ ... $`, and boxed/grouped equations.
  - HEP unit shortcuts in slides (`\GeV`, `\TeV`, `\fbinv`, `\fb` in [`Presentation_Temp_1/commands.tex`](file:///home/rajnoor/Github/Brigid/base/Presentation_Temp_1/commands.tex#L23-L26)) and small-caps software names (`\textsc{MadGraph5}`, `\textsc{Pythia 8}`, `\textsc{Sherpa 3}`).
- **Scientific Plotting & Geometry:**
  - `pgfplots` (`compat=1.18`), `tikz` (`arrows.meta`, `positioning`, `shapes.geometric`, `calc`), and side-by-side figures (`0.48\linewidth` / `0.48\textwidth` subfigure pairs in [`q_Gaussian/main.tex`](file:///home/rajnoor/Github/Brigid/base/q_Gaussian_in_Collisional_Plasma_Channel/main.tex#L740-L746)).
- **Code & Reproducibility:**
  - Heavy use of MATLAB and Python (`listings` with `mystyle`) plus CLI command scripts (`verbatim` / `bash` listings in `Particle_Assignment/Content.tex`).
- **Cross-Referencing & Citations:**
  - `cleveref` (`[nameinlink,noabbrev]`) for `Equation (1)`, `Figure 1`, `Table 1`.
  - `unsrt` for physics reports/theses (`Report_Template_1`, `q_Gaussian`) and `apalike` for mathematical/computational papers (`Double_Helic`).

---

## 4. CV & Presentation Layout Idioms

- **CV (`Curriculum_Vitae`):**
  - Clean `$\diamond$` diamond separators in contact lines.
  - Left-bold / right-italic date alignment (`\textbf{Institution} \hfill \textit{Period}`).
  - Monospace right-aligned GPA/credential tokens (`\texttt{CGPA: 7.56/10}`).
  - Compact `\cdot`-bulleted subsections with optional `\texttt{[Link]}` labels for online certificates.
- **Presentation (`Presentation_Temp_1`):**
  - Metropolis `progressbar=frametitle`, `numbering=fraction`, `sectionpage=progressbar`.
  - Top-right institute logo on the title slide; plain closing `"Thank You!"` slide.
  - `\source{...}` macro anchored via TikZ `current page.south west` (`xshift=4mm, yshift=2.5mm`) for unobtrusive figure/slide citations.
