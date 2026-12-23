#!/usr/bin/env bash
# Verifies a proposed correction in a disposable copy of packages/eslint-plugin
# at void-analysis-v2.0.0. Nothing in the typescript-eslint checkout is
# modified: the copy is made with `git archive` and borrows the checkout's
# installed node_modules.
#
# <dir> holds proposed-fix.patch (source) and tests.json (new tests, turned
# into a RuleTester block by make-test-block.py). Steps:
#   1. the unmodified tests pass;
#   2. with only the new tests, the new invalid cases fail;
#   3-5. with the correction, every test passes on classic, tsgo and tsrs;
#   6. the source and the rule's tests typecheck with TypeScript 6 and 7;
#   7. the changed files are formatted.
# The test diff is written to <dir>/proposed-tests.patch.
#
# Usage: TSESLINT_REPO=<checkout> VOID_WORK=<scratch dir> verify-correction.sh <dir>
set -uo pipefail
: "${TSESLINT_REPO:?set TSESLINT_REPO; see REPRODUCIBILITY.md}"
: "${VOID_WORK:?set VOID_WORK; see REPRODUCIBILITY.md}"
HERE=$(cd "$(dirname "$0")" && pwd)
DIR=$(cd "$1" && pwd)
NAME=$(basename "$DIR")
TAG=void-analysis-v2.0.0
EXPECTED=7e62194e0f5b3c62c510092b26286acbb96424b5
TREE=$VOID_WORK/verify-$NAME
BIN=$TSESLINT_REPO/node_modules/.bin
TEST_FILE=tests/rules/no-invalid-void-type.test.ts
TESTS="$TEST_FILE tests/rules/no-unnecessary-type-arguments.test.ts"

[ "$(git -C "$TSESLINT_REPO" rev-parse "$TAG^{commit}")" = "$EXPECTED" ] || { echo "error: $TAG is not $EXPECTED" >&2; exit 1; }
rm -rf "$TREE"
mkdir -p "$TREE"
git -C "$TSESLINT_REPO" archive "$EXPECTED" vitest.config.base.mts vitest.setup.base.mts vitest.config.mts typings packages/eslint-plugin ':(glob)*.json' ':(glob)packages/*/tsconfig*.json' | tar -x -C "$TREE"
ln -s "$TSESLINT_REPO/node_modules" "$TREE/node_modules"
ln -s "$TSESLINT_REPO/packages/eslint-plugin/node_modules" "$TREE/packages/eslint-plugin/node_modules"
cd "$TREE/packages/eslint-plugin"

step() {
  local label=$1; shift
  local output code
  output=$("$@" 2>&1); code=$?
  echo "== $label: exit $code"
  printf '%s\n' "$output" | grep -E 'Test Files|Tests |error TS|code style|FAIL |Version' | head -20 | sed "s|$TREE|<tree>|g"
}

echo "correction: $NAME"
echo "TypeScript 6: $("$BIN/tsc6" --version); TypeScript 7: $("$BIN/tsc" --version)"
# shellcheck disable=SC2086
step "1. unmodified v2.0.0 tests" "$BIN/vitest" run $TESTS --testTimeout=60000
cp "$TEST_FILE" "$VOID_WORK/$NAME.test.orig.ts"
python3 "$HERE/make-test-block.py" "$DIR/tests.json" "$TEST_FILE"
diff -u "$VOID_WORK/$NAME.test.orig.ts" "$TEST_FILE" |
  sed -e "1s|.*|--- a/packages/eslint-plugin/$TEST_FILE|" -e "2s|.*|+++ b/packages/eslint-plugin/$TEST_FILE|" > "$DIR/proposed-tests.patch"
# shellcheck disable=SC2086
step "2. new tests without the correction (the new invalid cases should fail)" "$BIN/vitest" run $TESTS --testTimeout=60000
patch -s -p1 -d "$TREE" < "$DIR/proposed-fix.patch"
# shellcheck disable=SC2086
step "3. with the correction, classic" "$BIN/vitest" run $TESTS --testTimeout=60000
# shellcheck disable=SC2086
step "4. with the correction, tsgo" env TYPESCRIPT_ESLINT_EXPERIMENTAL_BACKEND=tsgo TYPESCRIPT_ESLINT_PROJECT_SERVICE=true "$BIN/vitest" run $TESTS --testTimeout=60000
# shellcheck disable=SC2086
step "5. with the correction, tsrs" env TYPESCRIPT_ESLINT_EXPERIMENTAL_BACKEND=tsrs TYPESCRIPT_ESLINT_PROJECT_SERVICE=true "$BIN/vitest" run $TESTS --testTimeout=60000
# The spec config resolves src through the build project's declaration output,
# which the copy doesn't have, so src and the rule's test file are checked
# together with the spec options and no project references.
cat > tsconfig.verify.json <<'JSON'
{
  "extends": "./tsconfig.spec.json",
  "compilerOptions": { "composite": false, "noEmit": true },
  "references": [],
  "include": ["src", "typings", "tests/rules/no-invalid-void-type.test.ts"]
}
JSON
step "6a. typecheck with TypeScript 6 (src and the rule's tests)" "$BIN/tsc6" -p tsconfig.verify.json
step "6b. typecheck with TypeScript 7 (src and the rule's tests)" "$BIN/tsc" -p tsconfig.verify.json
# shellcheck disable=SC2046
step "7. prettier" "$BIN/prettier" --check "$TEST_FILE" $(sed -n 's|^+++ b/packages/eslint-plugin/||p' "$DIR/proposed-fix.patch")
