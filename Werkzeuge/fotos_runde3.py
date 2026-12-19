"""Runde 3 der Commons-Fotos: Auswahl nach Sichtprüfung (19.12.2026), je Blatt ein Bild mit deutscher Bildunterschrift.
Aufruf: python3 -I fotos_runde3.py <auswahl.txt> <kandidaten-n.json> <runde3-ordner> <fotos-alle.json> <bildordner>
auswahl.txt: je Zeile id:n:Bildunterschrift. Hängt Einträge (quelle='runde3') an fotos-alle.json an; mehrfach ausführbar."""
import json, os, sys
from PIL import Image
SEL, KJ, SRC, FJ, OUT = sys.argv[1:6]
K = {(x['id'], x['n']): x for x in json.load(open(KJ))}
alle = [f for f in json.load(open(FJ)) if f.get('quelle') != 'runde3']
AUS = {62,63,64,74,94,102,129,133,134,167,235,284,286,297,307,314,326,357}  # wie in fotobilder.py: dort aussortiert
bel = {f['id'] for f in alle if f.get('quelle') or f['id'] not in AUS}
n = 0
for z in open(SEL, encoding='utf-8'):
    z = z.strip()
    if not z: continue
    i, nn, cap = z.split(':', 2); i = int(i); nn = int(nn)
    if i in bel: print('schon mit Bild:', i); continue
    k = K[(i, nn)]
    datei = f'r3-{i}-{nn}.jpg'
    Image.open(os.path.join(SRC, k['file'])).convert('RGB').save(os.path.join(OUT, datei), quality=90)
    urh = k['author']
    if k['titel'].startswith('Bundesarchiv'): urh = 'Bundesarchiv, ' + k['titel'].split(' --')[0].split(',')[0].replace('Bundesarchiv ', '')
    elif urh.lower().startswith(('autor/-in unbekannt', 'unbekannt')): urh = 'Urheber unbekannt'
    alle.append({'id': i, 'n': nn, 'datei': datei, 'commons_seite': k['descriptionurl'], 'lizenz': k['license'],
                 'lizenz_url': k.get('license_url', ''), 'urheber': urh, 'titel': cap, 'beschreibung': k['description'][:200], 'quelle': 'runde3'})
    n += 1
json.dump(alle, open(FJ, 'w'), ensure_ascii=False, indent=0)
print(n, 'ausgewählt,', len(alle), 'Einträge gesamt')
