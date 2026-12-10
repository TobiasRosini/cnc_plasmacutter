"""
Einpressmuster für Muttern: je Gewindegröße eine Leiste mit drei Sechskanttaschen,
die Schlüsselweite in drei Stufen. Damit wird das Druckspiel ermittelt, bei dem die
Muttern sicher halten; danach werden die Taschen in allen Druckteilen angepasst
(`fc_dok.MUTTER` und die *_mutter_sw-Parameter der Teileskripte).

Stufen je Größe (Markierung: Punkte vorn auf der Oberseite):
  1 Punkt   = aktuelles Maß der Taschen in den Teilen
  2 Punkte  = 0,1 mm enger
  3 Punkte  = 0,2 mm enger
Ergebnis erster Druck (Dez. 2026): 3 Punkte klemmt, außer M5 und M12 (zu lose).
Die Werte sind in fc_dok.MUTTER übernommen; ein neuer Druck prüft damit Stufe 1
gegen die neuen Maße.
Taschen von oben offen, Achse senkrecht (wie die meisten Einpresstaschen), darunter
Boden 2 mm mit Durchgangsbohrung. Taschentiefe wie in den Teilen.

Erzeugt im selben Ordner: einpressmuster.stl (alle Leisten in Drucklage, auf einer
Platte), einpressmuster.step, pruefung.txt (Maße je Tasche).

  python3 cad/live.py cad/einpressmuster/einpressmuster.py
"""
import math
import os
import sys

import FreeCAD as App
import Mesh
import Part

OUT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(OUT))
import fc_dok  # noqa: E402

V = App.Vector

# Größe: (Schlüsselweite aktuell, Taschentiefe, Bohrung) – aktuelle Werte aus den Teilen
GROESSEN = [
    ("M3", fc_dok.MUTTER[3][0], fc_dok.MUTTER[3][1], 3.4),
    ("M4", fc_dok.MUTTER[4][0], fc_dok.MUTTER[4][1], 4.5),
    ("M5", fc_dok.MUTTER[5][0], fc_dok.MUTTER[5][1], 5.5),
    ("M6", fc_dok.MUTTER[6][0], fc_dok.MUTTER[6][1], 6.6),
    ("M8", fc_dok.MUTTER[8][0], fc_dok.MUTTER[8][1], 9.0),     # y_antrieb
    ("M12", fc_dok.MUTTER[12][0], fc_dok.MUTTER[12][1], 12.5), # z_achse: Mutter M12 × 1 des LJ12A3
]
STUFEN = [0.0, -0.1, -0.2]           # gegen das aktuelle Maß
BODEN = 2.0
WAND = 4.0                           # um die Tasche (über Eck gemessen)
PUNKT = 1.6                          # Durchmesser der Markierung
ABSTAND = 6.0                        # zwischen den Leisten auf der Platte


def tasche(sw, h, x, y, z):
    r = sw / math.sqrt(3)
    pts = [V(x + r * math.cos(math.radians(60 * i)), y + r * math.sin(math.radians(60 * i)), z)
           for i in range(7)]               # Schlüsselflächen quer zur Leiste (y)
    return Part.Face(Part.makePolygon(pts)).extrude(V(0, 0, h + 1))


def leiste(sw0, h, bohr):
    ecke = (sw0 / math.sqrt(3)) * 2         # Eckmaß
    zelle = ecke + WAND
    rand = 2.5 + PUNKT                       # Streifen vorn für die Punkte
    b, t, hoehe = 3 * zelle, sw0 + 2 * WAND + rand, BODEN + h
    s = Part.makeBox(b, t, hoehe)
    yc = rand + WAND + sw0 / 2
    for i, d in enumerate(STUFEN):
        xc = zelle * (i + 0.5)
        s = s.cut(tasche(sw0 + d, h, xc, yc, BODEN))
        s = s.cut(Part.makeCylinder(bohr / 2, hoehe + 2, V(xc, yc, -1)))
        for k in range(i + 1):               # Markierung: i+1 Punkte, 0,6 tief in der Oberseite
            px = xc + (k - i / 2) * (PUNKT + 1.4)
            s = s.cut(Part.makeCylinder(PUNKT / 2, 1.6, V(px, rand / 2 + 0.5, hoehe - 0.6)))
    return s.removeSplitter(), b, t


def main():
    teile, zeilen, x, y, zeile_t = [], [], 0.0, 0.0, 0.0
    zeilen.append("Einpressmuster Muttern: Stufe 1 Punkt = aktuell, 2 Punkte = -0,1, 3 Punkte = -0,2 mm")
    for name, sw0, h, bohr in GROESSEN:
        s, b, t = leiste(sw0, h, bohr)
        if x + b > 200:                      # nächste Reihe
            x, y = 0.0, y + zeile_t + ABSTAND
            zeile_t = 0.0
        s.translate(V(x, y, 0))
        teile.append(s)
        zeilen.append("%-4s Tiefe %.1f, Bohrung %.1f, SW %s   Leiste %.0f × %.0f × %.1f mm"
                      % (name, h, bohr, " / ".join("%.2f" % (sw0 + d) for d in STUFEN), b, t, BODEN + h))
        x += b + ABSTAND
        zeile_t = max(zeile_t, t)
    comp = Part.makeCompound(teile)
    bb = comp.BoundBox
    zeilen.append("Platte %.0f × %.0f mm, alle Leisten gültig: %s"
                  % (bb.XLength, bb.YLength, all(s.isValid() for s in teile)))
    comp.exportStep(os.path.join(OUT, "einpressmuster.step"))
    Mesh.Mesh(comp.tessellate(0.1)).write(os.path.join(OUT, "einpressmuster.stl"))
    with open(os.path.join(OUT, "pruefung.txt"), "w") as f:
        f.write("\n".join(zeilen) + "\n")
    print("\n".join(zeilen))


main()
