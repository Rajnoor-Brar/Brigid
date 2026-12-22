# Astra review: recommended direction for Brigid

Date: 20 December 2026  
Reviewed baseline: `16f9835`  
Status: recommendations for discussion; not an implementation commitment

## My assessment

Brigid already has enough document types to become useful. Its next major improvement should be confidence: confidence that a configuration works, that a shared project contains its inputs, and that an upgrade preserves the author's work.

I would position it as **a local-first LaTeX document toolkit for academic and technical work, with consistent styling and portable projects**. The strongest differentiator is the combination of approachable configuration, a coherent family of documents, and a practical export workflow. More templates alone will not make that proposition stronger.

My recommendation is to finish the reliability work before increasing the public feature surface. Then deepen three workflows: coursework, long-form research documents, and presentations/posters. Institution presets and reusable components can serve all three.

## Read this review

| File | Purpose |
| --- | --- |
| [01 — Scope and product direction](01_scope_and_product_direction.md) | Intended users, boundaries, priorities, and what I would avoid building |
| [02 — Current implementation assessment](02_current_implementation_assessment.md) | Source-backed gaps and their practical consequences |
| [03 — Architecture and workflow improvements](03_architecture_and_workflow_improvements.md) | Configuration, modules, exports, upgrades, CLI behavior, and documentation |
| [04 — Feature and expansion recommendations](04_feature_and_expansion_recommendations.md) | Ranked additions, rationale, tradeoffs, and completion criteria |
| [05 — Roadmap and release criteria](05_roadmap_and_release_criteria.md) | Sequenced implementation work, verification, and release gates |
| [06 — Phase 1 implementation record](06_phase1_implementation.md) | Delivered reliability fixes, test results, environment limits, and next work |
| [07 — Phase 2 implementation record](07_phase2_implementation.md) | Optional modules, capability registry, ownership, upgrade recovery, and verification |

## The decisions I would make now

1. Treat the existing ten templates as the initial supported suite. Improve them before adding another general-purpose template.
2. Make preservation of author content and assets the first engineering priority.
3. Keep modular source files and retain the single-class export experience, with explicit version and provenance metadata.
4. Keep `params.tex` as the primary author-facing configuration. Add machine-readable capability metadata for tooling without creating a competing configuration system.
5. Make the advertised optional modules genuinely optional, with a compatibility path for existing documents.
6. Keep verification local, as specified in the existing expansion plan. A reproducible local check command matters more than adding a hosted CI service.
7. Use variants and profiles for modest differences in presentation; introduce a new template only for a distinct document workflow.

## Evidence and limits

This review reads the current README, CLI and tests, shared classes/packages, representative templates, and the existing visual-language and expansion plans. Earlier checks in this chat passed the two Python test methods and reproduced the archive filter dropping a PDF input asset. This review does not claim full compilation, visual validation, accessibility compliance, or remote-service interoperability.

The older expansion specifications mix intentions with descriptions of delivered behavior. This review distinguishes those where material. No external product survey or current venue-rule audit was performed. Priority, effort, and product positioning are my judgments, not measured user-demand findings.

No application behavior is changed by these files. The previous plans remain historical context; these recommendations should become accepted decisions only when selected for implementation.
