"""Write portable SVG plots for a completed BRKGA benchmark using only the standard library."""
import html
import math
import statistics
from collections import defaultdict
from pathlib import Path


def write_plots(rows, output):
    figures = Path(output) / 'figures'
    figures.mkdir(parents=True, exist_ok=True)
    specifications = [
        ('objective', 'Solution quality by instance size', 'Maximum CPU load (lower is better)', 'quality.svg'),
        ('generations', 'Completed generations by instance size', 'Completed generations', 'generations.svg'),
        ('total_solve_seconds', 'Solve time by instance size', 'Total solve time (seconds)', 'solve_time.svg'),
    ]
    sizes = sorted({(int(r['tasks']), r['size']) for r in rows if r.get('tasks') not in ('', None)})
    for key, title, ylabel, filename in specifications:
        grouped = defaultdict(list)
        for row in rows:
            if row.get('tasks') in ('', None) or row.get(key) in ('', None):
                continue
            if key == 'objective' and row.get('status') != 'feasible':
                continue
            if row.get('status') == 'error':
                continue
            grouped[(int(row['tasks']), row['size'])].append(float(row[key]))
        if not grouped:
            continue
        ceiling = 1.0 if key == 'objective' else max(max(v) for v in grouped.values()) * 1.15
        ceiling = ceiling or 1.0
        left, right, top, bottom = 150, 1110, 170, 680
        svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="850" viewBox="0 0 1200 850">',
               '<rect width="1200" height="850" fill="white"/>',
               f'<text x="80" y="60" font-family="Arial" font-size="30" font-weight="bold" fill="#192943">{html.escape(title)}</text>',
               f'<text x="80" y="105" font-family="Arial" font-size="19" fill="#52647b">{html.escape(ylabel)}; dots are individual instances and the line connects group means.</text>']
        for i in range(6):
            value = ceiling * i / 5
            y = bottom - (bottom-top)*i/5
            label = f'{value:.2f}' if key == 'objective' else f'{value:.0f}'
            svg += [f'<line x1="{left}" x2="{right}" y1="{y:.1f}" y2="{y:.1f}" stroke="#dce4ee"/>',
                    f'<text x="{left-12}" y="{y+6:.1f}" text-anchor="end" font-family="Arial" font-size="17" fill="#52647b">{label}</text>']
        svg.append(f'<path d="M {left} {top} V {bottom} H {right}" fill="none" stroke="#192943" stroke-width="2"/>')
        means=[]
        for idx, group in enumerate(sizes):
            x=left+(idx+0.5)*(right-left)/len(sizes)
            svg.append(f'<text x="{x:.1f}" y="{bottom+35}" text-anchor="middle" font-family="Arial" font-size="19" fill="#192943">{group[0]} tasks</text>')
            vals=grouped.get(group,[])
            svg.append(f'<text x="{x:.1f}" y="{bottom+58}" text-anchor="middle" font-family="Arial" font-size="15" fill="#52647b">{html.escape(group[1])} (n={len(vals)})</text>')
            if not vals:
                continue
            for j,value in enumerate(vals):
                dx=(j-(len(vals)-1)/2)*15
                y=bottom-(bottom-top)*value/ceiling
                svg.append(f'<circle cx="{x+dx:.1f}" cy="{y:.1f}" r="6" fill="#3568c0"/>')
            mean=statistics.mean(vals)
            y=bottom-(bottom-top)*mean/ceiling
            means.append((idx,x,y))
        for a,b in zip(means,means[1:]):
            if b[0]==a[0]+1:
                svg.append(f'<line x1="{a[1]:.1f}" y1="{a[2]:.1f}" x2="{b[1]:.1f}" y2="{b[2]:.1f}" stroke="#087d75" stroke-width="3"/>')
        for _,x,y in means:
            svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#087d75"/>')
        note = ('Only feasible solutions are included; see runs.csv for failures.' if key == 'objective'
                else 'Wall time includes greedy initialization; BRKGA-only time is saved in runs.csv.' if key == 'total_solve_seconds'
                else 'Partial generations are not counted. The BRKGA time limit is per instance.')
        svg.append(f'<text x="80" y="805" font-family="Arial" font-size="17" fill="#52647b">{html.escape(note)}</text></svg>')
        (figures / filename).write_text('\n'.join(svg))
