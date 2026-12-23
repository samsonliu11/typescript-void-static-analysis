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
    label = next(e for e in json.loads((gh / 'status-recheck/pr-13433-timeline.json').read_text()) if e.get('event') == 'labeled' and e['label']['name'] == 'DO NOT MERGE')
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
        (label['created_at'], '\\#13433 labeled DO NOT MERGE, breaking change', 'review'),
        (load('evidence/implementation/post-review-commits.json')['pushed']['at'], 'seven corrections pushed (\\texttt{bd0fe74d3})', 'work'),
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
    body += legend([(colours[k], 'box', None, l) for k, l in [('ts', 'TypeScript'), ('rule', 'typescript-eslint rule change'), ('issue', 'issue or comment'), ('work', 'this work'), ('review', 'review and labels')]], 0.1, -0.85, columns=3, column_width=5.4)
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
          'evidence/baseline/rule-history.txt, evidence/implementation/milestones.json and\n'
          'evidence/implementation/post-review-commits.json.')


# --------------------------------------------------------------------------
# Figure 8: diagnostics against the reference semantics, by variant.
VARIANTS = ['baseline', 'v1.0.0', 'v1.1.0', 'v1.2.0', 'v1.3.0', 'v2.0.0', 'v2.0.0-restfix', 'v2.0.0-ctorfix', 'v2.0.0-usesitefix', 'v2.0.0-allfixes']
# The head after the review, measured later with the baseline and v2.0.0 as controls.
POST = 'bd0fe74d3'
SHORT = {'v2.0.0-restfix': '+D1 fix', 'v2.0.0-ctorfix': '+D2 fix', 'v2.0.0-usesitefix': '+D3 fix', 'v2.0.0-allfixes': '+D1--D3'}


def diagnostics():
    corr = load('results/summaries/correctness.json')
    real = load('results/summaries/realworld.json')['realworld']
    post = load('results/summaries/post-review.json')
    corr[f'{POST} typed'] = post['suite']['results'][f'{POST} typed']
    real[POST] = post['realWorld']['results'][POST]
    builds = [*VARIANTS, POST]
    body = []
    cats = [('TP', 'blue', 'report required, reported (\\textsc{tp})'), ('FN', 'orange', 'report required, not reported (\\textsc{fn})'),
            ('FP', 'vermilion', 'reported, no report required (\\textsc{fp})'), ('TN', 'grey', 'no report required, none (\\textsc{tn})'), ('notRun', 'yellow', 'not run (option not supported)'), ('ambiguous', 'purple', 'ambiguous under R (4)')]
    rows = {v: {k: corr[f'{v} typed'][k] for k in ('TP', 'FN', 'FP', 'TN', 'notRun')} for v in builds}
    for r in rows.values():
        r['ambiguous'] = 97 - sum(r[k] for k in ('TP', 'FN', 'FP', 'TN', 'notRun'))
    ax = Axis(6.6, 4.9, (0, 97), (0, len(builds)), origin=(2.1, 0))
    ax.frame([0, 20, 40, 60, 80, 97], [], x_label='cases of the correctness suite (97)', grid=False)
    for i, v in enumerate(reversed(builds)):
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
    ax.out.append(f'\\draw[black!60, line width=0.4pt, densely dashed] ({fmt(ax.ox - 1.9)},{fmt(ax.y(1))}) -- ({fmt(ax.ox + 6.6)},{fmt(ax.y(1))});')
    body += ax.out
    body.append('\\node[anchor=west, font=\\small\\bfseries] at (-0.2,5.35) {(a) Correctness suite, with type information};')

    ax2 = Axis(6.6, 4.9, (0, len(builds)), (0, 100), origin=(10.6, 0))
    ax2.frame([], [0, 20, 40, 60, 80, 100], y_label='occurrences of \\texttt{void} type arguments', grid=True)
    for i, v in enumerate(builds):
        r = real[v]
        for j, (key, colour) in enumerate([('TP', 'blue'), ('FP', 'vermilion'), ('FN', 'orange')]):
            left = i + 0.15 + j * 0.23
            value = r[key]
            x_left = ax2.x(left) - ax2.ox
            ax2.bar(x_left, x_left + 0.23 * 6.6 / len(builds), 0, value, colour)
            if value:
                ax2.text(left + 0.115, value + 1.5, str(value), anchor='south', font='\\tiny')
        ax2.out.append(f'\\node[anchor=north east, rotate=50, font=\\scriptsize, inner sep=1pt] at ({fmt(ax2.x(i + 0.5))},{fmt(ax2.oy - 0.08)}) {{{SHORT.get(v, v)}}};')
    ax2.out.append(f'\\draw[black!60, line width=0.4pt, densely dashed] ({fmt(ax2.x(len(VARIANTS)))},0) -- ++(0,4.9);')
    body += ax2.out
    body.append('\\node[anchor=west, font=\\small\\bfseries] at (9.4,5.35) {(b) Real-world corpora (1,377 occurrences)};')
    body += legend([(c, 'box', None, l) for _, c, l in cats], 0.0, -1.8, columns=3, column_width=5.6)
    write('fig08-diagnostic-behavior', body, 'Figure 8. results/summaries/correctness.json (typed rows) and\n'
          'results/summaries/realworld.json (TP, FP, FN per variant; TN omitted, 1,276 to 1,316);\n'
          'bd0fe74d3 from results/summaries/post-review.json.')


# --------------------------------------------------------------------------
# Figure 12: agreement with R by case category and variant.
def regression_coverage():
    rows = list(csv.DictReader((results / 'processed/correctness-matrix.csv').open()))
    for c in load('results/raw/post-review/correctness/cases.json')['results']:
        reported = len(c['results'][POST]['typed']) > 0
        positive = c['expect'] != 'ambiguous' and c['expect'] > 0
        rows.append({'id': c['id'], 'category': c['category'], 'variant': POST, 'expect': str(c['expect']),
                     'typed': ('TP' if reported else 'FN') if positive else ('FP' if reported else 'TN')})
    builds = [*VARIANTS, POST]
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
    cell_w, cell_h = 1.16, 0.42
    body = []
    left = 2.6
    top = len(categories) * cell_h
    for j, v in enumerate(builds):
        body.append(f'\\node[anchor=south west, rotate=40, font=\\scriptsize, inner sep=1pt] at ({fmt(left + j * cell_w + 0.35)},{fmt(top + 0.05)}) {{{SHORT.get(v, v)}}};')
    for i, c in enumerate(categories):
        y = top - (i + 1) * cell_h
        total = sum(1 for r in rows if r['category'] == c and r['variant'] == VARIANTS[0] and r['expect'] != 'ambiguous')
        body.append(f'\\node[anchor=east, font=\\scriptsize] at ({fmt(left - 0.08)},{fmt(y + cell_h / 2)}) {{{tex_escape(c)} ({total})}};')
        for j, v in enumerate(builds):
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
    for j in range(len(builds) + 1):
        body.append(f'\\draw[white, line width=0.6pt] ({fmt(left + j * cell_w)},0) -- ++(0,{fmt(top)});')
    for i in range(len(categories) + 1):
        body.append(f'\\draw[white, line width=0.6pt] ({fmt(left)},{fmt(i * cell_h)}) -- ++({fmt(len(builds) * cell_w)},0);')
    body.append(f'\\draw[black!60, line width=0.8pt] ({fmt(left + len(VARIANTS) * cell_w)},0) -- ++(0,{fmt(top)});')
    write('fig12-regression-coverage', body, 'Figure 12. results/processed/correctness-matrix.csv: cases of each category that\n'
          'agree with R (TP or TN) out of the cases run, with type information; ambiguous cases excluded.\n'
          'bd0fe74d3 from results/raw/post-review/correctness/cases.json.')


# --------------------------------------------------------------------------
# Figure 14: the cases of the review, the probes and the budget.
def post_review():
    data = load('results/summaries/post-review.json')
    builds = ['baseline', 'v2.0.0', POST]
    colours = {'ok': 'blue', 'wrong': 'orange', 'crash': 'vermilion'}
    marks = {'ok': '$\\checkmark$', 'wrong': '$\\times$', 'crash': '\\textbf{!}'}
    cell = lambda x, y, w, h, colour, share, text, tone='black': [
        f'\\fill[fig{colour}{share}, draw=white, line width=0.5pt] ({fmt(x)},{fmt(y)}) rectangle ({fmt(x + w)},{fmt(y + h)});',
        f'\\node[font=\\tiny, text={tone}] at ({fmt(x + w / 2)},{fmt(y + h / 2)}) {{{text}}};']
    body, w, h, left = [], 0.52, 0.42, 1.65

    def matrix(top, title, columns):
        """columns: (id, finding, one state per build)."""
        body.append(f'\\node[anchor=west, font=\\small\\bfseries] at (-0.2,{fmt(top + 0.95)}) {{{title}}};')
        for i, v in enumerate(builds):
            body.append(f'\\node[anchor=east, font=\\scriptsize] at ({fmt(left - 0.08)},{fmt(top - (i + 0.5) * h)}) {{{v}}};')
        x, previous = left, None
        for name, finding, states in columns:
            if finding != previous:
                x += 0.12 if previous else 0
                body.append(f'\\node[anchor=west, font=\\tiny, text=black!65, inner sep=0pt] at ({fmt(x)},{fmt(top + 0.5)}) {{{finding}}};')
                previous = finding
            body.append(f'\\node[font=\\tiny] at ({fmt(x + w / 2)},{fmt(top + 0.17)}) {{{name}}};')
            for i, state in enumerate(states):
                body.extend(cell(x, top - (i + 1) * h, w, h, colours[state], '!30' if state == 'ok' else '', marks[state], 'black' if state != 'crash' else 'white'))
            x += w

    state = lambda b: 'ok' if b['agrees'] else 'crash' if b['outcome'] == 'stack overflow' else 'wrong'
    matrix(0, '(a) Cases of the review', [(i, e['finding'], [state(e['builds'][v]) for v in builds]) for i, e in data['review']['perCase'].items()])
    probes = {p['id']: p for p in data['probes']}
    matrix(-2.75, '(b) Probes written after the corrections', [(i, p['finding'], ['wrong' if v in p['wrong'] else 'ok' for v in builds]) for i, p in probes.items()])
    for i, (key, label) in enumerate([('ok', 'as expected'), ('wrong', 'wrong decision'), ('crash', 'stack overflow, no result')]):
        y = -2.55 - i * 0.45
        body.extend(cell(10.6, y - 0.18, 0.42, 0.36, colours[key], '!30' if key == 'ok' else '', marks[key], 'black' if key != 'crash' else 'white'))
        body.append(f'\\node[anchor=west, font=\\scriptsize] at (11.1,{fmt(y)}) {{{label}}};')

    # (c) Finite types: the decision by the number of types from one declaration.
    budgets = ['v2.0.0', '10', '50', '200']
    label = {'v2.0.0': 'v2.0.0, none', '10': 'budget 10', '50': 'budget 50', '200': 'budget 200'}
    top = -6.1
    side = {b: [r for r in data['budget']['boundary'][b] if r['shape'] == 'side by side'] for b in budgets}
    body.append(f'\\node[anchor=west, font=\\small\\bfseries] at (-0.2,{fmt(top + 0.95)}) {{(c) $n$ types from one declaration}};')
    for j, r in enumerate(side['50']):
        body.append(f'\\node[font=\\tiny] at ({fmt(left + (j + 0.5) * 0.62)},{fmt(top + 0.17)}) {{{r["n"]}}};')
    body.append(f'\\node[anchor=east, font=\\tiny] at ({fmt(left - 0.08)},{fmt(top + 0.17)}) {{$n$ =}};')
    for i, b in enumerate(budgets):
        body.append(f'\\node[anchor=east, font=\\scriptsize] at ({fmt(left - 0.08)},{fmt(top - (i + 0.5) * h)}) {{{label[b]}}};')
        for j, r in enumerate(side[b]):
            good = r['outcome'] == 'report'
            body.extend(cell(left + j * 0.62, top - (i + 1) * h, 0.62, h, 'blue' if good else 'orange', '!30' if good else '', marks['ok' if good else 'wrong']))
    body.append(f'\\node[anchor=north west, text width=7.2cm, align=left, font=\\scriptsize] at (-0.2,{fmt(top - 4 * h - 0.12)}) {{\\texttt{{void}} is invalid for every $n$ and should be reported ($\\checkmark$); $\\times$ is a missed report. Types nested in one another give the same decisions (measured up to $n=51$).}};')

    # (d) Types without end: how much work the analysis does before it stops.
    ax = Axis(5.2, 2.6, (0.9, 50), (5, 12000), x_log=True, y_log=True, origin=(10.3, top - 2.35))
    ax.frame([1, 2, 10, 40], [10, 100, 1000, 10000], x_label='declarations that expand into one another', y_label='types expanded', y_tick_labels=['10', '100', '1\\,000', '10\\,000'])
    for b, colour, mark in (('200', 'green', 'triangle*'), ('50', 'blue', '*'), ('10', 'sky', 'square*')):
        points = [(r['n'], r['expandedTypes']) for r in data['budget']['boundary'][b] if r['shape'] == 'endless']
        ax.line(points, colour, mark=mark)
        ax.text(points[-1][0], points[-1][1], f'~{b}', anchor='west')
    body.extend(ax.out)
    body.append(f'\\node[anchor=west, font=\\small\\bfseries] at (8.6,{fmt(top + 0.95)}) {{(d) Types without end, by budget}};')
    write('fig14-post-review', body, 'Figure 14. results/summaries/post-review.json: the 15 cases of the review, the 12 probes, and the\n'
          'budget measurements of experiments/scripts/budget-boundary.mts. v2.0.0 overflows on every type of (d).')


if __name__ == '__main__':
    timeline()
    diagnostics()
    regression_coverage()
    post_review()
    try:
        import make_benchmark_figures
        make_benchmark_figures.main(write, load)
    except (ImportError, FileNotFoundError) as missing:
        print(f'benchmark figures skipped: {missing}', file=sys.stderr)
