"""Figures 9, 10 and 11 (report Chapters 9 and 10), from the processed
benchmark results written by experiments/scripts/summarize-benchmarks.py.

Called by make_figures.py as main(write, load); standard library only.
"""
import csv
import math
import pathlib

from plotlib import VARIANT_STYLE, Axis, fmt, legend, tick_label

root = pathlib.Path(__file__).resolve().parents[2]
processed = root / 'results' / 'processed'


def rows(name):
    path = processed / name
    if not path.exists():
        raise FileNotFoundError(path)
    return list(csv.DictReader(path.open()))


def label_of(spec):
    return {'v2.0.0:untyped': 'v2.0.0, no types', 'empty': 'no rule', 'v2.0.0-allfixes': 'v2.0.0 + D1--D3 fixes'}.get(spec, spec)


def index(data):
    return {(r['suite'], r['scenario'], r['spec']): r for r in data}


def value(r, key):
    return float(r[key])


def log_ticks(lo, hi):
    ticks, t = [], 10 ** math.floor(math.log10(lo))
    while t <= hi * 1.0001:
        if t >= lo * 0.9999:
            ticks.append(t)
        t *= 10
    return ticks


# --------------------------------------------------------------------------
# Figure 9: runtime against nesting depth, and scaling on type-parameter graphs.
def runtime_scaling(write):
    ix = index(rows('benchmarks.csv'))
    counters = {r['scenario']: r for r in rows('benchmark-counters.csv') if r['suite'] == 'graph' and r['preset'] == 'default'}
    body = []

    # (a) Depth.
    depths = [1, 2, 4, 8, 16, 32, 64]
    ax = Axis(6.6, 4.4, (1, 64), (0, 120), x_log=True, origin=(1.0, 0))
    ax.frame(depths, [0, 20, 40, 60, 80, 100, 120], x_label='nesting depth $d$ (100 aliases each)',
             y_label='cold lint, median ms')
    specs = ['empty', 'baseline', 'v1.3.0', 'v2.0.0', 'v2.0.0:untyped']
    for spec in specs:
        colour, mark, dash = VARIANT_STYLE[spec]
        points = [(d, value(ix[('depth', f'depth-{d}', spec)], 'cold_median_ms')) for d in depths]
        ax.line(points, colour, mark=mark, dash=dash)
        ax.error_bars([(d, value(ix[('depth', f'depth-{d}', spec)], 'cold_p25_ms'),
                        value(ix[('depth', f'depth-{d}', spec)], 'cold_p75_ms')) for d in depths], colour, cap=0.04)
    warm = [(d, value(ix[('depth', f'depth-{d}', 'v2.0.0')], 'warm_median_ms')) for d in depths]
    ax.line(warm, 'blue', mark='triangle', dash='densely dotted')
    body += ax.out
    body.append('\\node[anchor=west, font=\\small\\bfseries] at (-0.2,5.0) {(a) Depth (experiment E)};')
    body += legend([(VARIANT_STYLE[s][0], VARIANT_STYLE[s][1], VARIANT_STYLE[s][2], label_of(s)) for s in specs]
                   + [('blue', 'triangle', 'densely dotted', 'v2.0.0, warm')], 1.0, -1.25, columns=2, column_width=3.3)

    # (b) Graphs, log-log.
    sizes = [25, 50, 100, 200, 400, 800, 1600]
    ax2 = Axis(6.6, 4.4, (25, 1600), (1, 100000), x_log=True, y_log=True, origin=(9.4, 0))
    ax2.frame(sizes, log_ticks(1, 100000), x_label='type parameters in the graph, $n$', y_label='cold lint, median ms',
              x_tick_labels=[str(s) for s in sizes])
    series = [
        ('hub', 'empty', 'cold', 'grey', 'o', 'dotted', 'hub, no rule'),
        ('hub', 'v1.0.0', 'cold', 'sky', 'triangle*', 'solid', 'hub, v1.0.0'),
        ('hub', 'v1.1.0', 'cold', 'green', 'diamond*', 'solid', 'hub, v1.1.0'),
        ('hub', 'v2.0.0', 'cold', 'blue', '*', 'solid', 'hub, v2.0.0'),
        ('hub', 'v2.0.0', 'warm', 'blue', 'o', 'densely dotted', 'hub, v2.0.0 warm'),
        ('chain-negative', 'v2.0.0', 'cold', 'vermilion', 'square*', 'solid', 'chain, v2.0.0'),
        ('cycle', 'v2.0.0', 'cold', 'orange', 'x', 'dashed', 'cycle, v2.0.0'),
    ]
    for shape, spec, metric, colour, mark, dash, _ in series:
        points = [(n, value(ix[('graph', f'{shape}-{n}', spec)], f'{metric}_median_ms'))
                  for n in sizes if ('graph', f'{shape}-{n}', spec) in ix]
        ax2.line(points, colour, mark=mark, dash=dash)
    body += ax2.out
    body.append('\\node[anchor=west, font=\\small\\bfseries] at (8.2,5.0) {(b) Graphs (experiment F)};')
    body += legend([(c, m, d, l) for _, _, _, c, m, d, l in series], 9.4, -1.25, columns=2, column_width=3.3)

    # (c) Nodes visited by the search (instrumented build), against n.
    ax3 = Axis(6.6, 3.6, (25, 1600), (10, 10 ** 7), x_log=True, y_log=True, origin=(1.0, -7.9))
    ax3.frame(sizes, log_ticks(10, 10 ** 7), x_label='type parameters in the graph, $n$',
              y_label='nodes dequeued (one lint)', x_tick_labels=[str(s) for s in sizes])
    ref = [(n, n) for n in sizes]
    ref2 = [(n, n * n) for n in sizes]
    ax3.line(ref, 'grey', mark=None, dash='dashed', width=0.5)
    ax3.line(ref2, 'grey', mark=None, dash='dotted', width=0.5)
    ax3.text(1600, 1600, '$n$', anchor='south east', font='\\scriptsize')
    ax3.text(1100, 1600 * 1600, '$n^2$', anchor='south east', font='\\scriptsize')
    for shape, colour, mark in [('hub', 'blue', '*'), ('chain-negative', 'vermilion', 'square*'), ('cycle', 'orange', 'x')]:
        points = [(n, float(counters[f'{shape}-{n}']['visited'])) for n in sizes if f'{shape}-{n}' in counters]
        ax3.line(points, colour, mark=mark)
    body += ax3.out
    body.append('\\node[anchor=west, font=\\small\\bfseries] at (-0.2,-3.7) {(c) Search work in v2.0.0 (instrumented build)};')
    body += legend([('blue', '*', 'solid', 'hub'), ('vermilion', 'square*', 'solid', 'chain (negative)'),
                    ('orange', 'x', 'solid', 'cycle'), ('grey', None, 'dashed', 'reference $n$'),
                    ('grey', None, 'dotted', 'reference $n^2$')], 9.4, -4.7, columns=1, column_width=3.3)
    write('fig09-runtime-depth', body,
          'Figure 9. results/processed/benchmarks.csv (suites depth and graph: medians, error bars p25-p75)\n'
          'and results/processed/benchmark-counters.csv (graph suite, visited nodes of v2.0.0-counters).')


# --------------------------------------------------------------------------
# Figure 10: cold against warm lints, and the first lint of a fresh process.
def cold_warm(write):
    data = rows('benchmarks.csv')
    ix = index(data)
    scenarios = []
    for r in data:
        if r['suite'] == 'synthetic' and r['scenario'] not in scenarios:
            scenarios.append(r['scenario'])
    body = []
    row = 0.36
    height = len(scenarios) * row
    ax = Axis(7.0, height, (10, 1000), (0, len(scenarios)), x_log=True, origin=(3.4, 0))
    ax.frame([10, 100, 1000], [], x_label='lint of one program, median ms (log scale)', grid=False)
    for t in [20, 30, 50, 200, 300, 500]:
        ax.out.append(f'\\draw[black!10, line width=0.3pt] ({fmt(ax.x(t))},0) -- ({fmt(ax.x(t))},{fmt(height)});')
    for t in [10, 100, 1000]:
        ax.out.append(f'\\draw[black!20, line width=0.3pt] ({fmt(ax.x(t))},0) -- ({fmt(ax.x(t))},{fmt(height)});')
    marks = [('empty', 'cold', 'grey', 'o'), ('v1.2.0', 'cold', 'orange', 'pentagon*'), ('v1.2.0', 'warm', 'orange', 'pentagon'),
             ('v2.0.0', 'cold', 'blue', '*'), ('v2.0.0', 'warm', 'blue', 'o')]
    for i, name in enumerate(reversed(scenarios)):
        y = i + 0.5
        ax.out.append(f'\\node[anchor=east, font=\\scriptsize] at ({fmt(ax.ox - 0.1)},{fmt(ax.y(y))}) {{{name}}};')
        cold2, warm2 = (value(ix[('synthetic', name, 'v2.0.0')], f'{m}_median_ms') for m in ('cold', 'warm'))
        ax.out.append(f'\\draw[figblue!50, line width=0.6pt] ({fmt(ax.x(cold2))},{fmt(ax.y(y))}) -- ({fmt(ax.x(warm2))},{fmt(ax.y(y))});')
        for spec, metric, colour, mark in marks:
            v = value(ix[('synthetic', name, spec)], f'{metric}_median_ms')
            ax.line([(v, y)], colour, mark=mark, mark_size=1.6)
    body += ax.out
    body.append(f'\\node[anchor=west, font=\\small\\bfseries] at (-0.2,{fmt(height + 0.35)}) {{(a) New program (cold) and the same program again (warm)}};')
    body += legend([('grey', 'o', None, 'no rule, cold'), ('orange', 'pentagon*', None, 'v1.2.0 (no cache), cold'),
                    ('orange', 'pentagon', None, 'v1.2.0, warm'), ('blue', '*', None, 'v2.0.0, cold'),
                    ('blue', 'o', None, 'v2.0.0, warm')], 0.2, -1.2, columns=2, column_width=4.8)

    # (b) Fresh processes.
    cold = rows('coldstart.csv')
    variants = []
    for r in cold:
        if r['variant'] not in variants:
            variants.append(r['variant'])
    cs = {(r['scenario'], r['variant']): r for r in cold}
    names = []
    for r in cold:
        if r['scenario'] not in names:
            names.append(r['scenario'])
    group = len(variants) * 0.34 + 0.5
    ax2 = Axis(group * len(names), 4.2, (0, group * len(names)), (0, 100), origin=(12.0, height - 4.2))
    ax2.frame([], [0, 20, 40, 60, 80, 100], y_label='median ms', grid=True)
    colours = {'empty': 'grey', 'baseline': 'black', 'v1.3.0': 'purple', 'v2.0.0': 'blue', 'v2.0.0-allfixes': 'vermilion'}
    for g, name in enumerate(names):
        for k, variant in enumerate(variants):
            r = cs[(name, variant)]
            x = g * group + 0.25 + k * 0.34
            ax2.bar(x, x + 0.16, 0, float(r['first_median_ms']), colours.get(variant, 'grey'))
            ax2.bar(x + 0.16, x + 0.32, 0, float(r['second_median_ms']), colours.get(variant, 'grey'), pattern=True)
        ax2.out.append(f'\\node[anchor=north, font=\\scriptsize] at ({fmt(ax2.ox + g * group + group / 2)},{fmt(ax2.oy - 0.1)}) {{{name}}};')
    body += ax2.out
    body.append(f'\\node[anchor=west, font=\\small\\bfseries] at (11.0,{fmt(height + 0.35)}) {{(b) Fresh processes (15 each)}};')
    body += legend([(colours[v], 'box', None, label_of(v)) for v in variants], 12.0, height - 5.15, columns=1, column_width=3.2,
                   row_height=0.36)
    body.append(f'\\node[anchor=north west, text width=4.3cm, font=\\scriptsize, align=left] at (12.0,{fmt(height - 7.1)}) '
                '{Solid: first lint in the process; light: second lint, same process and program.};')
    write('fig10-cold-warm', body,
          'Figure 10. results/processed/benchmarks.csv (synthetic suite, cold and warm medians) and\n'
          'results/processed/coldstart.csv (first and second lint of 15 fresh processes per variant).')


# --------------------------------------------------------------------------
# Figure 11: allocation, retained heap and release of programs.
def memory(write):
    ix = index(rows('benchmarks.csv'))
    scenarios = ['distinct-generics', 'mutual-recursion', 'long-cycles', 'cross-file-forwarding', 'inferred-returns',
                 'trailing-with-bodies', 'trailing-parameters']
    variants = ['empty', 'baseline', 'v1.0.0', 'v1.1.0', 'v1.2.0', 'v1.3.0', 'v2.0.0', 'v2.0.0-allfixes']
    colours = {'empty': 'grey', 'baseline': 'black', 'v1.0.0': 'sky', 'v1.1.0': 'green', 'v1.2.0': 'orange',
               'v1.3.0': 'purple', 'v2.0.0': 'blue', 'v2.0.0-allfixes': 'vermilion'}
    body = []
    bar = 0.13
    group = len(variants) * bar + 0.3
    width = group * len(scenarios)

    def grouped(origin, y_range, y_ticks, key, y_label, title):
        ax = Axis(width, 3.4, (0, width), y_range, origin=origin)
        ax.frame([], y_ticks, y_label=y_label, grid=True)
        for g, name in enumerate(scenarios):
            for k, v in enumerate(variants):
                r = ix[('synthetic', name, v)]
                x = g * group + 0.15 + k * bar
                ax.bar(x, x + bar, 0, float(r[key]), colours[v])
            ax.out.append(f'\\node[anchor=north east, rotate=25, font=\\scriptsize, inner sep=1pt] at ({fmt(ax.ox + g * group + group - 0.1)},{fmt(ax.oy - 0.08)}) {{{name}}};')
        body.extend(ax.out)
        body.append(f'\\node[anchor=west, font=\\small\\bfseries] at ({fmt(origin[0] - 1.2)},{fmt(origin[1] + 3.85)}) {{{title}}};')

    grouped((1.2, 0), (0, 60), [0, 10, 20, 30, 40, 50, 60], 'allocated_median_mb', 'MB allocated, median',
            '(a) Bytes allocated during the cold lint')
    grouped((1.2, -6.0), (-0.5, 3.5), [-0.5, 0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5], 'retained_median_mb', 'MB retained, median',
            '(b) Heap retained after a full GC, program alive')
    body += legend([(colours[v], 'box', None, label_of(v)) for v in variants], 1.2, -8.3, columns=4, column_width=3.2,
                   row_height=0.38)

    # (c) Release: heap after the program is dropped and ESLint's last file replaced.
    mem = rows('memory.csv')
    names = ['multi-file', 'lib-types', 'deep-chain-negative']
    mx = {(r['scenario'], r['variant']): r for r in mem}
    rel_variants = [v for v in variants if v != 'empty' and (names[0], v) in mx]
    rgroup = len(rel_variants) * bar + 0.3
    ax = Axis(rgroup * len(names), 3.4, (0, rgroup * len(names)), (0, 2), origin=(width + 2.9, 0))
    ax.frame([], [0, 0.5, 1, 1.5, 2], y_label='MB after the flush', grid=True)
    for g, name in enumerate(names):
        for k, v in enumerate(rel_variants):
            r = mx[(name, v)]
            x = g * rgroup + 0.15 + k * bar
            ax.bar(x, x + bar, 0, float(r['heap_after_flush_mb']), colours[v])
            if r['collected_after_flush'] != r['programs']:
                ax.out.append(f"\\node[anchor=south, rotate=90, inner sep=1pt, font=\\tiny] at ({fmt(ax.ox + x + bar / 2)},{fmt(ax.y(float(r['heap_after_flush_mb']) + 0.05))}) {{{r['collected_after_flush']}/{r['programs']}}};")
        ax.out.append(f'\\node[anchor=north east, rotate=25, font=\\scriptsize, inner sep=1pt] at ({fmt(ax.ox + g * rgroup + rgroup - 0.1)},{fmt(ax.oy - 0.08)}) {{{name}}};')
    body += ax.out
    body.append(f'\\node[anchor=west, font=\\small\\bfseries] at ({fmt(width + 1.7)},3.85) {{(c) After release}};')
    body.append(f'\\node[anchor=north west, text width=4.2cm, font=\\scriptsize, align=left] at ({fmt(width + 1.9)},-2.2) '
                '{10 programs per variant, one process. Every program was collected after the flush except one in the '
                'recorded v2.0.0 multi-file run (marked 9/10), which did not recur in three repeated runs '
                '(results/raw/\\allowbreak benchmarks/\\allowbreak memory-recheck).};')
    write('fig11-memory', body,
          'Figure 11. results/processed/benchmarks.csv (synthetic suite: allocatedMB, retainedMB medians) and\n'
          'results/processed/memory.csv (memory-release.mts, heap after the flush, programs collected).')


def main(write, load):
    runtime_scaling(write)
    cold_warm(write)
    memory(write)
