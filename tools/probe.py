import json,os,re,sys
from playwright.sync_api import sync_playwright
U=json.load(open('tools/probe_urls.json'));only=sys.argv[1:]
os.makedirs('tools/probe_out',exist_ok=True)
JS="""async()=>{const sl=ms=>new Promise(r=>setTimeout(r,ms));

let last=0;for(let i=0;i<80;i++){window.scrollTo(0,document.body.scrollHeight);await sl(700);
const m=[...document.querySelectorAll('button')].find(b=>b.offsetParent&&/^(load more|show more|voir plus|afficher plus|charger plus|plus de r.sultats|see more|more results|view more)/i.test((b.innerText||'').trim()));
if(m){try{m.click()}catch(e){};await sl(1500)} else {const h=document.body.scrollHeight;if(h===last)break;last=h}}
for(const d of document.querySelectorAll('details'))d.open=true;
for(const b of document.querySelectorAll('[aria-expanded=false]')){try{b.click()}catch(e){}}
await sl(1500);return document.body.innerText}"""
with sync_playwright() as p:
    b=p.chromium.launch()
    for code,urls in U.items():
        if only and code not in only:continue
        for i,u in enumerate(urls):
            try:
                pg=b.new_page(user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36',viewport={'width':1366,'height':900})
                pg.goto(u,timeout=150000,wait_until='commit');pg.wait_for_load_state('domcontentloaded',timeout=120000);pg.wait_for_timeout(5000)
                t=None
                for _ in range(4):
                    try:
                        t=pg.evaluate(JS);break
                    except Exception as e:
                        pg.wait_for_timeout(6000)
                if t is None: t=pg.inner_text('body')
                open(f'tools/probe_out/{code}_{i}.txt','w').write(u+'\n'+t)
                open(f'tools/probe_out/{code}_{i}.html','w').write(pg.content())
                print(code,i,len(t),flush=True);pg.close()
            except Exception as e:print(code,i,'ERR',str(e)[:150],flush=True)
# PDF lists
import urllib.request,subprocess
PDF={'GEM':'https://www.grenoble-em.com/wp-content/uploads/partners-list_academic-exchanges_jan2026_website.pdf'}
for k,u in PDF.items():
    if only and k not in only:continue
    try:
        d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=60).read()
        open(f'tools/probe_out/{k}.pdf','wb').write(d)
        subprocess.run(['pdftotext','-layout',f'tools/probe_out/{k}.pdf',f'tools/probe_out/{k}_pdf.txt'])
        print(k,'pdf',len(d))
    except Exception as e:print(k,'pdf ERR',e)
