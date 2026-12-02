import json,urllib.request,ssl,concurrent.futures as cf
U=json.load(open('tools/link_in.json'))
ctx=ssl.create_default_context()
H={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36','Accept':'text/html,*/*','Accept-Language':'fr,en;q=0.8'}
def chk(u):
    for m in ('HEAD','GET'):
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers=H,method=m),timeout=25,context=ctx)
            return u,r.status,r.geturl()
        except urllib.error.HTTPError as e:
            if m=='GET': return u,e.code,None
        except Exception as e:
            if m=='GET': return u,'ERR '+type(e).__name__+' '+str(e)[:80],None
    return u,'?',None
out={}
with cf.ThreadPoolExecutor(24) as ex:
    for u,s,f in ex.map(chk,U): out[u]={'s':s,'final':f,'where':U[u]}
json.dump(out,open('tools/link_out.json','w'),ensure_ascii=False,indent=0)
