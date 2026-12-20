# Roadmap and release criteria

This sequence is a recommendation. It preserves the existing local-only verification policy and does not authorize implementation of every idea in the review.

## Phase 1 — Correct the reliability gaps

**Goal:** generated and shared projects preserve their inputs and fail clearly when unsupported.

1. Fix source-asset preservation, compound artifact matching, and archive self-inclusion.
2. Make directory exports self-contained through staging, with explicit handling of linked and external dependencies.
3. Validate per-template CLI options and bibliography engine/style combinations.
4. Handle absent tools in diagnostics and report requested integration skips.
5. Protect unmanaged install targets and customized build configuration.
6. Correct public documentation, including `\points` and bounded fallback claims.

**Exit criteria:** regression cases exercise each failure; default standalone exports of all ten templates build in an isolated environment with the declared TeX dependencies; no known input-loss issue remains in the supported workflow.

**Opinion:** do this before adding any new template or GUI. These fixes protect the central value proposition.

## Phase 2 — Stabilize the public contract

**Goal:** configuration, dependencies, ownership, and upgrades are predictable.

1. Introduce per-template capability metadata.
2. Separate shared boxes/utilities from optional code and plotting modules.
3. Establish initialization order and a migration path for implicit dependencies.
4. Add project provenance and managed-file tracking.
5. Implement upgrade planning and conflict preservation.
6. Define release/version policy and deterministic source-bundle generation.

**Exit criteria:** the documented feature matrix is verified; a minimal document loads only its intended feature set; representative old projects have a migration path; locally edited managed files are detected before replacement.

**Dependency note:** stabilize module behavior and ownership before offering reusable institution profiles or external extensions.

## Phase 3 — Make the suite easy to adopt

**Goal:** users can find the right template and understand how to customize it.

1. Separate starter and showcase examples.
2. Produce fresh gallery previews and a capability/parameter reference.
3. Write standalone and linked quick starts, troubleshooting, and migration guidance.
4. Publish a tested support matrix for engines and integration routes.
5. Add a local release-verification entry point that produces an evidence report.

**Exit criteria:** a clean-checkout walkthrough succeeds using only public documentation; gallery sources build; reported pass/fail/skip results identify exactly what was checked.

## Phase 4 — Expand selected workflows

Choose one workflow at a time:

- Teaching: problem structure, points, handout/key builds, and a clear source-sharing policy.
- Research documents: author metadata, bibliography workflows, long tables, and review profiles.
- Visual communication: poster scaling, slide handouts, speaker notes, and layout helpers.

Institution profiles can follow once their shared configuration needs are clear. Localization and deeper accessibility work should have explicit scope and specialist validation where needed.

**Exit criteria for each addition:** a real example, documented parameters, dependency declarations, behavioral checks, and visual inspection of representative outputs. A feature is not complete merely because its command exists.

## Proposed local verification strategy

Use a tiered matrix rather than the full Cartesian product of every theme, font, engine, and module.

| Tier | Coverage | When to run |
| --- | --- | --- |
| CLI regression | Asset preservation, path handling, failed creation, option validation, upgrade/install ownership | Relevant Python changes |
| Default builds | All ten templates exported standalone and built outside the checkout | Release checks and shared-core changes |
| Feature interactions | Two-column article, bibliography engines, solution toggle, selected modules, academic CV, poster size profiles | Changes affecting those features |
| Dependency behavior | Required tool absent, optional feature absent, explicit fallback or failure behavior | Diagnostic/module changes |
| Integration | Declared Oleafly route and selected manual Overleaf import checks | Releases claiming those integrations |
| Visual review | Title/content pages, long titles, multi-page content, dense layouts, extracted text | Layout/font changes and releases |

Record executable versions and available packages. Isolate builds from the checkout and any global Brigid installation so missing bundled files cannot be accidentally resolved. Do not download dependencies implicitly during an offline verification run.

Compilation success is necessary but insufficient. Check undefined citations/references, missing glyphs, unexpected page counts, and layout warnings. Use an explicit warning policy: strict checks should fail on unapproved problems, with narrow documented exceptions where necessary.

For visual comparisons, keep the renderer and fonts controlled and use tolerant comparisons or human inspection. Do not make byte-identical PDF output a general requirement. Reuse the tracked PDF previews deliberately, with clear regeneration instructions, rather than repeatedly committing unrelated build noise.

## Suggested first implementation commits

These are proposed future commits; this review does not make them:

1. `fix: preserve source assets and exclude generated archive paths`
2. `fix: stage standalone bundles for linked project exports`
3. `fix: validate template options and bibliography defaults`
4. `fix: make diagnostics and installation failures actionable`
5. `refactor: separate common boxes from optional feature packages`
6. `feat: track managed project files and preview upgrades`
7. `docs: add verified quick starts and template capability reference`

Each should be independently reviewable and include only the relevant tests and documentation. Avoid combining behavioral fixes, broad refactors, and visual restyling in one commit.

## Decisions to settle before implementation

| Decision | My recommendation |
| --- | --- |
| What is a supported engine? | Publish a small verified matrix; distinguish tested, experimental, and unsupported combinations. |
| How should missing optional packages behave? | Fail clearly when the requested output depends on unavailable functionality; permit only explicit, bounded fallbacks. |
| Should a legacy document keep implicit packages? | Offer a temporary compatibility profile with migration guidance. |
| Who owns generated files? | Track ownership and modifications in the project manifest; preserve author edits. |
| Should previews stay tracked? | Keep a curated set if useful for browsing; isolate their regeneration from ordinary source edits. |
| What public version comes next? | Inspect existing release tags first, then select a version consistent with compatibility impact. |
| Should the suite promise venue compliance? | Only for a specifically maintained and checked adapter, with the checked rules identified. |

My preferred first milestone is a trustworthy release of the current suite. The next milestone should make it easier to learn. Only then would I substantially broaden its feature set.
