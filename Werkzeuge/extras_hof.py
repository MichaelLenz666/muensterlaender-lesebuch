"""Hof der Woche für die Montage 22.2.–20.12.2027 (Uraufnahme um 1840 gegen heutige Karte).
Aufruf: python3 -I Werkzeuge/extras_hof.py <assets> [--laden]
Mittelpunkte in UTM32 (EPSG:25832), Ausschnitt 1000 m, Bilder 600 px. Geobasis NRW, dl-de/zero."""
import json, os, subprocess, sys, datetime as D
A = sys.argv[1]; LADEN = '--laden' in sys.argv
X0, Y0, S = 376326, 5785773, 1300   # Ochtrup, Rasterweite
# (Spalte, Zeile, bild, Name, Text)
H = [
(3,3,"uphof","Uphof","Am Westrand von Ochtrup liegt um 1840 der Hof Uphof, darunter steht groß der Ortsname. Heute ist hier Stadt: Turmstraße, Gronauer Straße, Lessingstraße. Der Hof lebt im Namen weiter, das Naturschutzgebiet nebenan heißt „Uphoffs Busch“. Oben an der Turmstraße zeigt die heutige Karte das Zeichen für die Windmühle."),
(3,1,"uphof-lz","Uphofs Leibzucht","„Uphof Lz.“ steht um 1840 hier, gut zweieinhalb Kilometer nördlich vom Stammhof. Lz. heißt Leibzucht: das Altenteil, auf das sich die alten Bauern zurückzogen. Links läuft eine Straße, an der „Zollstraße“ steht. Heute ist es die Bentheimer Straße, und neben ihr liegt ein Teich."),
(4,0,"viefhus","Viefhus","Ganz im Norden, mitten in der Heide, steht um 1840 „Viefhus Lz.“, die Leibzucht des Hofes Viefhus. Darunter liegt „Erling Lz.“. Heute führt hier die Viefhueser Straße entlang. Der Hofname ist zum Straßennamen geworden, und auf dem Feld daneben dreht sich ein Windrad."),
(4,1,"feldkaemper","Feldkämper","Dicht an dicht stehen hier um 1840 die Namen: Feldkämper, Rode, „Ruhkamp Lz.“ und am Rand Erling. Ein „Kämper“ wohnt an einem Kamp, einem eingehegten Stück Land. Heute zeigt die Karte an denselben Wegen noch immer viele einzelne Höfe, mittendurch läuft die Viefhueser Straße."),
(5,1,"janning","Janning","Um 1840 liegen Janning, Ostendorf, Tewes und Lütkendirk verstreut in der Heide nordöstlich von Ochtrup. Janning kommt von Jan, Tewes von Matthäus, Lütkendirk ist „der kleine Dirk“: Vornamen, die zu Hofnamen wurden. Heute führt links die Osterstraße durch das Bild."),
(6,1,"kaiser","Kaiser","Zwei Höfe am Rand der Heide: Kaiser und Duismann. Rundherum zeigt die Karte von 1840 nur Heidebüschel. Heute läuft hier der Burgsteinfurter Damm vorbei, und wo Heide war, steht zum Teil Wald."),
(5,2,"feldmann","Feldmann","Hartmann, Feldmann, Eilertgerts und Ostendorf stehen um 1840 östlich von Ochtrup. „Eilertgerts“ ist ein doppelter Vorname, Eilert und Gert. Heute stehen an denselben Wegen immer noch Höfe, unten im Bild ist eine kleine Siedlung dazugekommen."),
(6,2,"telker","Telker","Der Hof Telker liegt um 1840 am Rand der Felder, rechts davon beginnt die Heide mit einem kleinen Bach. Heute quert die Bilker Straße das Bild. Bilk ist die Nachbarbauerschaft im Osten."),
(7,2,"lehmkuhl","Lehmkuhl","Lehmkuhl heißt der Hof an der Lehmkuhle, wo man Lehm für Hauswände und Ziegel holte. Daneben stehen um 1840 Höveler, Deiters und „Evering Lz.“. Heute verläuft hier eine Gemeindegrenze durchs Bild, die gestrichelte violette Linie."),
(8,1,"wickenbrok","Wickenbrok","Wickenbrok, Grewe und Saltmann stehen um 1840 an der Straße nach Osten. „Saltmann“ klingt nach Salz, und das passt: Die heutige Karte zeigt genau hier das Naturschutzgebiet „Salzquelle am Rothenberge“."),
(8,2,"klumps","Klumps","Am Fuß des Rothenbergs drängen sich um 1840 kleine Höfe: Klumps, Klopp, Balke. Unten im Bild beginnt der Hang, groß steht „Der Rod…“ auf der Karte. Heute heißt der Ort Rothenberge und gehört zu Wettringen."),
(7,3,"lindermann","Lindermann","Lindermann, Kleimann, Schmitmann, Winter, Kappelhoff: Um 1840 liegt hier ein ganzes Nest von Höfen. Kleimann wohnt auf dem Klei, dem schweren Lehmboden. Heute führt die Kreisstraße 63 quer durch das Bild."),
(6,4,"niehoff","Niehoff","Niehoff, der „neue Hof“, liegt um 1840 am Bach bei Langenhorst, rechts oben steht „Stift“. Daneben Brinkmann und Schepers, der Schäfer. Heute ist Langenhorst bis hierher gewachsen: Eichendorffallee, Hauptstraße, Metelener Damm, dazwischen die Vechte."),
(7,4,"brinkschmidt","Brinkschmidt","Schwering und Brinkschmidt liegen um 1840 an der Vechte, darunter steht unterstrichen „Langenhorst“. Ein Brinkschmidt ist der Schmied am Brink, am Dorfrand. Heute sind hier Sportplätze und die Vechtestraße. Der Schweringhook, an dem ein Bildstock von 1901 steht, trägt den alten Hofnamen."),
(8,4,"evering","Evering","Evering, Schermann und Beckmann stehen um 1840 an einem Wegekreuz bei Welbergen. Beckmann ist der Mann am Bach. Heute beginnt links im Bild das Dorf Welbergen mit der Eschstraße."),
(7,5,"haus-welbergen","Haus Welbergen","Kein Bauernhof, sondern das Wasserschloss: „Hs. Welbergen“ steht um 1840 auf der Karte, gut zu sehen sind die Gräften. Schieb den Regler: Die Wassergräben liegen heute noch genauso da. Unten rechts steht „Bökerhook“, dort liegt der Alte Posthof."),
(8,5,"capelhof","Capelhof","„Capelhof“ steht um 1840 an einem Wegekreuz in der Heide, daneben Engelsmann. Oben beginnt ein großer Schriftzug mit „Lang…“. Heute zieht die Landstraße 510 schräg durchs Bild, oben ist ein See dazugekommen."),
(6,5,"elshoff-vechte","Elshoff an der Vechte","Nicht zu verwechseln mit dem Elshof in der Oster Heide: Dieser Elshoff liegt um 1840 direkt an der Vechte, die als blaue Linie durchs Bild läuft. Els ist die Erle, die am Wasser wächst. Heute quert die Bundesstraße 54 das Bild, der Weg heißt Felderhook."),
(4,4,"otthoff","Otthoff","Südlich von Ochtrup stehen um 1840 Hartmann, Otthoff und „Otthoff Lz.“, die Leibzucht. Oben am Bildrand beginnt der Ort. Heute ist die Stadt weit herangerückt: Schützenstraße, Feldstraße, Metelener Straße. Durch die Wiesen fließt der Kuhrietsbach."),
(3,4,"kuhlmann","Kuhlmann","Kuhlmann ist der Mann an der Kuhle, der Grube. Um 1840 liegt der Hof südwestlich von Ochtrup. Heute steht hier ein ganzes Wohnviertel mit Dachsweg, Hasenstraße und Taubenstraße. Und eine Straße heißt „Sandkuhle“."),
(2,4,"hewing","Hewing","Um 1840 liegt der Hof Hewing in der Heide, in der Nähe ein Teich. Heute ist hier kaum etwas wiederzuerkennen: Die Bundesstraße 54 läuft quer durchs Bild, südlich davon stehen die großen Hallen am Weinerpark."),
(1,4,"proebsdiek","Pröbsdiek","Die alte Schrift ist hier schwer zu lesen, es heißt wohl „Pröbsdiek“. Ein Diek ist ein Teich oder Deich. Um 1840 liegt der Hof einsam an einem Bach in der Heide. Heute steht hier der Fürstenbusch, ein großer Wald, durch den der Krummbach fließt."),
(2,3,"wenningmann","Wenningmann","In der Bauerschaft Wester liegen um 1840 Wenningmann und seine Nachbarn an einem Gewirr von Wegen. Unten zieht die Chaussee nach Gronau durchs Bild. Sie ist geblieben: Heute ist es die Gronauer Straße, die Landstraße 510. An einem der Höfe steht ein Windrad."),
(1,3,"bolle","Bolle","Krabbe, Bolle und ein weiterer Hof liegen um 1840 nördlich der Straße nach Gronau. Heute hat das Bild zwei neue Linien: die Bahn neben der Gronauer Straße und oben links die Autobahn 31."),
(0,3,"wellmann","Wellmann","Ganz im Westen steht um 1840 der Hof Wellmann, darunter der große Schriftzug „Wes…“ für Wester. Wellmann ist der Mann an der Welle, der Quelle. Heute laufen hier Gronauer Straße und Eisenbahn nebeneinander, dahinter drehen sich Windräder."),
(3,2,"brinkmann","Brinkmann","Brinkmann, Rickolt, Banken und Büning stehen um 1840 nördlich von Ochtrup. Heute reicht die Stadt bis ins Bild: Unten liegt ein Wohnviertel mit lauter Vogelnamen, Sperlingstraße, Zeisigweg, Drosselstraße. Die Straße davor heißt „An den Quellen“."),
(1,2,"mieling","Mieling","Der Hof Mieling liegt um 1840 allein in der Wester Mark, einem weiten Heidegebiet. Heute schneidet die Autobahn 31 schräg durch das Bild. Die Mark, das gemeinsame Weideland, wurde im 19. Jahrhundert aufgeteilt und zu Äckern gemacht."),
(0,2,"dalmann","Dalmann","Dalmann, der Mann im Tal, liegt um 1840 am Westrand des Kirchspiels. Die grauen Flecken auf der alten Karte sind feuchte Senken. Heute zeigt die Karte hier Wiesen, kleine Waldstücke und am linken Rand ein Naturschutzgebiet, ein Venn."),
(2,1,"pesling","Pesling","Der Hof Pesling steht um 1840 einsam in der Heide, kein Nachbar weit und breit. Heute läuft die Autobahn 31 keine dreihundert Meter am Hof vorbei."),
(1,1,"roehling","Röhling","Röhling und seine Nachbarn liegen um 1840 am Rand der Mark. Heute ist die Gegend still geblieben: Felder, ein paar Höfe, schnurgerade Wirtschaftswege."),
(3,0,"scheitker","Scheitker","Scheitker und Lütken stehen um 1840 an der Straße nach Norden, die schnurgerade durch die Heide läuft. Heute ist es die Bentheimer Straße. Oben links zeigt die Karte die Auffahrt zur Autobahn, rechts ein Windrad."),
(2,0,"wienefort","Wienefort","Wienefort und Diekman liegen um 1840 am Südrand einer großen Heide. Ein „Fort“ oder „Furt“ ist eine Stelle, an der man durch einen Bach kam. Heute führt der Gildehauser Weg hier nach Norden, in die Grafschaft Bentheim."),
(1,0,"duismann","Duismann","Duismann, Sahl, Mieling und Möllenkotten: Um 1840 liegen die Höfe wie Inseln im Heideland. Der Möllenkotten ist der Kotten bei der Mühle. Heute sind aus der Heide Äcker geworden, und zwischen den Höfen liegen kleine Teiche."),
(0,0,"holting","Holting","Holting und Holtmann, beide Namen kommen von „Holt“, dem Gehölz. Um 1840 stehen sie ganz im Nordwesten des Kirchspiels. Heute fließt hier die Eileringsbeeke, und oben links verläuft die Landesgrenze nach Niedersachsen."),
(1,5,"epping","Epping","Epping liegt um 1840 an einem Bach, darüber „Sch. Albert“ und „Sch. Jann“. Das „Sch.“ steht für Schulze, den Bauern auf einem Haupthof. Heute heißt der Bach auf der Karte Horner Bach."),
(2,5,"pliete","Pliete","Pliete und Wellmann stehen um 1840 in der Bauerschaft Weiner, an der Straße, die quer durchs Bild läuft. Die Straße ist geblieben, heute die Landstraße 573. Neu sind ein Sportplatz und ein See am oberen Rand."),
(3,5,"wissing","Wissing","Wissing ist ein alter Ochtruper Name: Schon in der Steuerliste von 1498 stehen Ludike, Johan und Herman Wyssinck. Um 1840 liegt der Hof Wissing im Süden des Kirchspiels. Heute steht auf der Karte daneben „Weiner Esch“. Ob es derselbe Hof ist wie 1498, sagt die Liste nicht."),
(4,5,"lucas","Lucas","Lucas und Olthus stehen um 1840 im Süden von Ochtrup. Olthus heißt „altes Haus“. Heute führt hier der Alt Metelener Weg entlang, daneben stehen zwei Windräder."),
(0,6,"olde-epping","Olde Epping","„Olde Epping“ und „Olde Epping Lz.“: der alte Epping und sein Altenteil. Um 1840 zieht sich darüber der Schriftzug „Die A…“. Die heutige Karte löst das Rätsel: Die Straßen heißen „Ammert“ und „Auf der Ammert“."),
(1,6,"broeker","Bröker","Bröker ist der Mann am Brook, am Bruch, einem nassen Wiesengrund. Um 1840 liegt der Hof an einer Wegegabel, unten stehen Bodeker und „Mieling Lz.“. Heute läuft die Ochtruper Landstraße durchs Bild, und schräg hindurch eine Gemeindegrenze."),
(2,6,"wessendorf","Wessendorf","Wessendorf steht um 1840 an einem Weg im Süden, unten der Hagenhof. Dazwischen liegt eine große grüne Wiese. Heute heißt der Weg Gronauer Damm, und durch die Wiese fließt der Horner Bach."),
(3,6,"asbeck","Asbeck","Asbeck heißt wohl „Eschenbach“. Um 1840 liegen hier viele Höfe dicht beieinander, verbunden durch gewundene Wege. Heute läuft am rechten Rand die Metelener Straße, und über die Felder zieht eine Stromleitung."),
(4,6,"luebbers","Lübbers","Lübbers kommt vom Vornamen Lubbert, der in der Ochtruper Steuerliste von 1498 mehrfach vorkommt. Um 1840 liegt der Hof an einer Wegekreuzung, daneben Bodde. Heute heißt der gerade Weg rechts Küperweg. Ein Küper ist ein Böttcher, ein Fassmacher."),
(6,6,"brockhoff","Brockhoff","Der Brockhoff, der Hof im Bruch, liegt um 1840 allein an einem Bach, umgeben von Wald. Er steht heute noch an derselben Stelle. Neu ist die Eisenbahn, die links schnurgerade durchs Bild läuft. Die Flur darüber heißt Storkskamp, Storchenkamp."),
]
def get(name, col, row):
    x = X0 + (col - 4) * S; y = Y0 + (3 - row) * S; h = 500
    for lay, url, tag in [('nw_dtk_col','wms_nw_dtk','heute'),('nw_uraufnahme_rw','wms_nw_uraufnahme','damals')]:
        out = f'{A}/bilder/hof-{name}-{tag}.jpg'
        if os.path.exists(out) and os.path.getsize(out) > 5000: continue
        u = (f'https://www.wms.nrw.de/geobasis/{url}?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS={lay}&STYLES=&CRS=EPSG:25832'
             f'&BBOX={x-h},{y-h},{x+h},{y+h}&WIDTH=600&HEIGHT=600&FORMAT=image/jpeg')
        subprocess.run(['curl','-s','-m','120','-o',out,u], check=True)
if __name__ == '__main__':
    p = A + '/content/historie.json'
    d = json.load(open(p, encoding='utf-8'))
    day = D.date(2027, 2, 22)
    assert len(H) == 44 and len({h[2] for h in H}) == 44, len(H)
    for col, row, b, n, t in H:
        if LADEN: get(b, col, row)
        d['tage'].setdefault(day.isoformat(), {})['hof'] = {"bild": b, "name": n, "text": t}
        day += D.timedelta(7)
    json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(len(H), 'Höfe, letzter Montag', day - D.timedelta(7))
