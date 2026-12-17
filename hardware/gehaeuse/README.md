# Gehäuse der Satzball-Fernbedienung

Gehäuse für die Zwei-Tasten-Fernbedienung, das man an T-Shirt-Saum oder Hosenbund klippt. Es passt zur Lochrasterplatine aus [`../elektronik/MASSE.md`](../elektronik/MASSE.md): 12 × 13 Löcher, XIAO nRF52840 flach oben rechts, zwei 6×6-Taster am linken Rand, CR2032 in einer BHX1-Klammer **unter** der Platine.

![Vorschau](export/vorschau.png)

## Aufbau

| Teil | Beschreibung | Druck |
|---|---|---|
| **Unterteil** | Wanne; die Platine liegt lose auf zwei schmalen Leisten an den Längskanten, darunter hängt die Batterieklammer frei. In der oberen Stirnwand ein Durchlass für die Zelle, hinten eine breite Schwalbenschwanz-Nut für den Clip. | Rückseite aufs Bett, ohne Stützen |
| **Deckel** | Zwei große Federzungen als Tasten (ganze obere und untere Deckelhälfte), Gelenk rechts, freies Ende links mit Nase auf dem Tasterstößel; dazwischen ein fühlbarer Steg. Sechs Niederhalter drücken die Platine auf die Leisten. Ein Steg verschließt den Durchlass. Rastet mit Wulst und Falz aufs Unterteil. | Oberseite aufs Bett |
| **Clip** | Federbügel auf einer Grundplatte, die von unten in die Nut geschoben wird und auf den letzten Millimetern einrastet. Überall gleich breit (23,5 mm), 1,5 mm Griffkante unten. | Auf der Seite liegend, damit die Schichten in Biegerichtung laufen |

Außenmaße ohne Clip 34,5 × 37,0 × 15,3 mm, mit Clip 20,7 mm tief. Kein Ein/Aus-Schalter, keine Schrauben, keine USB-Öffnung (Flashen bei geöffnetem Gehäuse, per `usb_b` = 12 zuschaltbar).

![Batteriewechsel](export/batteriewechsel.png)

**Batterie wechseln:** Deckel mit dem Fingernagel an einer Kerbe (oben neben dem Steg oder unten mittig) aufhebeln und abnehmen. Die Zelle mit dem Fingernagel durch den Durchlass in der oberen Stirnwand aus der Klammer ziehen, neue einschieben, Deckel aufrasten. Die Platine bleibt dabei liegen; sie lässt sich bei Bedarf am Durchlass auch anheben. Bei geschlossenem Deckel ist die Zelle von außen nicht zugänglich.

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

Stand: Alle Teile sind gültige Volumenkörper, berühren sich nicht und kollidieren nicht mit den Platzhaltern für Platine, Taster, XIAO und Batterieklammer; der Weg der Zelle durch den Durchlass ist frei. Die Clip-Rastung überdeckt nur in den letzten 1–2 mm Schiebeweg (geprüft durch Verschieben des Clips).

![Schnitte](export/schnitt.png)

## Wichtige Parameter

| Parameter | Standard | Wofür |
|---|---|---|
| `h_unten` | 4,8 | Platz unter der Platine (Batterieklammer 4,4) |
| `h_oben` | 5,2 | Platinenoberseite bis Deckel innen (XIAO 4,5, Klammer 4,4) |
| `taster_vorspann` | 0,2 | Luft zwischen Nase und Stößel. Taste zu schwammig → 0 oder negativ; löst von selbst aus → größer |
| `zunge_achse` | x | Zungen quer (Gelenk rechts) oder `y` (Gelenk zur Mitte) |
| `zunge_t` | 0,9 | Dicke der Federzungen: dünner = leichter zu drücken |
| `usb_b` | 0 | Breite der USB-C-Öffnung rechts; 0 = keine |
| `passung` | 0,15 | Spiel Deckel/Unterteil |
| `clip_passung` | 0,15 | Spiel der Grundplatte in der Nut |
| `clip_spalt_spitze` | 0,4 | Spalt an der Klemmstelle: kleiner = fester |
| `clip_dicke` | 1,8 | Federkraft des Clips |

## Offen

- Lage der Batterieklammer in y ist aus dem Datenblatt abgeschätzt; am Muster prüfen, ob die Zelle durch den Durchlass frei herausgleitet.
- Höhe des XIAO (4,5 eingeplant) nicht gemessen.
- Das Fusion-Skript ist bisher nur außerhalb von Fusion getestet (gegen eine nachgebildete API). Die Geometrie selbst ist mit CadQuery geprüft.
