"""Denser analytic probes; these are neither a new sculpt source nor a global bound."""
from pathlib import Path
import importlib.util,json,math
import numpy as np
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('own_phase_probe_source',HERE/'study.py');s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
def main():
    base=s.turn.basis.model(288);scale=.24/float(np.ptp(base[0][:,0]));bottom=float(base[0][:,2].min());probe,_=s.model(2304,0,scale,bottom);rows=[]
    for phase in np.arange(16)/16:
        low,_=s.model(96,float(phase),scale,bottom);rows.append(dict(phaseFraction=float(phase),**s.correspondence(probe,low,float(phase))))
    best=min(rows,key=lambda r:r['maximumM']);record=dict(title='Denser longitudinal probes',private=True,publicSelected=False,probeRows=2304,probeVertices=len(probe[0]),sourceAssetRowsStill=288,productionRowsStill=96,records=rows,lowestProbedMaximumPhase=best['phaseFraction'],authority='Denser analytic vertices at the same25 cross-section parameters, compared to production longitudinal-edge interpolation. Not a nearest-surface/Hausdorff/all-surface or manufacturing bound. The canonical dense OBJ is not changed.')
    (HERE/'phase-scan.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n')
    width,height=1000,520;x0,y0,x1,y1=90,110,940,420;lo=min(r['maximumM'] for r in rows)*1000;hi=max(r['maximumM'] for r in rows)*1000;pad=(hi-lo)*.15
    lo-=pad;hi+=pad
    def pt(r):return x0+r['phaseFraction']/1.*(x1-x0),y1-(r['maximumM']*1000-lo)/(hi-lo)*(y1-y0)
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}"><rect width="{width}" height="{height}" fill="#e8e1d0"/>',
         '<g fill="#363b34" font-family="sans-serif"><text x="30" y="40" font-size="27">WHERE THE EDGES FALL / DENSER PROBES</text><text x="30" y="78" font-size="17">Same analytic form and 4,608 production triangles; longitudinal correspondence only.</text>',
         f'<text x="12" y="{y0+7}" font-size="16">{hi:.4f}</text><text x="12" y="{y1+6}" font-size="16">{lo:.4f}</text><text x="10" y="265" font-size="16">mm</text>',
         '<text x="90" y="462" font-size="18">0</text><text x="920" y="462" font-size="18">1</text><text x="260" y="490" font-size="18">Phase / fraction of one production row interval</text></g>',
         f'<path d="M{x0},{y0} V{y1} H{x1}" fill="none" stroke="#7e857c" stroke-width="2"/>',
         '<polyline points="'+' '.join(str(x)+','+str(y) for x,y in map(pt,rows))+'" fill="none" stroke="#566c68" stroke-width="3"/>']
    for row in rows:
        x,y=pt(row);svg.append(f'<circle cx="{x}" cy="{y}" r="5" fill="'+('#985f78' if row==best else '#566c68')+'"/>')
    svg.append('</svg>');(HERE/'phase-scan.svg').write_text('\n'.join(svg)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(dict(result='pass',probeVertices=len(probe[0]),bestPhase=best['phaseFraction'],bestMaximumM=best['maximumM'],phaseZeroMaximumM=rows[0]['maximumM'])))
if __name__=='__main__':main()
