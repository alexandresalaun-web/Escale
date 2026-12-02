import json,glob,sys,os
from playwright.sync_api import sync_playwright
only=sys.argv[1:] 
os.makedirs('tools/schools_out',exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch()
    for f in sorted(glob.glob('tools/schools/*.json')):
        cfg=json.load(open(f))
        if only and cfg['code'] not in only: continue
        try:
            pg=b.new_page(user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36',viewport={'width':1366,'height':900})
            pg.goto(cfg['url'],timeout=90000,wait_until='domcontentloaded');pg.wait_for_timeout(cfg.get('wait',4000))
            r=pg.evaluate(cfg['js'])
            json.dump({'code':cfg['code'],'url':cfg['url'],'rows':r},open('tools/schools_out/'+cfg['code']+'.json','w'),ensure_ascii=False,indent=0)
            print(cfg['code'],len(r),flush=True);pg.close()
        except Exception as e:print(cfg['code'],'ERR',str(e)[:200],flush=True)
