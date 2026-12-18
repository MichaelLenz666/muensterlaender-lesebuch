"""Runde 2 der Commons-Fotos: Auswahl nach Sichtprüfung (18.12.2026), je Blatt ein Bild mit deutscher Bildunterschrift.
Aufruf: python3 -I runde2-auswahl.py <kandidaten.json> <fotos-alle.json>
Hängt die Auswahl (quelle='runde2') an fotos-alle.json an; mehrfach ausführbar."""
import json, sys
KJ, FJ = sys.argv[1:3]
P = {  # id: (n, Bildunterschrift, Urheber-Ersatz oder None)
 63:(1,'Gildehauser Venn, 1997',None), 67:(2,'Düwelsteene bei Heiden',None), 73:(1,'Bahnhof Gronau (Westf.)',None),
 74:(2,'Kiepenkerl-Denkmal in Münster',None), 80:(1,'Ochtruper Nachtigall',None),
 86:(3,'Hollandgänger auf einem Notgeldschein aus Freren, 1921','Scan: 5snake5'),
 89:(1,'Ochtrup aus der Luft, 2014',None), 90:(1,'Karfreitagsratsche (Kloster Benediktbeuern)',None),
 92:(1,'Gründonnerstagsessen: Spinat mit Spiegelei',None),
 100:(1,'Ram-Kangaroo-Transportpanzer in Ochtrup, 3. April 1945','Imperial War Museum (BU 2956)'),
 101:(2,'Ochtrup aus der Luft, 2014',None), 103:(2,'Bernhard Overberg',''), 106:(1,'August Gärtner',''),
 114:(3,'Langenhorst aus der Luft, 2014',None), 120:(1,'Grenze zwischen Suderwick und Dinxperlo, 2021',None),
 124:(1,'Dreschflegel',None), 125:(1,'Der Bierbrauer, Holzschnitt von Jost Amman',None),
 133:(1,'Wegekreuz am Kettbach in Hausdülmen',None), 135:(2,'Brand von Enschede am 7. Mai 1862',None),
 136:(2,'Gnadenbild Unserer Lieben Frau von Telgte, Holzschnitt von 1878',''), 149:(1,'Die Dinkel bei Heek',None),
 157:(3,'Wassermühle Schulze Westerath in Nottuln',None), 158:(2,'Stiftskirche Langenhorst',None),
 168:(2,'Ochtrup aus der Luft, 2014',None), 171:(2,'Schützenfest der Bürgerschützen in Dülmen',None),
 178:(1,'Taler des Fürstbischofs Christoph Bernhard von Galen, Münster 1661',None),
 189:(3,'St.-Lamberti-Kirche in Ochtrup aus der Luft, 2014',None), 191:(3,'Ochtrup aus der Luft, 2014',None),
 194:(1,'Denkmallok vor der Textilfabrik M. van Delden in Gronau',None),
 195:(2,'Spinnerei Niehues & Dütting (später NINO) in Nordhorn',None), 198:(2,'TextilWerk Bocholt',None),
 199:(2,'Die „Weiße Dame“, frühere Spinnerei van Delden in Gronau, 2021',None), 200:(1,'Rathaus Gronau','Dr. Reiner Düren'),
 214:(1,'Wigbold und Kirchspiel Ochtrup auf einer Katasterkarte',None), 217:(2,'Die Vechte in Nordhorn',None),
 218:(3,'Neuenhaus, Grafschaft Bentheim',None), 219:(3,'Erdölpumpe bei Emlichheim',None),
 222:(3,'Blühende Zichorie (Wegwarte)',None), 236:(1,'Das Fürstbistum Münster auf einer alten Westfalenkarte',''),
 241:(1,'Marktplatz in Tecklenburg',None), 243:(1,'Grab von Friedrich Castelle in Münster',None),
 246:(1,'Stolperstein für Hermann Scheipers in Ochtrup',None), 251:(1,'Altreformierte Kirche in Uelsen',None),
 261:(1,'Am Aasee in Münster',None), 267:(1,'Horstmar mit St.-Gertrud-Kirche aus der Luft, 2014',None),
 295:(2,'Send in Münster, 2018',None), 298:(1,'Präsidium der Deutschen Zentrumspartei','Bundesarchiv, Bild 183-2008-0617-505'),
 308:(1,'Währungsreform 1948: Das neue Geld trifft in Hamburg ein','Bundesarchiv, Bild 183-1988-0818-501'),
 325:(1,'Weckmann mit Tonpfeife',None), 330:(2,'Hunnenpforte in Asbeck',None),
 361:(1,'Verkehrspolizist empfängt Weihnachtsgeschenke, Kiel','Friedrich Magnussen, Stadtarchiv Kiel'),
 364:(1,'Ochtrup mit St.-Lamberti-Kirche aus der Luft, 2014',None), 365:(3,'Weihnachtsfrieden 1914',None),
}
K = {(x['id'], x['n']): x for x in json.load(open(KJ))}
alle = [f for f in json.load(open(FJ)) if f.get('quelle') != 'runde2']
for i, (n, cap, urh) in sorted(P.items()):
    x = dict(K[(i, n)]); x['titel'] = cap; x['quelle'] = 'runde2'
    if urh is not None: x['urheber'] = urh
    alle.append(x)
json.dump(alle, open(FJ, 'w'), ensure_ascii=False, indent=0)
print(len(P), 'ausgewählt,', len(alle), 'Einträge gesamt')
