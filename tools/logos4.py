# Logos manquants : Wikidata (P154, logo sur Commons) puis icône du site officiel.
# Entrée tools/logos2_in.json, sortie tools/logos2/*.webp et tools/logos2_out.json
import json, urllib.request, urllib.parse, re, os, time, math, io, html
from PIL import Image

IN = json.load(open('tools/logos4_in.json'))
OUTF = 'tools/logos4_out.json'
OUT = json.load(open(OUTF)) if os.path.exists(OUTF) else {}
os.makedirs('tools/logos4', exist_ok=True)
UA = {'User-Agent': 'EscaleBot/1.0 (https://github.com/alexandresalaun-web/Escale)'}
BUA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36'}


def get(url, hdr=UA, t=25):
    for a in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=t).read()
        except Exception as e:
            err = e
            time.sleep(1.5 * (a + 1))
    raise err


def api(**p):
    p['format'] = 'json'
    try:
        return json.loads(get('https://www.wikidata.org/w/api.php?' + urllib.parse.urlencode(p)))
    except Exception:
        return {}


def norm(s):
    import unicodedata
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'\([^)]*\)', ' ', s)
    s = re.sub(r'\b(the|of|de|del|la|le|di|da|do|des|and|y|et|und|at|in)\b', ' ', s)
    return ' '.join(re.sub(r'[^a-z0-9 ]', ' ', s).split())


def sim(a, b):
    a, b = set(norm(a).split()), set(norm(b).split())
    return len(a & b) / max(1, len(a | b))


def dom(u):
    if not u:
        return ''
    h = urllib.parse.urlparse(u if '//' in u else '//' + u).hostname or ''
    h = h.lower().removeprefix('www.')
    p = h.split('.')
    # domaine enregistré approximatif (gère .ac.uk, .edu.au, .com.br...)
    if len(p) >= 3 and len(p[-2]) <= 3 and len(p[-1]) == 2:
        return '.'.join(p[-3:])
    return '.'.join(p[-2:])


def km(a, b, c, d):
    r = math.pi / 180
    return math.hypot((d - b) * r * math.cos((a + c) / 2 * r), (c - a) * r) * 6371


def save(img_bytes, key):
    if img_bytes[:200].lstrip().startswith((b'<svg', b'<?xml')) or b'<svg' in img_bytes[:400]:
        import cairosvg
        img_bytes = cairosvg.svg2png(bytestring=img_bytes, output_width=320)
    im = Image.open(io.BytesIO(img_bytes))
    im.load()
    if im.mode not in ('RGBA', 'RGB'):
        im = im.convert('RGBA')
    if max(im.size) < 48:
        raise ValueError('trop petit')
    s = 256 / max(im.size)
    if s < 1:
        im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    fn = 'tools/logos4/' + re.sub(r'[^a-zA-Z0-9]+', '_', key) + '.webp'
    im.save(fn, 'WEBP', quality=86, method=6)
    return fn


def wikidata(it):
    names = [it['n'], it['n'].split(',')[0], re.sub(r'\([^)]*\)', '', it['n']).strip()]
    m = re.search(r'\(([^)]{2,14})\)', it['n'])
    if m:
        names.append(m.group(1))
    if it['k'].startswith('S/'):
        names.append(it['n'] + ' école')
    cand = []
    for n in dict.fromkeys(x for x in names if x):
        for lang in ('en', 'fr', 'es', 'zh', 'ko', 'ja', 'pt', 'it', 'de'):
            j = api(action='wbsearchentities', search=n, language=lang, uselang=lang, type='item', limit=7)
            cand += [x['id'] for x in j.get('search', [])]
    cand = list(dict.fromkeys(cand))[:25]
    if not cand:
        return None
    j = api(action='wbgetentities', ids='|'.join(cand), props='claims|labels|aliases', languages='en|fr|es')
    best = None
    for q, e in j.get('entities', {}).items():
        c = e.get('claims', {})

        def vals(p):
            return [x['mainsnak'].get('datavalue', {}).get('value') for x in c.get(p, []) if x['mainsnak'].get('datavalue')]
        logos = vals('P154') or vals('P8972')
        if not logos:
            continue
        labs = [v.get('value') for v in e.get('labels', {}).values()] + [a.get('value') for v in e.get('aliases', {}).values() for a in v]
        s = max((sim(it['n'], l) for l in labs if l), default=0)
        webs = vals('P856')
        dm = it.get('url') and any(dom(w) == dom(it['url']) for w in webs)
        co = vals('P625')
        dist = km(it['lat'], it['lon'], co[0]['latitude'], co[0]['longitude']) if co and it['k'][0] != 'S' else None
        score = (3 if dm else 0) + s + (0.5 if dist is not None and dist < 60 else 0)
        ok = dm or (s >= 0.6 and (dist is None or dist < 80))
        if ok and (not best or score > best[0]):
            best = (score, q, logos[0], bool(dm), round(s, 2), dist and round(dist))
    return best


ICON = re.compile(r'<link[^>]+>', re.I)


IMG = re.compile(r'<img[^>]+>', re.I)


def site_logo(url):
    page = get(url, BUA, 20).decode('utf-8', 'ignore')
    head = page[:int(len(page) * 0.5)]
    for tag in IMG.findall(head):
        t = tag.lower()
        if 'logo' not in t:
            continue
        m = re.search(r'(?:src|data-src)=["\']([^"\']+)', tag, re.I)
        if not m or m.group(1).startswith('data:'):
            continue
        u = urllib.parse.urljoin(url, html.unescape(m.group(1)))
        try:
            return u, get(u, BUA, 20)
        except Exception:
            pass
    return None


def s2(url):
    u = 'https://www.google.com/s2/favicons?sz=256&domain_url=' + urllib.parse.quote(url, safe='')
    b = get(u, BUA, 20)
    im = Image.open(io.BytesIO(b))
    if max(im.size) < 96:
        raise ValueError('petite icône')
    return u, b


def site_icon(url):
    page = get(url, BUA, 20).decode('utf-8', 'ignore')
    base = url
    links = []
    for tag in ICON.findall(page):
        rel = re.search(r'rel=["\']([^"\']+)', tag, re.I)
        href = re.search(r'href=["\']([^"\']+)', tag, re.I)
        if not rel or not href:
            continue
        r = rel.group(1).lower()
        if 'apple-touch-icon' in r or ('icon' in r and 'mask' not in r):
            sz = re.search(r'sizes=["\'](\d+)', tag)
            links.append(((200 if 'apple' in r else 0) + (int(sz.group(1)) if sz else 32), urllib.parse.urljoin(base, html.unescape(href.group(1)))))
    links.sort(reverse=True)
    for _, u in links[:4]:
        try:
            return u, get(u, BUA, 20)
        except Exception:
            pass
    return None


for n, it in enumerate(IN):
    k = it['k']
    if k in OUT and OUT[k].get('file'):
        continue
    rec = {'n': it['n']}
    try:
        b = None if it.get('bad') and it.get('wd') else wikidata(it)
        if b:
            rec.update(q=b[1], src='commons', f=b[2], dm=b[3], sim=b[4], km=b[5])
            u = 'https://commons.wikimedia.org/wiki/Special:FilePath/' + urllib.parse.quote(b[2]) + '?width=320'
            rec['file'] = save(get(u), k)
    except Exception as e:
        rec['err1'] = str(e)[:120]
    for fn_, tag in ((site_logo, 'sitelogo'), (site_icon, 'site'), (s2, 's2')):
        if rec.get('file') or not it.get('url'):
            break
        try:
            r = fn_(it['url'])
            if r:
                rec.update(src=tag, f=r[0])
                rec['file'] = save(r[1], k)
        except Exception as e:
            rec['err_' + tag] = str(e)[:120]
    OUT[k] = rec
    if n % 25 == 0:
        json.dump(OUT, open(OUTF, 'w'), ensure_ascii=False, indent=0)
        print(n, sum(1 for v in OUT.values() if v.get('file')), flush=True)
    time.sleep(0.2)
json.dump(OUT, open(OUTF, 'w'), ensure_ascii=False, indent=0)
print('fini', sum(1 for v in OUT.values() if v.get('file')), '/', len(IN))
