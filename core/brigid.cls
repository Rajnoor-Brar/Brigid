\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{brigid}[2026/12/09 Brigid unified modular LaTeX class]

\RequirePackage{etoolbox}

% Document type selection (default: report)
\def\brigid@doctype{report}
\def\brigid@baseclass{article}
\def\brigid@ptsize{11pt}
\def\brigid@classopts{a4paper}

\DeclareOption{assignment}{\def\brigid@doctype{assignment}\def\brigid@baseclass{article}}
\DeclareOption{report}{\def\brigid@doctype{report}\def\brigid@baseclass{article}}
\DeclareOption{thesis}{\def\brigid@doctype{thesis}\def\brigid@baseclass{report}}
\DeclareOption{article}{\def\brigid@doctype{article}\def\brigid@baseclass{article}}
\DeclareOption{letter}{\def\brigid@doctype{letter}\def\brigid@baseclass{article}}
\DeclareOption{notes}{\def\brigid@doctype{notes}\def\brigid@baseclass{article}}
\DeclareOption{proposal}{\def\brigid@doctype{proposal}\def\brigid@baseclass{article}}

\DeclareOption{10pt}{\def\brigid@ptsize{10pt}}
\DeclareOption{11pt}{\def\brigid@ptsize{11pt}}
\DeclareOption{12pt}{\def\brigid@ptsize{12pt}}

\DeclareOption{twoside}{\appto\brigid@classopts{,twoside}}
\DeclareOption{oneside}{\appto\brigid@classopts{,oneside}}
\DeclareOption{twocolumn}{\appto\brigid@classopts{,twocolumn}}
\DeclareOption{draft}{\appto\brigid@classopts{,draft}}
\DeclareOption{final}{\appto\brigid@classopts{,final}}

\DeclareOption*{\PassOptionsToClass{\CurrentOption}{\brigid@baseclass}}
\ProcessOptions\relax

\LoadClass[\brigid@ptsize,\brigid@classopts]{\brigid@baseclass}

% Load modular Brigid core packages in safe dependency order
\RequirePackage{brigid-params}
% Resolve modules before typography's spacing hooks add vertical material.
\RequirePackage{brigid-modules}
\RequirePackage{brigid-typography}
\RequirePackage{brigid-theme}
\RequirePackage{brigid-layout}
\RequirePackage{brigid-math}
\RequirePackage{brigid-boxes}
\RequirePackage{brigid-code}
\RequirePackage{brigid-plots}
\RequirePackage{brigid-title}
\RequirePackage{brigid-frontmatter}
\RequirePackage{brigid-letter}
\RequirePackage{multicol}

% Apply per-document-type defaults (can be overridden by \BrigidSetup in params.tex)
\BrigidSetup{doc-class=\brigid@doctype}

\ifdefstring{\brigid@doctype}{assignment}{%
  \BrigidSetup{
    type={Assignment},
    title style=compact,
    show titlepage=false,
    show toc=false,
    show lof=false,
    show lot=false,
    show abstract=false,
    show acknowledgement=false,
    show declaration=false,
    show certificate=false,
    show validation=false,
    spacing=onehalf,
    paragraph style=indent,
    margins=normal,
    header style=rule
  }%
}{}

\ifdefstring{\brigid@doctype}{report}{%
  \BrigidSetup{
    type={Report},
    title style=academic,
    show titlepage=true,
    show toc=true,
    show lof=false,
    show lot=false,
    show abstract=true,
    show acknowledgement=true,
    show declaration=false,
    show certificate=false,
    show validation=false,
    spacing=onehalf,
    paragraph style=indent,
    margins=normal,
    header style=rule
  }%
}{}

\ifdefstring{\brigid@doctype}{thesis}{%
  \BrigidSetup{
    type={Undergraduate Thesis},
    title style=academic,
    show titlepage=true,
    show toc=true,
    show lof=true,
    show lot=false,
    show abstract=true,
    show acknowledgement=true,
    show declaration=true,
    show certificate=true,
    show validation=false,
    spacing=onehalf,
    paragraph style=indent,
    margins=normal,
    header style=rule
  }%
}{}

\ifdefstring{\brigid@doctype}{article}{%
  \BrigidSetup{
    type={Research Article},
    title style=banner,
    show titlepage=false,
    show toc=false,
    show lof=false,
    show lot=false,
    show abstract=true,
    show acknowledgement=false,
    show declaration=false,
    show certificate=false,
    show validation=false,
    spacing=single,
    paragraph style=indent,
    margins=normal,
    header style=clean
  }%
}{}

\ifdefstring{\brigid@doctype}{letter}{%
  \BrigidSetup{
    type={Letter},
    title style=compact,
    show titlepage=false,
    show toc=false,
    show lof=false,
    show lot=false,
    show abstract=false,
    show acknowledgement=false,
    show declaration=false,
    show certificate=false,
    show validation=false,
    spacing=single,
    margins=normal,
    header style=none,
    paragraph style=skip,
    letter style=formal
  }%
}{}

\ifdefstring{\brigid@doctype}{notes}{%
  \BrigidSetup{
    type={Lecture Notes},
    title style=compact,
    show titlepage=false,
    show toc=false,
    show lof=false,
    show lot=false,
    show abstract=false,
    show acknowledgement=false,
    show declaration=false,
    show certificate=false,
    show validation=false,
    spacing=single,
    margins=compact,
    header style=rule,
    paragraph style=skip,
    page of total=true
  }%
}{}

\ifdefstring{\brigid@doctype}{proposal}{%
  \BrigidSetup{
    type={Research Proposal},
    title style=compact,
    show titlepage=false,
    show toc=false,
    show lof=false,
    show lot=false,
    show abstract=true,
    show acknowledgement=false,
    show declaration=false,
    show certificate=false,
    show validation=false,
    spacing=onehalf,
    margins=normal,
    header style=rule,
    paragraph style=indent
  }%
}{}

% Notes cheatsheet multi-column wrapper (active when `note layout = cheatsheet`)
\newenvironment{BrigidNotesBody}{%
  \brigid@ifmatch{note layout}{cheatsheet}{%
    \footnotesize
    \setlength{\columnsep}{22pt}%
    \begin{multicols}{\brigid@val{note columns}}%
  }{}%
}{%
  \brigid@ifmatch{note layout}{cheatsheet}{%
    \end{multicols}%
  }{}%
}
