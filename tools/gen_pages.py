import json,html,os,re,datetime
X=json.load(open('/tmp/X.json'));RG=json.load(open('/tmp/RG.json'))
BASE='https://alexandresalaun-web.github.io/Escale/'
E_=html.escape
ECON={e[0]:e[1] for e in X['ECOL']}
SEC={'n':'Vigilance normale','r':'Vigilance renforcée','p':'Prudence'}
def fr(n): return f'{int(round(n)):,}'.replace(',',' ')
def rng(a): return f'{fr(a[0])} à {fr(a[1])} €'
css=open('site/sources.html').read().split('<style>')[1].split('</style>')[0]
css=css.replace('url(fonts/','url(../fonts/')
EXTRA_CSS='''.kf{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:24px 0}.kf div{background:#141a46;border-radius:14px;padding:14px 16px}.kf span{display:block;font-size:13px;color:#aab1dd}.kf b{font-size:19px}.kf small{display:block;font-size:13px;font-weight:400;color:#aab1dd}
.cta{display:inline-block;background:#ff7aa9;color:#0b1030;font-weight:700;padding:12px 20px;border-radius:12px;text-decoration:none;margin:8px 0 24px}
ul.u{padding-left:0;list-style:none}ul.u li{background:#141a46;border-radius:12px;padding:12px 16px;margin:8px 0}ul.u small{display:block;color:#aab1dd}ul.u em{font-style:normal;color:#ffc2d6;font-size:14px}
.cl{columns:3 180px;padding-left:18px}.cl li{margin:2px 0}'''
HEAD='''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data:; base-uri 'none'; form-action 'none'">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{base}og.jpg">
<meta property="og:locale" content="fr_FR">
<meta name="theme-color" content="#0b1030">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<style>{css}
{extra}</style>
</head>
<body>
'''
FOOT='''<footer><p>Chiffres indicatifs vérifiés en novembre 2026, accords relevés en novembre et décembre 2026 : à confirmer auprès de ton école et des sites officiels avant de partir. <a href="../sources.html">Sources et méthode</a> · <a href="../sources.html#mentions">Mentions légales et confidentialité</a> · <a href="../destinations/">Toutes les destinations</a></p></footer>
</main>
</body>
</html>
'''
def nav(): return '<main class="wrap"><p><a href="../">Escale</a> · comparateur de destinations d\'études</p>\n'
pages=[]
for c in X['C']:
  cid=c['id'];city=c['city'];ctry=c['country']
  ct=X['CTRY'].get(ctry,{})
  unis=[]
  for i,u in enumerate(c['unis']):
    codes=X['PART'].get(f'{cid}/{i}',[])
    names=sorted({ECON.get(k,k) for k in codes if k in ECON},key=str.lower)
    unis.append((u[0],u[1] if len(u)>1 else '',names))
  nb=sum(1 for u in unis if u[2])
  bud=RG.get(cid);room=c.get('house',{}).get('room')
  desc=f"Étudier à {city} ({ctry}) : budget de {rng(bud)} par mois, loyer, vols, visa, climat et {len(unis)} universités avec leurs écoles françaises partenaires."
  title=f"Étudier à {city} : budget, logement, universités partenaires · Escale"
  url=f'{BASE}{cid}/'
  b=[HEAD.format(title=E_(title),desc=E_(desc),url=url,base=BASE,css=css,extra=EXTRA_CSS),nav()]
  b.append(f'<h1>Étudier à {E_(city)}</h1>\n<p class="lead">{E_(ctry)}, {E_(c["reg"])}. {E_(c.get("vibe",""))}</p>\n')
  b.append(f'<a class="cta" href="../#{cid}">Ouvrir la fiche complète de {E_(city)}</a>\n')
  kf=[('Budget par mois',rng(bud)+'<small> loyer compris</small>' if bud else '')]
  if room: kf.append(('Chambre en colocation',rng(room)))
  kf.append(('Aller-retour depuis Paris','dès '+fr(c['fly'][0])+' €'))
  kf.append(('Jours de soleil par an','environ '+str(c['sunny']) if c.get('sunny') else fr(c['sun'])+' h'))
  if ct.get('sec'): kf.append(('Sécurité',SEC.get(ct['sec'][0],'')))
  b.append('<div class="kf">'+''.join(f'<div><span>{a}</span><b>{v}</b></div>' for a,v in kf if v)+'</div>\n')
  b.append(f'<h2>Vivre à {E_(city)}</h2>\n<p><strong>Langue :</strong> {E_(c.get("lang","").rstrip('.'))}.</p>\n<p><strong>Climat :</strong> {E_(c.get("clim",""))}</p>\n')
  if c.get('foodTxt'): b.append(f'<p><strong>Manger :</strong> {E_(c["foodTxt"])}</p>\n')
  if c.get('jobs'): b.append(f'<p><strong>Emploi et stages :</strong> {E_(c["jobs"].rstrip('.'))}.</p>\n')
  b.append(f'<h2>Visa et sécurité</h2>\n<p><strong>Visa étudiant :</strong> {E_(c.get("visa","").rstrip('.'))}.</p>\n')
  if ct.get('visa',{}).get('s'): b.append(f'<p>{E_(ct["visa"]["s"])}</p>\n')
  if ct.get('sec'): b.append(f'<p><strong>{SEC.get(ct["sec"][0],"")} :</strong> {E_(ct["sec"][1])}</p>\n')
  b.append(f'<h2>Universités à {E_(city)} et écoles françaises partenaires</h2>\n<p>{len(unis)} établissements, dont {nb} avec au moins une école française partenaire dans notre base.</p>\n<ul class="u">')
  for n,d,names in unis:
    b.append(f'<li><strong>{E_(n)}</strong><small>{E_(d)}</small>'+(f'<em>Partenaire de : {E_(", ".join(names))}</em>' if names else '')+'</li>')
  b.append('</ul>\n')
  b.append(f'<a class="cta" href="../#{cid}">Comparer {E_(city)} avec d\'autres villes</a>\n')
  b.append(FOOT)
  os.makedirs(f'site/{cid}',exist_ok=True)
  open(f'site/{cid}/index.html','w').write(''.join(b))
  pages.append((cid,city,ctry,c['reg']))
# destinations index
regs={}
for cid,city,ctry,reg in pages: regs.setdefault(reg,[]).append((city,ctry,cid))
title='Toutes les destinations d\'études · Escale';desc=f'Les {len(pages)} villes comparées par Escale pour un semestre ou une année d\'études à l\'étranger : budget, logement, visa et universités partenaires.'
b=[HEAD.format(title=E_(title),desc=E_(desc),url=BASE+'destinations/',base=BASE,css=css,extra=EXTRA_CSS),nav(),f'<h1>Toutes les destinations</h1>\n<p class="lead">{E_(desc)}</p>\n<a class="cta" href="../">Ouvrir le comparateur</a>\n']
for reg in sorted(regs):
  b.append(f'<h2>{E_(reg)}</h2><ul class="cl">'+''.join(f'<li><a href="../{cid}/">{E_(city)}</a> <small>{E_(ctry)}</small></li>' for city,ctry,cid in sorted(regs[reg]))+'</ul>\n')
b.append(FOOT);os.makedirs('site/destinations',exist_ok=True);open('site/destinations/index.html','w').write(''.join(b))
d=datetime.date.today().isoformat()
sm=['<?xml version="1.0" encoding="UTF-8"?>','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u in ['','destinations/','sources.html']+[f'{p[0]}/' for p in pages]: sm.append(f'<url><loc>{BASE}{u}</loc><lastmod>{d}</lastmod></url>')
sm.append('</urlset>');open('site/sitemap.xml','w').write('\n'.join(sm))
print(len(pages),'pages')
