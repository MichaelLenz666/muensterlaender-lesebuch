"""Preis-Kästen für die neuen Blätter (61–365): ausschließlich Zahlen und Rechnungen aus dem Blatt selbst.
Aufruf: python3 -I Werkzeuge/extras_preise27.py <assets>   (nach jahrestexte.py/Neuaufbau von historie.json erneut ausführen)"""
import json, sys
A = sys.argv[1]
AB = 'aus dem Blatt'
P = {
 69: (1, 'Sechs Silbergroschen die Meile', 'Um 1840/50 kostete eine Fahrt auf preußischem Gebiet 6 Silbergroschen pro Person und Meile, mit der Schnellpost 9. Dreißig Silbergroschen ergaben einen Taler, die Strecke Berlin–Hannover kostete 1837 fast 14 Taler, also über 400 Silbergroschen.'),
 70: (1, 'Taler je Kilometer', 'Die Chaussee von Münster nach Glanerbrug war etwa 57 Kilometer lang und kostete rund 236.000 Taler. Das macht gut 4000 Taler für jeden Kilometer.'),
 125: (2, 'Kaffee gegen Roggen', '1887 kostete ein Kilo Kaffeebohnen fast drei Goldmark, so viel wie 40 Kilo guter Roggen.'),
 127: (4, 'Wie viel ist ein Scheffel?', 'In Ochtrup waren zwölf Scheffel ein Malter, also gut 300 Liter. Ein Scheffel hatte demnach etwa 25 Liter. Der Berliner Scheffel, den Preußen 1816 einführte, fasste 55 Liter.'),
 152: (4, 'Eine Stunde Lohnschnitt', '1950 kostete eine Stunde Lohnschnitt fünf Mark.'),
 154: (4, '30 Taler im Jahr', 'Ab 1761 musste Ochtrup jedes Jahr 30 Taler Entschädigung an das Stift Langenhorst zahlen. Die Zahlung lief, bis das Stift aufgehoben wurde.'),
 157: (4, '2419 Reichstaler für eine Mühle', 'Die Windmühle von 1735 kostete 2419 Reichstaler. Dazu kamen jedes Jahr Abfindungen: 16 Reichstaler an die Äbtissin von Langenhorst und 14 an die Landesregierung in Münster, zusammen 30.'),
 168: (3, '5000 Mark für die Germania', 'Das ganze Denkmal kostete rund 5000 Mark. Bezahlt wurde es aus Spenden.'),
 172: (4, '18 Taler aus guter Nachbarschaft', 'Schüttorf gab 1599 für das abgebrannte Ochtrup 18 Taler und schrieb dazu, das geschehe „aus guter Nachbarschaft“.'),
 174: (5, 'Vier D-Mark das Paar', 'Um 1950 kostete ein Paar Klumpen in Größe 40 genau 4 DM.'),
 178: (5, 'Butter, Huhn und Tagelohn', 'In Norddeutschland kostete ein Pfund Butter 22 Pfennig, ein Huhn 18 Pfennig. Ein Maurermeister verdiente am Tag 12 Schilling, ein Maurer 6. Eine Magd bekam neben Kost und Wohnung im Jahr 2 Taler bar, zwei Paar Schuhe und Stoff für Kleidung.'),
 189: (3, '25.000 und 65.000 Taler', '1862 waren für die neue Kirche 25.000 Taler zusammen. Am Ende hatte der Bau mehr als 65.000 Taler gekostet, also über das Zweieinhalbfache.'),
 207: (3, '100.000 Taler', 'Das Wasserschloss mit dem Park, der bis 1718 dauerte, kostete am Ende etwa 100.000 Taler.'),
 208: (3, '8000 Taler für das Kirchspiel', 'Das Kirchspiel kostete die Einquartierung der Spanier 1598/99 insgesamt 8000 Taler.'),
 293: (3, 'Porto 1923', 'Im Frühjahr 1923 kostete ein Brief 100 Mark, im August 1000 Mark. Im selben Monat kostete ein US-Dollar 4,2 Billionen Mark. Nach der Währungsumstellung im Dezember kostete ein Brief wieder 10 Pfennig.'),
 299: (4, '76 und 35 Reichsmark', 'Der Volksempfänger VE 301 kostete 76 Reichsmark, das kleinere Modell von 1938 nur 35 Reichsmark, also weniger als die Hälfte.'),
 308: (1, '60 Mark Startgeld', 'Jeder bekam am 21. Juni 1948 sofort 40 Mark Kopfgeld und einen Monat später noch einmal 20, zusammen 60 Mark. Für 100 Reichsmark Ersparnisse gab es am Ende 6,50 D-Mark.'),
}
p = f'{A}/content/historie.json'; h = json.load(open(p))
for i, (nach, titel, text) in P.items():
    b = json.load(open(f'{A}/content/{i}.json'))['blocks']
    assert b[nach]['type'] == 'paragraph'
    h['preise'][str(i)] = {'nach': nach, 'titel': titel, 'text': text, 'quelle': AB}
json.dump(h, open(p, 'w'), ensure_ascii=False, indent=0)
print(len(h['preise']), 'Preis-Kästen')
