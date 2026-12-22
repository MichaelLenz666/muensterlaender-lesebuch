"""Übernimmt aus Annettes Kalender (Repo ein-blatt, docs/content) die Himmelsereignisse 2027 und den
Brauch-Hintergrund der Feiertage (nur Einträge mit Titel) in historie.json (Felder himmel, hintergrund).
Aufruf: python3 -I extras_himmel_tag.py <assets> <ein-blatt/docs/content>"""
import json, sys
A, E = sys.argv[1:3]
p = f'{A}/content/historie.json'; h = json.load(open(p))
him = json.load(open(f'{E}/himmel.json'))
h['himmel'] = {k: {x: v[x] for x in ('text', 'pre', 'src') if x in v} for k, v in him.items()}
tag = json.load(open(f'{E}/tag.json'))
h['hintergrund'] = {k: v for k, v in tag.items() if v.get('title')}
json.dump(h, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(h['himmel']), 'Himmelstermine,', len(h['hintergrund']), 'Feiertage:', ', '.join(h['hintergrund']))
