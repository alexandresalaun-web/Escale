import re,sys,glob,os,json
sys.path.insert(0,'/home/claude/build/eng');import alias,canon
from collections import defaultdict
A=alias.build()
C=[(cid,i,name,[re.compile(p) for p in pats]) for cid,i,name,pats in A]
NOCANON={'The Chinese University of Hong Kong, Shenzhen','Tec de Monterrey, CDMX','Universidad del Rosario','Victoria University','Universität Wien','Universität Graz','Universidad de los Andes','Universidad de los Andes (Chili)','Australian Catholic University','Australian Catholic University, Brisbane','Universidad Panamericana','Peking University, Guanghua','Peking University HSBC Business School','Shanghai University','Hanken School of Economics','Hanken School of Economics (campus de Vaasa)'}
VAR=defaultdict(list)
for cid,i,name,pats in A:
  if name in NOCANON: continue
  for v in canon.variants(name): VAR[v].append((cid,i,name))
VAR={v:L for v,L in VAR.items() if len(L)==1}
def scan(text):
  t=alias.norm(text);hits={}
  for cid,i,name,ps in C:
    for p in ps:
      m=p.search(t)
      if m: hits[(cid,i)]=(name,t[max(0,m.start()-60):m.end()+40]);break
  ct=canon.ctext(text);spans=[]
  for v,L in VAR.items():
    for m in re.finditer(r'(?:^|(?<=\s))'+re.escape(v)+r'(?=\s|$)',ct):
      pre=ct[:m.start()].split()[-1:]
      if pre and pre[0] not in ('|',): continue
      nxt=ct[m.end():].split()[:1]
      if nxt and nxt[0] in ('science','sciences','technology','tech','applied','economics','business','education','foreign','finance','medical','arts','life','australia','china','qatar','hsbc','shenzhen','malaysia','vietnam','dubai','singapore','campus'): continue
      spans.append((m.start(),m.end(),v,L[0]))
  spans.sort(key=lambda x:-(x[1]-x[0]))
  taken=[]
  for s,e,v,(cid,i,name) in spans:
    if any(s<te and ts<e for ts,te in taken): continue
    taken.append((s,e))
    if (cid,i) not in hits: hits[(cid,i)]=(name,'~'+ct[max(0,s-60):e+40])
  return hits
