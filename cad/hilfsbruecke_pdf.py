#!/usr/bin/env python3
"""
Bohrskizze Hilfsbrücke (Parallel-Lehre für die Y-Schienen beim Schweißen des Oberrahmens):
Alu-Winkel 40 × 40 × 2, waagerechter Schenkel liegt auf je einem Wagen HGH15CA beider
Y-Schienen, senkrechter Schenkel nach oben. Maße aus dem CAD:
  Schienenabstand Mitte-Mitte 680 (cad/grundrahmen/pruefung.txt),
  Wagen HGH15CA 34 × 61,4, 4× M4 × 5 im Lochbild 26 × 26 (cad/kaufteile.py).

  python3 cad/hilfsbruecke_pdf.py          schreibt docs/hilfsbruecke_y.pdf (ohne FreeCAD)
"""
import os

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
pdfmetrics.registerFont(TTFont("DV", os.path.join(FONT_DIR, "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DVB", os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")))

# ---------------------------------------------------------------- Maße
schienen_abstand = 680.0     # Mitte-Mitte
lochbild = 26.0              # Wagen HGH15CA, quer und längs
laenge = 740.0               # Winkel
schenkel, wand = 40.0, 2.0
loch = 4.5                   # Durchgang M4
reihe = (8.0, 34.0)          # Lochreihen ab Außenkante senkrechter Schenkel (Wagenmitte bei 21)

mitte = laenge / 2
wagen = (mitte - schienen_abstand / 2, mitte + schienen_abstand / 2)
x_loch = [w + s * lochbild / 2 for w in wagen for s in (-1, 1)]


def main():
    pfad = os.path.join(ROOT, "docs", "hilfsbruecke_y.pdf")
    c = canvas.Canvas(pfad, pagesize=landscape(A4))
    c.setTitle("Hilfsbrücke Y-Schienen")
    W, H = landscape(A4)

    c.setFont("DVB", 14)
    c.drawString(15 * mm, H - 15 * mm, "Hilfsbrücke Y-Schienen (Parallel-Lehre Oberrahmen)")
    c.setFont("DV", 9)
    c.drawString(15 * mm, H - 21 * mm,
                 "Alu-Winkel 40 × 40 × 2, Länge %.0f mm, 8 Bohrungen Ø%.1f durch (waagerechter Schenkel). "
                 "Maße in mm, Koordinaten vom linken Ende." % (laenge, loch))

    # ------------------------------------------------ Draufsicht, gebrochen
    k = 1.2                        # Maßstab der Zeichnung
    seg = 70.0                     # gezeigte Länge je Ende
    x0, y0 = 22 * mm, 92 * mm     # links unten des linken Stücks (freie Kante unten)
    gap = 14 * mm
    xr0 = x0 + seg * k * mm + gap  # rechtes Stück beginnt bei laenge - seg

    def px(x):                      # Winkel-x -> Seite
        return x0 + x * k * mm if x <= seg else xr0 + (x - (laenge - seg)) * k * mm

    def py(y):                      # y ab Außenkante senkrechter Schenkel (oben) nach unten
        return y0 + (schenkel - y) * k * mm

    c.setLineWidth(0.6)
    for a, b in ((0, seg), (laenge - seg, laenge)):
        c.line(px(a), py(0), px(b), py(0))
        c.line(px(a), py(schenkel), px(b), py(schenkel))
        c.setDash(2, 1.5)
        c.line(px(a), py(wand), px(b), py(wand))          # Innenkante senkr. Schenkel (verdeckt sichtbar)
        c.setDash()
    c.line(px(0), py(0), px(0), py(schenkel))
    c.line(px(laenge), py(0), px(laenge), py(schenkel))
    # Bruchlinien
    for xb in (px(seg), px(laenge - seg)):
        c.setLineWidth(0.4)
        p = c.beginPath()
        p.moveTo(xb, py(0) + 2 * mm)
        n = 6
        for i in range(1, n + 1):
            yy = py(0) + 2 * mm - i * (schenkel * k * mm + 4 * mm) / n
            p.lineTo(xb + (1.2 * mm if i % 2 else -1.2 * mm), yy)
        c.drawPath(p)
    c.setFont("DV", 8)
    c.drawCentredString((px(seg) + px(laenge - seg)) / 2, py(schenkel / 2) - 1 * mm, "…")

    # Wagen (Strichpunkt) und Bohrungen
    c.setLineWidth(0.3)
    for w in wagen:
        c.setDash([6, 2, 1, 2])
        c.line(px(w), py(-6), px(w), py(schenkel + 6))       # Schienen-/Wagenmitte
        c.setDash(3, 2)
        c.rect(px(w - 17), py(21 + 30.7), 34 * k * mm, 61.4 * k * mm)  # Wagen 34 × 61,4
        c.setDash()
    c.setLineWidth(0.6)
    for x in x_loch:
        for y in reihe:
            c.circle(px(x), py(y), loch / 2 * k * mm)
            c.setLineWidth(0.2)
            c.line(px(x) - 3.5 * mm, py(y), px(x) + 3.5 * mm, py(y))
            c.line(px(x), py(y) - 3.5 * mm, px(x), py(y) + 3.5 * mm)
            c.setLineWidth(0.6)

    # Maße oben: Koordinaten vom linken Ende
    c.setLineWidth(0.3)
    c.setFont("DV", 8)

    def mass_h(xa, xb, yy, text):
        c.line(xa, yy, xb, yy)
        for xx in (xa, xb):
            c.line(xx, yy - 1.2 * mm, xx, yy + 1.2 * mm)
        c.drawCentredString((xa + xb) / 2, yy + 1.2 * mm, text)

    def mass_v(ya, yb, xx, text):
        c.line(xx, ya, xx, yb)
        for yy in (ya, yb):
            c.line(xx - 1.2 * mm, yy, xx + 1.2 * mm, yy)
        c.saveState()
        c.translate(xx + 3 * mm, (ya + yb) / 2)
        c.rotate(90)
        c.drawCentredString(0, 0, text)
        c.restoreState()

    oben = py(-6) + 4 * mm
    for i, x in enumerate(x_loch):
        yy = oben + (i % 2) * 6 * mm + 6 * mm
        c.setDash(1, 1)
        c.line(px(x), py(0) + 3 * mm, px(x), yy)
        c.setDash()
        c.line(px(0), py(0) + 3 * mm, px(0), oben + 20 * mm)
    for i, x in enumerate(x_loch):
        yy = oben + (i % 2) * 6 * mm + 6 * mm
        if x < mitte:
            mass_h(px(0), px(x), yy, "%.0f" % x)
        else:
            c.line(px(x), yy - 1.2 * mm, px(x), yy + 1.2 * mm)
            c.drawCentredString(px(x), yy + 1.5 * mm, "%.0f" % x)
    c.drawString(px(0), oben + 21 * mm, "Koordinaten ab linkem Ende (0)")

    # Maß unten: Wagen 680, Gesamtlänge 740
    unten = py(schenkel) - 12 * mm
    c.setDash(1, 1)
    for x in (wagen[0], wagen[1]):
        c.line(px(x), py(schenkel) - 2 * mm, px(x), unten - 1 * mm)
    c.line(px(laenge), py(schenkel) - 2 * mm, px(laenge), unten - 9 * mm)
    c.line(px(0), py(schenkel) - 2 * mm, px(0), unten - 9 * mm)
    c.setDash()
    mass_h(px(wagen[0]), px(wagen[1]), unten, "%.0f Schienenabstand Mitte-Mitte (Wagenmitte bei %.0f / %.0f)"
           % (schienen_abstand, wagen[0], wagen[1]))
    mass_h(px(0), px(laenge), unten - 8 * mm, "%.0f Gesamtlänge" % laenge)
    # Lochabstand 26 am linken Wagen
    mass_h(px(x_loch[0]), px(x_loch[1]), py(reihe[1]) - 5 * mm, "26")
    mass_v(py(reihe[1]), py(reihe[0]), px(x_loch[1]) + 5 * mm, "26")

    # Maße rechts: Lochreihen ab Außenkante senkrechter Schenkel
    xr = px(laenge) + 6 * mm

    for y in (0,) + reihe + (schenkel,):
        c.setDash(1, 1)
        c.line(px(laenge) + 1 * mm, py(y), xr + 22 * mm, py(y))
        c.setDash()
    mass_v(py(0), py(reihe[0]), xr, "%.0f" % reihe[0])
    mass_v(py(0), py(reihe[1]), xr + 8 * mm, "%.0f" % reihe[1])
    mass_v(py(0), py(schenkel), xr + 16 * mm, "%.0f" % schenkel)
    c.setFont("DV", 7)
    c.drawString(xr - 6 * mm, py(0) + 4 * mm, "Außenkante senkr. Schenkel")

    # ------------------------------------------------ Querschnitt
    qk = 1.0
    qx, qy = 30 * mm, 14 * mm
    c.setFont("DVB", 9)
    c.drawString(qx - 8 * mm, qy + 52 * qk * mm + 2 * mm, "Schnitt durch Wagen (Ansicht von links)")
    c.setLineWidth(0.6)
    pts = [(0, 0), (40, 0), (40, 2), (2, 2), (2, 40), (0, 40)]
    # waagerechter Schenkel liegt auf dem Wagen, x = Lage quer zum Winkel (0 = Außenkante senkr. Schenkel)
    p = c.beginPath()
    p.moveTo(qx + pts[0][0] * qk * mm, qy + 10 * qk * mm + pts[0][1] * qk * mm)
    for a, b in pts[1:]:
        p.lineTo(qx + a * qk * mm, qy + 10 * qk * mm + b * qk * mm)
    p.close()
    c.setFillGray(0.85)
    c.drawPath(p, fill=1)
    c.setFillGray(0)
    # Wagen darunter (Ausschnitt), Mitte bei 21
    c.setDash(3, 2)
    c.setLineWidth(0.3)
    c.line(qx + (21 - 30.7) * qk * mm, qy + 10 * qk * mm, qx + (21 + 30.7) * qk * mm, qy + 10 * qk * mm)
    c.drawString(qx + (21 + 31) * qk * mm, qy + 6 * qk * mm, "Wagen HGH15CA")
    c.setDash()
    # Schrauben
    for y in reihe:
        xs = qx + y * qk * mm
        c.setLineWidth(0.3)
        c.rect(xs - 3.5 * qk * mm, qy + 13.6 * qk * mm, 7 * qk * mm, 4 * qk * mm)      # Kopf Ø7 × 4
        c.rect(xs - 4.5 * qk * mm, qy + 12 * qk * mm, 9 * qk * mm, 1.6 * qk * mm)      # 2 Scheiben
        c.setDash(1.5, 1)
        c.rect(xs - 2 * qk * mm, qy + 4 * qk * mm, 4 * qk * mm, 8 * qk * mm)           # Schaft im Gewinde
        c.setDash()
    c.setFont("DV", 8)
    mass_h(qx, qx + reihe[0] * qk * mm, qy - 2 * mm, "8")
    mass_h(qx, qx + reihe[1] * qk * mm, qy - 9 * mm, "34")

    # ------------------------------------------------ Hinweise
    tx, ty = 118 * mm, 66 * mm
    c.setFont("DVB", 10)
    c.drawString(tx, ty, "Werkstatt")
    c.setFont("DV", 8.5)
    zeilen = [
        "Material: Alu-Winkel 40 × 40 × 2, auf %.0f mm ablängen, Enden rechtwinklig." % laenge,
        "8 × Ø%.1f durch im waagerechten Schenkel; alle Längsmaße vom selben Ende anreißen" % loch,
        "(Koordinatenmaß, kein Kettenmaß), sonst addieren sich die Fehler auf die 680.",
        "Lochreihen 8 und 34 ab Außenkante des senkrechten Schenkels (= Wagenmitte bei 21),",
        "damit Kopf und Scheibe nicht in der Innenrundung des Winkels aufsitzen.",
        "Schrauben: 8 × ISO 4762 M4 × 8 mit je 2 Scheiben M4 (Gewinde im Wagen nur 5 tief:",
        "M4 × 8 ohne Scheiben stößt auf). Senkrechter Schenkel nach oben.",
        "Wagen 4 Löcher im Quadrat 26 × 26: Lage quer/längs ist egal.",
        "",
        "Gebrauch: Brücke auf je einen Wagen beider Schienen schrauben; Schienen sind dann",
        "auf %.0f Mitte-Mitte fixiert. Die Ø%.1f-Löcher lassen ±0,25 Spiel: Abstand über die"
        % (schienen_abstand, loch),
        "Wagen außen messen (680 + 34 = 714 über die Wagenaußenkanten), dann festziehen.",
        "Brücke vor dem Heften entlang der Schienen schieben: läuft sie überall leicht,",
        "sind die Schienen parallel. Nicht in Nahtnähe abstellen (Alu, Spritzer).",
    ]
    for i, z in enumerate(zeilen):
        c.drawString(tx, ty - (i + 1) * 4.1 * mm, z)

    c.setFont("DV", 6.5)
    c.drawRightString(W - 10 * mm, H - 10 * mm, "erzeugt mit cad/hilfsbruecke_pdf.py, Maße aus cad/grundrahmen und cad/kaufteile.py")
    c.showPage()
    c.save()
    print(pfad)
    print("Bohrungen x:", ", ".join("%.0f" % x for x in x_loch), "| y:", reihe)


main()
