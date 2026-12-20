# Phase 1 implementation record

Date: 20 December 2026  
Scope: reliability work from Phase 1 of the [roadmap](05_roadmap_and_release_criteria.md)

## Delivered

- PDF figures and attachments survive creation and export. Standard build PDFs and recorder-identified outputs are excluded; PDFs also recorded as inputs are retained. Compound auxiliary suffixes are recognized.
- ZIP destinations are excluded from their own archives. Existing archives are replaced only after successful creation.
- Linked projects are exported through a temporary standalone copy. Classes, assets, and the asset search path are supplied without changing the original project.
- Vendoring preserves existing classes, fonts, logos, and build commands. External file links and directory links fail with an explicit instruction rather than silently copying outside inputs.
- Per-template CLI validation rejects unsupported themes/options and unknown modules. Poster author metadata maps to the correct key.
- Creation appends a labeled parameter override block instead of rewriting nested LaTeX values. Generation is staged so failures do not leave a partial destination.
- Selecting a bibliography engine through the CLI resets the inherited style to its engine-specific default. An explicit style remains available through `--bib-style`; installed styles belonging only to the other engine are rejected when detectable.
- A missing requested BibLaTeX package produces an actionable error. The default styles are `unsrtnat` for natbib and `numeric` for BibLaTeX when no explicit style is supplied.
- Installation refuses unmanaged targets and checks all planned links before creating any. Reinstalling this checkout's existing links is idempotent.
- Diagnostics handle absent tools without a traceback and no longer imply every missing package has a working fallback.
- `check` now builds fresh archives of all selected templates in isolated temporary projects. It reports pass/fail/skip totals, treats requested missing integrations as incomplete, and fails on overfull boxes in strict mode.
- Oleafly checks use its JSON interface, surface build errors and hints, and run offline. They cover all selected templates rather than a fixed subset.
- The README documents the actual module dependency behavior, supported options, bibliography behavior, export rules, and verification commands. `\points{}` replaces the incorrect advertised `\marks{}` command.

## Verification performed

| Command / exercise | Result |
| --- | --- |
| `make test` | 18 Python regression tests passed |
| `make test-latex` | 2 TeX integration tests passed |
| `OLEAFLY_LATEXMK=/usr/bin/latexmk python3 -u scripts/brigid.py check --oleafly` | 20 passed, 0 failed, 0 skipped: 10 local builds and 10 Oleafly builds |
| Linked export with a real PDF figure and attached PDF, followed by deletion of the source project | Extracted project compiled successfully |
| Unmanaged installation targets, custom assets/configuration, external symlinks, and an existing archive | Regression checks verified preservation or explicit refusal |
| `git diff --check` | Passed |

The integration fixtures isolate `TEXMFHOME`, `TEXINPUTS`, and `BIBINPUTS`. They exercise bundled classes outside the checkout and do not depend on the user's Brigid symlinks. System TeX packages remain required.

Toolchain used: Python 3.14.4, latexmk 4.87, pdfTeX 1.40.28 from TeX Live 2025/Debian, and Oleafly 0.4.13 (`69a9c8cb7019`).

## Limits and observed environment differences

- Oleafly's default bundled TinyTeX failed the report build because `xurl.sty` was missing. The documented `OLEAFLY_LATEXMK=/usr/bin/latexmk` override selected the available system toolchain and passed the full matrix. The bundled installation was not modified.
- The system toolchain lacks BibLaTeX. The integration test verified natbib compilation and the expected missing-BibLaTeX error. Successful BibLaTeX/Biber compilation remains unverified here.
- Default builds still report overfull boxes in assignment (1), report (2), thesis (1), and presentation (1). Non-strict builds pass; strict mode correctly treats such warnings as failures. No visual restyling was included in this milestone.
- Source preservation is conservative, not a general TeX dependency parser. `main.tex` is the supported entry point; unrecognized PDFs are kept. Source inputs outside the project still need to be made portable by the author.
- Export preserves custom build commands; it cannot guarantee those commands are portable or that arbitrary custom classes have all their own dependencies.
- No remote Overleaf import or visual audit was performed. Repository PDF previews were not regenerated.

## Next work

Phase 2 remains the next architectural milestone: real optional-module isolation, a stable capability registry, managed-file provenance, and upgrade previews/conflict handling. The `upgrade` command still replaces the bundled class; the preservation changes in this milestone apply to `vendor` and staged export.

The original assessment remains a historical baseline. In its terms, this milestone addresses A01–A03, A05–A07, the vendoring portion of A08, and A10–A11/A13–A14. A04, A09, A12, and the upgrade portion of A08 remain future work.
