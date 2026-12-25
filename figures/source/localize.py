#!/usr/bin/env python3
"""Prints the TikZ source of a figure with its text in another language.

The translations are in report/translations/<language>.json, section "figures",
by figure name: a key is the whole text of a brace group or of a table cell,
with runs of white space as one space. A key that the figure does not contain
is an error, so the translations follow changes of the figures.

Usage: localize.py <language> <figure.tex>
"""
import json
import pathlib
import re
import sys

language, source = sys.argv[1], pathlib.Path(sys.argv[2])
root = pathlib.Path(__file__).resolve().parents[2]
words = json.loads((root / f'report/translations/{language}.json').read_text())['figures'].get(source.stem, {})
used = set()


def lookup(text):
    key = re.sub(r'\s+', ' ', text).strip()
    if key in words:
        used.add(key)
        return words[key]
    return None


def group_end(text, start):
    """The index after the brace that closes the one at start."""
    depth, i = 0, start
    while True:
        if text[i] == '\\':
            i += 2
            continue
        depth += {'{': 1, '}': -1}.get(text[i], 0)
        i += 1
        if depth == 0:
            return i


def cells(line):
    """Translates the cells of a table row."""
    row = re.fullmatch(r'(.*?)(\\\\)?', line, re.S)
    parts = [(lookup(c) and f' {lookup(c)} ') or c for c in row.group(1).split('&')]
    return '&'.join(parts) + (row.group(2) or '')


def groups(text):
    out, i = '', 0
    while i < len(text):
        if text[i] == '\\':
            out += text[i:i + 2]
            i += 2
        elif text[i] == '{':
            end = group_end(text, i)
            inner = text[i + 1:end - 1]
            out += '{' + (lookup(inner) or groups(inner)) + '}'
            i = end
        else:
            out += text[i]
            i += 1
    return out


text = source.read_text()
text = re.sub(r'\\begin\{tabular\}.*?\\end\{tabular\}',
              lambda m: '\n'.join(map(cells, m.group().split('\n'))), text, flags=re.S)
text = groups(text)
# TikZ's align=left stretches the spaces of short lines, which shows in Chinese.
text = text.replace('align=left', 'align=flush left')
if set(words) - used:
    sys.exit(f'{source.name}: not in the figure: {sorted(set(words) - used)}')
print(text, end='')
