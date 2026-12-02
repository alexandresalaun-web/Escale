# Photos Unsplash + vidéos YouTube pour les nouvelles villes. Entrée tools/media_in.json {id:{"q":"Vilnius","yt":["...","...","..."]}}
import json,urllib.request,urllib.parse,re,os,time
IN=json.load(open('tools/media_in.json'))
OUT=json.load(open('tools/media_out.json')) if os.path.exists('tools/media_out.json') else {}
UA={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36','Accept-Language':'en-US,en;q=0.9'}
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40).read().decode('utf-8','replace')
for k,v in IN.items():
    if k in OUT and OUT[k].get('ph') and OUT[k].get('yt'): continue
    o=OUT.setdefault(k,{})
    try:
        j=json.loads(get('https://unsplash.com/napi/search/photos?per_page=20&orientation=landscape&query='+urllib.parse.quote(v['q'])))
        o['ph']=[[re.search(r'photo-([\w-]+)',r['urls']['raw']).group(1) if 'photo-' in r['urls']['raw'] else None,r['user']['name'],(r.get('alt_description') or '')[:90],r.get('premium',False) or r.get('plus',False),r['width'],r['height']] for r in j['results']]
    except Exception as e: o['ph_err']=str(e)[:120]
    yt=[]
    for q in v['yt']:
        try:
            h=get('https://www.youtube.com/results?hl=en&gl=US&search_query='+urllib.parse.quote(q))
            m=re.search(r'var ytInitialData = (\{.*?\});</script>',h)
            d=json.loads(m.group(1));res=[]
            def walk(x):
                if isinstance(x,dict):
                    if 'videoRenderer' in x:
                        r=x['videoRenderer']
                        try: res.append([r['videoId'],''.join(t['text'] for t in r['title']['runs']),r['ownerText']['runs'][0]['text'],r.get('lengthText',{}).get('simpleText',''),r.get('viewCountText',{}).get('simpleText',''),r.get('publishedTimeText',{}).get('simpleText','')])
                        except Exception: pass
                    for y in x.values(): walk(y)
                elif isinstance(x,list):
                    for y in x: walk(y)
            walk(d);yt.append([q,res[:12]])
        except Exception as e: yt.append([q,'ERR '+str(e)[:80]])
        time.sleep(1.5)
    o['yt']=yt;print(k,len(o.get('ph',[])),[len(r) if isinstance(r,list) else r for _,r in yt],flush=True)
    time.sleep(1)
json.dump(OUT,open('tools/media_out.json','w'),ensure_ascii=False,indent=0)
