#!/usr/bin/env python3
"""Copies the source excerpts of Appendix A from fixed commits.

Each excerpt is a line range of a file of the typescript-eslint repository,
read with `git show` at a commit, so nothing in the checkout is modified. The
first and last lines are checked, so that a wrong range fails.

Usage: TSESLINT_REPO=<checkout> extract-excerpts.py
Writes report/latex/generated/excerpt-*.ts.
"""
import os
import pathlib
import subprocess

repo = os.environ['TSESLINT_REPO']
out = pathlib.Path(__file__).resolve().parents[1] / 'report/latex/generated'
FINAL = '7e62194e0f5b3c62c510092b26286acbb96424b5'
POST = 'bd0fe74d384b0e442db65960668aa57712aaf880'
HEAD = 'fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8'
UTILS = 'packages/eslint-plugin/src/rules/no-invalid-void-type-utils/'
EXCERPTS = [
    # name, file, first line, last line, start of the first and last line, commit
    ('caches', UTILS + 'createTypeArgumentChecker.ts', 41, 75, 'interface ProgramCaches', '}'),
    ('search', UTILS + 'createTypeArgumentChecker.ts', 115, 171, '  /**', '  }'),
    ('signature', UTILS + 'getTypeParameterUses.ts', 278, 308, '  function visitSignature', '  }'),
    ('visit-type', UTILS + 'getTypeParameterUses.ts', 326, 350, '  function visitType', '    }'),
    ('optional-parameter', UTILS + 'getTypeParameterUses.ts', 492, 521, '/**', '}'),
    ('queue', UTILS + 'getTypeParameterUses.ts', 335, 371, '  /**', '  }', POST),
    ('budget', UTILS + 'getTypeParameterUses.ts', 449, 466, '    // Instantiating', '    types.add(type);', POST),
    ('fields', UTILS + 'getTypeParameterUses.ts', 208, 222, '      // A field', '      return false;', HEAD),
]
for name, file, first, last, start, end, *commit in EXCERPTS:
    text = subprocess.run(['git', '-C', repo, 'show', f'{(commit or [FINAL])[0]}:{file}'], check=True, capture_output=True, text=True).stdout
    lines = text.split('\n')[first - 1:last]
    if not (lines[0].startswith(start) and lines[-1] == end):
        raise SystemExit(f'{name}: {file}:{first}-{last} starts with {lines[0]!r} and ends with {lines[-1]!r}')
    indent = min(len(l) - len(l.lstrip()) for l in lines if l.strip())
    (out / f'excerpt-{name}.ts').write_text('\n'.join(l[indent:] for l in lines) + '\n')
    print(f'{name}: {file}:{first}-{last}')
