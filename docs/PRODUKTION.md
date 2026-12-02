# Produktionsablauf

Stand 02.12.2026. Reihenfolge der Fertigung vom Material bis zur Inbetriebnahme. Erledigtes abhaken und mit Datum versehen; offene Punkte stehen am Ende jeder Phase. Konstruktion und Beschaffung der Kaufteile laufen weiter in `docs/AUFGABEN.md`, Maße und Mengen kommen aus den erzeugten Listen (`cad/halbzeuge.md`, `cad/normteile.md`, `cad/stueckliste.md`, `cad/MONTAGE.md`).

**Jetzt dran:** Phase 1, Stahl bestellen.

## Übersicht

| Phase | Inhalt | Status | Wartet auf |
|---|---|---|---|
| 1 | Stahl und Halbzeuge bestellen | offen | – |
| 2 | Zuschnitt und Vorbereitung | offen | 1 |
| 3 | Schweißen Untertisch, Wannenkäfig, Oberrahmen | offen | 2 |
| 4 | Druckteile | offen | – (läuft parallel) |
| 5 | Mechanik: Rahmen fertig, Portal, X, Z | offen | 3, 4, Kaufteile (AUFGABEN C) |
| 6 | Elektrik und Schaltschrank | offen | Kaufteile, Stromlaufplan (AUFGABEN 18) |
| 7 | Inbetriebnahme | offen | 5, 6 |

## 1. Stahl und Halbzeuge bestellen

Mengen und Schnittpläne aus `cad/halbzeuge.md`. Viele Händler sägen direkt nach dem Schnittplan.

Fehlt noch:

- [ ] Stahl-Rechteckrohr 40 × 40 × 2: 13,04 m (5 × 3000)
- [ ] Stahl-Rechteckrohr 40 × 20 × 2: 1,63 m (1 × 3000)
- [ ] Stahl-Vierkantrohr 20 × 20 × 2: 11,30 m (5 × 3000)
- [ ] Flachstahl 50 × 3: 14,71 m (6 × 3000)
- [ ] Flachstahl 80 × 10: 0,92 m (1 × 1000)
- [ ] Stahlblech 3 mm: ca. 0,53 m² (1 × 1250 × 625; Kammträger und Schutzleisten ggf. lasern lassen)
- [ ] Stahlmuttern M16 für die Stellfüße (4 Schweißmuttern auf die Fußleisten, 4 unten an die Gewindestangen, 4 Kontermuttern)

Vorhanden:

- [x] Gewindestange M16, Edelstahl (Muttern aus Stahl, siehe oben)

Offen:

- Bestand klären: 40 × 40 × 3, 80 × 40 × 4 (Stahl), Alu-Halbzeuge, Blech 1, Alu-Platte 12, Alu-Blech 0,5, Siebdruckplatte, PVC-Kanäle.
- Edelstahl-Gewindestange mit aufgeschweißter Stahlmutter: Mischverbindung, mit passendem Zusatz (z. B. 309L) oder die untere Mutter mechanisch kontern statt schweißen.

## 2. Zuschnitt und Vorbereitung

- [ ] Rohre nach Schnittplan `cad/halbzeuge.md` sägen, beschriften mit Teilenummer aus `cad/stueckliste.md`
- [ ] Fußleisten 80 × 10 × 230: Bohrung Ø17 unter der Beinmitte, 4× M8 für die Lenkrolle schneiden (vor dem Schweißen)
- [ ] Gewindestange M16 auf 4 × 200
- [ ] Blech 3: Kammträger, Schutzleisten, Ref-Fahnen
- [ ] Bohrungen, die vor dem Schweißen leichter gehen (Zugänge Ø16 in den oberen Querrohren, Zugänge Ø12/Ø13 für Nietmuttern)

## 3. Schweißen

Reihenfolge nach `cad/MONTAGE.md`, Abschnitt Rahmen.

- [ ] Schweißmuttern M16 oben auf die Fußleisten
- [ ] Untertisch: Beine, Längs- und Querrohre auf die Fußleisten, auf Winkel und Diagonale prüfen
- [ ] Stellfüße: Mutter unten an die Gewindestangen
- [ ] Wannenkäfig 20 × 20 × 2
- [ ] Oberrahmen 40 × 40 × 3 / 80 × 40 × 4, plan und rechtwinklig (Auflage der Y-Schienen)
- [ ] Nietmuttern setzen, Gewinde schneiden (M4 Y-Schienen, M6-Nietmuttern Y-Halter, M8 Oberrahmen/Untertisch)
- [ ] Entgraten, Grundierung/Lack

## 4. Druckteile

Läuft parallel ab sofort. 49 verschiedene Druckteile, ca. 60 Stück (`cad/stueckliste.md`, Art „Druck“); Drucklage aus `cad/druckbarkeit.txt`.

- [ ] Druckliste mit Anzahl, Material und Drucklage (AUFGABEN 14)
- [ ] Drucken
- [ ] Muttern einpressen bzw. bereitlegen

## 5. Mechanik

Reihenfolge nach `cad/MONTAGE.md`.

- [ ] Rahmen: Lenkrollen, Stellfüße, Oberrahmen auf den Untertisch (6× M8)
- [ ] Wannenkäfig, Wanne, Ablauf, Auflage
- [ ] Geräteboden, Haube
- [ ] Y-Schienen ausrichten, Y-Antrieb
- [ ] Portal (MONTAGE Schritte 1–6)
- [ ] X-Wagen, X-Ablage, Energieketten (Schritte 7–9, 11)
- [ ] Z-Achse, Schwimmkopf, Spritzschutz X (Schritte 10, 12)
- [ ] Kettenstützen, Kabelkanäle, Leitungen verlegen

## 6. Elektrik

- [ ] Stromlaufplan, Klemmenplan (AUFGABEN 18)
- [ ] Schaltschrank bestücken und verdrahten (`docs/Kabelliste.md`)
- [ ] Erdung/EMV
- [ ] Leitungen Maschine–Schrank, Schalter löten
- [ ] Druckluft (AUFGABEN 20)

## 7. Inbetriebnahme

- [ ] LinuxCNC/QtPlasmaC einrichten (AUFGABEN 19), Z referenziert zuerst
- [ ] Achsen einmessen, Gantry-Squaring, Softlimits X ±260
- [ ] Schwimmkopf, THC, Probeschnitte
