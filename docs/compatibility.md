# Compatibility and module migration

## Development version

`VERSION` identifies this work as `0.1.0-dev`. This is a development series, not
a published stable release or a claim that the previous “v2” planning documents
established a public version. No existing release tags were found at the start
of this milestone.

Before a release, update `VERSION`, run the local verification commands, and
record compatibility changes and toolchain results. Once a stable API is
declared, use semantic versioning: fixes preserve supported behavior, additive
features preserve existing interfaces, and incompatible changes require a major
release. Development snapshots may change interfaces, with migration notes.

## Shared document class

The default `module profile = explicit` loads optional packages from the final
`modules` value in `params.tex`:

| Module | Loaded tools | Missing requested feature |
| --- | --- | --- |
| `code` | listings and Brigid listing style | TeX reports missing listings; `code engine=minted` additionally requires minted and its execution dependencies |
| `plots` | pgfplots, pgfplotstable, drawing libraries | TeX reports the missing requested package |
| `units` | siunitx | Error unless `units fallback=basic` was explicitly selected |
| `algorithms` | algorithm, algpseudocode | Error identifying the missing package |
| `draft` | lineno, draft header and TODO rendering | Error if lineno is absent |

Common callout boxes remain available without `code` or `plots`. Their tcolorbox
implementation still uses TikZ. This change isolates listings and the plotting
stack; it does not promise a TikZ-free class or remove the shared math helpers.

The poster, presentation, and CV classes have separate feature sets. The shared
class's module/profile options do not apply to those classes. The CLI rejects
such combinations and exposes supported creation options via `list --json`.

Module initialization runs after author configuration, before font/spacing and
layout hooks. If custom preamble code needs an optional package immediately,
load that package explicitly rather than assuming a deferred module already ran.

## Migrating an older shared-class document

Older classes loaded listings and plotting packages unconditionally. Before
updating a project that uses those features, add one of these to `params.tex`:

```latex
% Preferred: declare the features the content uses.
\BrigidSetup{modules={code,plots}}

% Temporary compatibility option: enable both implicit legacy features.
% \BrigidSetup{module profile=legacy}
```

Keep other needed modules in the same list. CLI `--modules` replaces the
template's list. The assignment, report, and article showcases declare code and
plots; thesis declares plots. Notes explicitly opts into basic unit fallback for
its small demonstration if siunitx is absent.

The legacy profile intentionally does not hide missing minted, algorithms, or
siunitx dependencies. Its purpose is to restore the old implicit code/plot set.
It emits a migration warning and has no removal date during this development series.

`units fallback=basic` provides only simple `\qty{number}{literal unit}`,
`\unit{literal unit}`, and `\num{number}`. It does not implement parsing, `S`
columns, siunitx optional arguments, or its vocabulary of unit commands.

## What is verified

Use `make test` for CLI/lifecycle behavior and `make test-latex` for actual TeX
integration checks. `brigid check --oleafly` builds fresh archives through local
latexmk and the selected Oleafly toolchain, offline. Each release record should
name the toolchains and distinguish passing builds from missing-dependency tests.

Deterministic generated classes and normalized ZIP metadata support repeatable
source bundles. PDF byte identity, arbitrary custom LaTeX compatibility, remote
Overleaf import, and official venue compliance require separate verification.
