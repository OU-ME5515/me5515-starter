%% me5515report.cls — ME 5515 Computational Fluid Dynamics, Oakland University
%% Report class for assignments and the undergraduate final report.
%% (Graduate final papers use the official AIAA or ASME conference template instead.)
%%
%% Compiles with pdfLaTeX (Overleaf default) + biber. Text width = 6.5 in, which is the
%% "full" width of the me5515plot figure sizes. Include figures at native size:
%%     \includegraphics{figures/a2_convergence.pdf}        % no width= !
%%
\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{me5515report}[2026/11/18 v0.1 ME 5515 report class]

\newif\if@grad \@gradfalse
\DeclareOption{grad}{\@gradtrue}
\DeclareOption{ug}{\@gradfalse}
\DeclareOption*{\PassOptionsToClass{\CurrentOption}{article}}
\ProcessOptions\relax
\LoadClass[11pt,letterpaper]{article}

% ---------------------------------------------------------------- page & fonts
\RequirePackage[letterpaper,margin=1in,headheight=14pt,footskip=28pt]{geometry}
\RequirePackage[T1]{fontenc}
\RequirePackage{stix2}                          % STIX Two text + math (journal-grade)
\RequirePackage[scale=0.92]{tgheros}           % sans for headings, close to the Inter in figures
\RequirePackage[varqu,scaled=0.95]{zi4}         % Inconsolata for code
\RequirePackage[protrusion=true,expansion=true]{microtype}
\linespread{1.06}
\setlength{\parindent}{0pt}
\setlength{\parskip}{0.55\baselineskip plus 2pt minus 1pt}

% ---------------------------------------------------------------- colour (matches me5515plot)
\RequirePackage[dvipsnames]{xcolor}
\definecolor{mblue}{HTML}{0072B2}
\definecolor{mverm}{HTML}{D55E00}
\definecolor{mgreen}{HTML}{009E73}
\definecolor{mink}{HTML}{1F2328}
\definecolor{mgrey}{HTML}{8C959F}
\definecolor{mlight}{HTML}{F3F5F7}
\color{mink}
% Accent of headings, links and captions. Match it to your figure palette with \accentcolor{RRGGBB}
% (choose a dark colour: text needs a contrast of at least 4.5:1 on white).
\newcommand{\accentcolor}[1]{\definecolor{mblue}{HTML}{#1}}

% ---------------------------------------------------------------- maths, units, tables
\RequirePackage{amsmath,mathtools}
\RequirePackage{siunitx}
\sisetup{separate-uncertainty, round-mode=uncertainty, per-mode=power,
         group-separator={\,}, exponent-product=\times, print-unity-mantissa=false}
\RequirePackage{booktabs}
\RequirePackage{array,tabularx}
\renewcommand{\arraystretch}{1.15}

% ---------------------------------------------------------------- figures & captions
\RequirePackage{graphicx}
\graphicspath{{figures/}}
\RequirePackage[font={small},labelfont={sf,bf,color=mblue},labelsep=quad,
                justification=raggedright,singlelinecheck=false,skip=6pt]{caption}
\RequirePackage[font=small,labelfont={sf,bf}]{subcaption}

% ---------------------------------------------------------------- headings
\RequirePackage{titlesec}
\titleformat{\section}{\sffamily\Large\bfseries}{\color{mblue}\thesection}{0.7em}{}
\titleformat{\subsection}{\sffamily\large\bfseries}{\color{mblue}\thesubsection}{0.6em}{}
\titleformat{\subsubsection}{\sffamily\normalsize\bfseries}{\color{mblue}\thesubsubsection}{0.5em}{}
\titlespacing*{\section}{0pt}{1.6ex plus .5ex}{0.6ex}
\titlespacing*{\subsection}{0pt}{1.3ex plus .4ex}{0.4ex}
\titlespacing*{\subsubsection}{0pt}{1.1ex plus .3ex}{0.2ex}

% ---------------------------------------------------------------- lists, boxes, code
\RequirePackage{enumitem}
\setlist{itemsep=1pt,topsep=2pt,leftmargin=1.4em}
\RequirePackage[most]{tcolorbox}
\newtcolorbox{keyresult}[1][Key result]{enhanced,breakable,colback=mlight,colframe=mblue,
  boxrule=0pt,leftrule=2.5pt,arc=0pt,left=8pt,right=8pt,top=5pt,bottom=5pt,
  fonttitle=\sffamily\bfseries\small,coltitle=mblue,colbacktitle=mlight,title={#1},
  attach title to upper={\par\smallskip}}
\newtcolorbox{aiwrong}[1][Where the AI was wrong]{enhanced,breakable,colback=white,
  colframe=mverm,boxrule=0.6pt,arc=1.5pt,left=8pt,right=8pt,top=5pt,bottom=5pt,
  fonttitle=\sffamily\bfseries\small,colbacktitle=mverm,title={#1}}
\newtcolorbox{instructions}{enhanced,breakable,colback=mlight,colframe=mgrey,boxrule=0.4pt,
  arc=1.5pt,left=7pt,right=7pt,top=4pt,bottom=4pt,fontupper=\small\color{mgrey!40!mink}}
\RequirePackage{listings}
\lstset{basicstyle=\ttfamily\footnotesize,columns=fullflexible,keepspaces=true,
  frame=l,framerule=1.5pt,rulecolor=\color{mgrey},xleftmargin=8pt,framexleftmargin=6pt,
  backgroundcolor=\color{mlight},keywordstyle=\color{mblue}\bfseries,
  commentstyle=\color{mgrey}\itshape,stringstyle=\color{mverm},showstringspaces=false,
  breaklines=true,numbers=none,aboveskip=6pt,belowskip=4pt}

% ---------------------------------------------------------------- references & links
\RequirePackage[backend=biber,style=numeric-comp,sorting=none,maxbibnames=6,
                giveninits=true,doi=true,url=false]{biblatex}
\RequirePackage{xurl}
\RequirePackage[colorlinks=true,linkcolor=mblue,citecolor=mblue,urlcolor=mblue]{hyperref}
\RequirePackage[capitalise,noabbrev]{cleveref}

% ---------------------------------------------------------------- CFD shorthands
\newcommand{\dd}{\mathop{}\!\mathrm{d}}                 % upright differential
\newcommand{\pd}[2]{\frac{\partial #1}{\partial #2}}
\newcommand{\vect}[1]{\boldsymbol{#1}}
\newcommand{\order}[1]{\mathcal{O}\!\left(#1\right)}
\newcommand{\Rey}{\mathrm{Re}}
\newcommand{\Pe}{\mathrm{Pe}}
\newcommand{\CFL}{\mathrm{CFL}}
\newcommand{\pobs}{p_{\mathrm{obs}}}
\newcommand{\GCI}{\mathrm{GCI}}
\newcommand{\code}[1]{\texttt{\small #1}}

% ---------------------------------------------------------------- metadata & title block
\newcommand{\@assignment}{A?}\newcommand{\@atitle}{Title}
\newcommand{\@student}{Student name}\newcommand{\@repo}{}
\newcommand{\@subtag}{a?-submit}\newcommand{\@commit}{}
\newcommand{\@term}{Winter 2027}
\newcommand{\assignment}[2]{\renewcommand{\@assignment}{#1}\renewcommand{\@atitle}{#2}}
\newcommand{\student}[1]{\renewcommand{\@student}{#1}}
\newcommand{\repo}[1]{\renewcommand{\@repo}{#1}}
\newcommand{\submissiontag}[1]{\renewcommand{\@subtag}{#1}}
\newcommand{\commit}[1]{\renewcommand{\@commit}{#1}}
\newcommand{\term}[1]{\renewcommand{\@term}{#1}}
\newcommand{\levelname}{\if@grad Graduate\else Undergraduate\fi}

\renewcommand{\maketitle}{%
  \thispagestyle{plain}%
  {\sffamily\small\color{mgrey}ME\,5515 \textperiodcentered{} Computational Fluid Dynamics
   \textperiodcentered{} Oakland University \textperiodcentered{} \@term\par}
  \vspace{2pt}{\color{mblue}\rule{\linewidth}{1.2pt}}\par\vspace{6pt}
  {\sffamily\bfseries\huge\@assignment\hspace{0.4em}{\color{mgrey}|}\hspace{0.4em}\@atitle\par}
  \vspace{8pt}
  {\sffamily\small
   \begin{tabularx}{\linewidth}{@{}l X l l@{}}
     \color{mgrey}Student & \@student & \color{mgrey}Level & \levelname\\
     \color{mgrey}Repository & \ifx\@repo\@empty--\else\url{\@repo}\fi &
     \color{mgrey}Submission & \texttt{\@subtag}\ifx\@commit\@empty\else\ @ \texttt{\@commit}\fi\\
   \end{tabularx}\par}
  \vspace{2pt}{\color{mgrey!50}\rule{\linewidth}{0.4pt}}\par\vspace{4pt}%
  \hypersetup{pdftitle={ME5515 \@assignment: \@atitle},pdfauthor={\@student}}%
}

% ---------------------------------------------------------------- header / footer
\RequirePackage{fancyhdr,lastpage}
\pagestyle{fancy}\fancyhf{}
\renewcommand{\headrulewidth}{0pt}
\fancyhead[L]{\sffamily\footnotesize\color{mgrey}ME\,5515 \textperiodcentered{} \@assignment}
\fancyhead[R]{\sffamily\footnotesize\color{mgrey}\@student}
\fancyfoot[R]{\sffamily\footnotesize\color{mgrey}\thepage\,/\,\pageref*{LastPage}}
\fancypagestyle{plain}{\fancyhf{}\renewcommand{\headrulewidth}{0pt}%
  \fancyfoot[R]{\sffamily\footnotesize\color{mgrey}\thepage\,/\,\pageref*{LastPage}}}

% ---------------------------------------------------------------- checklist helpers
\newcommand{\checkbox}{\raisebox{-0.1ex}{\fboxsep=0pt\fbox{\phantom{\rule{0.8em}{0.8em}}}}}
\newcommand{\checked}{\raisebox{-0.1ex}{\fboxsep=0pt\fbox{\makebox[0.8em][c]{\color{mgreen}\ding{51}}}}}
\RequirePackage{pifont}
\newcommand{\gradonly}{\texorpdfstring{\textsf{\footnotesize\color{mverm}[grad]}}{}}
\newcommand{\exemplary}{\texorpdfstring{\textsf{\footnotesize\color{mgreen}[Exemplary]}}{}}

\endinput
