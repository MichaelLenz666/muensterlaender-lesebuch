"""Ochtruper von 1498 für die Dienstage 23.2.–21.12.2027.
Aufruf: python3 -I Werkzeuge/extras_1498.py <assets>"""
import json, sys, datetime as D
U = "https://www.lwl.org/hiko-download/HiKo-Reihe_030_Band_005_Teil_1_reduziert_%282017%29.pdf#page="
N = [
("Herman ter Steyngroue", "5", 313, "Der erste Name der Ochtruper Liste. „ter Steyngroue“ heißt „an der Steingrube“: Der Mann wird nach dem Ort benannt, an dem er wohnt. 1499 schreibt der Schreiber „Herman ter Stengroue“, die Schreibweise war noch nicht fest."),
("Ludike Wyssinck", "5, stenf.", 313, "Ludike ist eine Kurzform von Ludolf oder Ludwig. Hinter dem Namen steht „stenf.“, das Kürzel für Leute, die zur Herrschaft Steinfurt gehörten, obwohl sie in der Pfarrei Ochtrup wohnten."),
("Herman van Telget", "4", 313, "„Telget“ kennt man vom Ortsnamen Telgte. Ein „Telge“ ist im Platt eine junge Eiche. In der Liste von 1499 heißt derselbe Mann „Herman to Telget“, der Schreiber wechselt zwischen „van“ und „to“."),
("Hinrick ter Welle", "c. uxore", 313, "Gleich drei Männer heißen hier „ter Welle“: Hinrick mit seiner Frau, Gert und Herman. Eine „Welle“ ist eine Quelle. Die drei lebten vermutlich auf oder bei derselben Hofstelle."),
("Gert then Oldenhoue", "5", 313, "„then Oldenhoue“ heißt „beim alten Hof“. Gleich darunter steht „Gert ten Nyenhues“, „beim neuen Haus“. Alt und neu als Hofname: Das zeigt, wie ein Kirchspiel mit der Zeit wuchs."),
("Mette ten Swartenkotten", "c. filia", 313, "Mette lebt mit ihrer Tochter. Frauen stehen in der Liste meist dann mit eigenem Namen, wenn kein Mann dem Haushalt vorsteht. Ein „Kotten“ ist ein kleines Bauernhaus, hier eines am „schwarzen“ Ort."),
("Gert then Hundelo", "3", 313, "Gleich zweimal steht „Gert then Hundelo 3“ untereinander. Zwei Männer gleichen Namens, oder hat sich der Schreiber verschrieben? Die Liste verrät es nicht. Die Endung „-lo“ meint ein lichtes Gehölz, wie in vielen westfälischen Orts- und Hofnamen."),
("Johan Engelbertinck", "4", 313, "Die Endung „-inck“ ist typisch für das Münsterland: Engelbertinck ist ursprünglich „der zu Engelbert Gehörige“. Aus solchen Namen wurden später Hofnamen und Familiennamen."),
("Heyne Kyuers", "c. uxore", 313, "Heyne ist eine Kurzform von Heinrich. Er lebt mit seiner Frau. 1499 steht er wieder in der Liste, genauso geschrieben."),
("Bernt Duker", "3", 313, "Bernt ist die westfälische Form von Bernhard. Ein „Duker“ ist im Mittelniederdeutschen ein Taucher. Später steht in der Liste „Katherina Dukers“, eine Frau aus derselben Familie."),
("Hinrick to Nortwijck", "stenf.", 314, "Ein „Wijck“ ist eine Siedlung oder ein Ortsteil. „to Nortwijck“ heißt also „in der Nordsiedlung“. In der Liste kommen gleich mehrere Leute aus Nortwijck vor, einige davon mit dem Steinfurter Kürzel."),
("Locke then Harnekatte", "", 314, "Locke ist ein Frauenname, eine Koseform. Die Hofstelle „Harnekatte“ steht mehrfach in der Liste: Johan ten Harnkatte, Hinrick ten Harnekatte. Der Schreiber findet für denselben Hof immer wieder eine andere Schreibweise."),
("Bernt ten Swartenkotten", "3, 1 stenf.", 314, "Hinter dem Namen steht „3“ und „1 stenf.“. Offenbar gehörte eine Person aus diesem Haushalt nach Steinfurt. Der Hof ist derselbe wie bei Mette, die auf der Seite davor steht."),
("Alke Bodekers", "", 314, "Alke ist die Koseform von Adelheid. „Bodekers“ deutet auf den Beruf des Böttchers, im Westfälischen „Bödeker“, den Fassmacher. Die Endung „-s“ zeigt: Sie gehört zum Haus des Bödekers."),
("Hinrick ten Eschues", "5", 314, "„ten Eschues“ heißt „beim Haus am Esch“. Der Esch war das alte, gemeinsam bewirtschaftete Ackerland eines Dorfes, meist leicht erhöht und gut gedüngt."),
("Herman ten Molenkatte", "5", 314, "„Molenkatte“ ist der Mühlenkotten. Wer hier wohnte, lebte bei einer Mühle. 1499 schreibt der Schreiber „Hermen then Molenkatte“."),
("Lubbert Kroger", "4", 314, "Ein „Kroger“ ist ein Krüger, also ein Gastwirt. Im Krug kehrten Reisende und Nachbarn ein. 1499 steht der Name umgekehrt: „Kroger Lubbert“. Der Beruf war noch fast ein Vorname."),
("Peter Clawes", "3", 314, "„Clawes“ heißt „Sohn des Klaus“. Solche Namen nach dem Vater nennt man Vatersnamen. Später wurde aus „Clawes“ der Familienname Claßen oder Klaas."),
("Johan ten Westendorp", "junior, 5", 314, "Hier stehen Vater und Sohn untereinander: Johan junior und Johan senior Westendorp. So unterschied der Schreiber zwei Männer gleichen Namens auf demselben Hof. Das Gegenstück, „ten Ostendorp“, kommt in der Liste auch vor."),
("Albert Hartmerinck", "5", 315, "Albert führt die dritte Seite der Ochtruper Liste an. Hartmerinck geht auf den Vornamen Hartmar zurück. 1499 schreibt man „Hatmerinck“, ganz ohne r."),
("Kum Grete", "", 315, "Kein Familienname, nur ein Hinweis: Grete vom Kumhues. Weiter vorn stehen Roloff und Dethmar ten Kumhues. Der Schreiber kannte die Leute so, wie man sie im Dorf rief."),
("Johan Bostkinck", "c. uxore", 315, "Johan lebt mit seiner Ehefrau. 1499 heißt er „Johan Boskinck“, mal mit, mal ohne t. Es gab noch keine festgelegte Rechtschreibung, und der Schreiber schrieb, was er hörte."),
("Scho Herman", "5", 315, "Ein „Scho“ ist ein Schuh. Gemeint ist wohl der Schuhmacher Herman. Der Beruf steht hier vor dem Vornamen, so wie man im Dorf sagte."),
("Dyrick Bruer", "4", 315, "Ein „Bruer“ ist ein Brauer. Bier braute man damals in vielen Häusern selbst, aber es gab auch Leute, die vom Brauen lebten. Später steht in der Liste „Gese Bru wers“, wohl eine Frau aus dem Brauerhaus."),
("Gert Dapper", "4", 315, "„Dapper“ bedeutet tapfer oder tüchtig. Ein Beiname wie dieser konnte zum Familiennamen werden. Gert steht auch 1499 noch in der Liste, mit einer Person weniger."),
("Herman van Heeck", "3", 315, "Der Name weist auf die Herkunft: „van Heeck“, aus Heek, dem Nachbarort im Westen. Auf der nächsten Seite steht auch ein „Bernt van Heeck“."),
("Hartman", "3", 315, "Nur ein einziger Name, kein Vorname, kein Hof. Für den Schreiber genügte das. Jeder im Kirchspiel wusste, wer Hartman war."),
("Johan Smit", "4", 315, "Der Schmied. Johan Smit steht in der Liste von 1499. Auch ein Hinrick Smit und ein „Smyt Iohan“ kommen vor. Ein Schmied wurde in jedem Kirchspiel gebraucht, für Pferde, Pflug und Werkzeug."),
("Laurentius Schroder", "3", 315, "So steht er in der Liste von 1499. Ein Schröder ist ein Schneider, eigentlich einer, der Stoff „schrotet“, also zuschneidet."),
("Weuer Iacob", "c. uxore", 315, "Der Weber Jakob mit seiner Frau, so steht er in der Liste von 1499. Im Jahr davor schrieb man „Jacob Weuer“. 1499 kommt außerdem „Weuer Dirick“ vor. Leinen weben war im Münsterland ein verbreitetes Handwerk."),
("Herman Knapperdes", "2", 315, "Der Name kommt in der Liste in vielen Formen vor: Knappert, Knapperdes, Knappers. Ein Knappe war ursprünglich ein Junge oder Gehilfe, später auch ein Handwerksgeselle."),
("Haergert", "3, stenf.", 315, "Ein seltsamer Name auf den ersten Blick. Er ist wohl zusammengezogen aus „Haer“ und „Gert“: Gert vom Hof ter Haer. Weiter hinten steht „Haer Gert c. uxore“."),
("Welbernt", "c. uxore", 316, "Welbernt, mit seiner Frau, ohne Hofnamen. Vielleicht war er „der Bernt aus Welbergen“, sicher ist das nicht. 1499 steht „Welberndt“ mit drei Personen."),
("Johan then Elferdinchaue", "6, stenf.", 316, "Einer der größeren Haushalte: sechs, dazu das Steinfurter Kürzel. Der Hof Elferdinck kommt in der Liste oft vor, auch ein „schulte to Elferdinchaue“ mit sechs Personen steht darunter."),
("Brant Hilbrandes", "4", 316, "Ein Name, der sich selbst erklärt: Brant, Sohn des Hilbrand. Brant ist dabei nur die Kurzform von Hildebrand. 1499 schreibt der Schreiber „Brant Hillebrant“."),
("Gert ter Eynhorst", "4, benth.", 316, "Hinter dem Namen steht „benth.“. Gert gehörte also zur Grafschaft Bentheim, die gleich nördlich an Ochtrup grenzt. Auch ein „Gert Lenderkinck“ trägt das Kürzel."),
("Deyle ter Baelebecke", "", 316, "Deyle ist ein seltener Frauenname. „Baelebecke“ verweist auf einen Bach, eine „Beke“. Viele Hofnamen im Münsterland erzählen vom Wasser in der Nähe."),
("Wilhelm Lubbertz", "c. ux. et famula", 316, "Wilhelm lebt mit Frau und Magd. Das „-tz“ am Ende heißt: Sohn des Lubbert. Wer eine Magd hatte, besaß einen Hof, der genug Arbeit und Ertrag brachte."),
("Lambert Elkinck", "c. uxore", 317, "Einer der letzten Namen der Ochtruper Liste von 1498. Danach schreibt der Schreiber „Summa omnium 543“: 543 Personen hatte er im Kirchspiel gezählt."),
("Johannes Kock gogravius", "56 m. 6 s.", 317, "Kein Bauer, sondern ein Beamter: Johannes Kock war der Gograf, der Richter und Steuereinnehmer des Gogerichts. Für Ochtrup lieferte er 56 Mark und 6 Schillinge ab."),
("Lindeman", "c. familia, benth.", 316, "In der Liste von 1499 steht Lindeman mit seiner ganzen Familie, dazu das Kürzel „benth.“: Er gehörte zur Grafschaft Bentheim. Die Grenze lief damals wie heute dicht an Ochtrup vorbei."),
("Heyle uxor custodis", "", 317, "Der letzte Name der Liste von 1499: Heyle, die Frau des Küsters. Den Küster selbst nennt die Liste nicht. Seine Frau aber steht darin."),
("Hinrick Bernhardi", "", 316, "Ein lateinischer Name: „Bernhardi“ heißt „Sohn des Bernhard“. Er steht im Jahr 1499 gleich hinter den zwei Schäfern bei den Hornekotten."),
("Sequuntur Stenfordenses", "", 316, "Am Ende der Liste von 1499 steht: „Sequuntur in eadem parrochia Stenfordenses“, es folgen in derselben Pfarrei die Steinfurter. Danach kommen Namen wie Herman Hermelinck und Haseke Rameshues, die man schon aus der Liste kennt."),
]
if __name__ == '__main__':
    p = sys.argv[1] + '/content/historie.json'
    d = json.load(open(p, encoding='utf-8'))
    day = D.date(2027, 2, 23); n = 0
    for name, z, s, t in N:
        d['tage'].setdefault(day.isoformat(), {})['n1498'] = {"name": name, "zusatz": z, "seite": s, "url": U + str(s + 21), "text": t}
        day += D.timedelta(7); n += 1
    assert day > D.date(2027, 12, 21) and day <= D.date(2027, 12, 28), day
    json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(n, 'Einträge')
