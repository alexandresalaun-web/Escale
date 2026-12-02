import json, time, urllib.request, urllib.parse, re
Q = json.load(open('tools/uni_q.json'))
out = []
def look(q, la, lo, d):
    vb = ','.join(map(str, [lo - d, la + d, lo + d, la - d]))
    u = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode({'format': 'jsonv2', 'limit': 1, 'accept-language': 'en', 'viewbox': vb, 'bounded': 1, 'q': q})
    req = urllib.request.Request(u, headers={'User-Agent': 'Escale-study-abroad/1.0 (sal635479@gmail.com)'})
    j = json.load(urllib.request.urlopen(req, timeout=25)); time.sleep(1.2)
    return [round(float(j[0]['lat']), 5), round(float(j[0]['lon']), 5), j[0].get('type'), j[0]['display_name'][:70]] if j else None
for c, k, q, la, lo in Q:
    r = None
    for qq in [q, re.sub(r'\s*\(.*?\)', '', q), re.sub(r'^.*?,\s*', '', q)]:
        try:
            r = look(qq, la, lo, .45)
        except Exception as e:
            r = None
        if r: break
    out.append([c, k, r]); print(c, k, r, flush=True)
json.dump(out, open('tools/uni_geo.json', 'w'), ensure_ascii=False, indent=0)
