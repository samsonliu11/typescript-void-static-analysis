#!/usr/bin/env bash
# Builds each studied version of no-invalid-void-type into $VOID_WORK/variants.
#
# Every variant is read from the typescript-eslint checkout with `git archive`,
# so the checkout, its branches and its tags are never modified. Only
# packages/eslint-plugin/src is compiled; its dependencies (type-utils, utils,
# typescript, eslint) resolve to the checkout's installed node_modules.
#
# cbd1deb0a is the member limit as published on 2026-12-25. The recorded results call
# it fc90becff-member, the local commit a30589dd9 with the same source.
# The source of the other local experiments (fc90becff-shared, fc90becff-selective,
# fc90becff-member-selective and the rejected designs design-*) is not published.
# They and fc90becff-member are built only if VOID_UNPUBLISHED names a directory with
# their patches, and skipped with a message otherwise. fc90becff-limit-5000 is
# fc90becff with its limit raised, the reference for random classes.
#
# Usage: TSESLINT_REPO=<checkout> VOID_WORK=<scratch dir> build-variants.sh [name...]
set -euo pipefail
: "${TSESLINT_REPO:?set TSESLINT_REPO to a typescript-eslint checkout with the void-analysis tags; see REPRODUCIBILITY.md}"
: "${VOID_WORK:?set VOID_WORK to a scratch directory outside both repositories; see REPRODUCIBILITY.md}"
HERE=$(cd "$(dirname "$0")" && pwd)
PATCHES=$(cd "$HERE/../regression" && pwd)

# name  ref  expected commit  patches applied on top, comma-separated (or -);
# those marked "unpublished:" are not in this repository
VARIANTS='
baseline 05c212380516fd1d20a0cbbbee95b5ae09e256f3 05c212380516fd1d20a0cbbbee95b5ae09e256f3 -
v1.0.0 void-analysis-v1.0.0 6833de1cadeeb01c5723123a5e51220b8d9c52c6 -
v1.1.0 void-analysis-v1.1.0 182411da300ec9b815768eb6622559944c190dae -
v1.2.0 void-analysis-v1.2.0 68d76d56d15fd4e33b4b648e00bd79df7604b511 -
v1.3.0 void-analysis-v1.3.0 686695f3fc89cc9631b081a4ee900c1151e3e9a5 -
v2.0.0 void-analysis-v2.0.0 7e62194e0f5b3c62c510092b26286acbb96424b5 -
v2.0.0-counters void-analysis-v2.0.0 7e62194e0f5b3c62c510092b26286acbb96424b5 counters.patch
v2.0.0-restfix void-analysis-v2.0.0 7e62194e0f5b3c62c510092b26286acbb96424b5 tuple-rest/proposed-fix.patch
v2.0.0-ctorfix void-analysis-v2.0.0 7e62194e0f5b3c62c510092b26286acbb96424b5 constructor-type-parameters/proposed-fix.patch
v2.0.0-usesitefix void-analysis-v2.0.0 7e62194e0f5b3c62c510092b26286acbb96424b5 use-site-omission/proposed-fix.patch
v2.0.0-allfixes void-analysis-v2.0.0 7e62194e0f5b3c62c510092b26286acbb96424b5 all-corrections/proposed-fix.patch
83ae94a0b 83ae94a0b2eb8d5b4ece062a0e502606aa52e63f 83ae94a0b2eb8d5b4ece062a0e502606aa52e63f -
502bc0524 502bc05242d1c28b81391f14f55620294b7dbb06 502bc05242d1c28b81391f14f55620294b7dbb06 -
bd0fe74d3 bd0fe74d384b0e442db65960668aa57712aaf880 bd0fe74d384b0e442db65960668aa57712aaf880 -
bd0fe74d3-budget bd0fe74d384b0e442db65960668aa57712aaf880 bd0fe74d384b0e442db65960668aa57712aaf880 budget-counters.patch
fc90becff fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 -
cbd1deb0a cbd1deb0a0cbfb7cf6554addc5e115f41ebe612f cbd1deb0a0cbfb7cf6554addc5e115f41ebe612f -
fc90becff-shared fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 unpublished:shared-limit.patch
fc90becff-selective fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 unpublished:selective-limit.patch
fc90becff-limit-5000 fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 limit-5000.patch
fc90becff-member fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 unpublished:limit-per-member.patch
fc90becff-member-selective fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 unpublished:designs/member-selective.patch
design-stop-at-unknown fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 unpublished:designs/stop-at-unknown.patch
design-member-without-total fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 unpublished:designs/member-without-total.patch
design-field-members-only fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 unpublished:designs/field-members-only.patch
design-member-total-as-sum fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 unpublished:designs/member-total-as-sum.patch
design-member-total-1000 fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 unpublished:designs/member-total-1000.patch
design-skip-endless-fields fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 unpublished:designs/skip-endless-fields.patch
design-skip-endless-fields-with-total fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 unpublished:designs/skip-endless-fields-with-total.patch
design-shared-visits fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 unpublished:designs/shared-visits.patch
design-after-the-first fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 unpublished:designs/after-the-first.patch
design-by-printed-type fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8 unpublished:designs/by-printed-type.patch
'

wanted=("$@")
build() {
  local name=$1 ref=$2 expected=$3 patch=$4
  local actual patches=$PATCHES
  if [ "${patch#unpublished:}" != "$patch" ]; then
    patch=${patch#unpublished:}
    patches=${VOID_UNPUBLISHED:-}
    if [ -z "$patches" ] || [ ! -f "$patches/$patch" ]; then
      echo "skipped $name: the patch of this local experiment ($patch) is not published; its recorded results are in results/raw/subsequent-revisions or results/raw/many-members" >&2
      return 0
    fi
  fi
  actual=$(git -C "$TSESLINT_REPO" rev-parse --verify "$ref^{commit}")
  if [ "$actual" != "$expected" ]; then
    echo "error: $ref is $actual, expected $expected" >&2
    exit 1
  fi
  local dir=$VOID_WORK/variants/$name
  rm -rf "$dir"
  mkdir -p "$dir"
  git -C "$TSESLINT_REPO" archive "$expected" packages/eslint-plugin/src packages/eslint-plugin/package.json |
    tar -x -C "$dir"
  if [ "$patch" != - ]; then
    local one
    for one in ${patch//,/ }; do
      patch -s -p1 -d "$dir" < "$patches/$one"
    done
  fi
  ln -s "$TSESLINT_REPO/packages/eslint-plugin/node_modules" "$dir/packages/eslint-plugin/node_modules"
  node "$HERE/transpile.cjs" "$dir/packages/eslint-plugin/src" "$dir/packages/eslint-plugin/dist"
  printf '%s %s %s\n' "$expected" "$ref" "$patch" > "$dir/VARIANT"
  [ "$patch" = - ] && patch= || patch=" with $patch"
  echo "built $name from $ref ($expected)$patch"
}

while read -r name ref expected patch; do
  [ -n "$name" ] || continue
  if [ ${#wanted[@]} -gt 0 ]; then
    case " ${wanted[*]} " in *" $name "*) ;; *) continue ;; esac
  fi
  build "$name" "$ref" "$expected" "$patch"
done <<< "$VARIANTS"
