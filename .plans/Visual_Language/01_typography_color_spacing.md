# Typography, Color Usage, Highlighting & Spacing

## 1. Typography & Font Affinities

### Academic Documents (`Report_Template_1(1)`, `Particle_Assignment`, `q_Gaussian`, `Double_Helic`)
- **Primary Body & Math Font:** Latin Modern (`\usepackage{lmodern}` in [`Report_Template_1(1)/__parameters.tex`](file:///home/rajnoor/Github/Brigid/base/Report_Template_1(1)/__parameters.tex#L30)), paired with `amsmath`, `amssymb`, and `bm` for bold math vectors/tensors.
- **Micro-typography:** [`Report_Template_1(1)/__parameters.tex`](file:///home/rajnoor/Github/Brigid/base/Report_Template_1(1)/__parameters.tex#L31) explicitly adopts `\usepackage{microtype}`, signaling a preference for optical margin protrusion and tighter justification.
- **Base Point Size & Paper:** Consistently `a4paper`, `11pt` (`Report_Template_1(1)`, `Particle_Assignment`, `Curriculum_Vitae`).
- **Heading Typographic Style:**
  - Cover type label: `{\Large \textbf{\paperType}}` (mixed case, not uppercase).
  - Cover main title: `{\huge \textbf{\paperTitle}}` (bold serif, centered).
  - Cover subtitle: `{\large \textit{\paperSubTitle}}` (italicized, unbolded).
  - Frontmatter headings (`Abstract`, `Keywords`, `ACKNOWLEDGEMENT`, `DECLARATION`, `CERTIFICATE`): centered `\Large \textbf{...}` (`Keywords` at `\large \textbf{Keywords}`).
  - Body section headings: Standard bold Latin Modern serif (`\section`, `\subsection`, `\subsubsection`), with no decorative underline bars.

### Curriculum Vitae ([`base/Curriculum_Vitae/`](file:///home/rajnoor/Github/Brigid/base/Curriculum_Vitae))
- **Editorial Serif Pairing (`resume.cls`):**
  - Name display: `CormorantGaramond` (`CormorantGaramond.ttf`, bold, oversized `\fontsize{40}` in [`resume.cls`](file:///home/rajnoor/Github/Brigid/base/Curriculum_Vitae/resume.cls#L45-L61)) — high-contrast modern Garamond editorial feel.
  - Contact/address lines: `Quattrocento` (`Quattrocento-Regular.ttf`, `Quattrocento-Bold.ttf` in [`resume.cls`](file:///home/rajnoor/Github/Brigid/base/Curriculum_Vitae/resume.cls#L46)).
  - Body text & URLs: `lmodern` with `\texttt{...}` for links, scores (`CGPA`), and credential IDs.
  - Note: Under pdfLaTeX (where `fontspec` cannot load raw `.ttf` files), `tgpagella` for the display name + `lmodern` for body preserves the editorial serif contrast cleanly.

### Presentations ([`base/Presentation_Temp_1/`](file:///home/rajnoor/Github/Brigid/base/Presentation_Temp_1))
- **Theme & Base Size:** `\documentclass[aspectratio=169,9pt]{beamer}` using `metropolis` (`progressbar=frametitle, numbering=fraction, sectionpage=progressbar` in [`commands.tex`](file:///home/rajnoor/Github/Brigid/base/Presentation_Temp_1/commands.tex#L5)).
- **Density Habit:** `9pt` base text on 16:9 widescreen frames gives crisp, uncrowded room for multi-column layouts, `tabularx` tables, and `pgfplots` charts.

---

## 2. Color Usage & Highlighting

### Restraint in Print/Academic Documents
- **`Report_Template_1(1)` & `Particle_Assignment`:**
  `\usepackage[svgnames]{xcolor}` + `\usepackage[colorlinks]{hyperref}` with `\hypersetup{..., allcolors=Black}` ([`__preamble.tex`](file:///home/rajnoor/Github/Brigid/base/Report_Template_1(1)/__preamble.tex#L31)). Hyperlinks remain clickable without blue/red PDF boxes or bright ink distractions.
- **`Double_Helic_Ellipsoid_Channel_Chapter`:**
  `citecolor=Black, urlcolor=DarkSlateGray, linkcolor=DarkSlateGray` ([`Prime.tex`](file:///home/rajnoor/Github/Brigid/base/Double_Helic_Ellipsoid_Channel_Chapter/Prime.tex#L14)) — subtle slate-gray differentiation for URLs and cross-references while keeping citations black.

### Warm Ink in CV
- **`_CV.tex`:**
  `\definecolor{darkgray}{cmyk}{0.5,0.7,1,0.8}` with `allcolors=darkgray` and `ocgcolorlinks` ([`_CV.tex`](file:///home/rajnoor/Github/Brigid/base/Curriculum_Vitae/_CV.tex#L14-L19)). Visually, this CMYK mix reads as a rich espresso/charcoal near-black (`~#211B16`) rather than cold gray, paired with pure black `0.4pt` `\hrule` section dividers.

### High-Contrast Accent Palette in Slides
- **`Presentation_Temp_1/format.tex`:**
  - Primary (`crimson`): `#DC143C` — frametitle background and block-title text.
  - Secondary accent (`accent`): `#EC5800` — progress bar and `\alert{}` text.
  - Surface tints: `crimson!15` (block title fill), `#FBFBFB` (`softgray` block body), `#FFFFFF` (slide canvas), and `gray` at `\tiny` for `\source{}` attributions.

### Code Listing Highlighting (`mystyle`)
Shared identically across [`q_Gaussian/assests.tex`](file:///home/rajnoor/Github/Brigid/base/q_Gaussian_in_Collisional_Plasma_Channel/assests.tex) and [`Double_Helic/Prime.tex`](file:///home/rajnoor/Github/Brigid/base/Double_Helic_Ellipsoid_Channel_Chapter/Prime.tex#L16-L36):
- Background: `backcolour` = `rgb(0.98, 0.98, 0.98)` (`#FAFAFA`).
- Syntax tokens: `codegreen` (`rgb(0,0.6,0)`), `magenta` keywords, `codepurple` (`rgb(0.58,0,0.82)`) strings, `codegray` (`rgb(0.5,0.5,0.5)`) tiny line numbers.
- Framing: `frame=lines` (crisp top and bottom horizontal lines, no heavy box or side bar), `basicstyle=\ttfamily\footnotesize`, `captionpos=b`, `numbers=left`, `tabsize=2`, `breaklines=true`, `escapeinside={\%*}{*)}`.

---

## 3. Spacing, Margins & Table/List Habits

- **Margins:**
  - Reports, Assignments, Theses: `1in` uniform (`left=1in, top=1in, right=1in, bottom=1in`).
  - Articles/Chapters (`Double_Helic`): `left=1in, right=1in, top=1.25in, bottom=1.25in`.
  - CV (`_CV.tex`): `0.75in` uniform for compact single-page density.
- **Line Spacing:**
  - Academic body text: `\doublespacing` in preambles (`Report_Template_1(1)`, `Particle_Assignment`, `q_Gaussian`, `Double_Helic`) with `{\setstretch{1.5} ...}` on frontmatter (Acknowledgement, Abstract, TOC). Note: `onehalf` (`1.5`) is the cleanest balanced default when unifying frontmatter and body without excessive page count bloat, keeping `double` as a single parameter option.
  - CV: Single-spaced with `[parfill]{parskip}` and compressed item lists (`itemsep -0.5em`).
  - Tables: `\renewcommand{\arraystretch}{1.3}` in [`Report_Template_1(1)/__parameters.tex`](file:///home/rajnoor/Github/Brigid/base/Report_Template_1(1)/__parameters.tex#L45) (`1.2` in slides), always using `booktabs` (`\toprule`, `\midrule`, `\bottomrule`) and `@{}...@{}` edge trimming (`Double_Helic/Prime.tex` line 388, `Presentation_Temp_1/format.tex` line 13 `Y` ragged-right `tabularx` column).
- **Paragraph Formatting:** Traditional indentation (`\parindent`, `\parskip=0pt`) in reports/theses/articles; `parskip` in CVs and formal letters.
