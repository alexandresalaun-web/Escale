# Rapprochement des noms d'universités avec Wikidata. Entrée tools/wd_in.json [[nom,pays,lat,lon],...]
import json,urllib.request,urllib.parse,re,os,time,math
IN=json.load(open('tools/wd_in.json'))
OUT=json.load(open('tools/wd_out.json')) if os.path.exists('tools/wd_out.json') else {}
ENT=json.load(open('tools/wd_ent.json')) if os.path.exists('tools/wd_ent.json') else {}
UA={'User-Agent':'EscaleBot/1.0 (https://github.com/alexandresalaun-web/Escale)'}
def api(**p):
    p['format']='json'
    for a in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request('https://www.wikidata.org/w/api.php?'+urllib.parse.urlencode(p),headers=UA),timeout=40))
        except Exception as e: time.sleep(3*(a+1))
    return {}
def km(a,b,c,d):
    r=math.pi/180;x=(d-b)*r*math.cos((a+c)/2*r);y=(c-a)*r;return math.hypot(x,y)*6371
def ents(ids):
    need=[i for i in ids if i not in ENT]
    for k in range(0,len(need),40):
        j=api(action='wbgetentities',ids='|'.join(need[k:k+40]),props='claims|labels|sitelinks',languages='en|fr')
        for i,e in j.get('entities',{}).items():
            c=e.get('claims',{})
            def vals(p): return [x['mainsnak'].get('datavalue',{}).get('value') for x in c.get(p,[]) if x['mainsnak'].get('datavalue')]
            co=vals('P625')
            ENT[i]={'en':e.get('labels',{}).get('en',{}).get('value'),'fr':e.get('labels',{}).get('fr',{}).get('value'),
                'web':(vals('P856') or [None])[0],'ll':[co[0]['latitude'],co[0]['longitude']] if co else None,
                'p31':[v['id'] for v in vals('P31') if isinstance(v,dict)],'up':[v['id'] for v in vals('P749')+vals('P361') if isinstance(v,dict)],
                'cc':[v['id'] for v in vals('P17') if isinstance(v,dict)],'wiki':{k:v['title'] for k,v in e.get('sitelinks',{}).items() if k in('enwiki','frwiki')}}
LANG={'Espagne':'es','Spain':'es','Mexique':'es','Mexico':'es','Argentine':'es','Argentina':'es','Chili':'es','Chile':'es','Colombie':'es','Colombia':'es','Pérou':'es','Peru':'es','Portugal':'pt','Brésil':'pt','Brazil':'pt','Allemagne':'de','Germany':'de','Autriche':'de','Austria':'de','Italie':'it','Italy':'it','Pays-Bas':'nl','Netherlands':'nl','Pologne':'pl','Poland':'pl'}
def variants(n):
    n=re.sub(r'\*','',n).strip();v=[n]
    m=re.search(r'\(([^)]+)\)',n)
    b=re.sub(r'\s*\([^)]*\)','',n).strip()
    if b!=n:v.append(b)
    for sep in [',',' - ',' – ',' / ',' | ']:
        if sep in b:v+= [x.strip() for x in b.split(sep) if len(x.strip())>4]
    if m and len(m.group(1))>2:v.append(m.group(1))
    out=[];[out.append(x) for x in v if x not in out];return out[:6]
n=0
for name,ctry,la,lo in IN:
    key=name+'|'+ctry
    if key in OUT: continue
    cand=[]
    for q in variants(name):
        for lg in ['en']+([LANG[ctry]] if ctry in LANG else []):
            j=api(action='wbsearchentities',search=q,language=lg,uselang='en',type='item',limit=8)
            cand+=[x['id'] for x in j.get('search',[]) if x['id'] not in cand]
        if len(cand)>=12: break
    ents(cand)
    best=[]
    for i in cand:
        e=ENT.get(i)
        if not e or not e['ll'] or la is None: continue
        d=km(la,lo,*e['ll'])
        if d<80: best.append([round(d,1),i])
    best.sort()
    OUT[key]={'c':cand[:12],'b':best[:5]}
    n+=1
    if n%100==0:
        json.dump(OUT,open('tools/wd_out.json','w'),ensure_ascii=False);json.dump(ENT,open('tools/wd_ent.json','w'),ensure_ascii=False);print(n,flush=True)
json.dump(OUT,open('tools/wd_out.json','w'),ensure_ascii=False);json.dump(ENT,open('tools/wd_ent.json','w'),ensure_ascii=False)
print('done',n)
