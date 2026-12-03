import json,os,sys,subprocess,urllib.request
from playwright.sync_api import sync_playwright
U=json.load(open('tools/eng/urls.json'));only=sys.argv[1:]
os.makedirs('tools/eng/out',exist_ok=True)
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
JS="""async()=>{const sl=ms=>new Promise(r=>setTimeout(r,ms));let last=0;
for(let i=0;i<60;i++){window.scrollTo(0,document.body.scrollHeight);await sl(600);
const m=[...document.querySelectorAll('button,a')].find(b=>b.offsetParent&&/^(load more|show more|voir plus|afficher plus|charger plus|see more|more results|view more|voir tout|show all)/i.test((b.innerText||'').trim()));
if(m&&i<30){try{m.click()}catch(e){};await sl(1200)} else {const h=document.body.scrollHeight;if(h===last)break;last=h}}
for(const d of document.querySelectorAll('details'))d.open=true;
for(const b of document.querySelectorAll('[aria-expanded=false]')){try{b.click()}catch(e){}}
await sl(1500);
const links=[...document.querySelectorAll('a[href]')].map(a=>a.href+' | '+(a.innerText||'').trim().slice(0,80)).join('\\n');
return document.body.innerText+'\\n\\n#####LINKS\\n'+links}"""
def pdf(code,i,u):
    d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=90).read()
    p=f'tools/eng/out/{code}_{i}.pdf';open(p,'wb').write(d)
    subprocess.run(['pdftotext','-layout',p,f'tools/eng/out/{code}_{i}.txt']);os.remove(p)
    print(code,i,'pdf',len(d),flush=True)
with sync_playwright() as p:
    b=p.chromium.launch()
    for code,urls in U.items():
        if only and code not in only:continue
        for i,u in enumerate(urls):
            try:
                if u.lower().split('?')[0].endswith('.pdf'): pdf(code,i,u);continue
                pg=b.new_page(user_agent=UA,viewport={'width':1366,'height':900})
                pg.goto(u,timeout=120000,wait_until='commit');pg.wait_for_load_state('domcontentloaded',timeout=90000);pg.wait_for_timeout(5000)
                t=None
                for _ in range(3):
                    try:t=pg.evaluate(JS);break
                    except Exception:pg.wait_for_timeout(5000)
                if t is None:t=pg.inner_text('body')
                open(f'tools/eng/out/{code}_{i}.txt','w').write(u+'\n'+t)
                print(code,i,len(t),flush=True);pg.close()
            except Exception as e:print(code,i,'ERR',str(e)[:150],flush=True)
