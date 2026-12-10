# -*- coding: utf-8 -*-
"""
Bohrungen der gesägten Stahlteile (Profile, Flachstähle) aus dem Zusammenbau auslesen,
für die Bohrzeichnungen (cad/bohrplan_pdf.py -> docs/bohrplan_stahl.pdf).

Je Teil: Lage im Zusammenbau (Skript-Koordinaten), Länge, Querschnitt und alle
Bohrungen als Zylinderflächen (Mitte der Fläche, Achse, Ø). Der Wannenkäfig ist ein
verschweißtes Teil; seine Bohrungen werden den Einzelrohren aus wannenkaefig.py
zugeordnet. Zusätzlich je Teil die ebenen Flächen, die nicht zum Profil gehören
(Schlitze, Aussparungen, Fasen), damit nichts übersehen wird.

Aufruf (Zusammenbau muss offen sein):
  python3 cad/live.py cad/bohrplan.py        schreibt cad/bohrplan.json
"""
import json
import os
import sys
import FreeCAD as App

CAD = os.path.dirname(os.path.abspath(__file__))
V = App.Vector

# Pos. der gesägten Stahlteile (cad/saegeliste.py); 131 Stellfuß ist Gewindestange
STAHL = ("001", "003", "004", "005", "006", "007", "008", "118", "125", "015", "016", "017",
         "018", "019", "033", "072", "074", "075", "012", "013", "136", "009")
R_MIN, R_MAX = 1.0, 10.0


def bohrungen(so):
    res = []
    for f in so.Faces:
        su = f.Surface
        if "Cylinder" not in su.TypeId or not R_MIN <= su.Radius <= R_MAX:
            continue
        a, c = su.Axis, su.Center
        ts = [(v.Point - c).dot(a) for v in f.Vertexes]
        if not ts:
            continue
        t0, t1 = min(ts), max(ts)
        m = c + a * ((t0 + t1) / 2)
        if so.isInside(m, 0.01, True):
            continue
        res.append(dict(m=[round(m.x, 2), round(m.y, 2), round(m.z, 2)],
                        a=[round(abs(a.x), 3), round(abs(a.y), 3), round(abs(a.z), 3)],
                        d=round(2 * su.Radius, 2), tiefe=round(t1 - t0, 2)))
    return res


def ebenen(so):
    """Anzahl ebener Flächen (Rohr glatt: 10, Flachstahl: 6)."""
    return sum(1 for f in so.Faces if "Plane" in f.Surface.TypeId)


def bb(s):
    b = s.BoundBox
    return [round(b.XMin, 2), round(b.XMax, 2), round(b.YMin, 2), round(b.YMax, 2),
            round(b.ZMin, 2), round(b.ZMax, 2)]


def wk_rohre(so):
    """Einzelrohre des Wannenkäfigs (Lage aus wannenkaefig.py, verschoben wie im
    Zusammenbau) mit den Bohrungen darin."""
    # wannenkaefig.py ruft main() ohne __main__-Abfrage auf: nur die Definitionen laden
    pfad = os.path.join(CAD, "wannenkaefig", "wannenkaefig.py")
    quelle = open(pfad, encoding="utf-8").read().rsplit("\nmain()", 1)[0]
    ns = {"__file__": pfad, "__name__": "wannenkaefig_def"}
    exec(compile(quelle, pfad, "exec"), ns)
    wk = type("wk", (), ns)
    g = wk.geo()
    r, ax, ay = wk.P["rohr"], g["ax"], g["ay"]
    k = so.BoundBox
    dx, dy, dz = k.XMin + ax, k.YMin + ay, k.ZMax - (g["z_ring"] + r)
    rohre = []
    for z0, ring in ((g["z_ring"], "Ring oben"), (g["z_boden"] - r, "Rahmen unten")):
        for sx in (-1, 1):
            x0 = ax - r if sx > 0 else -ax
            rohre.append((ring + " längs", [x0 + dx, x0 + r + dx, -ay + dy, ay + dy,
                                            z0 + dz, z0 + r + dz]))
        for sy in (-1, 1):
            y0 = ay - r if sy > 0 else -ay
            rohre.append((ring + " quer", [-ax + r + dx, ax - r + dx, y0 + dy, y0 + r + dy,
                                           z0 + dz, z0 + r + dz]))
    zb = g["z_boden"] - r
    for y in wk.P["querrohre_y"]:
        for sy in (-1, 1):
            rohre.append(("Querrohr Boden", [-ax + r + dx, ax - r + dx, sy * y - r / 2 + dy,
                                             sy * y + r / 2 + dy, zb + dz, zb + r + dz]))
    h = g["z_ring"] - g["z_boden"]
    for sx in (-1, 1):
        x0 = ax - r if sx > 0 else -ax
        for y0 in [-ay, ay - r] + [y - r / 2 for y in wk.P["pfosten_y"]]:
            rohre.append(("Pfosten", [x0 + dx, x0 + r + dx, y0 + dy, y0 + r + dy,
                                      g["z_boden"] + dz, g["z_boden"] + h + dz]))
    loecher = bohrungen(so)
    res = []
    for name, b in rohre:
        drin = [h for h in loecher
                if b[0] - 0.1 <= h["m"][0] <= b[1] + 0.1 and b[2] - 0.1 <= h["m"][1] <= b[3] + 0.1
                and b[4] - 0.1 <= h["m"][2] <= b[5] + 0.1]
        res.append(dict(name="Wannenkäfig: " + name, bb=[round(v, 2) for v in b],
                        loecher=drin, ebenen=None, profil="rohr", wand=wk.P["wand"]))
    return res


def main():
    doc = App.getDocument("zusammenbau")
    teile = []
    for o in doc.Objects:
        if o.TypeId not in ("App::Link", "Part::Feature"):
            continue
        teil = o.Label.split()
        if len(teil) < 2:
            continue
        pos = teil[0].split("+")
        if not any(p in STAHL for p in pos):
            continue
        sh = o.Shape
        if sh.isNull():
            continue
        if "009" in pos:
            for t in wk_rohre(sh.Solids[0]):
                t.update(pos="009", objekt=o.Name)
                teile.append(t)
            continue
        sols = sorted(sh.Solids, key=lambda s: (s.BoundBox.ZMin, s.BoundBox.YMin,
                                                 s.BoundBox.XMin))
        for i, so in enumerate(sols):
            p = pos[0]
            if len(pos) > 1:                     # 074+075: nach Länge zuordnen
                b = so.BoundBox
                p = "074" if max(b.XLength, b.YLength, b.ZLength) < 200 else "075"
            teile.append(dict(pos=p, objekt=o.Name + ("" if len(sols) == 1 else "_%d" % i),
                              bb=bb(so), loecher=bohrungen(so), ebenen=ebenen(so),
                              volumen=round(so.Volume, 1)))
    # Kammträger: Schlitze, Aussparungen, Fasen (keine Bohrungen) aus auflage.py
    sys.path.insert(0, os.path.join(CAD, "auflage"))
    import importlib
    import auflage
    importlib.reload(auflage)
    kt = {k: auflage.P[k] for k in ("kt_t", "kt_l", "kt_fase", "schlitz_b", "schlitz_t",
                                     "raster", "aussparung", "aussparung_y")}
    kt["hoehe"] = auflage.P["kt_oben"] - auflage.P["boden_z"]
    kt["schlitz_y"] = auflage.raster_y()
    ziel = os.path.join(CAD, "bohrplan.json")
    with open(ziel, "w", encoding="utf-8") as f:
        json.dump(dict(teile=teile, kammtraeger=kt), f, ensure_ascii=False, indent=1)
    print(ziel, len(teile), "Teile,", sum(len(t["loecher"]) for t in teile), "Bohrungsflächen")


main()
