import sys,glob,os;sys.path.insert(0,'/home/claude/build/eng');import run,scan
O1='/home/claude/escale/tools/eng/out1';O2='/home/claude/escale/tools/eng/out2';WF='/home/claude/build/eng/wf';O4='/home/claude/escale/tools/eng/out4'
SRC={'PONTS':[O1],'ECM':[O1],'EPITA':[O1],'IPSA':[O1],'ESIEE':[O1],'ENSIMAG':[O1],'ECAM':[O2],'ESILV':[O2],'TPT':[O1,O2],'UTC':[O2],'ENSTA':[O2],'X':[O1,O2],'ECLI':[O1,O2],'CS':[WF],'ESTP':[WF],'INSA':[WF],'ISAE':[WF],'ECL':[O4],'ESTACA':[O4],'ISEP':[O4],'JUNIA':[O4,WF],'EPF':[O4,WF],'UTBM':[WF],'ECN':[WF],'UTT':[WF],'INSAR':[WF],'INSACVL':[WF],'INSAT':[WF],'MINES':[WF]}
def texts():
  out={}
  for code,dirs in SRC.items():
    t=''
    for d in dirs:
      for f in sorted(glob.glob(f'{d}/{code}_*.txt')):
        body,_,links=open(f,errors='ignore').read().partition('#####LINKS')
        h=f[:-4]+'.html'
        if d.endswith('out4') and os.path.exists(h):
          import re as _r,html as _h;body+='\n'+_h.unescape(_r.sub(r'<[^>]+>','\n',_r.sub(r'(?s)<(script|style)[^>]*>.*?</\1>','',open(h,errors='ignore').read())))+'\n'+'\n'.join(_h.unescape(x) for x in _r.findall(r'(?:data-location|data-title|title|alt|aria-label)="([^"]{4,120})"',open(h,errors='ignore').read()))
        t+='\n'+body+'\n'+'\n'.join(l.split(' | ',1)[1] for l in links.splitlines() if ' | ' in l)
    out[code]=t
  return out
def hits():
  return {code:scan.scan(t) for code,t in texts().items()}
if __name__=='__main__':
  H=hits();only=sys.argv[1:] or list(H)
  for code in only:
    print('=====',code,len(H[code]))
    for (cid,i),(n,ctx) in sorted(H[code].items()): print(f'{cid}/{i} {n[:34]:34} | {ctx[:100]}')
