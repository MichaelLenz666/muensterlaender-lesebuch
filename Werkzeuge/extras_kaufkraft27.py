"""Wochenkästen „Was ist das heute wert?“ (22.2.–23.12.2027): je Woche ein Blatt, dessen Text ein Jahr mit amtlichem Kaufkraftfaktor nennt.
Quelle der Faktoren: Bundesbank, Kaufkraftäquivalente historischer Beträge (Euro des Jahres 2025, Stand Januar 2026), Tabelle in kk.json.
Aufruf: python3 -I Werkzeuge/extras_kaufkraft27.py <assets> <kk.json>   (nach extras_preise27.py ausführen)"""
import json, sys, re, collections, datetime as D
A, KK = sys.argv[1:3]
K = {c: {int(y): v for y, v in d.items()} for c, d in json.load(open(KK)).items()}
BB = 'https://www.bundesbank.de/resource/blob/615162/94b87ff6d25eceb84c9cfb801162b334/mL/kaufkraftaequivalente-historischer-betraege-in-deutschen-waehrungen-data.pdf'
def waehrung(y):
    if 1810 <= y <= 1872: return 'Taler', 'Taler', 'eines Talers', 'Taler'
    if 1873 <= y <= 1913: return 'Mark', 'Mark', 'einer Mark', 'Mark'
    if 1924 <= y <= 1944: return 'RM', 'Reichsmark', 'einer Reichsmark', 'Reichsmark'
    if 1949 <= y <= 2001: return 'DM', 'D-Mark', 'einer D-Mark', 'D-Mark'
    return None
def fmt(x):
    if x >= 100: return f'{round(x, -1 if x < 1000 else -2):,.0f}'.replace(',', '.')
    return f'{x:.1f}'.replace('.', ',') if x < 100 and round(x, 1) != round(x) else f'{x:.0f}'
p = f'{A}/content/historie.json'; h = json.load(open(p))
d0 = D.date(2027, 2, 22); n = 0; log = []
for w in range(44):
    cands = [d0 + D.timedelta(7 * w + k) for k in (2, 1, 3, 0, 4, 5, 6)]
    for d in cands:
        if d > D.date(2027, 12, 23): continue
        i = 61 + (d - d0).days
        if str(i) in h['preise'] or i == 169: continue
        b = json.load(open(f'{A}/content/{i}.json'))
        text = ' '.join(x.get('text', '') for x in b['blocks'] if x['type'] == 'paragraph')
        yrs = [int(y) for y in re.findall(r'\b(1[89]\d\d|20[0-2]\d)\b', text)]
        yrs = [y for y in yrs if waehrung(y) and y in K[waehrung(y)[0]]]
        if not yrs: continue
        y = collections.Counter(yrs).most_common(1)[0][0]
        key, name, gen, plural = waehrung(y); f = K[key][y]
        paras = [j for j, x in enumerate(b['blocks']) if x['type'] == 'paragraph' and str(y) in x.get('text', '')]
        nach = paras[0]
        unsicher = ' Für diese Jahre nennt die Bundesbank eine große Unsicherheit.' if (key == 'RM' and y >= 1929) else ''
        h['preise'][str(i)] = {'nach': nach, 'titel': f'Geld im Jahr {y}',
          'text': f'Zur Einordnung des Jahres {y}: Nach der Bundesbank-Tabelle entsprach die Kaufkraft {gen} aus diesem Jahr im Durchschnitt des Jahres 2025 etwa {fmt(f)} Euro. Zehn {plural} von damals wären demnach rund {fmt(f*10)} Euro, hundert rund {fmt(f*100)} Euro.' + unsicher,
          'quelle': {'t': 'Bundesbank, Kaufkraftäquivalente historischer Beträge (Euro des Jahres 2025, Stand Januar 2026); Jahr aus dem Blatt', 'u': BB}}
        n += 1; log.append((d.isoformat(), i, y, key, f)); break
json.dump(h, open(p, 'w'), ensure_ascii=False, indent=0)
print(n, 'Wochenkästen;', len(h['preise']), 'Kästen insgesamt')
for l in log: print(l)
