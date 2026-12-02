import json, re, time, urllib.request, html
IDS={"56507":"Aix-Marseille","56510":"Amiens","56116":"Angers","56514":"Bordeaux","56518":"Brest","71872":"Bretagne Sud","56522":"Caen","56526":"Clermont-Auvergne","56530":"Corse","56535":"Dijon","56539":"Grenoble","85041":"Évry Paris-Saclay","56543":"La Rochelle","56667":"Lille","56662":"Limoges","56659":"Lyon","55975":"Metz","56655":"Montpellier","56651":"Nancy","56648":"Nantes","56643":"Nice","64670":"Nouvelle-Calédonie","56641":"Orléans","56671":"Paris-Est","56638":"Paris-Sorbonne","56577":"Pau-Bayonne","56574":"Perpignan","56569":"Poitiers","84644":"Reims-Troyes","56567":"Rennes","56562":"Réunion","56559":"Rouen Normandie","71874":"Saint-Etienne","56135":"Savoie Mont-Blanc","56132":"Strasbourg","56119":"Toulon","56129":"Toulouse","56125":"Tours Val de Loire","56122":"Valenciennes","55971":"Versailles-St-Quentin"}
out={}
rx=re.compile(r'<div class="partenaire"([^>]*)>')
ax=re.compile(r'data-([a-z]+)="([^"]*)"')
for i,n in IDS.items():
  for t in range(3):
    try:
      req=urllib.request.Request(f"https://www.iae-france.fr/en/international-partners/?iae={i}",headers={"User-Agent":"Mozilla/5.0 Escale"})
      h=urllib.request.urlopen(req,timeout=180).read().decode("utf-8","replace")
      L=[]
      for m in rx.finditer(h):
        a={k:html.unescape(v).strip() for k,v in ax.findall(m.group(1))}
        if a.get("lat"):L.append([a.get("nom",""),a.get("ville",""),round(float(a["lat"]),4),round(float(a["lng"]),4)])
      out[n]=L;print(n,len(L),flush=True);break
    except Exception as e:
      print(n,"ERR",e,flush=True);time.sleep(10)
json.dump(out,open("tools/iae_partners.json","w"),ensure_ascii=False,indent=0)
