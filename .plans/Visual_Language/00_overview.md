# Brigid Visual Language Audit — Overview

This audit synthesizes the aesthetic system, typographic habits, layout conventions, stylistic affinities, and structural patterns observed across the six source projects in `base/`.

## 1. Source Corpus & Priority Order

When reconciling conflicting conventions across `base/`, precedence follows the user's stated hierarchy:

1. **Primary Reference — Report & Academic Documents:** [`base/Report_Template_1(1)/`](file:///home/rajnoor/Github/Brigid/base/Report_Template_1(1)) (reinforced by [`base/Particle_Assignment/`](file:///home/rajnoor/Github/Brigid/base/Particle_Assignment) and [`base/q_Gaussian_in_Collisional_Plasma_Channel/`](file:///home/rajnoor/Github/Brigid/base/q_Gaussian_in_Collisional_Plasma_Channel)).
2. **Primary Reference — CV / Personal Branding:** [`base/Curriculum_Vitae/`](file:///home/rajnoor/Github/Brigid/base/Curriculum_Vitae).
3. **Primary Reference — Presentations:** [`base/Presentation_Temp_1/`](file:///home/rajnoor/Github/Brigid/base/Presentation_Temp_1).
4. **Secondary Reference — Articles / Technical Chapters:** [`base/Double_Helic_Ellipsoid_Channel_Chapter/`](file:///home/rajnoor/Github/Brigid/base/Double_Helic_Ellipsoid_Channel_Chapter).

---

## 2. Defining Visual Character

Across all projects, the underlying visual temperament is **restrained, classic, and content-first**, with strict domain separation between **print-oriented academic documents** and **screen-oriented slides**:

| Dimension | Academic Docs (`Report`, `Assignment`, `Thesis`, `Article`) | CV (`Curriculum_Vitae`) | Slides (`Presentation_Temp_1`) |
| :--- | :--- | :--- | :--- |
| **Color Stance** | Near-total monochrome (`allcolors=Black` or `DarkSlateGray`) | Deep warm charcoal ink (`cmyk{0.5,0.7,1,0.8}`) + black `\hrule` | High-contrast Crimson (`#DC143C`) + Burnt Orange (`#EC5800`) on `#FFFFFF` |
| **Typography** | `lmodern` (11pt, Computer/Latin Modern serif + math) | `CormorantGaramond` display name + `Quattrocento` contact + `lmodern` body | Metropolis default sans-serif (`9pt`, 16:9) |
| **Spacing** | Generous vertical breathing room (`1.5` frontmatter / `doublespacing` body) | Compact, high-density (`0.75in` margins, `parskip`, `-0.5em` itemsep) | Tight, structured (`arraystretch=1.2`, compact columns) |
| **Structure** | Modular file splits (`__prime`, `__preamble`, `__parameters`, `_title`) | Numbered section files (`01_About` … `07_Other_Skills`) + `_PostAppend` | Clean separation (`main`, `commands`, `format`) |
| **Alignment** | Centered title/frontmatter headings; justified body text | Centered header (`\diamond`-separated); left-aligned uppercase sections | Left-aligned frametitles; bottom-left TikZ `\source{}` footnotes |

---

## 3. Core Design Principles Inferred

1. **Zero Visual Noise in Formal Prose:** Long-form documents avoid colored section banners, decorative corner ornaments, or vivid link boxes. Hierarchy comes from **weight (`\textbf`)**, **scale (`\Large`, `\huge`)**, **whitespace**, and **hairline rules** (`\titlerule`, `\hrule`, `booktabs`).
2. **Selective Color Only Where Functional:** Color appears intentionally in three places:
   - Syntax highlighting inside code blocks (`listings` `mystyle` with `#FAFAFA` tint, green comments, magenta keywords, purple strings).
   - Institutional vector/PNG logos (`IIT_Mandi`, `lpu.png`).
   - Screen-projected slides (`crimson` frametitles + `accent` progress bars/alerts in Beamer).
3. **Parameter-Driven Reuse:** Even early templates (`Report_Template_1(1)` and `Particle_Assignment`) isolate metadata, institutional branding, faculty pronouns, and fulfilment toggles into a dedicated parameters file so content files remain pure.
4. **Scientific & Quantitative Fluency:** Every document assumes first-class support for equations (`amsmath`, `amssymb`, `bm`), physics notation, high-density figures (`pgfplots`, `tikz`), `booktabs` tables, code listings, and `pdfpages` certificate/report attachments.

---

## 4. Audit Structure

- [`01_typography_color_spacing.md`](file:///home/rajnoor/Github/Brigid/.plans/Visual_Language/01_typography_color_spacing.md) — Fonts, color palettes, highlighting, spacing, margins, and table/figure/code styling.
- [`02_layout_habits_and_affinities.md`](file:///home/rajnoor/Github/Brigid/.plans/Visual_Language/02_layout_habits_and_affinities.md) — File modularity, cover-page placement habits, frontmatter conventions, physics/engineering affinities, and CV/slide idioms.
- [`03_inconsistencies_and_optimizations.md`](file:///home/rajnoor/Github/Brigid/.plans/Visual_Language/03_inconsistencies_and_optimizations.md) — Observed bugs, package conflicts, hardcoded leakage, and concrete engineering resolutions.
