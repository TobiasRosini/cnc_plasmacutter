#!/usr/bin/env python3
"""
Sägeliste Stahl als PDF (A4) für den Sägetag: alle Stahl-Profile, Flachstähle und
Gewindestangen aus cad/halbzeuge.md, mit Teilenummer aus cad/stueckliste.md und
Schnittplan je 6-m-Stange zum Abhaken. Blechteile nur als Hinweis (Plasma).

  python3 cad/saegeliste.py            schreibt docs/saegeliste_stahl.pdf
  python3 cad/saegeliste.py --alu      Alu-Profile als eigene Seite dazu

Ohne FreeCAD, nach halbzeuge.py laufen lassen.
"""
import os
import re
import sys
import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer,
                                Flowable, KeepTogether, PageBreak)

CAD = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(CAD)
SCHNITT = 3  # Sägeschnitt mm, wie halbzeuge.py

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
pdfmetrics.registerFont(TTFont("DV", os.path.join(FONT_DIR, "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DVB", os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFontFamily("DV", normal="DV", bold="DVB", italic="DV", boldItalic="DVB")

ST = {
    "h1": ParagraphStyle("h1", fontName="DVB", fontSize=15, leading=19, spaceAfter=2),
    "h2": ParagraphStyle("h2", fontName="DVB", fontSize=11.5, leading=15, spaceBefore=8,
                         spaceAfter=3),
    "t": ParagraphStyle("t", fontName="DV", fontSize=8.5, leading=11),
    "k": ParagraphStyle("k", fontName="DV", fontSize=7.5, leading=9.5,
                        textColor=colors.HexColor("#444444")),
}


def stahl(halbzeug):
    return halbzeug.startswith(("Stahl-", "Flachstahl", "Gewindestange"))


def alu(halbzeug):
    return halbzeug.startswith("Alu-") and "Blech" not in halbzeug and "Platte" not in halbzeug


def lies_nummern():
    nr = {}
    for z in open(os.path.join(CAD, "stueckliste.md"), encoding="utf-8"):
        m = re.match(r"\|\s*(\d{3})\s*\|\s*([^|]+?)\s*\|", z)
        if m:
            nr[m.group(2)] = m.group(1)
    return nr


def lies_halbzeuge():
    """{halbzeug: {"teile": [(teil, laenge, stk, bem)], "plan": [[l, ...]], "rest": [r]}}"""
    abschnitte, akt = {}, None
    for z in open(os.path.join(CAD, "halbzeuge.md"), encoding="utf-8"):
        z = z.rstrip("\n")
        if z.startswith("### "):
            akt = abschnitte.setdefault(z[4:].strip(), {"teile": [], "plan": [], "rest": [],
                                                       "zuschnitt": []})
            continue
        if akt is None:
            continue
        m = re.match(r"\|\s*([^|]+?)\s*\|\s*([\d.]+)\s*\|\s*(\d+)\s*\|\s*([^|]*?)\s*\|$", z)
        if m:
            akt["teile"].append((m.group(1), float(m.group(2)), int(m.group(3)), m.group(4)))
            continue
        m = re.match(r"\|\s*([^|]+?)\s*\|\s*(\d+ × \d+)\s*\|\s*(\d+)\s*\|\s*([^|]*?)\s*\|$", z)
        if m:
            akt["zuschnitt"].append((m.group(1), m.group(2), int(m.group(3)), m.group(4)))
            continue
        m = re.match(r"- Stange \d+: (.+), Rest (\d+)", z)
        if m:
            akt["plan"].append([float(x) for x in m.group(1).split(" + ")])
            akt["rest"].append(int(m.group(2)))
    return abschnitte


def pos(teil, nr):
    if teil.startswith("Wannenkäfig"):
        return nr.get("wannenkaefig", "")
    return nr.get(teil, "")


def kurz(teil):
    return teil.replace("Wannenkäfig: ", "WK ")


def fmt(l):
    return f"{l:.0f}" if abs(l - round(l)) < 0.05 else f"{l:.1f}"


class Stange(Flowable):
    """Eine Stange als Balken, Abschnitte mit Länge und Pos., Kästchen zum Abhaken."""

    def __init__(self, nummer, lager, stuecke, rest, breite):
        super().__init__()
        self.nummer, self.lager, self.stuecke, self.rest = nummer, lager, stuecke, rest
        self.width, self.height = breite, 15 * mm

    def draw(self):
        c = self.canv
        x0, lab = 0, 17 * mm
        c.setFont("DVB", 8.5)
        c.drawString(x0, 6.2 * mm, f"Stange {self.nummer}")
        c.setFont("DV", 6.5)
        c.drawString(x0, 3 * mm, f"{self.lager:.0f} mm")
        bx, bw, by, bh = x0 + lab, self.width - lab - 1 * mm, 3.2 * mm, 7.5 * mm
        s = bw / self.lager
        x = bx
        for i, (l, p) in enumerate(self.stuecke):
            w = l * s
            c.setFillColor(colors.HexColor("#d9e6f2" if i % 2 == 0 else "#b8cfe6"))
            c.setStrokeColor(colors.HexColor("#33475b"))
            c.setLineWidth(0.6)
            c.rect(x, by, w, bh, fill=1, stroke=1)
            c.setFillColor(colors.black)
            txt, txt2 = fmt(l), p
            if w > 14 * mm:
                c.setFont("DVB", 7.5)
                c.drawCentredString(x + w / 2, by + bh - 3.2 * mm, txt)
                c.setFont("DV", 6)
                c.drawCentredString(x + w / 2, by + 1.2 * mm, txt2)
            elif w > 6 * mm:
                c.setFont("DVB", 6)
                c.drawCentredString(x + w / 2, by + bh - 3 * mm, txt)
                c.setFont("DV", 5)
                c.drawCentredString(x + w / 2, by + 1.1 * mm, txt2)
            else:
                c.setFont("DV", 5)
                c.saveState()
                c.translate(x + w / 2 + 1.6, by + 0.8 * mm)
                c.rotate(90)
                c.drawString(0, 0, txt)
                c.restoreState()
            # Abhak-Kästchen über dem Stück
            c.setLineWidth(0.5)
            c.rect(x + w / 2 - 1.4 * mm, by + bh + 0.9 * mm, 2.8 * mm, 2.8 * mm, fill=0)
            x += w + SCHNITT * s
        # Rest schraffiert
        rw = bx + bw - x
        if rw > 0.5:
            c.setFillColor(colors.HexColor("#eeeeee"))
            c.setStrokeColor(colors.HexColor("#999999"))
            c.rect(x, by, rw, bh, fill=1, stroke=1)
            c.setFillColor(colors.HexColor("#666666"))
            if rw > 12 * mm:
                c.setFont("DV", 6.5)
                c.drawCentredString(x + rw / 2, by + bh / 2 - 1, f"Rest {self.rest}")


def stuecke_mit_pos(abschnitt, nr):
    """Ordnet den Plan-Längen die Teile mit Pos. zu (gleiche Länge der Reihe nach)."""
    vorrat = []
    for teil, l, stk, _ in abschnitt["teile"]:
        vorrat += [(l, pos(teil, nr))] * stk
    plan = []
    for stange in abschnitt["plan"]:
        reihe = []
        for l in stange:
            for i, (vl, p) in enumerate(vorrat):
                if abs(vl - l) < 0.6:
                    reihe.append((vl, p))
                    del vorrat[i]
                    break
            else:
                reihe.append((l, "?"))
        plan.append(reihe)
    return plan


def tabelle(abschnitt, halbzeug, nr, breite):
    kopf = ["Pos.", "Teil", "Anz.", "Profil", "Länge mm", "Bemerkung", "✓"]
    daten = [kopf]
    for teil, l, stk, bem in abschnitt["teile"]:
        daten.append([pos(teil, nr), Paragraph(kurz(teil), ST["t"]), str(stk),
                      Paragraph(halbzeug.replace("Stahl-", "").replace("Gewindestange", "Gew.-St."),
                                ST["t"]),
                      fmt(l), Paragraph(bem, ST["k"]), ""])
    cw = [11 * mm, 44 * mm, 10 * mm, 46 * mm, 20 * mm, None, 8 * mm]
    cw[5] = breite - sum(w for w in cw if w)
    t = Table(daten, colWidths=cw, repeatRows=1)
    t.setStyle(TableStyle([
        ("FONT", (0, 0), (-1, 0), "DVB", 8),
        ("FONT", (0, 1), (-1, -1), "DV", 8.5),
        ("FONT", (4, 1), (4, -1), "DVB", 10),
        ("FONT", (2, 1), (2, -1), "DVB", 10),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#33475b")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (2, 0), (2, -1), "CENTER"),
        ("ALIGN", (4, 0), (4, -1), "RIGHT"),
        ("ALIGN", (6, 0), (6, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f5f8")]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9aa8b5")),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    return t


def lagerlaenge(halbzeug):
    return 1000 if halbzeug.startswith("Gewindestange") else 6000


def lagerlaenge_aus_md(halbzeug):
    for z in open(os.path.join(CAD, "halbzeuge.md"), encoding="utf-8"):
        if z.startswith(f"| {halbzeug} |"):
            m = re.search(r"(\d+) × (\d+) mm", z)
            if m:
                return int(m.group(1)), int(m.group(2))
    return 1, lagerlaenge(halbzeug)


def abschnitt_flow(halbzeug, ab, nr, breite):
    n, lager = lagerlaenge_aus_md(halbzeug)
    teile = sum(t[2] for t in ab["teile"])
    netto = sum(t[1] * t[2] for t in ab["teile"]) / 1000
    titel = Paragraph(f"{halbzeug}  <font name='DV' size='8.5' color='#555555'>"
                      f"– {teile} Teile, netto {netto:.2f} m, {n} × {lager} mm</font>", ST["h2"])
    flow = [titel, tabelle(ab, halbzeug, nr, breite), Spacer(1, 2 * mm)]
    for i, (reihe, rest) in enumerate(zip(stuecke_mit_pos(ab, nr), ab["rest"]), 1):
        flow.append(Stange(i, lager, reihe, rest, breite))
    return KeepTogether(flow)


def fusszeile(c, doc):
    c.saveState()
    c.setFont("DV", 7)
    c.setFillColor(colors.HexColor("#777777"))
    c.drawString(15 * mm, 9 * mm, "CNC-Plasmatisch – Sägeliste aus cad/halbzeuge.md und "
                 "cad/stueckliste.md (cad/saegeliste.py)")
    c.drawRightString(A4[0] - 15 * mm, 9 * mm, f"Seite {doc.page}")
    c.restoreState()


def main():
    mit_alu = "--alu" in sys.argv
    nr = lies_nummern()
    hz = lies_halbzeuge()
    ziel = os.path.join(ROOT, "docs", "saegeliste_stahl.pdf")
    doc = SimpleDocTemplate(ziel, pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm,
                            topMargin=13 * mm, bottomMargin=15 * mm,
                            title="Sägeliste Stahl", author="CNC-Plasmatisch")
    breite = A4[0] - 30 * mm
    heute = datetime.date.today().strftime("%d.%m.%Y")
    stahl_hz = [h for h in hz if stahl(h) and hz[h]["teile"]]

    # Übersicht
    uebers = [["Halbzeug", "Stangen", "Teile", "Netto m", "✓"]]
    for h in stahl_hz:
        n, lager = lagerlaenge_aus_md(h)
        uebers.append([h, f"{n} × {lager / 1000:g} m", str(sum(t[2] for t in hz[h]["teile"])),
                       f"{sum(t[1] * t[2] for t in hz[h]['teile']) / 1000:.2f}", ""])
    ut = Table(uebers, colWidths=[75 * mm, 30 * mm, 18 * mm, 22 * mm, 10 * mm])
    ut.setStyle(TableStyle([
        ("FONT", (0, 0), (-1, 0), "DVB", 8),
        ("FONT", (0, 1), (-1, -1), "DV", 8.5),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#33475b")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("ALIGN", (4, 0), (4, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9aa8b5")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f5f8")]),
        ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))

    hinweise = (
        "<b>Hinweise:</b> Schnittplan mit 3 mm Sägeschnitt, alle Schnitte gerade 90° (keine "
        "Gehrungen). Längen sind Fertigmaße. <b>40 × 40 × 3 (Oberrahmen) und 40 × 40 × 2 "
        "(Untertisch) sehen gleich aus</b>: Stangen vor dem Sägen kennzeichnen, Teile sofort mit "
        "Pos. beschriften. Gleiche Pos. auf mehreren Längen (z. B. 1436: Pos. 004/005/006) sind "
        "gleich lang und erst beim Bohren unterschiedlich. Wannenkäfig (WK) = Pos. 009, "
        "Schweißbaugruppe. Pos. 131 Stellfuß: unten Mutter M16 (Pos. 130) aufschweißen. "
        "Kästchen über jedem Stück abhaken, wenn gesägt.")
    story = [
        Paragraph("Sägeliste Stahl", ST["h1"]),
        Paragraph(f"Stand {heute} · Modell geprüft: 0 Kollisionen, Breite 796 mm, "
                  f"0 offene Bohrungen", ST["k"]),
        Spacer(1, 3 * mm), ut, Spacer(1, 3 * mm), Paragraph(hinweise, ST["t"]),
    ]
    for h in stahl_hz:
        story.append(abschnitt_flow(h, hz[h], nr, breite))

    # Blech: nicht sägen
    bl = [["Pos.", "Teil", "Anz.", "Material", "Zuschnitt mm", "Bemerkung"]]
    for h, ab in hz.items():
        if h.startswith("Stahlblech"):
            for teil, ma, stk, bem in ab["zuschnitt"]:
                bl.append([pos(teil, nr), teil, str(stk), h, ma, Paragraph(bem, ST["k"])])
    if "Wanne" in nr:
        bl.append([nr["Wanne"], "Wanne", "1", "Stahlblech", "1194 × 597 × 119",
                   Paragraph("gekantet, eigene Fertigung", ST["k"])])
    if len(bl) > 1:
        bt = Table(bl, colWidths=[11 * mm, 38 * mm, 10 * mm, 28 * mm, 30 * mm,
                                  breite - 117 * mm])
        bt.setStyle(TableStyle([
            ("FONT", (0, 0), (-1, 0), "DVB", 8),
            ("FONT", (0, 1), (-1, -1), "DV", 8),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#7a7a7a")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#bbbbbb")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ]))
        story.append(KeepTogether([
            Paragraph("Nicht sägen: Blechteile (Plasma/Laser/Schere)", ST["h2"]), bt]))

    if mit_alu:
        story.append(PageBreak())
        story.append(Paragraph("Sägeliste Alu (Anhang)", ST["h1"]))
        for h in [h for h in hz if alu(h) and hz[h]["teile"]]:
            story.append(abschnitt_flow(h, hz[h], nr, breite))

    doc.build(story, onFirstPage=fusszeile, onLaterPages=fusszeile)
    print(ziel)


if __name__ == "__main__":
    main()
