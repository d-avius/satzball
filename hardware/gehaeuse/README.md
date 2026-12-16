# Gehäuse der Satzball-Fernbedienung

Kleines Gehäuse für die Zwei-Tasten-Fernbedienung, das man an T-Shirt-Saum oder Hosenbund klippt. Es passt zur Lochrasterplatine aus [`../elektronik/MASSE.md`](../elektronik/MASSE.md) (11 × 15 Löcher, zwei 12-mm-Taster, XIAO nRF52840, LiPo 402535).

![Vorschau](export/vorschau.png)

## Aufbau

| Teil | Beschreibung | Druck |
|---|---|---|
| **Unterteil** | Wanne für Akku und Platine. Die Platine liegt links und rechts auf zwei Rippen; der Akku liegt darunter. Hinten ist eine Schwalbenschwanz-Nut für den Clip. | Rückseite aufs Bett, ohne Stützen |
| **Deckel** | Zwei Federzungen als Tasten mit Nase auf dem Tasterstößel, Taststeg dazwischen (blind fühlbar: links/rechts). Vier Niederhalter drücken die Platine auf die Rippen. USB-C-Öffnung unten. Rastet mit Wulst und Falz aufs Unterteil. | Oberseite aufs Bett |
| **Clip** | Federbügel, wird von unten in die Nut geschoben und rastet auf den letzten Millimetern ein. Das Gewicht drückt ihn beim Tragen gegen den Anschlag. Austauschbar, z. B. mit anderer Klemmkraft. | Auf der Seite liegend (Profil aufs Bett), damit die Schichten in Biegerichtung laufen |

Außenmaße ohne Clip 31,9 × 44,1 × 20,6 mm, mit Clip 27,1 mm tief. Die Tasten liegen oben am Bügel, links = Punkt links, rechts = Punkt rechts. Die USB-C-Buchse zeigt nach unten: Dort kommt beim Tragen am wenigsten Schweiß und Staub hinein.

Kein Ein/Aus-Schalter, keine Schrauben. Zum Öffnen mit dem Fingernagel an der Kerbe an der Oberkante ansetzen.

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

Stand: Alle Teile sind gültige Volumenkörper, berühren sich nicht und kollidieren nicht mit den Platzhaltern für Platine, Taster, XIAO, USB-Stecker und Akku. Die Clip-Rastung überdeckt nur in den letzten 1–2 mm Schiebeweg (geprüft durch Verschieben des Clips).

![Schnitte](export/schnitt.png)

## Wichtige Parameter

| Parameter | Standard | Wofür |
|---|---|---|
| `h_unten` | 6,5 | Akku (5,0) + Lötseite (1,5) |
| `h_oben` | 8,6 | Platinenoberseite bis Deckel innen; USB-Öffnung (7 mm hoch, Mitte 5,1) passt genau darunter |
| `taster_vorspann` | 0,2 | Luft zwischen Nase und Stößel. Taste zu schwammig → 0 oder negativ; Taste löst von selbst aus → größer |
| `zunge_t` | 1,0 | Dicke der Federzungen: dünner = leichter zu drücken |
| `passung` | 0,15 | Spiel Deckel/Unterteil; Rastwulst über `rast_ueberstand` |
| `clip_passung` | 0,15 | Spiel der Schwalbenschwanz-Schiene |
| `clip_spalt_spitze` | 0,4 | Spalt an der Klemmstelle: kleiner = fester |
| `clip_dicke` | 2,0 | Federkraft des Clips |
| `kabel_spiel` | 2,0 | Platz oben für das Akkukabel |

## Offen

- Ein Loch für die RGB-LED des XIAO ist noch nicht vorgesehen, weil ihre Lage am Modul noch nicht feststeht. Bei weißem/hellem Filament scheint sie durch die 1,4-mm-Deckelwand.
- Das Fusion-Skript ist bisher nur außerhalb von Fusion getestet (gegen eine nachgebildete API). Die Geometrie selbst ist mit CadQuery geprüft.
