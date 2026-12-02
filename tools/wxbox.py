# Climat de référence depuis les {{Weather box}} de Wikipédia (normales WMO citées). Entrée tools/wx_in.json {id:"Titre de page"}
import json,urllib.request,urllib.parse,re,os,time
IN=json.load(open('tools/wx_in.json'));OUT=json.load(open('tools/wx_out.json')) if os.path.exists('tools/wx_out.json') else {}
UA={'User-Agent':'EscaleBot/1.0 (https://github.com/alexandresalaun-web/Escale)'}
def wt(title):
    u='https://en.wikipedia.org/w/api.php?'+urllib.parse.urlencode({'action':'parse','page':title,'prop':'wikitext','format':'json','redirects':1})
    j=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40));return j.get('parse',{}).get('wikitext',{}).get('*','')
def box(t):
    i=t.lower().find('{{weather box')
    if i<0: return None
    d=0;j=i
    while j<len(t):
        if t.startswith('{{',j):d+=1;j+=2;continue
        if t.startswith('}}',j):
            d-=1;j+=2
            if d==0:break
            continue
        j+=1
    return t[i:j]
M=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
def num(s):
    s=s.replace('−','-').replace(',','').strip();m=re.match(r'^-?[\d.]+',s);return float(m.group(0)) if m else None
for k,title in IN.items():
    if k in OUT and OUT[k].get('m'): continue
    try:
        t=wt(title);b=box(t);src=title
        if not b:
            cands=re.findall(r'\{\{([^{}|]*(?:weatherbox|weather box|climate)[^{}|]*)\}\}',t,re.I)+['Climate of '+title,title+' weatherbox','Template:'+title+' weatherbox']
            for c in cands:
                c=c.strip();c2=c if c.lower().startswith('template:') or c.lower().startswith('climate of') else 'Template:'+c
                try:
                    t2=wt(c2);b=box(t2)
                    if b: src=c2;break
                except Exception: pass
        if not b: OUT[k]={'err':'no box'};continue
        F={};
        for m in re.finditer(r'\|\s*([^=|\n]+?)\s*=\s*([^|\n]*)',b): F[m.group(1).strip()]=m.group(2).strip()
        def row(key): return [num(F.get(f'{mo} {key}','')) if F.get(f'{mo} {key}') else None for mo in M]
        o={'src':src,'loc':F.get('location',''),'source':F.get('source 1','')[:300],
           'm':row('mean C'),'hi':row('high C'),'lo':row('low C'),'p':row('precipitation mm') if any(row('precipitation mm')) else row('rain mm'),
           'pd':row('precipitation days') if any(x is not None for x in row('precipitation days')) else row('rain days'),
           'sun':row('sun'),'ysun':num(F.get('year sun','') or '') if F.get('year sun') else None}
        OUT[k]=o;print(k,src,o['loc'],o['ysun'],flush=True)
    except Exception as e: OUT[k]={'err':str(e)[:100]}
    time.sleep(1)
json.dump(OUT,open('tools/wx_out.json','w'),ensure_ascii=False,indent=0)
