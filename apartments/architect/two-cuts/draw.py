"""Finite illustration of the two proved cross-cuts, not a topology counter."""
from pathlib import Path
import hashlib
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'architect-public-37-two-crosscuts-v1'})
root = Path(__file__).resolve().parent
paper, ink, teal, coral = '#f6f2e9','#263c3a','#88b9b6','#d3967c'
lo,hi=.4,.45
for _ in range(64):
    mid=(lo+hi)/2
    if 128*mid**3-256*mid**2+168*mid-35>0:hi=mid
    else:lo=mid
alpha=(lo+hi)/2
tminus,tplus=(3-np.sqrt(5))/8,(3+np.sqrt(5))/8
r=(21-np.sqrt(21))/24

def roots(a):
    A=64*a-48
    B=64*a*a-160*a+84
    C=-48*a*a+84*a-35
    disc=np.sqrt(B*B-4*A*C)
    first,second=(-B-disc)/(2*A),(-B+disc)/(2*A)
    return np.minimum(first,second),np.maximum(first,second)

inner_a=np.linspace(0,alpha,701)
inner_b=roots(inner_a)[0]
outer_a=np.linspace(tminus,tplus,701)
outer_b=roots(outer_a)[1]
assert np.all(np.abs(64*inner_a*inner_b*(inner_a+inner_b)-48*(inner_a**2+inner_b**2)-160*inner_a*inner_b+84*(inner_a+inner_b)-35)<2e-13)
assert np.all(outer_b>.75) and np.max(inner_b)<.75
assert abs(inner_b[-1]-alpha)<1e-13
assert np.allclose(outer_b[[0,-1]],1,atol=1e-13,rtol=0)

fig,(ax,ax2)=plt.subplots(1,2,figsize=(11.6,6.2),facecolor=paper,gridspec_kw={'width_ratios':[1.25,1]})
fig.subplots_adjust(left=.07,right=.97,top=.78,bottom=.20,wspace=.30)
fig.suptitle('Two cuts, three regions',x=.5,y=.95,fontsize=23,color=ink)
fig.text(.5,.875,'A closer look at one sector of the (3,7) crossed cosine field',ha='center',fontsize=11,color=ink)
ax.fill([0,0,1],[0,1,1],color=teal,alpha=.55)
ax.fill(np.r_[0,inner_a,alpha,0],np.r_[0,inner_b,alpha,0],color=coral,alpha=.85)
ax.fill_between(outer_a,outer_b,1,color=coral,alpha=.85)
ax.plot([0,0,1,0],[0,1,1,0],color=ink,lw=1.4)
ax.plot(inner_a,inner_b,color=ink,lw=2)
ax.plot(outer_a,outer_b,color=ink,lw=2)
ax.axhline(.75,color=ink,lw=.9,linestyle=(0,(4,4)),alpha=.7)
for a,b in [(0,r),(alpha,alpha),(tminus,1),(tplus,1)]:
    ax.plot(a,b,'o',ms=5,mfc=paper,mec=ink,zorder=4,clip_on=False)
ax.annotate('same-edge cap',xy=(.36,.97),xytext=(.30,.81),fontsize=9,color=ink,arrowprops={'arrowstyle':'-','color':ink})
ax.annotate('I / J',xy=(.19,float(roots(np.array([.19]))[0][0])),xytext=(.10,.34),
            color=ink,fontsize=11,arrowprops={'arrowstyle':'-','color':ink})
ax.text(.73,.79,'b = 3/4',color=ink,fontsize=9)
ax.text(.07,.52,'−',fontsize=22,color=ink)
ax.text(.14,.82,'+',fontsize=22,color=ink)
ax.text(.37,.958,'−',fontsize=19,color=ink)
ax.set(xlim=(-.035,1.02),ylim=(-.035,1.055),aspect='equal',xlabel='a',ylabel='b')
ax.set_xticks([0,.5,1]);ax.set_yticks([0,.5,1]);ax.set_title('0 < a < b < 1',fontsize=12,color=ink,pad=12)
for spine in ax.spines.values():spine.set_visible(False)

ax2.set_axis_off()
lines=[
    ('One sector','The axes and diagonals already separate eight sectors.'),
    ('First cross-cut','The inner arc joins the diagonal to the axis.'),
    ('Second cross-cut','The outer arc meets the same top edge twice.\nTogether with that edge it encloses one cap.'),
    ('Whole square','3 regions × 8 sectors = 24.\nReflection pairs 12 positive with 12 negative.'),
]
for index,(title,body) in enumerate(lines):
    y=.97-index*.235
    ax2.text(0,y,title,weight='bold',fontsize=12,color=ink,va='top',transform=ax2.transAxes)
    ax2.text(0,y-.065,body,fontsize=10,color=ink,va='top',linespacing=1.5,transform=ax2.transAxes)
fig.text(.5,.075,'The two interior curves are R = 0; triangle edges mark the sector boundary.\nFinite quadratic-root drawing; the written inverse-branch proof supplies completeness.',ha='center',fontsize=9,color=ink,linespacing=1.5)
fig.savefig(root/'sector.png',dpi=160,facecolor=paper,metadata={'Software':'Architect two-cuts study'})
fig.savefig(root/'sector.svg',facecolor=paper,metadata={'Date':None,'Creator':'Architect two-cuts study'})
plt.close(fig)
svg=(root/'sector.svg').read_text(encoding='utf-8')
(root/'sector.svg').write_text('\n'.join(line.rstrip() for line in svg.splitlines())+'\n',encoding='utf-8',newline='\n')
report={'scope':'Finite quadratic-root drawing of the exact two-arc description; no sampled topology count',
        'innerSamples':701,'outerSamples':701,'alphaApprox':alpha,'tminusApprox':float(tminus),'tplusApprox':float(tplus),
        'matplotlib':matplotlib.__version__,'numpy':np.__version__,
        'outputs':{name:hashlib.sha256((root/name).read_bytes()).hexdigest() for name in ['sector.png','sector.svg']}}
(root/'figure.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps(report))
