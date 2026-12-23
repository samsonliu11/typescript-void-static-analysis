#!/usr/bin/env python3
"""Appends a RuleTester block for a proposed correction to a test file.

Usage: make-test-block.py <spec.json> <test file>
The spec has a title, valid snippets, and invalid snippets, each with the line
(1-based within the snippet) whose single `<void>` (or other "marker") must be reported with
invalidVoidForTypeParameter. Columns are computed from the snippet, so they
are not typed by hand.
"""
import json
import sys

spec = json.load(open(sys.argv[1]))
out = ["", f"ruleTester.run('{spec['title']}', rule, {{", "  valid: ["]
for snippet in spec["valid"]:
    out += ["    `", snippet, "    `,"]
out += ["  ],", "  invalid: ["]
for case in spec["invalid"]:
    snippet, line = case["code"], case["line"]
    marker = case.get("marker", "<void>")
    text = snippet.split("\n")[line - 1]
    if text.count(marker) != 1:
        sys.exit(f"line {line} of an invalid snippet must contain one {marker}: {text}")
    column = text.index(marker) + marker.index("void") + 1
    out += [
        "    {",
        "      code: `",
        snippet,
        "      `,",
        "      errors: [",
        "        {",
        f"          column: {column},",
        f"          endColumn: {column + 4},",
        f"          endLine: {line + 1},",
        f"          line: {line + 1},",
        "          messageId: 'invalidVoidForTypeParameter',",
        "        },",
        "      ],",
        "    },",
    ]
out += ["  ],", "});", ""]
with open(sys.argv[2], "a") as f:
    f.write("\n".join(out))
