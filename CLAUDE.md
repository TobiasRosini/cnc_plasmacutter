# CLAUDE.md

Kompakter, rollbarer CNC-Plasmaschneidtisch für die Werkstatt (Verfahrbereich Düse 1100 × 550 mm, LinuxCNC/QtPlasmaC, Mesa 7i96S, FreeCAD). Überblick in `README.md`, Stand in `docs/`, offene Punkte in `docs/AUFGABEN.md`.

## Ordner

| Ordner | Inhalt |
|---|---|
| `cad/` | FreeCAD-Skripte, je Baugruppe ein Ordner mit `<name>.py`, README und generierten Dateien; `cad/zusammenbau/` verlinkt alles. Helfer: `fc_dok.py` (Dokument, Farben, Radien), `kaufteile.py`, `live.py`, `alles.py` |
| `cad/*.md`, `cad/MONTAGE.md`, `cad/VERBINDUNGEN.md` | Stückliste, Normteile, Halbzeuge, Montage, Verbindungen |
| `docs/` | Projektstand, Bestelllisten, Kabelliste, Datenblätter |
| `elektrik/`, `linuxcnc/` | Schaltpläne und Verdrahtung, LinuxCNC-/QtPlasmaC-Konfiguration |

## Arbeitsweise

- CAD-Arbeit läuft per Remote Control auf tobi-desktop in diesem Ordner. Claude zeichnet, Tobi entscheidet das Design; Änderungen gehören ins Skript, nie von Hand ins Modell.
- Skripte immer mit offenem FreeCAD (MCP-Addon, RPC-Server Port 9875) ausführen:
  - einzeln: `python3 cad/live.py cad/<baugruppe>/<baugruppe>.py`
  - komplett: `python3 cad/alles.py` (Reihenfolge und Abhängigkeiten im Kopf des Skripts; `--ab <schritt>`, einzelne Schritte als Argumente, `--zusammenfassung`)
  - `live.py` fällt ohne FreeCAD auf headless zurück; so gespeicherte FCStd haben keine GuiDocument.xml (keine Farben) und `teilenummern.py` verliert die Materialspalte. `teilenummern.py` daher nur mit GUI, `alles.py` bricht ohne GUI ab.
- Generiert, nicht von Hand ändern: `*.FCStd`, `*.step`, `*.stl`, `pruefung.txt`, `zuschnitt.txt`, `montage.txt`, `cad/stueckliste.md`, `cad/normteile.md`, `cad/halbzeuge.md`, `cad/druckplatten/`, `cad/teilenummern.json` (vergebene Nummern bleiben fest), `cad/bohrplan.json`. Normteile, Halbzeuge und Druckplatten: `python3 cad/normteile.py`, `python3 cad/halbzeuge.py`, `python3 cad/druckplatten.py` (ohne FreeCAD, nach der Stückliste). Bohrplan Stahl: `python3 cad/live.py cad/bohrplan.py`, dann `python3 cad/bohrplan_pdf.py` (-> `docs/bohrplan_stahl.pdf`).
- Druckteile: Radien/Fasen über `fc_dok.sexy()` mit den Nachbarn aus dem Zusammenbau (siehe `cad/README.md`); Drucklage aus `cad/druckbarkeit.txt`, bei neuer Drucklage zuerst `pruefe_druck.py`.

## Koordinaten

- Ursprung Außenecke Rahmen am Boden (z = 0, Bezugsebene; im Betrieb Boden bei z −72). X quer, kleines x = rechts; Y längs (Portal-Fahrachse), vorn = großes y; Z oben.
- Links/rechts immer von vorn gesehen (vorn stehen Plasmagerät und Schaltschrank). Der Zusammenbau dreht nur die Darstellung um 180° um Z; Skripte, Prüfungen und Doku bleiben in Skript-Koordinaten (Umrechnung in `cad/zusammenbau/README.md`).
- Rahmen-Oberkante `hoehe_ok` in `cad/grundrahmen/grundrahmen.py`. `cad/unterbau/unterbau.py` übernimmt Rahmenmaße als feste Werte (z. B. `kaefig_uk` = OK 850 − 120 − 20): ändert sich der Rahmen, dort nachziehen.

## Randbedingungen

- Maschine max. **800 mm breit über alles** (Tür 820 mm); `cad/zusammenbau/pruefung.txt` rechnet die Gesamtbreite.
- Rahmen ohne Gehrungen, nur gerade Schnitte; Gewinde/Nietmuttern statt langer Bolzen; Druckteile stützenfrei, Muttern in Taschen.

## Vor einem Commit

- `cad/zusammenbau/pruefung.txt`: 0 Kollisionen, Gesamtbreite ≤ 800.
- `cad/zusammenbau/montage.txt`: 0 offene Bohrungen.
- `python3 cad/alles.py --zusammenfassung` zeigt beides plus Druckteil-Warnungen.
- Commit-Stil: Präfix nach Bereich (`CAD:`, `Docs:`, `CAD/Docs:`), danach kurz auf Deutsch, was sich geändert hat; Abschluss `Co-Authored-By:`.
