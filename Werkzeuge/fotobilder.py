"""Fügt den Blättern 61–365 Commons-Fotos hinzu (geladen auf Michaels PC, fotos.json + Bilddateien).
Aufruf: python3 -I Werkzeuge/fotobilder.py <assets-ordner> <fotos.json> <bildordner>
Mehrfach ausführbar; nach jahrestexte.py erneut ausführen."""
import json, os, re, sys, html, urllib.parse
from PIL import Image
A, FJ, SRC = sys.argv[1:4]
# Nach Sichtprüfung aussortiert: Motiv passt nicht zum Blatt oder stammt aus ganz anderer Gegend
AUS = {62,63,64,74,94,102,129,133,134,167,235,284,286,297,307,314,326,357}
def text(s): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s or ''))).strip()
F = {f['id']: f for f in json.load(open(FJ)) if f['id'] not in AUS or f.get('quelle')}
idx = json.load(open(f'{A}/content/index.json')); n = 0
for e in idx:
    if e['id'] <= 60: continue
    pfad = f"{A}/content/{e['id']}.json"
    d = json.load(open(pfad))
    d['blocks'] = [b for b in d['blocks'] if not (b['type']=='figure' and b.get('kind')=='Foto')]
    e.pop('thumb', None)
    f = F.get(e['id'])
    if f:
        ziel = f"bilder/foto-{e['id']}.jpg"
        im = Image.open(os.path.join(SRC, os.path.basename(f['datei']))).convert('RGB')
        im.thumbnail((1280, 1280)); im.save(f'{A}/{ziel}', quality=82)
        t = im.copy(); t.thumbnail((320, 240)); t.save(f"{A}/vorschau/foto-{e['id']}.jpg", quality=80)
        if f.get('titel'): name = f['titel']
        else:
            name = urllib.parse.unquote(f['commons_seite'].split('File:', 1)[-1])
            name = re.sub(r'\.(jpe?g|png)$', '', name, flags=re.I).replace('_', ' ')
        urheber = text(f.get('urheber'))[:80] or 'Wikimedia Commons'
        lz = f['lizenz']; credits = [{'label': f'{urheber} · Bilddatei', 'url': f['commons_seite']}]
        if f.get('lizenz_url'): credits.append({'label': lz, 'url': f['lizenz_url']})
        else: credits[0]['label'] += ' · ' + ('gemeinfrei' if lz.lower().startswith(('public', 'gemeinfrei')) else lz)
        d['blocks'].insert(next((i+1 for i, b in enumerate(d['blocks']) if b['type']=='paragraph'), 0),
            {'type':'figure','image':ziel,'width':im.width,'height':im.height,'kind':'Foto',
             'alt':name,'caption':name,'credits':credits,'creditText':('Aus der Deutschen Digitalen Bibliothek' if f.get('quelle')=='ddb' else 'Aus Wikimedia Commons')+', für die Handyansicht verkleinert.'})
        e['thumb'] = f"vorschau/foto-{e['id']}.jpg"; n += 1
    json.dump(d, open(pfad, 'w'), ensure_ascii=False, separators=(',', ':'))
json.dump(idx, open(f'{A}/content/index.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(n, 'Blätter mit Foto')
