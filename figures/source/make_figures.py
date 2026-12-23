#!/usr/bin/env python3
"""Writes the report's plots as TikZ files in figures/source/plots.

Every value comes from a file in evidence/ or results/; the file is named in
the comment at the top of each plot. build-figures.sh compiles the plots and
the diagrams into PDFs. Python standard library only.
"""
import csv, datetime, json, math, pathlib, statistics, sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from plotlib import PALETTE, VARIANT_STYLE, Axis, fmt, legend, nice_ticks, picture, tex_escape, tick_label  # noqa: E402

here = pathlib.Path(__file__).resolve().parent
root = here.parents[1]
plots = here / 'plots'
plots.mkdir(exist_ok=True)
results = root / 'results'


def load(path):
    return json.loads((root / path).read_text())


def write(name, body, comment):
    (plots / f'{name}.tex').write_text(picture(body, comment))
    print(f'plots/{name}.tex')


def label_of(variant):
    return {'v2.0.0-allfixes': 'v2.0.0 + D1--D3 fixes', 'v2.0.0:untyped': 'v2.0.0, no types', 'empty': 'no rule'}.get(variant, variant)


# --------------------------------------------------------------------------
# Figure 7: history of the rule and the milestones of the implementation.
def timeline():
    def year(date):
        d = datetime.date.fromisoformat(date[:10])
        start = datetime.date(d.year, 1, 1)
        return d.year + (d - start).days / 365.25

    gh = root / 'evidence/github/raw'
    issue = lambda n: json.loads((gh / f'issue-{n}.json').read_text())
    related = lambda n: json.loads((gh / f'related/issue-{n}.json').read_text())
    ts = lambda n: json.loads((gh / f'typescript/{n}.json').read_text())
    comments8113 = json.loads((gh / 'issue-8113-comments.json').read_text())
    comment = lambda login: next(c for c in comments8113 if c['user']['login'] == login)['created_at']
    history = (root / 'evidence/baseline/rule-history.txt').read_text()
    review = json.loads((gh / 'review-snapshot-2026-12-20T18-11Z/pr-13433-reviews.json').read_text())[0]
    commit = lambda pr: next(l.split()[1] for l in history.splitlines() if l.endswith(f'(#{pr})'))
    # (date, label, kind); kind selects the colour.
    events = [
        (ts('release-v2.8.1')['published_at'], 'TS 2.8: conditional types', 'ts'),
        (ts('release-v3.2.1')['published_at'], 'TS 3.2: trailing \\texttt{void} arguments omissible (TS\\,\\#27522)', 'ts'),
        (ts('issue-29131')['created_at'], 'TS\\,\\#29131 (open): not at generic calls', 'ts'),
        (issue(1847)['pull_request']['merged_at'], 'rule created (\\#1847), a TSLint port', 'rule'),
        (commit(2481), '\\texttt{allowAsThisParameter} (\\#2481)', 'rule'),
        (commit(5671), '\\texttt{<T = void>} defaults (\\#5671)', 'rule'),
        (issue(6547)['created_at'], '\\#6547 reported', 'issue'),
        (issue(7227)['created_at'], '\\#7227: \\texttt{f<void>()} reported', 'issue'),
        (issue(8113)['created_at'], '\\#8113 opened', 'issue'),
        (related(9463)['created_at'], '\\#9463 \\texttt{Promise<void[]>}', 'issue'),
        (commit(10422), 'overload unions (\\#10422)', 'rule'),
        (comment('long-lazuli'), '\\#8113: \\texttt{void} parameters (TanStack)', 'issue'),
        (comment('samsonliu11'), '\\#8113: the author offers an implementation', 'work'),
        (issue(13433)['created_at'], 'PR \\#13433 opened', 'work'),
        (review['submitted_at'], 'review of \\#13433: 4 comments, 5 reported defects', 'review'),
    ]
    colours = {'ts': 'vermilion', 'rule': 'grey', 'issue': 'sky', 'work': 'blue', 'review': 'green'}
    body = []
    width = 16.0
    x0, x1 = 2018.0, 2027.2
    X = lambda v: (v - x0) / (x1 - x0) * width
    events.sort(key=lambda e: e[0])
    # One row per event, oldest at the top; the label stays on its row.
    row = 0.34
    top = len(events) * row + 0.15
    for y in range(2018, 2028):
        body.append(f'\\draw[black!10, line width=0.3pt] ({fmt(X(y))},0) -- ({fmt(X(y))},{fmt(top)});')
    body.append(f'\\draw[black!70, line width=0.5pt] (0,0) -- ({fmt(width)},0);')
    for y in range(2018, 2028):
        body.append(f'\\draw[black!70, line width=0.4pt] ({fmt(X(y))},0) -- ++(0,-0.08) node[below, inner sep=1.5pt] {{{y}}};')
    for i, (date, label, kind) in enumerate(events):
        x = X(year(date))
        y = top - (i + 0.5) * row - 0.1
        c = colours[kind]
        body.append(f'\\draw[fig{c}, line width=0.3pt, densely dotted] ({fmt(x)},0) -- ({fmt(x)},{fmt(y)});')
        body.append(f'\\fill[fig{c}] ({fmt(x)},{fmt(y)}) circle (1.6pt);')
        right = x < width - 7.0
        body.append(f'\\node[anchor={"west" if right else "east"}, inner sep=1pt, font=\\scriptsize] at ({fmt(x + (0.12 if right else -0.12))},{fmt(y)}) {{{date[:10]}~{label}}};')
    body += legend([(colours[k], 'box', None, l) for k, l in [('ts', 'TypeScript'), ('rule', 'typescript-eslint rule change'), ('issue', 'issue or comment'), ('work', 'this work'), ('review', 'review')]], 0.1, -0.85, columns=3, column_width=5.4)
    body.append(f'\\node[anchor=west, font=\\small\\bfseries] at (-0.2,{fmt(top + 0.35)}) {{(a) History, 2018--2026}};')

    # (b) The five milestones, by commit time, with the size of the change.
    milestones = load('evidence/implementation/milestones.json')['milestones']
    def changes(diffstat):
        add = int(diffstat.split(' insertion')[0].split(', ')[-1]) if 'insertion' in diffstat else 0
        delete = int(diffstat.split(' deletion')[0].split(', ')[-1]) if 'deletion' in diffstat else 0
        return add, delete
    times = [datetime.datetime.fromisoformat(m['commitDate']) for m in milestones]
    hours = [t.hour + t.minute / 60 for t in times]
    adds = [changes(m['diffFromBaseline']) for m in milestones]
    ax = Axis(10.5, 3.2, (11.0, 14.25), (0, 6000), origin=(0, -6.0))
    ax.frame([11, 11.5, 12, 12.5, 13, 13.5, 14], [0, 1000, 2000, 3000, 4000, 5000, 6000],
             x_label='commit time on 2026-12-19 (UTC$-$6)', y_label='lines, from the baseline',
             x_tick_labels=['11:00', '11:30', '12:00', '12:30', '13:00', '13:30', '14:00'])
    ax.out.append('')
    for k, (h, (a, d), m) in enumerate(zip(hours, adds, milestones)):
        version = m['tag'].replace('void-analysis-', '')
        ax.bar(ax.x(h) - ax.ox - 0.16, ax.x(h) - ax.ox, 0, a, 'blue', label=None)
        ax.bar(ax.x(h) - ax.ox, ax.x(h) - ax.ox + 0.16, 0, d, 'orange', label=None)
        # Commits less than half an hour apart get their labels on opposite sides.
        side = 'south'
        if k + 1 < len(hours) and hours[k + 1] - h < 0.5:
            side = 'south east'
        elif k > 0 and h - hours[k - 1] < 0.5:
            side = 'south west'
        ax.text(h, a + 120, f'\\textbf{{{version}}}', anchor=side)
        ax.text(h, a + 520, f'+{a}/$-${d}', anchor=side, font='\\tiny')
    body += ax.out
    body += legend([('blue', 'box', None, 'insertions'), ('orange', 'box', None, 'deletions')], 11.0, -3.4, columns=1)
    body.append('\\node[anchor=west, font=\\small\\bfseries] at (-0.2,-2.25) {(b) Milestones of the fork, as five commits};')
    notes = [f'{m["tag"].replace("void-analysis-", "")}: {tex_escape(m["subject"].split("] ")[-1])}' for m in milestones]
    body.append(f'\\node[anchor=north west, text width=4.9cm, align=left, font=\\tiny] at (11.0,-4.3) {{{"\\\\ ".join(notes)}}};')
    write('fig07-milestone-timeline', body, 'Figure 7. Dates from evidence/github/raw (issues, comments, TypeScript releases),\n'
          'evidence/baseline/rule-history.txt and evidence/implementation/milestones.json.')


# --------------------------------------------------------------------------
# Figure 8: diagnostics against the reference semantics, by variant.
VARIANTS = ['baseline', 'v1.0.0', 'v1.1.0', 'v1.2.0', 'v1.3.0', 'v2.0.0', 'v2.0.0-restfix', 'v2.0.0-ctorfix', 'v2.0.0-usesitefix', 'v2.0.0-allfixes']
SHORT = {'v2.0.0-restfix': '+D1 fix', 'v2.0.0-ctorfix': '+D2 fix', 'v2.0.0-usesitefix': '+D3 fix', 'v2.0.0-allfixes': '+D1--D3'}


def diagnostics():
    corr = load('results/summaries/correctness.json')
    real = load('results/summaries/realworld.json')['realworld']
    body = []
    cats = [('TP', 'blue', 'report required, reported (\\textsc{tp})'), ('FN', 'orange', 'report required, not reported (\\textsc{fn})'),
            ('FP', 'vermilion', 'reported, no report required (\\textsc{fp})'), ('TN', 'grey', 'no report required, none (\\textsc{tn})'), ('notRun', 'yellow', 'not run (option not supported)'), ('ambiguous', 'purple', 'ambiguous under R (4)')]
    rows = {v: dict(corr[f'{v} typed']) for v in VARIANTS}
    for r in rows.values():
        r['ambiguous'] = 97 - sum(r[k] for k in ('TP', 'FN', 'FP', 'TN', 'notRun'))
    ax = Axis(6.6, 4.6, (0, 97), (0, len(VARIANTS)), origin=(2.1, 0))
    ax.frame([0, 20, 40, 60, 80, 97], [], x_label='cases of the correctness suite (97)', grid=False)
    for i, v in enumerate(reversed(VARIANTS)):
        r = rows[v]
        left = 0
        y0, y1 = i + 0.18, i + 0.82
        for key, colour, _ in cats:
            n = r.get(key, 0)
            if n:
                ax.out.append(f'\\fill[fig{colour}{"!45" if key == "TN" else ""}, draw=white, line width=0.3pt] ({fmt(ax.x(left))},{fmt(ax.y(y0))}) rectangle ({fmt(ax.x(left + n))},{fmt(ax.y(y1))});')
                if n >= 4:
                    ax.out.append(f'\\node[font=\\tiny, text={"white" if key in ("TP", "FP") else "black"}] at ({fmt(ax.x(left + n / 2))},{fmt(ax.y((y0 + y1) / 2))}) {{{n}}};')
                left += n
        ax.out.append(f'\\node[anchor=east, font=\\scriptsize] at ({fmt(ax.ox - 0.1)},{fmt(ax.y(i + 0.5))}) {{{SHORT.get(v, v)}}};')
    body += ax.out
    body.append('\\node[anchor=west, font=\\small\\bfseries] at (-0.2,5.05) {(a) Correctness suite, with type information};')

    ax2 = Axis(6.2, 4.6, (0, len(VARIANTS)), (0, 100), origin=(10.6, 0))
    ax2.frame([], [0, 20, 40, 60, 80, 100], y_label='occurrences of \\texttt{void} type arguments', grid=True)
    for i, v in enumerate(VARIANTS):
        r = real[v]
        for j, (key, colour) in enumerate([('TP', 'blue'), ('FP', 'vermilion'), ('FN', 'orange')]):
            left = i + 0.15 + j * 0.23
            value = r[key]
            x_left = ax2.x(left) - ax2.ox
            ax2.bar(x_left, x_left + 0.23 * 6.2 / len(VARIANTS), 0, value, colour)
            if value:
                ax2.text(left + 0.115, value + 1.5, str(value), anchor='south', font='\\tiny')
        ax2.out.append(f'\\node[anchor=north east, rotate=50, font=\\scriptsize, inner sep=1pt] at ({fmt(ax2.x(i + 0.5))},{fmt(ax2.oy - 0.08)}) {{{SHORT.get(v, v)}}};')
    body += ax2.out
    body.append('\\node[anchor=west, font=\\small\\bfseries] at (9.4,5.05) {(b) Real-world corpora (1,377 occurrences)};')
    body += legend([(c, 'box', None, l) for _, c, l in cats], 0.0, -1.35, columns=3, column_width=5.6)
    write('fig08-diagnostic-behavior', body, 'Figure 8. results/summaries/correctness.json (typed rows) and\n'
          'results/summaries/realworld.json (TP, FP, FN per variant; TN omitted, 1,276 to 1,316).')


# --------------------------------------------------------------------------
# Figure 12: agreement with R by case category and variant.
def regression_coverage():
    rows = list(csv.DictReader((results / 'processed/correctness-matrix.csv').open()))
    categories = []
    for r in rows:
        if r['category'] not in categories:
            categories.append(r['category'])
    agree = {}
    for r in rows:
        if r['expect'] == 'ambiguous':
            continue
        key = (r['category'], r['variant'])
        a, n = agree.get(key, (0, 0))
        outcome = r['typed']
        if outcome in ('TP', 'TN'):
            a += 1
        if outcome in ('TP', 'TN', 'FP', 'FN'):
            n += 1
        agree[key] = (a, n)
    cell_w, cell_h = 1.25, 0.42
    body = []
    left = 2.6
    top = len(categories) * cell_h
    for j, v in enumerate(VARIANTS):
        body.append(f'\\node[anchor=south west, rotate=40, font=\\scriptsize, inner sep=1pt] at ({fmt(left + j * cell_w + 0.35)},{fmt(top + 0.05)}) {{{SHORT.get(v, v)}}};')
    for i, c in enumerate(categories):
        y = top - (i + 1) * cell_h
        total = sum(1 for r in rows if r['category'] == c and r['variant'] == VARIANTS[0] and r['expect'] != 'ambiguous')
        body.append(f'\\node[anchor=east, font=\\scriptsize] at ({fmt(left - 0.08)},{fmt(y + cell_h / 2)}) {{{tex_escape(c)} ({total})}};')
        for j, v in enumerate(VARIANTS):
            a, n = agree.get((c, v), (0, 0))
            x = left + j * cell_w
            if n == 0:
                body.append(f'\\fill[black!8] ({fmt(x)},{fmt(y)}) rectangle ({fmt(x + cell_w)},{fmt(y + cell_h)});')
                body.append(f'\\node[font=\\tiny] at ({fmt(x + cell_w / 2)},{fmt(y + cell_h / 2)}) {{not run}};')
                continue
            share = a / n
            # White (0) to blue (1), so that agreement reads as darker.
            body.append(f'\\fill[figblue!{int(round(share * 85))}!white] ({fmt(x)},{fmt(y)}) rectangle ({fmt(x + cell_w)},{fmt(y + cell_h)});')
            body.append(f'\\node[font=\\tiny, text={"white" if share > 0.6 else "black"}] at ({fmt(x + cell_w / 2)},{fmt(y + cell_h / 2)}) {{{a}/{n}}};')
    body.append(f'\\draw[white, line width=0.6pt] ({fmt(left)},0) grid[xstep={cell_w}, ystep={cell_h}] ({fmt(left + len(VARIANTS) * cell_w)},{fmt(top)});')
    write('fig12-regression-coverage', body, 'Figure 12. results/processed/correctness-matrix.csv: cases of each category that\n'
          'agree with R (TP or TN) out of the cases run, with type information; ambiguous cases excluded.')


if __name__ == '__main__':
    timeline()
    diagnostics()
    regression_coverage()
    try:
        import make_benchmark_figures
        make_benchmark_figures.main(write, load)
    except (ImportError, FileNotFoundError) as missing:
        print(f'benchmark figures skipped: {missing}', file=sys.stderr)
