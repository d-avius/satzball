# Gehäuse der Satzball-Fernbedienung

Kleines Gehäuse für die Zwei-Tasten-Fernbedienung, das man an T-Shirt-Saum oder Hosenbund klippt. Es passt zur Lochrasterplatine aus [`../elektronik/MASSE.md`](../elektronik/MASSE.md): 9 × 19 Löcher, XIAO nRF52840 quer in der Mitte, je ein 12-mm-Taster darüber und darunter, Knopfzelle CR2032 im Keystone-103-Halter auf der Unterseite.

![Vorschau](export/vorschau.png)

## Aufbau

| Teil | Beschreibung | Druck |
|---|---|---|
| **Unterteil** | Rahmen für die Platine. Sie liegt mit den vier freien Ecken auf Leisten. Der Boden ist über die ganze Innenlänge offen (Langloch 20,8 mm breit), hinten läuft eine breite Schwalbenschwanz-Nut. | Rückseite aufs Bett, ohne Stützen |
| **Deckel** | Zwei große Federzungen als Tasten (17 × 20 mm, Gelenk zur Mitte) mit Nase auf dem Tasterstößel, quer dazwischen ein fühlbarer Steg. Vier Niederhalter drücken die Platinenecken nach unten. Rastet mit Wulst und Falz aufs Unterteil. | Oberseite aufs Bett |
| **Clip** | Die Grundplatte ist zugleich der **Batteriedeckel**: Sie läuft bündig in der Nut, deckt das Langloch ab und rastet auf den letzten Millimetern ein. Unten steht sie 1,5 mm als Griffkante über. Oben sitzt der Federbügel. Der Clip ist überall gleich breit (23,5 mm). Beim Tragen drückt das Gewicht die Platte gegen den Anschlag. | Auf der Seite liegend, damit die Schichten in Biegerichtung des Bügels laufen |

Außenmaße ohne Clip 26,9 × 52,3 × 21,3 mm, mit Clip 27,8 mm tief. Taste OBEN liegt am Bügel, Taste UNTEN am offenen Ende. Kein Ein/Aus-Schalter, keine Schrauben.

![Batteriewechsel](export/batteriewechsel.png)

**Batterie wechseln:** Clip nach unten herausziehen. Die Zelle mit dem Fingernagel im Langloch nach unten aus dem Halter schieben und herausnehmen, neue Zelle von unten einschieben, Clip wieder einschieben, bis er einrastet. Das Gehäuse bleibt dabei zu.

**USB-C** wird nur noch zum Flashen der Firmware gebraucht, dafür öffnet man das Gehäuse; eine Öffnung gibt es nicht (mit `usb_b` = 12 lässt sie sich wieder einschalten). Zum Öffnen des Gehäuses mit dem Fingernagel an der Kerbe an der Oberkante ansetzen.

**Material:** PETG (oder ASA). PLA wird bei Clip und Federzungen schnell spröde bzw. kriecht. 0,2 mm Schichthöhe, 3 Wände.

## Dateien

| Datei | Inhalt |
|---|---|
| `SatzballGehaeuse/parameter.py` | Alle Maße und die Geometrie als Liste einfacher Operationen (reines Python) |
| `SatzballGehaeuse/SatzballGehaeuse.py` | Fusion-Skript, baut daraus Unterteil, Deckel und Clip |
| `cadquery_export.py` | Baut dieselbe Geometrie mit CadQuery, exportiert STEP und druckfertige STL |
| `elektronik_dummy.py` | Platzhalter der Elektronik nach MASSE.md, prüft auf Kollisionen |
| `vorschau.py` | Rendert die Bilder in `export/` |
| `export/` | Fertige STEP-Baugruppe, STL zum Drucken, Vorschau, Schnitte |

## In Fusion

1. **Dienstprogramme › Add-Ins › Skripte und Add-Ins** (Umschalt+S), Reiter *Skripte*, auf **+** klicken und den Ordner `SatzballGehaeuse` wählen.
2. Skript auswählen, **Ausführen**. Es entsteht ein neues Dokument mit den drei Körpern.
3. Maße ändern: **Ändern › Parameter ändern**, die Werte mit Präfix `sb_` anpassen, dann bei geöffnetem Dokument das Skript erneut ausführen. Es baut ein neues Dokument mit diesen Werten.
4. Zum Drucken: Körper rechts anklicken › *Als Netz speichern*.

Wer Fusion nicht braucht, druckt direkt die STL aus `export/druck/`, oder importiert `export/satzball_fernbedienung.step` in ein beliebiges CAD.

## Ohne Fusion prüfen und exportieren

```sh
pip install cadquery
python cadquery_export.py --pruefen      # STEP/STL, Überschneidung der Teile
PYTHONPATH=SatzballGehaeuse python elektronik_dummy.py   # Kollision mit der Elektronik
xvfb-run -a python vorschau.py           # Bilder (xvfb nur ohne Bildschirm nötig)
```

Stand: Alle Teile sind gültige Volumenkörper, berühren sich nicht und kollidieren nicht mit den Platzhaltern für Platine, Taster, XIAO, USB-Stecker und Knopfzellenhalter; der Weg der Zelle beim Herausschieben ist frei. Die Clip-Rastung überdeckt nur in den letzten 1–2 mm Schiebeweg (geprüft durch Verschieben des Clips).

![Schnitte](export/schnitt.png)

## Wichtige Parameter

| Parameter | Standard | Wofür |
|---|---|---|
| `h_unten` | 7,2 | Knopfzellenhalter (6,0 eingeplant) + Lötseite (1,2). Nach Messen am echten Halter anpassen |
| `h_oben` | 8,6 | Platinenoberseite bis Deckel innen (Stößel 7,3, XIAO 6,7) |
| `usb_b` | 0 | Breite der USB-C-Öffnung rechts; 0 = keine |
| `taster_vorspann` | 0,2 | Luft zwischen Nase und Stößel. Taste zu schwammig → 0 oder negativ; Taste löst von selbst aus → größer |
| `zunge_t` | 1,0 | Dicke der Federzungen: dünner = leichter zu drücken |
| `fach_b` | 20,8 | Breite des durchgehenden Langlochs |
| `passung` | 0,15 | Spiel Deckel/Unterteil; Rastwulst über `rast_ueberstand` |
| `clip_passung` | 0,15 | Spiel der Grundplatte in der Nut |
| `clip_spalt_spitze` | 0,4 | Spalt an der Klemmstelle: kleiner = fester |
| `clip_dicke` | 2,0 | Federkraft des Clips |

## Offen

- Die Höhe des Keystone-103-Halters ist nicht verifiziert (6 mm eingeplant). Bitte am Muster messen und `h_unten` anpassen.
- Ob sich die Zelle durch das Langloch bequem herausschieben lässt, hängt von der Federklammer des Halters ab; beim ersten Muster ausprobieren, ggf. den Halter auf der Platine ein Stück versetzen.
- Ein Loch für die RGB-LED des XIAO ist noch nicht vorgesehen, weil ihre Lage am Modul noch nicht feststeht. Bei hellem Filament scheint sie durch die Deckelwand.
- Das Fusion-Skript ist bisher nur außerhalb von Fusion getestet (gegen eine nachgebildete API). Die Geometrie selbst ist mit CadQuery geprüft.
