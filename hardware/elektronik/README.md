# Elektronik der Satzball-Fernbedienung

Kleine Bluetooth-Fernbedienung zum Anklippen (T-Shirt, Hose) mit **zwei Tasten**, **Knopfzelle CR2032** und **ohne Ein/Aus-Schalter**. Sie meldet sich am Tablet als Bluetooth-Tastatur (BLE-HID) und sendet die Tasten, die Satzball schon versteht.

Aufbau auf einer Lochrasterplatine mit 9 × 19 Löchern (22,9 × 48,3 mm): oben eine Taste, in der Mitte der XIAO quer (USB-C rechts), unten die zweite Taste. Der Knopfzellenhalter sitzt auf der Unterseite. So können die Tasten fast die ganze Breite der Fernbedienung nutzen.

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
| U1 | 1 | **Seeed Studio XIAO nRF52840** (ohne „Sense“) | BLE 5, USB-C. Mit 2 × 7 Stiftleiste 2,54 mm, 2,5-mm-Kunststoffträger (oder vorgelötet). |
| SW1, SW2 | 2 | Kurzhubtaster 12 × 12 mm THT, Höhe 7,3 mm | z. B. Omron B3F-4055 oder baugleich. Darauf sitzt eine große Gehäusetaste. |
| BT1 | 1 | Knopfzellenhalter **Keystone 103** (THT, 20 mm) + Zelle CR2032 | Auf der Lötseite. Gleiches Lochbild: Keystone 106. |
| D1 | 1 | Schottky-Diode **BAT85** (DO-35) | Schützt die Zelle, wenn USB steckt |
| C1 | 1 | Keramikkondensator **100 µF, 6,3 V, X5R, Bauform 1206** | Puffer für Funk-Stromspitzen; quer über zwei Lötaugen gelötet |
| – | 1 | Lochrasterplatine 2,54 mm, einseitig mit Lötaugen | auf 9 × 19 Löcher zuschneiden |
| – | – | isolierter Draht (Fädeldraht oder Kupferlackdraht 0,2–0,3 mm), Kaptonband | Brücken auf der Lötseite, unter dem Batteriehalter |
| – | 4 | Schrauben M2 (optional) | Befestigung in den Ecklöchern |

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
| Taste OBEN | D2 | P0.28 | F7 | SW1 gegen GND, interner Pull-up |
| Taste UNTEN | D9 | P1.14 | D13 | SW2 gegen GND, interner Pull-up |
| Versorgung | 3V3 | VDD | F13 | von der Zelle über D1 |
| GND | GND | – | G13 | Zelle −, Taster, C1 |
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

Lochbezeichnungen wie im Aufbauplan: Spalten A–I von links nach rechts, Reihen 1–19 von oben nach unten, Blick auf die Bestückungsseite, USB-C rechts.

1. Platine auf 9 × 19 Löcher zuschneiden. Die Löcher **E6 und E14** (Halter-Pins) auf 1,5 mm aufbohren, für die Befestigung **A2, I2, A18, I18** auf 2,2 mm.
2. **Unter dem XIAO zuerst**: D1 liegend von E9 (Kathode, Ring) nach H9 (Anode). C1 (1206) auf der Oberseite quer über die Lötaugen F12 und G12 löten. Beide sind flacher als die 2,5 mm unter dem XIAO.
3. **XIAO**: Stiftleisten mit 2,5-mm-Kunststoffträger, obere Reihe in B7–H7, untere Reihe in B13–H13, Bauteile nach oben, **USB-C zeigt nach rechts**. Prüfen: D0 liegt bei H7, GND bei G13.
4. **Taster**: SW1 in D1, F1, D6, F6; SW2 in D14, F14, D19, F19. Die Beine sind 12,5 × 5,0 mm, das Raster 12,7 × 5,08 mm: leicht nachbiegen. Alle Beine verlöten, die äußeren (Reihe 1 und 19) nur mechanisch.
5. **Brücken auf der Lötseite** mit isoliertem Draht (siehe Aufbauplan):
   - Taste OBEN: F6 → F7 (D2)
   - Taste UNTEN: D14 → D13 (D9)
   - Zelle +: E6 → E5 → I5 → I9 → H9 (Anode D1)
   - 3V3: E9 (Kathode D1) → E12 → F12 (C1) → F13 (3V3)
   - GND: D6 → D5 → A5 → A15 → E15 → E14 (Zelle −) → F14 → G14 → G13 (GND), und G12 (C1) → G13
6. Lötseite mit Kaptonband abdecken, nur E6 und E14 frei lassen.
7. **Knopfzellenhalter** von unten einsetzen: Plus-Kontakt (Klammer) in E6, Minus-Kontakt (unter der Zelle) in E14, auf der Oberseite verlöten und die Pins kurz abschneiden (sie liegen dicht an den Tastern).
8. Messen ohne Zelle: zwischen F7 und G13 nur bei gedrückter oberer Taste Durchgang, zwischen D13 und G13 nur bei gedrückter unterer Taste. Diode: Durchlass von E6 nach F13, Sperre zurück.
9. Zelle einlegen, flashen (USB darf dabei stecken), testen, dann ins Gehäuse.

## KiCad-Dateien

- `satzball-fernbedienung.kicad_sch`: Schaltplan.
- `satzball-fernbedienung.kicad_pcb`: die Lochrasterplatine. Jedes Loch liegt im 2,54-mm-Raster (Lochraster als Zeichnung auf Dwgs.User), Leiterbahnen auf B.Cu stehen für die Drahtbrücken. Die DRC meldet erwartbare Punkte: D1 und C1 liegen unter dem XIAO (Courtyards überlappen), und die Halter-Pins liegen 0,19 mm näher an den Taster-Lötaugen als die Standardregel.
- `satzball.kicad_sym`, `satzball.pretty/`: XIAO-Symbol mit nRF-Pinnamen, XIAO-Footprint für Stiftleisten, Taster 12 × 12 und 1206-Kondensator im Lochraster. Halter, Diode und Befestigungslöcher kommen aus den Standardbibliotheken von KiCad.

Neu erzeugen (KiCad mit Python-Modul `pcbnew` nötig):

```sh
python3 tools/gen_kicad_libs.py
python3 tools/gen_schematic.py
python3 tools/gen_pcb.py
python3 tools/gen_aufbauplan.py
```
