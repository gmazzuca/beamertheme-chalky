# Chalky Beamer theme: reference for AI assistants

Read this before writing or editing a deck that uses `\usetheme{Chalky}`. It lists the complete public interface. Do not invent other commands, options or styles. Human documentation is in `README.md`; working examples of every feature are in `showcase.tex`.

## Hard rules

1. Compile with **LuaLaTeX**. pdfLaTeX and XeLaTeX stop with an error. Run twice, or use `latexmk -lualatex main.tex`.
2. Do not load or set fonts (`fontspec`, `unicode-math`, `\setmainfont`, `\usefonttheme`, `inputenc`, `fontenc`). The theme does this.
3. Do not set `\usecolortheme`, `\usefonttheme`, `\useinnertheme` or `\useoutertheme`.
4. Never combine `rounded corners` with a chalk style. It fails with `Dimension too large`.
5. `\bblue`, `\bred`, `\bgreen`, `\byellow`, `\bwhite` are for **text only**. In math they raise errors; use `\cblue`, `\cred`, and so on.
6. Frames containing `tikzcd`, `verbatim` or `\verb` need `\begin{frame}[fragile]`, with `\end{frame}` alone on its line.
7. Text must use the Latin alphabet. Greek or Cyrillic letters typed as text disappear with only a log message. Write Greek in math: `$\alpha$`.
8. Use the theme's color names, not `blue`, `red`, `black` or `white`. Theme colors adapt to `mode=whiteboard`; fixed ones may become invisible.

## Minimal deck

```latex
% !TEX program = lualatex
\documentclass[aspectratio=169,10pt]{beamer}
\usetheme[footline=number]{Chalky}
\hypersetup{colorlinks=true, urlcolor=ChalkSky, linkcolor=ChalkMint, citecolor=ChalkGold}

\title{Title}
\subtitle{Subtitle}
\author{Author}
\institute{Institution}
\date{\today}
\jointwork{Joint work with A.~Coauthor}

\begin{document}

\begin{frame}[plain]
  \titlepage
\end{frame}

\begin{frame}{Frame title}{Optional frame subtitle}
  \begin{block}{Theorem}
    If $\cblue{a} = \cred{b}$, then $\chalkcircle{\frac{a}{b} = 1}$.
  \end{block}
\end{frame}

\end{document}
```

Already loaded by the theme: `amsmath`, `mathtools`, `fontspec`, `unicode-math`, `xcolor`, `tcolorbox`, `graphicx`, `tikz` (libraries `decorations.pathmorphing`, `arrows.meta`, `calc`, `positioning`, `tikzmark`, `patterns`). Beamer loads `hyperref`. Load `tikz-cd`, `pgfplots` and `booktabs` yourself when needed, after `\usetheme`.

## Finding the theme

`\usetheme{Chalky}` works if either:

- the contents of `chalky/` (`beamerthemeChalky.sty`, `chalky-tikz.sty`, `chalky.lua`, `fonts/`, `assets/`) are next to the main `.tex` file, or
- the theme is installed in a texmf tree. Check with `kpsewhich beamerthemeChalky.sty`.

If `chalky/` is a subfolder of the project, add this before `\usetheme`:

```latex
\makeatletter\def\input@path{{chalky/}}\makeatother
```

This produces the warning `You have requested package 'chalky/beamerthemeChalky'`. Ignore it. The theme finds its own fonts and images, so do not set `fontdir` or `assetdir` unless the user moved those files.

## Options

Syntax: `\usetheme[key=value, ...]{Chalky}`

| Key | Values | Default |
| :-- | :-- | :-- |
| `mode` | `blackboard` (dark), `whiteboard` (white background) | `blackboard` |
| `footline` | `none`, `number` | `none` |
| `texture` | `high`, `medium`, `low`, `none` | `medium` |
| `chalkrules` | `true`, `false` | `true` |
| `logo` | image path | empty |
| `logoheight` | length | `0.65cm` |
| `logoopacity` | 0 to 1 | `0.85` |
| `fontdir`, `assetdir` | folder path | automatic |

`mode=whiteboard` changes colors only. Beamer's class option `handout` merges the overlay steps of each frame into one page. When the user asks for a handout or a printable version, use both, in a separate file so the deck is not duplicated:

```latex
% !TEX program = lualatex
\PassOptionsToClass{handout}{beamer}
\PassOptionsToPackage{mode=whiteboard}{beamerthemeChalky}
\input{main.tex}
```

In a handout, `\only<1>{A}\only<2>{B}` prints both `A` and `B`. Exclude one with `\only<1|handout:0>{A}`.

## Colors

| Name | Use | Text and math | Bold text |
| :-- | :-- | :-- | :-- |
| `ChalkSky` | blue | `\cblue{}` | `\bblue{}` |
| `ChalkCoral` | red | `\cred{}` | `\bred{}` |
| `ChalkMint` | green | `\cgreen{}` | `\bgreen{}` |
| `ChalkGold` | yellow | `\cyellow{}` | `\byellow{}` |
| `ChalkWhite` | main text | `\cwhite{}` | `\bwhite{}` |
| `ChalkMuted` | captions, asides | `\cmuted{}` | none |
| `ChalkBG`, `ChalkSlate` | backgrounds | none | none |

## Commands

`[...]` is optional; defaults are shown.

| Command | Notes |
| :-- | :-- |
| `\chalkcircle[ChalkGold]{math}` | Argument is already in display math. Do not add `$`. For words use `\text{...}` |
| `\chalkboxinline[ChalkSky]{math}` | Same |
| `\chalkunderline[ChalkCoral]{math}` | Same |
| `\chalkstrike[ChalkCoral]{math}` | Same; crosses the formula out |
| `\chalkdivider[8cm][ChalkMint!80]` | Horizontal line. The second optional argument needs the first |
| `\jointwork{text}` | Preamble; bottom line of the title page |
| `\deptlogo[0.65cm]{file}` | Preamble; bottom-right logo, ignored if the file is missing |
| `\plotcard[0.95\linewidth]{file}` | Framed white card for images with a white background |
| `\videobadge{url}{label}` | Clickable badge |
| `\blackorwhite{A}{B}` | `A` in `mode=blackboard`, `B` in `mode=whiteboard` |
| `\chalktitlefont` | Font switch for the title font, which is all capitals |

## Boxes

- Standard: `block` (blue), `exampleblock` (green), `alertblock` (red), `theorem`, `proof`.
- `\begin{chalkbox}[ChalkGold]{Title} ... \end{chalkbox}`: the title is mandatory.
- `\begin{chalknote}[ChalkMint] ... \end{chalknote}`: no title.

## TikZ

| Style | Use |
| :-- | :-- |
| `chalk`, `chalk thick`, `chalk thin`, `chalk dashed` | Lines |
| `chalk arrow`, `chalk stealth` | Arrows |
| `chalk box` | Nodes. Set the outline with `draw=<color>` |
| `chalk fill` | 18% fill opacity. Use with `\fill` and a color |

Put the color **after** the style, because styles set white: `\draw[chalk arrow, ChalkCoral] (a) -- (b);`.

Point at part of an equation:

```latex
\[ u_t + \tikzmarknode{nl}{\cred{6uu_x}} + u_{xxx} = 0 \]
\begin{tikzpicture}[remember picture, overlay]
  \draw[chalk arrow, ChalkCoral] ($(nl.south)+(0,-2pt)$) -- ++(-0.5,-0.6)
    node[left, font=\scriptsize] {nonlinear term};
\end{tikzpicture}

\vspace{1.5em} % the overlay takes no space, so reserve some
```

Commutative diagrams, with `tikz-cd` loaded, in a `[fragile]` frame:

```latex
\begin{tikzcd}[chalk cd]
  A \arrow[r, "f", ChalkSky] & B
\end{tikzcd}
```

Plots, with `pgfplots` loaded. Use `\addplot+`, not `\addplot`, to get the chalk colors:

```latex
\begin{axis}[chalkplot, width=0.8\linewidth, height=6cm, xlabel={$x$}]
  \addplot+[domain=-3:3, samples=80] {exp(-x^2)};
\end{axis}
```

## Slide design

- The handwritten font is wide and the boxes have padding. Plan at most two or three blocks per frame, or two per column.
- Give each color one meaning and keep it for the whole talk.
- Keep frame titles short: they are set in capitals.
- Include figures with transparent backgrounds directly. Wrap figures with white backgrounds in `\plotcard`.
- `\pause`, `\only`, `\uncover` and `[<+->]` work. Strokes keep their shape between overlays; content removed with `\only` can slightly change the strokes that follow it, so prefer `\uncover`.

## Check your work

After compiling, search the `.log` file for:

- lines starting with `!`: errors.
- `Missing character`: a letter the font does not have was dropped.
- `Overfull \vbox`: the frame is too full. Split it instead of shrinking the text.

## Editing the theme itself

| File | Contents |
| :-- | :-- |
| `chalky/beamerthemeChalky.sty` | Options, colors, fonts, Beamer templates, boxes, helpers |
| `chalky/chalky-tikz.sty` | Chalk strokes, formula markup, `tikz-cd` and `pgfplots` styles. Works without Beamer |
| `chalky/chalky.lua` | Finds bundled files, title-font fallback, rough math rules |
| `tools/` | Regenerates the images and the math font |

Internal names start with `\chalky@` or `\l_chalky_`; do not use them in decks. After any change, compile `template.tex`, `showcase.tex` and `showcase-whiteboard.tex`. Keep each `OFL-*.txt` file with its font.
