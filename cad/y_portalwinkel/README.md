# Y-Portalanbindung

Verbindet die Portalbrücke (Alu-Rechteckrohr 80×40×4, 80 hoch, 40 tief) mit den zwei HGH15-Wagen einer Y-Schiene, **direkt und ganz aus Metall** (Konzept A, 17.12.2026). Ersetzt die gedruckten Winkel `winkel_fest` / `winkel_kasten` mit Sattel und Quer-M6 sowie das linke Einsteckteil.

Alles wird parametrisch aus `y_portalwinkel.py` erzeugt (Parameter oben im Skript):

```
python3 cad/live.py cad/y_portalwinkel/y_portalwinkel.py
```

Ist FreeCAD offen (MCP-Addon, Port 9875), wird das offene Dokument live aktualisiert, sonst headless erzeugt. Die FCStd ist generiert: Änderungen gehören ins Skript.

| Datei | Inhalt |
|---|---|
| `y_portalwinkel.FCStd` | Baugruppe beider Seiten inkl. Dummy-Schiene, -Wagen, -Brücke, -Riemen |
| `flachstange_40x15.step` | Alu-Flachstange 40 × 15, 180 lang |
| `distanzstueck_40x40x14.step` | Frästeil aus Alu-Flach 40 × 15, 40 lang: U nach unten offen, Nut 16 × 10 |
| `druckplatte_30x10.step` | Flachstahl 30 × 10, 40 lang, liegt im Brückenrohr |
| `y_klemmturm.step/.stl` | festes Ende Y-Riemen (hinten), Druck |
| `y_spannturm.step/.stl` | Spannende Y-Riemen (vorn) mit Schwalbenschwanz, Druck |
| `spannschlitten`, `klemmplatte_fest`, `klemmplatte_schlitten` | Y-Riemenklemmung, Druck |
| `x_klemmblock.step/.stl` | X-Riemenende an der Brückenrückwand, links und rechts gleich (2×), Druck |
| `x_klemmplatte` | X-Riemenklemmplatte links, Druck |
| `x_klemmplatte_schalter.step/.stl` | X-Riemenklemmplatte rechts mit Gehäuse für den Referenzschalter X (Rückseite eben, liegend gedruckt, M12-Bohrung mit Tropfendach) |
| `flachstange_bohrschablone_1zu1.svg` | Anreißschablone Flachstange, 1:1 drucken |
| `bruecke_bohrbild.svg` | Bohrbild der Brückenenden (Boden, Deckel, Rückwand) |
| `pruefung.txt` | Kollisionen, Wandstärken, Bauraum |

## Aufbau (von unten)

1. **Wagen HGH15CA** (2 je Seite, 110 mm Mitte–Mitte) – Lage unverändert.
2. **Flachstange 40 × 15**, 180 lang: 8× Ø4,5 mit Senkung Ø8 × 7,5 für **M4×12** (Wagen), 4× **M6-Gewinde** (Kernloch Ø5 durch) bei x ±13,5 / y ±9 für die Brücke, 8× M5-Gewinde 12 tief für die Riementürme, seitlich außen 1× M6 12 tief (Platte links), vorn 2× M4 (Halter Spritzschutz X).
3. **Distanzstück 14 hoch**, Frästeil aus Alu-Flach 40 × 15 (Breite 40 bleibt pressblank): Höhe auf 14 planen, von der Unterseite mittig die Nut 16 breit und 10 tief längs (Kanal für das Rücktrum Y), Stege 12 an den Außenkanten (x ±8…±20), Deckel 4 mm. Am besten am 100er Stab fräsen, dann in 2 × 40 sägen und die Stirnseiten planen.
4. **Brücke** auf dem Distanzstück. Brückenboden 4× Ø6,6, Brückendeckel 4× Ø8 (nur Schlüssel: Inbus SW5, auch Kugelkopf; der Kopf Ø10 passt nicht durch).
5. **Druckplatte** Flachstahl 30 × 10 im Rohr auf dem Brückenboden, 4× Ø6,6; verteilt die Schraubenkraft auf den 4-mm-Boden.
6. **4× M6×40 8.8** je Seite durch das offene Rohrende ins Rohr (aufrecht, 46 hoch, über der Druckplatte 62 frei), durch Druckplatte, Brückenboden und Distanzstück in die Flachstange (12 mm Gewinde). Angezogen und nachgespannt von oben mit Inbus SW5 durch die Deckellöcher. Reihenfolge je Seite: Druckplatte, innere Schrauben, äußere Schrauben, dann rechts das Einsteckteil bzw. links die Platte (Montage Schritt 4).

Riemen Y und Fahne Y liegen wie bisher; Lage der Wagen, des Brückenprofils und des X-Riemens unverändert.

## Riemen Y (HTD5M/15 über der Schienenmitte)

- **Obertrum** mit Zähnen nach unten auf zwei Türmen an den Enden der Flachstange (Kanalboden 57 über Flachstangen-UK). **Rücktrum** unter der Brücke durch den Kanal im Distanzstück und die Tunnel 16 × 9 der Türme.
- **Klemmturm (hinten, −Y):** Zahnlücken eingeprägt, Klemmplatte mit 4× **M5×60** durch den Turm in die Flachstange. Darauf die Referenzfahne Y wie bisher.
- **Spannturm (vorn, +Y):** 4× **M5×40** in die Flachstange, Köpfe im Boden des Schwalbenschwanzes gesenkt. Schwalbenschwanz 60°, 36 oben, 7 tief, nach außen offen; Spannschlitten mit Klemmplatte (4× M3, Muttern im Schlitten). Spannschraube **M5×45 DIN 933** auf Zug, Kopf verdrehsicher im Widerlager (Taschendecke als 45°-Giebel), gespannt mit der Mutter vor der Lasche. **Spannweg 25 mm**; reicht er nicht, Schlitten zahnweise versetzt neu einschieben.
- Zahnlückenform vereinfacht (Breite 3,3, Tiefe 2,2). Vor dem Druck mit einem Riemenstück abgleichen.

## Riemen X und Referenzschalter X

- X-Riemen (Omega auf dem X-Wagen) hinten an den **X-Klemmblöcken**: Zahnseite in der alten Lage der Sattelrückwand, Klemmplatte 40 × 36 mit 4× **M3×16** in eingepresste Muttern auf der Brückenseite.
- Block mit 2× **M5×16** (Kopf gesenkt) in **Nietmuttern M5** in der Brückenrückwand (4 mm Wand: Klemmbereich beachten).
- Der X-Klemmblock ist links und rechts dasselbe Teil (2×). Rechts trägt die Klemmplatte (`x_klemmplatte_schalter`) oben das Gehäuse des Referenzschalters X: Rückseite eben mit der Platte (Druckbett), Unterseite 0,3 über Brücke und Block, Schalterachse wie bisher (Ziel ist der Stahlstift im X-Wagen).

## Brückenenden und Energiekette

- **Rechts** (Kastenseite) ist die Brücke um 48,5 mm verlängert; dort steckt das gekürzte Einsteckteil (`cad/energiekette`) mit den Muttern für den Kettenturm, gesichert mit 1× M4×10 von oben durch den Deckel.
- **Links** reicht die Platte an der Brückenstirn bis zur Unterkante der Flachstange: 2× **M6×16** in die Seitenfläche der Flachstange und in die Stirn der Druckplatte. Ein Einsteckteil links entfällt.

## Spritzschutz untere X-Schiene

- Schutzstreifen Flachstahl 50 × 3 (x 50–670 Rahmen, 620 lang) an Haltern aus Alu 4 mm vorn an den Flachstangen (2× M4 in Gewinde), Streifen mit 2× M4 und Mutter daran. Y-Hub vorn 1118 statt 1120.

## Prüfungen

- `pruefung.txt`: 0 Kollisionen (ohne die gewollten Klemmwege), alle Wände an Bohrungen ≥ 3 mm.
- Drucklage aus `cad/druckbarkeit.txt` (alle Teile der Portalanbindung grün).
