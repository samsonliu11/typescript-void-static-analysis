#!/usr/bin/env bash
# Type-checks experiments/datasets/void-omission/probe.ts with the three
# compilers the rule supports: TypeScript 6 (tsc6), TypeScript 7 (tsc, the
# native port used by the tsgo backend) and tsrs. Each must report errors on
# exactly the lines the probe marks "error".
# Usage: TSESLINT_REPO=<checkout> void-omission.sh
set -uo pipefail
: "${TSESLINT_REPO:?set TSESLINT_REPO; see REPRODUCIBILITY.md}"
DATA=$(cd "$(dirname "$0")/../datasets/void-omission" && pwd)
BIN=$TSESLINT_REPO/node_modules/.bin
TSRS=$(cd "$TSESLINT_REPO" && node -e "const r=require('module').createRequire(process.cwd()+'/packages/typescript-estree/package.json'); console.log(require('path').dirname(r.resolve('tsrs/package.json')))")/bin/tsrs
expected=$(grep -n '// error' "$DATA/probe.ts" | cut -d: -f1 | tr '\n' ' ')
echo "lines marked error: $expected"
status=0
for compiler in "$BIN/tsc6" "$BIN/tsc" "$TSRS"; do
  echo "== $(basename "$compiler"): $("$compiler" --version 2>&1 | head -1)"
  output=$(cd "$DATA" && "$compiler" -p tsconfig.json 2>&1)
  printf '%s\n' "$output"
  actual=$(printf '%s\n' "$output" | sed -n 's/^probe\.ts(\([0-9]*\),.*/\1/p' | tr '\n' ' ')
  if [ "$actual" = "$expected" ]; then echo "matches the marked lines"; else echo "MISMATCH: errors on lines $actual"; status=1; fi
done
exit $status
