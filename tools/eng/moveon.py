import json,os,sys
from playwright.sync_api import sync_playwright
os.makedirs('tools/eng/mv',exist_ok=True)
SITES=json.load(open('tools/eng/mv_sites.json'))
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
JS="""async()=>{const out={url:location.href,title:document.title};
const pub=(document.querySelector('input[name=publisher_id]')||{}).value||'';
const au=(typeof ajaxurl!=='undefined'&&ajaxurl)||location.origin+'/ap-dashboard/admin-ajax.php';
const sel=document.querySelector('#country_id');out.pub=pub;
out.countries=sel?[...sel.options].map(o=>[o.value,o.text.trim()]).filter(x=>x[0]):[];
out.inst={};
async function q(cc){const fd=new URLSearchParams();fd.append('action','runThisPhpFunction_getExternal');fd.append('data[country_code]',cc);fd.append('data[publisherid]',pub);
 try{const r=await fetch(au,{method:'POST',body:fd});const h=await r.text();const d=document.createElement('div');d.innerHTML='<select>'+h+'</select>';return [...d.querySelectorAll('option')].map(o=>o.textContent.trim()).filter(Boolean)}catch(e){return ['ERR '+e]}}
out.all=await q('');
for(const [v,t] of out.countries){out.inst[t]=await q(v)}
out.selects={};for(const s of document.querySelectorAll('select')){out.selects[s.id||s.name]=[...s.options].map(o=>o.text.trim()).filter(Boolean).slice(0,400)}
out.text=document.body.innerText.slice(0,20000);
out.links=[...document.querySelectorAll('a[href]')].map(a=>a.href).filter(h=>h.includes('moveonfr')).slice(0,80);
return JSON.stringify(out)}"""
with sync_playwright() as p:
  b=p.chromium.launch();ctx=b.new_context(user_agent=UA)
  for code,url in SITES.items():
    try:
      pg=ctx.new_page();r=pg.goto(url,timeout=60000);pg.wait_for_timeout(8000)
      st=r.status if r else None
      d=json.loads(pg.evaluate(JS));d['status']=st
      json.dump(d,open(f'tools/eng/mv/{code}.json','w'),ensure_ascii=False,indent=0)
      print(code,st,len(d['countries']),sum(len(v) for v in d['inst'].values()),len(d['all']),flush=True);pg.close()
    except Exception as e: print(code,'ERR',str(e)[:120],flush=True)
