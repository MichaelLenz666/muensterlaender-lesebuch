"""Fügt den Blättern 61–365 einen Ausschnitt der Preußischen Uraufnahme (Geobasis NRW, dl-de/zero) hinzu.
Aufruf: python3 -I Werkzeuge/kartenbilder.py <assets-ordner> [--laden]
Ohne --laden werden nur vorhandene Bilder aus bilder/ eingebunden. Mehrfach ausführbar."""
import json, math, os, subprocess, sys, glob
from PIL import Image, ImageStat

A = sys.argv[1]; LADEN = '--laden' in sys.argv
ORTE = {  # Breite, Länge (Ortskern)
 'Ochtrup':(52.2069,7.1897),'Münster':(51.9626,7.6257),'Gronau':(52.2121,7.0262),'Langenhorst':(52.2148,7.2385),
 'Rheine':(52.2797,7.4370),'Epe':(52.1800,7.0350),'Wettringen':(52.2094,7.3194),'Welbergen':(52.1985,7.2577),
 'Coesfeld':(51.9460,7.1680),'Borghorst':(52.1260,7.3890),'Burgsteinfurt':(52.1493,7.3370),'Steinfurt':(52.1493,7.3370),
 'Nienborg':(52.1450,7.0720),'Ahaus':(52.0760,7.0080),'Borken':(51.8440,6.8580),'Metelen':(52.1436,7.2117),
 'Bocholt':(51.8380,6.6150),'Mettingen':(52.3170,7.7800),'Heek':(52.1180,7.0980),'Ibbenbüren':(52.2770,7.7160),
 'Stadtlohn':(51.9930,6.9150),'Nordkirchen':(51.7380,7.5250),'Vreden':(52.0330,6.8270),'Nienberge':(51.9990,7.5470),
 'Suderwick':(51.8250,6.5780),'Elten':(51.8690,6.1590),'Havixbeck':(51.9780,7.4170),'Eggerode':(52.0880,7.2830),
 'Schöppingen':(52.1028,7.2342),'Legden':(52.0330,7.1000),'Hopsten':(52.3830,7.6080),'Velen':(51.8940,6.9890),
 'Heiden':(51.8270,6.9360),'Altenberge':(52.0440,7.4650),'Greven':(52.0920,7.6110),'Dülmen':(51.8310,7.2790),
 'Everswinkel':(51.9250,7.8460),'Telgte':(51.9830,7.7860),'Laer':(52.0560,7.3580),'Gescher':(51.9540,7.0050),
 'Emsdetten':(52.1730,7.5300),'Lüdinghausen':(51.7680,7.4430),'Bevergern':(52.2780,7.5800),'Gemen':(51.8570,6.8760),
 'Anholt':(51.8380,6.4330),'Isselburg':(51.8320,6.4640),'Ahlen':(51.7630,7.8910),'Warendorf':(51.9530,7.9910),
 'Raesfeld':(51.7670,6.8450),'Horstmar':(52.0800,7.3080),'Billerbeck':(51.9790,7.2950),'Nottuln':(51.9280,7.3540),
 'Dorsten':(51.6600,6.9650),'Ramsdorf':(51.8840,6.9300),'Asbeck':(52.0545,7.1218),'Dreierwalde':(52.3360,7.5320),
}
# Größere Orte: mehrere Ausschnitte im Wechsel (Versatz in Metern Ost, Nord)
VERSATZ = {'Ochtrup':[(0,0),(-500,350),(500,-350),(450,450),(-450,-450)],
           'Münster':[(0,0),(-600,250),(600,-300),(200,650),(-250,-650)]}
# Korrektur in Metern, damit der Ortskern mittig liegt (nach Sichtprüfung)
KORREKTUR = {'Ochtrup':(-250,410),'Billerbeck':(-800,0),'Elten':(500,450),'Ibbenbüren':(-700,450),
             'Lüdinghausen':(0,450),'Heek':(600,-300),'Mettingen':(-500,-400),'Altenberge':(0,250)}
HALB_B, HALB_H, PX_B, PX_H = 900, 675, 1200, 900

def utm32(lat, lon):
    a=6378137.0;f=1/298.257222101;k0=0.9996;e2=f*(2-f);ep2=e2/(1-e2);lon0=math.radians(9)
    phi=math.radians(lat);lam=math.radians(lon)
    N=a/math.sqrt(1-e2*math.sin(phi)**2);T=math.tan(phi)**2;C=ep2*math.cos(phi)**2;A_=math.cos(phi)*(lam-lon0)
    M=a*((1-e2/4-3*e2**2/64-5*e2**3/256)*phi-(3*e2/8+3*e2**2/32+45*e2**3/1024)*math.sin(2*phi)+(15*e2**2/256+45*e2**3/1024)*math.sin(4*phi)-(35*e2**3/3072)*math.sin(6*phi))
    x=k0*N*(A_+(1-T+C)*A_**3/6+(5-18*T+T*T+72*C-58*ep2)*A_**5/120)+500000
    y=k0*(M+N*math.tan(phi)*(A_*A_/2+(5-T+9*C+4*C*C)*A_**4/24+(61-58*T+T*T+600*C-330*ep2)*A_**6/720))
    return x, y

def slug(s): return s.lower().replace('ü','ue').replace('ö','oe').replace('ä','ae').replace('ß','ss')

def laden(datei, ort, k):
    x, y = utm32(*ORTE[ort]); dx, dy = VERSATZ.get(ort, [(0,0)])[k]
    kx, ky = KORREKTUR.get(ort, (0,0)); x += dx + kx; y += dy + ky
    u=('https://www.wms.nrw.de/geobasis/wms_nw_uraufnahme?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap'
       f'&LAYERS=nw_uraufnahme_rw&STYLES=&CRS=EPSG:25832&BBOX={x-HALB_B},{y-HALB_H},{x+HALB_B},{y+HALB_H}'
       f'&WIDTH={PX_B}&HEIGHT={PX_H}&FORMAT=image/jpeg')
    subprocess.run(['curl','-s','-m','120','-o',datei,u],check=True)

idx = json.load(open(f'{A}/content/index.json'))
zaehler = {}; ergebnis = {}
for e in idx:
    if e['id'] <= 60: continue
    ort = next((p for p in e.get('places', []) if p in ORTE), None)
    pfad = f"{A}/content/{e['id']:02d}.json" if e['id'] < 100 else f"{A}/content/{e['id']}.json"
    d = json.load(open(pfad))
    d['blocks'] = [b for b in d['blocks'] if not (b['type']=='figure' and b.get('kind')=='Historische Karte')]
    e.pop('thumb', None)
    if ort:
        k = zaehler.get(ort, 0) % len(VERSATZ.get(ort, [(0,0)])); zaehler[ort] = zaehler.get(ort, 0) + 1
        name = f'karte-{slug(ort)}-{k+1}' if ort in VERSATZ else f'karte-{slug(ort)}'
        bild = f'{A}/bilder/{name}.jpg'
        if LADEN and not os.path.exists(bild):
            roh = f'/tmp/kb/img/{name}.jpg'; laden(roh, ort, k)
            im = Image.open(roh).convert('RGB')
            if max(ImageStat.Stat(im).stddev) < 12: print('leer', name); ort = None
            else:
                im.save(bild, quality=82)
                t = im.copy(); t.thumbnail((320, 240)); t.save(f'{A}/vorschau/{name}.jpg', quality=80)
        if ort and os.path.exists(bild):
            w, h = Image.open(bild).size
            fig = {'type':'figure','image':f'bilder/{name}.jpg','width':w,'height':h,'kind':'Historische Karte',
                   'alt':f'Kartenausschnitt: {ort} auf der Preußischen Uraufnahme.',
                   'caption':f'{ort} und Umgebung auf der Preußischen Uraufnahme, gezeichnet zwischen 1836 und 1850.',
                   'credits':[{'label':'Geobasis NRW · Preußische Uraufnahme','url':'https://www.bezreg-koeln.nrw.de/geobasis-nrw'},
                              {'label':'Datenlizenz Deutschland – Zero','url':'https://www.govdata.de/dl-de/zero-2-0'}],
                   'creditText':'Ausschnitt, für die Handyansicht verkleinert.'}
            pos = next((i+1 for i, b in enumerate(d['blocks']) if b['type']=='paragraph'), 0)
            d['blocks'].insert(pos, fig); e['thumb'] = f'vorschau/{name}.jpg'; ergebnis[e['id']] = name
    json.dump(d, open(pfad, 'w'), ensure_ascii=False, separators=(',', ':'))
json.dump(idx, open(f'{A}/content/index.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(ergebnis), 'Blätter mit Karte,', len(set(ergebnis.values())), 'Bilder')
