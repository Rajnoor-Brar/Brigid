\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{brigid-cv}[2026/12/09 Brigid parameterized CV/Resume class]

\LoadClass[11pt,a4paper]{article}

\RequirePackage{iftex}
\RequirePackage{pgfkeys}
\RequirePackage{etoolbox}
\RequirePackage[parfill]{parskip}
\RequirePackage{array}
\RequirePackage{ifthen}
\RequirePackage[left=0.72in,top=0.68in,right=0.72in,bottom=0.68in]{geometry}
\RequirePackage{enumitem}
\RequirePackage{xcolor}
\RequirePackage{pdfpages}
\RequirePackage{lastpage}
\RequirePackage{fancyhdr}
\RequirePackage[numbers,sort&compress]{natbib}
\RequirePackage{hyperref}
\RequirePackage{bookmark}

\pagestyle{empty}

% Engine-aware font setup: uses CormorantGaramond + Quattrocento + lmodern on LuaLaTeX/XeLaTeX,
% and gracefully uses TeX Gyre Pagella (display name) + Latin Modern (body) on pdfLaTeX
% to match base/Curriculum_Vitae/resume.cls.
\ifLuaTeX
  \RequirePackage{fontspec}
  \IfFileExists{CormorantGaramond.ttf}{%
    \newfontfamily\brigid@namefont{CormorantGaramond.ttf}%
    \newfontfamily\brigid@metafont{Quattrocento-Regular.ttf}[BoldFont=Quattrocento-Bold.ttf]%
  }{%
    \newfontfamily\brigid@namefont{TeX Gyre Pagella}%
    \newfontfamily\brigid@metafont{Latin Modern Roman}%
  }%
  \RequirePackage{lmodern}
\else
  \ifXeTeX
    \RequirePackage{fontspec}
    \IfFileExists{CormorantGaramond.ttf}{%
      \newfontfamily\brigid@namefont{CormorantGaramond.ttf}%
      \newfontfamily\brigid@metafont{Quattrocento-Regular.ttf}[BoldFont=Quattrocento-Bold.ttf]%
    }{%
      \newfontfamily\brigid@namefont{TeX Gyre Pagella}%
      \newfontfamily\brigid@metafont{Latin Modern Roman}%
    }%
    \RequirePackage{lmodern}
  \else
    \RequirePackage[T1]{fontenc}
    \RequirePackage[utf8]{inputenc}
    \InputIfFileExists{glyphtounicode}{}{\relax}
    \ifdef{\pdfgentounicode}{\pdfgentounicode=1}{}
    \RequirePackage{lmodern}
    \newcommand{\brigid@namefont}{\fontfamily{qpl}\selectfont}
    \newcommand{\brigid@metafont}{\rmfamily}
  \fi
\fi

\RequirePackage{microtype}

% Parameter storage
\newcommand{\brigid@cdef}[2]{%
  \expandafter\def\csname brigid@cv@#1\endcsname{#2}%
  \pgfkeys{/brigid/cv/#1/.code={\expandafter\def\csname brigid@cv@#1\endcsname{##1}}}%
}
\newcommand{\brigid@cval}[1]{\csname brigid@cv@#1\endcsname}
\newcommand{\brigid@cifnotempty}[3]{%
  \expandafter\ifdefempty\csname brigid@cv@#1\endcsname{#3}{#2}%
}

\brigid@cdef{name}{Your Name}
\brigid@cdef{tagline}{}
\brigid@cdef{address}{}
\brigid@cdef{phone}{}
\brigid@cdef{email}{}
\brigid@cdef{website}{}
\brigid@cdef{github}{}
\brigid@cdef{linkedin}{}
\brigid@cdef{theme}{darkgray}
\brigid@cdef{style}{compact}
\pgfkeys{/brigid/cv/cv style/.style={/brigid/cv/style=#1}}

\newcommand{\BrigidCVSetup}[1]{%
  \pgfqkeys{/brigid/cv}{#1}%
}

% Color palettes (default darkgray matches base/Curriculum_Vitae/_CV.tex CMYK ink)
\definecolor{cvAccent}{cmyk}{0.5,0.7,1,0.8}
\definecolor{cvHeading}{HTML}{000000}
\definecolor{cvText}{HTML}{111111}
\definecolor{cvMuted}{HTML}{3D3D3D}
\definecolor{cvRule}{HTML}{000000}

\AtEndPreamble{%
  \ifdefstring{\brigid@cv@theme}{crimson}{%
    \definecolor{cvAccent}{HTML}{9B1C31}%
    \definecolor{cvHeading}{HTML}{9B1C31}%
    \definecolor{cvRule}{HTML}{9B1C31}%
  }{%
    \ifdefstring{\brigid@cv@theme}{navy}{%
      \definecolor{cvAccent}{HTML}{1B365D}%
      \definecolor{cvHeading}{HTML}{1B365D}%
      \definecolor{cvRule}{HTML}{1B365D}%
    }{%
      \ifdefstring{\brigid@cv@theme}{slate}{%
        \definecolor{cvAccent}{HTML}{2F4F4F}%
        \definecolor{cvHeading}{HTML}{2F4F4F}%
        \definecolor{cvRule}{HTML}{2F4F4F}%
      }{%
        \definecolor{cvAccent}{cmyk}{0.5,0.7,1,0.8}%
        \definecolor{cvHeading}{HTML}{000000}%
        \definecolor{cvRule}{HTML}{000000}%
      }%
    }%
  }%
  \ifdefstring{\brigid@cv@style}{academic}{%
    \pagestyle{fancy}%
    \fancyhf{}%
    \renewcommand{\headrulewidth}{0pt}%
    \fancyfoot[L]{\footnotesize\color{cvMuted}\brigid@cval{name}}%
    \fancyfoot[R]{\footnotesize\color{cvMuted}\thepage\ / \pageref*{LastPage}}%
    \thispagestyle{plain}%
    \fancypagestyle{plain}{%
      \fancyhf{}%
      \renewcommand{\headrulewidth}{0pt}%
      \fancyfoot[R]{\footnotesize\color{cvMuted}\thepage\ / \pageref*{LastPage}}%
    }%
  }{}%
  \hypersetup{
    pdftitle={\brigid@cval{name} - CV},
    pdfauthor={\brigid@cval{name}},
    colorlinks=true,
    linkcolor=cvAccent,
    urlcolor=cvAccent,
    pdfborder={0 0 0}
  }%
}

\newcommand{\cv@sep}{\quad$\diamond$\quad}

% Header block (matches base/Curriculum_Vitae/resume.cls)
\newcommand{\BrigidCVHeader}{%
  \begin{center}
    {\brigid@namefont\bfseries\fontsize{32}{36}\selectfont\color{cvHeading}\brigid@cval{name}\par}
    \brigid@cifnotempty{tagline}{%
      \vspace{0.25em}%
      {\small\itshape\color{cvMuted}\brigid@cval{tagline}\par}%
    }{}%
    \vspace{0.45em}%
    {\brigid@metafont\normalsize\color{cvText}%
      \def\cv@needsep{0}%
      \brigid@cifnotempty{address}{\brigid@cval{address}\def\cv@needsep{1}}{}%
      \brigid@cifnotempty{phone}{\ifnum\cv@needsep=1\cv@sep\fi\brigid@cval{phone}\def\cv@needsep{1}}{}%
      \brigid@cifnotempty{email}{\ifnum\cv@needsep=1\cv@sep\fi\href{mailto:\brigid@cval{email}}{\brigid@cval{email}}}{}%
      \par
      \def\cv@needsep{0}%
      \brigid@cifnotempty{website}{\href{https://\brigid@cval{website}}{\texttt{\brigid@cval{website}}}\def\cv@needsep{1}}{}%
      \brigid@cifnotempty{linkedin}{\ifnum\cv@needsep=1\cv@sep\fi\href{https://\brigid@cval{linkedin}}{\texttt{\brigid@cval{linkedin}}}\def\cv@needsep{1}}{}%
      \brigid@cifnotempty{github}{\ifnum\cv@needsep=1\cv@sep\fi\href{https://\brigid@cval{github}}{\texttt{\brigid@cval{github}}}}{}%
      \par
    }%
  \end{center}
  \vspace{0.3em}
}

% Section environment (matches resume.cls rSection)
\newenvironment{cvSection}[1]{%
  \vspace{0.6em}%
  {\noindent\bfseries\color{cvHeading}\MakeUppercase{#1}}\par
  \vspace{0.2em}%
  {\color{cvRule}\hrule height 0.5pt}%
  \vspace{0.35em}%
  \begin{list}{}{\setlength{\leftmargin}{1.5em}\setlength{\rightmargin}{0pt}\setlength{\topsep}{0pt}\setlength{\partopsep}{0pt}}%
  \item[]%
}{%
  \end{list}%
}

% Experience / Project entry (matches resume.cls rSubsection)
\newenvironment{cvEntry}[4]{%
  \noindent\textbf{\color{cvText}#1} \hfill {#2}%
  \ifstrempty{#3}{}{%
    \\\textit{#3} \hfill \textit{\color{cvMuted}#4}%
  }%
  \begin{itemize}[leftmargin=1.1em, itemsep=1.5pt, topsep=2pt, parsep=0pt, label=$\cdot$]%
}{%
  \end{itemize}%
  \vspace{0.35em}%
}

% Education entry (matches resume.cls education)
\newenvironment{cvEducation}[4]{%
  \noindent\textbf{\color{cvText}#1} \hfill \textit{#2}\par
  \vspace{0.1em}%
  \noindent#3 \hfill {\texttt{#4}}%
  \begin{itemize}[leftmargin=1.2em, itemsep=1pt, topsep=2pt, parsep=0pt, label=\textbullet]%
}{%
  \end{itemize}%
  \vspace{0.4em}%
}

% Publication entry: \cvPublication{Journal/Venue}{Publisher}{Date}{Citation}{Title}{URL/DOI}
\newcommand{\cvPublication}[6]{%
  \noindent\textbf{\color{cvText}#1}\ifstrempty{#2}{}{, #2} \hfill \textit{#3}%
  \begin{itemize}[leftmargin=1.2em, itemsep=1pt, topsep=2pt, parsep=0pt, label=\textbullet]
    \item #4.\\ \textit{#5}.\\ \url{#6}
  \end{itemize}%
  \vspace{0.25em}%
}

% Certificate entry: \cvCertificate{Name}{Issuer}{Date}{URL}{Link/ID Label}
\newcommand{\cvCertificate}[5]{%
  \noindent\textbf{\color{cvText}#1}\ifstrempty{#3}{}{ \hfill \textit{#3}}\par
  \noindent{\small #2}\ifstrempty{#4}{}{\hfill\href{#4}{\texttt{#5}}}\par
  \vspace{0.3em}%
}

% Optional BibTeX publication list for multi-page academic CVs
\newcommand{\BrigidCVPublications}[2][unsrtnat]{%
  \begingroup
  \renewcommand{\section}[2]{}%
  \bibliographystyle{#1}%
  \bibliography{#2}%
  \endgroup
}

% External PDF attachments (mirrors base/Curriculum_Vitae/_PostAppend.tex)
\newcommand{\BrigidCVAppendPDF}[2][pages=-]{%
  \includepdf[#1]{#2}%
}
