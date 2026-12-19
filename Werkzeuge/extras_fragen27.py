"""Frage der Woche für die Sonntage 28.2.–19.12.2027 (je Frage aus dem Blatt des Sonntags, Quelle = erste Quelle des Blatts).
Aufruf: python3 -I extras_fragen27.py <assets> <ordner mit f*.py (dict F: datum -> (blatt, frage, antwort))>
Behält die 9 älteren Fragen (ab <= 2027-02-21), ersetzt alle späteren; mehrfach ausführbar."""
import json, sys, glob, os
A, D = sys.argv[1:3]
F = {}
for p in sorted(glob.glob(os.path.join(D, 'f*.py'))):
    g = {}; exec(open(p, encoding='utf-8').read(), g); F.update(g['F'])
pfad = f'{A}/content/historie.json'; h = json.load(open(pfad))
alt = [f for f in h['fragen'] if f['ab'] <= '2027-02-21']
neu = []
for dt, (blatt, frage, antwort) in sorted(F.items()):
    s = json.load(open(f'{A}/content/{blatt}.json'))
    assert s['date'] == dt, (dt, blatt, s['date'])
    q = next((x for x in s.get('sources', []) if x.get('url')), None) or (s['sources'] or [{}])[0]
    neu.append({'ab': dt, 'frage': frage, 'antwort': antwort, 'quelle': {'t': q.get('label', 'Blatt ' + s['title']), 'u': q.get('url', '')}})
h['fragen'] = alt + neu
json.dump(h, open(pfad, 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(alt), 'alte,', len(neu), 'neue Fragen')
