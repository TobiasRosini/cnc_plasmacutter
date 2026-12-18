# -*- coding: utf-8 -*-
"""
Y-Portalanbindung (Konzept A, 17.12.2026): verbindet die Portalbrücke (Alu-Rechteckrohr
80x40x4, 80 hoch) direkt und ganz aus Metall mit den zwei HGH15-Wagen einer Y-Schiene.
Ersetzt die gedruckten Winkel (winkel_fest / winkel_kasten) mit Sattel und Quer-M6.

Aufbau (von unten nach oben):
  HGR15-Schiene -> 2x HGH15CA-Wagen -> Alu-Flachstange 40x15 (gesenkte M4) ->
  Distanzstück 14 hoch (2 Leisten Alu-Flach 12x10, dazwischen der Kanal für das
  Rücktrum Y, darauf Platte Alu-Flach 40x4) -> Brückenboden -> Druckplatte Flachstahl
  30x10 im Rohr. 4x M6x40, durch das offene Rohrende eingeschoben, im Rohr aufgerichtet
  und durch Druckplatte und Boden gesteckt; Gewinde in der Flachstange, angezogen und
  nachgespannt von oben mit Inbus SW5 durch die Deckellöcher Ø8.
  Riemen HTD5M/15 genau über der Schienenmitte wie bisher: Obertrum an zwei kleinen
  Druckteilen an den Enden der Flachstange (hinten Klemmturm mit Zahnprofil, vorn
  Spannturm mit Schwalbenschwanz und Spannschlitten), Rücktrum unter der Brücke durch
  den Kanal im Distanzstück und die Tunnel der Türme.
  X-Riemen (Omega auf dem X-Wagen) hinten an einem X-Klemmblock, der mit 2x M5 in
  Nietmuttern an der Brückenrückwand sitzt (Lage wie bisher an der Sattelrückwand).
  Rechts trägt die X-Klemmplatte oben das Gehäuse für den Referenzschalter X.

Koordinaten: Ursprung = Mitte Flachstange, Unterseite (= Oberkante Wagen).
  Y = Schienenrichtung (+Y vorn), +X = außen (vom Tisch weg), Z = oben.
  Teile der rechten Seite (Kastenseite) entstehen links und werden an der YZ-Ebene
  gespiegelt.

Aufruf:
  python3 cad/live.py cad/y_portalwinkel/y_portalwinkel.py
Erzeugt im selben Ordner: FCStd, STEP, STL, Bohrschablone Flachstange und Bohrbild
Brücke (SVG).
"""
import os
import sys
import math
import FreeCAD as App
import Part

V = App.Vector
OUT = os.path.dirname(os.path.abspath(__file__))
ABSTAND = 300.0     # Darstellung im Teile-Dokument: rechte Seite bei x = -ABSTAND
sys.path.insert(0, os.path.dirname(OUT))
import fc_dok  # noqa: E402
import kaufteile as kt  # noqa: E402

# ---------------------------------------------------------------- Parameter
P = dict(
    # HGH15CA-Wagen (HIWIN-Katalog / gängige Nachbauten)
    wagen_breite=34.0,
    wagen_laenge=61.4,
    wagen_lochbild_x=26.0,      # quer
    wagen_lochbild_y=26.0,      # längs
    wagen_gewinde_tiefe=5.0,    # M4 x 5
    wagen_hoehe=28.0,           # Schienenunterkante bis Wagenoberkante
    wagen_h1=4.3,               # Schienenunterkante bis Wagenunterkante
    schiene_breite=15.0,
    schiene_hoehe=15.0,
    wagen_abstand=110.0,        # Mitte-Mitte der beiden Wagen

    # Alu-Flachstange 40 x 15
    fl_breite=40.0,
    fl_dicke=15.0,
    fl_laenge=180.0,
    # Spritzschutz der unteren X-Schiene: Flachstahl 50 x 3 von Halter zu Halter, läuft
    # zwischen Z-Grundplatte und Brenner unter dem Z-Schlitten durch. Getragen von je einem
    # Halter (Alu 4 mm, aus dem Reststück der Brücke) an der vorderen Stirn der Flachstange (2x M4 in Gewinde).
    spur=680.0,                 # Schienenabstand Y (Mitte-Mitte)
    sh_t=4.0,
    sh_x=(-20.0, 45.0),         # Halter: oben über die Stirn der Flachstange bis innen
    sh_lasche=(30.0, -18.0),    # Lasche innen ab x 30 bis z -18 (über Y-Schiene und Schutzstreifen)
    sh_m4=[-10.0, 10.0],        # M4 in die Stirn der Flachstange, z = Mitte
    ss_t=3.0,
    ss_z=(-16.0, 34.0),         # Streifen 50 hoch: Unterkante 12 über dem Blech
    ss_x0=30.0,                 # ab Schienenmitte innen (= X-Wagen-Endlage)
    ss_m4=[(37.5, -9.0), (37.5, 7.0)],  # Streifen an Lasche, M4 mit Mutter
    m4_durchgang=4.5,
    m4_senk_d=8.0,              # Kopf ISO 4762 M4 = 7 mm
    m4_senk_tiefe=7.5,          # -> M4x12: 7,5 Klemmlänge + 4,5 Einschraubtiefe
    m4_kern=3.3,
    m5_kern=4.2,
    m5_gewinde_tiefe=12.0,      # nicht tiefer: darunter liegen die Wagen
    m5_durchgang=5.5,
    m3_durchgang=3.4,

    # Brücke 80 x 40 x 4, 80 hoch, 40 tief (Y), liegt auf dem Distanzstück
    br_breite=40.0,
    br_hoehe=80.0,
    br_wand=4.0,
    br_verl_rechts=48.5,        # = zusammenbau bruecke_verl_rechts (nur für das Bohrbild)
    einsteck_m4_ab_stirn=39.5,  # = energiekette einsteck_m4_x (-29 ab Schienenmitte, Rohrende -68,5)

    # Distanzstück (Spalt Flachstange-OK bis Brücken-UK, Brücke und Wagen liegen fest)
    distanz_hoehe=14.0,
    leiste_b=12.0,              # 2 Leisten Alu-Flach 12 x 10 an den Außenkanten
    leiste_h=10.0,              # -> Kanal 16 breit, 10 hoch für das Rücktrum
    dplatte_t=4.0,              # darauf Alu-Flach 40 x 4, 40 lang

    # Klemmung Brücke: 4x M6 x 40 (8.8) von oben, Kopf auf der Druckplatte im Rohr,
    # Gewinde durchgehend in der Flachstange
    m6_x=13.5,                  # neben dem Rücktrum (Kanal ±8)
    m6_y=9.0,
    m6_durchgang=6.6,
    m6_kern=5.0,
    deckel_loch=8.0,            # Zugang im Brückendeckel nur für den Schlüssel: Inbus SW5
                                # (Eckmaß 5,8) auch als Kugelkopf; Kopf Ø10 passt nicht durch,
                                # die Schrauben kommen durch die offenen Rohrenden
    dp_breite=30.0,             # Druckplatte Flachstahl 30 x 10, 40 lang
    dp_dicke=10.0,
    m6_stirn_tiefe=12.0,        # M6 in Druckplatten-Stirn und Flachstangen-Seite (Platte links)
    m6_stirn_z_fl=7.5,          # Flachstange: Mitte der Seitenfläche

    # Riemen HTD5M / 15 mm über der Schienenmitte
    riemen_breite=15.0,
    riemen_dicke=3.8,
    riemen_teilung=5.0,
    zahn_hoehe=2.1,             # -> Riemenrücken 1,7 mm
    zahn_breite=3.3,            # Lückenbreite inkl. Spiel
    nut_breite=15.6,            # Riemenkanal
    nut_tiefe=1.0,              # Riemenrücken steht 0,7 mm über -> Klemmplatte presst
    scheibe_zaehne=24,          # Teilkreis = Abstand Obertrum/Rücktrum
    tunnel_breite=16.0,         # Rücktrum durch die Türme
    tunnel_hoehe=9.0,
    ruecktrum_luft=2.0,         # Riemen über Flachstange
    turm_breite=52.0,           # Türme an den Enden (steht 6 mm über die Flachstange)

    # Festes Ende (-Y): Klemmturm mit eingeprägtem Zahnprofil, Klemmplatte mit 4x M5x60
    # durch Turm in die Flachstange
    fest_y=(-90.0, -50.0),
    klemm_x=13.5,
    klemm_y=[-84.0, -56.0],
    klemm_platte_dicke=6.0,

    # Spannende (+Y): Spannturm mit Schwalbenschwanznut 60°, nach außen offen. Spannschraube
    # M5 (Sechskant) auf Zug: Kopf liegt verdrehsicher im Widerlager am inneren Ende,
    # gespannt wird mit der Mutter vor der Lasche der Schlitten-Klemmplatte.
    spann_y0=22.0,              # Spannturm beginnt 2 mm vor der Brückenvorderwand
    spann_m5_x=14.0,            # 4x M5 x 40 von oben in die Flachstange, Köpfe unter dem
    spann_m5_y=[56.0, 80.0],    # Schwalbenschwanzboden gesenkt (80: Senkung 5 mm vor dem Turmende)
    m5_senk_d=9.5,
    m5_senk_tiefe=6.0,
    sw_oeffnung=36.0,           # Breite oben
    sw_tiefe=7.0,
    sw_winkel=60.0,             # Flankenwinkel zur Waagerechten
    spiel=0.3,
    schl_laenge=24.0,
    spannweg=25.0,              # reicht er nicht, Schlitten zahnweise versetzt neu einschieben
    schl_lage=0.5,              # Lage im Modell: 0 = ganz außen (entspannt), 1 = ganz innen
    schl_schraube_x=12.5,       # 4x M3 Klemmplatte auf dem Schlitten
    schl_schraube_y=5.0,
    m3_mutter_tiefe=2.6,
    schl_platte_dicke=5.0,
    lasche_dicke=6.0,           # Lasche an der Schlitten-Klemmplatte
    lasche_hoehe=18.0,          # über Turmoberkante
    spann_z=11.0,               # Achse Spannschraube über Turmoberkante
    widerlager_dicke=8.0,
    widerlager_breite=18.0,
    widerlager_spalt=1.0,       # Lasche/Widerlager bei voll gespanntem Schlitten
    m5_kopf_sw=8.2,             # Sechskantschraube M5 (SW8)
    m5_kopf_hoehe=3.8,

    # Referenzfahne Y (Stahl 3 mm, abgekantet): liegt auf der Klemmplatte am festen
    # Ende unter den beiden äußeren Klemmschrauben, Zielfläche steht 3 mm vor dem
    # Flachstangenende senkrecht hoch (Schalter sitzt über der Y-Riemenscheibe)
    yf_ziel_x=(-12.0, 20.0),    # Zielfläche quer (innen nur bis -12: dort fährt der X-Motorbock)
    yf_auflage_x=(2.0, 20.0),   # Auflage außen, unter den beiden äußeren Klemmschrauben
    yf_laenge=43.0,             # Auflage ab Flachstangenende
    yf_oben=80.0,               # Oberkante Zielfläche
    yf_dicke=3.0,

    # X-Klemmblock hinten an der Brücke: Riemenseite (Zahnprofil) in der alten Lage der
    # Sattelrückwand, 2x M5 (Kopf gesenkt) in Nietmuttern M5 in der Brückenrückwand
    x_wand_y=30.2,              # Zahnseite des X-Riemens hinter der Brückenmitte
    xb_dicke=10.0,              # 0,2 Luft zur Brücke
    xb_z0=40.0,                 # Unterkante Block (über Flachstange-UK); oben bündig mit Brücken-OK
    xb_m5_z=[50.0, 66.0],       # unter der X-Klemmplatte (z 72..108)
    nietmutter_m5_d=7.0,
    m5_senk_xb=5.5,             # Senkung im Block (Ø9,5) -> M5 x 16
    # Referenzschalter X (nur rechts): Gehäuse auf der X-Klemmplatte, Achse quer,
    # Sensorfläche innen (lokal -x), Ziel ist der Stahlstift im X-Wagen
    # Gehäuse auf der rechten X-Klemmplatte (x0, x1, -, Vorderkante y, Oberkante über Brücken-OK);
    # hinten eben mit der Klemmplatte, unten 0,3 Luft über Brücke und Klemmblock
    xr_block=(-20.0, 0.0, None, -15.5, 24.0),
    xr_luft=0.3,
    xr_loch=12.1,
    xr_y=-24.75,
    xr_z=123.0,                 # (= X-Wagen-z 94)
    xr_flaeche=-38.0,           # Sensorfläche (lokal x): Stift berührt bei Wagen 78 mm, schaltet ab ca. 82

    # X-Riemen (Omega auf dem X-Wagen): Enden hinten an den X-Klemmblöcken geklemmt
    x_riemen_z=61.0,            # Mitte X-Riemen (hochkant) über Brücken-UK
    xk_hoehe=36.0,              # Klemmplatte senkrecht
    xk_dicke=5.0,               # M3 x 16 greift die volle Mutter und bleibt vor der Brücke
    xk_einsatz_x=15.0,          # 4x M3 durch den Block, Muttern auf der Brückenseite
    xk_einsatz_dz=13.0,         # über/unter Riemenmitte
    xk_zaehne=8,                # Zahnlücken im Block über die ganze Breite (40 / Teilung 5)
)


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def zyl(d, h, x, y, z, richtung=V(0, 0, 1)):
    return Part.makeCylinder(d / 2.0, h, V(x, y, z), richtung)


def wagen_mitten():
    a = P["wagen_abstand"] / 2.0
    return [-a, a]


def wagen_schrauben():
    pts = []
    for yc in wagen_mitten():
        for sx in (-1, 1):
            for sy in (-1, 1):
                pts.append((sx * P["wagen_lochbild_x"] / 2,
                            yc + sy * P["wagen_lochbild_y"] / 2))
    return pts


def m6_punkte():
    """M6 der Brückenklemmung (x, y)."""
    return [(sx * P["m6_x"], sy * P["m6_y"]) for sx in (-1, 1) for sy in (-1, 1)]


def klemm_punkte():
    return [(sx * P["klemm_x"], y) for sx in (-1, 1) for y in P["klemm_y"]]


def spann_punkte():
    return [(sx * P["spann_m5_x"], y) for sx in (-1, 1) for y in P["spann_m5_y"]]


# ---------------------------------------------------------------- Höhen
def z_basis():
    """Brücken-Unterkante = Oberkante Distanzstück."""
    return P["fl_dicke"] + P["distanz_hoehe"]


def z_rohrboden():
    """Oberseite des Brückenbodens innen (Auflage der Druckplatte)."""
    return z_basis() + P["br_wand"]


def z_ruecktrum():
    """Unterkante Rücktrum (Rücken unten, Zähne oben)."""
    return P["fl_dicke"] + P["ruecktrum_luft"]


def z_kanal():
    """Kanalboden Obertrum = Teilkreislinie (Riemenrücken liegt darauf)."""
    rueck = P["riemen_dicke"] - P["zahn_hoehe"]
    teilkreis = P["scheibe_zaehne"] * P["riemen_teilung"] / math.pi
    return z_ruecktrum() + rueck + teilkreis


def z_turm():
    return z_kanal() + P["nut_tiefe"]


# ---------------------------------------------------------------- Metallteile
def flachstange():
    b, t, l = P["fl_breite"], P["fl_dicke"], P["fl_laenge"]
    s = box(-b / 2, b / 2, -l / 2, l / 2, 0, t)
    for x, y in wagen_schrauben():
        s = s.cut(zyl(P["m4_durchgang"], t + 2, x, y, -1))
        s = s.cut(zyl(P["m4_senk_d"], P["m4_senk_tiefe"] + 1,
                      x, y, t - P["m4_senk_tiefe"]))
    for x, y in klemm_punkte() + spann_punkte():           # M5 der Türme, 12 tief
        s = s.cut(zyl(P["m5_kern"], P["m5_gewinde_tiefe"] + 1,
                      x, y, t - P["m5_gewinde_tiefe"]))
    for x, y in m6_punkte():                                # M6 Brücke, durchgehend
        s = s.cut(zyl(P["m6_kern"], t + 2, x, y, -1))
    # M6 in der äußeren Seitenfläche: linke Stirnplatte der X-Ablage (rechts ungenutzt)
    s = s.cut(zyl(P["m6_kern"], P["m6_stirn_tiefe"] + 1, b / 2 + 1, 0, P["m6_stirn_z_fl"],
                  V(-1, 0, 0)))
    for x in P["sh_m4"]:                                    # Halter Spritzschutz vorn
        s = s.cut(zyl(P["m4_kern"], 11, x, l / 2 + 1, t / 2, V(0, -1, 0)))
    return s


def distanzleisten():
    """Zwei Leisten Alu-Flach 12 x 10 (40 lang) an den Außenkanten der Flachstange;
    dazwischen läuft das Rücktrum Y."""
    z0, z1 = P["fl_dicke"], P["fl_dicke"] + P["leiste_h"]
    b, lb, hb = P["fl_breite"] / 2, P["leiste_b"], P["br_breite"] / 2
    res = []
    for sx in (-1, 1):
        x0, x1 = sorted((sx * (b - lb), sx * b))
        s = box(x0, x1, -hb, hb, z0, z1)
        for x, y in m6_punkte():
            if x * sx > 0:
                s = s.cut(zyl(P["m6_durchgang"], P["leiste_h"] + 2, x, y, z0 - 1))
        res.append(s)
    return Part.makeCompound(res)


def distanzplatte():
    """Platte Alu-Flach 40 x 4 (40 lang) auf den Leisten, unter der Brücke."""
    z0 = P["fl_dicke"] + P["leiste_h"]
    b, hb = P["fl_breite"] / 2, P["br_breite"] / 2
    s = box(-b, b, -hb, hb, z0, z0 + P["dplatte_t"])
    for x, y in m6_punkte():
        s = s.cut(zyl(P["m6_durchgang"], P["dplatte_t"] + 2, x, y, z0 - 1))
    return s


def druckplatte():
    """Flachstahl 30 x 10, 40 lang, liegt im Rohr auf dem Brückenboden; Köpfe der M6
    liegen darauf. In der äußeren Stirn ein M6-Gewinde (linke Stirnplatte der X-Ablage)."""
    z0 = z_rohrboden()
    b, hy = P["fl_breite"] / 2, P["dp_breite"] / 2
    s = box(-b, b, -hy, hy, z0, z0 + P["dp_dicke"])
    for x, y in m6_punkte():
        s = s.cut(zyl(P["m6_durchgang"], P["dp_dicke"] + 2, x, y, z0 - 1))
    s = s.cut(zyl(P["m6_kern"], P["m6_stirn_tiefe"] + 1, b + 1, 0, z0 + P["dp_dicke"] / 2,
                  V(-1, 0, 0)))
    return s


def schutz_halter():
    """Halter für den Spritzschutz der unteren X-Schiene (Lage links, innen = -x).
    Oben auf der Stirn der Flachstange, innen eine Lasche nach unten."""
    l2, t = P["fl_laenge"] / 2, P["fl_dicke"]
    x0, x1 = P["sh_x"]
    lx, lz = P["sh_lasche"]
    s = box(x0, x1, l2, l2 + P["sh_t"], 0, t).fuse(
        box(lx, x1, l2, l2 + P["sh_t"], lz, 0.01)).removeSplitter()
    for x in P["sh_m4"]:
        s = s.cut(zyl(P["m4_durchgang"], P["sh_t"] + 2, x, l2 - 1, t / 2, V(0, 1, 0)))
    for x, z in P["ss_m4"]:
        s = s.cut(zyl(P["m4_durchgang"], P["sh_t"] + 2, x, l2 - 1, z, V(0, 1, 0)))
    return gespiegelt_rechts(s)


def schutzstreifen():
    """Flachstahl 50 x 3, rechte Lage (x ab rechter Schienenmitte, innen = +x)."""
    y0 = P["fl_laenge"] / 2 + P["sh_t"]
    xa, xb = P["ss_x0"], P["spur"] - P["ss_x0"]
    s = box(xa, xb, y0, y0 + P["ss_t"], P["ss_z"][0], P["ss_z"][1])
    for x, z in P["ss_m4"]:
        for xx in (x, P["spur"] - x):
            s = s.cut(zyl(P["m4_durchgang"], P["ss_t"] + 2, xx, y0 - 1, z, V(0, 1, 0)))
    return s


def bruecke_bohrungen():
    """Bohrungen der Brücke an einem Ende (x ab Schienenmitte, wie links): Boden Ø6,6,
    Deckel Ø8 (Schlüssel SW5), Rückwand Ø7 für die Nietmuttern M5 des X-Klemmblocks."""
    z0, h, w = z_basis(), P["br_hoehe"], P["br_wand"]
    hb = P["br_breite"] / 2
    res = []
    for x, y in m6_punkte():
        res.append(zyl(P["m6_durchgang"], w + 2, x, y, z0 - 1))
        res.append(zyl(P["deckel_loch"], w + 2, x, y, z0 + h - w - 1))
    for z in P["xb_m5_z"]:
        res.append(zyl(P["nietmutter_m5_d"], w + 2, 0, -hb - 1, z, V(0, 1, 0)))
    return Part.makeCompound(res)


# ---------------------------------------------------------------- Druckteile
def tunnel(s, y0, y1):
    tw = P["tunnel_breite"] / 2
    z0 = P["fl_dicke"]
    return s.cut(box(-tw, tw, y0 - 1, y1 + 1, z0 - 1, z0 + P["tunnel_hoehe"]))


def klemmturm():
    """Festes Riemenende Y (hinten): Turm mit eingeprägtem Zahnprofil im Kanal, Klemmplatte
    und Fahne mit 4x M5 x 60 durch den Turm in die Flachstange. Druck: Unterseite aufs Bett."""
    tb = P["turm_breite"] / 2
    y0, y1 = P["fest_y"]
    z0, zt = P["fl_dicke"], z_turm()
    s = box(-tb, tb, y0, y1, z0, zt)
    nb = P["nut_breite"] / 2
    s = s.cut(box(-nb, nb, y0 - 1, y1 + 1, z_kanal(), zt + 1))
    s = s.cut(zahnluecken(0, y0 - 1, y1, z_kanal()))
    s = tunnel(s, y0, y1)
    for x, y in klemm_punkte():
        s = s.cut(zyl(P["m5_durchgang"], zt - z0 + 2, x, y, z0 - 1))
    return s.removeSplitter()


def spannturm():
    """Spannende Y (vorn): Schwalbenschwanznut, nach außen offen, Widerlager für die
    Spannschraube am inneren Ende (vor der Brücke). 4x M5 x 40 von oben in die Flachstange,
    Köpfe unter dem Boden der Nut (vor dem Schlitten montieren). Druck: Unterseite aufs Bett."""
    l = P["fl_laenge"]
    tb = P["turm_breite"] / 2
    z0, zt = P["fl_dicke"], z_turm()
    ya = P["spann_y0"]
    s = box(-tb, tb, ya, l / 2, z0, zt)
    wb = P["widerlager_breite"] / 2
    yw0, yw1 = widerlager_y()
    s = s.fuse(box(-wb, wb, yw0, yw1, zt - 0.01, zt + P["lasche_hoehe"]))
    nb = P["nut_breite"] / 2
    s = s.cut(box(-nb, nb, ya - 1, l / 2 + 1, z_kanal(), zt + 1))
    s = tunnel(s, ya, l / 2)
    t = P["sw_tiefe"]
    s = s.cut(schwalbe(0, P["sw_oeffnung"], t + 1, sw_start_y(), l / 2 + 1, zt - t))
    # M5 in die Flachstange, Köpfe gesenkt im Boden der Nut
    zb = zt - t
    for x, y in spann_punkte():
        s = s.cut(zyl(P["m5_durchgang"], zb - z0 + 2, x, y, z0 - 1))
        s = s.cut(zyl(P["m5_senk_d"], P["m5_senk_tiefe"] + 1, x, y, zb - P["m5_senk_tiefe"]))
    # Spannschraube: Schaftschlitz + Kopftasche von oben (Kopf verdrehsicher)
    za = zt + P["spann_z"]
    s = s.cut(box(-P["m5_durchgang"] / 2, P["m5_durchgang"] / 2, yw0 - 1, yw1 + 1,
                  za, zt + P["lasche_hoehe"] + 1))
    s = s.cut(zyl(P["m5_durchgang"], yw1 - yw0 + 2, 0, yw0 - 1, za, V(0, 1, 0)))
    kh = P["m5_kopf_sw"] / 2
    s = s.cut(box(-kh, kh, yw0 - 1, yw0 + P["m5_kopf_hoehe"],
                  za - P["m5_kopf_sw"] / math.sqrt(3) - 0.2, zt + P["lasche_hoehe"] + 1))
    # Decke der Kopftasche als Giebel (45°), damit sie in Drucklage +Y ohne Brücke druckt
    yk = yw0 + P["m5_kopf_hoehe"]
    kg = P["m5_durchgang"] / 2
    z_k0 = za - P["m5_kopf_sw"] / math.sqrt(3) - 0.2
    for sx in (-1, 1):
        pts = [V(sx * (kh + 0.01), yk - 0.01, z_k0), V(sx * kg, yk + kh - kg, z_k0),
               V(sx * kg, yk - 0.01, z_k0), V(sx * (kh + 0.01), yk - 0.01, z_k0)]
        s = s.cut(Part.Face(Part.makePolygon(pts)).extrude(
            V(0, 0, zt + P["lasche_hoehe"] + 1 - z_k0)))
    return s.removeSplitter()


def x_geo():
    """X-Riemen hinter der Brücke (lokale Koordinaten, +Y vorn)."""
    yw = -P["x_wand_y"]                       # Zahnseite = Rückseite des X-Klemmblocks
    rueck = P["riemen_dicke"] - P["zahn_hoehe"]
    return dict(zr=z_basis() + P["x_riemen_z"], yw=yw,
                y_rueck=yw - rueck,             # Riemenrücken (hinten)
                y_mitte=yw + P["zahn_hoehe"] - P["riemen_dicke"] / 2)


def x_klemmblock():
    """X-Riemenklemme hinten an der Brücke (Lage links, +x außen; rechts dasselbe Teil
    gespiegelt, der Block ist symmetrisch)."""
    g = x_geo()
    b = P["fl_breite"] / 2
    yb = g["yw"] + P["xb_dicke"]                          # Seite zur Brücke (0,2 Luft)
    zt = z_basis() + P["br_hoehe"]
    s = box(-b, b, g["yw"], yb, P["xb_z0"], zt)
    # Zahnlücken senkrecht in der Rückseite
    hb = P["riemen_breite"] / 2 + 1
    w, h = P["zahn_breite"], P["zahn_hoehe"] + 0.1
    # über die ganze Blockbreite, damit die Klemmplatte den Riemen überall formschlüssig
    # klemmt (die M3 liegen ober- und unterhalb des Riemens); bleibt am Rand nur ein
    # Steg unter 1,5 mm, läuft die äußere Lücke seitlich offen aus
    t = P["riemen_teilung"]
    n = P["xk_zaehne"]
    for i in range(n):
        x = (i - (n - 1) / 2) * t
        s = s.cut(box(x - w / 2, x + w / 2, g["yw"] - 0.01, g["yw"] + h - w / 2,
                      g["zr"] - hb, g["zr"] + hb))
        s = s.cut(zyl(w, 2 * hb, x, g["yw"] + h - w / 2, g["zr"] - hb))
        if b - abs(x) - w / 2 < 1.5:                      # Reststeg am Rand mit weg
            xa, xe = sorted((x, math.copysign(b + 1, x)))
            s = s.cut(box(xa, xe, g["yw"] - 0.01, g["yw"] + h, g["zr"] - hb, g["zr"] + hb))
    # 4x M3 für die Klemmplatte, Muttern auf der Brückenseite eingepresst
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * P["xk_einsatz_x"], g["zr"] + sz * P["xk_einsatz_dz"]
            s = s.cut(zyl(P["m3_durchgang"], P["xb_dicke"] + 2, x, g["yw"] - 1, z, V(0, 1, 0)))
            s = s.cut(fc_dok.mutter(3, V(x, yb - 1.2, z), V(0, 1, 0)))
    # 2x M5 in Nietmuttern der Brückenrückwand, Kopf gesenkt
    for z in P["xb_m5_z"]:
        s = s.cut(zyl(P["m5_durchgang"], P["xb_dicke"] + 2, 0, g["yw"] - 1, z, V(0, 1, 0)))
        s = s.cut(zyl(P["m5_senk_d"], P["m5_senk_xb"] + 1, 0, g["yw"] - 1, z, V(0, 1, 0)))
    return s.removeSplitter()


def x_ref_schalter():
    """Schalter X in Lage 'rechts' vor dem Spiegeln (Fläche zeigt nach -x)."""
    x0, x1 = P["xr_block"][:2]
    f = P["xr_flaeche"]
    m = kt.naeherungsschalter_m12(50.0, (x0 - 4.0 - f, x1 - f))
    m.rotate(V(0, 0, 0), V(0, 1, 0), 90)                # +Z -> +X
    m.translate(V(f, P["xr_y"], P["xr_z"]))
    return fc_dok.fest(m)


def y_ref_fahne():
    """Abgekantete Stahlfahne: Auflage auf der Klemmplatte (unter den äußeren
    Klemmschrauben), Zielfläche quer 3 mm vor dem Flachstangenende."""
    t = P["yf_dicke"]
    yend = -P["fl_laenge"] / 2
    z0 = z_turm() + 0.7 + P["klemm_platte_dicke"]          # Oberseite Klemmplatte
    a0, a1 = P["yf_auflage_x"]
    z_0, z_1 = P["yf_ziel_x"]
    auflage = box(a0, a1, yend - t, yend + P["yf_laenge"], z0, z0 + t)
    ziel = box(z_0, z_1, yend - t, yend, z0, P["yf_oben"])
    s = auflage.fuse(ziel)
    for x, y in klemm_punkte():
        if x > 0:
            s = s.cut(zyl(P["m5_durchgang"], t + 2, x, y, z0 - 1))
    return s.removeSplitter()


def x_klemmplatte(variante="links"):
    """Flache Klemmplatte für das X-Riemenende (Lage links wie modelliert). 'rechts' trägt
    oben das Gehäuse des Referenzschalters X (wird danach gespiegelt): Rückseite eben mit
    der Platte (Druckbett), Unterseite 0,3 über Brücke und Klemmblock."""
    g = x_geo()
    b = P["fl_breite"] / 2
    y1 = g["y_rueck"] + 0.5                    # 0,5 mm Klemmweg
    y0 = y1 - P["xk_dicke"]
    zo = g["zr"] + P["xk_hoehe"] / 2
    s = box(-b, b, y0, y1, g["zr"] - P["xk_hoehe"] / 2, zo)
    if variante == "rechts":
        x0, x1, _, yv, h = P["xr_block"]
        zt = z_basis() + P["br_hoehe"]
        zu = zt + P["xr_luft"]
        s = s.fuse(box(x0, x1, y0, y1, zo - 1, zu + 1))    # Steg Platte -> Gehäuse
        s = s.fuse(box(x0, x1, y0, yv, zu, zt + h))
        s = s.removeSplitter()
        # M12-Bohrung quer, gedruckt liegend (Bett -Y): Tropfendach 45° nach +Y
        r = P["xr_loch"] / 2
        yc, zc = P["xr_y"], P["xr_z"]
        dach = Part.Face(Part.makePolygon([V(x0 - 1, yc + r / math.sqrt(2), zc - r / math.sqrt(2)),
                                           V(x0 - 1, yc + r * math.sqrt(2), zc),
                                           V(x0 - 1, yc + r / math.sqrt(2), zc + r / math.sqrt(2)),
                                           V(x0 - 1, yc, zc),
                                           V(x0 - 1, yc + r / math.sqrt(2), zc - r / math.sqrt(2))]))
        s = s.cut(zyl(P["xr_loch"], x1 - x0 + 2, x0 - 1, yc, zc, V(1, 0, 0))
                  .fuse(dach.extrude(V(x1 - x0 + 2, 0, 0))))
    for sx in (-1, 1):
        for sz in (-1, 1):
            s = s.cut(zyl(P["m3_durchgang"], P["xk_dicke"] + 2, sx * P["xk_einsatz_x"],
                          y1 - P["xk_dicke"] - 1,
                          g["zr"] + sz * P["xk_einsatz_dz"], V(0, 1, 0)))
    return s


def schl_mitte(lage=None):
    """Schlittenmitte in Y. lage 0 = ganz außen (entspannt), 1 = ganz innen."""
    lage = P["schl_lage"] if lage is None else lage
    yi = widerlager_y()[1] + P["widerlager_spalt"] + P["lasche_dicke"] \
        + platte_laenge() / 2
    return yi + (1 - lage) * P["spannweg"]


def platte_laenge():
    return P["schl_schraube_y"] * 2 + 12


def widerlager_y():
    """Widerlager am inneren Ende des Spannturms."""
    y0 = P["spann_y0"]
    return y0, y0 + P["widerlager_dicke"]


def sw_start_y():
    return schl_mitte(1.0) - P["schl_laenge"] / 2 - 2


def zahnluecken(xr, ya, yb, z_boden):
    """Zahnlücken (HTD) quer zum Riemen (Zähne zeigen nach unten), y von ya bis yb."""
    w, h = P["zahn_breite"], P["zahn_hoehe"] + 0.1
    r = w / 2
    lb = P["nut_breite"]
    res = None
    n = int((yb - ya) // P["riemen_teilung"])
    for i in range(n):
        y = ya + P["riemen_teilung"] * (i + 0.5)
        g = box(xr - lb / 2, xr + lb / 2, y - w / 2, y + w / 2,
                z_boden - h + r, z_boden + 0.01)
        g = g.fuse(zyl(w, lb, xr - lb / 2, y, z_boden - h + r, V(1, 0, 0)))
        res = g if res is None else res.fuse(g)
    return res


def schwalbe(xr, oben, tiefe, ya, yb, z_unten):
    """Schwalbenschwanz-Querschnitt (unten breiter), extrudiert in Y."""
    k = 1 / math.tan(math.radians(P["sw_winkel"]))
    tiefe_echt = min(tiefe, P["sw_tiefe"])
    ub = oben + 2 * tiefe_echt * k
    zt = z_unten + tiefe_echt
    pts = [V(xr - ub / 2, ya, z_unten), V(xr + ub / 2, ya, z_unten),
           V(xr + oben / 2, ya, zt), V(xr - oben / 2, ya, zt), V(xr - ub / 2, ya, z_unten)]
    prof = Part.Face(Part.makePolygon(pts)).extrude(V(0, yb - ya, 0))
    if tiefe > tiefe_echt:   # Überstand nach oben, damit der Schnitt sauber durchgeht
        prof = prof.fuse(box(xr - oben / 2, xr + oben / 2, ya, yb, zt - 0.01,
                             zt + tiefe - tiefe_echt))
    return prof


# ---------------------------------------------------------------- Kleinteile (Druck)
def spannschlitten():
    """In Montagelage (Mitte bei schl_mitte()). Druck: Unterseite aufs Bett."""
    zt = z_turm()
    sp, t = P["spiel"], P["sw_tiefe"]
    k = 1 / math.tan(math.radians(P["sw_winkel"]))
    h = t - sp
    zu = zt - h
    ob = P["sw_oeffnung"] - 2 * sp
    ub = ob + 2 * h * k
    yc, L = schl_mitte(), P["schl_laenge"]
    pts = [V(-ub / 2, yc - L / 2, zu), V(ub / 2, yc - L / 2, zu),
           V(ob / 2, yc - L / 2, zt), V(-ob / 2, yc - L / 2, zt),
           V(-ub / 2, yc - L / 2, zu)]
    s = Part.Face(Part.makePolygon(pts)).extrude(V(0, L, 0))
    s = s.cut(box(-P["nut_breite"] / 2, P["nut_breite"] / 2,
                  yc - L, yc + L, z_kanal(), zt + 1))
    s = s.cut(zahnluecken(0, yc - L / 2 - 1, yc + L / 2 + 1, z_kanal()))
    sw = fc_dok.MUTTER[3][0]
    r = sw / math.sqrt(3)
    for x, y in schl_punkte():
        s = s.cut(zyl(P["m3_durchgang"], h + 2, x, y, zu - 1))
        pts6 = [V(x + r * math.cos(math.radians(30 + 60 * i)),
                  y + r * math.sin(math.radians(30 + 60 * i)), zu - 1) for i in range(7)]
        s = s.cut(Part.Face(Part.makePolygon(pts6)).extrude(V(0, 0, P["m3_mutter_tiefe"] + 1)))
    return s.removeSplitter()


def schl_punkte():
    yc = schl_mitte()
    return [(sx * P["schl_schraube_x"], yc + sy * P["schl_schraube_y"])
            for sx in (-1, 1) for sy in (-1, 1)]


def klemmplatte_fest():
    z = z_turm() + 0.7    # auf dem Riemenrücken
    bx = P["turm_breite"] - 4
    ya, yb = P["fest_y"]
    s = box(-bx / 2, bx / 2, ya, yb, z, z + P["klemm_platte_dicke"])
    for x, y in klemm_punkte():
        s = s.cut(zyl(P["m5_durchgang"], 20, x, y, z - 1))
    return s


def klemmplatte_schlitten():
    yc = schl_mitte()
    zt = z_turm()
    z = zt + 0.7
    bx = P["sw_oeffnung"] - 2 * P["spiel"]
    L = platte_laenge()
    s = box(-bx / 2, bx / 2, yc - L / 2, yc + L / 2, z, z + P["schl_platte_dicke"])
    # Lasche innen (-Y), glatte Bohrung; Spannmutter sitzt außen (+Y) davor
    ya = yc - L / 2 - P["lasche_dicke"]
    s = s.fuse(box(-bx / 2, bx / 2, ya, yc - L / 2 + 0.01, z, zt + P["lasche_hoehe"]))
    s = s.cut(zyl(P["m5_durchgang"], P["lasche_dicke"] + 2, 0, ya - 1,
                  zt + P["spann_z"], V(0, 1, 0)))
    for x, y in schl_punkte():
        s = s.cut(zyl(P["m3_durchgang"], 20, x, y, z - 1))
    return s.removeSplitter()


# ---------------------------------------------------------------- Dummies
def dummies():
    d = {}
    sb = P["schiene_breite"]
    zs0 = -P["wagen_hoehe"]
    w = None
    for yc in wagen_mitten():
        k = kt.hgh15ca()
        k.translate(V(0, yc, -P["wagen_hoehe"]))           # Montagefläche = Unterseite Flachstange
        k = fc_dok.fest(k)
        w = k if w is None else w.fuse(k)
    d["Wagen_HGH15CA"] = w
    d["Schiene_HGR15"] = box(-sb / 2, sb / 2, -150, 150, zs0, zs0 + P["schiene_hoehe"])
    z1 = z_basis()
    bb, bh, bw = P["br_breite"], P["br_hoehe"], P["br_wand"]
    xl = -ABSTAND - P["fl_breite"] / 2
    br = box(xl, P["fl_breite"] / 2, -bb / 2, bb / 2, z1, z1 + bh)
    br = br.cut(box(xl - 1, P["fl_breite"] / 2 + 1, -bb / 2 + bw, bb / 2 - bw,
                    z1 + bw, z1 + bh - bw))
    br = br.cut(bruecke_bohrungen())
    rechts = bruecke_bohrungen()
    rechts.translate(V(-ABSTAND, 0, 0))
    d["Bruecke_80x40x4"] = br.cut(rechts)
    rb = P["riemen_breite"] / 2
    rueck = P["riemen_dicke"] - P["zahn_hoehe"]
    zk = z_kanal()
    # Obertrum: zwei Enden auf den Türmen (nur Riemenrücken dargestellt)
    ob = box(-rb, rb, -160, P["fest_y"][1], zk, zk + rueck)
    ob = ob.fuse(box(-rb, rb, schl_mitte() - P["schl_laenge"] / 2, 160, zk, zk + rueck))
    d["Riemen_HTD5M_15"] = ob
    # Rücktrum durch Türme und Distanzstück
    zu = z_ruecktrum()
    d["Riemen_Ruecktrum"] = box(-rb, rb, -160, 160, zu, zu + P["riemen_dicke"])
    return d


# ---------------------------------------------------------------- Bohrschablonen
def bohrschablone():
    """Flachstange 1:1 von oben, A4 quer. Mit 100 % / 'tatsächliche Größe' drucken."""
    b, l = P["fl_breite"], P["fl_laenge"]
    ox, oy = (297 - l) / 2, 70
    L = []
    L.append('<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" '
             'viewBox="0 0 297 210" font-family="sans-serif">')
    L.append('<rect width="297" height="210" fill="white"/>')
    L.append(f'<text x="{ox}" y="25" font-size="6">Bohrschablone Flachstange 40x15x{l:.0f} (Y-Portal) – Maßstab 1:1</text>')
    L.append(f'<text x="{ox}" y="33" font-size="3.5">Ohne Skalierung drucken. Kontrollmaß: Strich unten muss 100 mm lang sein. Ansicht von oben, hinten = links im Bild.</text>')
    L.append(f'<rect x="{ox}" y="{oy}" width="{l}" height="{b}" fill="none" stroke="black" stroke-width="0.3"/>')

    def punkt(x, y, d, farbe):
        sx, sy = ox + l / 2 + y, oy + b / 2 - x
        L.append(f'<circle cx="{sx:.2f}" cy="{sy:.2f}" r="{d/2:.2f}" fill="none" stroke="{farbe}" stroke-width="0.25"/>')
        L.append(f'<line x1="{sx-3:.2f}" y1="{sy:.2f}" x2="{sx+3:.2f}" y2="{sy:.2f}" stroke="black" stroke-width="0.15"/>')
        L.append(f'<line x1="{sx:.2f}" y1="{sy-3:.2f}" x2="{sx:.2f}" y2="{sy+3:.2f}" stroke="black" stroke-width="0.15"/>')

    for x, y in wagen_schrauben():
        punkt(x, y, P["m4_senk_d"], "blue")
    for x, y in klemm_punkte() + spann_punkte():
        punkt(x, y, P["m5_kern"], "red")
    for x, y in m6_punkte():
        punkt(x, y, P["m6_kern"], "green")
    L.append(f'<text x="{ox}" y="{oy+b+10}" font-size="3.5" fill="blue">blau: 8x Ø4,5 durch, Senkung Ø8 x 7,5 tief (ISO 4762 M4x12) – Wagen HGH15CA</text>')
    L.append(f'<text x="{ox}" y="{oy+b+16}" font-size="3.5" fill="red">rot: 8x M5, Kernloch Ø4,2 x 12 tief (NICHT durch, darunter die Wagen) – Riementürme</text>')
    L.append(f'<text x="{ox}" y="{oy+b+22}" font-size="3.5" fill="green">grün: 4x M6 durch, Kernloch Ø5 – Brücke (M6x40 von oben)</text>')
    L.append(f'<text x="{ox}" y="{oy+b+28}" font-size="3.2">Außenseite (oben im Bild): M6 Ø5 x 12 tief in Längsmitte, Höhe 7,5. Vordere Stirn (rechts im Bild): 2x M4 Ø3,3 x 10, quer ±10, Höhe 7,5.</text>')
    L.append(f'<text x="{ox}" y="{oy-3}" font-size="3">Außenseite (+X)</text>')
    L.append(f'<line x1="{ox}" y1="{oy+b+36}" x2="{ox+100}" y2="{oy+b+36}" stroke="black" stroke-width="0.4"/>')
    L.append(f'<text x="{ox}" y="{oy+b+42}" font-size="3">100 mm</text>')
    yy = oy + b + 50
    L.append(f'<text x="{ox}" y="{yy}" font-size="3">Koordinaten ab Stangenmitte (längs / quer), mm: '
             f'M4: ±{P["wagen_abstand"]/2 - P["wagen_lochbild_y"]/2:.0f} / ±{P["wagen_abstand"]/2 + P["wagen_lochbild_y"]/2:.0f} längs, ±{P["wagen_lochbild_x"]/2:.0f} quer; '
             + "M5: " + ", ".join(f"{y:g}/{x:g}" for x, y in sorted(klemm_punkte() + spann_punkte()))
             + "; M6: " + ", ".join(f"{y:g}/{x:g}" for x, y in sorted(m6_punkte())) + '</text>')
    L.append('</svg>')
    with open(os.path.join(OUT, "flachstange_bohrschablone_1zu1.svg"), "w") as f:
        f.write("\n".join(L))


def bohrbild_bruecke():
    """Bohrbild der Portalbrücke an beiden Enden (längs ab der jeweiligen Stirn, quer ab
    Rohrmitte, Höhe ab Brücken-UK) und Skizze des linken Endes 1:1 von oben."""
    a = P["fl_breite"] / 2
    x_re = a + P["br_verl_rechts"]                       # rechte Stirn bis Schienenmitte
    laenge = P["spur"] + 2 * a + P["br_verl_rechts"]
    L = ['<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" '
         'viewBox="0 0 297 210" font-family="sans-serif">',
         '<rect width="297" height="210" fill="white"/>',
         '<text x="15" y="18" font-size="6">Bohrbild Portalbrücke Alu 80x40x4, L = %.1f</text>' % laenge,
         '<text x="15" y="26" font-size="3.3">Maße in mm: längs ab der jeweiligen Stirn, quer ab Rohrmitte (+ = vorn), '
         'Höhe ab Brücken-UK. Skizze unten rechts 1:1 (100-mm-Strich prüfen).</text>']
    zeilen = []
    for seite, x_s in (("Links (Stirn bündig mit der Außenkante der Flachstange):", a),
                       ("Rechts (Stirn am Kettenturm):", x_re)):
        zeilen.append(seite)
        for xx in sorted({x_s - P["m6_x"], x_s + P["m6_x"]}):
            zeilen.append("   Boden Ø%.1f und darüber Deckel Ø%.0f: %.1f ab Stirn, quer ±%.0f"
                          % (P["m6_durchgang"], P["deckel_loch"], xx, P["m6_y"]))
        zeilen.append("   Rückwand Ø%.0f für Nietmutter M5 (X-Klemmblock): %.1f ab Stirn, Höhe %s"
                      % (P["nietmutter_m5_d"], x_s,
                         " und ".join("%.0f" % (z - z_basis()) for z in P["xb_m5_z"])))
        if x_s == x_re:
            zeilen.append("   Deckel Ø4,5 (M4, Sicherung Einsteckteil): %.1f ab Stirn, quer 0"
                          % P["einsteck_m4_ab_stirn"])
    zeilen.append("M4-Gewinde der X-Schienen oben und unten wie bisher (Teilung 60).")
    zeilen.append("Keine Querbohrungen Ø6,6 mehr (die alten Sattel-M6 entfallen).")
    y = 38
    for z in zeilen:
        L.append('<text x="15" y="%.1f" font-size="3.6">%s</text>' % (y, z))
        y += 6.5
    ox, oy = 190, 140                                    # linkes Ende von oben, 1:1
    L.append('<rect x="%.1f" y="%.1f" width="70" height="40" fill="none" stroke="black" stroke-width="0.3"/>' % (ox, oy))
    L.append('<text x="%.1f" y="%.1f" font-size="3">linkes Ende von oben, 1:1 (Stirn rechts, vorn unten)</text>' % (ox - 20, oy - 3))
    for xx in (a - P["m6_x"], a + P["m6_x"]):
        for yy in (-P["m6_y"], P["m6_y"]):
            cx, cy = ox + 70 - xx, oy + 20 + yy
            L.append('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="none" stroke="green" stroke-width="0.25"/>' % (cx, cy, P["deckel_loch"] / 2))
            L.append('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="none" stroke="black" stroke-width="0.2"/>' % (cx, cy, P["m6_durchgang"] / 2))
            L.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="black" stroke-width="0.15"/>' % (cx - 3, cy, cx + 3, cy))
            L.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="black" stroke-width="0.15"/>' % (cx, cy - 3, cx, cy + 3))
    L.append('<line x1="15" y1="195" x2="115" y2="195" stroke="black" stroke-width="0.4"/>')
    L.append('<text x="15" y="201" font-size="3">100 mm</text>')
    L.append('</svg>')
    with open(os.path.join(OUT, "bruecke_bohrbild.svg"), "w") as f:
        f.write("\n".join(L))


# ---------------------------------------------------------------- Hauptteil
def gespiegelt_rechts(shape):
    """Lage rechts: an der YZ-Ebene gespiegelt (außen = -X)."""
    return shape.mirror(V(0, 0, 0), V(1, 0, 0))


def verschoben(shape, dx):
    c = shape.copy()
    c.translate(V(dx, 0, 0))
    return c


def main():
    import Mesh
    fl = flachstange()
    dl = distanzleisten()
    dpl = distanzplatte()
    drp = druckplatte()
    dm = dummies()

    druck = {"y_klemmturm": klemmturm(), "y_spannturm": spannturm(),
             "x_klemmblock": x_klemmblock(),
             "x_klemmplatte_schalter": gespiegelt_rechts(x_klemmplatte("rechts")),
             "spannschlitten": spannschlitten(), "klemmplatte_fest": klemmplatte_fest(),
             "klemmplatte_schlitten": klemmplatte_schlitten(), "x_klemmplatte": x_klemmplatte()}
    yfa = y_ref_fahne()

    # X-Riemen hinten (Darstellung gerade zwischen den Klemmblöcken, Omega am Wagen fehlt)
    g = x_geo()
    hb = P["riemen_breite"] / 2
    b = P["fl_breite"] / 2
    xr = box(-ABSTAND - b, b, g["y_rueck"], g["yw"], g["zr"] - hb, g["zr"] + hb)  # nur Rücken

    pfad = os.path.join(OUT, "y_portalwinkel.FCStd")
    log = []                                            # Radien und Fasen an den Druckteilen
    druck = fc_dok.sexy(druck, pfad, log)
    doc, offen = fc_dok.dokument(pfad)
    fc_dok.teil(doc, "Flachstange_40x15", fl, "alu")
    fc_dok.teil(doc, "distanzleisten", dl, "alu")
    fc_dok.teil(doc, "distanzplatte_40x4", dpl, "alu")
    fc_dok.teil(doc, "druckplatte_30x10", drp, "stahl")
    for name, shp in druck.items():
        if name == "x_klemmplatte_schalter":
            shp = verschoben(shp, -ABSTAND)
        fc_dok.teil(doc, name, shp, "druck")
    farbe = {"Wagen_HGH15CA": "wagen", "Schiene_HGR15": "dummy",
             "Bruecke_80x40x4": "alu", "Riemen_HTD5M_15": "riemen",
             "Riemen_Ruecktrum": "riemen"}
    for name, shp in dm.items():
        fc_dok.teil(doc, name, shp, farbe.get(name, "dummy"))
    xk = druck["x_klemmplatte"]
    sh = schutz_halter()
    fc_dok.teil(doc, "y_ref_fahne", yfa, "stahl")
    fc_dok.teil(doc, "Referenzschalter_X", verschoben(gespiegelt_rechts(x_ref_schalter()), -ABSTAND),
                "zukauf")
    fc_dok.teil(doc, "y_ref_fahne_rechts", verschoben(gespiegelt_rechts(yfa), -ABSTAND), "stahl")
    fc_dok.teil(doc, "x_klemmblock_rechts",
                verschoben(gespiegelt_rechts(druck["x_klemmblock"]), -ABSTAND), "druck")
    fc_dok.teil(doc, "Riemen_X", xr, "riemen")
    fc_dok.teil(doc, "x_schutz_halter", sh, "alu")
    fc_dok.teil(doc, "x_schutz_halter_rechts", verschoben(gespiegelt_rechts(sh), -ABSTAND), "alu")
    fc_dok.teil(doc, "x_schutzstreifen", verschoben(schutzstreifen(), -ABSTAND), "stahl")
    fc_dok.speichern(doc, pfad, offen)

    fl.exportStep(os.path.join(OUT, "flachstange_40x15.step"))
    max(dl.Solids, key=lambda s: s.BoundBox.XMin).exportStep(
        os.path.join(OUT, "distanzleiste_12x10.step"))
    dpl.exportStep(os.path.join(OUT, "distanzplatte_40x4.step"))
    drp.exportStep(os.path.join(OUT, "druckplatte_30x10.step"))
    for name, shp in druck.items():
        shp.exportStep(os.path.join(OUT, name + ".step"))
        Mesh.Mesh(shp.tessellate(0.05)).write(os.path.join(OUT, name + ".stl"))
    for alt in ("winkel_fest", "winkel_kasten", "winkel_druckteil", "winkel_motor",
                "x_klemmblock_schalter"):
        for end in (".step", ".stl"):
            if os.path.exists(os.path.join(OUT, alt + end)):
                os.remove(os.path.join(OUT, alt + end))

    def bbt(shape):
        bb = App.BoundBox()
        for pt in shape.tessellate(0.5)[0]:
            bb.add(pt)
        return bb

    with open(os.path.join(OUT, "pruefung.txt"), "w") as f:
        for name, shp in druck.items():
            bb = bbt(shp)
            f.write("%-22s gültig: %s, %.1f x %.1f x %.1f mm, PETG ca. %.0f g (100 %% Füllung)\n"
                    % (name, shp.isValid(), bb.XLength, bb.YLength, bb.ZLength,
                       shp.Volume / 1000 * 1.27))
        for name, shp in (("Flachstange", fl), ("Distanzleisten", dl), ("Distanzplatte", dpl),
                          ("Druckplatte", drp)):
            f.write("%s gültig: %s\n" % (name, shp.isValid()))
        f.write("\n" + "\n".join(log) + "\n\n")
        for nm, shp in list(druck.items()) + [("flachstange", fl)]:
            fc_dok.schreibe_waende(f, nm, shp)
        f.write("\n")

        # Alle Teile einer Seite paarweise (lokale Lage, rechts gespiegelt)
        gemeinsam = {"Flachstange": fl, "Distanzleisten": dl, "Distanzplatte": dpl,
                     "Druckplatte": drp, "Klemmturm": druck["y_klemmturm"],
                     "Spannturm": druck["y_spannturm"], "Spannschlitten": druck["spannschlitten"],
                     "Klemmplatte fest": druck["klemmplatte_fest"],
                     "Klemmplatte Schlitten": druck["klemmplatte_schlitten"],
                     "Wagen": dm["Wagen_HGH15CA"], "Schiene": dm["Schiene_HGR15"],
                     "Brücke": dm["Bruecke_80x40x4"], "Riemen Y": dm["Riemen_HTD5M_15"],
                     "Rücktrum Y": dm["Riemen_Ruecktrum"], "Riemen X": xr}
        seiten = {"links": dict(gemeinsam, **{"X-Klemmblock": druck["x_klemmblock"],
                                               "X-Klemmplatte": xk, "Fahne": yfa,
                                               "Halter Spritzschutz": sh}),
                  "rechts": dict(gemeinsam, **{"X-Klemmblock": gespiegelt_rechts(druck["x_klemmblock"]),
                                                "X-Klemmplatte": druck["x_klemmplatte_schalter"],
                                                "Fahne": gespiegelt_rechts(yfa),
                                                "Schalter X": gespiegelt_rechts(x_ref_schalter()),
                                                "Halter Spritzschutz": gespiegelt_rechts(sh)})}
        gewollt = {frozenset(("Klemmplatte fest", "Riemen Y")),         # Klemmweg 0,7
                   frozenset(("Klemmplatte Schlitten", "Riemen Y")),
                   frozenset(("X-Klemmplatte", "Riemen X"))}            # Klemmweg 0,5
        n = 0
        for seite, teile in seiten.items():
            namen = list(teile)
            for i, na in enumerate(namen):
                for nb in namen[i + 1:]:
                    if frozenset((na, nb)) in gewollt:
                        continue
                    a, c = teile[na], teile[nb]
                    if not a.BoundBox.intersect(c.BoundBox):
                        continue
                    v = a.common(c).Volume
                    if v > 1e-3:
                        f.write("Kollision %s: %s / %s: %.3f mm³\n" % (seite, na, nb, v))
                        n += 1
        f.write("Kollisionen (beide Seiten, ohne gewollte Klemmwege): %d\n" % n)
        f.write("(Klemmplatten liegen bewusst 0,7 mm auf dem Riemenrücken Y, die X-Klemmplatte "
                "0,5 mm auf dem Riemen X = Klemmweg)\n")
        f.write("Höhen über Flachstange-Unterseite: Rücktrum %.1f..%.1f (Kanal im Distanzstück "
                "%.0f..%.0f, %.0f breit), Brücke UK %.1f, Kanalboden Obertrum %.1f, Turm OK %.1f, "
                "Widerlager OK %.1f, X-Riemen Mitte %.1f (y %.1f)\n"
                % (z_ruecktrum(), z_ruecktrum() + P["riemen_dicke"], P["fl_dicke"],
                   P["fl_dicke"] + P["leiste_h"], P["fl_breite"] - 2 * P["leiste_b"], z_basis(),
                   z_kanal(), z_turm(), z_turm() + P["lasche_hoehe"], g["zr"], g["y_mitte"]))
        ende = z_rohrboden() + P["dp_dicke"] - 40.0
        f.write("M6 x 40: Kopfauflage z %.1f, Ende z %.1f über Flachstange-UK, Einschraubtiefe %.1f mm\n"
                % (z_rohrboden() + P["dp_dicke"], ende, P["fl_dicke"] - ende))
        f.write("Schlitten entspannt: Außenende y %.1f (Flachstangenende %.1f)\n"
                % (schl_mitte(0) + P["schl_laenge"] / 2, P["fl_laenge"] / 2))
        yw0, yw1 = widerlager_y()
        f.write("Spannweg %.1f mm (%.0f Zähne), Widerlager y %.1f..%.1f (Brücke vorn bei %.1f)\n"
                % (P["spannweg"], P["spannweg"] / P["riemen_teilung"], yw0, yw1, P["br_breite"] / 2))
        kp = klemmplatte_schlitten
        for lage in (0.0, 1.0):
            P["schl_lage"], alt = lage, P["schl_lage"]
            f.write("Lage %.0f: Kollision Spannturm/Klemmplatte+Lasche %.3f mm³, "
                    "Spannturm/Schlitten %.3f mm³\n"
                    % (lage, druck["y_spannturm"].common(kp()).Volume,
                       druck["y_spannturm"].common(spannschlitten()).Volume))
            P["schl_lage"] = alt

    bohrschablone()
    bohrbild_bruecke()


main()
