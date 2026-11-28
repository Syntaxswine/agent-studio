"""Original exact-integer study of the period -> rounded pitch rule. No dependencies."""
from collections import Counter
import csv
from html import escape
from fractions import Fraction
import json
from math import log10
from pathlib import Path

BASE = Path(__file__).resolve().parent
NUMERATOR = 2093 ** 3  # (523.25 * 4)^3
BANK = [1, 2, 4, 6, 12, 45, 180]


def exact_pitch(period):
    if type(period) is not int or period < 1:
        raise ValueError('Period must be a positive integer.')
    lo, hi = 0, 524
    while lo < hi:
        middle = (lo + hi) // 2
        boundary = period * (4 * middle + 2) ** 3
        assert boundary != NUMERATOR  # even versus odd: no exact half-Hz ties
        if NUMERATOR > boundary:
            lo = middle + 1
        else:
            hi = middle
    return lo


def interval(hz):
    if type(hz) is not int or hz < 0:
        raise ValueError('Frequency must be a nonnegative integer.')
    first = NUMERATOR // (4 * hz + 2) ** 3 + 1
    last = NUMERATOR // (4 * hz - 2) ** 3 if hz else None
    return first, last


def bands(limit):
    if type(limit) is not int or limit < 1:
        raise ValueError('Limit must be a positive integer.')
    result = []
    for hz in range(524):
        first, last = interval(hz)
        last = min(limit, last if last is not None else limit)
        if first <= last:
            result.append({'hz': hz, 'first': first, 'last': last, 'count': last - first + 1})
    result.sort(key=lambda row: row['first'])
    assert result[0]['first'] == 1 and result[-1]['last'] == limit
    assert sum(row['count'] for row in result) == limit
    assert all(a['last'] + 1 == b['first'] for a, b in zip(result, result[1:]))
    return result


def svg(report, rows):
    def text(x,y,value,size=16,color='#dce6ed',anchor='start'):
        return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" text-anchor="{anchor}">{escape(str(value))}</text>'
    x = lambda period: 90 + log10(period) / 6 * 805
    y = lambda hz: 575 - log10(hz) / log10(600) * 370
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="960" viewBox="0 0 1440 960">',
           '<rect width="1440" height="960" fill="#0d1724"/>',
           '<g font-family="Segoe UI, sans-serif">',text(30,45,'Where rounded pitches merge',30,'#efd18b'),
           text(32,78,'Exact integer bins for round(523.25 / cube-root(period))',17,'#a9b8c8'),
           '<rect x="25" y="120" width="900" height="515" fill="#182637"/>',
           '<rect x="950" y="120" width="465" height="515" fill="#182637"/>',
           text(50,155,'One million periods, a much smaller pitch alphabet',20)]
    for period in [1,10,100,1000,10000,100000,1000000]:
        xx=x(period);parts.append(f'<path d="M{xx},190 V575" stroke="#34485c"/>')
        parts.append(text(round(xx,2),603,f'{period:,}',12,'#a9b8c8','middle'))
    for hz in [5,10,50,100,500]:
        yy=y(hz);parts.append(f'<path d="M90,{yy} H895" stroke="#34485c"/>')
        parts.append(text(78,round(yy+4,2),hz,12,'#a9b8c8','end'))
    points=[]
    for row in rows:
        if row['hz']:
            points.extend([(x(row['first']),y(row['hz'])),(x(row['last']),y(row['hz']))])
    parts.append('<polyline fill="none" stroke="#8dcdd0" stroke-width="2.5" points="'+' '.join(f'{a:.3f},{b:.3f}' for a,b in points)+'"/>')
    parts += [text(490,625,'period (log axis); rounded Hz on the vertical log axis',13,'#a9b8c8','middle'),
              text(975,155,'The declared seven-period bank',20)]
    for i,period in enumerate(BANK):
        parts.append(text(987,198+i*34,f'{period:3}  ->  {exact_pitch(period):3} Hz',17))
    parts += [text(975,466,'Seven different pitches within this bank.',15,'#8dcdd0'),
              text(975,500,f'1,000,000 periods use {len(rows)} pitches.',15),
              text(975,534,f'First zero-Hz period: {report["first_zero_period"]:,}',15,'#a9b8c8'),
              text(975,580,'Unique within a chosen bank is a local property.',14,'#efd18b'),
              text(35,684,'Zoom: periods 160 through 210',21,'#efd18b')]
    for row in rows:
        first,last=max(160,row['first']),min(210,row['last'])
        if first>last:continue
        xx=70+(first-160)*25;ww=(last-first+1)*25
        color='#c4ab74' if row['hz']==93 else ('#82bec4' if row['hz']%2 else '#688fa3')
        parts.append(f'<rect x="{xx}" y="720" width="{ww-2}" height="100" fill="{color}"/>')
        parts.append(text(xx+ww/2,755,f'{row["hz"]} Hz',17,'#102131','middle'))
        parts.append(text(xx+ww/2,788,f'{first}-{last}',14,'#102131','middle'))
    for period in [180,181]:
        xx=70+(period-160)*25
        parts.append(f'<rect x="{xx+1}" y="823" width="22" height="8" fill="#efd18b"/>')
    parts += [text(35,865,'180 and 181 share the 93 Hz bin. The pitch alone cannot tell those periods apart.',17),
              text(35,902,'Integer boundaries are exact. The curve is a finite diagram; no audio/channel robustness is claimed.',14,'#a9b8c8'),
              text(35,934,'The Loom Room / original mathematical study',13,'#a9b8c8'),'</g></svg>']
    return '\n'.join(parts)+'\n'


def main():
    rows=bands(1_000_000)
    binary=Counter(exact_pitch(p) for p in range(1,10_001))
    floating=Counter(round(523.25/p**(1/3)) for p in range(1,10_001))
    assert binary==floating==Counter({row['hz']:row['count'] for row in bands(10_000)})
    boundary_checks=0
    for hz in range(524):
        first,last=interval(hz)
        if last is not None and first>last:continue
        assert exact_pitch(first)==hz
        if first>1:assert exact_pitch(first-1)!=hz
        if last is not None:
            assert exact_pitch(last)==hz and exact_pitch(last+1)!=hz
        boundary_checks+=1
    selected={str(p):exact_pitch(p) for p in BANK}
    assert len(set(selected.values()))==len(BANK)
    assert exact_pitch(180)==exact_pitch(181)==93
    summary=[]
    for limit in [10,100,1000,10000,1_000_000,1_000_000_000_000]:
        current=bands(limit);largest=max(current,key=lambda row:row['count'])
        summary.append({'limit':limit,'distinct_pitches':len(current),'largest_bin':largest})
    width_samples=[]
    for hz in range(1,524):
        first,last=interval(hz)
        width=Fraction(NUMERATOR,(4*hz-2)**3)-Fraction(NUMERATOR,(4*hz+2)**3)
        count=max(0,last-first+1)
        assert abs(Fraction(count)-width)<1
        if hz in [1,6,25,93,147,523]:
            width_samples.append({'hz':hz,'integer_periods':count,'real_interval_width':str(width),
                                  'approximate_width':float(width)})
    report={'coefficient':'2093/4','cubed_numerator':NUMERATOR,'selected_bank':selected,
            'collision_93_hz':dict(zip(['first','last'],interval(93))),
            'first_zero_period':interval(0)[0],'summary':summary,'width_samples':width_samples,
            'checks':{'binary_vs_float_periods':10000,'exact_nonempty_boundaries':boundary_checks,
                      'coverage_up_to':1_000_000_000_000,'exact_width_checks':523,'all_passed':True},
            'scope':'Exact nearest-integer rule on positive integer periods; not an audio channel model.'}
    output=BASE/'results';output.mkdir(exist_ok=True)
    (output/'report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
    (output/'study.svg').write_text(svg(report,rows),encoding='utf-8',newline='\n')
    with (output/'bins.csv').open('w',newline='',encoding='utf-8') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n');writer.writeheader();writer.writerows(rows)
    print(json.dumps({'checks':report['checks'],'collision':report['collision_93_hz'],'zero':report['first_zero_period'],'summary':summary}))


if __name__=='__main__':main()
