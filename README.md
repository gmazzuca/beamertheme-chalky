# Chalky: a chalkboard theme for Beamer

Beamer slides that look like a blackboard lecture: handwritten text, chalk math, hand-drawn boxes, arrows, diagrams and plots.

![Four slides made with the Chalky theme](docs/preview-blackboard.png)

One option turns the blackboard into a whiteboard, for bright rooms or printing:

![The same slides in whiteboard mode](docs/preview-whiteboard.png)

See the full example: [docs/showcase.pdf](docs/showcase.pdf) (source: [showcase.tex](showcase.tex)).

- **Nothing else to download.** Fonts and images are included.
- **Standard Beamer.** Blocks, theorems, lists and overlays work as usual.
- **Compiles with LuaLaTeX only**, not pdfLaTeX or XeLaTeX.

## Try it

Download the repository (**Code → Download ZIP**), unzip it, and compile `template.tex`:

```bash
latexmk -lualatex template.tex
```

Without `latexmk`, run `lualatex template.tex` twice. Then edit `template.tex` into your talk.

## Use it in your own talk

Pick one of the two ways below. In both, your talk starts like this:

```latex
% !TEX program = lualatex
\documentclass[aspectratio=169]{beamer}
\usetheme{Chalky}
```

### Option 1: drag and drop

Copy **everything inside** the `chalky/` folder next to your `.tex` file:

```text
my-talk/
├── main.tex
├── beamerthemeChalky.sty
├── chalky-tikz.sty
├── chalky.lua
├── assets/
└── fonts/
```

The talk is then self-contained: you can send the folder to a coauthor or archive it.

If you prefer a tidier folder, copy `chalky/` itself and add this line before `\usetheme`:

```latex
\makeatletter\def\input@path{{chalky/}}\makeatother
```

LaTeX then warns that you "requested package `chalky/beamerthemeChalky`". The warning is harmless.

**Overleaf:** upload the ZIP as a new project, then set **Menu → Compiler → LuaLaTeX**.

### Option 2: install it once

After this, `\usetheme{Chalky}` works in every document on your computer.

**macOS and Linux (TeX Live, MacTeX):**

```bash
git clone https://github.com/gmazzuca/beamertheme-chalky.git \
  "$(kpsewhich -var-value TEXMFHOME)/tex/latex/beamertheme-chalky"
```

**Windows (TeX Live), in PowerShell:**

```powershell
git clone https://github.com/gmazzuca/beamertheme-chalky.git "$(kpsewhich -var-value TEXMFHOME)/tex/latex/beamertheme-chalky"
```

**Windows (MiKTeX):** clone or unzip the repository into `C:\texmf\tex\latex\beamertheme-chalky`. In MiKTeX Console, add `C:\texmf` under **Settings → Directories**, then choose **Tasks → Refresh file name database**.

To check the installation, run `kpsewhich beamerthemeChalky.sty`; it should print a path. To update, run `git pull` in that folder. To uninstall, delete it.

If a talk folder also contains its own copy of the theme, that copy is used.

## Options

For example, `\usetheme[footline=number, texture=low]{Chalky}`.

| Option | Values | Default | What it does |
| :-- | :-- | :-- | :-- |
| `mode` | `blackboard`, `whiteboard` | `blackboard` | `whiteboard` gives dark ink on a white background |
| `footline` | `none`, `number` | `none` | Shows slide numbers |
| `texture` | `high`, `medium`, `low`, `none` | `medium` | Strength of the chalk grain over the slide |
| `chalkrules` | `true`, `false` | `true` | Hand-drawn fraction bars and square roots |
| `logo` | file | none | Small logo in the bottom-right corner |
| `logoheight` | length | `0.65cm` | Logo height |
| `logoopacity` | `0` to `1` | `0.85` | Logo opacity |
| `fontdir`, `assetdir` | folder | automatic | Only if you move the fonts or images elsewhere |

### Handouts

`mode=whiteboard` changes only the colors, so a slide with three `\pause` steps is still three pages. Beamer's own `handout` option merges the steps into one page. For a handout to print, use both:

```latex
\documentclass[aspectratio=169, handout]{beamer}
\usetheme[mode=whiteboard]{Chalky}
```

To keep the talk and its handout together without editing `main.tex` each time, make a second file next to it and compile that one:

```latex
% !TEX program = lualatex
% main-handout.tex
\PassOptionsToClass{handout}{beamer}
\PassOptionsToPackage{mode=whiteboard}{beamerthemeChalky}
\input{main.tex}
```

If a slide swaps content with `\only<1>{A}\only<2>{B}`, the handout shows both. To leave one out, write `\only<1|handout:0>{A}`.

## Commands

### Colors

| | Blue | Red | Green | Yellow | White | Gray |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| Text and math | `\cblue{}` | `\cred{}` | `\cgreen{}` | `\cyellow{}` | `\cwhite{}` | `\cmuted{}` |
| Bold, text only | `\bblue{}` | `\bred{}` | `\bgreen{}` | `\byellow{}` | `\bwhite{}` | |
| Color name | `ChalkSky` | `ChalkCoral` | `ChalkMint` | `ChalkGold` | `ChalkWhite` | `ChalkMuted` |

### Marking up formulas

```latex
\chalkcircle{\frac{a}{b}}        % circle it
\chalkboxinline{E = mc^2}        % box it
\chalkunderline{x = 0}           % underline it
\chalkstrike{\varepsilon u}      % cross it out
\chalkcircle[ChalkSky]{x}        % each takes an optional color
```

### Boxes

`block`, `exampleblock`, `alertblock`, `theorem` and `proof` are drawn in chalk automatically. There are two more:

```latex
\begin{chalkbox}[ChalkGold]{A title}  ...  \end{chalkbox}
\begin{chalknote}[ChalkMint]          ...  \end{chalknote}
```

### Diagrams and plots

```latex
\draw[chalk arrow, ChalkCoral] (0,0) -- (2,1);       % TikZ
\node[chalk box, draw=ChalkSky] {Idea};
\begin{tikzcd}[chalk cd] ... \end{tikzcd}            % tikz-cd
\begin{axis}[chalkplot] \addplot+ {x^2}; \end{axis}  % pgfplots
```

The TikZ styles are `chalk`, `chalk thick`, `chalk thin`, `chalk dashed`, `chalk arrow`, `chalk stealth`, `chalk box` and `chalk fill`. Load `tikz-cd` and `pgfplots` yourself if you need them.

### Other helpers

| Command | What it does |
| :-- | :-- |
| `\jointwork{...}` | Extra line at the bottom of the title page |
| `\deptlogo[height]{file}` | Same as the `logo` option; ignored if the file is missing |
| `\plotcard[width]{file}` | Puts an image with a white background on a framed card |
| `\videobadge{url}{label}` | Clickable badge linking to a video or website |
| `\chalkdivider[width][color]` | Horizontal chalk line |
| `\blackorwhite{A}{B}` | `A` on the blackboard, `B` on the whiteboard, such as dark and light versions of a figure |

## Troubleshooting

| Problem | Solution |
| :-- | :-- |
| `LuaTeX is required to compile this document` | Set your editor to LuaLaTeX |
| `File 'beamerthemeChalky.sty' not found` | Copy the contents of `chalky/`, not just the folder, or add the `\input@path` line from Option 1 |
| `Cannot find 'chawp.otf'` | Copy the `fonts/` folder too |
| `Dimension too large` in a drawing | Remove `rounded corners`; it does not work with chalk strokes |
| `Single ampersand used with wrong catcode` | Write `\begin{frame}[fragile]` on frames containing `tikz-cd` |
| Greek or Cyrillic words are missing | The text font is Latin only. Greek in math, such as `$\alpha$`, works |
| The first compilation is slow | LuaLaTeX is indexing the fonts; later runs are faster |

The theme needs LaTeX from June 2022 or later. It has been tested with TeX Live 2025 on macOS.

## Using an AI assistant

[AI_README.md](AI_README.md) describes the theme for AI tools. Give it to your assistant along with your notes and ask for slides.

## License

The theme is under the [MIT License](LICENSE). The fonts are under the SIL Open Font License 1.1, with a copy next to each one:

- **CHAWP** (titles), by Tyler Finck: [github.com/awp/chawp](https://github.com/awp/chawp)
- **Patrick Hand** (text), by Patrick Wagesreiter: [Google Fonts](https://fonts.google.com/specimen/Patrick+Hand)
- **ChalkEulerMath** (math), a roughened version of [Euler Math](https://ctan.org/pkg/euler-math) by Khaled Hosny and Daniel Flipo, after Hermann Zapf's Euler

The scripts in `tools/` regenerate the math font and the images. You don't need them to use the theme.
