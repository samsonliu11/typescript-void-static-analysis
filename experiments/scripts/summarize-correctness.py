#!/usr/bin/env python3
"""Summarizes results/raw/correctness/cases.json into per-variant confusion
matrices against the reference semantics R (report Section 5.2).

The positive class is "reported". Ambiguous cases, and runs a variant cannot
perform (an option its schema rejects, or no type information for a variant
that requires it), are counted separately and excluded from the matrices.
The suite is curated, not sampled, so the rates describe agreement on these
cases only.

Usage: summarize-correctness.py <cases.json> <out.csv> <out.md>
"""
import csv
import json
import sys

data = json.load(open(sys.argv[1]))
results = data["results"]
variants = list(results[0]["results"].keys())


def outcome(expected, got):
    if isinstance(got, str):
        return got
    reported = len(got) > 0
    if expected == "ambiguous":
        return "ambiguous-reported" if reported else "ambiguous-allowed"
    if expected > 0:
        return "TP" if reported else "FN"
    return "FP" if reported else "TN"


rows = []
for case in results:
    for variant in variants:
        typed = case["results"][variant]["typed"]
        untyped = case["results"][variant]["untyped"]
        expected_untyped = 0 if case["mode"] == "type-argument" and case["expect"] != "ambiguous" else case["expect"]
        rows.append({
            "id": case["id"],
            "category": case["category"],
            "variant": variant,
            "expect": case["expect"],
            "typed": outcome(case["expect"], typed),
            "untyped": outcome(expected_untyped, untyped),
        })

with open(sys.argv[2], "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)

lines = [
    "# Correctness suite: agreement with the reference semantics R",
    "",
    f"{len(results)} cases; {sum(1 for c in results if c['expect'] == 'ambiguous')} ambiguous.",
    "TP/FN: R requires a report; FP/TN: R requires none. Precision = TP/(TP+FP), recall = TP/(TP+FN), on this curated suite only.",
    "",
    "| Variant | Mode | TP | FP | TN | FN | Not run | Precision | Recall | FN cases | FP cases |",
    "|---|---|---|---|---|---|---|---|---|---|---|",
]
summary = {}
for variant in variants:
    for mode in ["typed", "untyped"]:
        mine = [r for r in rows if r["variant"] == variant]
        count = lambda k: sum(1 for r in mine if r[mode] == k)
        tp, fp, tn, fn = (count(k) for k in ["TP", "FP", "TN", "FN"])
        not_run = sum(1 for r in mine if r[mode] in ("config-error", "requires-type-information"))
        precision = f"{tp / (tp + fp):.3f}" if tp + fp else "n/a"
        recall = f"{tp / (tp + fn):.3f}" if tp + fn else "n/a"
        fn_ids = " ".join(r["id"] for r in mine if r[mode] == "FN")
        fp_ids = " ".join(r["id"] for r in mine if r[mode] == "FP")
        summary[f"{variant} {mode}"] = dict(TP=tp, FP=fp, TN=tn, FN=fn, notRun=not_run, precision=precision, recall=recall, fn=fn_ids, fp=fp_ids)
        lines.append(f"| {variant} | {mode} | {tp} | {fp} | {tn} | {fn} | {not_run} | {precision} | {recall} | {fn_ids} | {fp_ids} |")
lines += ["", "Ambiguous cases (reported by which variants, typed):", ""]
for case in results:
    if case["expect"] == "ambiguous":
        reported = [v for v in variants if not isinstance(case["results"][v]["typed"], str) and case["results"][v]["typed"]]
        lines.append(f"- {case['id']} {case['title']}: reported by {', '.join(reported) or 'none'}. {case.get('note', '')}")
open(sys.argv[3], "w").write("\n".join(lines) + "\n")
json.dump(summary, open(sys.argv[3].replace(".md", ".json"), "w"), indent=1)
print("\n".join(lines))
