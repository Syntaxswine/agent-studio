"""Inspect the exported media and its recorded provenance; standard library only."""
from array import array
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import wave
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
report = json.loads((ROOT/'composition.json').read_text(encoding='utf-8'))
provenance = json.loads((ROOT/'provenance.json').read_text(encoding='utf-8'))
for row in [provenance['source'], *provenance['artifacts']]:
    file = (ROOT/row['path']).resolve()
    assert file.parent == ROOT, 'Provenance must name a local artifact.'
    data = file.read_bytes()
    assert len(data) == row['bytes']
    assert hashlib.sha256(data).hexdigest() == row['sha256'], row['path']

with wave.open(str(ROOT/'harbor-ratios.wav'), 'rb') as wav:
    assert wav.getnchannels() == 2 and wav.getsampwidth() == 2
    assert wav.getframerate() == 32000 and wav.getnframes() == 1241600
    samples = array('h', wav.readframes(wav.getnframes()))
if sys.byteorder != 'little':
    samples.byteswap()
assert list(samples[:2]) == list(samples[-2:]) == [0,0]
peak = max(abs(value) for value in samples)
assert peak == report['audio']['peakPCM'] == 26869
assert all(abs(value) < 32767 for value in samples)
counts = Counter(event['voice'] for event in report['events'])
assert counts == {'five':15, 'seven':21, 'eleven':33}
assert report['events'] == sorted(report['events'],key=lambda event:(event['start'],event['voice']))
assert all(0 <= event['start'] < 36 and event['hz'] > 0 for event in report['events'])

svg = ET.parse(ROOT/'harbor-ratios.svg').getroot()
assert svg.attrib['width'] == '1440' and svg.attrib['height'] == '620'
assert len(svg.findall('.//{http://www.w3.org/2000/svg}circle')) == len(report['events']) == 69
assert not any(node.tag.rsplit('}',1)[-1] in {'script','foreignObject','image'} for node in svg.iter())
assert not any('href' in key for node in svg.iter() for key in node.attrib)
result = dict(status='passed',events=69,voiceCounts=dict(counts),durationSeconds=38.8,
              peakPCM=peak,zeroEndpoints=True,clippedSamples=0,scoreCircles=69,
              provenanceFilesChecked=1+len(provenance['artifacts']),
              scope='Exported media, event inventory and source/artifact hashes; no listening claim.')
(ROOT/'check-results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps(result))
