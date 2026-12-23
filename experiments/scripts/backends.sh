#!/usr/bin/env bash
# Experiment J (report Section 10.10): runs the rule's tests, and those of
# no-unnecessary-type-arguments (whose helpers the PR moved), at a variant's
# commit on each parser backend: classic (TypeScript 6 compiler API), tsgo
# (TypeScript 7 native preview) and tsrs (Rust port of TypeScript 7), and
# records the vitest results as JSON. The copy is made with `git archive` as
# in verify-correction.sh; nothing in the checkout is modified.
#
# Usage: TSESLINT_REPO=... VOID_WORK=... backends.sh <repetitions> <commit>...
set -uo pipefail
: "${TSESLINT_REPO:?}" "${VOID_WORK:?}"
here=$(cd "$(dirname "$0")" && pwd)
out=$(cd "$here/../.." && pwd)/results/raw/backends
bin=$TSESLINT_REPO/node_modules/.bin
repetitions=$1; shift
mkdir -p "$out"
{
  echo "node $(node --version)"
  echo "TypeScript 6 compiler API: $(cd "$TSESLINT_REPO/packages/eslint-plugin" && node -p 'require("typescript").version')"
  echo "tsgo: $("$bin/tsc" --version)"
  echo "tsrs: $("$(dirname "$(cd "$TSESLINT_REPO/packages/typescript-estree" && node -p 'require.resolve("tsrs/package.json")')")/bin/tsrs" --version 2>&1 | head -1)"
  echo "vitest: $("$bin/vitest" --version)"
} > "$out/versions.txt"
cat "$out/versions.txt"

# The copied tree resolves the other workspace packages (type-utils, utils,
# rule-tester, typescript-estree, parser) through the checkout's node_modules
# links to their built dist folders. Record which build that was, before and
# after the runs, together with the machine load.
provenance() {
  echo "== $1 $(date -u +%Y-%m-%dT%H:%M:%SZ) load: $(sysctl -n vm.loadavg)"
  echo "checkout HEAD $(git -C "$TSESLINT_REPO" rev-parse HEAD); modified tracked files: $(git -C "$TSESLINT_REPO" status --short --untracked-files=no | wc -l | tr -d ' ')"
  (cd "$TSESLINT_REPO/packages" && find type-utils/dist utils/dist rule-tester/dist typescript-estree/dist parser/dist -name '*.js' -type f | LC_ALL=C sort | xargs shasum -a 256 | shasum -a 256 | sed 's/ .*//; s/^/sha256 of the dist .js manifest: /')
}
provenance start >> "$out/provenance.txt"
trap 'provenance end >> "$out/provenance.txt"' EXIT

for commit in "$@"; do
  sha=$(git -C "$TSESLINT_REPO" rev-parse "$commit^{commit}")
  tree=$VOID_WORK/backends-${sha:0:12}
  rm -rf "$tree"; mkdir -p "$tree"
  git -C "$TSESLINT_REPO" archive "$sha" vitest.config.base.mts vitest.setup.base.mts vitest.config.mts typings packages/eslint-plugin ':(glob)*.json' ':(glob)packages/*/tsconfig*.json' | tar -x -C "$tree"
  ln -s "$TSESLINT_REPO/node_modules" "$tree/node_modules"
  ln -s "$TSESLINT_REPO/packages/eslint-plugin/node_modules" "$tree/packages/eslint-plugin/node_modules"
  for backend in classic tsgo tsrs; do
    for ((i = 1; i <= repetitions; i++)); do
      env=()
      [ "$backend" = classic ] || env=(TYPESCRIPT_ESLINT_EXPERIMENTAL_BACKEND=$backend TYPESCRIPT_ESLINT_PROJECT_SERVICE=true)
      file=$out/${commit//\//-}-$backend-$i.json
      (cd "$tree/packages/eslint-plugin" && env ${env[@]+"${env[@]}"} "$bin/vitest" run tests/rules/no-invalid-void-type.test.ts tests/rules/no-unnecessary-type-arguments.test.ts --testTimeout=60000 --reporter=json --outputFile="$file" > /dev/null 2>&1)
      code=$?
      # Absolute paths of the disposable tree are not kept.
      sed -i '' "s|$tree|<tree>|g" "$file"
      python3 - "$file" "$commit" "$sha" "$backend" "$i" "$code" <<'PY'
import json, sys
path, commit, sha, backend, i, code = sys.argv[1:]
d = json.load(open(path))
per_file = {f["name"].rsplit("/", 1)[-1]: round((f["endTime"] - f["startTime"]) / 1000, 2) for f in d["testResults"]}
print(f"{commit} ({sha[:9]}) {backend} #{i}: exit {code}, {d['numPassedTests']} passed, {d['numFailedTests']} failed, {d['numPendingTests'] + d.get('numTodoTests', 0)} skipped; seconds per file {per_file}")
PY
    done
  done
done
