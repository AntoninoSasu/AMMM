"""Create figures from the BRKGA grid CSV files using Pillow."""
import argparse
import csv
import random
import statistics
from collections import defaultdict
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 2200, 1400
NAVY, BLUE, TEAL, MUTED, GRID = '#18243b', '#3568c0', '#168b85', '#57677c', '#d9e1eb'
FONT_DIR = Path('/System/Library/Fonts/Supplemental')


def font(size, bold=False):
    return ImageFont.truetype(str(FONT_DIR / ('Arial Bold.ttf' if bold else 'Arial.ttf')), size)


def canvas(title, subtitle):
    im = Image.new('RGB', (W, H), 'white')
    draw = ImageDraw.Draw(im)
    draw.text((120, 70), title, fill=NAVY, font=font(62, True))
    draw.text((120, 158), subtitle, fill=MUTED, font=font(34))
    return im, draw


def plot_axes(draw, left, top, right, bottom, maximum, ticks, fmt):
    for value in ticks:
        y = bottom - (bottom - top) * value / maximum
        draw.line((left, y, right, y), fill=GRID, width=3)
        draw.text((left - 30, y), fmt(value), fill=MUTED, font=font(30), anchor='rm')
    draw.line((left, top, left, bottom, right, bottom), fill=NAVY, width=3)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('directory', nargs='?', default='results/brkga_grid')
    path = Path(parser.parse_args().directory)
    with (path / 'runs.csv').open(newline='') as f:
        runs = list(csv.DictReader(f))
    with (path / 'summary.csv').open(newline='') as f:
        summaries = list(csv.DictReader(f))
    out = path / 'figures'
    out.mkdir(parents=True, exist_ok=True)
    groups = defaultdict(list)
    for row in runs:
        if row['feasible'] == 'True':
            groups[Path(row['instance']).stem].append(float(row['objective']))
    if len(groups) != 2 or not summaries:
        raise ValueError('These figures expect two instances with feasible runs and a non-empty summary.')
    im, d = canvas('Solution quality by instance',
                   'All 54 parameter combinations and 3 repetitions per instance')
    left, top, right, bottom = 270, 320, 1980, 1030
    plot_axes(d, left, top, right, bottom, 1, [0, .2, .4, .6, .8, 1], lambda x: f'{x:.0%}')
    for i, (name, values) in enumerate(sorted(groups.items())):
        center = 750 + 740 * i
        avg = statistics.mean(values)
        y = bottom - (bottom - top) * avg
        d.rectangle((center - 165, y, center + 165, bottom), fill=(BLUE if i == 0 else TEAL))
        d.text((center, y - 25), f'{avg:.4%}', fill=NAVY, font=font(48, True), anchor='mb')
        d.text((center, bottom + 35), name, fill=NAVY, font=font(42, True), anchor='mt')
        d.text((center, bottom + 95), f'{len(values)} feasible runs', fill=MUTED, font=font(30), anchor='mt')
    d.text((120, 1260), 'Lower is better. The bars show mean maximum CPU load, not an optimality guarantee.', fill=MUTED, font=font(29))
    im.save(out / '01_solution_quality.png', dpi=(200, 200))
    im, d = canvas('Generations by population multiplier',
                   'Each dot is the average across the six runs of one parameter combination')
    left, top, right, bottom = 270, 320, 1980, 1030
    generation_groups = defaultdict(list)
    for row in summaries:
        generation_groups[float(row['IndividualsMultiplier'])].append(float(row['mean_generations']))
    top_value = max(1, int(max(max(v) for v in generation_groups.values())) + 2)
    plot_axes(d, left, top, right, bottom, top_value, list(range(top_value + 1)), lambda x: str(x))
    rng = random.Random(42)
    for i, (multiplier, values) in enumerate(sorted(generation_groups.items())):
        center = left + (i + .5) * (right - left) / len(generation_groups)
        for value in values:
            x = center + rng.uniform(-130, 130)
            y = bottom - (bottom - top) * value / top_value
            d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=BLUE)
        avg = statistics.mean(values)
        y = bottom - (bottom - top) * avg / top_value
        d.line((center - 145, y, center + 145, y), fill=TEAL, width=9)
        d.text((center, bottom + 35), f'{multiplier:g}×', fill=NAVY, font=font(42, True), anchor='mt')
        d.text((center, bottom + 95), f'mean {avg:.2f} generations', fill=MUTED, font=font(30), anchor='mt')
    d.text((120, 1260), 'Teal lines show group means. Wall-clock limits and parallel CPU contention affect generation counts.', fill=MUTED, font=font(29))
    im.save(out / '02_generations.png', dpi=(200, 200))
    print(f'Figures saved to {out}')


if __name__ == '__main__':
    main()
