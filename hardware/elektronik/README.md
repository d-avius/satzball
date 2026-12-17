# Elektronik der Satzball-Fernbedienung

Kleine Bluetooth-Fernbedienung zum Anklippen (T-Shirt, Hose) mit **zwei Tasten**, **Knopfzelle CR2032** und **ohne Ein/Aus-Schalter**. Sie meldet sich am Tablet als Bluetooth-Tastatur (BLE-HID) und sendet die Tasten, die Satzball schon versteht.

Kompakter Aufbau auf einer Lochrasterplatine mit 12 × 13 Löchern (30,5 × 33,0 mm). Oben: der XIAO quer und flach aufgeklebt (USB-C rechts), links oben und links unten die beiden 6×6-mm-Taster. **Unten: die Knopfzelle in einer Halteklammer**, sie wird zur Oberkante herausgeschoben. Oben ist nichts höher als ca. 4,5 mm, unten ca. 4,4 mm. Das Gehäuse wird dadurch etwa 34,5 × 37 × 15 mm (zum Vergleich: Zelle neben dem XIAO wären 34,5 × 42 × 12 mm).

Damit die Zelle unten flach aufliegen kann, gehen unter ihr **keine Lötstellen und keine Brücken** durch: Der XIAO wird nicht durchgesteckt, sondern über kurze isolierte Drähte an seinen Randkontakten angeschlossen, und alle Brücken auf der Lötseite laufen außen um die Zelle herum.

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
| U1 | 1 | **Seeed Studio XIAO nRF52840** (ohne „Sense“), **ohne Stiftleiste** | BLE 5, USB-C. Flach auf die Platine geklebt, Anschluss an den Randkontakten. |
| SW1, SW2 | 2 | Kurzhubtaster **6 × 6 mm THT, 4,3 mm hoch** | z. B. C&K PTS636 SP43 oder baugleich. Nur zwei Beine werden eingelötet. |
| BT1 | 1 | Halteklammer **MPD BHX1-2032-PC** (THT, 4,16 mm hoch) + Zelle **CR2032** | [Datenblatt](https://memoryprotectiondevices.com/datasheets/BHX1-2032-PC/BHX1-2032-PC-datasheet.pdf). Sitzt auf der Unterseite. Der Minuskontakt ist ein Blech auf der Platine, siehe Aufbau. |
| D1 | 1 | Schottky-Diode **BAT85** (DO-35) | Schützt die Zelle, wenn USB steckt |
| C1 | 1 | Keramikkondensator **100 µF, 6,3 V, X5R, Bauform 1206** | Puffer für Funk-Stromspitzen; quer über zwei Lötaugen gelötet |
| – | 1 | Lochrasterplatine 2,54 mm, **beidseitig, durchkontaktiert** | auf 12 × 13 Löcher zuschneiden |
| – | – | verzinntes Kupfer- oder Messingblech ca. 0,2 mm | Minuskontakt: 5 × 5 mm mit 2 mm breiter, 3,6 mm langer Lasche (Form im Aufbauplan) |
| – | – | Kupferlackdraht oder dünne isolierte Litze, Silberdraht 0,5 mm, doppelseitiges Klebeband oder Kaptonband | isolierte Drähte oben, blanke Brücken unten, XIAO aufkleben |

Kein Schalter, keine Widerstände, keine LED: Die Taster nutzen die internen Pull-ups des nRF52840, als Anzeige dient die RGB-LED auf dem XIAO.

## Stromversorgung mit Knopfzelle

Die CR2032 speist über die Schottky-Diode D1 **direkt den 3V3-Pin** des XIAO. Der Spannungsregler und der Akku-Lader auf dem XIAO werden so umgangen, der nRF52840 läuft direkt mit der Zellspannung minus ca. 0,2–0,4 V (also etwa 2,6–2,8 V bei frischer Zelle; der Chip arbeitet ab 1,7 V).

- **Warum die Diode:** Steckt USB (zum Flashen), erzeugt der Regler des XIAO 3,3 V am 3V3-Pin. Ohne Diode würde dieser Strom in die Knopfzelle fließen, und Lithium-Knopfzellen darf man nicht laden. D1 sperrt dann. Flashen mit eingelegter Zelle ist dadurch unbedenklich.
- **BAT+/BAT− des XIAO bleiben frei.** Eine Knopfzelle dort würde vom Onboard-Lader geladen.
- **C1 (100 µF)**: Eine CR2032 hat einige 10 Ω Innenwiderstand. Bei Funk-Stromspitzen (ca. 5–15 mA) bricht ihre Spannung ein; C1 überbrückt das. Ein Keramikkondensator hat praktisch keinen Leckstrom (ein normaler Elko hätte mehrere µA, das wäre im Schlaf mehr als der Chip selbst).
- Den Akkumessteiler des XIAO (P0.31/P0.14) braucht es nicht mehr; die Firmware misst VDD intern.

## Pinbelegung

| Signal | XIAO-Pin | nRF52840 | Anschluss |
|---|---|---|---|
| Taste OBEN | **D7** | **P1.12** | SW1 gegen GND, interner Pull-up |
| Taste UNTEN | **D8** | **P1.13** | SW2 gegen GND, interner Pull-up |
| Versorgung | 3V3 | VDD | von der Zelle über D1 |
| GND | GND | – | Zelle −, Taster, C1 |
| LED | intern | RGB-LED des XIAO | Statusanzeige |

Die Tasten liegen jetzt an D7/D8 (vorher D2/D9), weil nur die untere Kontaktreihe des XIAO von der Platine aus erreichbar ist. „Oben“ und „unten“ gelten in Draufsicht mit der USB-Buchse rechts. Welche Taste welchen Punkt zählt (und dass beide gleichzeitig „Rückgängig“ bedeuten), legt die Firmware fest. Alle übrigen Pins bleiben frei.

## Ohne Schalter: Tiefschlaf

Nach einer Weile ohne Tastendruck geht der nRF52840 in **System OFF**. Nur die Pegelüberwachung (GPIO-SENSE) von D7 und D8 bleibt aktiv; ein Tastendruck weckt den Chip mit einem Neustart, danach verbindet er sich wieder mit dem Tablet (typisch 1–3 s).

Am Akku-Pad gespeist braucht der XIAO nRF52840 in System OFF etwa **2,4 µA** ([Messung im Seeed-Forum](https://forum.seeedstudio.com/t/sleep-current-of-xiao-nrf52840-deep-sleep-vs-light-sleep/271841)), darin ist der Regler schon enthalten. Über 3V3 gespeist sollte es eher weniger sein. Ob ein Rückstrom in den ungenutzten Regler fließt, ist nicht dokumentiert, also bitte am fertigen Aufbau messen.

Grobe Rechnung für eine CR2032 (ca. 220 mAh, bei Funkbetrieb nutzbar eher 150–180 mAh):

| Zustand | Strom (geschätzt) | Laufzeit |
|---|---|---|
| Tiefschlaf | 2–3 µA | mehrere Jahre, praktisch Lagerfähigkeit der Zelle |
| verbunden, ohne Tastendruck | 30–300 µA, je nach Verbindungsintervall | ca. 500–5000 Spielstunden |

Bei zwei Spielabenden pro Woche sind das etwa 1,5 bis 3,5 Jahre pro Zelle.

Die Spanne bei „verbunden“ hängt vor allem von Verbindungsintervall und Slave-Latenz ab, die die Firmware einstellt. Messen lohnt sich.

## Aufbau

Lochbezeichnungen wie im Aufbauplan: Spalten A–L von links nach rechts, Reihen 1–13 von oben nach unten, Blick auf die Bestückungsseite (Oberseite), USB-C rechts. Maße ab der oberen linken Ecke.

1. Platine auf 12 × 13 Löcher zuschneiden. Für die Pins der Halteklammer zwei eigene Löcher **2,1 mm** bohren: bei x 4,21 / y 19,64 (knapp rechts unter B8) und bei x 28,81 / y 19,64 (knapp links unter L8). Lage am Muster prüfen (Pinabstand 24,6 mm laut Datenblatt).
2. **Minusblech** auf der Unterseite: 5 × 5 mm mit einer 2 mm breiten, 3,6 mm langen Lasche nach unten. Quadrat mittig unter G6 (x 16,51 / y 13,97), die Lasche reicht bis über G8. Flach auflöten (auch auf die Lötaugen darunter). Durch G8 einen Draht nach oben führen, unten bündig abschneiden. Es muss eben sein, die Zelle liegt direkt darauf.
3. **Taster**: Beine auf 7,62 × 5,08 mm aufbiegen. Bei jedem Taster die beiden Beine einer Seite abknipsen, so dass nur zwei Beine übereinander bleiben, die geschaltet werden (Abstand 5,08 mm, nicht die intern verbundenen). SW1 mit diesen Beinen in A1 und A3, SW2 in A11 und A13, Körper jeweils nach rechts. Am Muster prüfen, ob A1–A3 nur beim Drücken Durchgang hat.
4. **XIAO**: Die Fläche E1–K7 mit Kaptonband abkleben, XIAO mit doppelseitigem Klebeband flach aufkleben, USB-C nach rechts, Oberkante bündig mit der Platine. Prüfen: die untere Kontaktreihe ist D7, D8, D9, D10, 3V3, GND, 5V (von links nach rechts).
5. **D1 und C1** auf der Oberseite: D1 liegend von I13 (Kathode, Ring) nach L13 (Anode). C1 (1206) waagerecht über J12 (GND) und K12 (3V3).
6. **Halteklammer** von unten einsetzen, Pins oben verlöten. Die offene Seite zeigt zur Oberkante, die Zelle wird nach oben herausgeschoben.
7. **Isolierte Drähte auf der Oberseite** (an den Randkontakten des XIAO anlöten, durch das Loch stecken und unten verlöten):
   - Taste OBEN: D7 → E8 → C8 → B7 (durch B7 nach unten)
   - Taste UNTEN: D8 → F13 (durch F13 nach unten)
   - GND: Kontakt GND → J12 (C1); Draht vom Minusblech G8 → G12 (durch G12 nach unten)
   - 3V3: Kontakt 3V3 → I13 (Kathode D1)
   - Zelle +: L13 (Anode D1) → L10 → rechter Halter-Pin
8. **Brücken auf der Lötseite**, nur außen um die Zelle herum:
   - Taste OBEN: B7 → B1 → A1 (SW1)
   - GND: A3 (SW1) → A12 → J12 (C1); A11 (SW2) und G12 liegen auf dieser Brücke
   - Taste UNTEN: F13 → A13 (SW2)
   - 3V3: I13 (D1) → K13 → K12 (C1)
   Drahtenden und Lötstellen unten flach halten, höchstens 1,2 mm. Innerhalb der Zelle und auf ihrem Weg zur Oberkante darf unten nichts überstehen außer dem Minusblech; zur Sicherheit diese Fläche (bis auf das Blech) mit Kaptonband abdecken.
9. Messen ohne Zelle: zwischen B7 und J12 nur bei gedrückter oberer Taste Durchgang, zwischen F13 und J12 nur bei gedrückter unterer. Diode: Durchlass von L13 nach I13, Sperre zurück. Kein Durchgang zwischen Halteklammer und Minusblech.
10. Zelle einschieben (Minus zur Platine, Plus zur Klammer), flashen (USB darf stecken), testen, dann ins Gehäuse.

## KiCad-Dateien

- `satzball-fernbedienung.kicad_sch`: Schaltplan.
- `satzball-fernbedienung.kicad_pcb`: die Lochrasterplatine. Jedes Loch liegt im 2,54-mm-Raster (Lochraster als Zeichnung auf Dwgs.User). Leiterbahnen auf F.Cu stehen für die isolierten Drähte oben, auf B.Cu für die blanken Brücken unten, Vias für Drähte durch ein Loch. Die Halteklammer liegt als Footprint mit Minusfläche auf B.Cu vor. Die DRC meldet nur erwartbare Punkte (Courtyards von SW1 und XIAO berühren sich, Diode aus der Standardbibliothek).
- `satzball.kicad_sym`, `satzball.pretty/`: XIAO-Symbol mit nRF-Pinnamen, XIAO-Footprint mit Randkontakten, Taster 6 × 6 mit zwei Beinen, Halteklammer BHX1-2032-PC für die Unterseite und 1206-Kondensator im Lochraster. Die Diode kommt aus der Standardbibliothek von KiCad.

Neu erzeugen (KiCad mit Python-Modul `pcbnew` nötig):

```sh
python3 tools/gen_kicad_libs.py
python3 tools/gen_schematic.py
python3 tools/gen_pcb.py
python3 tools/gen_aufbauplan.py
```
