"""Plot the variation of configuration means across each BRKGA parameter."""
import csv
import random
import statistics
from collections import defaultdict
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

source = Path('results/brkga_grid_small_45s/summary.csv')
output = source.parent / 'figures' / '03_parameter_variation.png'
with source.open(newline='') as f:
    rows = list(csv.DictReader(f))
rows = [r for r in rows if int(r['failed_runs']) == 0 and r['mean_objective']]
if not rows:
    raise ValueError('No fully feasible configurations found.')
fields = [('IndividualsMultiplier', 'Population multiplier'), ('eliteProp', 'Elite proportion'),
          ('mutantProp', 'Mutant proportion'), ('inheritanceProb', 'Inheritance probability')]
values = [float(r['mean_objective']) for r in rows]
lo = (int(min(values) * 1000) - 1) / 1000
hi = (int(max(values) * 1000) + 2) / 1000
if hi <= lo: raise ValueError('The plotted objective range must be non-zero.')
W,H=2400,1900
im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
fontpath=Path('/System/Library/Fonts/Supplemental')
def font(n,bold=False): return ImageFont.truetype(str(fontpath/('Arial Bold.ttf' if bold else 'Arial.ttf')),n)
ink='#192943'; muted='#586a80'; grid='#dce4ee'; blue='#3568c0'; teal='#087d75'
d.text((110,65),'Solution quality across BRKGA parameters',font=font(64,True),fill=ink)
d.text((110,155),'Each blue dot is one parameter combination; lower objective is better.',font=font(34),fill=muted)
d.ellipse((112,220,136,244),fill=blue); d.text((155,212),'Combination mean (6 runs)',font=font(30),fill=muted)
d.line((650,232,720,232),fill=teal,width=8); d.text((740,212),'Mean across combinations',font=font(30),fill=muted)
randomizer=random.Random(23)
for i,(field,title) in enumerate(fields):
    col=i%2; row=i//2
    xleft=140+col*1160; ytop=310+row*680; width=1000; height=475
    d.text((xleft,ytop),title,font=font(40,True),fill=ink)
    x0=xleft+115; x1=xleft+width; y0=ytop+85; y1=ytop+height
    groups=defaultdict(list)
    for r in rows: groups[float(r[field])].append(float(r['mean_objective']))
    for n in range(6):
        val=lo+(hi-lo)*n/5; y=y1-(y1-y0)*n/5
        d.line((x0,y,x1,y),fill=grid,width=2)
        d.text((x0-18,y),f'{val:.3f}',font=font(25),fill=muted,anchor='rm')
    d.line((x0,y0,x0,y1,x1,y1),fill=ink,width=2)
    for j,(value,points) in enumerate(sorted(groups.items())):
        cx=x0+(j+.5)*(x1-x0)/len(groups)
        for p in points:
            x=cx+randomizer.uniform(-50,50); y=y1-(y1-y0)*(p-lo)/(hi-lo)
            d.ellipse((x-6,y-6,x+6,y+6),fill=blue)
        avg=statistics.mean(points); y=y1-(y1-y0)*(avg-lo)/(hi-lo)
        d.line((cx-60,y,cx+60,y),fill=teal,width=7)
        d.text((cx,y1+20),f'{value:g}',font=font(30,True),fill=ink,anchor='mt')
        d.text((cx,y1+60),f'n={len(points)}',font=font(24),fill=muted,anchor='mt')
d.text((110,1740),'Each dot averages 3 runs on each of 2 instances. Other parameters vary within each group.',font=font(30),fill=muted)
d.text((110,1790),'Vertical axes are truncated. These are associations in the tested grid, not isolated causal effects.',font=font(30),fill=muted)
output.parent.mkdir(parents=True,exist_ok=True)
im.save(output,dpi=(200,200)); print(output)
