"""Platt-Wort des Tages und Platt-Sprüche im Wetter für 22.2.–23.12.2027.
Aufruf: python3 -I Werkzeuge/extras_platt27.py <assets> <extras-ordner>
Liest extras/platt27.tsv (wort, deutsch, spruch, erkl, quelle W/H)."""
import json, sys, datetime as D
A, X = sys.argv[1], sys.argv[2]
HOLT = {'t': 'Holtmann, Westfälische plattdeutsche Pflanzennamen (1884)',
        'u': 'https://www.zobodat.at/pdf/Jber-Westfaelische-Porv-Verein-Wiss-Kunst_13_1884_0108-0115.pdf'}
W = 'Karl Wagenfeld, Pflanzennamen im Plattdeutschen des Münsterlandes (1911/12)'
R = {'t': 'Riesenbecker Platt', 'u': 'https://www.dat-moensterlaenner-platt.de/home/buecher/das-riesenbecker-platt-dokumentation/dat-riesenbieckske-platt-un-dat-wiaer-sprichwoerter-redensarten-wortgebrauch/'}
LB = {'t': 'Wikipedia, Liste von Bauernregeln', 'u': 'https://de.wikipedia.org/wiki/Liste_von_Bauernregeln'}
HQ = {'t': HOLT['t'], 'u': HOLT['u']}

# feste Tage für Platt-Wörter
FIX = {'Sünte Peter': '02-22', 'Krutwih': '08-15', 'Witte Miäre': '04-06', 'Gräs in’n April': '04-12',
       'kaollen Mai': '05-03', 'Kabbus in’n Mai': '05-20', 'Maikrut': '05-01', 'Braomblomen': '05-27',
       'Pingstrausen': '05-16', 'Butünje': '05-17', 'Pingsteblomen': '05-15', 'Osterblome': '03-28',
       'Osterflämmken': '03-29', 'Moos': '12-06', 'Mooshase': '12-07', 'goldene Stiärtkes': '12-20',
       'Wahrappel': '11-18', 'Stoppelröwen': '08-05', 'Röwen': '08-11', 'Flaß': '04-10',
       'Katuffel': '09-22', 'stuwen': '09-23', 'Roßappel': '09-24', 'Kiärßen': '07-02',
       'Prumen': '08-25', 'Wichterkes': '08-26', 'Kristannigen': '10-05', 'Wallnuett': '10-06',
       'Nuett': '09-12', 'dauwe Nüett': '09-13', 'Mispeltüten': '11-12', 'Kröskes': '09-01',
       'Kronsbiärn': '08-30', 'Kruse Hehe': '08-20', 'Dopphehe': '08-21', 'Heidklöckskes': '08-22',
       'Naakäsken': '02-24', 'Dubbelde Schneeklökskes': '03-01', 'Saffraon': '03-03',
       'Vüörwitzkes': '03-15', 'Nakenhiemdken': '03-16', 'Naakte Wiewken': '03-17', 'Hungerblömken': '03-08',
       'Kleiblaer': '03-05', 'Huosenbänn': '02-25', 'Salwiedden': '03-10', 'Muornenstärne': '03-22',
       'Tilleisken': '03-23', 'Kieddenblome': '04-20', 'Pusteblome': '05-08', 'Maiblomen': '05-02',
       'Elberten': '06-20', 'Himbätten': '07-10', 'Krißbätten': '06-28', 'Strullbetten': '06-29',
       'swatte Kaßbätten': '07-05', 'Kaonblome': '07-14', 'Triems': '07-15', 'Klapperrause': '06-15',
       'Giärst': '07-20', 'biättern': '07-21', 'Knapphawer': '08-02', 'Swielhawer': '08-03',
       'Linn': '07-01', 'Christusblome': '06-24', 'Jannskrut': '06-25', 'Fettkes': '11-05',
       'Saffoi': '11-08', 'Suermoos': '11-25', 'Mostert': '10-20', 'Kusenhiärt': '06-10',
       'Buddelten': '10-12', 'Vuegelbiärn': '09-05', 'Quiekbaum': '09-06', 'Schmaoltbiären': '09-28',
       'Miählbiärn': '09-29', 'Fleigenswamm': '10-15', 'Damphüüskes': '10-16', 'Pant': '11-02',
       'Gest': '12-15', 'Appel un Ei': '10-01', 'Pardiesappel': '09-25', 'Biärklinge': '09-26',
       'Mingelmängel': '09-27', 'Küddelbiären': '09-30', 'Spargelpiepen': '05-24', 'Rummelaske': '06-05',
       'Bookweit': '06-01', 'Bookweitensaot': '06-02', 'Mofs up de Beime': '12-10', 'Haböcken': '11-15',
       'Ekappel': '10-25', 'Kamellentee': '06-08', 'Flierntee': '06-12', 'Büssenholt': '06-11',
       'Unkrut': '07-25', 'Fläskenappel': '10-30', 'Runkelröwe': '10-22', 'Kattengold': '04-25'}

def tsv():
    L = []
    for l in open(X + '/platt27.tsv', encoding='utf-8'):
        f = l.rstrip('\n').split('\t')
        if len(f) == 5: L.append(f)
    return L

def build_platt(tage):
    days = [D.date(2027, 2, 22) + D.timedelta(i) for i in range(305)]
    keys = [d.isoformat() for d in days]
    L = tsv(); fixed = {}; rest = []
    for f in L:
        k = FIX.get(f[0])
        if k and '2027-' + k in keys and '2027-' + k not in fixed: fixed['2027-' + k] = f
        else: rest.append(f)
    out = {}; it = iter(rest)
    for k in keys:
        f = fixed.get(k) or next(it)
        e = {'wort': f[0], 'deutsch': f[1]}
        if f[2]: e['spruch'] = f[2]
        if f[3]: e['erkl'] = f[3]
        if f[4] == 'H': e['quelle'] = HOLT
        tage.setdefault(k, {})['plattwort'] = e
    return len(fixed), len(rest)

# Platt-Sprüche (und einige hochdeutsche Lostage) fürs Wetter
S = {
 '02-22': ('Lostag', 'Ist Petri Stuhlfeier kalt, hat der Winter noch 40 Tage Gewalt.', 'Petri Stuhlfeier, 22. Februar.', LB),
 '03-02': ('Platt', 'De Märden, de mott niëgen Sunnendage häbben.', 'Der März muss mindestens neun Sonnentage haben.', R),
 '03-12': ('Platt', 'Märten Hehr is Roggen Smiär.', 'Nebel im März ist „Schmiere“ für den Roggen.', W),
 '03-19': ('Lostag', 'Josephi klar, ein gutes Jahr.', 'Josef, Gedenktag am 19. März.', LB),
 '03-21': ('Platt', 'Wann de Palme natt int Hus kümp, kümp de Roggen auk nich drüge in.', 'Wird der Palmbusch am Palmsonntag nass ins Haus getragen, kommt auch der Roggen nicht trocken in die Scheune.', W),
 '03-25': ('Platt', 'Märdenschnee dött de Saoten weh.', 'Schnee im März tut der Saat weh.', R),
 '04-04': ('Wetterwort', 'Waterlecht', 'das kurze Aufklaren zwischen zwei Schauern', R),
 '04-10': ('Platt', 'Ezechiel saiet dat Lin! Dat giff duraobel Gaorn un fin.', 'Am Ezechielstag (10. April) sät man Lein, das gibt haltbares und feines Garn.', W),
 '04-23': ('Lostag', 'Gewitter vorm Georgiustag, folgt gewiss noch Kälte nach.', 'Georg, Gedenktag am 23. April.', LB),
 '04-29': ('Wetterwort', 'Puotwiär', 'gutes Wetter zum Pflanzen', R),
 '05-01': ('Platt', 'Maidag mott sick ne Kraih in’n Roggen verstoppen können.', 'Am 1. Mai muss sich eine Krähe im Roggen verstecken können.', W),
 '05-10': ('Platt', 'Mairiängen breng Siängen.', 'Regen im Mai bringt Segen.', R),
 '05-25': ('Platt', 'Urban Hawer, Viten Giärste, Johannes Flaß, laot’t den Buer, äs he was.', 'Hafer zu Urban, Gerste zu Vitus, Flachs zu Johannis: Wer so spät sät, bleibt so arm, wie er war.', W),
 '05-31': ('Wetterwort', 'wössig Wiär', 'Wetter, bei dem alles gut wächst', R),
 '06-07': ('Platt', 'Maimaond drüge, Rausenmaond natt, giff Kaon in’n Sack.', 'Ein trockener Mai und ein nasser Juni bringen Korn in den Sack.', W),
 '06-15': ('Platt', 'Sünt Vit, dann ännert sick de Tit.', 'Am Vitustag (15. Juni) ändert sich die Zeit: Das Laub stellt sich auf die Kante, die Vögel hören mit dem Legen auf.', W),
 '06-24': ('Platt', 'Sünte Janns rüset gärne.', 'Um Johanni (24. Juni) gibt es oft schlechtes Wetter.', R),
 '07-13': ('Wetterwort', 'Drügewiär', 'gutes Wetter, um Heu und Stroh zu trocknen', R),
 '07-25': ('Platt', 'Sünte Jaokob is de Roggen rip.', 'Zu Jakobi (25. Juli) ist der Roggen reif.', W),
 '07-26': ('Lostag', 'Um Jakobi heiß und trocken, kann der Bauersmann frohlocken.', 'Jakobus, Gedenktag am 25. Juli.', LB),
 '08-10': ('Platt', 'We will Röwen iätten, draff Laurentius nich vergiätten.', 'Wer Rüben essen will, darf Laurentius (10. August) nicht vergessen: Dann wird gesät.', W),
 '08-11': ('Lostag', 'Sankt Laurenz mit heißem Hauch, füllt dem Bauern Fass und Schlauch.', 'Laurentius, Gedenktag am 10. August.', LB),
 '08-24': ('Platt', 'Barthelmäus kümp de Kuse in’n Hawer.', 'Zu Bartholomäus (24. August) kommt die Sense in den Hafer.', W),
 '08-25': ('Lostag', 'Wie Bartholomäus sich hält, so ist der ganze Herbst bestellt.', 'Bartholomäus, Gedenktag am 24. August.', LB),
 '09-21': ('Platt', 'Hiärfstdagg, dao kanns up ’t Wiär nich men up an.', 'Im Herbst kann man sich aufs Wetter nicht mehr verlassen.', R),
 '10-08': ('Platt', 'Dat is guet Wiär för de laten Poggen.', 'Das ist gutes Wetter für die späten Frösche, sagt man im verregneten Herbst.', R),
 '10-16': ('Lostag', 'Nach Sankt Gall bleibt die Kuh im Stall.', 'Gallus, Gedenktag am 16. Oktober.', LB),
 '11-01': ('Platt', 'Te Allerhillgen gaff ’t oft all ’n Schniäk.', 'Zu Allerheiligen gab es oft schon einen Wintereinbruch.', R),
 '11-11': ('Lostag', 'Ist Martini klar und rein, bricht der Winter bald herein.', 'Martin, Gedenktag am 11. November.', LB),
 '11-17': ('Platt', 'Novemberfloot jeden Muonat Floot.', 'Novemberflut, jeden Monat Flut: Ist der November nass, wird das ganze Jahr nass.', R),
 '11-22': ('Lostag', 'Wenn es an Cäcilia schneit, ist der Winter nimmer weit.', 'Cäcilia, Gedenktag am 22. November.', LB),
 '11-25': ('Platt', 'Kathrine natt, bliff grön kin Blatt.', 'Ist der Katharinentag (25. November) nass, bleibt kein Blatt grün.', W),
 '11-26': ('Lostag', 'Wie das Wetter um Kathrein, wird’s den ganzen Winter sein.', 'Katharina, Gedenktag am 25. November.', LB),
 '11-30': ('Lostag', 'Andreas, hell und klar, verspricht ein gutes Jahr.', 'Andreas, Gedenktag am 30. November.', LB),
 '12-04': ('Lostag', 'Knospen an Sankt Barbara, sind zum Christfest Blüten da.', 'Barbara, Gedenktag am 4. Dezember. Dazu passt der Brauch, Barbarazweige ins Wasser zu stellen.', LB),
 '12-13': ('Lostag', 'Sankt Luzia stutzt den Tag und macht die längste Nacht.', 'Luzia, Gedenktag am 13. Dezember. Nach dem alten julianischen Kalender lag hier die längste Nacht.', LB),
 '12-21': ('Lostag', 'Wenn Sankt Thomas dunkel war, gibt’s ein schönes neues Jahr.', 'Thomas, alter Gedenktag am 21. Dezember.', LB),
}

def build_spruch(tage):
    n = 0
    for k, (a, t, e, q) in S.items():
        tage['2027-' + k]['spruch'] = {'art': a, 'text': t, 'deutsch': e, 'quelle': q}; n += 1
    return n

if __name__ == '__main__':
    p = A + '/content/historie.json'
    d = json.load(open(p, encoding='utf-8'))
    print('Platt-Wort fest/frei:', build_platt(d['tage']))
    print('Sprüche:', build_spruch(d['tage']))
    json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
