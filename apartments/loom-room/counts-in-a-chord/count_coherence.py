"""Personal coherence sensitivity: wrong analysis clocks/windows, original PCM untouched."""
from array import array
from hashlib import sha256
import csv
import json
from math import sin, cos, pi, sqrt
import sys
import wave
from count_codec import BASE, BANK, GAIN

output = BASE / 'results'
report = json.loads((output / 'report.json').read_text(encoding='utf-8'))
inputs=[]
for case in report['cases']:
    path=output/(case['id']+'.wav')
    assert sha256(path.read_bytes()).hexdigest()==case['audio']['sha256']
    with wave.open(str(path),'rb') as source:
        rate=source.getframerate()
        pcm=array('h',source.readframes(source.getnframes()))
        if sys.byteorder!='little':pcm.byteswap()
    inputs.append((case,{int(k):v for k,v in case['histogram'].items()},[v/32767 for v in pcm],rate))
rows=[]
for seconds in [0.02,0.1,0.5,1.0]:
    for factor in [0.998,0.999,1.0,1.001,1.002]:
        exact,max_error=0,0.0
        for case,histogram,samples,true_rate in inputs:
            declared_rate=round(true_rate*factor)
            count=round(seconds*declared_rate)
            start=round(1.137*true_rate)
            block=samples[start:start+count]
            recovered={}
            for period,frequency in BANK.items():
                real=2/count*sum(v*sin(2*pi*frequency*n/declared_rate) for n,v in enumerate(block))
                imag=2/count*sum(v*cos(2*pi*frequency*n/declared_rate) for n,v in enumerate(block))
                estimate=sqrt(real*real+imag*imag)/GAIN
                max_error=max(max_error,abs(estimate-histogram.get(period,0)))
                if round(estimate):recovered[period]=round(estimate)
            exact+=recovered==histogram
        rows.append({'window_seconds':seconds,'declared_rate_factor':factor,'histograms':len(inputs),
                     'exact_recoveries':exact,'max_count_error':max_error})
coherent=next(row for row in rows if row['window_seconds']==1 and row['declared_rate_factor']==1)
assert coherent['exact_recoveries']==8
result={'purpose':'Deliberately violate coherent-analysis assumptions; not a noise/channel robustness test',
        'rate':22050,'rows':rows,'inputs_unchanged':True,'auditioned':False}
(output/'coherence.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
with (output/'coherence.csv').open('w',newline='',encoding='utf-8') as stream:
    writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n');writer.writeheader();writer.writerows(rows)
print(json.dumps(rows))
