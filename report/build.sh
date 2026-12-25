#!/usr/bin/env bash
# Builds the PDF and Markdown editions of the report from report/latex.
# Needs TeX Live and Python 3; the Chinese editions also need XeTeX and the
# Noto CJK fonts (see BUILD.md). The figures and tables have to exist.
#
# Usage: report/build.sh [en] [zh-CN] [zh-TW]     (all without arguments)
set -euo pipefail
report=$(cd "$(dirname "$0")" && pwd)

build_edition() {
  local suffix engine=
  case $1 in
    en) suffix= ;;
    zh-CN | zh-TW) suffix=.$1 engine=-xelatex ;;
    *) echo "unknown language $1" >&2; return 1 ;;
  esac
  mkdir -p "$report/latex/build"
  (cd "$report/latex" && latexmk $engine "technicalReport$suffix.tex") > "$report/latex/build/latexmk$suffix.out" 2>&1 ||
    { tail -40 "$report/latex/build/latexmk$suffix.out"; return 1; }
  cp "$report/latex/build/technicalReport$suffix.pdf" "$report/technical-report$suffix.pdf"
  python3 "$report/../scripts/latex-to-markdown.py" "$1"
}

# One process per edition.
if [ $# = 0 ]; then set -- en zh-CN zh-TW; fi
jobs=()
for language in "$@"; do
  build_edition "$language" &
  jobs+=($!)
done
for job in "${jobs[@]}"; do wait "$job"; done
