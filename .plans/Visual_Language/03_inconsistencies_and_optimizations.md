# Overlooked Issues, Inconsistencies & Optimizations

Auditing `base/` surfaced concrete bugs, package conflicts, portability traps, and structural inconsistencies that `core/` and `templates/` eliminate.

## 1. Preamble Clutter & Package Conflicts

| Issue Observed in `base/` | Location | Fix Applied in `Brigid` |
| :--- | :--- | :--- |
| **Duplicate & late package loads:** `lmodern`, `amsmath`, `amssymb`, `hyperref`, `xcolor`, `graphicx`, `setspace` loaded again inside `__parameters.tex` *after* `__preamble.tex` already loaded them | [`Report_Template_1(1)/__parameters.tex`](file:///home/rajnoor/Github/Brigid/base/Report_Template_1(1)/__parameters.tex#L30-L44) | Consolidated all packages once in deterministic load order inside `core/brigid*.sty` (`xcolor` → `hyperref` → `amsthm` → `cleveref`) |
| **Conflicting `xcolor` options:** `[svgnames]{xcolor}` in `__preamble.tex` vs `[dvipsnames]{xcolor}` in `__parameters.tex` causes LaTeX option clash | [`__preamble.tex`](file:///home/rajnoor/Github/Brigid/base/Report_Template_1(1)/__preamble.tex#L13) & [`__parameters.tex`](file:///home/rajnoor/Github/Brigid/base/Report_Template_1(1)/__parameters.tex#L36) | Loaded `xcolor` once with `[dvipsnames,svgnames,table]` in `brigid-theme.sty` |
| **`hyperref` loaded before `cleveref` / `tikz` conflicts** | Multiple files | Strict package ordering in `brigid.cls` (`brigid-theme` before `brigid-math` and `brigid-code`) |
| **`csquotes` loaded before `inputenc`** | General hazard | `ifPDFTeX` loads `fontenc` + `inputenc` strictly before `csquotes` in `brigid-typography.sty` |

---

## 2. Fragile or Non-Portable Dependencies

1. **`physics` & `mathabx` (`Report_Template_1(1)`, `Particle_Assignment`):**
   - `mathabx` overrides standard math glyphs and is absent from many minimal TeX Live setups; `physics` introduces fragile macro parsing and is missing from minimal distributions.
   - **Resolution:** `brigid-math.sty` provides clean, lightweight, conflict-free equivalents (`\dd`, `\dv`, `\pdv`, `\fdv`, `\abs`, `\norm`, `\bra`, `\ket`, `\braket`, `\expval`, `\vect`, `\uvect`) using standard `amsmath` + `mathtools` + `bm`.
2. **`\includesvg` requiring Inkscape (`Report_Template_1(1)`, `Particle_Assignment`):**
   - `\includesvg` fails whenever `inkscape` is unavailable or `--shell-escape` is disabled.
   - **Resolution:** Shared vector-derived high-res PNG logos (`iit-mandi.png`, `lpu.png`) bundled under `assets/logos/`, included via standard `\includegraphics`.
3. **`ccicons` (`Presentation_Temp_1/commands.tex`):**
   - Missing on minimal TeX Live installations and unused on most slides.
   - **Resolution:** Removed from base `brigid-slides.cls` so decks compile cleanly everywhere.
4. **`moresize`, `hrefhide`, & `fontenc`+`fontspec` mix (`Curriculum_Vitae/resume.cls`):**
   - `resume.cls` loaded both `fontspec` and `fontenc` unconditionally (which crashes under pdfLaTeX) and depended on `CormorantGaramond.ttf` / `Quattrocento-*.ttf` in the root folder.
   - **Resolution:** `brigid-cv.cls` uses `iftex` (`\ifLuaTeX` / `\ifXeTeX` vs pdfLaTeX) to load `CormorantGaramond` + `Quattrocento` when supported and cleanly fall back to `tgpagella` display name + `lmodern` body under pdfLaTeX.

---

## 3. Macro, Numbering & Layout Bugs

| Bug / Inconsistency in `base/` | Location | Fix Applied in `Brigid` |
| :--- | :--- | :--- |
| **`\bold` undefined in LaTeX2e** | [`Report_Template_1(1)/__parameters.tex`](file:///home/rajnoor/Github/Brigid/base/Report_Template_1(1)/__parameters.tex#L26) | Replaced with standard `\textbf` / `\bfseries` and clean parameter strings |
| **`\parperDate` typo & hardcoded `\textit{4th November, 2026}` in `_acknowledgement.tex`** | [`__parameters.tex`](file:///home/rajnoor/Github/Brigid/base/Report_Template_1(1)/__parameters.tex#L4) & [`_acknowledgement.tex`](file:///home/rajnoor/Github/Brigid/base/Report_Template_1(1)/_acknowledgement.tex#L13-L17) | Standardized `date` key and parameterized author/ID/place/date across all frontmatter generators |
| **Repeated `\pagenumbering{arabic}` inside Chapter 2** (resets page counter to 1 mid-thesis!) | [`q_Gaussian/main.tex`](file:///home/rajnoor/Github/Brigid/base/q_Gaussian_in_Collisional_Plasma_Channel/main.tex#L160) | `\BrigidFrontMatter` handles `roman` → `arabic` transition once before main content |
| **Missing `headheight` for `fancyhdr`** under `1.5` spacing (`headheight is too small` warning) | `Report_Template_1(1)`, `q_Gaussian` | Set `headheight=22pt` in `brigid-layout.sty` geometry presets (zero `fancyhdr` warnings) |
| **Missing `tgheros` option name (`scaled` vs `scale`)** | TeX Gyre Heros | Used `[scale=0.92]` consistently |
| **Orphaned `\section` headings at page bottom** | General article/report hazard | Loaded `titlesec` with `[nobottomtitles*]` |
| **Math tokens in PDF bookmarks (`pdftitle`, `\section{$q$-Gaussian}`)** | `q_Gaussian`, `Report_Template_1` | Added `pdf title` / `pdf author` metadata keys and `\texorpdfstring` guidance |
| **Hardcoded personal names & typos in `title.tex` / `_acknowledgement.tex` (`"Her mentorship"` after `"his"`)** | [`q_Gaussian/main.tex`](file:///home/rajnoor/Github/Brigid/base/q_Gaussian_in_Collisional_Plasma_Channel/main.tex#L96) | Parameterized `faculty pronoun sub`/`obj` keys and separated sample overrides into modular `frontmatter/` files |
| **Missing `lstlisting` name in `cleveref`** (`?? 1` output) | `Double_Helic` / `q_Gaussian` | Registered `\crefname{lstlisting}{Listing}{Listings}` in `brigid-code.sty` |
| **Inconsistent spacing (`\doublespacing` vs `\setstretch{1.5}`) & stray `\newpage` hacks (`\newpage` + `\\` underfull boxes)** | [`Report_Template_1(1)/__prime.tex`](file:///home/rajnoor/Github/Brigid/base/Report_Template_1(1)/__prime.tex#L15-L16) | Clean `\clearpage` boundaries, `\singlespacing` inside titlepage & bibliography, and configurable `spacing` (`single` / `onehalf` / `double`) |
