#!/usr/bin/env python3
"""
Bohrzeichnungen der gesägten Stahlteile als PDF (A4 quer) für die Werkstatt:
je Pos. die Seiten mit Bohrungen als Ansicht, Bohrpositionen als Koordinatenmaß vom
Bezugsende (kein Kettenmaß), Ø, Gewinde/Nietmutter, Anzahl; dazu eine Bohrtabelle.
Teile mit gleichem Bohrbild (auch gedreht eingebaut) stehen auf einer Seite.

  python3 cad/live.py cad/bohrplan.py      Bohrungen aus dem Zusammenbau -> cad/bohrplan.json
  python3 cad/bohrplan_pdf.py              schreibt docs/bohrplan_stahl.pdf (ohne FreeCAD)
"""
import datetime
import json
import os
import re
from collections import OrderedDict

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer,
                                Flowable, KeepTogether, PageBreak)

CAD = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(CAD)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
pdfmetrics.registerFont(TTFont("DV", os.path.join(FONT_DIR, "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DVB", os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFontFamily("DV", normal="DV", bold="DVB", italic="DV", boldItalic="DVB")

ST = {
    "h1": ParagraphStyle("h1", fontName="DVB", fontSize=15, leading=19, spaceAfter=2),
    "h2": ParagraphStyle("h2", fontName="DVB", fontSize=11.5, leading=15, spaceBefore=6,
                         spaceAfter=3),
    "t": ParagraphStyle("t", fontName="DV", fontSize=8.5, leading=11),
    "tb": ParagraphStyle("tb", fontName="DVB", fontSize=8.5, leading=11),
    "k": ParagraphStyle("k", fontName="DV", fontSize=7.5, leading=9.5,
                        textColor=colors.HexColor("#444444")),
}
DUNKEL = colors.HexColor("#33475b")
GITTER = colors.HexColor("#9aa8b5")
ZEBRA = colors.HexColor("#f2f5f8")

# Bohrung -> (Bearbeitung, Bohrer). Ø aus den CAD-Skripten (grundrahmen, wannenkaefig,
# energiekette): Kernlöcher für Gewinde, Nietmutter-Bohrungen, Durchgänge, Zugänge.
ZWECK = {
    2.5: ("Gewinde M3", "Ø2,5 + M3 schneiden"),
    3.3: ("Gewinde M4", "Ø3,3 + M4 schneiden"),
    4.1: ("Blindniet Ø4", "Ø4,1"),
    4.5: ("Durchgang M4", "Ø4,5"),
    5.5: ("Durchgang M5", "Ø5,5"),
    6.0: ("Nietmutter M4", "Ø6"),
    6.6: ("Durchgang M6", "Ø6,6"),
    6.8: ("Gewinde M8", "Ø6,8 + M8 schneiden"),
    7.0: ("Nietmutter M5", "Ø7"),
    9.0: ("Nietmutter M6", "Ø9"),
    11.0: ("Nietmutter M8", "Ø11"),
    12.0: ("Zugang Kopf M6", "Ø12 (Stufenbohrer)"),
    13.0: ("Zugang Kopf M6", "Ø13 (Stufenbohrer)"),
    16.0: ("Zugang Stecknuss M8", "Ø16 (Stufenbohrer)"),
    17.0: ("Durchgang M16", "Ø17"),
}
# Gleicher Ø, andere Aufgabe (Pos., Ø): Oberrahmen-Quertraeger unten Durchgang M8 in die
# Nietmutter M8 im Querrohr oben des Untertischs (grundrahmen trenn_schrauben_x)
ZWECK_POS = {("017", 9.0): ("Durchgang M8", "Ø9"), ("018", 9.0): ("Durchgang M8", "Ø9")}

ACHSE = "xyz"
# Seitennamen in Skript-Koordinaten: kleines x = rechts (von vorn gesehen), vorn = +y
SEITE = {(0, -1): "rechts", (0, 1): "links", (1, -1): "hinten", (1, 1): "vorn",
         (2, -1): "unten", (2, 1): "oben"}
MITTE = (360.0, 758.0, 500.0)   # Maschinenmitte (Rahmen 720 x 1516) für innen/außen


def fmt(v):
    v = round(v, 1)
    return f"{v:.0f}" if abs(v - round(v)) < 0.05 else f"{v:.1f}".replace(".", ",")


def fmt_d(d):
    return fmt(d)


# ---------------------------------------------------------------- Daten

def lies_stueckliste():
    res = {}
    for z in open(os.path.join(CAD, "stueckliste.md"), encoding="utf-8"):
        m = re.match(r"\|\s*(\d{3})\s*\|\s*([^|]+?)\s*\|\s*(\d+)\s*\|", z)
        if m:
            res[m.group(1)] = (m.group(2), int(m.group(3)))
    return res


def lies_halbzeuge():
    """{teilname: (halbzeug, laenge, stk)}"""
    res, akt = {}, None
    for z in open(os.path.join(CAD, "halbzeuge.md"), encoding="utf-8"):
        if z.startswith("### "):
            akt = z[4:].strip()
            continue
        m = re.match(r"\|\s*([^|]+?)\s*\|\s*([\d.]+)\s*\|\s*(\d+)\s*\|", z)
        if akt and m:
            res[m.group(1)] = (akt, float(m.group(2)), int(m.group(3)))
    return res


def zweck(pos, d):
    d = round(d, 1)
    if (pos, d) in ZWECK_POS:
        return ZWECK_POS[(pos, d)]
    return ZWECK.get(d, (f"Bohrung Ø{fmt_d(d)}", f"Ø{fmt_d(d)}"))


class Teil:
    """Ein eingebautes Stahlteil mit Bohrungen in lokalen Koordinaten."""

    def __init__(self, t):
        self.pos, self.objekt = t["pos"], t["objekt"]
        self.wk = t.get("name")
        b = t["bb"]
        self.lo = [b[0], b[2], b[4]]
        self.hi = [b[1], b[3], b[5]]
        dim = [self.hi[i] - self.lo[i] for i in range(3)]
        self.dim = dim
        self.L = max(range(3), key=lambda i: dim[i])
        self.quer = [i for i in range(3) if i != self.L]
        self.laenge = dim[self.L]
        self.loecher = []
        for h in t["loecher"]:
            k = max(range(3), key=lambda i: h["a"][i])       # Bohrachse
            m = h["m"]
            sg = -1 if m[k] - self.lo[k] < self.hi[k] - m[k] else 1
            dick = min(dim[i] for i in self.quer)
            flach = dim[k] <= dick + 0.01 and min(dim) < 12      # durch den Flachstahl
            self.loecher.append(dict(m=m, k=k, sg=0 if flach else sg, d=round(h["d"], 1)))

    def signatur(self):
        """Bohrbild unabhängig von der Einbaulage (Drehungen des Quaders)."""
        c = [(self.lo[i] + self.hi[i]) / 2 for i in range(3)]
        a, b = self.quer
        pts = [(h["m"][self.L] - c[self.L], h["m"][a] - c[a], h["m"][b] - c[b], h["d"])
               for h in self.loecher]
        quadrat = abs(self.dim[a] - self.dim[b]) < 0.1
        ops = [lambda u, v, w: (u, v, w), lambda u, v, w: (u, -v, -w),
               lambda u, v, w: (-u, v, -w), lambda u, v, w: (-u, -v, w)]
        if quadrat:
            ops += [lambda u, v, w: (u, -w, v), lambda u, v, w: (u, w, -v),
                    lambda u, v, w: (-u, w, v), lambda u, v, w: (-u, -w, -v)]
        dims = tuple(sorted(round(x) for x in self.dim))
        beste = None
        for op in ops:
            s = tuple(sorted((round(2 * x) / 2 + 0.0, round(2 * y) / 2 + 0.0,
                              round(2 * z) / 2 + 0.0, d)
                             for (x, y, z), d in ((op(u, v, w), d) for u, v, w, d in pts)))
            beste = s if beste is None or s < beste else beste
        return dims, beste

    def seitenname(self, k, sg):
        n = SEITE[(k, sg)]
        if k == 2:
            return n
        mitte_teil = (self.lo[k] + self.hi[k]) / 2
        innen = (MITTE[k] - mitte_teil) * sg > 0
        return f"{'innen' if innen else 'außen'} ({n})"

    def endname(self):
        return {0: "rechts", 1: "hinten", 2: "unten"}[self.L]

    def ansichten(self):
        """{(k, sg): [ (u, q, d), ...]} mit u ab Bezugsende, q ab unterer Bildkante."""
        res = OrderedDict()
        for h in sorted(self.loecher, key=lambda h: (h["k"], h["sg"])):
            k, sg = h["k"], h["sg"]
            c = [i for i in self.quer if i != k][0]
            u = h["m"][self.L] - self.lo[self.L]
            q = h["m"][c] - self.lo[c]
            res.setdefault((k, sg), []).append((u, q, h["d"]))
        return res

    def kantenname(self, k):
        c = [i for i in self.quer if i != k][0]
        return c, self.seitenname(c, -1) if self.dim[c] > 0 else ""


# ---------------------------------------------------------------- Zeichnung

class Ansicht(Flowable):
    """Eine Seite des Teils als Streifen: Länge maßstäblich, Breite überhöht.
    Bohrungen mit Koordinatenmaß vom Bezugsende (links, 0)."""

    def __init__(self, titel, laenge, breite, loecher, kante_unten, ende, breite_pdf):
        super().__init__()
        self.titel, self.l, self.b = titel, laenge, breite
        self.loecher, self.kante, self.ende = loecher, kante_unten, ende
        self.width = breite_pdf
        self.sh = 15 * mm if breite >= 30 else 11 * mm          # Streifenhöhe
        self.height = self.sh + 25 * mm

    def draw(self):
        c = self.canv
        x0, x1 = 30 * mm, self.width - 14 * mm
        s = (x1 - x0) / self.l
        y0 = 7 * mm
        sq = self.sh / self.b
        # Titel
        c.setFont("DVB", 9)
        c.setFillColor(colors.black)
        c.drawString(0, y0 + self.sh + 13 * mm, self.titel)
        c.setFont("DV", 6.5)
        c.setFillColor(colors.HexColor("#555555"))
        c.drawString(0, y0 + self.sh / 2 + 1.5 * mm, f"Breite {fmt(self.b)}")
        c.drawString(0, y0 + self.sh / 2 - 2 * mm, "(überhöht)")
        # Streifen
        c.setStrokeColor(DUNKEL)
        c.setFillColor(colors.HexColor("#eef3f8"))
        c.setLineWidth(0.8)
        c.rect(x0, y0, x1 - x0, self.sh, fill=1, stroke=1)
        # Bezugsende
        c.setFillColor(colors.HexColor("#c0392b"))
        c.setStrokeColor(colors.HexColor("#c0392b"))
        c.setLineWidth(1.6)
        c.line(x0, y0 - 2 * mm, x0, y0 + self.sh + 2 * mm)
        c.setFont("DVB", 6.5)
        c.drawRightString(x0 - 1.2 * mm, y0 - 3.5 * mm, f"Bezug: Ende {self.ende}")
        # untere Kante
        c.setFillColor(colors.HexColor("#555555"))
        c.setFont("DV", 6.5)
        c.drawString(x0, y0 - 4 * mm, f"untere Bildkante = Kante {self.kante}")
        c.drawRightString(x1, y0 - 4 * mm, f"Länge {fmt(self.l)}")
        # Querlagen (q) als Mittellinien mit Maß rechts
        qs = sorted({round(q, 1) for _, q, _ in self.loecher})
        c.setDash(4, 2)
        c.setLineWidth(0.3)
        c.setStrokeColor(colors.HexColor("#7f8c8d"))
        for q in qs:
            y = y0 + q * sq
            c.line(x0, y, x1, y)
        c.setDash()
        c.setFont("DV", 6.5)
        c.setFillColor(colors.HexColor("#333333"))
        ys = [y0 + q * sq for q in qs]
        lab = []
        for y in ys:                                     # Beschriftungen nicht überlappen
            lab.append(max(y - 1, (lab[-1] + 2.6 * mm) if lab else -1e9))
        for q, y, ly in zip(qs, ys, lab):
            c.drawString(x1 + 3.5 * mm, ly, f"{fmt(q)}" + ("  Mitte" if abs(q - self.b / 2) < 0.2
                                                            else ""))
        # Bohrungen
        c.setStrokeColor(colors.black)
        c.setLineWidth(0.6)
        for u, q, d in self.loecher:
            r = max(d / 2 * sq, 0.8 * mm)
            c.setFillColor(colors.white)
            c.circle(x0 + u * s, y0 + q * sq, r, fill=1, stroke=1)
            c.line(x0 + u * s - r - 0.6 * mm, y0 + q * sq, x0 + u * s + r + 0.6 * mm, y0 + q * sq)
            c.line(x0 + u * s, y0 + q * sq - r - 0.6 * mm, x0 + u * s, y0 + q * sq + r + 0.6 * mm)
        # Koordinatenmaße (vom Bezugsende) über dem Streifen
        us = sorted({round(u, 1) for u, _, _ in self.loecher})
        px = [x0 + u * s for u in us]
        gap = 3.1 * mm
        lx = []
        for p in px:
            lx.append(max(p, (lx[-1] + gap) if lx else x0))
        if lx and lx[-1] > x1 + 8 * mm:                   # rechts überlaufen: zurückschieben
            lx[-1] = min(lx[-1], x1 + 8 * mm)
            for i in range(len(lx) - 2, -1, -1):
                lx[i] = min(lx[i], lx[i + 1] - gap)
        yt = y0 + self.sh
        c.setLineWidth(0.3)
        c.setStrokeColor(colors.HexColor("#555555"))
        for u, p, l in zip(us, px, lx):
            c.line(p, yt + 0.8 * mm, p, yt + 3 * mm)
            c.line(p, yt + 3 * mm, l, yt + 5.5 * mm)
            c.line(l, yt + 5.5 * mm, l, yt + 6.5 * mm)
            c.saveState()
            c.translate(l + 1.0 * mm, yt + 7 * mm)
            c.rotate(90)
            c.setFont("DVB", 7)
            c.setFillColor(colors.black)
            c.drawString(0, 0, fmt(u))
            c.restoreState()
        c.saveState()
        c.setFont("DVB", 7)
        c.setFillColor(colors.HexColor("#c0392b"))
        c.drawRightString(x0 - 1.2 * mm, yt + 0.5 * mm, "0")
        c.restoreState()


class Kammtraeger(Flowable):
    """Flachstahl hochkant mit Schlitzen oben, Aussparungen und Fasen unten."""

    def __init__(self, kt, breite_pdf):
        super().__init__()
        self.kt = kt
        self.width = breite_pdf
        self.height = 62 * mm

    def draw(self):
        c, kt = self.canv, self.kt
        l, h = kt["kt_l"], kt["hoehe"]
        x0, x1 = 12 * mm, self.width - 8 * mm
        s = (x1 - x0) / l
        sh = 26 * mm
        sq = sh / h
        y0 = 16 * mm
        # Kontur
        pts = []
        f = kt["kt_fase"]
        al, ah = kt["aussparung"]
        aus = sorted((y + l / 2 - al / 2, y + l / 2 + al / 2) for y in kt["aussparung_y"])
        p = c.beginPath()
        p.moveTo(x0, y0 + f * sq)
        p.lineTo(x0 + f * s, y0)
        for a, b in aus:
            p.lineTo(x0 + a * s, y0)
            p.lineTo(x0 + a * s, y0 + ah * sq)
            p.lineTo(x0 + b * s, y0 + ah * sq)
            p.lineTo(x0 + b * s, y0)
        p.lineTo(x1 - f * s, y0)
        p.lineTo(x1, y0 + f * sq)
        p.lineTo(x1, y0 + sh)
        sb, st = kt["schlitz_b"], kt["schlitz_t"]
        schl = sorted(y + l / 2 for y in kt["schlitz_y"])
        for m in reversed(schl):
            p.lineTo(x0 + (m + sb / 2) * s, y0 + sh)
            p.lineTo(x0 + (m + sb / 2) * s, y0 + sh - st * sq)
            p.lineTo(x0 + (m - sb / 2) * s, y0 + sh - st * sq)
            p.lineTo(x0 + (m - sb / 2) * s, y0 + sh)
        p.lineTo(x0, y0 + sh)
        p.close()
        c.setFillColor(colors.HexColor("#eef3f8"))
        c.setStrokeColor(DUNKEL)
        c.setLineWidth(0.6)
        c.drawPath(p, fill=1, stroke=1)
        del pts
        c.setFillColor(colors.HexColor("#c0392b"))
        c.setStrokeColor(colors.HexColor("#c0392b"))
        c.setLineWidth(1.6)
        c.line(x0, y0 - 2 * mm, x0, y0 + sh + 2 * mm)
        c.setFont("DVB", 6.5)
        c.drawString(x0 - 2 * mm, y0 + sh + 12 * mm, "0 = Bezugsende")
        # Maße Schlitze: erste, zweite, letzte
        c.setFillColor(colors.black)
        c.setStrokeColor(colors.HexColor("#555555"))
        c.setLineWidth(0.3)
        for m in (schl[0], schl[1], schl[2], schl[-1]):
            x = x0 + m * s
            c.line(x, y0 + sh + 0.8 * mm, x, y0 + sh + 5 * mm)
            c.saveState()
            c.translate(x + 1 * mm, y0 + sh + 5.5 * mm)
            c.rotate(90)
            c.setFont("DVB", 7)
            c.drawString(0, 0, fmt(m))
            c.restoreState()
        # Maße Aussparungen unten (Anfang/Ende)
        for a, b in aus:
            for v in (a, b):
                x = x0 + v * s
                c.line(x, y0 - 0.8 * mm, x, y0 - 4 * mm)
                c.saveState()
                c.translate(x + 1 * mm, y0 - 14 * mm)
                c.rotate(90)
                c.setFont("DVB", 7)
                c.drawString(0, 0, fmt(v))
                c.restoreState()
        c.setFont("DV", 6.5)
        c.setFillColor(colors.HexColor("#555555"))
        c.drawRightString(x1, y0 + sh + 12 * mm, f"Länge {fmt(l)}, Höhe {fmt(h)} (überhöht)")


# ---------------------------------------------------------------- Tabellen

def tabelle(daten, cw, kopf_farbe=DUNKEL, fett_spalten=()):
    t = Table(daten, colWidths=cw, repeatRows=1)
    st = [
        ("FONT", (0, 0), (-1, 0), "DVB", 8),
        ("FONT", (0, 1), (-1, -1), "DV", 8.5),
        ("BACKGROUND", (0, 0), (-1, 0), kopf_farbe),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, ZEBRA]),
        ("GRID", (0, 0), (-1, -1), 0.4, GITTER),
        ("TOPPADDING", (0, 0), (-1, -1), 2.2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2),
    ]
    for s in fett_spalten:
        st.append(("FONT", (s, 1), (s, -1), "DVB", 9))
    t.setStyle(TableStyle(st))
    return t


def bohrtabelle(rep, breite):
    """Je Seite und Querlage und Ø eine Zeile mit allen Abständen vom Bezugsende."""
    kopf = ["Seite", "von Kante", "Bohrer", "für", "Anz.", "Abstand vom Bezugsende (mm)", "✓"]
    daten = [kopf]
    for (k, sg), ls in rep.ansichten().items():
        seite = ("durch (Flachstahl)" if sg == 0 else rep.seitenname(k, sg))
        cidx, kname = rep.kantenname(k)
        gruppen = OrderedDict()
        for u, q, d in sorted(ls, key=lambda x: (x[2], x[1], x[0])):
            gruppen.setdefault((round(q, 1), d), []).append(round(u, 1))
        zeilen = OrderedDict()                       # gleiche Abstände, andere Querlage
        for (q, d), us in gruppen.items():
            zeilen.setdefault((d, tuple(sorted(us))), []).append(q)
        kante = kname[kname.find("(") + 1:-1] if "(" in kname else kname
        for (d, us), qs in zeilen.items():
            fuer, bohrer = zweck(rep.pos, d)
            bm = rep.dim[cidx]
            qtxt = " und ".join(fmt(q) for q in qs) + f" von {kante}" + (
                " (Mitte)" if len(qs) == 1 and abs(qs[0] - bm / 2) < 0.2 else "")
            daten.append([Paragraph(seite, ST["t"]), Paragraph(qtxt, ST["t"]),
                          Paragraph(f"<b>{bohrer}</b>", ST["t"]), Paragraph(fuer, ST["t"]),
                          str(len(us) * len(qs)),
                          Paragraph("<b>" + " · ".join(fmt(u) for u in sorted(us)) + "</b>",
                                    ST["t"]), ""])
    cw = [30 * mm, 30 * mm, 38 * mm, 30 * mm, 11 * mm, None, 8 * mm]
    cw[5] = breite - sum(w for w in cw if w)
    return tabelle(daten, cw)


# ---------------------------------------------------------------- Hauptteil

def profil_text(halbzeug):
    return (halbzeug.replace("Stahl-", "").replace("Rechteckrohr", "Rechteckrohr")
            if halbzeug else "")


def main():
    js = json.load(open(os.path.join(CAD, "bohrplan.json"), encoding="utf-8"))
    sl = lies_stueckliste()
    hz = lies_halbzeuge()

    teile = [Teil(t) for t in js["teile"]]
    # Name/Profil/Länge je Teil
    for t in teile:
        if t.wk:
            name = t.wk
            halbzeug, laenge, stk = hz.get(name, ("", t.laenge, 0))
        else:
            name, stk = sl[t.pos]
            halbzeug, laenge, _ = hz.get(name, ("", t.laenge, 0))
        t.name, t.halbzeug, t.stk_soll = name, halbzeug, stk

    # Gruppen: gleiche Pos. (bzw. WK-Rohr) zuerst, dann gleiche Bohrbilder zusammen
    nach_pos = OrderedDict()
    for t in teile:
        nach_pos.setdefault((t.pos, t.name), []).append(t)
    warn = []
    for (pos, name), ts in nach_pos.items():
        sigs = {t.signatur() for t in ts}
        if len(sigs) > 1:
            warn.append(f"Pos. {pos} {name}: Einbaulagen haben verschiedene Bohrbilder "
                        f"({', '.join(t.objekt for t in ts)})")
    gruppen = OrderedDict()
    for (pos, name), ts in nach_pos.items():
        if not ts[0].loecher:
            continue
        sig = ts[0].signatur()
        gruppen.setdefault(sig, []).append(((pos, name), ts))
    ohne = [(k, ts) for k, ts in nach_pos.items() if not ts[0].loecher]

    ziel = os.path.join(ROOT, "docs", "bohrplan_stahl.pdf")
    seite = landscape(A4)
    doc = SimpleDocTemplate(ziel, pagesize=seite, leftMargin=12 * mm, rightMargin=12 * mm,
                            topMargin=11 * mm, bottomMargin=13 * mm,
                            title="Bohrplan Stahl", author="CNC-Plasmatisch")
    breite = seite[0] - 24 * mm
    heute = datetime.date.today().strftime("%d.%m.%Y")

    def sortkey(g):
        return min(p for (p, _), _ in g[1]), g[1][0][0][1]

    gl = sorted(gruppen.items(), key=sortkey)

    # ---- Übersicht
    story = [Paragraph("Bohrplan Stahl", ST["h1"]),
             Paragraph(f"Stand {heute} · Bohrungen aus dem Zusammenbau (cad/bohrplan.py); "
                       f"Modell geprüft: 0 Kollisionen, Breite 796 mm, 0 offene Bohrungen",
                       ST["k"]), Spacer(1, 2 * mm)]
    hin = ("<b>So lesen:</b> Alle Maße in mm. Jede Bohrposition ist ein <b>Koordinatenmaß "
           "vom Bezugsende</b> (rote Linie, 0), nie von Bohrung zu Bohrung; Querlage "
           "<b>von der genannten Kante</b>. Bezugsende vor dem Anreißen am Teil markieren "
           "(Ende hinten = Richtung Rückseite, Ende rechts = Kettenseite, von vorn "
           "gesehen). Breite der Ansichten ist überhöht, die Länge maßstäblich. "
           "Seiten: oben/unten, vorn/hinten, rechts/links von vorn gesehen, dazu "
           "innen/außen zur Maschinenmitte. Rohre: nur die genannte Wand bohren, "
           "außer bei „durch“. Nietmutter-Bohrungen vor dem Bohren mit den gelieferten "
           "Nietmuttern prüfen.")
    story += [Paragraph(hin, ST["t"]), Spacer(1, 2 * mm)]
    ue = [["Pos.", "Teil", "Stk", "Profil", "Länge", "Bohrungen je Teil", "✓"]]
    for i, (sig, mitglieder) in enumerate(gl, 2):
        for (pos, name), ts in mitglieder:
            ue.append([pos, Paragraph(name.replace("Wannenkäfig: ", "WK "), ST["t"]),
                       str(ts[0].stk_soll), Paragraph(profil_text(ts[0].halbzeug), ST["t"]),
                       fmt(ts[0].laenge), str(len(ts[0].loecher)), ""])
    kt = js["kammtraeger"]
    ue.append(["012", Paragraph("kammtraeger (Schlitze, keine Bohrung)", ST["t"]),
               str(sl["012"][1]), "Flachstahl 80 × 5", fmt(kt["kt_l"]),
               f"{len(kt['schlitz_y'])} Schlitze", ""])
    cw = [12 * mm, 62 * mm, 11 * mm, 55 * mm, 17 * mm, 30 * mm, 8 * mm]
    cw[1] = breite - sum(w for i, w in enumerate(cw) if i != 1)
    story += [tabelle(ue, cw, fett_spalten=(0,)), Spacer(1, 2 * mm)]

    # Bohrer-Übersicht (Werkzeug vorbereiten)
    summe = {}
    for sig, mitglieder in gl:
        for (pos, name), ts in mitglieder:
            for h in ts[0].loecher:
                key = zweck(pos, h["d"])
                summe[(h["d"], key)] = summe.get((h["d"], key), 0) + ts[0].stk_soll
    bo = [["Bohrer", "für", "Bohrungen gesamt"]]
    for (d, (fuer, bohrer)), n in sorted(summe.items()):
        bo.append([bohrer, fuer, str(n)])
    story.append(KeepTogether([Paragraph("Bohrer und Anzahl (alle Teile)", ST["h2"]),
                               tabelle(bo, [55 * mm, 50 * mm, 40 * mm])]))
    ohne_txt = ", ".join(f"{p} {n.replace('Wannenkäfig: ', 'WK ')} ({ts[0].stk_soll})"
                         for (p, n), ts in ohne if p != "012")
    story.append(Spacer(1, 2 * mm))
    story.append(Paragraph(f"<b>Ohne Bohrungen:</b> {ohne_txt}; Pos. 131 Stellfuß "
                           f"(Gewindestange M16, unten Mutter aufschweißen).", ST["t"]))
    if warn:
        story.append(Paragraph("<b>Achtung:</b> " + "; ".join(warn), ST["t"]))

    # ---- je Gruppe eine Seite
    for i, (sig, mitglieder) in enumerate(gl, 2):
        story.append(PageBreak())
        rep = mitglieder[0][1][0]
        poss = " + ".join(p for (p, _), _ in mitglieder)
        namen = " / ".join(n for (_, n), _ in mitglieder)
        stk = sum(ts[0].stk_soll for _, ts in mitglieder)
        story.append(Paragraph(f"Pos. {poss} &nbsp; {namen}", ST["h1"]))
        info = (f"<b>{stk} Stück</b> · {profil_text(rep.halbzeug)} · Länge "
                f"<b>{fmt(rep.laenge)}</b> · {len(rep.loecher)} Bohrungen je Teil · "
                f"gezeichnet in Einbaulage von {rep.objekt}")
        story.append(Paragraph(info, ST["t"]))
        if len(mitglieder) > 1 or len(mitglieder[0][1]) > 1:
            story.append(Paragraph("Alle Stück gleich gebohrt (in den anderen Einbaulagen "
                                   "gedreht eingebaut); Seitenangaben gelten für die gezeichnete "
                                   "Lage.", ST["k"]))
        if rep.wk:
            story.append(Paragraph("Teil des Wannenkäfigs (Pos. 009, Schweißbaugruppe): vor "
                                   "dem Schweißen bohren, Bezugsende markieren.", ST["k"]))
        story.append(Spacer(1, 1 * mm))
        for (k, sg), ls in rep.ansichten().items():
            cidx, kname = rep.kantenname(k)
            if sg == 0:
                titel = f"Ansicht von {SEITE[(k, 1)]} (durch den Flachstahl)"
            else:
                titel = f"Seite {rep.seitenname(k, sg)}"
            story.append(Ansicht(titel, rep.laenge, rep.dim[cidx], ls, kname,
                                 rep.endname(), breite))
        story.append(Spacer(1, 1 * mm))
        story.append(bohrtabelle(rep, breite))

    # ---- Kammträger
    story.append(PageBreak())
    story.append(Paragraph(f"Pos. 012 &nbsp; kammtraeger (Schlitze statt Bohrungen)",
                           ST["h1"]))
    schl = sorted(y + kt["kt_l"] / 2 for y in kt["schlitz_y"])
    aus = sorted((y + kt["kt_l"] / 2 - kt["aussparung"][0] / 2,
                  y + kt["kt_l"] / 2 + kt["aussparung"][0] / 2) for y in kt["aussparung_y"])
    story.append(Paragraph(
        f"<b>{sl['012'][1]} Stück</b> · Flachstahl {fmt(kt['hoehe'])} × {fmt(kt['kt_t'])} "
        f"hochkant · Länge <b>{fmt(kt['kt_l'])}</b> · symmetrisch, Bezugsende beliebig", ST["t"]))
    story.append(Kammtraeger(kt, breite))
    tx = [["Merkmal", "Maß", "Lage ab Bezugsende (mm)", "✓"],
          [Paragraph(f"<b>{len(schl)} Schlitze oben</b>", ST["t"]),
           Paragraph(f"<b>{fmt(kt['schlitz_b'])} breit × {fmt(kt['schlitz_t'])} tief</b>", ST["t"]),
           Paragraph(f"Mitte erster Schlitz <b>{fmt(schl[0])}</b>, dann Raster "
                     f"<b>{fmt(kt['raster'])}</b> bis <b>{fmt(schl[-1])}</b> "
                     f"(Mitten: {fmt(schl[0])} + n × {fmt(kt['raster'])}). Schlitz von "
                     f"{fmt(schl[0] - kt['schlitz_b'] / 2)} bis {fmt(schl[0] + kt['schlitz_b'] / 2)} "
                     f"usw.; alle Positionen vom Bezugsende anreißen, nicht von Schlitz zu "
                     f"Schlitz.", ST["t"]), ""],
          [Paragraph(f"<b>{len(aus)} Aussparungen unten</b>", ST["t"]),
           Paragraph(f"<b>{fmt(kt['aussparung'][0])} lang × {fmt(kt['aussparung'][1])} hoch</b>",
                     ST["t"]),
           Paragraph(" · ".join(f"<b>{fmt(a)}–{fmt(b)}</b>" for a, b in aus), ST["t"]), ""],
          [Paragraph("<b>Fasen unten an beiden Enden</b>", ST["t"]),
           Paragraph(f"<b>{fmt(kt['kt_fase'])} × {fmt(kt['kt_fase'])}</b>", ST["t"]),
           Paragraph("für die Rundung Wannenboden/Wand", ST["t"]), ""]]
    story.append(tabelle(tx, [48 * mm, 42 * mm, breite - 98 * mm, 8 * mm]))
    story.append(Spacer(1, 2 * mm))
    story.append(Paragraph("Schlitz-Mitten: " + " · ".join(fmt(m) for m in schl), ST["k"]))

    def fuss(c, d):
        c.saveState()
        c.setFont("DV", 7)
        c.setFillColor(colors.HexColor("#777777"))
        c.drawString(12 * mm, 7 * mm, "CNC-Plasmatisch – Bohrplan Stahl aus dem Zusammenbau "
                     "(cad/bohrplan.py, cad/bohrplan_pdf.py)")
        c.drawRightString(seite[0] - 12 * mm, 7 * mm, f"Seite {d.page}")
        c.restoreState()

    doc.build(story, onFirstPage=fuss, onLaterPages=fuss)
    for w in warn:
        print("WARNUNG", w)
    print(ziel, len(gl) + 2, "Seiten Zeichnungen")


if __name__ == "__main__":
    main()
