"""Rubrik „Woher kommt der Name?“: liest die Monatstexte (namen/texte*.md) und schreibt sie als Feld
„name“ je Tag in content/historie.json. Aufruf: python3 -I Werkzeuge/namen.py <assets> <namen-ordner>"""
import json, re, sys, glob
A, N = sys.argv[1:3]
kopf = re.compile(r'^\*\*\w\w (\d{1,2})\.(\d{1,2})\. · (.+?)\*\*(.*)$')
tage = {}
for f in sorted(glob.glob(f'{N}/texte*.md')):
    cur = None
    for z in open(f, encoding='utf-8').read().split('\n'):
        m = kopf.match(z)
        if m:
            d, mo, t = int(m[1]), int(m[2]), (m[3] + ' ' + m[4].strip()).strip()
            jahr = 2026 if mo == 12 and d >= 24 and 'texte.md' in f else 2027
            cur = {'titel': t, 'text': '', 'quelle': ''}; tage[f'{jahr}-{mo:02d}-{d:02d}'] = cur; continue
        if cur is None: continue
        s = z.strip()
        if s.startswith('*') and s.endswith('*') and not s.startswith('**'):
            q = s.strip('*').strip(); cur['sicher'] = ''
            m2 = re.match(r'Sicherheit: (.+?)\. Quelle: (.+)$', q)
            if m2: cur['sicher'], cur['quelle'] = m2[1], m2[2]
            else: cur['quelle'] = re.sub(r'^Quellen?: ', '', q)
            cur = None
        elif s and not s.startswith('#'):
            cur['text'] = (cur['text'] + ' ' + s).strip()
h = json.load(open(f'{A}/content/historie.json'))
for k in h['tage']: h['tage'][k].pop('name', None)
for k, v in tage.items(): h['tage'].setdefault(k, {})['name'] = v
json.dump(h, open(f'{A}/content/historie.json', 'w'), ensure_ascii=False, indent=1)
print(len(tage), 'Tage', min(tage), max(tage))
