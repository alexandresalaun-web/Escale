import json,re,urllib.request,os,time
T=json.load(open('tools/lc_targets.json'))
out=json.load(open('tools/lc_new.json')) if os.path.exists('tools/lc_new.json') else {}
def num(s):
    s=s.replace(',','');m=re.match(r'([\d.]+)',s);return float(m.group(1)) if m else None
LAB=[('Total with rent',0),('Without rent',0),('Rent & Utilities',0),('Food',0),('Transport',0),('Monthly salary after tax',0),('Quality of life',1),('Lunch Menu',0),('Dinner in a Restaurant',0),('Beer in a Pub',0),('Cappuccino',0),('1 bedroom apartment in city Center',0),('Cheap 1 bedroom apartment',0),('Utility Bill one person',0),('Internet plan',0),('Monthly ticket local transport',0)]
def fetch(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read().decode('utf-8','replace')
def find(u):
    try: return u,fetch(u)
    except Exception as e:
        parts=u.rstrip('/').split('/');country=parts[parts.index('cost')+1];slug=parts[-1]
        idx=fetch('https://livingcost.org/cost/'+country)
        cands=sorted(set(re.findall(r'href="(https://livingcost.org/cost/'+country+r'/[^"]*?'+slug[:5]+r'[^"/]*)"',idx)))
        if not cands:
            for sub in sorted(set(re.findall(r'href="(https://livingcost.org/cost/'+country+r'/[a-z-]+)"',idx)))[:40]:
                try: cands=sorted(set(re.findall(r'href="(https://livingcost.org/cost/'+country+r'/[^"]*?'+slug[:5]+r'[^"/]*)"',fetch(sub))))
                except Exception: cands=[]
                if cands: break
        if not cands: raise
        return cands[0],fetch(cands[0])
for k,u in T.items():
    if out.get(k,{}).get('aq') and None not in out[k]['v']:continue
    try:
        u,h=find(u)
        t=re.sub(r'<[^>]+>','\n',h);t=re.sub(r'&amp;','&',t);t=re.sub(r'[ \t ]+',' ',t)
        L=[x.strip() for x in t.split('\n') if x.strip()]
        r=[]
        for lab,raw in LAB:
            v=None
            for i,l in enumerate(L):
                if l.endswith(lab) or (lab in l and lab not in('Food',)):
                    for x in L[i+1:i+4]:
                        if re.match(r'^\$?[\d,.]+$',x):v=num(x.lstrip('$'));break
                    if v is not None: break
            r.append(v)
        pop=next((L[i+1] for i,l in enumerate(L) if l.endswith('Population')),None)
        upd=re.search(r'Updated:\s*([A-Z][a-z]+ \d+, \d{4})',t)
        aq=next((L[i+1] for i,l in enumerate(L) if l.endswith('Air quality')),None)
        bu=next((L[i+1]+' '+L[i+2] for i,l in enumerate(L) if l.endswith('Best university rank')),None)
        out[k]={'url':u,'v':r,'pop':pop,'upd':upd.group(1) if upd else None,'aq':aq,'bu':bu}
        print(k,r[:4],flush=True)
    except Exception as e:
        out[k]={'url':u,'err':str(e)[:100]};print(k,'ERR',e,flush=True)
    time.sleep(2)
json.dump(out,open('tools/lc_new.json','w'),indent=0)
