# Brigid — Modular & Parameterized LaTeX Template Suite

A clean, modular LaTeX template suite distilled from academic assignments, technical reports, theses, technical articles, Beamer presentations, CVs, and formal correspondence in `base/`, built for full-fledged **LaTeX**, **`latexmk`**, **`oleafly-cli`**, and **Overleaf**.

## Architecture

- [`core/`](core/) — Shared document classes (`brigid.cls`, `brigid-poster.cls`, `brigid-slides.cls`, `brigid-cv.cls`) and modular packages (`brigid-params.sty`, `brigid-theme.sty`, `brigid-typography.sty`, `brigid-layout.sty`, `brigid-math.sty`, `brigid-code.sty`, `brigid-modules.sty`, `brigid-title.sty`, `brigid-frontmatter.sty`, `brigid-letter.sty`).
- [`assets/`](assets/) — Shared institutional logos (`assets/logos/`, PNG + vector SVG) and CV fonts (`assets/fonts/`).
- [`templates/`](templates/) — Ten zero-clutter document templates (`main.tex` + `params.tex` + `latexmkrc` + Oleafly `project.json`).
- [`scripts/brigid`](scripts/brigid) ([`scripts/brigid.py`](scripts/brigid.py)) — Zero-dependency Python 3 CLI for creating standalone (single amalgamated `.cls`) or `TEXMFHOME`-linked external projects, upgrading/vendoring, packaging `.zip` archives, and running local verification.

## Available Templates

| Template | Class / Option | Purpose |
| :--- | :--- | :--- |
| `templates/assignment` | `\documentclass[assignment]{brigid}` | Coursework & problem sets with `\points{}` and `show solutions` toggle |
| `templates/report` | `\documentclass[report]{brigid}` | Technical & project reports with cover page, abstract, acknowledgement, TOC |
| `templates/thesis` | `\documentclass[thesis]{brigid}` | Multi-chapter theses with declaration, certificate, LOF/LOT, nomenclature, `\includeonly` |
| `templates/article` | `\documentclass[article]{brigid}` | Papers & chapters with banner header, framed abstract, and `[twocolumn]` spanning mode |
| `templates/letter` | `\documentclass[letter]{brigid}` | Formal, modern, or minimal correspondence with signature image & `cc` support |
| `templates/notes` | `\documentclass[notes]{brigid}` | Structured lecture notes & multi-column formula `cheatsheet` mode |
| `templates/proposal` | `\documentclass[proposal]{brigid}` | Research proposals & SOPs with executive summary and milestone schedule |
| `templates/poster` | `\documentclass[a0paper,landscape]{brigid-poster}` | Conference posters (`tcolorbox` grid, QR code badge, theme presets) |
| `templates/presentation` | `\documentclass{brigid-slides}` | Metropolis 16:9 Beamer presentations with theme presets & `\source{}` notes |
| `templates/cv` | `\documentclass{brigid-cv}` | Compact or academic multi-page CV (`cvPublication`, `cvCertificate`, LuaLaTeX fonts) |

## Configuration & Feature Modules

Every `main.tex` stays free of preamble clutter; configure styling and modules inside `params.tex`:

```latex
\BrigidSetup{
  theme   = {classic},  % classic | navy | crimson | forest | slate
  font    = {lmodern},  % lmodern | pagella | charter | termes
  modules = {code, plots, units, algorithms, draft}
}
```

- `code`: `code engine = listings | minted` (Pygments syntax highlighting)
- `plots`: `pgfplots` + `pgfplotstable` CSV ingestion
- `units`: `siunitx` (`\qty`, `\unit`, `\num`); without it, only basic two-argument quantities and single-argument units/numbers are provided, with quantities/units used in math mode. Optional arguments, `S` columns, and the full siunitx unit vocabulary require siunitx.
- `algorithms`: `algorithm` + `algpseudocode` + `cleveref`
- `draft`: `lineno` line numbers, `[DRAFT]` header tag, and `\BrigidTodo{...}` badges

The current shared class still loads listings, TikZ, and pgfplots by default;
module selection adds features such as minted and CSV tables. Full dependency
isolation is planned. Standalone projects bundle Brigid files, not a TeX distribution.

## Workflow & CLI (`brigid`)

Install links once (symlinks `core/` + `assets/` into `TEXMFHOME` and `brigid` onto `~/.local/bin/brigid`):
```bash
./scripts/brigid install --cli
```

Installation requires `kpsewhich` and preserves existing links to this checkout.
It refuses to replace other files, directories, or symlinks; move conflicting
targets aside explicitly before installing.

Create an independent external project anywhere on disk:
```bash
# Self-contained (amalgamates brigid*.cls + assets + project.json — ready for oleafly-cli & Overleaf)
brigid new report ~/Projects/my-report --theme navy --institution iit-mandi --modules units,plots

# Or lightweight linked project using TEXMFHOME
brigid new assignment ~/Courses/hw1 --linked
brigid vendor ~/Courses/hw1      # Convert linked project to self-contained before sharing
brigid upgrade ~/Projects/my-report
brigid zip ~/Projects/my-report report-overleaf.zip
```

Project creation and ZIP export preserve PDF figures and attachments. They omit
the standard `main.pdf` build output and PDFs identified as outputs by LaTeX
recorder (`.fls`) files, while retaining PDFs also recorded as inputs. Unrecognized
PDFs are preserved; auxiliary files such as `.synctex.gz` and `.run.xml` are removed.
The destination ZIP is excluded even when it is inside the project directory.
Directory exports stage a standalone copy, bundling missing Brigid classes and
assets without changing the source project. Existing classes, logos, fonts, and
custom `latexmkrc` commands are preserved; the bundled asset search path is added
when needed. `vendor` uses the same preservation rules. External file symlinks
and directory symlinks must be replaced with regular project inputs before export.
Archives are replaced only after a new ZIP has been written successfully.

CLI options are checked for the selected template before creation. Fonts,
bibliography options, modules, and author IDs apply to the shared `brigid` class.
Use `--author` for CV names and poster authors; CVs do not accept `--title` or
`--institution`. Supported themes are:

| Class | Themes |
| :--- | :--- |
| Shared documents and posters | classic, navy, crimson, forest, slate |
| Presentations | navy, crimson, forest, slate |
| CVs | darkgray, navy, crimson, slate |

Creation options are appended as a labeled override block in `params.tex`,
preserving the template's original LaTeX values. Edit that final block to change
an override. Metadata arguments accept LaTeX source, so escape special characters
such as `&` as `\&`. Failed creation does not leave a partial destination.

`--bib natbib` selects the `unsrtnat` default; `--bib biblatex` selects `numeric`
and requires BibLaTeX and Biber. Use `--bib-style <name>` to override the style.
In `params.tex`, leave `bib style = {}` to select the engine's default. Existing
explicit styles are retained unless the CLI engine option resets them. Style
availability is resolved by the selected build toolchain; missing BibLaTeX is
reported as an error rather than silently changing engines.

Run local checks & diagnostics:
```bash
brigid doctor
brigid check
brigid check --oleafly
brigid gallery
```

`check` builds fresh ZIP exports of linked templates in temporary directories,
with `TEXMFHOME`, `TEXINPUTS`, and `BIBINPUTS` isolated from user project settings.
It leaves repository previews untouched. The output reports passed, failed, and
skipped checks. `--strict` makes overfull boxes fail; undefined references,
citations, missing characters, and compiler errors fail in either mode.

`--oleafly` additionally checks every selected template through Oleafly's JSON
interface in offline mode. A requested but unavailable integration returns a
nonzero exit status. Oleafly can select a separate TeX distribution from your
shell; if its bundled distribution lacks packages, configure a complete one.
For example, on a system with `/usr/bin/latexmk`:

```bash
OLEAFLY_LATEXMK=/usr/bin/latexmk brigid check --oleafly
make test        # Python CLI regression tests
make test-latex  # Local TeX integration tests (requires TeX tools)
```

The TeX tests verify real PDF input/attachment exports and bibliography behavior.
If BibLaTeX is absent, they verify the missing-package diagnostic; this does not
count as verification of a successful BibLaTeX/Biber build.
