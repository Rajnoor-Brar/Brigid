\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{brigid-slides}[2026/12/09 Brigid parameterized Beamer presentation class]

\LoadClass[aspectratio=169,9pt]{beamer}

\RequirePackage{pgfkeys}
\RequirePackage{etoolbox}
\RequirePackage{booktabs,tabularx,longtable,array}
\RequirePackage{appendixnumberbeamer}
\RequirePackage{amsmath,amssymb}
\RequirePackage{pgfplots}
\pgfplotsset{compat=1.18}
\RequirePackage{tikz}
\RequirePackage{svg}
\svgsetup{inkscapelatex=false}
\graphicspath{{./}{./assets/}{./assets/logos/}{../../assets/}{../../assets/logos/}}
\RequirePackage{xstring}
\RequirePackage{dirtytalk}
\RequirePackage{xspace}

% Metropolis base theme
\usetheme[progressbar=frametitle,numbering=fraction,sectionpage=progressbar]{metropolis}

% Parameter storage
\newcommand{\brigid@sdef}[2]{%
  \expandafter\def\csname brigid@sv@#1\endcsname{#2}%
  \pgfkeys{/brigid/slides/#1/.code={\expandafter\def\csname brigid@sv@#1\endcsname{##1}}}%
}
\newcommand{\brigid@sval}[1]{\csname brigid@sv@#1\endcsname}
\newcommand{\brigid@sifnotempty}[3]{%
  \expandafter\ifdefempty\csname brigid@sv@#1\endcsname{#3}{#2}%
}

\brigid@sdef{title}{Presentation Title}
\brigid@sdef{subtitle}{}
\brigid@sdef{author}{Author Name}
\brigid@sdef{institute}{Indian Institute of Technology Mandi}
\brigid@sdef{date}{\today}
\brigid@sdef{logo}{iit-mandi.png}
\brigid@sdef{logo height}{1.4cm}
\brigid@sdef{theme}{crimson}

\newcommand{\BrigidSlideSetup}[1]{%
  \pgfqkeys{/brigid/slides}{#1}%
}

% Color palettes (default crimson matches base/Presentation_Temp_1/format.tex)
\definecolor{brigidSlidePrimary}{HTML}{DC143C}
\definecolor{brigidSlideAccent}{HTML}{EC5800}
\definecolor{brigidSlideSoft}{HTML}{FBFBFB}

\newcommand{\brigid@slides@theme@crimson}{%
  \definecolor{brigidSlidePrimary}{HTML}{DC143C}%
  \definecolor{brigidSlideAccent}{HTML}{EC5800}%
  \definecolor{brigidSlideSoft}{HTML}{FBFBFB}%
}
\newcommand{\brigid@slides@theme@navy}{%
  \definecolor{brigidSlidePrimary}{HTML}{1B365D}%
  \definecolor{brigidSlideAccent}{HTML}{2B6CB0}%
  \definecolor{brigidSlideSoft}{HTML}{F5F8FC}%
}
\newcommand{\brigid@slides@theme@forest}{%
  \definecolor{brigidSlidePrimary}{HTML}{1B4332}%
  \definecolor{brigidSlideAccent}{HTML}{2D6A4F}%
  \definecolor{brigidSlideSoft}{HTML}{F4F9F6}%
}
\newcommand{\brigid@slides@theme@slate}{%
  \definecolor{brigidSlidePrimary}{HTML}{2B4C59}%
  \definecolor{brigidSlideAccent}{HTML}{3D6B7D}%
  \definecolor{brigidSlideSoft}{HTML}{F6F9FA}%
}

\AtEndPreamble{%
  \ifcsdef{brigid@slides@theme@\brigid@sval{theme}}{%
    \csuse{brigid@slides@theme@\brigid@sval{theme}}%
  }{}%
  \setbeamercolor{frametitle}{bg=brigidSlidePrimary,fg=white}%
  \setbeamercolor{progress bar}{fg=brigidSlideAccent,bg=brigidSlidePrimary!20}%
  \setbeamercolor{alerted text}{fg=brigidSlideAccent}%
  \setbeamercolor{block title}{bg=brigidSlidePrimary!14,fg=brigidSlidePrimary}%
  \setbeamercolor{block body}{bg=brigidSlideSoft}%
  \setbeamercolor{background canvas}{bg=white}%

  \title{\brigid@sval{title}}%
  \subtitle{\brigid@sval{subtitle}}%
  \author{\brigid@sval{author}}%
  \institute{\brigid@sval{institute}}%
  \date{\brigid@sval{date}}%
}

% Clean table and footnote helpers
\renewcommand{\arraystretch}{1.2}
\newcolumntype{Y}{>{\raggedright\arraybackslash}X}

\newcommand{\source}[1]{%
  \begin{tikzpicture}[remember picture,overlay]
    \node[anchor=south west,inner sep=0pt,font=\tiny,text=gray]
      at ([xshift=4mm,yshift=2.5mm]current page.south west) {#1};
  \end{tikzpicture}%
}

% Common physics & HEP macros
\providecommand{\MeV}{\,\mathrm{MeV}}
\providecommand{\GeV}{\,\mathrm{GeV}}
\providecommand{\TeV}{\,\mathrm{TeV}}
\providecommand{\fb}{\,\mathrm{fb}}
\providecommand{\fbinv}{\,\mathrm{fb}^{-1}}

% Ready-made title and closing frames
\newcommand{\BrigidTitleSlide}{%
  \begin{frame}[plain]
    \titlepage
    \brigid@sifnotempty{logo}{%
      \begin{tikzpicture}[remember picture,overlay]
        \node[anchor=north east,inner sep=0pt]
          at ([xshift=-8mm,yshift=-7mm]current page.north east)
          {\IfEndWith{\brigid@sval{logo}}{.svg}%
            {\includesvg[height=\brigid@sval{logo height}]{\brigid@sval{logo}}}%
            {\includegraphics[height=\brigid@sval{logo height}]{\brigid@sval{logo}}}};
      \end{tikzpicture}%
    }{}%
  \end{frame}
}

\newcommand{\BrigidThankYouSlide}[1][Thank You!]{%
  \begin{frame}[plain]
    \centering
    \vfill
    {\Huge\bfseries\color{brigidSlidePrimary} #1}\par
    \vspace{0.6em}
    {\normalsize\color{gray} Questions \& Discussion}
    \vfill
  \end{frame}
}
