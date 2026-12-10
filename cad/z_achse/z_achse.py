# -*- coding: utf-8 -*-
"""
Z-Achse mit Kugelumlaufspindel SFU1204 und Schwimmkopf.

Aufbau (vorn an der Frontplatte des X-Wagens):
  - Z-Grundplatte (Alu 12) mit 4x M5 an die Frontplatte.
  - Zwei Distanzleisten Alu 20x20, darauf HGR15. Die Leisten schaffen Platz
    für den Mutterflansch (Ø42) zwischen Grundplatte und Z-Schlitten; die
    Schienenschrauben M4 gehen durch die Leiste in die Grundplatte.
  - Z-Schlitten (Alu 10) auf zwei HGH15CA, Mutterblock (Druck) hinten.
  - Z-Kopf (Druck) oben: Festlager FK10, Kupplung, NEMA23 kompakt.
  - Schwimmkopf vor dem Schlitten: Halter (Druck) mit zwei Stegen und
    Stäben Ø8, dazwischen gleitet der Brennerträger (Druck) mit Klemmdeckel;
    beim Antasten hebt er sich und betätigt den Schalter unter dem oberen Steg.
    Gespannt wird nur auf dem Verbundrohr (135-375 mm über der Düse).

Alles oberhalb von z = 50 (über der Brückenunterkante) darf breit sein; darunter
nur der Brenner, weil dort an den Wegenden die Türme der Y-Winkel stehen.

Koordinaten wie X-Wagen: x = Wagenmitte, y = Brückenmitte (+Y vorn),
z = Unterseite Brücke.

Aufruf:
  python3 cad/live.py cad/z_achse/z_achse.py
"""
import os
import sys
import math
import FreeCAD as App
import Part

V = App.Vector
OUT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(OUT))
import fc_dok  # noqa: E402
import kaufteile as kt  # noqa: E402

P = dict(
    y_front=36.0,               # Vorderfläche Frontplatte X-Wagen
    z_unten=50.0,               # breite Teile nur oberhalb
    hub=100.0,
    z_lage=0.0,                 # Darstellung (und Prüfung im Zusammenbau): 0 = ganz unten, 1 = ganz oben
    # Grundplatte
    gp_dicke=12.0,
    gp_x=52.0,
    gp_oben=270.0,
    gp_unten=-38.0,             # bis Unterkante Wagenkörper: trägt die Biegung zwischen den X-Wagen
    gp_x_unten=30.0,            # unterhalb z_unten so schmal wie die Front des Wagenkörpers
    gp_loecher=[(-20.0, -15.0), (20.0, -15.0), (-20.0, 62.0), (20.0, 62.0),
                (-20.0, 88.0), (20.0, 88.0)],   # = X-Wagen z_loecher
    # Distanzleisten + Schienen
    leiste=20.0,
    schiene_x=40.0,
    # Schlitten
    sl_dicke=12.0,              # Alu-Platte 12 wie die Grundplatte
    sl_x=60.0,
    sl_hoehe=100.0,
    # Mutterblock (am Schlitten hinten)
    mb_x=20.0,
    mb_platte=10.0,
    mb_steg=10.0,               # Auflage für den Mutterflansch
    mb_z=40.0,                  # Unterkante Steg über Schlitten-UK (Mutter hängt darunter)
    spindel_unten=40.0,         # freies Spindelende (schmal, darf unter z = 50)
    # Z-Kopf
    kopf_basis=20.0,
    kopf_saeule=12.0,
    kopf_platte=8.0,
    saeule_dy=4.0,              # Säulen des Motorhalters gegenüber der Spindel nach vorn
                                # (die Sockelschrauben hinten bleiben frei)
    xk_halter_x=[-28.0, 2.0],   # M5-Muttern in der Sockelrückseite für den Halter der X-Kette
    kupplung_l=30.0,
    fk_loch=18.0,
    kopf_x=58.0,                # Z-Kopf-Sockel links (Platz für den Referenzschalter)
    kopf_x_rechts=52.0,         # rechts schmaler: bei X ganz rechts läuft dort die Y-Energiekette
    # Referenzschalter Z oben: senkrecht durch den Z-Kopf-Sockel, Stahlfahne auf dem Schlitten
    ref_x=46.0,
    ref_y=96.0,
    ref_luft=3.0,               # Sensorfläche über der Fahne, wenn der Schlitten ganz oben ist
    fahne_dicke=3.0,
    fahne_x=(36.0, 56.0),
    fahne_y0=86.0,               # FK10-Flansch: Lochbild ±18 (Datenblatt prüfen)
    # Schwimmkopf vor dem Schlitten (Höhen über Schlitten-UK). Der Brenner darf nur
    # am Verbundrohr (135-375 über der Düse) gespannt werden.
    stab_d=8.0,
    stab_l=100.0,               # Welle Ø8 h6 x 100, in Sacklöchern beider Stege eingefangen
    stab_sack=13.0,             # Tiefe der Sacklöcher (unten eingepresst, oben Steckpassung)
    stab_x=31.0,
    stab_y=123.0,
    traeger_bohrung=7.8,        # gedruckt, auf 8 aufgerieben
    nippel_butzen=7.0,          # Butzen für den Schmiernippel M6 seitlich am Träger
    oben_m5_x=18.0,             # oberer Steg: 2x M5 von oben in die Schlitten-Oberkante
    oben_m5_tiefe=9.0,
    # Schalter Schwimmkopf: LJ12A3-4-Z/AY wie die Referenzschalter, senkrecht im oberen Steg
    # (Mutter eingepresst, Kontermutter oben), Ziel Zylinderstift 6 x 10 im Klemmdeckel
    sk_schalter=(25.0, 151.0),
    sk_ziel=(24.0, 150.0),
    sk_schalter_rueck=0.5,      # Sensorfläche über der Unterseite des oberen Stegs
    steg_oben_vorn=164.0,       # oberer Steg vorn länger (Mutter des Schalters)
    sk_x=39.0,                  # Halbe Breite von Stegen und Träger
    rueck_x=22.0,               # Rückenplatte des Halters
    rueck_dicke=6.0,            # 2 mm dünner seit Schlitten 12: Träger bleibt an seiner Stelle
    steg_h=15.0,
    steg_unten=10.0,            # unterer Steg ab hier, Träger liegt darauf
    traeger_h=70.0,
    schwimmweg=5.0,
    halter_schrauben=[(-14.0, 32.0), (14.0, 32.0), (0.0, 78.0)],   # x, z über Schlitten-UK
    klemm_x=24.0,               # M4 der Klemmschale
    klemm_z=(15.0, 55.0),
    klemm_spalt=0.5,
    brenner_y=136.0,
    brenner_d=35.0,
    brenner_unter_traeger=140.0,  # Düse unter Unterkante Träger (Klemmung auf dem Rohr)
    m5_durchgang=5.5,
    m5_kern=4.2,
    m5_senk_d=9.5,
    m5_senk_tiefe=5.5,
    m5_mutter_sw=fc_dok.MUTTER[5][0],
    m5_mutter_tiefe=4.5,
    m4_durchgang=4.5,
    m4_kern=3.3,
    einsatz_m4_d=5.6,
    einsatz_m4_tiefe=8.0,
    einsatz_m5_d=6.4,
    einsatz_m5_tiefe=10.0,
)


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def zyl(d, h, x, y, z, richtung=V(0, 0, 1)):
    return Part.makeCylinder(d / 2.0, h, V(x, y, z), richtung)


def sechskant(sw, h, x, y, z):
    r = sw / math.sqrt(3)
    pts = [V(x + r * math.cos(math.radians(30 + 60 * i)),
             y + r * math.sin(math.radians(30 + 60 * i)), z) for i in range(7)]
    return Part.Face(Part.makePolygon(pts)).extrude(V(0, 0, h))


def geo(lage=None):
    lage = P["z_lage"] if lage is None else lage
    y0 = P["y_front"]
    y_gp = y0 + P["gp_dicke"]                    # Vorderfläche Grundplatte
    y_sch = y_gp + P["leiste"]                   # Schienenunterseite
    y_wa = y_sch + 28.0                          # Montagefläche Wagen = Schlitten hinten
    y_sp = (y_gp + y_wa) / 2                     # Spindelachse
    s0 = P["z_unten"] + lage * P["hub"]          # Schlitten-Unterkante
    z_kb = P["gp_oben"]                          # Z-Kopf Basis unten
    z_fk = z_kb + P["kopf_basis"] + 10.0         # FK10-Flansch oben
    z_mp = z_fk + 5.0 + P["kupplung_l"]          # Motorplatte unten
    c0 = s0 + P["steg_unten"] + P["steg_h"]      # Brennerträger unten (liegt auf)
    return dict(y0=y0, y_gp=y_gp, y_sch=y_sch, y_wa=y_wa, y_sp=y_sp, s0=s0, z_kb=z_kb,
                z_fk=z_fk, z_mp=z_mp, c0=c0, y_sl=y_wa + P["sl_dicke"])


def mutter_loecher(g):
    """6 Flanschbohrungen der SFU1204-Mutter, um 30° gedreht (passen in den schmalen Steg)."""
    return [(16 * math.cos(math.radians(30 + 60 * i)),
             g["y_sp"] + 16 * math.sin(math.radians(30 + 60 * i))) for i in range(6)]


# ---------------------------------------------------------------- Alu
def grundplatte():
    g = geo()
    gx = P["gp_x"]
    s = box(-gx, gx, g["y0"], g["y_gp"], P["z_unten"], P["gp_oben"])
    gu = P["gp_x_unten"]                                    # unten schmal: läuft an den Sätteln vorbei
    s = s.fuse(box(-gu, gu, g["y0"], g["y_gp"], P["gp_unten"], P["z_unten"] + 0.01)).removeSplitter()
    for x, z in P["gp_loecher"]:
        s = s.cut(zyl(P["m5_durchgang"], P["gp_dicke"] + 2, x, g["y0"] - 1, z, V(0, 1, 0)))
        s = s.cut(zyl(P["m5_senk_d"], P["m5_senk_tiefe"] + 1, x, g["y_gp"] - P["m5_senk_tiefe"], z,
                      V(0, 1, 0)))
    for x in (-P["schiene_x"], P["schiene_x"]):            # M4 für Schiene + Leiste
        for z in schienen_loecher():
            s = s.cut(zyl(P["m4_kern"], 11, x, g["y_gp"] + 1, z, V(0, -1, 0)))
    for x, y in kopf_schrauben(g):                         # M5 in die Oberkante
        if y < g["y_gp"]:
            s = s.cut(zyl(P["m5_kern"], 13, x, y, P["gp_oben"] - 12))
    return s


def schienen_loecher():
    return [P["gp_oben"] - 20 - 60 * i for i in range(4)]


def leisten():
    g = geo()
    h = P["leiste"] / 2
    res = []
    for x in (-P["schiene_x"], P["schiene_x"]):
        s = box(x - h, x + h, g["y_gp"], g["y_sch"], P["z_unten"], P["gp_oben"])
        for z in schienen_loecher():
            s = s.cut(zyl(P["m4_durchgang"], P["leiste"] + 2, x, g["y_gp"] - 1, z, V(0, 1, 0)))
        s = s.cut(zyl(P["m5_kern"], 13, x, (g["y_gp"] + g["y_sch"]) / 2, P["gp_oben"] - 12))
        res.append(s)
    return res[0].fuse(res[1])


def schlitten(g):
    sx = P["sl_x"]
    s0 = g["s0"]
    s = box(-sx, sx, g["y_wa"], g["y_sl"], s0, s0 + P["sl_hoehe"])
    zw = s0 + P["sl_hoehe"] / 2
    for x0 in (-P["schiene_x"], P["schiene_x"]):          # Wagen: 4x M4 gesenkt von vorn
        for dx in (-13, 13):
            for dz in (-13, 13):
                s = s.cut(zyl(P["m4_durchgang"], P["sl_dicke"] + 2, x0 + dx, g["y_wa"] - 1, zw + dz,
                              V(0, 1, 0)))
                s = s.cut(zyl(8.0, 5, x0 + dx, g["y_sl"] - 4.5, zw + dz, V(0, 1, 0)))
    for x, z in mutterblock_schrauben(g):                 # Mutterblock: M4 gesenkt von vorn
        s = s.cut(zyl(P["m4_durchgang"], P["sl_dicke"] + 2, x, g["y_wa"] - 1, z, V(0, 1, 0)))
        s = s.cut(zyl(8.0, 5, x, g["y_sl"] - 4.5, z, V(0, 1, 0)))
    for x, z in P["halter_schrauben"]:                    # Schwimmkopf-Halter: M5-Gewinde
        s = s.cut(zyl(P["m5_kern"], P["sl_dicke"] + 2, x, g["y_wa"] - 1, s0 + z, V(0, 1, 0)))
    for x, y in oben_schrauben(g):                        # oberer Steg: M5 in die Oberkante
        s = s.cut(zyl(P["m5_kern"], P["oben_m5_tiefe"] + 1, x, y, s0 + P["sl_hoehe"] - P["oben_m5_tiefe"]))
    for x in fahne_schrauben():                           # Referenzfahne: M4 in die Oberkante
        s = s.cut(zyl(P["m4_kern"], 9, x, (g["y_wa"] + g["y_sl"]) / 2, s0 + P["sl_hoehe"] - 8))
    return s


def fahne_schrauben():
    a, b = P["fahne_x"]
    return [a + 5.5, b - 5.5]


def ref_fahne(g):
    """Stahlfahne 3 mm auf der Schlitten-Oberkante, ragt nach hinten über die Wagen."""
    a, b = P["fahne_x"]
    z0 = g["s0"] + P["sl_hoehe"]
    s = box(a, b, P["fahne_y0"], g["y_sl"] + 2, z0, z0 + P["fahne_dicke"])
    for x in fahne_schrauben():
        s = s.cut(zyl(4.5, 5, x, (g["y_wa"] + g["y_sl"]) / 2, z0 - 1))
    return s


def ref_schalter():
    """Sensorfläche über der Fahne bei Schlitten ganz oben (feste Lage)."""
    g1 = geo(1.0)
    zf = g1["s0"] + P["sl_hoehe"] + P["fahne_dicke"] + P["ref_luft"]
    unter = g1["z_kb"] - 4.0 - zf                          # Mutter unter dem Sockel
    ueber = g1["z_kb"] + P["kopf_basis"] - zf               # Mutter auf dem Sockel
    sch = kt.naeherungsschalter_m12(50.0, (unter, ueber))
    sch.translate(V(P["ref_x"], P["ref_y"], zf))
    return fc_dok.fest(sch)


# ---------------------------------------------------------------- Druck
def mutterblock_schrauben(g):
    s0 = g["s0"]
    zs = s0 + P["mb_z"] + P["mb_steg"]
    return [(-12.0, zs + 12), (12.0, zs + 12), (-12.0, zs + 36), (12.0, zs + 36)]


def mutterblock(g):
    bx = P["mb_x"]
    s0 = g["s0"]
    zs = s0 + P["mb_z"]
    s = box(-bx, bx, g["y_wa"] - P["mb_platte"], g["y_wa"], zs, zs + P["mb_steg"] + 44)
    s = s.fuse(box(-bx, bx, g["y_gp"] + 2, g["y_wa"], zs, zs + P["mb_steg"]))
    s = s.cut(zyl(14.0, P["mb_steg"] + 2, 0, g["y_sp"], zs - 1))
    for x, y in mutter_loecher(g):
        s = s.cut(zyl(P["m4_durchgang"], P["mb_steg"] + 2, x, y, zs - 1))
        s = s.cut(sechskant(7.2, 3.5, x, y, zs + P["mb_steg"] - 3.5))
    yr = g["y_wa"] - P["mb_platte"]                           # Rückseite der Platte
    for x, z in P["halter_schrauben"]:                     # Freibohrung für die Halterschraube
        if s0 + z > zs:
            s = s.cut(zyl(P["m5_durchgang"], 7, x, g["y_wa"] + 1, s0 + z, V(0, -1, 0)))
    for x, z in mutterblock_schrauben(g):                     # M4 durch, Mutter hinten eingepresst
        s = s.cut(zyl(P["m4_durchgang"], P["mb_platte"] + 2, x, g["y_wa"] + 1, z, V(0, -1, 0)))
        s = s.cut(fc_dok.mutter(4, V(x, yr + 1.5, z), V(0, 1, 0)))
    return s.removeSplitter()


def kopf_schrauben(g):
    return [(-15.0, g["y0"] + P["gp_dicke"] / 2), (15.0, g["y0"] + P["gp_dicke"] / 2),
            (-P["schiene_x"], (g["y_gp"] + g["y_sch"]) / 2),
            (P["schiene_x"], (g["y_gp"] + g["y_sch"]) / 2)]


def zkopf(g):
    """Z-Kopf-Sockel (Druck): FK10 im Sockel, Referenzschalter, Befestigung auf
    Grundplatte und Leisten, Einsätze für den Motorhalter und den Halter der X-Kette."""
    gx = P["kopf_x"]
    zb = g["z_kb"]
    zb1 = zb + P["kopf_basis"]
    yv = max(g["y_sp"] + 28.2 + 3, P["ref_y"] + 6.1 + 4)
    yh = g["y0"] - 8
    s = box(-P["kopf_x_rechts"], gx, yh, yv, zb, zb1)
    # FK10 im Sockel, Flansch oben aufliegend, 4x M4 in Muttern unten
    s = s.cut(zyl(35.0, P["kopf_basis"] + 2, 0, g["y_sp"], zb - 1))
    for dx in (-P["fk_loch"], P["fk_loch"]):
        for dy in (-P["fk_loch"], P["fk_loch"]):
            s = s.cut(zyl(P["m4_durchgang"], P["kopf_basis"] + 2, dx, g["y_sp"] + dy, zb - 1))
            s = s.cut(fc_dok.mutter(4, V(dx, g["y_sp"] + dy, zb + 1.5), V(0, 0, 1)))
    # Motorhalter: 4x M4 in Muttern unten unter den Säulen
    for x, y in motorhalter_schrauben(g):
        s = s.cut(zyl(P["m4_durchgang"], P["kopf_basis"] + 2, x, y, zb - 1))   # Mutter unten
        s = s.cut(fc_dok.mutter(4, V(x, y, zb + 1.5), V(0, 0, 1)))
    # Halter der X-Energiekette: 2x M5 in der Rückseite, Muttern von unten eingeschoben
    for x in P["xk_halter_x"]:
        s = s.cut(zyl(P["m5_durchgang"], 14, x, yh - 1, zb + 10, V(0, 1, 0)))   # Mutter von unten
        s = s.cut(fc_dok.mutter(5, V(x, yh + 8, zb + 10), V(0, 1, 0), V(0, 0, -1), 11))
    # Referenzschalter M12 senkrecht
    s = s.cut(zyl(12.2, P["kopf_basis"] + 2, P["ref_x"], P["ref_y"], zb - 1))
    # Befestigung auf Grundplatte und Leisten: M5 gesenkt
    for x, y in kopf_schrauben(g):
        s = s.cut(zyl(P["m5_durchgang"], P["kopf_basis"] + 2, x, y, zb - 1))
        s = s.cut(zyl(P["m5_senk_d"], P["m5_senk_tiefe"] + 1, x, y, zb1 - P["m5_senk_tiefe"]))
    return s.removeSplitter()


def motorhalter_schrauben(g):
    """Je Säule 2x M4 senkrecht durch Säule und Motorplatte in den Sockel."""
    ys = g["y_sp"] + P["saeule_dy"]
    return [(sx * 36.0, ys + dy) for sx in (-1, 1) for dy in (-6.0, 6.0)]


def zmotorhalter(g):
    """Motorhalter (Druck), eigenes Teil: zwei Säulen und Motorplatte. Wird nach dem
    Festlager und der Kupplung aufgesetzt; die Sockelschrauben bleiben zugänglich."""
    zb1 = g["z_kb"] + P["kopf_basis"]
    sx = P["kopf_saeule"]
    ys = g["y_sp"] + P["saeule_dy"]
    s = None
    for x0 in (-42.0, 42.0 - sx):
        sa = box(x0, x0 + sx, ys - 12, ys + 12, zb1, g["z_mp"] + 0.01)
        s = sa if s is None else s.fuse(sa)
    zp = g["z_mp"]
    s = s.fuse(box(-42.0, 42.0, g["y_sp"] - 32, g["y_sp"] + 32, zp, zp + P["kopf_platte"]))
    s = s.cut(zyl(39.1, P["kopf_platte"] + 2, 0, g["y_sp"], zp - 1))
    a = 47.14 / 2
    for dx in (-a, a):
        for dy in (-a, a):
            s = s.cut(zyl(P["m5_durchgang"], P["kopf_platte"] + 2, dx, g["y_sp"] + dy, zp - 1))
            s = s.cut(sechskant(P["m5_mutter_sw"], P["m5_mutter_tiefe"] + 1, dx, g["y_sp"] + dy,
                                zp - 1))
    for x, y in motorhalter_schrauben(g):
        s = s.cut(zyl(P["m4_durchgang"], zp + P["kopf_platte"] - zb1 + 2, x, y, zb1 - 1))
    return s.removeSplitter()


def sk_hoehen(g):
    """Unterer Steg, Träger (in Ruhe), oberer Steg: (z0, z1) absolut."""
    s0 = g["s0"]
    u0 = s0 + P["steg_unten"]
    c0 = u0 + P["steg_h"]
    o0 = c0 + P["traeger_h"] + P["schwimmweg"]
    return (u0, c0), (c0, c0 + P["traeger_h"]), (o0, o0 + P["steg_h"])


def sk_vorn():
    return P["brenner_y"] + P["brenner_d"] / 2 + 5.0


def halter(g):
    """Schwimmkopf-Halter unten (Druck): Rückenplatte am Schlitten (3x M5 gesenkt) und
    unterer Steg mit den Sacklöchern der Stäbe (eingepresst). Seitlich liegend (Rücken
    unten) ohne Stützen zu drucken. Der Träger liegt auf dem unteren Steg; hebt er sich,
    schaltet der Schalter im oberen Steg."""
    (u0, u1), _, (o0, o1) = sk_hoehen(g)
    y0, yr, yv = g["y_sl"], g["y_sl"] + P["rueck_dicke"], sk_vorn()
    bx, rx = P["sk_x"], P["rueck_x"]
    s = box(-rx, rx, y0, yr, u0, o0)
    s = s.fuse(box(-bx, bx, y0, yv, u0, u1))
    s = s.removeSplitter()
    s = s.cut(zyl(P["brenner_d"] + 2, u1 - u0 + 2, 0, P["brenner_y"], u0 - 1))
    for x in (-P["stab_x"], P["stab_x"]):
        s = s.cut(zyl(P["stab_d"] - 0.1, P["stab_sack"] + 0.01, x, P["stab_y"], u1 - P["stab_sack"]))
    for x, z in P["halter_schrauben"]:                   # M5 gesenkt in den Schlitten
        z += g["s0"]
        s = s.cut(zyl(P["m5_durchgang"], P["rueck_dicke"] + 2, x, y0 - 1, z, V(0, 1, 0)))
        s = s.cut(zyl(P["m5_senk_d"], P["m5_senk_tiefe"] + 1, x, yr - P["m5_senk_tiefe"], z,
                      V(0, 1, 0)))
    for x, z in mutterblock_schrauben(g):                   # Köpfe der Mutterblock-Schrauben
        s = s.cut(zyl(8.5, P["rueck_dicke"] + 2, x, y0 - 1, z, V(0, 1, 0)))
    return s.removeSplitter()


def oben_schrauben(g):
    return [(sx * P["oben_m5_x"], (g["y_wa"] + g["y_sl"]) / 2) for sx in (-1, 1)]


def schalter_lage(g):
    """Sensorfläche und Lage der beiden Muttern (eingepresst, Kontermutter) ab der Fläche."""
    _, _, (o0, o1) = sk_hoehen(g)
    zf = o0 + P["sk_schalter_rueck"]
    return zf, (o1 - 4.5 - zf, o1 - zf)


def halter_oben(g):
    """Oberer Steg (Druck): liegt auf der Rückenplatte, nach hinten über die Schlitten-
    Oberkante verlängert und dort mit 2x M5 von oben verschraubt (nach dem Träger
    montiert, fängt die Stäbe in seinen Sacklöchern ein). Darin der Schalter. Flach
    (Oberseite unten) zu drucken."""
    _, _, (o0, o1) = sk_hoehen(g)
    y0 = g["y_sl"]
    bx, ex = P["sk_x"], P["oben_m5_x"] + 8.0
    s = box(-bx, bx, y0 + 2.5, P["steg_oben_vorn"], o0, o1)        # über dem Schlitten: Referenzfahne frei
    s = s.fuse(box(-ex, ex, g["y_wa"] - 4.0, y0 + 2.6, o0, o1)).removeSplitter()
    s = s.cut(zyl(P["brenner_d"] + 2, o1 - o0 + 2, 0, P["brenner_y"], o0 - 1))
    for x in (-P["stab_x"], P["stab_x"]):
        s = s.cut(zyl(P["stab_d"], P["stab_sack"], x, P["stab_y"], o0 - 0.01))
    for x, y in oben_schrauben(g):
        s = s.cut(zyl(P["m5_durchgang"], o1 - o0 + 2, x, y, o0 - 1))
        s = s.cut(zyl(P["m5_senk_d"], P["m5_senk_tiefe"] + 1, x, y, o1 - P["m5_senk_tiefe"]))
    sx, sy = P["sk_schalter"]
    s = s.cut(zyl(12.2, o1 - o0 + 2, sx, sy, o0 - 1))
    s = s.cut(sechskant(*fc_dok.MUTTER[12], sx, sy, o1 - 4.5))        # Mutter M12 × 1 eingepresst
    return s.removeSplitter()


def traeger(g):
    """Brennerträger (Druck), hintere Klemmschale: gleitet auf den Stäben (Bohrungen auf
    8 aufgerieben, je ein Schmiernippel M6 seitlich auf halber Höhe), der Brenner liegt
    in der Halbschale und wird mit dem Klemmdeckel (4x M4 in Muttern, von oben und unten
    eingeschoben) auf dem Verbundrohr gespannt."""
    _, (c0, c1), _ = sk_hoehen(g)
    yb = P["brenner_y"]
    s = box(-P["sk_x"], P["sk_x"], g["y_sl"] + P["rueck_dicke"] + 0.5, yb, c0, c1)
    s = s.cut(zyl(P["brenner_d"], c1 - c0 + 2, 0, yb, c0 - 1))
    bx, nb, zm = P["sk_x"], P["nippel_butzen"], (c0 + c1) / 2
    for sx in (-1, 1):                                   # Butzen für den Schmiernippel, unten 45°
        pr = [V(sx * bx, P["stab_y"] - 6, zm - 6 - nb), V(sx * (bx + nb), P["stab_y"] - 6, zm - 6),
              V(sx * (bx + nb), P["stab_y"] - 6, zm + 6), V(sx * bx, P["stab_y"] - 6, zm + 6)]
        bu = Part.Face(Part.makePolygon(pr + [pr[0]])).extrude(V(0, 12, 0))
        s = s.fuse(bu)
    s = s.removeSplitter()
    for sx in (-1, 1):
        x = sx * P["stab_x"]
        s = s.cut(zyl(P["traeger_bohrung"], c1 - c0 + 2, x, P["stab_y"], c0 - 1))   # aufreiben auf 8
        s = s.cut(zyl(5.0, bx + nb - P["stab_x"] + 1, sx * (bx + nb + 0.5), P["stab_y"], zm,
                      V(-sx, 0, 0)))                     # M6 bis in die Stabbohrung
    for x in (-P["klemm_x"], P["klemm_x"]):
        for i, dz in enumerate(P["klemm_z"]):
            z = c0 + dz
            s = s.cut(zyl(P["m4_durchgang"], 7.5, x, yb + 1, z, V(0, -1, 0)))
            raus = V(0, 0, -1) if i == 0 else V(0, 0, 1)
            s = s.cut(fc_dok.mutter(4, V(x, yb - 4.0, z), V(0, 1, 0), raus, 20.0))
    return s.removeSplitter()


def klemmdeckel(g):
    """Vordere Klemmschale (Druck), 0,5 mm Spalt zum Träger; oben der Stahlstift als
    Ziel des Schalters."""
    _, (c0, c1), _ = sk_hoehen(g)
    yb, kx = P["brenner_y"], P["klemm_x"] + 6.0
    s = box(-kx, kx, yb + P["klemm_spalt"], sk_vorn(), c0, c1)
    s = s.cut(zyl(P["brenner_d"], c1 - c0 + 2, 0, yb, c0 - 1))
    for x in (-P["klemm_x"], P["klemm_x"]):
        for dz in P["klemm_z"]:
            s = s.cut(zyl(P["m4_durchgang"], 30, x, sk_vorn() + 1, c0 + dz, V(0, -1, 0)))
    zx, zy = P["sk_ziel"]
    s = s.cut(zyl(5.9, 10.5, zx, zy, c1 - 10.5))          # Zylinderstift 6 x 10 (Ziel des Schalters)
    return s.removeSplitter()


# ---------------------------------------------------------------- Kaufteile
def kaufteile(g):
    d = {}
    sch = None
    for x in (-P["schiene_x"], P["schiene_x"]):
        r = kt.hgr15(P["gp_oben"] - P["z_unten"])
        r.rotate(V(0, 0, 0), V(1, 0, 0), -90)
        r.translate(V(x, g["y_sch"], P["gp_oben"]))
        sch = r if sch is None else sch.fuse(r)
    d["Z_Schienen_HGR15"] = fc_dok.fest(sch)
    wa = None
    for x in (-P["schiene_x"], P["schiene_x"]):
        w = kt.hgh15ca()
        w.rotate(V(0, 0, 0), V(1, 0, 0), -90)
        w.translate(V(x, g["y_sch"], g["s0"] + P["sl_hoehe"] / 2))
        wa = w if wa is None else wa.fuse(w)
    d["Z_Wagen_HGH15CA"] = fc_dok.fest(wa)
    zs = g["s0"] + P["mb_z"]
    m = kt.sfu1204_mutter()
    m.rotate(V(0, 0, 0), V(0, 0, 1), 30)              # Flanschbohrungen wie im Mutterblock
    m.translate(V(0, g["y_sp"], zs))
    d["Z_Mutter_SFU1204"] = fc_dok.fest(m)
    sp = kt.sfu1204(g["z_fk"] - P["spindel_unten"])
    sp.translate(V(0, g["y_sp"], P["spindel_unten"]))
    sp = sp.fuse(zyl(8.0, 18.0, 0, g["y_sp"], g["z_fk"]))      # Wellenende Ø8 in die Kupplung
    d["Z_Spindel_SFU1204"] = fc_dok.fest(sp)
    f = kt.fk10(P["fk_loch"])
    f.translate(V(0, g["y_sp"], g["z_fk"]))
    d["Z_Festlager_FK10"] = fc_dok.fest(f)
    k = kt.kupplung(25.0, P["kupplung_l"])
    k.translate(V(0, g["y_sp"], g["z_fk"] + 2.5))
    d["Z_Kupplung"] = fc_dok.fest(k)
    mo, _ = kt.nema23(56.0, 8.0, kabel_winkel=270.0)
    mo.translate(V(0, g["y_sp"], g["z_mp"] + P["kopf_platte"]))
    d["Z_Motor_NEMA23"] = fc_dok.fest(mo)
    (u0, u1), (_, c1), (o0, o1) = sk_hoehen(g)
    st = None
    z_st = u1 - P["stab_sack"] + ((o0 - u1) + 2 * P["stab_sack"] - P["stab_l"]) / 2
    for x in (-P["stab_x"], P["stab_x"]):
        s = zyl(P["stab_d"], P["stab_l"], x, P["stab_y"], z_st)
        st = s if st is None else st.fuse(s)
    d["Z_Stäbe_D8"] = st
    zf, mu = schalter_lage(g)
    sch = kt.naeherungsschalter_m12(50.0, mu)
    sch.translate(V(P["sk_schalter"][0], P["sk_schalter"][1], zf))
    d["Z_Schalter_Schwimmkopf"] = fc_dok.fest(sch)
    zx, zy = P["sk_ziel"]
    d["Z_Zielstift_6x10"] = zyl(6.0, 10.0, zx, zy, c1 - 10.0)
    _, (c0, _), _ = sk_hoehen(g)
    nip = None
    for sx in (-1, 1):                                   # Kegelschmiernippel M6 (SW7)
        x0 = sx * (P["sk_x"] + P["nippel_butzen"])
        n = sechskant(7.0, 5.0, 0, 0, 0)
        n = n.fuse(zyl(5.0, 5.0, 0, 0, 5.0)).fuse(Part.makeSphere(2.5, V(0, 0, 10.0)))
        n.rotate(V(0, 0, 0), V(0, 1, 0), 90.0 * sx)
        n.translate(V(x0, P["stab_y"], (c0 + c1) / 2))
        nip = n if nip is None else nip.fuse(n)
    d["Z_Schmiernippel_M6"] = nip
    b = kt.brenner_sp80m()
    b.translate(V(0, P["brenner_y"], g["c0"] - P["brenner_unter_traeger"]))
    d["Brenner_SP80M"] = fc_dok.fest(b)
    d["Z_Referenzschalter"] = ref_schalter()
    return d


def teile(lage=None):
    g = geo(lage)
    eigen = {"z_grundplatte": (grundplatte(), "alu"), "z_leisten_20x20": (leisten(), "alu"),
             "z_schlitten": (schlitten(g), "alu"), "z_mutterblock": (mutterblock(g), "druck"),
             "z_kopf": (zkopf(g), "druck"), "z_motorhalter": (zmotorhalter(g), "druck"),
             "z_halter": (halter(g), "druck"), "z_halter_oben": (halter_oben(g), "druck"),
             "z_traeger": (traeger(g), "druck"),
             "z_klemmdeckel": (klemmdeckel(g), "druck"), "z_ref_fahne": (ref_fahne(g), "stahl")}
    kauf = {n: (s, "zukauf") for n, s in kaufteile(g).items()}
    return g, eigen, kauf


GEWOLLT = [{"Z_Spindel_SFU1204", "Z_Kupplung"}, {"Z_Motor_NEMA23", "Z_Kupplung"},
           {"Z_Stäbe_D8", "z_halter"}, {"Z_Zielstift_6x10", "z_klemmdeckel"},
           {"Z_Stäbe_D8", "z_traeger"}]         # Presssitz / Welle in Bohrung / Trägerbohrung wird aufgerieben


def main():
    g, eigen, kauf = teile()
    pfad = os.path.join(OUT, "z_achse.FCStd")
    log = []                                            # Radien und Fasen an den Druckteilen
    sx = fc_dok.sexy({n: s for n, (s, f) in eigen.items() if f == "druck"}, pfad, log)
    eigen.update({n: (s, eigen[n][1]) for n, s in sx.items()})
    doc, offen = fc_dok.dokument(pfad)
    for n, (shp, farbe) in list(eigen.items()) + list(kauf.items()):
        fc_dok.teil(doc, n, shp, farbe)
    fc_dok.speichern(doc, pfad, offen)

    import Mesh
    for n, (shp, farbe) in eigen.items():
        shp.exportStep(os.path.join(OUT, n + ".step"))
        if farbe == "druck":
            Mesh.Mesh(shp.tessellate(0.05)).write(os.path.join(OUT, n + ".stl"))

    with open(os.path.join(OUT, "pruefung.txt"), "w") as f:
        for n, (shp, _) in eigen.items():
            bb = shp.BoundBox
            f.write("%-16s gültig: %s, %.1f x %.1f x %.1f mm\n"
                    % (n, shp.isValid(), bb.XLength, bb.YLength, bb.ZLength))
        f.write("\n".join(log) + "\n")
        for n, (shp, _) in eigen.items():
            fc_dok.schreibe_waende(f, n, shp)
        for lage in (0.0, 1.0):
            gl, el, kl = teile(lage)
            alle = list(el.items()) + list(kl.items())
            k = 0
            for i, (na, (a, _)) in enumerate(alle):
                for nb, (b, _) in alle[i + 1:]:
                    if {na, nb} in GEWOLLT or not a.BoundBox.intersect(b.BoundBox):
                        continue
                    v = a.common(b).Volume
                    if v > 1e-2:
                        f.write("Lage %.0f: Kollision %s / %s: %.1f mm³\n" % (lage, na, nb, v))
                        k += 1
            dz = kl["Brenner_SP80M"][0].BoundBox.ZMin
            f.write("Lage %.0f (%s): %d Kollisionen, Düse z = %.1f (Brücken-UK = 0, "
                    "Rahmen-OK ≈ -57)\n" % (lage, "unten" if lage == 0 else "oben", k, dz))
        f.write("Brennerachse %.0f mm vor Brückenmitte; Spindel y %.1f\n"
                % (P["brenner_y"], g["y_sp"]))


main()
