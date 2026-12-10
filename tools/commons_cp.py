import json,urllib.request,urllib.parse,os,time,re,html
UA={'User-Agent':'EscaleBot/1.0 (study abroad comparator; github.com/alexandresalaun-web/Escale)'}
def get(u,t=3):
  for i in range(t):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
    except Exception as e: err=e;time.sleep(3*(i+1))
  raise err
def strip(s): return html.unescape(re.sub('<[^>]+>','',s or '')).strip()
Q=json.load(open('tools/commons_cp_in.json'));out={}
for k,slots in Q.items():
  out[k]={};os.makedirs(f'tools/cm/{k}',exist_ok=True);n=0
  for slot,qs in slots.items():
    res=[];seen=set()
    for q in qs:
      for qual in [' incategory:Featured_pictures_on_Wikimedia_Commons',' incategory:Quality_images','']:
        p=dict(action='query',format='json',generator='search',gsrsearch='filetype:bitmap '+q+qual,gsrnamespace=6,gsrlimit=20,prop='imageinfo',iiprop='url|size|extmetadata',iiurlwidth=2400)
        try: d=json.loads(get('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(p)))
        except Exception as e: print(k,q,e);continue
        pages=sorted(d.get('query',{}).get('pages',{}).values(),key=lambda x:x.get('index',99))
        c=0
        for pg in pages:
          ii=(pg.get('imageinfo') or [{}])[0];w,h=ii.get('width',0),ii.get('height',0)
          if pg['title'] in seen or w<2600 or h<1600: continue
          m=ii.get('extmetadata',{});lic=strip(m.get('LicenseShortName',{}).get('value'))
          if not re.search(r'CC BY|CC0|Public domain',lic,re.I): continue
          seen.add(pg['title']);n+=1;fn=f'tools/cm/{k}/{n}.jpg'
          try: open(fn,'wb').write(get(ii['thumburl']))
          except Exception as e: print('dl',e);continue
          res.append(dict(f=fn,t=pg['title'],a=strip(m.get('Artist',{}).get('value'))[:80],l=lic,u=ii.get('descriptionurl'),q=q+qual));c+=1
          if c>=5: break
        if c>=4: break
        time.sleep(1)
    out[k][slot]=res;print(k,slot,len(res))
json.dump(out,open('tools/commons_cp_out.json','w'),ensure_ascii=False,indent=0)
