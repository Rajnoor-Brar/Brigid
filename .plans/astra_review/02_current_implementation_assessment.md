# Current implementation assessment

These observations refer to baseline `16f9835`. “Observed” means directly visible in source; “reproduced” means checked during this chat. Suggested consequences that require build verification are labeled accordingly.

## Strengths worth preserving

- `main.tex`, `params.tex`, and content files already establish a useful separation of responsibilities.
- Modular source packages allow shared changes across the article-based document family.
- The CLI uses the Python standard library and already supports standalone and linked workflows.
- The separate poster, slide, and CV classes acknowledge real differences in document layout.
- The existing plans articulate a visual identity and a local verification policy.
- The current tests exercise class amalgamation and several project lifecycle commands. Both test methods passed earlier in this chat.

## Highest-priority gaps

| ID | Observation and evidence | Consequence | Recommendation |
| --- | --- | --- | --- |
| A01 | `BUILD_ARTIFACTS`, `cmd_new`, and `_zip_directory` in [brigid.py](../../scripts/brigid.py) classify all `.pdf` files as disposable. Archive omission was reproduced. | PDF figures and attachments can disappear from generated/shared projects. | Preserve source PDFs; identify generated outputs explicitly. |
| A02 | The directory branch of `cmd_zip` archives the directory as supplied, without vendoring a linked project. | An archive described as Overleaf-ready can lack its Brigid class and assets. | Stage a standalone copy or reject incomplete exports with a specific explanation. |
| A03 | `_zip_directory` does not exclude its output path. | An archive created inside the source tree can encounter and include itself. This edge case needs a regression test. | Exclude the resolved output path and preferably build the archive outside the traversed tree. |
| A04 | [brigid-code.sty](../../core/brigid-code.sty) unconditionally loads `listings`, TikZ, and `pgfplots`; [brigid.cls](../../core/brigid.cls) always loads that package. | The optional-module interface does not deliver the promised dependency isolation. | Separate common boxes from code and plotting dependencies. |
| A05 | The shared `bib style` default is `unsrtnat` in [brigid-params.sty](../../core/brigid-params.sty); [brigid-frontmatter.sty](../../core/brigid-frontmatter.sty) passes it directly to `biblatex`. | Changing only the bibliography engine can leave it with a style name intended for the other engine. Compilation needs a targeted check. | Resolve defaults per engine and validate supported combinations. |
| A06 | The global CLI theme list includes values absent from some specialized class theme handlers. `--title` writes a `title` key even for CV, whose identity key is `name`. | Accepted CLI arguments can be ineffective or invalid for the selected class. | Define capabilities and argument mappings per template. |

## Workflow and maintainability gaps

| ID | Observation and evidence | Consequence | Recommendation |
| --- | --- | --- | --- |
| A07 | `update_params_file` uses a regex that stops at the first closing brace and searches backward for a standalone `}` when inserting keys. | Nested LaTeX values and multi-block files are fragile inputs for rewriting. | Customize known scaffold placeholders or use a separate generated override file; avoid pretending to parse arbitrary TeX. |
| A08 | `cmd_vendor` overwrites `latexmkrc`; `cmd_upgrade` replaces only the class. | User build customization may be overwritten during vendoring, while assets can remain stale after upgrading. | Define owned files, show planned changes, and preserve modified files. |
| A09 | Amalgamation embeds the current timestamp and hardcodes a package version date. No release manifest is written. | Identifying source versions and comparing repeat exports is unnecessarily difficult. | Record a release identifier and source revision; support deterministic generation. |
| A10 | `cmd_doctor` invokes `kpsewhich` without first verifying it exists and reports absent packages as having guarded fallbacks. | Diagnostics can fail on a machine without TeX and overstate fallback coverage. | Handle absent executables and classify requirements by the selected template and enabled modules. |
| A11 | `cmd_check --oleafly` silently omits integration checks if the executable is absent; its standalone checks cover only a selected subset. `--strict` reports overfull boxes without failing. | A successful result can be mistaken for broader verification than actually ran. | Emit explicit pass/fail/skip counts and document strict-mode policy. |
| A12 | `cmd_gallery` rebuilds only when `main.pdf` is absent. | A preview may depict an older source version. | Run the dependency-aware build first or clearly label existing-output mode. |
| A13 | Artifact filtering compares `Path.suffix` with entries including `.synctex.gz` and `.run.xml`. | Multi-part build artifacts do not match those entries as intended. | Match full filename endings or use a dedicated classifier. |
| A14 | `cmd_install` removes an existing non-symlink target directory before linking the checkout. | A same-named local installation can be destroyed without an ownership check. | Refuse unmanaged targets or require an explicit replacement path with backup. |

## Public interface and documentation gaps

- The README advertises `\marks{}`, but [brigid-math.sty](../../core/brigid-math.sty) defines `\points{}`. Do not introduce a `\marks` alias casually: that name is already used by TeX. Prefer the implemented command or a Brigid-prefixed alias.
- `lang` is stored as a parameter, while [brigid-typography.sty](../../core/brigid-typography.sty) explicitly loads English. A configurable key should either affect behavior or be documented as unsupported.
- The poster class supports paper-size class options, but typography and several dimensions are fixed. The source supports selecting a size; it does not establish good visual scaling at every size.
- The specialized classes implement their own metadata and theme storage. This is workable today but makes shared CLI promises harder to maintain.
- The fallback `\qty`/`\unit` helpers in [brigid-modules.sty](../../core/brigid-modules.sty) are not a complete replacement for `siunitx` syntax, unit commands, options, or table columns. Claims of graceful degradation need a bounded contract and tests.
- Generated `latexmkrc` files enable shell escape by default. I would make this a documented feature-dependent choice, particularly for minted and SVG conversion, rather than an unconditional build setting.

## How I interpret the existing plans

The expansion plan successfully anticipated many useful capabilities, and much of its template work is now present. However, phrases such as “zero compile overhead,” “cleanly everywhere,” “arXiv-ready,” and sub-second chapter builds are stronger than the evidence currently available. Replace those with testable statements about specific configurations and environments.

My main concern is consistency between promises and behavior, not the number of implemented commands. Resolve the high-impact gaps, then document the smaller supported surface accurately.
