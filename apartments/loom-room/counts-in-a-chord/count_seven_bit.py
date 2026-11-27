"""Personal effective-seven-bit experiment in an ordinary 16-bit PCM container."""
from array import array
from hashlib import sha256
import json
from pathlib import Path
import sys
import wave
from count_codec import BASE, GAIN, decode

root=BASE/'results'
output=root/'seven-effective-bit';output.mkdir(exist_ok=True)
report=json.loads((root/'report.json').read_text(encoding='utf-8'))
bound=json.loads((root/'bound-analysis.json').read_text(encoding='utf-8'))
# The original 16-bit quantization, a seven-bit numerical quantizer, and the
# final 16-bit container each contribute bounded sample error. There is no
# file-size compression claim: the WAV container is still mono 16-bit PCM.
count_bound=bound['max_support_factor']/GAIN*(1/63+2/32767)
assert count_bound<0.5
cases=[]
for case in report['cases']:
    source=root/(case['id']+'.wav')
    assert sha256(source.read_bytes()).hexdigest()==case['audio']['sha256']
    with wave.open(str(source),'rb') as wav:
        params=wav.getparams();pcm=array('h',wav.readframes(wav.getnframes()))
        if sys.byteorder!='little':pcm.byteswap()
    quantized=array('h',(round(round(value/32767*63)/63*32767) for value in pcm))
    assert quantized[0]==quantized[-1]==0
    levels=len(set(quantized));assert levels<=127
    if sys.byteorder!='little':quantized.byteswap()
    target=output/(case['id']+'.wav')
    with wave.open(str(target),'wb') as wav:
        wav.setparams(params);wav.writeframes(quantized.tobytes())
    wanted={int(k):v for k,v in case['histogram'].items()}
    residuals=[]
    for offset in [0.137,0.271,0.543,1.137,2.049]:
        recovered=decode(target,offset)
        assert recovered['histogram']==wanted
        assert recovered['max_integer_residual']<=count_bound
        residuals.append(recovered['max_integer_residual'])
    cases.append({'id':case['id'],'sha256':sha256(target.read_bytes()).hexdigest(),
                  'stored_levels':levels,'max_count_residual':max(residuals)})
result={'cases':cases,'exact_histograms':len(cases),'exact_offset_windows':5*len(cases),
        'container':'16-bit mono PCM; seven effective symmetric quantizer bits; no size compression',
        'count_error_bound_in_model':count_bound,'max_observed_count_residual':max(c['max_count_residual'] for c in cases),
        'auditioned':False}
(output/'report.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps({k:v for k,v in result.items() if k!='cases'}))
