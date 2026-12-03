# Escale, collecte complète des partenaires (déc. 2026)
Pipeline:
- IAE: /home/claude/build/iae/iae_partners.json (IAE France, coords), txt de sites (lyon, mtp, dijon, upec, uge, poitiers), dauphine.txt
- Écoles: tools/schools_out (SKEMA, NEOMA via Action schools.yml), tools/probe_out (sonde probe.yml), parse1.py (SKEMA NEOMA HEC IESEG ESCP), parse_emlyon.py, parse2.py (EFREI AM GEM pdf)
- Restent: KEDGE (timeout), EDHEC/ICN/EMS (navigation pendant evaluate), RSB (pages /page/N 404, chercher pagination réelle), INSA (accès refusé), ECE (liste non rendue), ESSCA (sous-pages vides), EMN, ESSEC/TBS/TSM/Audencia/MBS/BSB/BBS/Clermont/Excelia (pas de liste trouvée), ESIEE (esiee.fr/en/international/academic-partners), Ensimag (ensimag.grenoble-inp.fr/en/companies/academic-partners)
- Géocodage: tools/geo2.py + workflow geo2.yml (cache tools/geo_cache.json)
- Choix Alex: toutes les villes avec au moins un partenariat, toutes les universités, fiches rédigées partout (même niveau que les 73), audit des 73 plus tard.
- Fait (browser pane, déc. 2): raw/EDHEC.txt (nom|pays), raw/RSB.txt (nom|PAYS - Ville), raw/ICN.txt (partiel, 48 sur 140 publiés), raw/EMS.txt (pays|ville|nom), raw/KEDGE.txt (nom|ville|pays)
- Géocodage lancé (geo2.yml) sur 3077 requêtes de collect.py (avant EDHEC/RSB/ICN/EMS/KEDGE) -> relancer avec les nouvelles

## Liste maîtresse
- cluster.py -> newcities.json (villes hors des 73, triées par nb d'écoles). 1er passage: 743 villes (325 avec 1 seule école).
- raw/ESSCA.txt ajouté. geo2 relancé à 12:50 UTC pour ~1100 nouvelles requêtes.

## Pipeline d'une nouvelle fiche (comme les lots précédents)
1. new/cities_X.py : dicts complets (voir new/cities_a.py), unis = toutes les universités partenaires de la ville (nom, desc, url, lat, lon)
2. genX.py (copie de gen3.py) -> new_dataX.js, ph_X.js ; ajouter dans build.py comme new_data3.js
3. LC (livingcost.org), CL climat (ajouter dans escale/tools/cities_ll.json puis workflow climate.yml), FLY, LOGO (logos.yml), VIDS : voir data_c.py
4. Photos Unsplash (photos_X.txt: id;photoId|auteur;...), pays nouveaux dans CTRY_JS (France Diplomatie, visas)
5. Transports trans.js (TR, PASS), guides gen_guides.py, POI pois_b.py
6. Rattacher les partenaires: PART pour chaque école (codes ECOL), y compris les nouvelles écoles (EDHEC, RSB...) dans les 73 villes existantes
Lot 1 prévu: Vilnius, Athènes, Hanoï, Sherbrooke, Bratislava, Riga, Tallinn, Porto, Rotterdam, Grenade

## 2 déc. 2026, lot 1 en ligne (commit 20097c4, artefact 1796219153-6507)
- Villes : vilnius athenes hanoi sherbrooke bratislava riga tallinn porto rotterdam grenade.
- Fichiers : lot1/texts.py (textes), lot1/unis.py + unis_codes.json (unis + codes écoles), lot1/extra.py (vols, logement, vidéos, EUC, SEC, POI),
  data_l1.py (LC livingcost via Action lc.yml, climat Wikipédia via wx.yml + Open-Meteo pour jours de pluie manquants), gen4.py -> new_data4.js + part_l1.js,
  g_city5.py (guides), g_country.py K.update (5 pays), trans.js (TR/PASS), photos_l1.txt -> ph_l1.js, images site/img via /tmp/uns/make.py.
- Photos : ids Unsplash relevés dans le volet navigateur (DOM de la page de recherche, pas l'API), choix sur planche contact.
- /tmp/cities.json et /tmp/lc.json doivent contenir les nouvelles villes avant gen_guides.py.
- Artefact : build.py écrit artifact.html (photos en paquets data: dans artifact_img/, servis sous imgpk/) car limite 512 fichiers et pas d'images externes.
- Reste : logos des nouvelles unis (Wikidata P154), University of the Aegean (pas Athènes), The Hague Univ (ville à part).

## 2 déc. 2026, lot 2 en ligne (commit f6b761d, artefact 1796220646-76f0)
- monterrey montevideo lappeenranta newdelhi nagoya gand linkoping pampelune cologne valparaiso. Fichiers lot2/*, data_l2.py, gen5.py, g_city6.py, ph_l2.js, photos_l2.txt.
- Décision Alex : on garde l'affichage actuel, objectif ~150 villes au total, les plus partagées d'abord, par lots de 10.
- cluster.py : rayon 20 km + même pays ; placed.json = lignes placées. Unis d'une ville = regex sur les lignes à < 35 km.
- Exclus pour sécurité (France Diplomatie) : Beyrouth (Liban formellement déconseillé / orange), Russie (Saint-Pétersbourg, Moscou).
- Lot 3 prévu : Puebla, Maastricht (+ Liège à part), Bucarest, Venise, Zagreb, Mayence, Francfort, Groningue, Odense, Turku (vérifier).
- Audit à faire : PVT Corée passé à 35 ans en mars 2026 (fiche Séoul).
- logic10 : "Depuis Paris … en train, sans avion" si time contient "en train".

## Lot 3 (déployé le 2 décembre 2026, artifact 1796221530-6781)
Puebla, Maastricht, Liège, Bucarest, Zagreb, Mayence, Francfort, Groningue, Odense, Turku. Total 103 villes.
Mayence : pas de tableau climat Wikipédia, normales Open-Meteo 2015-2024 (soleil ×0.67).
Roumanie et Croatie ajoutées (EUC g3, SEC, K logement).
Suite : lot 4 (Venise puis classement des clusters, sans Beyrouth ni Russie), puis partenaires des 73 anciennes villes (wd.yml).

## Lot 4 (déployé le 2 décembre 2026, artifact 1796247276-f691)
Venise, Curitiba, Cali, Sofia, Bilbao, Ljubljana, Innsbruck, Bochum, Cork, Münster. Total 113 villes.
Photos : le volet navigateur n'était plus joignable, donc Wikimedia Commons via commons.yml (tools/commons.py, commons_in.json), planches /tmp/cm/sheet.py, choix dans /tmp/cm/make4.py. Crédits auteur + licence + lien dans window.CMC (ph_l4.js), affichés dans #credits2 en pied de page. sources.html mis à jour.
Cork : pas de tableau Wikipédia, soleil = Met Éireann Cork Airport 1981-2010 (1428 h), le reste Open-Meteo.
Cali : France Diplomatie classe la ville en vigilance renforcée, routes de la région déconseillées. Fiche prudente.
Visa Colombie corrigé partout (visa V Estudiante, sans visa jusqu'à 180 jours), y compris Bogotá.
Bulgarie et Slovénie ajoutées (EUC, SEC, K).
Suite : lot 5 (Glasgow, Limerick, Bergen, Oulu, Guadalajara, Taichung, Rabat, Daejeon, Málaga, Halifax...), puis partenaires des 73 anciennes villes.

## Lot 5 (déployé le 2 décembre 2026, artifact 1796247933-b686)
Glasgow, Limerick, Bergen, Oulu, Guadalajara, Taichung, Rabat, Daejeon, Málaga, Halifax. Total 123 villes.
Photos Unsplash de nouveau : dans le volet navigateur, fetch des pages /fr/s/photos/<q> et DOMParser (fonction window.ext), seulement images.unsplash.com/photo- (exclut Unsplash+). Listes /tmp/uns/l5.json, planches sheet5.py, choix make5.py.
GR/VIS ajoutés dans gen8 pour GB, TW, MA, KR, MX.
Suite : lot 6 depuis le classement des clusters (sans Beyrouth ni Russie), puis partenaires des 73 anciennes villes.

## Lot 6 (déployé le 2 décembre 2026, artifact 1796248882-d98c)
Hambourg, Anvers, Saint-Gall, Nuremberg, Tilburg, Sheffield, Salamanque, Iași, Kozhikode, Vallendar. Total 133 villes.
Bloc #contribuer remplacé : Ta destination n'a pas encore de fiche ? Formulaire qui ouvre un mailto prérempli vers CONTACT (logic10.js, première ligne). Tant que CONTACT vaut __CONTACT__, le bloc est masqué et la recherche vide affiche Aucune destination trouvée. Avec une adresse, la recherche vide propose Demande-la (pointerdown, préremplit la ville). Attention : changer CONTACT change le hash CSP, toujours rebuild.
Tilburg : PASS livingcost à 119 €, chiffre élevé mais sourcé.
Couverture des accords relevés : 53 % avec 123 villes (médiane par école 51 %, min 16 %).
Suite : adresse mail d'Alex pour activer le bloc, puis lot 7 (Krems, Moscou et Saint-Pétersbourg exclus, Jyväskylä, Vaasa, Kristiansand, Canberra, Perth, San José, Macao, Kaohsiung, Canton, Wuhan, Nicosie...).

## Lot 7 (déployé 2 décembre 2026)
Kaohsiung, Canton, Wuhan, Perth, Canberra, Jyväskylä, Vaasa, San José (Costa Rica), Macao, Nicosie. Total 143 villes.
Nouveaux pays dans CTRY (DL7.CTRY_JS) : Costa Rica, Chine (Macao). Chypre ajoutée dans EUC/SEC et g_country. Drapeau mo ajouté.
Macao : livingcost à l'URL /cost/china/macau. BNBU exclue (Zhuhai). Photo de Nicosie prise côté sud.
Suite : lot 8 pour finir vers 150 (Krems, Kristiansand...), puis partenaires des 73 anciennes villes et audit des vieilles fiches.

## Lot 8 (déployé 2 décembre 2026)
Kristiansand, Krems, Birmingham, Leipzig, Lund, Trondheim, Graz, Galway, Poznań, Newcastle. Total 153 villes. Aucun nouveau pays.
CONTACT = contact.escale.app@gmail.com (bloc Ta destination n'a pas encore de fiche actif).
Graz : Eurowings annonce 2 vols par semaine CDG-GRZ mais Kayak/Skyscanner n'en voient pas : la fiche dit pas de vol direct régulier.
Artefact : imgpk dépasse 64 Mio en 2 lots, publier en 4 appels (p0-p10, p11-p19, p20-p27+s, index+guides). Toujours enchaîner base_version, jamais en parallèle.
Suite : partenaires des 73 anciennes villes, audit des vieilles fiches. Candidats lot 9 : Växjö, Rimouski, Reutlingen, Nijmegen, Loughborough, Kolkata, Kaunas, Daegu, Cádiz, Ankara.

## 150 villes + partenaires des 73 villes d'origine (2 déc. 2026, artefact 1796251055-2fd8)
- Krems, Kristiansand, Galway retirées (choix d'Alex, 150 pile). Données gardées : parked/ (images, textes, unis, guides, photos). Filtres PARK en fin de lot8/extra.py, texts.py, unis.py, g_city12.py.
- Partenaires des 73 villes : old/rules.py (regex par ville -> index, ville:index, N:nouvelle uni), old/apply.py -> old/out.json, old/gen.py -> old_add.js (chargé après part_l8 dans build.py). 180 rattachements de codes, 91 universités ajoutées. Rattachement par nom à l'exécution (findIndex), pas par index.
- Ignorés volontairement : universités hors de la ville (Pavie, Modène, Lucerne, Malmö, Stony Brook...), programmes Extension/Continuing/Professional Studies, géocodages faux (Batam, Thammasat à Singapour...).
- IAE_TOUL -> TSM (même école). IAE_BRES (Brest) et IAE_BRET (Bretagne Sud) ajoutés dans IECOL.
- Suite : audit des fiches (données de toutes les villes).

## Audit (3 déc. 2026, artefact 1796279371-b7ca)
Fait : contrôles auto (unis sans école, coords > 70 km, LC/PASS/temps/photos manquants : rien), coût de la vie (livingcost inchangé depuis le 21 juin 2026, rien à rafraîchir), sécurité France Diplomatie pays par pays (Turquie et Qatar -> r, Argentine et Chili -> n, Tunisie texte), vols (EVA seul direct Taipei, Hsinchu code TPE, Manille AF saisonnier, Monterrey toute l'année), AMI 1-10 mois, Erasmus+ (fourchette, UK 2027-28), liens (workflow linkcheck.yml + tools/link_in.json -> link_out.json ; 403 = blocage anti-robot, ignoré).
Reste : frais de visa pays par pays non tous revérifiés (US, UK, Australie, NZ vérifiés), textes vie/quartiers non relus, drapeau direct incohérent pour les villes desservies par un aéroport voisin (Kyoto, Sherbrooke, Bratislava vs Odense, Salamanque).
Frais de visa (3 déc., artefact 1796279558-1eb2) : Japon 85 € (15 000 ¥ depuis le 1er juillet 2026), Corée 60-100 €, Hong Kong 70-160 € (HK$330 + parrainage université), Chine 111 € confirmé, Indonésie E30B 6 M IDR confirmé. Non revérifiés faute de source officielle : Inde, Thaïlande (montant hors service), Malaisie, Vietnam, Philippines, Argentine, Chili, Émirats.
Vol direct (3 déc., artefact 1796279737-0ea8) : règle = vol sans escale depuis Paris jusqu'à un aéroport à 1 h 30 max de la ville. Passés à oui : Odense, Salamanque, Sheffield, Macao, Grenade, Saint-Gall, Taichung, Kaohsiung. Passés à non : Sherbrooke, Puebla. Les villes desservies en train gardent leur réglage.
Relecture : lint sur 25 000 textes (tirets longs, guillemets, ponctuation) : 3 guillemets retirés. Formulations corrigées : Maastricht (une des plus anciennes), Québec (seule ville fortifiée au nord du Mexique).

## 3 déc. 2026, écoles d'ingénieurs (commit 07ed1ad, artefact 1796295092-db49)
- 14 écoles ajoutées (type i) : PONTS, ECM, EPITA, IPSA, ECAM, ESILV, TPT, UTC, ENSTA, X, ECLI, CS, ESTP, ISAE. ESIEE, ENSIMAG, INSA Lyon complétés.
- Pipeline : escale/tools/eng (probe_eng.py + workflow eng.yml, Playwright, DataTables déplié), sorties out1/out2 ; listes CS, ESTP, INSA, ISAE relevées via WebFetch (build/eng/wf).
- Rattachement : build/eng (alias.py regex par université, canon.py formes françaises et natives, scan.py, all.py, newunis.py, gen_eng.py -> eng_add.js).
- newunis.SPLIT : 38 entrées institutionnelles créées à côté des entrées business school (TUM, Tsinghua, SJTU, Tongji, Aalto, MIT, UC Berkeley...). Les codes des écoles d'ingé déjà posés sur l'entrée business sont déplacés au runtime (ESPLIT).
- newunis.NEW : 27 universités nouvelles (ETH Zürich, TU Delft à Rotterdam, TU Darmstadt à Francfort, TU Graz, TU Hamburg, IIT Delhi, Caltech, EMI, ENIT, EHTP, UTFSM...).
- Non faites (liste non publique ou outil illisible) : Centrale Lyon, Centrale Nantes (MoveON), Mines Paris, IMT Atlantique (carte image), INSA Toulouse, INSA Rennes, N7, UTT (MoveON), UTBM, EPF, Junia, ISEP, ESTACA.
- ISAE et Centrale Lille : listes partielles (partenaires cités sur leur site seulement).
- 3 déc. (suite, commit 7527f0e) : 12 écoles de plus. MoveON public (ECN, UTT, INSA Rennes, INSA CVL) via l'appel ajax de la page elle-même (tools/eng/moveon.py) ; Centrale Lyon (5 pages), ESTACA, ISEP (attributs HTML) ; INSA Toulouse (PDF appel à projets 2024) ; Mines Paris, EPF, Junia, UTBM : listes partielles tirées de leurs pages officielles. IMT Atlantique et N7 non publics (intranet, portail).

## Pages villes (déc. 2026)
- gen_pages.py génère site/<id>/index.html (150 villes), site/destinations/ et site/sitemap.xml. À lancer APRÈS build.py.
- Il lit /tmp/X.json et /tmp/RG.json : retirer la CSP de site/index.html, injecter le hook __X/__RG juste après la ligne `for(const[id,n,cs]of ECOD)`, servir en site/_audit.html, lancer /tmp/dump.py puis récupérer window.__RG(). Supprimer _audit.html avant déploiement.
- Frais de visa revérifiés (déc. 2026) : Inde 45-80 € (VFS), Thaïlande 70-120 € (ED + prolongation), Philippines 180-300 € (9f + ACR), Argentine 20-60 € (32 UMSM), Chili 15-150 € (selon nationalité), Émirats 250-600 €.
