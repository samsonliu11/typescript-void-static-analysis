# Building the report

The finished files are in [report](report), one PDF and one Markdown file per
language: `technical-report` (English), `technical-report.zh-CN` (Simplified
Chinese) and `technical-report.zh-TW` (Traditional Chinese). Building them again
needs no typescript-eslint checkout: all inputs are in this repository.

## Requirements

- TeX Live 2026 with pdfTeX, BibTeX (`bibtex8`) and `latexmk`. Other recent
  versions should work, but the PDF will then not be identical.
- Python 3.12 or later (3.12.9 was used), standard library only.
- For the PNG previews of the figures: macOS with `swift`. Set `PNG=0` to skip
  them; the PDF editions use the vector figures, the Markdown editions the PNG files.

The build loads these packages in addition to `scheme-basic` (derived from
latexmk's file list and the TeX Live database):

```bash
tlmgr install latexmk bibtex8 acronym biblatex biblatex-ieee bigfoot booktabs caption enumitem import inconsolata lastpage lipsum listings logreq microtype nag nowidow pgf ragged2e sectsty siunitx tabu translations upquote varwidth xcolor xkeyval xstring xurl yafoot
```

### Chinese editions

They are built with XeLaTeX and need these packages in addition:

```bash
tlmgr install xetex xecjk ctex fontspec l3packages
```

The fonts are Noto Serif CJK and Noto Sans CJK (SIL Open Font License 1.1) in
their subsets for Simplified and Traditional Chinese. TeX has to find them by
file name. This installs the eight files, about 68 MB, from the
[official repository](https://github.com/notofonts/noto-cjk):

```bash
fonts=$(kpsewhich -var-value TEXMFLOCAL)/fonts/opentype/notocjk
mkdir -p "$fonts"
for family in Serif Sans; do for region in SC TC; do for weight in Regular Bold; do
  curl -L -o "$fonts/Noto$family$region-$weight.otf" "https://github.com/notofonts/noto-cjk/raw/main/$family/SubsetOTF/$region/Noto$family$region-$weight.otf"
done; done; done
mktexlsr
```

## Steps

Run from the root of the repository. Each script builds all languages, or those
given as arguments (`en`, `zh-CN`, `zh-TW`):

```bash
figures/source/build-figures.sh
```

```bash
python3 scripts/make-report-tables.py
```

```bash
report/build.sh
```

The first two steps write the figures and appendix tables from `results/` and
`evidence/`; skip them if the results have not changed. The last one runs
`latexmk`, copies the PDF files to `report/` and writes the Markdown editions,
which take their numbering from the LaTeX build. The source excerpts of
Appendix A are already in `report/latex/generated`;
`scripts/extract-excerpts.py` extracts them again from a typescript-eslint
checkout (set `TSESLINT_REPO`).

## Sources of the languages

| Part | English | Chinese |
| --- | --- | --- |
| Title page and settings | `report/latex/technicalReport.tex` | `technicalReport.zh-CN.tex`, `technicalReport.zh-TW.tex` |
| Text | `report/latex/sections` | `report/latex/zh-CN/sections`, `report/latex/zh-TW/sections` |
| Generated tables | `report/latex/generated` | `report/latex/zh-CN/generated`, `report/latex/zh-TW/generated` |
| Words of the tables and figures | in the generators | `report/translations/zh-CN.json`, `zh-TW.json` |
| Code excerpts, bibliography, layout | shared by all editions | shared by all editions |

A change of the English text has to be made in the two translations as well;
`scripts/check-repository.py` compares the labels, references, citations, code
and table values of the three editions, but not the wording.

## Reproducible output

`latexmkrc` and `build-figures.sh` set `SOURCE_DATE_EPOCH`, so two builds with
the same TeX installation give the same report; for release 1.0.0 this was
checked with a build from scratch in another directory. The PDF files of the
figures contain an identifier (`/ID`) that depends on the directory; everything
else in them is the same.

## Checking the repository

```bash
python3 scripts/check-repository.py
```

This compares the numbers in the text with the result files, the history with
the saved evidence, and looks for broken links, private data and wrong
checksums.
