# géocodage générique avec cache: entrée tools/geo2_in.json = [[clé, requête, lat0|null, lon0|null, rayon_deg|null], ...]
import json, time, urllib.request, urllib.parse, os
IN=json.load(open('tools/geo2_in.json'))
C=json.load(open('tools/geo_cache.json')) if os.path.exists('tools/geo_cache.json') else {}
n=0
for k,q,la,lo,d in IN:
    ck=q+'|'+str(la)+'|'+str(lo)
    if ck in C: continue
    p={'format':'jsonv2','limit':1,'accept-language':'fr','q':q,'addressdetails':1}
    if la is not None:
        p.update({'viewbox':','.join(map(str,[lo-d,la+d,lo+d,la-d])),'bounded':1})
    try:
        r=urllib.request.urlopen(urllib.request.Request('https://nominatim.openstreetmap.org/search?'+urllib.parse.urlencode(p),headers={'User-Agent':'Escale-study-abroad/1.0 (sal635479@gmail.com)'}),timeout=30)
        j=json.load(r)
        C[ck]=[float(j[0]['lat']),float(j[0]['lon']),j[0].get('addresstype') or j[0].get('type'),(j[0].get('address') or {}).get('country_code'),j[0]['display_name'][:90]] if j else None
    except Exception as e:
        C[ck]='ERR'
    n+=1;time.sleep(1.1)
    if n%100==0:
        json.dump(C,open('tools/geo_cache.json','w'),ensure_ascii=False);print(n,flush=True)
json.dump(C,open('tools/geo_cache.json','w'),ensure_ascii=False)
print('done',n)
