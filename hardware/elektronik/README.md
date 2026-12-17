# Elektronik der Satzball-Fernbedienung

Kleine Bluetooth-Fernbedienung zum Anklippen (T-Shirt, Hose) mit **zwei Tasten**, **Knopfzelle CR1632** und **ohne Ein/Aus-Schalter**. Sie meldet sich am Tablet als Bluetooth-Tastatur (BLE-HID) und sendet die Tasten, die Satzball schon versteht.

Flacher, kurzer Aufbau auf einer Lochrasterplatine mit 12 × 15 Löchern (30,5 × 38,1 mm): oben rechts der XIAO quer und flach aufgelötet (USB-C rechts), darunter die Knopfzelle in einer flachen Halteklammer, am linken Rand übereinander die beiden 6×6-mm-Taster (die obere Taste neben dem XIAO, die untere neben der Zelle). Alles sitzt auf der Oberseite, nichts ist höher als ca. 4,5 mm über der Platine. Die Zelle wird zur unteren Stirnseite herausgeschoben. Die kleinen Taster liegen unter großen Gehäusetasten (obere und untere Hälfte).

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
| BT1 | 1 | Halteklammer **Keystone 2897** (THT, 3,4 mm hoch, für 16 mm) + Zelle **CR1632** | Werkzeuglos: Zelle unter die Haltezunge schieben. Der Minuskontakt ist eine 4 × 4 mm große Fläche auf der Platine, siehe Aufbau. Pinabstand und -lage stammen aus dem Katalog, bitte am Muster prüfen. |
| D1 | 1 | Schottky-Diode **BAT85** (DO-35) | Schützt die Zelle, wenn USB steckt |
| C1 | 1 | Keramikkondensator **100 µF, 6,3 V, X5R, Bauform 1206** | Puffer für Funk-Stromspitzen; quer über zwei Lötaugen gelötet |
| – | 1 | Lochrasterplatine 2,54 mm, **beidseitig, durchkontaktiert** | auf 12 × 15 Löcher zuschneiden. Beidseitig, damit die Minusfläche oben angelötet werden kann. |
| – | – | verzinntes Kupfer- oder Messingblech ca. 0,2 mm, 4 × 4 mm | Minuskontakt der Knopfzelle |
| – | – | Silberdraht 0,5 mm, Kaptonband | Drahtstifte für den XIAO, Brücken auf der Lötseite, Isolierung unter dem XIAO |
| – | 1 | Schraube M2 (optional) | Befestigung |

Kein Schalter, keine Widerstände, keine LED: Die Taster nutzen die internen Pull-ups des nRF52840, als Anzeige dient die RGB-LED auf dem XIAO.

## Stromversorgung mit Knopfzelle

Die CR1632 speist über die Schottky-Diode D1 **direkt den 3V3-Pin** des XIAO. Der Spannungsregler und der Akku-Lader auf dem XIAO werden so umgangen, der nRF52840 läuft direkt mit der Zellspannung minus ca. 0,2–0,4 V (also etwa 2,6–2,8 V bei frischer Zelle; der Chip arbeitet ab 1,7 V).

- **Warum die Diode:** Steckt USB (zum Flashen), erzeugt der Regler des XIAO 3,3 V am 3V3-Pin. Ohne Diode würde dieser Strom in die Knopfzelle fließen, und Lithium-Knopfzellen darf man nicht laden. D1 sperrt dann. Flashen mit eingelegter Zelle ist dadurch unbedenklich.
- **BAT+/BAT− des XIAO bleiben frei.** Eine Knopfzelle dort würde vom Onboard-Lader geladen.
- **C1 (100 µF)**: Eine CR1632 hat einige 10 Ω Innenwiderstand (eher mehr als eine CR2032). Bei Funk-Stromspitzen (ca. 5–15 mA) bricht ihre Spannung ein; C1 überbrückt das. Ein Keramikkondensator hat praktisch keinen Leckstrom (ein normaler Elko hätte mehrere µA, das wäre im Schlaf mehr als der Chip selbst).
- Den Akkumessteiler des XIAO (P0.31/P0.14) braucht es nicht mehr; die Firmware misst VDD intern.

## Pinbelegung

| Signal | XIAO-Pin | nRF52840 | Lochraster | Anschluss |
|---|---|---|---|---|
| Taste OBEN | D2 | P0.28 | I1 | SW1 gegen GND, interner Pull-up |
| Taste UNTEN | D9 | P1.14 | G7 | SW2 gegen GND, interner Pull-up |
| Versorgung | 3V3 | VDD | I7 | von der Zelle über D1 |
| GND | GND | – | J7 | Zelle −, Taster, C1 |
| LED | intern | RGB-LED des XIAO | – | Statusanzeige |

„Oben“ und „unten“ gelten in Draufsicht mit der USB-Buchse rechts: Die obere Taste sitzt neben dem XIAO, die untere neben der Knopfzelle. Welche Taste welchen Punkt zählt (und dass beide gleichzeitig „Rückgängig“ bedeuten), legt die Firmware fest. Alle übrigen Pins (D0, D1, D3–D8, D10, 5V, BAT±) bleiben frei.

## Ohne Schalter: Tiefschlaf

Nach einer Weile ohne Tastendruck geht der nRF52840 in **System OFF**. Nur die Pegelüberwachung (GPIO-SENSE) von D2 und D9 bleibt aktiv; ein Tastendruck weckt den Chip mit einem Neustart, danach verbindet er sich wieder mit dem Tablet (typisch 1–3 s).

Am Akku-Pad gespeist braucht der XIAO nRF52840 in System OFF etwa **2,4 µA** ([Messung im Seeed-Forum](https://forum.seeedstudio.com/t/sleep-current-of-xiao-nrf52840-deep-sleep-vs-light-sleep/271841)), darin ist der Regler schon enthalten. Über 3V3 gespeist sollte es eher weniger sein. Ob ein Rückstrom in den ungenutzten Regler fließt, ist nicht dokumentiert, also bitte am fertigen Aufbau messen.

Grobe Rechnung für eine CR1632 (ca. 140 mAh, bei Funkbetrieb nutzbar eher 80–110 mAh):

| Zustand | Strom (geschätzt) | Laufzeit |
|---|---|---|
| Tiefschlaf | 2–3 µA | mehrere Jahre |
| verbunden, ohne Tastendruck | 30–300 µA, je nach Verbindungsintervall | ca. 300–3000 Spielstunden |

Bei zwei Spielabenden pro Woche sind das etwa 1 bis 2 Jahre pro Zelle.

Die Spanne bei „verbunden“ hängt vor allem von Verbindungsintervall und Slave-Latenz ab, die die Firmware einstellt. Messen lohnt sich.

## Aufbau

Lochbezeichnungen wie im Aufbauplan: Spalten A–L von links nach rechts, Reihen 1–15 von oben nach unten, Blick auf die Bestückungsseite, USB-C rechts.

1. Platine auf 12 × 15 Löcher zuschneiden. Befestigung: **D15** auf 2,2 mm aufbohren. Die Pins der Halteklammer kommen in **E11** und **L11**; falls sie nicht passen, diese Löcher aufbohren (Lage am Muster prüfen).
2. **Minuskontakt**: Blech 4 × 4 mm auf der Oberseite flach auflöten, Mitte bei x 20,32 / y 26,67 mm (ab der oberen linken Ecke, also zwischen H11 und I11), so dass es das Loch I11 überdeckt. Durch I11 einen Draht nach unten führen. Es muss eben sein, die Zelle liegt direkt darauf.
3. **D1 und C1**: D1 liegend von D8 (Kathode, Ring) nach D11 (Anode). C1 (1206) senkrecht über B8 und B9 löten.
4. **Taster**: SW1 in A2, C2, A5, C5; SW2 in A11, C11, A14, C14. Die Beine (6,5 × 4,5 mm) leicht auf 7,62 × 5,08 mm aufbiegen. Verdrahtet werden A5/C5 und A11/C11, die anderen Beine nur mechanisch.
5. **XIAO flach auflöten**: Die Fläche E1–K7 mit Kaptonband abkleben (unter dem XIAO liegen Testpunkte). XIAO auflegen, USB-C nach rechts, Oberkante bündig mit der Platinenkante, so dass seine Randkontakte über E1–K1 und E7–K7 liegen. Durch jeden benötigten Kontakt einen kurzen Silberdraht stecken, oben am XIAO und unten an der Platine verlöten: mindestens **I1 (D2), G7 (D9), I7 (3V3), J7 (GND)**, zur mechanischen Stabilität am besten alle 14. Prüfen: D0 liegt bei K1, 5V bei K7.
6. **Halteklammer**: Pins in E11 (Plus) und L11 (nur mechanisch), Klammer flach aufsetzen, unten verlöten. Die Zelle wird von unten (zur Unterkante hin) eingeschoben. Bitte am Muster prüfen, ob die Minusfläche mittig unter der Zelle liegt.
7. **Brücken auf der Lötseite** (siehe Aufbauplan):
   - Taste OBEN: A5 → A3 → I3 → I1 (D2)
   - Taste UNTEN: A11 → A6 → G6 → G7 (D9)
   - GND: C5 (SW1) → J5 → J7 (GND) → J11 → I11 (Minusfläche); C11 (SW2) → C12 → I12 → I11; B9 (C1) → C9 → C11
   - 3V3: I7 → I8 → D8 (Kathode D1) → B8 (C1)
   - Zelle +: D11 (Anode D1) → E11 (Halteklammer)
   Drahtenden und Lötstellen unten flach halten, höchstens 1,2 mm.
8. Messen ohne Zelle: zwischen I1 und J7 nur bei gedrückter oberer Taste Durchgang, zwischen G7 und J7 nur bei gedrückter unterer. Diode: Durchlass von E11 nach I7, Sperre zurück. Kein Durchgang zwischen Halteklammer und Minusfläche.
9. Zelle einschieben (Plus nach oben, zur Klammer), flashen (USB darf stecken), testen, dann ins Gehäuse.

## KiCad-Dateien

- `satzball-fernbedienung.kicad_sch`: Schaltplan.
- `satzball-fernbedienung.kicad_pcb`: die Lochrasterplatine. Jedes Loch liegt im 2,54-mm-Raster (Lochraster als Zeichnung auf Dwgs.User), Leiterbahnen auf B.Cu stehen für die Drahtbrücken. Die Minusfläche des Halters ist als Kupferfläche auf F.Cu dargestellt, der Draht durch I11 als Via. Die DRC meldet nur erwartbare Punkte: Die Courtyards von Halteklammer, XIAO, D1 und Befestigungsloch berühren sich, weil die Umrisse rechteckig angenähert sind.
- `satzball.kicad_sym`, `satzball.pretty/`: XIAO-Symbol mit nRF-Pinnamen, XIAO-Footprint für flaches Auflöten, Taster 6 × 6, Halteklammer Keystone 2897 und 1206-Kondensator im Lochraster. Diode und Befestigungslöcher kommen aus den Standardbibliotheken von KiCad.

Neu erzeugen (KiCad mit Python-Modul `pcbnew` nötig):

```sh
python3 tools/gen_kicad_libs.py
python3 tools/gen_schematic.py
python3 tools/gen_pcb.py
python3 tools/gen_aufbauplan.py
```
