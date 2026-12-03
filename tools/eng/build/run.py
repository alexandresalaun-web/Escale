import glob,os,re,sys,json
sys.path.insert(0,'/home/claude/build/eng');import scan
def load(dirs):
  codes={}
  for d in dirs:
    for f in sorted(glob.glob(d+'/*.txt')):
      code=os.path.basename(f).rsplit('_',1)[0];t=open(f,errors='ignore').read()
      body,_,links=t.partition('#####LINKS')
      anchors='\n'.join(l.split(' | ',1)[1] for l in links.splitlines() if ' | ' in l)
      codes.setdefault(code,'');codes[code]+='\n'+body+'\n'+anchors
  return codes
if __name__=='__main__':
  codes=load(sys.argv[2:]);only=sys.argv[1].split(',')
  for code in only:
    h=scan.scan(codes.get(code,''))
    print('=====',code,len(h))
    for (cid,i),(n,ctx) in sorted(h.items()): print(f'{cid}/{i} {n[:40]:40} | {ctx[:110]}')
