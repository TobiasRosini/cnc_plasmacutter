"""
Montagelehre Linearschiene: abgestuftes U, wird von oben über das 40er-Profil mit der
aufliegenden Linearschiene geschoben und richtet die Schiene mittig auf dem Profil aus.
Mehrere Lehren entlang der Schiene setzen, Schiene festziehen, Lehren abziehen.

Querschnitt (Einbaulage, X quer, Z oben, Y = Schienenrichtung, Tiefe der Lehre):
  unten   Öffnung für das Profil, Breite profil_b, Wände wand_b dick, wand_h tief am Profil
  Mitte   Nut für die Schiene, schiene_b breit, schiene_h hoch (Schultern liegen auf dem Profil)
  oben    Steg steg_h dick
Einführfase fase_ein an der Profilöffnung. Außenkanten nach fc_dok.verrunden
(Drucklage Öffnung nach oben, Steg auf dem Bett: senkrechte Kanten R2, Oberseite Fase 1).
Anlageflächen an Profil und Schiene bleiben scharf. spiel wird auf Profil- und
Schienenmaß addiert (0 = Maße wie gemessen, negativ = enger).

Erzeugt im selben Ordner: schienenlehre.stl (in Drucklage, Öffnung oben),
schienenlehre.step (Einbaulage), pruefung.txt.

  python3 cad/live.py cad/schienenlehre/schienenlehre.py
"""
import os
import sys

import FreeCAD as App
import Mesh
import Part

OUT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(OUT))
import fc_dok  # noqa: E402

V = App.Vector

profil_b = 39.89      # Profil 40 × 40, gemessen
schiene_b = 14.96     # Linearschiene, gemessen
schiene_h = 15.2
tiefe = 30.0          # Länge der Lehre entlang der Schiene
wand_b = 20.0         # Seitenwände
steg_h = 20.0         # Steg oben über der Schiene
wand_h = 20.0         # wie weit die Wände am Profil herunterreichen (halbe Profilhöhe)
fase_ein = 1.0        # Einführfase an der Profilöffnung
spiel = -0.21         # Zugabe auf Profil- und Schienenbreite (nach dem 2. Probedruck)


def lehre():
    pb, sb = profil_b + spiel, schiene_b + spiel
    b = pb + 2 * wand_b
    h = wand_h + schiene_h + steg_h
    s = Part.makeBox(b, tiefe, h, V(-b / 2, 0, 0))
    s = s.cut(Part.makeBox(pb, tiefe + 2, wand_h + 1, V(-pb / 2, -1, -1)))        # Profil (+1 unten)
    s = s.cut(Part.makeBox(sb, tiefe + 2, schiene_h + 1, V(-sb / 2, -1, wand_h - 1)))
    if fase_ein > 0:                                                             # Einführfase
        f = fase_ein
        for sx in (-1, 1):
            x0 = sx * pb / 2
            pts = [V(x0, -1, -0.01), V(x0 + sx * f, -1, -0.01), V(x0, -1, f), V(x0, -1, -0.01)]
            s = s.cut(Part.Face(Part.makePolygon(pts)).extrude(V(0, tiefe + 2, 0)))
    s = s.removeSplitter()
    # Nachbarn: Profil und Schiene in Einbaulage (Profil-Oberseite bei z = wand_h), 0,1 kürzer
    # als die Lehre, damit Stirnseiten nicht als Anlageflächen gelten
    # (Breite wie die Öffnung, damit die Prüfung das gewollte Übermaß nicht als Kollision zählt)
    profil = Part.makeBox(pb, tiefe - 0.2, 40, V(-pb / 2, 0.1, wand_h - 40))
    schiene = Part.makeBox(sb, tiefe - 0.2, schiene_h, V(-sb / 2, 0.1, wand_h))
    return s, [profil, schiene], b, h


def main():
    roh, nachbarn, b, h = lehre()
    # Druck mit Öffnung nach oben: Steg-Oberseite (+Z in Einbaulage) liegt auf dem Bett
    form, bericht = fc_dok.verrunden(roh, nachbarn, V(0, 0, 1))
    druck = form.copy()
    druck.rotate(V(0, 0, 0), V(0, 1, 0), 180)
    druck.translate(V(0, 0, -druck.BoundBox.ZMin))
    form.exportStep(os.path.join(OUT, "schienenlehre.step"))
    Mesh.Mesh(druck.tessellate(0.05)).write(os.path.join(OUT, "schienenlehre.stl"))
    kontakt = [n for n in nachbarn if form.common(n).Volume > 1e-3]
    z = [
        "Montagelehre Linearschiene",
        "Profil %.2f breit (Öffnung %.2f, %.0f tief), Schiene %.2f × %.2f (Nut %.2f × %.2f), Spiel %.2f"
        % (profil_b, profil_b + spiel, wand_h, schiene_b, schiene_h, schiene_b + spiel, schiene_h, spiel),
        "Lehre %.2f breit × %.1f hoch × %.0f tief, Wände %.0f, Steg %.0f, Einführfase %.1f"
        % (b, h, tiefe, wand_b, steg_h, fase_ein),
        "Radien R2: %d von %d, Fasen 1: %d von %d"
        % (bericht["radius"][0], bericht["radius"][1], bericht["fase"][0], bericht["fase"][1]),
        "Druck: Öffnung oben, Höhe %.1f, Auflage %.0f × %.0f mm, Volumen %.1f cm³"
        % (druck.BoundBox.ZLength, druck.BoundBox.XLength, druck.BoundBox.YLength, druck.Volume / 1000),
        "gültig: %s, Kollisionen mit Profil/Schiene: %d %s" % (form.isValid(), len(kontakt),
                                                             [round(form.common(n).Volume, 4) for n in nachbarn]),
    ]
    with open(os.path.join(OUT, "pruefung.txt"), "w") as f:
        f.write("\n".join(z) + "\n")
    print("\n".join(z))


main()
