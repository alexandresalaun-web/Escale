import json, time, urllib.request, urllib.parse
from collections import defaultdict
LL = json.load(open('tools/cities_ll.json'))
import os
out = json.load(open('tools/climate.json')) if os.path.exists('tools/climate.json') else {}
REDO = set(json.load(open('tools/clim_redo.json'))) if os.path.exists('tools/clim_redo.json') else set()
for cid, (la, lo) in LL.items():
    if out.get(cid) and (cid not in REDO or 'pm' in out[cid]): continue
    q = {'latitude': la, 'longitude': lo, 'start_date': '2020-01-01', 'end_date': '2024-12-31', 'timezone': 'auto', 'cell_selection': 'land',
         'daily': 'temperature_2m_max,temperature_2m_min,sunshine_duration,daylight_duration,precipitation_sum'}
    u = 'https://archive-api.open-meteo.com/v1/archive?' + urllib.parse.urlencode(q)
    for k in range(6):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Escale/1.0'}), timeout=120))['daily']; break
        except Exception as e:
            print(cid, 'retry', e, flush=True); time.sleep(60 * (k + 1))
    else:
        out[cid] = None; continue
    m = defaultdict(lambda: defaultdict(list)); yrs = defaultdict(lambda: [0, 0, 0])
    for i, t in enumerate(d['time']):
        y, mo = int(t[:4]), int(t[5:7]); g = m[mo]
        for key, src in [('tx', 'temperature_2m_max'), ('tn', 'temperature_2m_min')]:
            if d[src][i] is not None: g[key].append(d[src][i])
        s, dl, p = d['sunshine_duration'][i], d['daylight_duration'][i], d['precipitation_sum'][i]
        if p is not None: g['rd'].append(1 if p >= 1 else 0); g['pp'].append(p)
        if s is not None and dl: 
            g['sun'].append(s / 3600); yrs[y][0] += 1 if s >= .5 * dl else 0; yrs[y][1] += s / 3600
    mean = lambda a: sum(a) / len(a)
    out[cid] = {
        'tx': [round(mean(m[i]['tx']), 1) for i in range(1, 13)],
        'tn': [round(mean(m[i]['tn']), 1) for i in range(1, 13)],
        
        'rain_days': [round(mean(m[i]['rd']) * [31,28.25,31,30,31,30,31,31,30,31,30,31][i-1], 1) for i in range(1, 13)],
        'pm': [round(mean(m[i]['pp']) * [31,28.25,31,30,31,30,31,31,30,31,30,31][i-1]) for i in range(1, 13)],
        'sunny_days': round(mean([v[0] for v in yrs.values()])),
        'sun_h': round(mean([v[1] for v in yrs.values()])),
        'sun_m': [round(mean(m[i]['sun']) * [31,28.25,31,30,31,30,31,31,30,31,30,31][i-1]) for i in range(1, 13)],
    }
    print(cid, out[cid]['sunny_days'], out[cid]['sun_h'], flush=True); time.sleep(16)
    json.dump(out, open('tools/climate.json', 'w'), ensure_ascii=False)
json.dump(out, open('tools/climate.json', 'w'), ensure_ascii=False)
