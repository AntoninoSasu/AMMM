"""Create figures for the small-instance BRKGA parameter study."""
import csv
import statistics
from collections import defaultdict
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from Heuristics.datParser import DATParser
from Heuristics.validateInputDataP2 import ValidateInputData
from Heuristics.problem.instance import Instance
from Heuristics.solvers.solver_Greedy import Solver_Greedy

ROOT = Path('results/brkga_grid_small_45s')
OUT = ROOT / 'figures'
OUT.mkdir(parents=True, exist_ok=True)
with (ROOT / 'runs.csv').open(newline='') as f: runs = list(csv.DictReader(f))
with (ROOT / 'summary.csv').open(newline='') as f: summary = list(csv.DictReader(f))
keys = ('IndividualsMultiplier', 'eliteProp', 'mutantProp', 'inheritanceProb')
if len(summary) < 8: raise ValueError('Expected at least eight configurations.')
winning = tuple(summary[0][k] for k in keys)
groups = defaultdict(list)
for r in runs:
    if r['feasible'] == 'True': groups[(tuple(r[k] for k in keys), Path(r['instance']).stem)].append(float(r['objective']))
instances = sorted({Path(r['instance']).stem for r in runs})
if len(instances) != 2 or any(len(groups[(winning, inst)]) != 3 for inst in instances):
    raise ValueError('Expected two instances with three feasible winner runs each.')
colors = {'ink':'#192943', 'muted':'#5a6b80', 'blue':'#3568c0', 'teal':'#168b85', 'orange':'#d28b36', 'grid':'#dbe3ec', 'faint':'#f1f5fb'}
fontpath=Path('/System/Library/Fonts/Supplemental')
def font(n,bold=False): return ImageFont.truetype(str(fontpath/('Arial Bold.ttf' if bold else 'Arial.ttf')),n)
def image(title,subtitle):
    im=Image.new('RGB',(2400,1500),'white'); d=ImageDraw.Draw(im)
    d.text((110,65),title,font=font(62,True),fill=colors['ink'])
    d.text((110,155),subtitle,font=font(32),fill=colors['muted'])
    return im,d

# Baseline comes from the same greedy method used by Main before BRKGA.
c=DATParser.parse('config/config.dat'); c.verbose=False; c.localSearch=False
base={}
for name in instances:
    path=f'../InstanceGeneratorP2/output/{name}.dat'
    data=DATParser.parse(path); ValidateInputData.validate(data)
    base[name]=Solver_Greedy(c,Instance(c,data)).solve(solver='Greedy',localSearch=False).getFitness()
im,d=image('Winning configuration vs greedy', 'Maximum CPU load on each instance; lower is better')
left,top,right,bottom=260,310,2180,1100
for v in [0,.2,.4,.6,.8,1]:
    y=bottom-(bottom-top)*v; d.line((left,y,right,y),fill=colors['grid'],width=3)
    d.text((left-25,y),f'{v:.0%}',font=font(30),fill=colors['muted'],anchor='rm')
d.line((left,top,left,bottom,right,bottom),fill=colors['ink'],width=3)
for i,name in enumerate(instances):
    center=740+i*920; values=groups[(winning,name)]; avg=statistics.mean(values)
    for dx,value,color,label in [(-165,base[name],colors['blue'],'Greedy'),(165,avg,colors['teal'],'BRKGA mean')]:
        x=center+dx; y=bottom-(bottom-top)*value
        d.rectangle((x-120,y,x+120,bottom),fill=color)
        d.text((x,y-20),f'{value:.2%}',font=font(38,True),fill=colors['ink'],anchor='mb')
        d.text((x,bottom+25),label,font=font(29),fill=colors['muted'],anchor='mt')
    d.text((center,bottom+82),name,font=font(38,True),fill=colors['ink'],anchor='mt')
d.text((110,1280),'BRKGA bars average three 45-second runs; greedy is the initial solution.',font=font(30),fill=colors['muted'])
d.text((110,1330),'Winner: population multiplier 2.0, elite 0.3, mutants 0.2, inheritance 0.6.',font=font(30),fill=colors['muted'])
im.save(OUT/'01_greedy_vs_brkga.png',dpi=(200,200))

# Split by instance so that variation is not conflated with instance difficulty.
im,d=image('Top configurations by instance', 'Points show the mean of three runs; short lines show the observed minimum and maximum')
d.text((110,230),'Parameters: population multiplier / elite / mutants / inheritance',font=font(29),fill=colors['muted'])
lohi=[(.70,.75),(.63,.68)]; spans=[(850,1450),(1680,2280)]; top=390; step=105
for j,name in enumerate(instances):
    x0,x1=spans[j]; lo,hi=lohi[j]
    d.text(((x0+x1)/2,305),name,font=font(36,True),fill=colors['ink'],anchor='mm')
    for n in range(6):
        value=lo+(hi-lo)*n/5; x=x0+(x1-x0)*n/5
        d.line((x,350,x,top+7*step+35),fill=colors['grid'],width=2)
        d.text((x,top+7*step+60),f'{value:.2f}',font=font(26),fill=colors['muted'],anchor='mt')
for i,row in enumerate(summary[:8]):
    y=top+i*step; key=tuple(row[k] for k in keys)
    if i==0: d.rounded_rectangle((90,y-43,2300,y+43),radius=8,fill=colors['faint'])
    d.text((120,y),f'{i+1}',font=font(32,True),fill=colors['ink'],anchor='lm')
    d.text((190,y),' / '.join(key),font=font(32,i==0),fill=colors['ink'],anchor='lm')
    for j,name in enumerate(instances):
        values=groups[(key,name)]; lo,hi=lohi[j]; x0,x1=spans[j]
        if not values or min(values)<lo or max(values)>hi: raise ValueError('Plot range does not cover all runs')
        pos=lambda v: x0+(v-lo)/(hi-lo)*(x1-x0)
        col=colors['teal'] if i==0 else colors['blue']
        d.line((pos(min(values)),y,pos(max(values)),y),fill=col,width=7)
        x=pos(statistics.mean(values)); d.ellipse((x-11,y-11,x+11,y+11),fill=col)
d.text((110,1370),'Top eight ranked by overall mean. Axes are truncated to show small differences; lower is better.',font=font(29),fill=colors['muted'])
im.save(OUT/'02_top_configurations.png',dpi=(200,200))
print('Created figures in', OUT)
