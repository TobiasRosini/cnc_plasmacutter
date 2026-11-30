#!/usr/bin/env python3
"""
Kompletter Neuaufbau aller CAD-Daten im laufenden FreeCAD (RPC-Server des MCP-Addons,
Port 9875, Mechanik aus live.py), danach Normteile und Halbzeuge, am Ende eine
Zusammenfassung der Prüfungen.

  python3 cad/alles.py                       alles in der Reihenfolge unten
  python3 cad/alles.py --ab zusammenbau      ab dem ersten Schritt "zusammenbau"
  python3 cad/alles.py x_wagen zusammenbau   nur diese Schritte, in dieser Reihenfolge
  python3 cad/alles.py --liste               Reihenfolge anzeigen
  python3 cad/alles.py --zusammenfassung     nur die Zusammenfassung der Prüfdateien
  python3 cad/alles.py --schliessen ...      veraltete Dokumente vorher ohne Speichern schließen

Vor dem ersten Schritt prüft das Skript die in FreeCAD offenen Dokumente: Hat sich die
Datei eines Dokuments seit dem Laden auf der Platte geändert (git checkout/merge, anderer
Branch) oder gehört es nicht zu diesem Repo, bricht es ab, denn die Skripte würden mit
dem alten Stand im Speicher weiterarbeiten und ihn über die Dateien speichern. Mit
--schliessen werden solche Dokumente ohne Speichern geschlossen: Dokumente aus cad/ immer
(sie sind generiert), fremde nur ohne ungespeicherte Änderungen, sonst Abbruch.

Ohne offenes FreeCAD bricht das Skript ab: headless gespeicherte FCStd haben keine
GuiDocument.xml (keine Farben), dann fehlt teilenummern.py die Materialspalte.

Abhängigkeiten (aus den Skripten):
- grundrahmen, wanne, wannenkaefig, auflage: eigenständig.
- y_portalwinkel, x_wagen, y_antrieb, z_achse, unterbau: Radien der Druckteile
  (fc_dok.sexy) mit den Nachbarteilen aus zusammenbau/zusammenbau.FCStd, also dem
  Zusammenbau, der gerade auf der Platte liegt.
- energiekette: liest z_kopf aus z_achse.FCStd, also nach z_achse; Radien mit eigenen
  Nachbarn.
- zusammenbau: verlinkt alle Baugruppen-FCStd und importiert energiekette.py.
- unterbau läuft danach ein zweites Mal (Radien mit den Nachbarn aus dem neuen
  Zusammenbau), dann noch einmal zusammenbau. Hat sich die Geometrie neben Druckteilen
  von y_portalwinkel, x_wagen, y_antrieb oder z_achse geändert, gilt dasselbe für diese:
  nach dem Lauf diese Module und zusammenbau noch einmal starten.
- teilenummern: braucht den Zusammenbau mit GUI-Farben, schreibt stueckliste.md.
- pruefe_montage: Bohrungen im Zusammenbau -> zusammenbau/montage.txt.
- normteile.py, halbzeuge.py (ohne FreeCAD): halbzeuge.py liest stueckliste.md,
  wannenkaefig/zuschnitt.txt und unterbau/pruefung.txt.
"""
import glob
import json
import os
import re
import subprocess
import sys
import time

CAD = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, CAD)
import live  # noqa: E402

BAUGRUPPEN = ["grundrahmen", "wanne", "wannenkaefig", "auflage", "y_portalwinkel", "x_wagen",
              "y_antrieb", "z_achse", "energiekette", "unterbau", "zusammenbau"]
ABLAUF = BAUGRUPPEN + ["unterbau", "zusammenbau", "teilenummern", "pruefe_montage",
                       "normteile", "halbzeuge"]
OHNE_FREECAD = ("normteile", "halbzeuge")


PRUEF_CODE = r'''
import FreeCAD as App, FreeCADGui as Gui, zipfile, re, json
def _wert(x, name):
    m = re.search(r'name="%s".*?value="([^"]*)"' % name, x, re.S)
    return m.group(1) if m else None
_res = []
for _n, _d in App.listDocuments().items():
    _g = Gui.getDocument(_n)
    _e = dict(name=_n, datei=_d.FileName, geaendert=bool(_g and _g.Modified), veraltet=False)
    try:
        _x = zipfile.ZipFile(_d.FileName).read("Document.xml").decode("utf-8", "replace")
        _e["veraltet"] = (_wert(_x, "LastModifiedDate"), _wert(_x, "Uid")) != (_d.LastModifiedDate, _d.Uid)
    except Exception as _f:
        _e["veraltet"] = bool(_d.FileName)
        _e["fehler"] = str(_f)
    _res.append(_e)
print("OFFEN=" + json.dumps(_res))
'''


def rpc():
    import xmlrpc.client
    return xmlrpc.client.ServerProxy(live.RPC, allow_none=True)


def offene_dokumente(schliessen):
    """Gibt True zurück, wenn es weitergehen kann (siehe Kopf des Skripts)."""
    r = rpc().execute_code(PRUEF_CODE, 120)
    if not r.get("success"):
        print("Offene Dokumente nicht abfragbar:", r.get("error", r))
        return False
    offen = json.loads(r["message"].split("OFFEN=", 1)[1].splitlines()[0])
    repo = os.path.dirname(CAD) + os.sep
    problem = []
    for d in offen:
        im_repo = os.path.abspath(d["datei"]).startswith(CAD + os.sep) if d["datei"] else False
        if not im_repo:
            problem.append((d, "nicht aus %s" % repo, d["geaendert"]))
        elif d["veraltet"]:
            problem.append((d, "Datei auf der Platte seit dem Laden geändert", False))
    if not problem:
        return True
    for d, grund, blockiert in problem:
        print("Offen in FreeCAD: %s (%s): %s%s" % (d["name"], d["datei"] or "nie gespeichert", grund,
                                                   ", ungespeicherte Änderungen" if blockiert else ""))
    if not schliessen:
        print("Abbruch: diese Dokumente in FreeCAD schließen oder mit --schliessen starten.")
        return False
    if any(b for _, _, b in problem):
        print("Abbruch: ungespeicherte Änderungen in fremden Dokumenten, bitte selbst sichern/schließen.")
        return False
    namen = [d["name"] for d, _, _ in problem]
    r = rpc().execute_code("import FreeCAD as App\nfor n in %r:\n    App.closeDocument(n)\n" % namen, 120)
    if not r.get("success"):
        print("Schließen fehlgeschlagen:", r.get("error", r))
        return False
    print("Ohne Speichern geschlossen: " + ", ".join(namen))
    return True


def skript(name):
    if name in BAUGRUPPEN:
        return os.path.join(CAD, name, name + ".py")
    return os.path.join(CAD, name + ".py")


def schritt(name):
    if name in OHNE_FREECAD:
        return subprocess.run([sys.executable, skript(name)]).returncode == 0
    return live.live(skript(name))


def zeit(s):
    return "%d:%02d min" % (s // 60, s % 60)


def lies(pfad):
    try:
        with open(pfad, encoding="utf-8") as f:
            return f.read().splitlines()
    except FileNotFoundError:
        return None


def zusammenfassung():
    print("\n=== Zusammenfassung")
    zb = lies(os.path.join(CAD, "zusammenbau", "pruefung.txt")) or []
    for z in zb:
        if z.startswith("Gesamtbreite") or z.startswith("Kollisionen zwischen allen Teilen"):
            print(z)
    kollision = []
    for z in zb:
        m = (re.search(r"([\d.]+) mm³$", z) if "Kollision" in z
             else re.match(r"Kollisionen zwischen allen Teilen: (\d+)", z))
        if m and float(m.group(1)) > 0 and not z.startswith("Hinweis"):
            kollision.append(z)
    print("Kollisionen im Zusammenbau: %s" % (len(kollision) or "keine"))
    for z in kollision:
        print("  " + z)
    for z in zb:
        if z.startswith("Hinweis"):
            print(z)

    mo = lies(os.path.join(CAD, "zusammenbau", "montage.txt")) or ["montage.txt fehlt"]
    print(mo[0])
    for z in mo[1:]:
        if z.startswith("offen") or z.startswith("Bohrungen"):
            print("  " + z if z.startswith("offen") else z)

    print("Druckteile, nicht alle Kanten verrundet oder Warnung (pruefung.txt der Baugruppen):")
    n = 0
    for p in sorted(glob.glob(os.path.join(CAD, "*", "pruefung.txt"))):
        gruppe = os.path.basename(os.path.dirname(p))
        for z in lies(p):
            m = re.match(r"Radien (\S+): R2 an (\d+) von (\d+) .* Fase an (\d+) von (\d+)", z)
            warnung = (
                (m and (m.group(2) != m.group(3) or m.group(4) != m.group(5)))
                or "keine Drucklage" in z or "ohne Nachbarn" in z
                or (z.startswith("Wand an Bohrungen") and ": ok" not in z)
                or "gültig: False" in z
                or (z.startswith("Kollisionen:") and z.split(":")[1].strip() != "0"))
            if warnung:
                print("  %s: %s" % (gruppe, "%s R2 %s/%s, Fase %s/%s" % m.groups() if m
                                    and "ohne Nachbarn" not in z else z))
                n += 1
    if not n:
        print("  keine Warnungen")


def main():
    args = sys.argv[1:]
    schliessen = "--schliessen" in args
    args = [a for a in args if a != "--schliessen"]
    if "--liste" in args:
        print("\n".join("%2d %s" % (i + 1, s) for i, s in enumerate(ABLAUF)))
        return 0
    if "--zusammenfassung" in args:
        zusammenfassung()
        return 0
    if "--ab" in args:
        i = args.index("--ab")
        if i + 1 >= len(args) or args[i + 1] not in ABLAUF:
            sys.exit("--ab braucht einen Schritt aus: " + ", ".join(dict.fromkeys(ABLAUF)))
        schritte = ABLAUF[ABLAUF.index(args[i + 1]):]
    elif args:
        falsch = [a for a in args if a not in ABLAUF]
        if falsch:
            sys.exit("unbekannt: %s (Schritte: %s)" % (", ".join(falsch), ", ".join(dict.fromkeys(ABLAUF))))
        schritte = args
    else:
        schritte = ABLAUF

    if any(s not in OHNE_FREECAD for s in schritte) and not live.gui_erreichbar():
        sys.exit("FreeCAD mit MCP-Addon (RPC Port 9875) nicht erreichbar. FreeCAD starten und "
                 "den RPC-Server laufen lassen; headless fehlen den FCStd die Farben.")
    if any(s not in OHNE_FREECAD for s in schritte) and not offene_dokumente(schliessen):
        return 1

    t_start = time.time()
    for i, s in enumerate(schritte):
        print("\n=== [%d/%d] %s" % (i + 1, len(schritte), s), flush=True)
        t0 = time.time()
        ok = schritt(s)
        print("--- %s: %s, %s" % (s, "ok" if ok else "FEHLER", zeit(time.time() - t0)), flush=True)
        if not ok:
            print("Abbruch. Weiter mit: python3 cad/alles.py --ab %s" % s)
            return 1
    print("\nGesamt: %s" % zeit(time.time() - t_start))
    zusammenfassung()
    return 0


if __name__ == "__main__":
    sys.exit(main())
