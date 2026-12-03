import re
from alias import norm
REP=[(r"\bd'",'of '),(r"'",' '),(r'\b(the|la|le|les|l)\b',' '),
(r'\buniversi(t(e|y|ies|a|at|aet|ait|eit|eta|atea)|dad|dade)\b','univ'),(r'\buniversiteit\b','univ'),(r'\buniwersytet\b','univ'),
(r'\b(of|de|di|do|da|del|du|des|degli studi di|degli studi|della|von|zu)\b',' of '),
(r'\btechni(cal|que|sche|ca|co|cka|ki)\b','tech'),(r'\btechnolog(y|ie|ia|ico|ica)\b','technology'),
(r'\b(polytechnique|politecnico|politecnica|polytechnic|politehnica|politechnika|politecnic)\b','poly'),
(r'\b(nationale|national|nacional|nazionale|nationaal)\b','nat'),(r'\b(institute|institut|instituto|istituto)\b','inst'),
(r'\b(catholique|catolica|catholic|cattolica|katholieke)\b','cath'),(r'\b(pontificale|pontificia|pontifical|pontificia)\b','pont'),
(r'\b(federale|federal|federal)\b','fed'),(r'\b(superieure|superior|superiore)\b','sup'),
(r'\b(ecole|escuela|escola|scuola)\b','school'),(r'\bet\b|\by\b|\be\b|\band\b',' '),(r'[^a-z0-9 ]',' ')]
CITY={'munchen':'munich','monaco':'munich','wien':'vienna','vienne':'vienna','singapour':'singapore','pekin':'beijing','seoul':'seoul','lisbonne':'lisbon','lisboa':'lisbon','varsovie':'warsaw','prague':'prague','praha':'prague','turin':'torino','milan':'milano','rome':'roma','barcelone':'barcelona','seville':'sevilla','valence':'valencia','londres':'london','edimbourg':'edinburgh','copenhague':'copenhagen','sao':'sao','zurich':'zurich','delft':'delft','cracovie':'krakow','bucarest':'bucharest','athenes':'athens','mexico':'mexico','bogota':'bogota','bologne':'bologna','sydney':'sydney'}
def canon(s):
  s=norm(s)
  for a,b in REP: s=re.sub(a,b,s)
  w=[CITY.get(x,x) for x in s.split()]
  s=' '.join(w);s=re.sub(r'\b(of )+',r'of ',s)
  return re.sub(r'\s+',' ',s).strip()
MOD={'cath','pont','tech','poly','nat','fed','state','estadual','technology','metropolitan','open','free','free','medical','agricultural','normal','american','international','european','new','west','east','north','south','central','city','sup','applied','sciences','science'}
def variants(name):
  core=re.sub(r'\s*\([^)]*\)','',name).split(',')[0]
  c=canon(core);V={c}
  m=re.match(r'^(.+?) univ$',c)
  if m and len(m.group(1).split())<=2: V.add('univ of '+m.group(1))
  m=re.match(r'^univ of (.+)$',c)
  if m and len(m.group(1).split())<=2: V.add(m.group(1)+' univ')
  V={re.sub(r'\s+',' ',re.sub(r'\bof\b',' ',v)).strip() for v in V}
  for v in list(V):
    m=re.match(r'^(tech|poly|nat|cath|fed) univ (.+)$',v)
    if m: V.add('univ '+m.group(1)+' '+m.group(2))
    m=re.match(r'^univ (tech|poly|nat|cath|fed) (.+)$',v)
    if m: V.add(m.group(1)+' univ '+m.group(2))
  return {v for v in V if len(v)>=9 and len(v.split())>=2 and any(t not in MOD and t not in ('univ','inst','school','college') for t in v.split())}
def ctext(t):
  return re.sub(r'\s+',' ',re.sub(r'\bof\b',' ',' | '.join(canon(x) for x in re.split(r'[\n|;•·]+',t))))
def find(ct,v):
  for m in re.finditer(r'(?:^|(?<=\s))'+re.escape(v)+r'(?=\s|$)',ct):
    pre=ct[:m.start()].split()[-1:] 
    if pre and pre[0] in MOD: continue
    return m
  return None
