\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{brigid-poster}[2026/12/09 Brigid parameterized conference poster class]

\RequirePackage{etoolbox}

\def\brigid@postersize{a0paper}
\def\brigid@posterorient{landscape}
\DeclareOption{a0paper}{\def\brigid@postersize{a0paper}}
\DeclareOption{a1paper}{\def\brigid@postersize{a1paper}}
\DeclareOption{a2paper}{\def\brigid@postersize{a2paper}}
\DeclareOption{landscape}{\def\brigid@posterorient{landscape}}
\DeclareOption{portrait}{\def\brigid@posterorient{portrait}}
\DeclareOption*{\PassOptionsToClass{\CurrentOption}{article}}
\ProcessOptions\relax

\LoadClass[12pt]{article}

\RequirePackage{iftex}
\ifPDFTeX
  \RequirePackage[T1]{fontenc}
  \RequirePackage[utf8]{inputenc}
  \InputIfFileExists{glyphtounicode}{}{\relax}
  \ifdef{\pdfgentounicode}{\pdfgentounicode=1}{}
\fi
\RequirePackage[english]{babel}
\RequirePackage{lmodern}
\RequirePackage{anyfontsize}
\RequirePackage{pgfkeys}
\RequirePackage{xstring}
\RequirePackage[\brigid@postersize,\brigid@posterorient,margin=1.2cm]{geometry}
\RequirePackage[dvipsnames,svgnames,table]{xcolor}
\RequirePackage{graphicx}
\RequirePackage{svg}
\svgsetup{inkscapelatex=false}
\graphicspath{{./}{./assets/}{./assets/logos/}{../../assets/}{../../assets/logos/}}
\RequirePackage{amsmath,amssymb,mathtools,bm}
\RequirePackage{booktabs,tabularx,enumitem}
\RequirePackage{tikz}
\RequirePackage{pgfplots}
\pgfplotsset{compat=1.18}
\RequirePackage{qrcode}
\RequirePackage[most]{tcolorbox}
\tcbuselibrary{poster,skins}
\RequirePackage{hyperref}

\pagestyle{empty}
\renewcommand{\arraystretch}{1.2}
\setlength{\parindent}{0pt}
\setlength{\parskip}{0.4em}

% Parameter storage
\newcommand{\brigid@pdef}[2]{%
  \expandafter\def\csname brigid@pv@#1\endcsname{#2}%
  \pgfkeys{/brigid/poster/#1/.code={\expandafter\def\csname brigid@pv@#1\endcsname{##1}}}%
}
\newcommand{\brigid@pval}[1]{\csname brigid@pv@#1\endcsname}
\newcommand{\brigid@pifnotempty}[3]{%
  \expandafter\ifdefempty\csname brigid@pv@#1\endcsname{#3}{#2}%
}

\brigid@pdef{title}{Poster Title}
\brigid@pdef{subtitle}{}
\brigid@pdef{authors}{Author One, Author Two}
\brigid@pdef{affiliations}{Department, University / Institute Name}
\brigid@pdef{event}{Conference / Symposium Name}
\brigid@pdef{contact}{author@example.edu}
\brigid@pdef{logo}{}
\brigid@pdef{logo height}{5.0cm}
\brigid@pdef{qr url}{}
\brigid@pdef{columns}{3}
\brigid@pdef{rows}{4}
\brigid@pdef{theme}{crimson} % crimson | navy | forest | slate | classic

\newcommand{\BrigidPosterSetup}[1]{%
  \pgfqkeys{/brigid/poster}{#1}%
}

% Color palettes (default crimson aligns with Presentation_Temp_1)
\definecolor{posterPrimary}{HTML}{DC143C}
\definecolor{posterAccent}{HTML}{EC5800}
\definecolor{posterSoft}{HTML}{FBFBFB}
\definecolor{posterTint}{HTML}{FBE9ED}
\definecolor{posterText}{HTML}{111111}
\definecolor{posterMuted}{HTML}{4A4E5A}
\definecolor{posterRule}{HTML}{D8DCE2}

\AtEndPreamble{%
  \ifdefstring{\brigid@pv@theme}{navy}{%
    \definecolor{posterPrimary}{HTML}{1B365D}%
    \definecolor{posterAccent}{HTML}{2B6CB0}%
    \definecolor{posterTint}{HTML}{EBF1F8}%
  }{%
    \ifdefstring{\brigid@pv@theme}{forest}{%
      \definecolor{posterPrimary}{HTML}{1B4332}%
      \definecolor{posterAccent}{HTML}{2D6A4F}%
      \definecolor{posterTint}{HTML}{EAF3EE}%
    }{%
      \ifdefstring{\brigid@pv@theme}{slate}{%
        \definecolor{posterPrimary}{HTML}{2F4F4F}%
        \definecolor{posterAccent}{HTML}{4A7070}%
        \definecolor{posterTint}{HTML}{ECF2F2}%
      }{%
        \ifdefstring{\brigid@pv@theme}{classic}{%
          \definecolor{posterPrimary}{HTML}{1A1A1A}%
          \definecolor{posterAccent}{HTML}{4A4A4A}%
          \definecolor{posterTint}{HTML}{EFEFEF}%
        }{}%
      }%
    }%
  }%
  \hypersetup{
    pdftitle={\brigid@pval{title}},
    pdfauthor={\brigid@pval{authors}},
    colorlinks=true,
    linkcolor=posterPrimary,
    urlcolor=posterPrimary
  }%
}

% Render logo helper
\newcommand{\brigid@posterlogo}{%
  \brigid@pifnotempty{logo}{%
    \IfEndWith{\brigid@pval{logo}}{.svg}{%
      \includesvg[height=\brigid@pval{logo height}]{\brigid@pval{logo}}%
    }{%
      \includegraphics[height=\brigid@pval{logo height}]{\brigid@pval{logo}}%
    }%
  }{}%
}

% Main poster canvas environment wrapping tcbposter
\newenvironment{BrigidPoster}{%
  \begin{tcbposter}[
    coverage={spread},
    poster={showframe=false, columns=\brigid@pval{columns}, rows=\brigid@pval{rows}, spacing=7mm}
  ]
  % Header banner spanning all columns
  \posterbox[
    enhanced,
    colback=white,
    colframe=posterPrimary,
    boxrule=0pt,
    toprule=4pt,
    bottomrule=2.5pt,
    arc=0pt,
    left=10mm, right=10mm, top=7mm, bottom=7mm
  ]{name=header, column=1, span=\brigid@pval{columns}, below=top}{%
    \begin{minipage}[c]{0.16\linewidth}
      \raggedright
      \brigid@posterlogo
    \end{minipage}%
    \hfill
    \begin{minipage}[c]{0.66\linewidth}
      \centering
      {\fontsize{44}{52}\selectfont\bfseries\color{posterPrimary}\brigid@pval{title}\par}%
      \brigid@pifnotempty{subtitle}{%
        \vspace{0.35em}%
        {\fontsize{24}{30}\selectfont\itshape\color{posterMuted}\brigid@pval{subtitle}\par}%
      }{}%
      \vspace{0.6em}%
      {\fontsize{24}{30}\selectfont\bfseries\color{posterText}\brigid@pval{authors}\par}%
      \vspace{0.25em}%
      {\fontsize{18}{24}\selectfont\color{posterMuted}\brigid@pval{affiliations}\par}%
    \end{minipage}%
    \hfill
    \begin{minipage}[c]{0.14\linewidth}
      \raggedleft
      \brigid@pifnotempty{qr url}{%
        \qrcode[height=3.4cm]{\brigid@pval{qr url}}\\[0.2em]%
        {\scriptsize\color{posterMuted}\texttt{Scan for Paper}}%
      }{}%
    \end{minipage}%
  }%
  % Footer strip defined before body blocks so blocks can reference `above=footer`
  \posterbox[
    enhanced,
    colback=posterSoft,
    colframe=posterRule,
    boxrule=0pt,
    toprule=1pt,
    arc=0pt,
    left=8mm, right=8mm, top=3mm, bottom=3mm
  ]{name=footer, column=1, span=\brigid@pval{columns}, above=bottom}{%
    \small\color{posterMuted}\textbf{\color{posterPrimary}\brigid@pval{event}}%
    \hfill
    \texttt{\brigid@pval{contact}}%
  }%
}{%
  \end{tcbposter}%
}

% Poster content block macro: \BrigidPosterBlock{tcbposter-placement}{Title}{Body}
\newcommand{\BrigidPosterBlock}[3]{%
  \posterbox[
    enhanced,
    colback=posterSoft,
    colframe=posterRule,
    colbacktitle=posterTint,
    coltitle=posterPrimary,
    fonttitle=\fontsize{26}{32}\selectfont\bfseries,
    fontupper=\fontsize{20}{28}\selectfont,
    title={#2},
    boxrule=0.8pt,
    leftrule=3pt,
    borderline west={4pt}{0pt}{posterPrimary},
    arc=2pt,
    left=8mm, right=8mm, top=7mm, bottom=7mm,
    toptitle=5mm, bottomtitle=5mm
  ]{#1}{#3}%
}
