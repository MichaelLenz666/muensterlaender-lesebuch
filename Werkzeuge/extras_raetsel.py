"""Kartenrätsel freitags ab 26.2.2027. Aufruf: python3 -I Werkzeuge/extras_raetsel.py <assets> <raetsel.json> [--laden]"""
import json, math, os, subprocess, sys, datetime as D
A, SPEC = sys.argv[1:3]; LADEN = '--laden' in sys.argv
def utm32(lat, lon):
    a=6378137.0;f=1/298.257222101;k0=0.9996;e2=f*(2-f);ep2=e2/(1-e2);lon0=math.radians(9)
    phi=math.radians(lat);lam=math.radians(lon)
    N=a/math.sqrt(1-e2*math.sin(phi)**2);T=math.tan(phi)**2;C=ep2*math.cos(phi)**2;A_=math.cos(phi)*(lam-lon0)
    M=a*((1-e2/4-3*e2**2/64-5*e2**3/256)*phi-(3*e2/8+3*e2**2/32+45*e2**3/1024)*math.sin(2*phi)+(15*e2**2/256+45*e2**3/1024)*math.sin(4*phi)-(35*e2**3/3072)*math.sin(6*phi))
    return k0*N*(A_+(1-T+C)*A_**3/6+(5-18*T+T*T+72*C-58*ep2)*A_**5/120)+500000, k0*(M+N*math.tan(phi)*(A_*A_/2+(5-T+9*C+4*C*C)*A_**4/24+(61-58*T+T*T+600*C-330*ep2)*A_**6/720))
def get(name, lat, lon, half=600, px=700):
    x, y = utm32(lat, lon)
    for lay, url, tag in [('nw_dtk_col','wms_nw_dtk','heute'),('nw_uraufnahme_rw','wms_nw_uraufnahme','damals')]:
        out = f'{A}/bilder/raetsel-{name}-{tag}.jpg'
        if os.path.exists(out): continue
        u=(f'https://www.wms.nrw.de/geobasis/{url}?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS={lay}&STYLES=&CRS=EPSG:25832'
           f'&BBOX={x-half},{y-half},{x+half},{y+half}&WIDTH={px}&HEIGHT={px}&FORMAT=image/jpeg')
        subprocess.run(['curl','-s','-m','120','-o',out,u], check=True)
h = json.load(open(f'{A}/content/historie.json'))
d = D.date(2027, 2, 26)
for e in json.load(open(SPEC)):
    slug, name, lat, lon, text = e[:5]; half = e[5] if len(e) > 5 else 600
    if d > D.date(2027, 12, 23): break
    if LADEN: get(slug, lat, lon, half)
    h['tage'].setdefault(str(d), {})['raetsel'] = {'bild': slug, 'antwort': name, 'text': text}
    d += D.timedelta(7)
json.dump(h, open(f'{A}/content/historie.json', 'w'), ensure_ascii=False, indent=1)
print('bis', d - D.timedelta(7))
