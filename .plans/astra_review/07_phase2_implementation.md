# Phase 2 implementation ledger

Scope: the approved Phase 2 public-contract milestone in the roadmap.
Branch: `codex/phase2-contract`, based on `9e93fc1`.

## Execution plan

1. Resolve optional-module initialization; verify explicit and legacy profiles in
   standalone and modular-source builds. Bundled showcases declare their modules.
2. Expose class/template capabilities from one registry and identify development
   builds with a version and deterministic library-content fingerprint.
3. Record Brigid-owned files in a portable manifest. Implement read-only upgrade
   plans/diffs, all-or-nothing conflict preflight, and recoverable updates. Author
   content is never an upgrade target.
4. Verify lifecycle behavior, deterministic exports, all default templates, and
   the declared Oleafly route. Document compatibility and remaining limitations.
5. Review the full change, address material findings, and commit coherent changes.

## Decisions carried forward

- Continue in the existing workspace on a dedicated branch; the previous turn's
  uncommitted Phase 2 work is preserved. No worktree migration is needed mid-task.
- The design and roadmap were already accepted through the user's requests to
  implement and continue. No new product direction or approval gate is introduced.
- Explicit modules are the default. A `legacy` profile enables code and plots for
  older shared-class documents. TikZ remains a dependency of common tcolorbox
  primitives; the isolation promise concerns listings and the plotting stack.
- `0.1.0-dev` is a development identifier, not a public release. No existing tags
  were found. Deterministic source fingerprints identify the supplied library.
- Manifests describe file ownership/change tracking, not authenticity. Conflicts
  stop an upgrade before any project files are changed. No force overwrite mode.
- Old projects can be vendored conservatively; unmatched pre-existing files stay
  unowned. A generated class cannot be assumed pristine from a filename alone.

## Evidence

- Initial module regression: four TeX cases failed in the deferred arrow library.
  Minimal probes traced this to spacing hooks adding vertical page material before
  module initialization. Running module initialization before typography fixed
  the failure; all four TeX integration methods then passed.
- Remaining implementation/test results will be recorded below as work completes.

## Implemented and verified

- Module initialization now runs before typography's spacing hooks. Standalone
  and modular-source fixtures cover minimal boxes, code, plots, unknown modules,
  and the legacy profile. Showcases declare their dependencies explicitly.
- `capabilities.json` supplies CLI creation choices and `list --json` output.
  `VERSION` and library-content fingerprints identify development snapshots;
  generated classes no longer embed changing timestamps or fake package dates.
- `.brigid.json` records class/mode/template and managed library file baselines.
  New, vendored, and exported projects preserve authorship boundaries.
- `upgrade --dry-run --diff` is read-only. Apply checks all conflicts before
  replacement. Local edits without an upstream change are preserved; edits on
  both sides, unowned custom files, and deleted managed files block application.
- Interrupted upgrades retain a recovery journal. Rollback verifies backups and
  refuses newer local edits. Ordinary write failures attempt automatic recovery.
- Archive metadata is normalized while preserving executable input intent.
  Regression coverage verifies byte-identical source archives from identical inputs.

## Final review and fixes

An independent read-only reviewer examined `9e93fc1..bdafb99`, the new guides,
and this ledger. It found two important issues: a preflight-to-application race
and rejection of retired upstream assets. Both were reproduced with failing tests
and fixed. Application now receives the original preflight digests rather than
accepting a new baseline at transaction start; retired asset/font records remain
valid and are preserved.

Two lower-severity findings were included in the same corrective pass because
they affect the public contract: replacements no longer remove shared file
permissions, and list/dictionary manifest modes produce validation errors rather
than tracebacks. Tests reproduced both failures before their fixes. A related
archive-permission regression was also reproduced and corrected so executable
source scripts retain executable archive entries.

Review judgments:

- Deferred package availability in custom preambles is intentional and documented;
  authors can explicitly load packages needed before module initialization.
- Temporary files outside a project during preview do not change project content;
  the dry-run contract concerns the project, not zero filesystem activity anywhere.
- Vendoring's append to a custom build configuration predates this milestone.
  The same corrective pass now uses atomic replacement for that append and tests
  preservation on replacement failure. Vendor as a whole is not a transaction:
  newly supplied library files may remain if a later step fails, but existing
  custom commands are not truncated by a failed replacement.
- Optimistic digest checks reduce edit races but are not a lock against editors
  writing between an individual check and replacement. Avoid concurrent edits of
  managed library files during upgrades.

No product-scope expansion or new approval requirement was introduced. Work stays
on `codex/phase2-contract`; pushing/merging is outside this implementation request.

## Final verification

- `python3 -m unittest scripts.test_brigid scripts.test_project_lifecycle scripts.test_latex -v`:
  42 tests passed after the corrective pass. This includes the preflight-edit race,
  retired assets, permissions, malformed metadata, vendor replacement failure,
  real TeX module loading, and PDF input/attachment fixtures.
- `OLEAFLY_LATEXMK=/usr/bin/latexmk python3 -u scripts/brigid.py check --oleafly`:
  20 passed, 0 failed, 0 skipped (all ten templates through both build routes).
- `git diff --check`: passed. Local links in README, guides, and review files were
  checked. `--version`, `list --json`, and a zero-change upgrade preview were
  exercised from the command line.
- Existing non-strict layout warnings remain: assignment (1), report (2), thesis
  (1), and presentation (1). No repository PDF previews were regenerated.
- BibLaTeX is absent in the system toolchain: its explicit missing-package
  behavior is tested; successful BibLaTeX/Biber output remains unverified.
- Oleafly verification uses the system toolchain override because the bundled
  TinyTeX environment is missing dependencies. No package installation or remote
  Overleaf verification was performed.

Phase 2's configuration, ownership, compatibility, and source-reproducibility
contracts are implemented. Adoption documentation and fresh visual galleries in
Phase 3 remain separate work.
