# CAD

FreeCAD-Modelle des Plasmatisches (Rahmen, Portal, Brennerwagen, Z-Achse).

## Teilenummern

`python3 cad/live.py cad/teilenummern.py` (nach dem Zusammenbau) nummeriert alle Teile:
gleiche Teile gleiche Nummer, Spiegelteile eigene Nummer, Kaufteile nach Bezeichnung und
Außenmaßen. Ergebnis in `cad/stueckliste.md`, die Nummer steht außerdem vorn in der
Beschriftung im Zusammenbau. Vergebene Nummern bleiben in `cad/teilenummern.json` fest.

Schrauben, Muttern, Nietmuttern und Scheiben stehen in `cad/normteile.md` (`python3 cad/normteile.py`), Einkauf und Zuschnitt der Halbzeuge in `cad/halbzeuge.md` (`python3 cad/halbzeuge.py`, nach der Stückliste).

## Einpressmuster Muttern

`python3 cad/live.py cad/einpressmuster/einpressmuster.py` erzeugt je Gewindegröße (M3, M4, M5, M6, M8, M12) eine Leiste mit drei Sechskanttaschen: 1 Punkt = aktuelles Maß der Taschen in den Teilen, 2 Punkte 0,1 mm enger, 3 Punkte 0,2 mm enger (`pruefung.txt`). Die Stufe, bei der die Mutter sicher hält, wird in `fc_dok.MUTTER` und den `*_mutter_sw`-Parametern der Teileskripte übernommen.

## Druckplatten

`python3 cad/druckplatten.py` (ohne FreeCAD, nach Stückliste und `druckbarkeit.txt`) legt alle Druckteile in ihre Drucklage und verteilt sie auf Platten für den Klipper-Drucker in OrcaSlicer (Bett x 0–217, y 11–220): je Platte eine 3MF in `cad/druckplatten/`, Übersicht mit Teilen, Material und Höhe in `cad/druckplatten/druckplatten.txt`. Material je Teil in `MATERIAL` im Skript (Rest PETG, Teile am Brenner ASA). Eine STL mit mehreren Körpern (z. B. die drei Rinnenhalter) wird in einzelne Teile zerlegt. In Orca die 3MF öffnen (nur Geometrie), Drucker, Filament und Prozess wählen, slicen.

## Radien an Druckteilen

`fc_dok.verrunden(form, nachbarn, bett)` gibt den freien Außenkanten eines Druckteils eine Formsprache nach der Druckrichtung: senkrechte Kanten (in Druckrichtung) R2 wie Eckradien eines Frästeils, waagerechte Kanten (Oberseite, Überhänge) 1-mm-Fase, die stützenfrei druckt; Kanten am Druckbett bleiben scharf. Bearbeitet wird je Kantenzug mit einem Maß (sonst halbes Maß, dann tangentiale Teilzüge, zuletzt einzeln), damit Rundungen und Fasen durchlaufen statt an Ecken stumpf zu enden. Scharf bleiben Kanten an Flächen, die an einem Nachbarteil anliegen (saubere Fugen im Zusammenbau), Innenkanten und Ränder von Bohrungen, Muttertaschen und Schlitzen bis 8 mm lichter Weite; keine Rundung darf eine Wand an einer Bohrung unter 3 mm bringen. Angewendet auf alle Druckteile: `fc_dok.sexy(teile, dokument, log)` nimmt die Drucklage aus `druckbarkeit.txt` und die Nachbarteile aus dem Zusammenbau (jede Einbaulage, in Teilekoordinaten zurückgerechnet); die Energiekette nutzt ihre eigenen Nachbarn (`sexy()`/`schellen_sexy()` in `energiekette.py`). Ergebnis je Teil in der `pruefung.txt` der Baugruppe. Ändert sich die Drucklage eines Teils, zuerst `pruefe_druck.py` laufen lassen.

## Montagelehre Linearschiene

`python3 cad/live.py cad/schienenlehre/schienenlehre.py` erzeugt eine abgestufte U-Lehre, die von oben über das 40er-Profil mit aufliegender Linearschiene geschoben wird und die Schiene mittig ausrichtet: unten Öffnung für das Profil (Profil 39,89 gemessen, Wände 20 dick, 20 tief am Profil), darüber Nut für die Schiene (14,96 × 15,2 gemessen), oben Steg 20, Tiefe 30. Einführfase 1 mm an der Profilöffnung, Außenkanten nach `fc_dok.verrunden`. Gedruckt mit der Öffnung nach oben (`schienenlehre.stl` liegt so), `schienenlehre.step` in Einbaulage. `spiel` im Skript wird auf Profil- und Schienenbreite addiert; nach dem ersten Probedruck −0,13 (Öffnung 39,76, Nut 14,83).
