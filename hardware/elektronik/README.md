# Elektronik der Satzball-Fernbedienung

Kleine Bluetooth-Fernbedienung zum Anklippen (T-Shirt, Hose) mit **zwei Tasten**, **Knopfzelle CR2032** und **ohne Ein/Aus-Schalter**. Sie meldet sich am Tablet als Bluetooth-Tastatur (BLE-HID) und sendet die Tasten, die Satzball schon versteht.

Flacher Aufbau auf einer Lochrasterplatine mit 11 × 28 Löchern (27,9 × 71,1 mm): oben eine Taste, darunter der XIAO quer und flach aufgelötet (USB-C rechts), dann die zweite Taste und am unteren Ende die Knopfzelle in einer flachen Halteklammer. Alles sitzt auf der Oberseite, nichts ist höher als ca. 4,5 mm über der Platine. Die Zelle wird zur unteren Stirnseite herausgeschoben. Die kleinen 6×6-mm-Taster liegen unter großen Gehäusetasten.

| Datei | Inhalt |
|---|---|
| `kicad/` | KiCad-Projekt (Schaltplan, Lochraster-Belegung als Platine, eigene Symbole und Footprints). Erstellt mit KiCad 7, öffnet in 8 und 9. |
| `aufbau/aufbauplan.svg` | Aufbauplan zum Löten: Bestückung oben und Drahtbrücken unten (gespiegelt) |
| `aufbau/schaltplan.pdf` | Schaltplan zum Ausdrucken |
| `MASSE.md` | Abmessungen und Positionen für das Gehäuse |
| `tools/` | Python-Skripte, die die KiCad-Dateien und den Aufbauplan erzeugen (bei Änderungen dort ändern und neu erzeugen) |

![Aufbauplan](aufbau/aufbauplan.svg)

## Bauteile

| Ref. | Anz. | Bauteil | Hinweis |
|---|---|---|---|
| U1 | 1 | **Seeed Studio XIAO nRF52840** (ohne „Sense“), **ohne Stiftleiste** | BLE 5, USB-C. Liegt flach auf der Platine. |
| SW1, SW2 | 2 | Kurzhubtaster **6 × 6 mm THT, 4,3 mm hoch** | z. B. C&K PTS636 SP43 oder baugleich. Die großen Gehäusetasten drücken darauf. |
| BT1 | 1 | Halteklammer **MPD BHX1-2032-PC** (THT, 4,16 mm hoch) + Zelle CR2032 | [Datenblatt](https://memoryprotectiondevices.com/datasheets/BHX1-2032-PC/BHX1-2032-PC-datasheet.pdf). Der Minuskontakt ist eine 5 × 5 mm große Fläche auf der Platine, siehe Aufbau. |
| D1 | 1 | Schottky-Diode **BAT85** (DO-35) | Schützt die Zelle, wenn USB steckt |
| C1 | 1 | Keramikkondensator **100 µF, 6,3 V, X5R, Bauform 1206** | Puffer für Funk-Stromspitzen; quer über zwei Lötaugen gelötet |
| – | 1 | Lochrasterplatine 2,54 mm, **beidseitig, durchkontaktiert** | auf 11 × 28 Löcher zuschneiden. Beidseitig, damit die Minusfläche oben angelötet werden kann. |
| – | – | verzinntes Kupfer- oder Messingblech ca. 0,2 mm, 5 × 5 mm | Minuskontakt der Knopfzelle |
| – | – | Silberdraht 0,5 mm, Kaptonband | Drahtstifte für den XIAO, Brücken auf der Lötseite, Isolierung unter dem XIAO |
| – | 3 | Schrauben M2 (optional) | Befestigung |

Kein Schalter, keine Widerstände, keine LED: Die Taster nutzen die internen Pull-ups des nRF52840, als Anzeige dient die RGB-LED auf dem XIAO.

## Stromversorgung mit Knopfzelle

Die CR2032 speist über die Schottky-Diode D1 **direkt den 3V3-Pin** des XIAO. Der Spannungsregler und der Akku-Lader auf dem XIAO werden so umgangen, der nRF52840 läuft direkt mit der Zellspannung minus ca. 0,2–0,4 V (also etwa 2,6–2,8 V bei frischer Zelle; der Chip arbeitet ab 1,7 V).

- **Warum die Diode:** Steckt USB (zum Flashen), erzeugt der Regler des XIAO 3,3 V am 3V3-Pin. Ohne Diode würde dieser Strom in die Knopfzelle fließen, und Lithium-Knopfzellen darf man nicht laden. D1 sperrt dann. Flashen mit eingelegter Zelle ist dadurch unbedenklich.
- **BAT+/BAT− des XIAO bleiben frei.** Eine Knopfzelle dort würde vom Onboard-Lader geladen.
- **C1 (100 µF)**: Eine CR2032 hat einige 10 Ω Innenwiderstand. Bei Funk-Stromspitzen (ca. 5–15 mA) bricht ihre Spannung ein; C1 überbrückt das. Ein Keramikkondensator hat praktisch keinen Leckstrom (ein normaler Elko hätte mehrere µA, das wäre im Schlaf mehr als der Chip selbst).
- Den Akkumessteiler des XIAO (P0.31/P0.14) braucht es nicht mehr; die Firmware misst VDD intern.

## Pinbelegung

| Signal | XIAO-Pin | nRF52840 | Lochraster | Anschluss |
|---|---|---|---|---|
| Taste OBEN | D2 | P0.28 | H6 | SW1 gegen GND, interner Pull-up |
| Taste UNTEN | D9 | P1.14 | F12 | SW2 gegen GND, interner Pull-up |
| Versorgung | 3V3 | VDD | H12 | von der Zelle über D1 |
| GND | GND | – | I12 | Zelle −, Taster, C1 |
| LED | intern | RGB-LED des XIAO | – | Statusanzeige |

„Oben“ und „unten“ gelten in Draufsicht auf die Tasten mit der USB-Buchse rechts. Welche Taste welchen Punkt zählt (und dass beide gleichzeitig „Rückgängig“ bedeuten), legt die Firmware fest. Alle übrigen Pins (D0, D1, D3–D8, D10, 5V, BAT±) bleiben frei.

## Ohne Schalter: Tiefschlaf

Nach einer Weile ohne Tastendruck geht der nRF52840 in **System OFF**. Nur die Pegelüberwachung (GPIO-SENSE) von D2 und D9 bleibt aktiv; ein Tastendruck weckt den Chip mit einem Neustart, danach verbindet er sich wieder mit dem Tablet (typisch 1–3 s).

Am Akku-Pad gespeist braucht der XIAO nRF52840 in System OFF etwa **2,4 µA** ([Messung im Seeed-Forum](https://forum.seeedstudio.com/t/sleep-current-of-xiao-nrf52840-deep-sleep-vs-light-sleep/271841)), darin ist der Regler schon enthalten. Über 3V3 gespeist sollte es eher weniger sein. Ob ein Rückstrom in den ungenutzten Regler fließt, ist nicht dokumentiert, also bitte am fertigen Aufbau messen.

Grobe Rechnung für eine CR2032 (ca. 220 mAh, bei Funkbetrieb nutzbar eher 150–180 mAh):

| Zustand | Strom (geschätzt) | Laufzeit |
|---|---|---|
| Tiefschlaf | 2–3 µA | mehrere Jahre, praktisch Lagerfähigkeit der Zelle |
| verbunden, ohne Tastendruck | 30–300 µA, je nach Verbindungsintervall | ca. 500–5000 Spielstunden |

Die Spanne bei „verbunden“ hängt vor allem von Verbindungsintervall und Slave-Latenz ab, die die Firmware einstellt. Messen lohnt sich.

## Aufbau

Lochbezeichnungen wie im Aufbauplan: Spalten A–K von links nach rechts, Reihen 1–28 von oben nach unten, Blick auf die Bestückungsseite, USB-C rechts.

1. Platine auf 11 × 28 Löcher zuschneiden. **A21 und K21** (Pins der Halteklammer) auf 2,0 mm aufbohren, für die Befestigung **A2, K2, A14** auf 2,2 mm.
2. **Minuskontakt**: Blech 5 × 5 mm mittig auf die Lötaugen um F23 legen (Mitte bei x 13,97 / y 57,74 mm ab der oberen linken Ecke, also 0,6 mm unter der Mitte von F23) und flach verlöten. Es muss eben sein, die Zelle liegt direkt darauf.
3. **D1 und C1**: D1 liegend von K13 (Kathode, Ring) nach K16 (Anode). C1 (1206) quer über I13 und J13 löten.
4. **Taster**: SW1 in E1, G1, E4, G4; SW2 in E14, G14, E17, G17. Die Beine (6,5 × 4,5 mm) leicht auf 7,62 × 5,08 mm aufbiegen, Taster flach aufsetzen. Die äußeren Beine (Reihe 1 und 17) nur mechanisch.
5. **XIAO flach auflöten**: Die Fläche D6–J12 mit Kaptonband abkleben (unter dem XIAO liegen Testpunkte). XIAO auflegen, USB-C nach rechts (bündig mit der rechten Platinenkante), so dass seine Randkontakte über D6–J6 und D12–J12 liegen. Durch jeden benötigten Kontakt einen kurzen Silberdraht stecken, oben am XIAO und unten an der Platine verlöten: mindestens **H6 (D2), F12 (D9), H12 (3V3), I12 (GND)**, zur mechanischen Stabilität am besten alle 14. Prüfen: D0 liegt bei J6, 5V bei J12.
6. **Halteklammer**: Pins in A21 und K21, Klammer flach aufsetzen, unten verlöten. Die offene Seite (Einschub der Zelle) zeigt zur Unterkante. Bitte am Muster prüfen, ob die Minusfläche mittig unter der Zelle liegt.
7. **Brücken auf der Lötseite** (siehe Aufbauplan):
   - Taste OBEN: G4 → G5 → H5 → H6 (D2)
   - Taste UNTEN: E14 → E13 → F13 → F12 (D9)
   - GND: E4 → B4 → B15 → G15 → G14 (SW2), I12 (GND) → I13 (C1) → I14 → H14 → G14, G15 → H15 → H22 → F22 → F23 (Minusfläche)
   - 3V3: H12 → H11 → K11 → K13 (Kathode D1) → J13 (C1)
   - Zelle +: K16 (Anode D1) → K21 (Halteklammer)
   Drahtenden und Lötstellen unten flach halten, höchstens 1,2 mm.
8. Messen ohne Zelle: zwischen H6 und I12 nur bei gedrückter oberer Taste Durchgang, zwischen F12 und I12 nur bei gedrückter unterer. Diode: Durchlass von K21 nach H12, Sperre zurück. Kein Durchgang zwischen Halteklammer und Minusfläche.
9. Zelle einschieben (Plus nach oben, zur Klammer), flashen (USB darf stecken), testen, dann ins Gehäuse.

## KiCad-Dateien

- `satzball-fernbedienung.kicad_sch`: Schaltplan.
- `satzball-fernbedienung.kicad_pcb`: die Lochrasterplatine. Jedes Loch liegt im 2,54-mm-Raster (Lochraster als Zeichnung auf Dwgs.User), Leiterbahnen auf B.Cu stehen für die Drahtbrücken. Die Minusfläche des Halters ist als Kupferfläche auf F.Cu dargestellt, der Draht durch F23 als Via. Die DRC meldet nur erwartbare Punkte: D1 und C1 liegen dicht am XIAO (Courtyards berühren sich).
- `satzball.kicad_sym`, `satzball.pretty/`: XIAO-Symbol mit nRF-Pinnamen, XIAO-Footprint für flaches Auflöten, Taster 6 × 6, Halteklammer BHX1-2032-PC und 1206-Kondensator im Lochraster. Diode und Befestigungslöcher kommen aus den Standardbibliotheken von KiCad.

Neu erzeugen (KiCad mit Python-Modul `pcbnew` nötig):

```sh
python3 tools/gen_kicad_libs.py
python3 tools/gen_schematic.py
python3 tools/gen_pcb.py
python3 tools/gen_aufbauplan.py
```
