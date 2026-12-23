# Building the report

The finished files are [report/technical-report.pdf](report/technical-report.pdf)
and [report/technical-report.md](report/technical-report.md). Building them
again needs no typescript-eslint checkout: all inputs are in this repository.

## Requirements

- TeX Live 2026 with pdfTeX, BibTeX (`bibtex8`) and `latexmk`. Other recent
  versions should work, but the PDF will then not be identical.
- Python 3 (3.12.9 was used), standard library only.
- For the PNG previews of the figures: macOS with `swift`. Set `PNG=0` to skip
  them; the PDF uses the vector figures, the Markdown edition the PNG files.

The build loads these packages in addition to `scheme-basic` (derived from
latexmk's file list and the TeX Live database):

```bash
tlmgr install latexmk bibtex8 acronym biblatex biblatex-ieee bigfoot booktabs caption enumitem import inconsolata lastpage lipsum listings logreq microtype nag nowidow pgf ragged2e sectsty siunitx tabu translations upquote varwidth xcolor xkeyval xstring xurl yafoot
```

## Steps

Run from the root of the repository:

```bash
figures/source/build-figures.sh
```

```bash
python3 scripts/make-report-tables.py
```

```bash
(cd report/latex && latexmk)
```

```bash
cp report/latex/build/technicalReport.pdf report/technical-report.pdf
```

```bash
python3 scripts/latex-to-markdown.py
```

The first two steps write the figures and appendix tables from `results/` and
`evidence/`; skip them if the results have not changed. The Markdown edition
takes its numbering from the LaTeX build, so it comes last. The source excerpts
of Appendix D are already in `report/latex/generated`;
`scripts/extract-excerpts.py` extracts them again from a typescript-eslint
checkout (set `TSESLINT_REPO`).

## Reproducible output

`latexmkrc` and `build-figures.sh` set `SOURCE_DATE_EPOCH`, so two builds with
the same TeX installation give the same report; this was checked with a build
from scratch in another directory. The PDF files of the figures contain an
identifier (`/ID`) that depends on the directory; everything else in them is the same. On the machine used, the figures take about
40 seconds and `latexmk` about two minutes of processor time.

## Checking the repository

```bash
python3 scripts/check-repository.py
```

This compares the numbers in the text with the result files, the history with
the saved evidence, and looks for broken links, private data and wrong
checksums.
