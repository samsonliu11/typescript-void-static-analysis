#!/usr/bin/env python3
"""Summarizes the differential results on real code and on the rule's own
tests (report Chapter 12).

Real-world corpora (sources, libs, packages): every occurrence of a `void`
type argument or default is matched by its receiving declaration and type
parameter index to experiments/datasets/realworld-classification.json, and
each variant's decision is scored against it. Ambiguous declarations are
counted apart; precision and recall are given without them, and as bounds
when they are all counted against the variant.

Tests corpus: the rule's own test snippets. Reports are compared between
variants on the units both could run.

Usage: summarize-realworld.py <results/raw/realworld> <indexed dir> <out dir>
  <indexed dir> holds indexed-<corpus>.json from occurrence-index.mts.
"""
import collections
import csv
import json
import os
import sys

raw, indexed, out = sys.argv[1:4]
here = os.path.dirname(os.path.abspath(__file__))
classes = json.load(open(os.path.join(here, "../datasets/realworld-classification.json")))["declarations"]
truth = {(c["declaredAt"], c["index"]): c for c in classes}

rows = []
variants = None
for corpus in ["sources", "libs", "packages"]:
    data = json.load(open(os.path.join(indexed, f"indexed-{corpus}.json")))
    variants = data["variants"]
    for unit in data["units"]:
        for o in unit["occurrences"]:
            c = truth.get((o.get("declaredAt"), o["index"]))
            if c is None:
                raise SystemExit(f"unclassified: {o.get('declaredAt')} index {o['index']} in {unit['name']}")
            rows.append({"corpus": corpus, "file": unit["name"], "line": o["line"], "column": o["column"], "kind": o["kind"],
                         "receiver": o["receiver"], "declaredAt": o.get("declaredAt"), "index": o["index"],
                         "expect": c["expect"], "rule": c["rule"], **{v: int(v in o["reportedBy"]) for v in variants}})

os.makedirs(os.path.join(out, "processed"), exist_ok=True)
os.makedirs(os.path.join(out, "summaries"), exist_ok=True)
with open(os.path.join(out, "processed", "realworld-occurrences.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

summary = {}
lines = ["# Real-world corpora: agreement with the per-declaration ground truth", "",
         f"{len(rows)} occurrences of `void` type arguments and defaults in {len({(r['corpus'], r['file']) for r in rows})} files; "
         f"{len(truth)} receiving declarations and type parameters; {sum(1 for c in classes if c['expect'] == 'ambiguous')} of them are ambiguous, "
         f"with {sum(1 for r in rows if r['expect'] == 'ambiguous')} occurrences between them, which are excluded from TP, FP, TN and FN.", "",
         "| Variant | TP | FP | TN | FN | Ambiguous reported / accepted | Precision | Recall | Recall bound |", "|---|---|---|---|---|---|---|---|---|"]
for v in variants:
    n = collections.Counter()
    for r in rows:
        if r["expect"] == "ambiguous":
            n["amb-rep" if r[v] else "amb-acc"] += 1
        elif r["expect"] == "report":
            n["TP" if r[v] else "FN"] += 1
        else:
            n["FP" if r[v] else "TN"] += 1
    tp, fp, tn, fn = n["TP"], n["FP"], n["TN"], n["FN"]
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    # Bounds: ambiguous accepted as false negatives, ambiguous reported as false positives.
    recall_low = tp / (tp + fn + n["amb-acc"]) if tp + fn + n["amb-acc"] else None
    summary[v] = dict(TP=tp, FP=fp, TN=tn, FN=fn, ambiguousReported=n["amb-rep"], ambiguousAccepted=n["amb-acc"], precision=precision, recall=recall, recallLowerBound=recall_low)
    f3 = lambda x: "n/a" if x is None else f"{x:.3f}"
    lines.append(f"| {v} | {tp} | {fp} | {tn} | {fn} | {n['amb-rep']} / {n['amb-acc']} | {f3(precision)} | {f3(recall)} | {f3(recall_low)} |")

lines += ["", "Per declaration (occurrences, and how many each variant reports):", "",
          "| Declaration | Index | Expect | Rule | Occurrences | " + " | ".join(variants) + " |", "|---|---|---|---|---|" + "---|" * len(variants)]
by_decl = collections.OrderedDict()
for r in rows:
    by_decl.setdefault((r["declaredAt"], r["index"]), []).append(r)
for (decl, idx), rs in by_decl.items():
    c = truth[(decl, idx)]
    lines.append(f"| {c['name']} (`{decl}`) | {idx} | {c['expect']} | {c['rule']} | {len(rs)} | " + " | ".join(str(sum(r[v] for r in rs)) for v in variants) + " |")

# Tests corpus: differences between variants, on units both ran.
tests = json.load(open(os.path.join(raw, "tests.json")))
def reports(unit, v):
    res = unit["results"][v]
    return None if isinstance(res, str) else set(res)
pairs = [("baseline", "v2.0.0"), ("baseline", "v1.0.0"), ("v1.0.0", "v1.1.0"), ("v1.1.0", "v1.2.0"), ("v1.2.0", "v1.3.0"), ("v1.3.0", "v2.0.0"),
         ("v2.0.0", "v2.0.0-restfix"), ("v2.0.0", "v2.0.0-ctorfix"), ("v2.0.0", "v2.0.0-usesitefix"), ("v2.0.0", "v2.0.0-allfixes")]
lines += ["", "# Tests corpus: reports added and removed between variants", "",
          f"{tests['lintedUnits']} units (test snippets with their options, typed and untyped). A unit counts for a pair if both variants could run it.", "",
          "| From | To | Units both ran | Units changed | Reports added | Reports removed |", "|---|---|---|---|---|---|"]
diffs = {}
for a, b in pairs:
    both = [(u, reports(u, a), reports(u, b)) for u in tests["units"] if reports(u, a) is not None and reports(u, b) is not None]
    changed = [(u, ra, rb) for u, ra, rb in both if ra != rb]
    added = sum(len(rb - ra) for _, ra, rb in changed)
    removed = sum(len(ra - rb) for _, ra, rb in changed)
    diffs[f"{a}->{b}"] = dict(units=len(both), changed=len(changed), added=added, removed=removed)
    lines.append(f"| {a} | {b} | {len(both)} | {len(changed)} | {added} | {removed} |")
failures = {v: collections.Counter(u["results"][v].split(":")[0] for u in tests["units"] if isinstance(u["results"][v], str)) for v in tests["variants"]}
lines += ["", "Units a variant could not run: " + "; ".join(f"{v}: {dict(c)}" for v, c in failures.items() if c)]
open(os.path.join(out, "summaries", "realworld.md"), "w").write("\n".join(lines) + "\n")
json.dump({"realworld": summary, "testsDifferences": diffs, "testsFailures": {v: dict(c) for v, c in failures.items()}}, open(os.path.join(out, "summaries", "realworld.json"), "w"), indent=1)
print("\n".join(lines))
