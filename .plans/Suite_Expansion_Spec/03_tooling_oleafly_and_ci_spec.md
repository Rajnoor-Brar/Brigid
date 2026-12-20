# Specification — Python CLI, Oleafly Integration & Local Verification

## 1. Python 3 CLI (`scripts/brigid.py` + `scripts/brigid`)

Built strictly with Python 3 standard library (`argparse`, `pathlib`, `shutil`, `re`, `json`, `zipfile`, `subprocess`) so there are zero pip/venv dependencies. Optionally symlinked onto PATH (`~/.local/bin/brigid`) via `make install-cli` (alongside `make install-texmf`).

### Subcommands

| Command | Behavior |
| :--- | :--- |
| **`brigid list`** | Lists all templates (`assignment`, `report`, `thesis`, `article`, `letter`, `notes`, `proposal`, `poster`, `presentation`, `cv`), themes, fonts, institution presets (`iit-mandi`, `lpu`), and opt-in modules. |
| **`brigid install`** | Links `core/` and `assets/` into `$(kpsewhich -var-value TEXMFHOME)/tex/latex/brigid` for `--linked` projects and in-repo `oleafly-cli` runs; optionally links `scripts/brigid` to `~/.local/bin/brigid`. |
| **`brigid new <template> <dest>`** | Scaffolds an independent external project outside `Brigid/`.<br>Flags: `--linked` (use `TEXMFHOME` instead of bundling `.cls`), `--theme`, `--font`, `--institution`, `--title`, `--author`, `--author-id`, `--bib natbib\|biblatex`, `--modules ...`, `--no-oleafly`.<br>Generates customized `params.tex`, `latexmkrc`, and Oleafly `project.json`. |
| **`brigid vendor [dir]`** | Converts a `--linked` project into a self-contained project by amalgamating the active `brigid*.cls` and copying referenced assets into `[dir]`. |
| **`brigid upgrade [dir]`** | Regenerates the amalgamated `brigid*.cls` inside a standalone project from the latest `Brigid/core/` without touching `main.tex`, `params.tex`, or content files. |
| **`brigid zip <dir_or_template> <out.zip>`** | Creates a clean Overleaf/arXiv-ready `.zip` bundle (excludes `.git`, `.oleafly/`, `.aux`/`.log`/`.pdf` build artifacts, includes amalgamated `.cls` + referenced assets). |
| **`brigid doctor`** | Checks local availability of `pdflatex`, `lualatex`, `xelatex`, `latexmk`, `biber`, `bibtex`, `oleafly-cli`, `inkscape`, `pygmentize`, `pdftoppm`, and `kpsewhich` status for `biblatex`, `siunitx`, `minted`, `algpseudocode`, `luaotfload-main.lua`, `tcolorbox`, `pgfplots`, `pgfplotstable`. |
| **`brigid check [--strict] [--oleafly]`** | Compiles all templates locally via `latexmk`, parses `.log` files for LaTeX errors, undefined references/citations, and overfull boxes, and optionally verifies standalone exports through `oleafly-cli build` + `oleafly-cli lint`. |
| **`brigid gallery [--out docs/gallery]`** | Renders page-1 PNG thumbnails of all templates via `pdftoppm` for local inspection or README linking. |

*(Legacy `scripts/new-project.sh` delegates cleanly to `scripts/brigid new` for backwards compatibility.)*

---

## 2. Single-File `.cls` Amalgamation Design

Why amalgamate for standalone exports?
- `oleafly-cli` ignores local `latexmkrc` and resolves classes from the project root `.` or `TEXMFHOME`.
- Putting 12 `.cls`/`.sty` files in every exported folder clutters the project root.
- **Amalgamation algorithm (in `scripts/brigid.py`):**
  1. Read target class (`brigid.cls`, `brigid-poster.cls`, `brigid-slides.cls`, or `brigid-cv.cls`).
  2. Inline each `\RequirePackage{brigid-*}` recursively in dependency order, stripping inner `\NeedsTeXFormat` / `\ProvidesPackage` headers and wrapping package bodies safely so all `\AtEndPreamble` hooks and internal `@` macros stay valid inside the `.cls`.
  3. Write a single self-contained `brigid*.cls` with a header comment noting source version/timestamp so `brigid upgrade` can cleanly replace it later.

---

## 3. Local-Only Verification Policy

- **No GitHub Actions CI.** All compilation, log auditing, Oleafly export checks, and visual gallery rendering run locally via `brigid check`, `brigid doctor`, `brigid gallery`, and `Makefile`.
- `oleafly-cli check` hygiene fixes (such as ensuring `listings` / `algorithm` labels and PDF metadata align cleanly with static checks) are verified locally during `brigid check --oleafly`.
