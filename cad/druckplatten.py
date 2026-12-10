#!/usr/bin/env python3
"""
Druckplatten für OrcaSlicer: verteilt alle Druckteile in ihrer Drucklage auf Platten.

Ohne FreeCAD, ohne numpy. Liest
  - cad/stueckliste.md      Druckteile und Anzahl (Art „Druck“), STL aus der Spalte Datei
  - cad/druckbarkeit.txt    Drucklage je Teil (Modellachse nach oben)
und schreibt
  - cad/druckplatten/platte_NN_<material>.3mf   je Platte eine 3MF, Teile fertig liegend und verteilt
  - cad/druckplatten/druckplatten.txt           Übersicht: Platten, Teile, Höhe

In OrcaSlicer: Datei öffnen (bei der Frage „nur Geometrie“ laden), Drucker „Tobi Klipper“,
Filament und Prozess wählen, slicen. Die Teile liegen schon in Drucklage auf dem Bett.

Bett: Druckbereich des Klipper-Druckers aus OrcaSlicer (x 0–217, y 11–220), Rand und Abstand unten.
Material je Teil in MATERIAL (Rest: STANDARD); jedes Material bekommt eigene Platten.
"""
import math
import os
import re
import sys
import zipfile

CAD = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, CAD)
from pruefe_druck import LAGEN, lies_stl  # noqa: E402

OUT = os.path.join(CAD, "druckplatten")

BETT_X = (0.0, 217.0)
BETT_Y = (11.0, 220.0)
RAND = 4.0          # mm Abstand zum Bettrand
ABSTAND = 5.0       # mm zwischen den Teilen

STANDARD = "PETG"
# Teile nahe am Brenner bzw. mit Wärme/Spritzern: ASA
MATERIAL = {
    "x_wagenkoerper": "ASA",
    "x_motorbock": "ASA",
    "z_kopf": "ASA",
    "z_halter": "ASA",
    "z_halter_oben": "ASA",
    "z_klemmdeckel": "ASA",
    "z_motorhalter": "ASA",
    "z_mutterblock": "ASA",
    "z_traeger": "ASA",
}


def druckteile():
    """[(stl-name, relativer Pfad, Anzahl)] aus der Stückliste, gleiche STL zusammengefasst."""
    teile = {}
    with open(os.path.join(CAD, "stueckliste.md"), encoding="utf-8") as f:
        for z in f:
            s = [c.strip() for c in z.split("|")]
            if len(s) < 9 or s[4] != "Druck":
                continue
            anzahl, datei = int(s[3]), s[7]
            if not datei.endswith(".step"):
                raise SystemExit("Druckteil ohne Datei in der Stückliste: %s" % s[2])
            rel = datei[:-5] + ".stl"
            name = os.path.basename(rel)[:-4]
            if name in teile:
                teile[name][1] += anzahl
            else:
                teile[name] = [rel, anzahl]
    return [(n, r, a) for n, (r, a) in sorted(teile.items())]


def lagen():
    res = {}
    with open(os.path.join(CAD, "druckbarkeit.txt"), encoding="utf-8") as f:
        for z in f:
            m = re.match(r"(GRÜN|GELB)\s+(\S+)\s+Lage ([+-][XYZ] oben)", z)
            if m:
                res[m.group(2)] = m.group(3)
    return res


def zerlegen(tri):
    """Getrennte Körper einer STL (eine STL kann mehrere Teile in Einbaulage enthalten).
    Zusammenhang über gemeinsame Punkte; Hüllen innerhalb eines anderen Körpers (Hohlräume)
    bleiben bei diesem. Reihenfolge nach Lage im Modell (x, y, z)."""
    eltern = list(range(len(tri)))

    def wurzel(i):
        while eltern[i] != i:
            eltern[i] = eltern[eltern[i]]
            i = eltern[i]
        return i
    erster = {}
    for i, t in enumerate(tri):
        for p in t:
            k = (round(p[0], 3), round(p[1], 3), round(p[2], 3))
            if k in erster:
                a, b = wurzel(i), wurzel(erster[k])
                if a != b:
                    eltern[a] = b
            else:
                erster[k] = i
    gruppen = {}
    for i in range(len(tri)):
        gruppen.setdefault(wurzel(i), []).append(tri[i])

    def box(g):
        return ([min(p[i] for t in g for p in t) for i in range(3)],
                [max(p[i] for t in g for p in t) for i in range(3)])
    teile = sorted(gruppen.values(), key=lambda g: -math.prod(h - l for l, h in zip(*box(g))))
    koerper = []
    for g in teile:
        lo, hi = box(g)
        for k in koerper:
            klo, khi = box(k)
            if all(klo[i] - 1e-3 <= lo[i] and hi[i] <= khi[i] + 1e-3 for i in range(3)):
                k.extend(g)
                break
        else:
            koerper.append(list(g))
    return sorted(koerper, key=lambda g: box(g)[0])


def legen(tri, lage):
    """Dreiecke in Drucklage, Unterseite auf z 0, Ecke der Grundfläche auf (0, 0)."""
    f = LAGEN[lage]
    tri = [[f(*p) for p in t] for t in tri]
    lo = [min(p[i] for t in tri for p in t) for i in range(3)]
    tri = [[(p[0] - lo[0], p[1] - lo[1], p[2] - lo[2]) for p in t] for t in tri]
    hi = [max(p[i] for t in tri for p in t) for i in range(3)]
    return tri, hi


class Platte:
    """Einfaches MaxRects-Packen (beste kurze Seite) auf dem nutzbaren Bett."""

    def __init__(self, material):
        self.material = material
        self.w = BETT_X[1] - BETT_X[0] - 2 * RAND + ABSTAND
        self.h = BETT_Y[1] - BETT_Y[0] - 2 * RAND + ABSTAND
        self.frei = [(0.0, 0.0, self.w, self.h)]
        self.teile = []     # (name, x, y, gedreht, b, t, hoehe)

    def platz(self, b, t):
        beste = None
        for (fx, fy, fw, fh) in self.frei:
            for gedreht, (bb, tt) in ((False, (b, t)), (True, (t, b))):
                if bb <= fw + 1e-6 and tt <= fh + 1e-6:
                    wert = (min(fw - bb, fh - tt), max(fw - bb, fh - tt), fy, fx)
                    if beste is None or wert < beste[0]:
                        beste = (wert, fx, fy, gedreht, bb, tt)
        return beste

    def setzen(self, x, y, b, t):
        neu = []
        for (fx, fy, fw, fh) in self.frei:
            if x >= fx + fw or x + b <= fx or y >= fy + fh or y + t <= fy:
                neu.append((fx, fy, fw, fh))
                continue
            if x > fx:
                neu.append((fx, fy, x - fx, fh))
            if x + b < fx + fw:
                neu.append((x + b, fy, fx + fw - x - b, fh))
            if y > fy:
                neu.append((fx, fy, fw, y - fy))
            if y + t < fy + fh:
                neu.append((fx, y + t, fw, fy + fh - y - t))
        self.frei = [r for r in neu if not any(
            r is not o and r[0] >= o[0] and r[1] >= o[1] and r[0] + r[2] <= o[0] + o[2]
            and r[1] + r[3] <= o[1] + o[3] and (r != o or neu.index(r) > neu.index(o)) for o in neu)]


def packen(stuecke):
    """stuecke: [(name, material, b, t, hoehe)] -> [Platte]; größte Teile zuerst, jedes auf die
    erste Platte desselben Materials, auf der es Platz hat (gleiche Teile bleiben so meist zusammen)."""
    platten = []
    for s in sorted(stuecke, key=lambda s: (s[1], -(s[2] * s[3]), s[0])):
        b, t = s[2] + ABSTAND, s[3] + ABSTAND
        for p in [p for p in platten if p.material == s[1]] + [None]:
            if p is None:
                p = Platte(s[1])
                platten.append(p)
            pl = p.platz(b, t)
            if pl is not None:
                break
        else:
            pl = None
        if pl is None:
            raise SystemExit("Teil passt nicht aufs Bett: %s" % s[0])
        _, x, y, gedreht, bb, tt = pl
        p.setzen(x, y, bb, tt)
        p.teile.append((s[0], x, y, gedreht, s[2], s[3], s[4]))
    return platten


def netz(tri):
    """Dreiecke -> (Punkte, Indizes) mit zusammengelegten Punkten."""
    idx, punkte, dreiecke = {}, [], []
    for t in tri:
        d = []
        for p in t:
            k = (round(p[0], 4), round(p[1], 4), round(p[2], 4))
            if k not in idx:
                idx[k] = len(punkte)
                punkte.append(k)
            d.append(idx[k])
        if len(set(d)) == 3:
            dreiecke.append(d)
    return punkte, dreiecke


def schreibe_3mf(pfad, platte, netze):
    namen = sorted({t[0] for t in platte.teile})
    oid = {n: i + 1 for i, n in enumerate(namen)}
    m = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<model unit="millimeter" xml:lang="de-DE" '
         'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">',
         ' <metadata name="Title">Plasmatisch %s</metadata>' % os.path.basename(pfad)[:-4],
         ' <resources>']
    for n in namen:
        punkte, dreiecke = netze[n]
        m.append('  <object id="%d" name="%s" type="model"><mesh><vertices>' % (oid[n], n))
        m.extend('<vertex x="%.4f" y="%.4f" z="%.4f"/>' % p for p in punkte)
        m.append('</vertices><triangles>')
        m.extend('<triangle v1="%d" v2="%d" v3="%d"/>' % tuple(d) for d in dreiecke)
        m.append('</triangles></mesh></object>')
    m.append(' </resources>')
    m.append(' <build>')
    x0, y0 = BETT_X[0] + RAND, BETT_Y[0] + RAND
    for (n, x, y, gedreht, b, t, _h) in platte.teile:
        if gedreht:     # 90° um z: (x, y) -> (-y, x), danach um die alte Tiefe nach rechts
            mat = (0, 1, 0, -1, 0, 0, 0, 0, 1, x0 + x + t, y0 + y, 0)
        else:
            mat = (1, 0, 0, 0, 1, 0, 0, 0, 1, x0 + x, y0 + y, 0)
        m.append('  <item objectid="%d" transform="%s"/>' % (oid[n], " ".join("%g" % v for v in mat)))
    m.append(' </build>')
    m.append('</model>')
    with zipfile.ZipFile(pfad, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml",
                   '<?xml version="1.0" encoding="UTF-8"?>\n'
                   '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
                   '</Types>')
        z.writestr("_rels/.rels",
                   '<?xml version="1.0" encoding="UTF-8"?>\n'
                   '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
                   'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr("3D/3dmodel.model", "\n".join(m))


def main():
    lage = lagen()
    stuecke, netze, info = [], {}, {}
    for name, rel, anzahl in druckteile():
        if name not in lage:
            raise SystemExit("Keine Drucklage für %s in druckbarkeit.txt (erst pruefe_druck.py)" % name)
        koerper = zerlegen(lies_stl(os.path.join(CAD, rel)))
        if len(koerper) > 1 and len(koerper) != anzahl:
            raise SystemExit("%s: %d Körper in der STL, %d Stück in der Stückliste" % (name, len(koerper), anzahl))
        mat = MATERIAL.get(name, STANDARD)
        for k, tri0 in enumerate(koerper, 1):
            n = name if len(koerper) == 1 else "%s_%d" % (name, k)
            tri, (b, t, h) = legen(tri0, lage[name])
            netze[n] = netz(tri)
            stk = anzahl if len(koerper) == 1 else 1
            info[n] = (stk, mat, lage[name], b, t, h)
            stuecke += [(n, mat, b, t, h)] * stk
    platten = packen(stuecke)

    os.makedirs(OUT, exist_ok=True)
    for alt in os.listdir(OUT):
        if alt.endswith(".3mf"):
            os.remove(os.path.join(OUT, alt))
    zeilen = ["Druckplatten (erzeugt von cad/druckplatten.py, nicht von Hand ändern)",
              "Bett x %.0f–%.0f, y %.0f–%.0f, Rand %.0f, Abstand %.0f mm; Teile in Drucklage aus druckbarkeit.txt"
              % (BETT_X + BETT_Y + (RAND, ABSTAND)),
              "%d Teile auf %d Platten (%s)" % (len(stuecke), len(platten), ", ".join(
                  "%s %d" % (m, sum(1 for p in platten if p.material == m))
                  for m in sorted({p.material for p in platten}))), ""]
    for i, p in enumerate(platten, 1):
        datei = "platte_%02d_%s.3mf" % (i, p.material.lower())
        schreibe_3mf(os.path.join(OUT, datei), p, netze)
        hmax = max(t[6] for t in p.teile)
        belegt = sum(t[4] * t[5] for t in p.teile) / ((BETT_X[1] - BETT_X[0]) * (BETT_Y[1] - BETT_Y[0]))
        zeilen.append("%s  %s, %d Teile, max. Höhe %.0f mm, Fläche %.0f %%"
                      % (datei, p.material, len(p.teile), hmax, 100 * belegt))
        zaehl = {}
        for t in p.teile:
            zaehl[t[0]] = zaehl.get(t[0], 0) + 1
        for n in sorted(zaehl):
            zeilen.append("    %2d × %-28s %s, %3.0f × %3.0f × %3.0f mm"
                          % (zaehl[n], n, info[n][2], info[n][3], info[n][4], info[n][5]))
        zeilen.append("")
    with open(os.path.join(OUT, "druckplatten.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(zeilen))
    print("\n".join(zeilen[:3]))


if __name__ == "__main__":
    main()
