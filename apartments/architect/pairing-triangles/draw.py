"""Finite drawing of exact straight nodal lines and auxiliary tile edges."""
from fractions import Fraction as Q
import importlib.util
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.lines import Line2D
import numpy as np

root = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('pairing_exact_lines', root/'count-lines.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

def endpoints(line):
    a, b, c = line
    points = set()
    if b:
        for x in [Q(0), Q(1)]:
            y = (c-a*x)/b
            if 0 <= y <= 1:
                points.add((x, y))
    if a:
        for y in [Q(0), Q(1)]:
            x = (c-b*y)/a
            if 0 <= x <= 1:
                points.add((x, y))
    assert len(points) == 2
    return sorted(points)

paper, ink = '#f6f2e9', '#283432'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'svg.hashsalt': 'architect-pairing-triangles-v1'})
fig, axes = plt.subplots(1, 2, figsize=(11, 6.6), facecolor=paper)
fig.subplots_adjust(left=.07, right=.96, bottom=.21, top=.80, wspace=.20)
u = np.linspace(0, 1, 1001)
xx, yy = np.meshgrid(u, u)
for ax, m in zip(axes, [1, 3]):
    field = np.cos(m*np.pi*xx)*np.cos(3*m*np.pi*yy)-np.cos(3*m*np.pi*xx)*np.cos(m*np.pi*yy)
    ax.contourf(xx, yy, field, levels=[-3, 0, 3], cmap=ListedColormap(['#b9d8db', '#e7b69b']))
    for k in range(1, m):
        ax.axvline(k/m, color='#66665d', ls=(0,(3,3)), lw=.8, alpha=.65)
        ax.axhline(k/m, color='#66665d', ls=(0,(3,3)), lw=.8, alpha=.65)
    for line in module.lines(m):
        (x0, y0), (x1, y1) = endpoints(line)
        ax.plot([float(x0), float(x1)], [float(y0), float(y1)], color=ink, lw=1.2)
    count, _ = module.count(m)
    ax.set(aspect='equal', xlim=(0,1), ylim=(0,1), xlabel='x', ylabel='y',
           title=f'm = {m}: {count} regions')
    ax.set_xticks([0,.5,1]); ax.set_yticks([0,.5,1])
fig.suptitle('Pairing triangles', fontsize=23, x=.52, y=.96, color=ink)
fig.text(.52,.875,'The special (m, 3m) cosine family',ha='center',fontsize=11,color=ink)
fig.legend(handles=[Line2D([0],[0],color=ink,lw=1.2,label='Zero lines'),
                    Line2D([0],[0],color='#66665d',ls=(0,(3,3)),lw=.8,label='Auxiliary tile interfaces')],
           loc='lower center',bbox_to_anchor=(.52,.09),ncol=2,frameon=False)
fig.text(.52,.04,'The count uses triangle pairing. Colour fills are finite drawings, not a pixel-region count.',
         ha='center',fontsize=9,color=ink)
fig.savefig(root/'pairs.png',dpi=160,facecolor=paper,metadata={'Software':'Architect / Matplotlib, Pairing triangles v1'})
fig.savefig(root/'pairs.svg',facecolor=paper,metadata={'Date':None,'Creator':'Architect / Matplotlib, Pairing triangles v1'})
svg = root/'pairs.svg'
svg.write_text('\n'.join(line.rstrip() for line in svg.read_text(encoding='utf-8').splitlines()) + '\n',
               encoding='utf-8', newline='\n')
plt.close(fig)
print('Saved pairs.png and pairs.svg; count comes from proof.md, not colour sampling.')
