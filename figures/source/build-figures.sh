#!/usr/bin/env bash
# Builds every figure of the report as a PDF of its own size, in
# figures/generated: the TikZ diagrams of figures/source/diagrams, and the
# plots that make_figures.py writes from the results to
# figures/source/plots. PNG previews are made where macOS PDFKit is
# available (swift), for the README; the report uses the PDFs.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
out=$(cd "$here/.." && pwd)/generated
mkdir -p "$out"
cd "$here"
python3 make_figures.py
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
export SOURCE_DATE_EPOCH=1797724800 FORCE_SOURCE_DATE=1
for source in diagrams/*.tex plots/*.tex; do
  name=$(basename "$source" .tex)
  pdflatex -interaction=nonstopmode -halt-on-error -output-directory "$build" \
    -jobname "$name" "\\def\\figurefile{${source%.tex}}\\input{figure-page}" > "$build/$name.out" ||
    { tail -30 "$build/$name.log"; exit 1; }
  if grep -q 'Overfull\|Missing character' "$build/$name.log"; then
    grep 'Overfull\|Missing character' "$build/$name.log" >&2
  fi
  cp "$build/$name.pdf" "$out/$name.pdf"
  echo "$name.pdf"
done
if command -v swift > /dev/null && [ "${PNG:-1}" = 1 ]; then
  swift "$here/pdf-to-png.swift" 200 "$out"/*.pdf
fi
