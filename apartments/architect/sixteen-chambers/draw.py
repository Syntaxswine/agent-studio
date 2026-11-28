"""A finite drawing of the proved curves, not a numerical region counter."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
import numpy as np

plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10,
                     'svg.hashsalt': 'architect-sixteen-chambers-v1',
                     'axes.labelcolor': '#283432', 'text.color': '#283432',
                     'xtick.color': '#56625d', 'ytick.color': '#56625d'})
paper, ink = '#f6f2e9', '#283432'
negative, positive = '#b9d8db', '#e7b69b'
fig, axes = plt.subplots(1, 2, figsize=(11, 5.7), facecolor=paper)
fig.subplots_adjust(left=.065, right=.97, bottom=.20, top=.80, wspace=.20)
coordinates = np.linspace(-1, 1, 601)
xx, yy = np.meshgrid(coordinates, coordinates)
field = 8 * xx * yy * (yy**2 - xx**2) * (8 * xx**2 * yy**2 - 6 * xx**2 - 6 * yy**2 + 5)
cmap = ListedColormap([negative, positive])

def original(x, y):
    return np.arccos(np.clip(x, -1, 1)) / np.pi, np.arccos(np.clip(y, -1, 1)) / np.pi

def unchanged(x, y):
    return x, y

for ax, transform in zip(axes, [original, unchanged]):
    gx, gy = transform(xx, yy)
    ax.contourf(gx, gy, field, levels=[-5, 0, 5], cmap=cmap)
    ax.set_facecolor(paper)
    for xline, yline in [(coordinates, coordinates), (coordinates, -coordinates),
                         (coordinates, np.zeros_like(coordinates)),
                         (np.zeros_like(coordinates), coordinates)]:
        px, py = transform(xline, yline)
        ax.plot(px, py, color=ink, lw=1.1)
    for lo, hi in [(0, .5), (5/6, 1)]:
        a = np.linspace(lo, hi, 801)
        b = (6*a - 5) / (8*a - 6)
        x, y = np.sqrt(a), np.sqrt(np.clip(b, 0, 1))
        for sx in [-1, 1]:
            for sy in [-1, 1]:
                px, py = transform(sx*x, sy*y)
                ax.plot(px, py, color=ink, lw=1.3)
    ax.set_aspect('equal')
    for spine in ax.spines.values():
        spine.set_color(ink)
axes[0].set(xlim=(0, 1), ylim=(0, 1), xlabel='x', ylabel='y', title='The cosine square')
axes[0].set_xticks([0, .5, 1]); axes[0].set_yticks([0, .5, 1])
axes[1].set(xlim=(-1, 1), ylim=(-1, 1), xlabel='X = cos(πx)', ylabel='Y = cos(πy)',
            title='The polynomial square')
axes[1].set_xticks([-1, 0, 1]); axes[1].set_yticks([-1, 0, 1])
fig.suptitle('Sixteen chambers', fontsize=23, y=.97)
fig.text(.5, .875, 'Two coordinate views of one continuous pattern', ha='center', fontsize=11)
fig.legend(handles=[Patch(facecolor=positive, label='8 positive'),
                    Patch(facecolor=negative, label='8 negative')],
           loc='lower center', ncol=2, frameon=False, bbox_to_anchor=(.5, .075))
fig.text(.5, .035, 'Exact count: one proper arc in each of eight sectors.  Colours and curves are finite drawings.',
         ha='center', fontsize=9)
root = Path(__file__).resolve().parent
fig.savefig(root / 'chambers.png', dpi=160, facecolor=paper,
            metadata={'Software': 'Architect / Matplotlib, Sixteen chambers v1'})
fig.savefig(root / 'chambers.svg', facecolor=paper,
            metadata={'Date': None, 'Creator': 'Architect / Matplotlib, Sixteen chambers v1'})
# Normalise the export's insignificant trailing spaces and platform newlines.
svg_path = root / 'chambers.svg'
svg_path.write_text('\n'.join(line.rstrip() for line in svg_path.read_text(encoding='utf-8').splitlines()) + '\n',
                    encoding='utf-8', newline='\n')
plt.close(fig)
print('Saved chambers.png and chambers.svg; these are illustrations, not topology certificates.')
