#!/usr/bin/env bash
# Builds every figure of the report as a PDF of its own size, in
# figures/generated: the TikZ diagrams of figures/source/diagrams, and the
# plots that make_figures.py writes from the results to
# figures/source/plots. The figures of the Chinese editions, in
# figures/generated/zh-CN and zh-TW, have the same sources, with the text
# replaced by localize.py. PNG previews are made where macOS PDFKit is
# available (swift), for the Markdown editions; the PDFs use the vector figures.
#
# Usage: build-figures.sh [en] [zh-CN] [zh-TW]     (all without arguments)
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
generated=$(cd "$here/.." && pwd)/generated
cd "$here"
python3 make_figures.py
export SOURCE_DATE_EPOCH=1797724800 FORCE_SOURCE_DATE=1

build_language() {
  local language=$1 out=$generated engine=pdflatex region='' build source name
  case $language in
    en) ;;
    zh-CN) out=$generated/zh-CN engine=xelatex region='\def\cjkRegion{SC}' ;;
    zh-TW) out=$generated/zh-TW engine=xelatex region='\def\cjkRegion{TC}' ;;
    *) echo "unknown language $language" >&2; return 1 ;;
  esac
  mkdir -p "$out"
  build=$(mktemp -d)
  for source in diagrams/*.tex plots/*.tex; do
    name=$(basename "$source" .tex)
    if [ "$language" = en ]; then
      cp "$source" "$build/$name-figure.tex"
    else
      python3 localize.py "$language" "$source" > "$build/$name-figure.tex"
    fi
    $engine -interaction=nonstopmode -halt-on-error -output-directory "$build" \
      -jobname "$name" "$region\\def\\figurefile{$build/$name-figure}\\input{figure-page}" > "$build/$name.out" ||
      { tail -30 "$build/$name.log"; return 1; }
    if grep -q 'Overfull\|Missing character' "$build/$name.log"; then
      grep 'Overfull\|Missing character' "$build/$name.log" >&2
    fi
    cp "$build/$name.pdf" "$out/$name.pdf"
    echo "$language $name.pdf"
  done
  rm -rf "$build"
  if command -v swift > /dev/null && [ "${PNG:-1}" = 1 ]; then
    swift "$here/pdf-to-png.swift" 200 "$out"/*.pdf
  fi
}

# One process per language.
if [ $# = 0 ]; then set -- en zh-CN zh-TW; fi
jobs=()
for language in "$@"; do
  build_language "$language" &
  jobs+=($!)
done
for job in "${jobs[@]}"; do wait "$job"; done
