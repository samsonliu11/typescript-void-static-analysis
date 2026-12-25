#!/usr/bin/env python3
"""Writes report/technical-report[.<language>].md from the LaTeX sources.

The Markdown edition has the text, tables, listings and figures of the PDF.
Section, table, figure and listing numbers come from the .aux file of the last
latexmk run, so the PDF has to be built first. Only the LaTeX that the report
uses is supported; an unknown command stops the conversion.

Usage: latex-to-markdown.py [en|zh-CN|zh-TW]      (default: en)
"""
import pathlib
import re
import sys

root = pathlib.Path(__file__).resolve().parents[1]
latex = root / 'report/latex'
language = sys.argv[1] if len(sys.argv) > 1 else 'en'
suffix = '' if language == 'en' else f'.{language}'
directory = latex if language == 'en' else latex / language  # sections and generated tables
images = '../figures/generated' + ('' if language == 'en' else f'/{language}')
aux = (latex / f'build/technicalReport{suffix}.aux').read_text()
bbl = (latex / f'build/technicalReport{suffix}.bbl').read_text()
toc_file = (latex / f'build/technicalReport{suffix}.toc').read_text()
setup = (latex / 'reportSetup.tex').read_text()

KINDS = {'section': 'Section', 'subsection': 'Section', 'subsubsection': 'Section', 'appendix': 'Appendix', 'figure': 'Figure', 'table': 'Table',
         'lstlisting': 'Listing', 'equation': 'Equation', 'definition': 'Definition'}
# The words that the converter adds, by language.
WORDING = {
    'en': {'ref': {k: k + ' {}' for k in ('Section', 'Appendix', 'Figure', 'Table', 'Listing', 'Equation', 'Definition')},
           'title': '**{} {}.** ', 'definition': '**Definition {} ({}).** ', 'item': ['Item', 'Value'], 'version': ['Version', 'Date', 'Comments'],
           'colon': ': ', 'contents': 'Contents', 'references': 'References', 'accessed': 'accessed',
           'line': 'Report {id}, version {version}, {date}. PDF edition: [{pdf}]({pdf}).'},
    'zh-CN': {'ref': {'Section': '第 {} 节', 'Appendix': '附录 {}', 'Figure': '图 {}', 'Table': '表 {}', 'Listing': '代码 {}', 'Equation': '式 ({})', 'Definition': '定义 {}'},
              'title': '**{} {}** ', 'definition': '<strong>定义 {}（{}）。</strong>', 'item': ['项目', '内容'], 'version': ['版本', '日期', '说明'],
              'colon': '：', 'contents': '目录', 'references': '参考文献', 'accessed': '访问日期',
              'line': '报告 {id}，版本 {version}，{date}。PDF 版：[{pdf}]({pdf})。'},
    'zh-TW': {'ref': {'Section': '第 {} 節', 'Appendix': '附錄 {}', 'Figure': '圖 {}', 'Table': '表 {}', 'Listing': '程式碼 {}', 'Equation': '式 ({})', 'Definition': '定義 {}'},
              'title': '**{} {}** ', 'definition': '<strong>定義 {}（{}）。</strong>', 'item': ['項目', '內容'], 'version': ['版本', '日期', '說明'],
              'colon': '：', 'contents': '目錄', 'references': '參考文獻', 'accessed': '存取日期',
              'line': '報告 {id}，版本 {version}，{date}。PDF 版：[{pdf}]({pdf})。'},
}[language]


def argument(s, i):
    """Returns the braced argument at s[i] and the index after it."""
    while s[i].isspace():
        i += 1
    if s[i] != '{':
        raise SystemExit(f'expected an argument at {s[i:i + 60]!r}')
    depth, j = 0, i
    while True:
        if s[j] == '\\':
            j += 2
            continue
        depth += {'{': 1, '}': -1}.get(s[j], 0)
        j += 1
        if depth == 0:
            return s[i + 1:j - 1], j


def optional(s, i):
    """Returns the bracketed argument at s[i], if any, and the index after it."""
    if i < len(s) and s[i] == '[':
        depth, j = 0, i
        while True:
            if s[j] == '\\':
                j += 2
                continue
            depth += {'[': 1, ']': -1, '{': 1000, '}': -1000}.get(s[j], 0)
            j += 1
            if depth == 0:
                return s[i + 1:j - 1], j
    return None, i


labels = {}
for m in re.finditer(r'\\newlabel\{([^}]+)\}', aux):
    body, _ = argument(aux, m.end())
    number, k = argument(body, 0)
    page, k = argument(body, k)
    title, k = argument(body, k)
    anchor, k = argument(body, k)
    kind = KINDS.get(anchor.split('.')[0].rstrip('*'))
    if kind and number:
        labels[m.group(1)] = (kind if not (kind == 'Section' and number[0].isalpha()) else 'Appendix', number)
cites = {key: n for n, key in enumerate(re.findall(r'\\entry\{([^}]+)\}', bbl), 1)}
SHA = dict(re.findall(r'\\newcommand\{\\(sha\w+)\}\{([0-9a-f]{40})\}', setup))
REPO = 'https://github.com/typescript-eslint/typescript-eslint'
FORK = 'https://github.com/samsonliu11/typescript-eslint'
TS = 'https://github.com/microsoft/TypeScript'


def anchor(label):
    return label.replace(':', '-')


def ref(label):
    kind, number = labels[label]
    return f"[{WORDING['ref'][kind].format(number)}](#{anchor(label)})"


SYMBOLS = {'{': '{', '}': '}', '_': r'\_', '#': '#', '%': '%', '&': '&amp;', '$': r'\$', ' ': ' ', ',': '\u202f', '\\': ' ', '/': ''}
WORDS = {'dots': '…', 'TP': 'TP', 'FP': 'FP', 'TN': 'TN', 'FN': 'FN', 'pass': 'PASS', 'fail': 'FAIL', 'textless': '&lt;', 'textgreater': '&gt;',
         'textbar': '&#124;', 'textquotesingle': "'", 'textasciitilde': '~', 'textasciicircum': '^', 'textbackslash': '&#92;', 'o': 'ø',
         'cBaseline': f"[`05c212380`]({REPO}/commit/{SHA['shaBaseline']})", 'allowbreak': '', 'codebreak': '', 'small': '', 'centering': '',
         'scriptsize': '', 'footnotesize': '', 'textendash': '–', 'phantomsection': '', 'par': '', 'upshape': '', 'shaPost': SHA['shaPost']}
CODE = {'{': '{', '}': '}', '_': '_', '#': '#', '%': '%', '&': '&', '$': '$', ' ': ' ', '\\': ' '}
CODE_WORDS = {'dots': '...', 'codebreak': '', 'allowbreak': '', 'textless': '<', 'textgreater': '>', 'textbar': '|', 'textbackslash': '\\',
              'textasciitilde': '~', 'textasciicircum': '^'}


def command(s, i):
    m = re.compile(r'[a-zA-Z@]+').match(s, i + 1)
    if m:
        return m.group(), m.end()
    return s[i + 1], i + 2


def code(s):
    """The text of a \\code argument."""
    out, i = '', 0
    while i < len(s):
        if s[i] != '\\':
            out += '' if s[i] in '{}' else ' ' if s[i] in '\n~' else s[i]
            i += 1
            continue
        name, j = command(s, i)
        if name in CODE:
            out += CODE[name]
        elif name in CODE_WORDS:
            out += CODE_WORDS[name]
            j += len(re.match(r' *', s[j:]).group()) if s[j:j + 1] == ' ' and name != 'dots' else 0
            if name == 'dots' and s[j:j + 1] == ' ':
                j += 1
        elif name in ('emph', 'texttt'):
            inner, j = argument(s, j)
            out += code(inner)
        else:
            raise SystemExit(f'unknown command in code: \\{name} in {s!r}')
        i = j
    return re.sub(r' +', ' ', out)


def ticks(text, table=False):
    if table:
        text = text.replace('|', r'\|')
    return f'`` {text} ``' if '`' in text else f'`{text}`'


CJK = r'[\u3400-\u9fff]'
WIDE = r'[\u3000-\u303f\uff00-\uffef\u2018-\u201d\u2026]'  # punctuation of Chinese text


def emphasis(text, mark):
    """Emphasized text. Between Chinese characters, Markdown does not see the end
    of an emphasis that has punctuation at its edge, so that needs HTML."""
    if language != 'en' and mark and re.search(r'^[^\w\s]|[^\w\s]$', text):
        tag = {'*': 'em', '**': 'strong'}[mark]
        return f'<{tag}>{text}</{tag}>'
    return mark + text + mark


def join_lines(text):
    """Puts the lines of a paragraph on one, without spaces inside Chinese text."""
    text = re.sub(r'\s*\n\s*', '\n', text)
    text = re.sub(rf'(?<={WIDE})\n|\n(?={WIDE})|(?<={CJK})\n(?={CJK})', '', text) if language != 'en' else text
    return text.replace('\n', ' ')


def math(s):
    for name, value in {'TP': r'\mathrm{TP}', 'FP': r'\mathrm{FP}', 'TN': r'\mathrm{TN}', 'FN': r'\mathrm{FN}'}.items():
        s = re.sub(rf'\\{name}\b', lambda _: value, s)
    return re.sub(r'\s+', ' ', s).strip()


def inline(s, table=False):
    out, i = '', 0
    rec = lambda text: inline(text, table)
    while i < len(s):
        c = s[i]
        if c == '%':
            i = s.find('\n', i)
            i = len(s) if i < 0 else i + 1
        elif c == '$':
            j = i + 1
            while s[j] != '$':
                j += 2 if s[j] == '\\' else 1
            inner = math(s[i + 1:j])
            out += {'-': '−', '+': '+', r'\hookrightarrow': '↪'}.get(inner) or f'${inner}$'
            i = j + 1
        elif c == '\\':
            name, j = command(s, i)
            if name in SYMBOLS and not name.isalpha():
                out += SYMBOLS[name]
            elif name == 'anchor':
                a, j = argument(s, j)
                out += f'<a id="{anchor(a)}"></a>'
            elif name in ('addcontentsline',):
                for _ in range(3):
                    _, j = argument(s, j)
            elif name in ('label', 'hspace', 'vspace', 'needspace', 'renewcommand', 'setlength'):
                _, j = argument(s, j)
                if name in ('renewcommand', 'setlength'):
                    _, j = argument(s, j)
            elif name in WORDS:
                if name == 'cBaseline' or s[j:j + 2] == '{}':
                    j += 2 if s[j:j + 2] == '{}' else 0
                else:
                    j += len(re.match(r'[ \n]?', s[j:]).group()) if name not in ('dots', 'TP', 'FP', 'TN', 'FN') else 0
                out += WORDS[name]
            elif name in ('code', 'file', 'sha', 'texttt'):
                a, j = argument(s, j)
                text = SHA.get(a.strip().lstrip('\\'), None) or code(a)
                out += ticks(text, table)
            elif name == 'ms':
                a, j = argument(s, j)
                out += a
            elif name in ('emph', 'textbf', 'textsf', 'textsc', 'text', 'textrm'):
                a, j = argument(s, j)
                a = rec(a)
                mark = {'emph': '*', 'textbf': '**'}.get(name, '')
                lead, trail = re.match(r'\s*', a).group(), re.search(r'\s*$', a).group()
                out += lead + emphasis(a.strip(), mark) + trail
            elif name in ('issue', 'pr', 'discussion', 'tsissue', 'tspr'):
                a, j = argument(s, j)
                base = TS if name.startswith('ts') else REPO
                part = {'issue': 'issues', 'pr': 'pull', 'discussion': 'discussions', 'tsissue': 'issues', 'tspr': 'pull'}[name]
                out += f"[{'TypeScript ' if base == TS else ''}#{a}]({base}/{part}/{a})"
            elif name in ('forkcommit', 'commitlink'):
                sha, j = argument(s, j)
                a, j = argument(s, j)
                out += f"[`{a}`]({FORK if name == 'forkcommit' else REPO}/commit/{SHA.get(sha.lstrip(chr(92)), sha)})"
            elif name == 'href':
                url, j = argument(s, j)
                a, j = argument(s, j)
                out += f"[{rec(a)}]({url.replace(chr(92) + 'repoURL', REPO).replace(chr(92) + 'forkURL', FORK).replace(chr(92) + '#', '#')})"
            elif name in ('autoref', 'ref'):
                a, j = argument(s, j)
                out += ref(a) if name == 'autoref' else f'[{labels[a][1]}](#{anchor(a)})'
            elif name == 'cite':
                a, j = argument(s, j)
                out += ', '.join(f'[[{cites[k.strip()]}]](#ref-{k.strip()})' for k in a.split(','))
            elif name == 'texorpdfstring':
                a, j = argument(s, j)
                _, j = argument(s, j)
                out += rec(a)
            else:
                raise SystemExit(f'unknown command \\{name} near {s[i:i + 80]!r}')
            i = j
        elif s.startswith('``', i):
            out += '“'
            i += 2
        elif s.startswith("''", i):
            out += '”'
            i += 2
        elif s.startswith('---', i):
            out += '—'
            i += 3
        elif s.startswith('--', i):
            out += '–'
            i += 2
        elif c in '{}':
            i += 1
        else:
            out += {'~': '\u00a0', '`': '‘', '<': '&lt;', '>': '&gt;', '*': r'\*', '|': '&#124;'}.get(c, c)
            i += 1
    return out


def para(s):
    return join_lines(inline(s)).strip(' \n')


def split_top(s, separator):
    """Splits at a separator outside braces."""
    parts, depth, start, i = [], 0, 0, 0
    while i < len(s):
        if depth == 0 and s.startswith(separator, i):
            parts.append(s[start:i])
            i += len(separator)
            start = i
            continue
        if s[i] == '\\':
            i += 2
            continue
        depth += {'{': 1, '}': -1}.get(s[i], 0)
        i += 1
    return parts + [s[start:]]


def table_rows(s):
    s = re.sub(r'\\(toprule|midrule|bottomrule|addlinespace)\b', '', s)
    rows = []
    for row in split_top(s, r'\\'):
        row = row.lstrip('*')
        if row.strip():
            cells, parts = [], split_top(row, '&')
            for cell in parts:
                span = re.match(r'\s*\\multicolumn\{(\d+)\}\{[^}]*\}', cell)
                if span:
                    cell, _ = argument(cell, span.end())
                cells += [re.sub(r'\s+', ' ', join_lines(inline(cell, table=True))).strip()] * (int(span.group(1)) if span else 1)
            # A title over all columns stays in the first one.
            rows.append(cells[:1] if len(parts) == 1 else cells)
    # A heading over several columns goes into the heading of each of them.
    if r'\multicolumn' in s and len(rows) > 1 and not rows[0][0]:
        rows[:2] = [[a + WORDING['colon'] + b if a else b for a, b in zip(rows[0], rows[1])]]
    return rows


def caption(s, kind):
    k = s.index(r'\caption{') + len(r'\caption')
    text, k = argument(s, k)
    label = re.search(r'\\label\{([^}]+)\}', s[k:]).group(1)
    return f'<a id="{anchor(label)}"></a>\n\n{numbered(kind, label)}{para(text)}', label


def numbered(kind, label):
    name = WORDING['ref'][kind].format('').strip()
    return WORDING['title'].format(name, labels[label][1])


def markdown_table(rows):
    width = max(map(len, rows))
    rows = [r + [''] * (width - len(r)) for r in rows]
    lines = ['| ' + ' | '.join(r) + ' |' for r in rows]
    return '\n'.join([lines[0], '|' + ' --- |' * width] + lines[1:])


PSEUDO = {r'\gets': '←', r'\bot': '⊥', r'\notin': '∉', r'\in': '∈', r'\neq': '≠', r'\mapsto': '↦', r'\{': '{', r'\}': '}'}


def listing(s, style):
    if 'pseudo' in style:
        s = re.sub(r'\\mathit\{([^}]*)\}', r'\1', s)
        for name, value in PSEUDO.items():
            s = s.replace(name, value)
        s = s.replace('$', '')
    language = {'ts': 'ts', 'tsNumbered': 'ts', 'shell': 'bash', 'diff': 'diff'}.get(re.search(r'style=(\w+)', style).group(1), 'text')
    return f'```{language}\n{s.strip(chr(10))}\n```'


def items(s):
    """Splits a list body at its own \\item commands."""
    parts, depth = [], 0
    for m in re.finditer(r'\\(begin|end)\{|\\item\b', s):
        if m.group(1) == 'begin':
            depth += 1
        elif m.group(1) == 'end':
            depth -= 1
        elif depth == 0:
            parts.append(m)
    return [s[a.end():b.start() if b else len(s)] for a, b in zip(parts, parts[1:] + [None])]


def environment(name, options, body):
    if name in ('itemize', 'enumerate', 'description'):
        out = []
        prefix = re.search(r'label=(\w+)\\arabic', options or '')
        for n, item in enumerate(items(body), 1):
            if name == 'description':
                label, k = optional(item, 0)
                lead = f"- {emphasis(para(label), '**')} "
                item = item[k:]
            elif prefix:
                lead = f'- **{prefix.group(1)}{n}.** '
            else:
                lead = '- ' if name == 'itemize' else f'{n}. '
            out.append(lead + blocks(item).replace('\n', '\n   '))
        return '\n'.join(out)
    if name == 'definition':
        title, k = optional(body, 0)
        title = options or title
        label = re.search(r'\\label\{([^}]+)\}', body).group(1)
        text = re.sub(r'\\label\{[^}]+\}', '', body)
        return f'<a id="{anchor(label)}"></a>\n\n' + WORDING['definition'].format(labels[label][1], para(title)) + blocks(text)
    if name == 'table':
        cap, _ = caption(body, 'Table')
        inner = re.search(r'\\begin\{tabular\}(.*)\\end\{tabular\}', body, re.S).group(1)
        _, k = argument(inner, 0)
        return cap + '\n\n' + markdown_table(table_rows(inner[k:]))
    if name == 'longtable':
        _, k = argument(body, 0)
        cap, _ = caption(body, 'Table')
        head, rest = body[k:].split(r'\endfirsthead')
        header = head[head.index(r'\toprule'):]
        return cap + '\n\n' + markdown_table(table_rows(header) + table_rows(rest.split(r'\endfoot')[1]))
    if name == 'figure':
        cap, _ = caption(body, 'Figure')
        file = re.search(r'figdir/([\w-]+)\.pdf', body).group(1)
        alt = re.sub(r'\*|`|\$|\[|\]\([^)]*\)', '', cap.split('\n\n')[1]).replace('<', '&lt;').replace('>', '&gt;')
        alt = re.split(r'(?<=[^\d])[.。](?:\s|$)|。', alt, maxsplit=1)[0].rstrip('.')
        a, text = cap.split('\n\n')
        return f'{a}\n\n![{alt}]({images}/{file}.png)\n\n{text}'
    if name in ('equation', 'align'):
        tags = re.findall(r'\\label\{([^}]+)\}', body)
        text = re.sub(r',?\s*\\label\{[^}]+\}', '', body).replace('{split}', '{aligned}')
        text = math(text)
        if name == 'align':
            text = r'\begin{aligned} ' + text + r' \end{aligned}'
        anchors = ''.join(f'<a id="{anchor(t)}"></a>' for t in tags)
        return f"{anchors}\n\n```math\n{text}\n```\n\n({', '.join(WORDING['ref']['Equation'].format(labels[t][1]) for t in tags)})"
    if name == 'lstlisting':
        cap = re.search(r'caption=', options)
        text, _ = argument(options, cap.end())
        label = re.search(r'label=\{([^}]+)\}', options).group(1)
        return f'<a id="{anchor(label)}"></a>\n\n{numbered("Listing", label)}{para(text)}\n\n' + listing(body, options)
    raise SystemExit(f'unknown environment {name}')


def blocks(s):
    out, i, text = [], 0, ''

    def flush():
        nonlocal text
        for p in re.split(r'\n\s*\n', text):
            p = para(p)
            if p:
                out.append(p)
        text = ''

    pattern = re.compile(r'\\(begin|section|subsection|subsubsection|paragraph|input|lstinputlisting|label)(?![a-zA-Z])')
    while i < len(s):
        m = pattern.search(s, i)
        if not m:
            text += s[i:]
            break
        text += s[i:m.start()]
        i, kind = m.end(), m.group(1)
        if kind == 'paragraph':
            flush()
            title, i = argument(s, i)
            text += r'\textbf{' + title + '}'
            continue
        if kind == 'label':
            # A label in the text, usually after \\phantomsection.
            name, i = argument(s, i)
            text += rf'\anchor{{{name}}}'
            continue
        flush()
        if kind == 'begin':
            name, i = argument(s, i)
            options, i = optional(s, i)
            end = i
            depth = 1
            for e in re.finditer(r'\\(begin|end)\{' + name + r'\}', s[i:]):
                depth += 1 if e.group(1) == 'begin' else -1
                if depth == 0:
                    end = i + e.start()
                    after = i + e.end()
                    break
            out.append(environment(name, options, s[i:end]))
            i = after
        elif kind == 'section' and s[i] == '*':
            title, i = argument(s, i + 1)
            m = re.match(r'\s*\\label\{([^}]+)\}', s[i:])
            i += m.end()
            out.append(f'<a id="{anchor(m.group(1))}"></a>\n\n## {para(title)}')
        elif kind in ('section', 'subsection', 'subsubsection'):
            title, i = argument(s, i)
            m = re.match(r'\s*\\label\{([^}]+)\}', s[i:])
            level = {'section': '##', 'subsection': '###', 'subsubsection': '####'}[kind]
            if m:
                i += m.end()
                out.append(f'<a id="{anchor(m.group(1))}"></a>\n\n{level} {labels[m.group(1)][1]} {para(title)}')
            else:
                number = next(NUMBERS[para(title)])
                out.append(f'{level} {number} {para(title)}')
        elif kind == 'input':
            name, i = argument(s, i)
            out.append(blocks((directory / f'generated/{name.removeprefix(chr(92) + "tabledir/")}.tex').read_text()))
        else:
            options, i = optional(s, i)
            path, i = argument(s, i)
            out.append(environment('lstlisting', options, (latex / path).read_text()))
    flush()
    return '\n\n'.join(out)


# Numbers of the sections without a label, from the table of contents.
NUMBERS = {}
for m in re.finditer(r'\\contentsline \{(?:sub)*section\}\{\\numberline \{([^}]+)\}', toc_file):
    line = toc_file[m.start():toc_file.index('\n', m.start())]
    title, _ = argument(line, line.index('section}') + len('section}'))
    title = title[title.index('}') + 1:]
    NUMBERS.setdefault(para(re.sub(r'(\\\w+) \{', r'\1{', title)), []).append(m.group(1))
NUMBERS = {k: iter(v) for k, v in NUMBERS.items()}


def bibliography():
    entries = {}
    text = (latex / 'references.bib').read_text()
    for m in re.finditer(r'@(\w+)\{(\w+),(.*?)\n\}', text, re.S):
        fields = {}
        k, body = 0, m.group(3)
        while (f := re.compile(r'\s*(\w+)\s*=\s*').match(body, k)):
            value, k = argument(body, f.end())
            fields[f.group(1)] = re.sub(r"\{\\'\{?\\?(\w)\}?\}", lambda x: {'i': 'í', 'e': 'é'}[x.group(1)], value).replace(r'{\o}', 'ø').replace('{\\"u}', 'ü')
            fields[f.group(1)] = re.sub(r'[{}]', '', fields[f.group(1)]).replace(r'\&', '&').replace('--', '–')
            k += len(re.compile(r'[,\s]*').match(body, k).group())
        entries[m.group(2)] = fields
    lines = []
    for key, n in cites.items():
        f = entries[key]
        authors = ', '.join(' '.join(reversed(a.split(', '))) for a in f['author'].split(' and '))
        where = f.get('journal') or f.get('booktitle')
        if where:
            volume = f" {f['volume']}({f['number']})," if 'volume' in f else ''
            rest = f"*{where}*,{volume} pp. {f['pages']}, {f['year']}. [doi:{f['doi']}](https://doi.org/{f['doi']})"
        else:
            rest = f"<{f['url']}> ({WORDING['accessed']} {f['urldate']})"
        lines.append(f'{n}. <a id="ref-{key}"></a>{authors}. “{f["title"]}{"" if f["title"].endswith("?") else "."}” {rest}')
    return '\n'.join(lines)


main = (latex / f'technicalReport{suffix}.tex').read_text()


def macro(name):
    """The definition of a macro in the driver file of this edition."""
    k = main.index(rf'\newcommand{{\{name}}}') + len(rf'\newcommand{{\{name}}}')
    text, _ = argument(main, k)
    for inner in ('reportProject', 'reportID', 'reportVersion'):
        if inner != name:
            text = text.replace(rf'\{inner}{{}}', macro(inner) if rf'\{inner}{{}}' in text else '')
    return text.replace(r'\repoURL', REPO).replace(r'\reportRepoURL', OWN).replace(r"\'e", 'é')


OWN = 'https://github.com/samsonliu11/typescript-void-static-analysis'
EDITIONS = {'en': ('technical-report', 'English'), 'zh-CN': ('technical-report.zh-CN', '简体中文'), 'zh-TW': ('technical-report.zh-TW', '繁體中文')}
selector = ' | '.join(title if key == language else f'[{title}]({file}.md)' for key, (file, title) in EDITIONS.items())
names = re.findall(r'\\input\{\\sectiondir/([^}]+)\}', (latex / 'reportBody.tex').read_text())
sections = [blocks((directory / f'sections/{name}.tex').read_text()) for name in names]
appendix = next(k for k, name in enumerate(names) if name[0].isalpha())
references = f"""<a id="references"></a>\n\n## {WORDING['references']}\n\n{bibliography()}"""
sections.insert(appendix, references)
toc = []
for section in sections:
    for a, marks, title in re.findall(r'<a id="([^"]+)"></a>\n\n(###?) (.+)', section):
        toc.append(f"{'  ' * (len(marks) - 2)}- [{re.sub('`', '', title)}](#{a})")
document = f'''<!-- Generated by scripts/latex-to-markdown.py from report/latex; do not edit. -->

{selector}

# {para(macro('reportTitle'))}

**{para(macro('reportSubtitle'))}**

{para(macro('reportAuthors'))} ([@samsonliu11](https://github.com/samsonliu11)), {para(macro('reportAffiliation'))}

{WORDING['line'].format(id=macro('reportID'), version=macro('reportVersion'), date=macro('reportDate'), pdf=EDITIONS[language][0] + '.pdf')}

{markdown_table([WORDING['version']] + table_rows(macro('reportVersions')))}

{markdown_table([WORDING['item']] + table_rows(macro('reportInformation')))}

*{para(macro('reportDisclaimer'))}*

**{WORDING['contents']}**

{chr(10).join(toc)}

''' + '\n\n'.join(sections) + '\n'
document = re.sub(r'\n{3,}', '\n\n', document)
document = re.sub(r"‘([^'‘’\n]{1,60})'", r'‘\1’', document)
targets = re.findall(r'<a id="([^"]+)"', document)
if len(targets) != len(set(targets)):
    raise SystemExit(f'duplicate anchors: {sorted({t for t in targets if targets.count(t) > 1})}')
missing = {t for t in re.findall(r'\]\(#([^)]+)\)', document) if t not in targets}
if missing:
    raise SystemExit(f'links without a target: {sorted(missing)}')
(root / f'report/{EDITIONS[language][0]}.md').write_text(document)
print(f'{EDITIONS[language][0]}.md: {len(sections)} sections, {len(targets)} anchors, {len(document.splitlines())} lines')
