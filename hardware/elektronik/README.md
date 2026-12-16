# Elektronik der Satzball-Fernbedienung

Kleine Bluetooth-Fernbedienung zum Anklippen (T-Shirt, Hose) mit **zwei Tasten** und **ohne Ein/Aus-Schalter**. Sie meldet sich am Tablet als Bluetooth-Tastatur (BLE-HID) und sendet die Tasten, die Satzball schon versteht (Pfeil links/rechts, Pfeil runter = Rückgängig).

Aufbau auf einer Lochrasterplatine mit 11 × 15 Löchern (27,9 × 38,1 mm). Außer dem Mikrocontroller-Modul, zwei Tastern und dem Akku braucht es keine Bauteile.

| Datei | Inhalt |
|---|---|
| `kicad/` | KiCad-Projekt (Schaltplan, Lochraster-Belegung als Platine, eigene Symbole und Footprints). Erstellt mit KiCad 7, öffnet in 8 und 9. |
| `aufbau/aufbauplan.svg` | Aufbauplan zum Löten: Bestückung oben und Drahtbrücken unten (gespiegelt) |
| `aufbau/schaltplan.pdf` | Schaltplan zum Ausdrucken |
| `MASSE.md` | Abmessungen und Positionen für das Gehäuse |
| `tools/` | Python-Skripte, die die KiCad-Dateien und den Aufbauplan erzeugen (bei Änderungen dort ändern und neu erzeugen) |

![Aufbauplan](aufbau/aufbauplan.svg)

## Bauteile

| Anz. | Bauteil | Hinweis |
|---|---|---|
| 1 | **Seeed Studio XIAO nRF52840** (ohne „Sense“) | BLE 5, USB-C, eingebauter LiPo-Lader, Akku-Messteiler. Am besten die Variante mit vorgelöteter Stiftleiste, sonst 2 × 7 Stiftleiste 2,54 mm mit 2,5-mm-Kunststoffträger. |
| 2 | Kurzhubtaster 12 × 12 mm THT, Höhe 7,3 mm | z. B. Omron B3F-4055 oder baugleich, mit passender Tasterkappe (rund oder eckig). Große Taster lassen sich blind treffen. |
| 1 | LiPo 3,7 V **402535** (4 × 25 × 35 mm, ca. 300 mAh) | Mit eingebauter Schutzschaltung (PCM) und Anschlusskabeln. Kleiner geht auch (z. B. 402030, ca. 180 mAh). |
| 1 | Lochrasterplatine 2,54 mm, einseitig mit Lötaugen | auf 11 × 15 Löcher zuschneiden |
| – | Silberdraht oder blanker Kupferdraht 0,5–0,6 mm | Drahtbrücken auf der Lötseite |
| – | dünne Litze (AWG 28–30), Kaptonband | Akkuanschluss, Isolierung zwischen Lötseite und Akku |

Kein Schalter, keine Widerstände, keine LED: Die Taster nutzen die internen Pull-ups des nRF52840, als Anzeige dient die RGB-LED auf dem XIAO.

## Schaltung und Pinbelegung

| Signal | XIAO-Pin | nRF52840 | Lochraster | Anschluss |
|---|---|---|---|---|
| Taste LINKS | D0 | P0.02 | I14 | SW1 gegen GND, interner Pull-up |
| Taste RECHTS | D1 | P0.03 | I13 | SW2 gegen GND, interner Pull-up |
| GND | GND | – | C13 | gemeinsame Masse beider Taster |
| Akku + | Pad BAT+ (Unterseite) | – | – | Akku rot |
| Akku − | Pad BAT− (Unterseite) | – | – | Akku schwarz |
| Akkuspannung | intern | P0.31 (AIN7), Freigabe P0.14 | – | Onboard-Teiler, P0.14 **immer LOW** lassen |
| LED | intern | RGB-LED des XIAO | – | Statusanzeige |
| Laden | USB-C | – | – | Onboard-Lader, 50 mA oder 100 mA (P0.13) |

D2 bis D10, 3V3 und 5V bleiben frei. „Links“ und „rechts“ gelten in Draufsicht auf die Taster mit der USB-Buchse unten.

## Ohne Schalter: Tiefschlaf

Der nRF52840 geht nach einer Weile ohne Tastendruck in **System OFF**. Dort laufen weder CPU noch Funk, nur die Pegelüberwachung (GPIO-SENSE) der beiden Tasten. Ein Tastendruck zieht D0 oder D1 auf LOW und weckt den Chip mit einem Neustart. Danach verbindet er sich wieder mit dem gekoppelten Tablet (typisch 1 bis 3 Sekunden).

Gemessen werden am XIAO nRF52840 in System OFF etwa **2,4 µA** (Quelle: [Seeed-Forum](https://forum.seeedstudio.com/t/sleep-current-of-xiao-nrf52840-deep-sleep-vs-light-sleep/271841), gemessen mit Nordic PPK2 am BAT-Pad). Das Seeed-Wiki nennt unter 5 µA. Mit 300 mAh hält der Akku damit rechnerisch Jahre im Schlaf; praktisch begrenzt die Selbstentladung des LiPo (ein paar Prozent im Monat).

Damit das so bleibt, muss die Firmware vor dem Einschlafen:

- den QSPI-Flash des XIAO in Deep Power-Down schicken,
- alle unbenutzten Pins als Eingang ohne Pull lassen (keinen Ausgang auf HIGH),
- P0.14 auf LOW lassen und den ADC abschalten,
- die Pull-ups an D0/D1 aktiv lassen (sie ziehen nur Strom, solange eine Taste gedrückt ist).

Während eines Spiels bleibt die Fernbedienung verbunden, damit jeder Druck sofort ankommt. Mit langem Verbindungsintervall und Slave-Latenz liegt der Strom dann grob bei einigen zehn bis wenigen hundert µA; das reicht mit 300 mAh für viele Spielabende. Diese Zahl ist geschätzt und sollte am fertigen Aufbau gemessen werden. Unter ca. 3,4 V sollte die Firmware von sich aus schlafen gehen; die Schutzschaltung im Akku verhindert zusätzlich Tiefentladung.

Die Belegung der Tasten (z. B. beide gleichzeitig = Rückgängig) legt die Firmware fest.

## Aufbau

Lochbezeichnungen wie im Aufbauplan: Spalten A–K von links nach rechts, Reihen 1–15 von oben nach unten, Blick auf die Bestückungsseite, USB-C unten.

1. Platine auf 11 × 15 Löcher zuschneiden, Kanten entgraten.
2. **Akkukabel an den XIAO**: Zwei kurze Litzen (ca. 6 cm) an die Pads BAT+ und BAT− auf der Unterseite des XIAO löten, flach anlegen. Das muss vor dem Einlöten passieren, weil die Pads danach zur Platine zeigen.
3. **XIAO einsetzen**: Stiftleisten mit 2,5-mm-Kunststoffträger, linke Reihe in C8–C14, rechte Reihe in I8–I14, Bauteile und USB-C nach oben, USB-C zeigt zur Unterkante. Die Akkulitzen durch das freie Loch **F12** nach unten führen. Stifte auf der Lötseite verlöten und kürzen.
4. **Taster** einsetzen: SW1 in B1, D1, B6, D6; SW2 in H1, J1, H6, J6. Die Beine sind 12,5 × 5,0 mm, das Raster 12,7 × 5,08 mm: leicht nachbiegen. Alle vier Beine verlöten, auch die oberen (nur mechanisch).
5. **Drahtbrücken** auf der Lötseite (siehe Aufbauplan):
   - TASTE_LINKS: B6 → B15 → I15 → I14 (D0)
   - TASTE_RECHTS: J6 → J13 → I13 (D1)
   - GND: D6 → D13 → C13 (GND)
   - GND: H6 → H7 → D7 (trifft dort auf die erste GND-Brücke)
6. Mit dem Multimeter prüfen: zwischen I14 und C13 nur bei gedrückter linker Taste Durchgang, zwischen I13 und C13 nur bei gedrückter rechter Taste, und kein Kurzschluss zwischen BAT+ und BAT−.
7. Lötseite mit Kaptonband abkleben, Akku darunter (mit dünnem Schaumklebeband) befestigen und die Litzen an die Akkukabel löten (rot an BAT+, schwarz an BAT−), Lötstellen mit Schrumpfschlauch isolieren.
8. Erst flashen und testen, dann ins Gehäuse.

> Vorsicht beim Akku: Die Litzen nie gleichzeitig blank aneinander kommen lassen, und den XIAO beim Löten der BAT-Pads nicht am USB hängen lassen.

## KiCad-Dateien

- `satzball-fernbedienung.kicad_sch`: Schaltplan. Der Akku ist als „nicht auf der Platine“ markiert, weil er direkt an den XIAO-Pads hängt.
- `satzball-fernbedienung.kicad_pcb`: die Lochrasterplatine. Jedes Loch liegt im 2,54-mm-Raster (Lochraster als Zeichnung auf Dwgs.User), Leiterbahnen auf B.Cu stehen für die Drahtbrücken. Die DRC meldet eine offene Verbindung zum Pad BAT− des XIAO: Die ist im XIAO selbst mit GND verbunden und bleibt absichtlich offen.
- `satzball.kicad_sym`, `satzball.pretty/`: XIAO-Symbol mit nRF-Pinnamen, XIAO-Footprint für Stiftleisten, Taster 12 × 12 im Lochraster.

Neu erzeugen (KiCad mit Python-Modul `pcbnew` nötig):

```sh
python3 tools/gen_kicad_libs.py
python3 tools/gen_schematic.py
python3 tools/gen_pcb.py
python3 tools/gen_aufbauplan.py
```
