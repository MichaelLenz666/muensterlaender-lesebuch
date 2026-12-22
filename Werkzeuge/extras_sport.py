"""Sport im TV (Entwurf): BVB-Spiele und Handball-WM 2027 in historie.json (Feld sport).
Quellen: sport.sky.de BVB-Spielplan, Stuttgarter Zeitung Handball-WM-Spielplan, ran.de (TV-Rechte WM).
Aufruf: python3 -I extras_sport.py <assets>"""
import json, sys
A = sys.argv[1]
BL = 'Bundesliga · Bezahlfernsehen'
CL = 'Champions League · DAZN oder Prime Video, Sender steht noch nicht fest'
HB = 'Handball-WM in München · frei bei ProSieben/Sat.1 und Joyn'
# Nur Spiele im Free-TV oder bei Prime Video (Michael, 22.12.). Prime-Topspiel wird erst kurz vorher bekannt.
S = {
 '2027-01-13': [('🤾', 'Deutschland – Tunesien', '20:30', HB, True)],
 '2027-01-15': [('🤾', 'Deutschland – Uruguay', '20:30', HB, True)],
 '2027-01-17': [('🤾', 'Deutschland – Serbien', '20:30', HB, True)],
 # K.-o.-Runde in Köln, Termine fest, Teilnahme Deutschlands offen (Vorbehalt im Text)
 '2027-01-26': [('🤾', 'Handball-WM: Viertelfinale', '', 'Falls Deutschland dabei ist · frei bei ProSieben/Sat.1 und Joyn', True)],
 '2027-01-29': [('🤾', 'Handball-WM: Halbfinale', '', 'Falls Deutschland dabei ist · frei bei ProSieben/Sat.1 und Joyn', True)],
 '2027-01-31': [('🤾', 'Handball-WM: Finale und Spiel um Platz 3', '', 'Falls Deutschland dabei ist · frei bei ProSieben/Sat.1 und Joyn', True)],
}
p = f'{A}/content/historie.json'; h = json.load(open(p))
h['sport'] = {d: [dict(i=i, t=t, z=z, tv=tv, frei=f) for i, t, z, tv, f in v] for d, v in S.items()}
json.dump(h, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(S), 'Sporttage')
