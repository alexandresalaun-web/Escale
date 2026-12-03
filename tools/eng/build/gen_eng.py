import sys,re,json;sys.path.insert(0,'/home/claude/build/eng')
import all as A,alias,newunis as NU
U=json.load(open('unis.json'));NAME={(c,i):n for c,i,n,_ in U}
SCH={'PONTS':'École des Ponts','ECM':'Centrale Méditerranée','EPITA':'EPITA','IPSA':'IPSA','ECAM':'ECAM LaSalle','ESILV':'ESILV','TPT':'Télécom Paris','UTC':'UTC Compiègne','ENSTA':'ENSTA','X':'Polytechnique (X)','ECLI':'Centrale Lille','CS':'CentraleSupélec','ESTP':'ESTP','ISAE':'ISAE-Supaero','ECL':'Centrale Lyon','ECN':'Centrale Nantes','MINES':'Mines Paris','INSAT':'INSA Toulouse','INSAR':'INSA Rennes','INSACVL':'INSA Centre Val de Loire','UTT':'UTT Troyes','UTBM':'UTBM','EPF':'EPF','JUNIA':'Junia','ISEP':'ISEP','ESTACA':'ESTACA'}
ENG=['AM','ECE','EFREI','ENSIMAG','ESIEE','INSA']+list(SCH)
T=A.texts();H=A.hits()
NEWRX=[(k,[re.compile(p) for p in n[6]]) for k,n in enumerate(NU.NEW)]
tgt={}
for code in A.SRC:
  S=set()
  for (c,i),_ in H[code].items():
    if (code,c,i) in NU.SKIP: continue
    if (c,i) in NU.SPLIT and (code,c,i) not in NU.KEEP: S.add((c,NU.SPLIT[(c,i)][0]))
    else: S.add((c,NAME[(c,i)]))
  t=alias.norm(T[code])
  for k,ps in NEWRX:
    if any(p.search(t) for p in ps): S.add((NU.NEW[k][0],NU.NEW[k][1]))
  tgt[code]=S
add={}
for (c,i),v in NU.SPLIT.items(): add.setdefault(c,[]).append(list(v))
for n in NU.NEW: add.setdefault(n[0],[]).append(list(n[1:6]))
inv={}
for code,S in tgt.items():
  for c,n in S: inv.setdefault((c,n),[]).append(code)
ecod=[[c,n,sorted(v)] for (c,n),v in sorted(inv.items())]
used={(c,n) for c,n in inv}
P=json.load(open('/tmp/X.json'))['PART']
moved={(k[0],v[0]) for k,v in NU.SPLIT.items() if any(x in ENG for x in P.get(f'{k[0]}/{k[1]}',[]))}
add={c:[u for u in L if (c,u[0]) in used or (c,u[0]) in moved] for c,L in add.items()}
print('moved-only',sorted(moved-used))
add={c:L for c,L in add.items() if L}
split=[[c,NAME[(c,i)],v[0]] for (c,i),v in NU.SPLIT.items()]
ecol=[[k,v,'i'] for k,v in SCH.items()]
js='/* Écoles d\'ingénieurs : partenaires publiés par les écoles (pages et listes officielles), relevés en décembre 2026 */\n'
js+='const EECOL='+json.dumps(ecol,ensure_ascii=False)+';for(const x of EECOL){if(!ECON[x[0]]){ECOL.push(x);ECON[x[0]]=x[1]}}\n'
js+='const EADD='+json.dumps(add,ensure_ascii=False)+';\n'
js+='const ESPLIT='+json.dumps(split,ensure_ascii=False)+';\n'
js+='const ECOD='+json.dumps(ecod,ensure_ascii=False)+';\n'
js+='const EENG='+json.dumps(ENG)+';\n'
js+='''for(const[id,L]of Object.entries(EADD)){const c=C.find(x=>x.id===id);if(!c)continue;for(const u of L){if(c.unis.some(x=>x[0]===u[0]))continue;c.unis.push([u[0],u[1]]);const i=c.unis.length-1;if(EXTRA[id])EXTRA[id].unis[i]=u[2];if(GEO[id])GEO[id].u[i]=[u[3],u[4]]}}
for(const[id,o,n]of ESPLIT){const c=C.find(x=>x.id===id);if(!c)continue;const a=c.unis.findIndex(u=>u[0]===o),b=c.unis.findIndex(u=>u[0]===n);if(a<0||b<0)continue;const ka=id+"/"+a,kb=id+"/"+b,mv=(PART[ka]||[]).filter(x=>EENG.includes(x));if(mv.length){PART[ka]=PART[ka].filter(x=>!EENG.includes(x));PART[kb]=[...new Set([...(PART[kb]||[]),...mv])]}}
for(const[id,n,cs]of ECOD){const c=C.find(x=>x.id===id);if(!c)continue;const i=c.unis.findIndex(u=>u[0]===n);if(i<0){console.warn("ECOD",id,n);continue}const k=id+"/"+i;PART[k]=[...new Set([...(PART[k]||[]),...cs])]}
'''
open('/home/claude/build/eng_add.js','w').write(js)
print({k:len(v) for k,v in tgt.items()})
print('unis added',sum(len(v) for v in add.values()),'links',sum(len(v[2]) for v in ecod))
json.dump({k:sorted(v) for k,v in tgt.items()},open('targets.json','w'),ensure_ascii=False,indent=0)
