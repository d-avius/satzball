# Variante E73 mit Platine

Statt der freien Verdrahtung kommt eine kleine zweilagige Platine (21,7 × 24,7 × 0,8 mm) ins Gehäuse. Sie ersetzt den Zwischenboden und liegt direkt auf der Knopfzelle. Das E73-Modul wird mit seinen Randkontakten direkt aufgelötet, es gibt keine feinen Drähte mehr. Schaltung, Pins und Firmware sind dieselben wie bei der frei verdrahteten Variante ([`../README.md`](../README.md)).

![Platine](platine.png)

## Aufbau

- **Oberseite:** E73-Modul rechts (Antenne oben, darunter kein Kupfer), die zwei 6×6-Taster links übereinander, LED (0805) und R1 dazwischen, C1 unter dem Modul. Unten rechts liegen die Testpunkte **IO** (SWDIO), **CK** (SWDCLK) und **+** (VBAT), außerdem das Minuspad, das gleichzeitig als **GND** zum Programmieren dient.
- **Unterseite:** Die ganze Fläche ist Plus (VBAT) und mit Lötstopplack bedeckt. In der Mitte liegt ein freies rundes Pad (Ø 10 mm): Die Minusfeder im Boden drückt die CR2032 mit dem Becher (Plus) von unten dagegen. Damit entfällt die Plusfeder. Unter der Zelle verläuft keine Signalleitung, nur Plus. Selbst wenn der Lack dort verkratzt, kann also nichts kurzschließen.
- **Minus:** Der Messingstreifen liegt wie bisher in der Nut im Fachboden und steigt im Schlitz rechts nach oben. An dieser Stelle hat die Platine eine Kerbe. Oben wird die Lasche nach links auf das Minuspad umgebogen und festgelötet. Ein Stift im Deckel drückt zusätzlich darauf.
- **Taster:** Dieselben DTS-61K (THT) wie bisher. Die Beine werden auf ca. 2 mm gekürzt, flach nach außen gebogen und auf die Pads gelötet. Löcher durch die Platine wären über der Zelle nicht möglich. Angeschlossen ist jeweils das diagonal gegenüberliegende Beinpaar, so schaltet der Taster immer, egal welche Beine intern verbunden sind.
- **Modulpads:** Die Platine hat Pads nur an den Randkontakten des Moduls. Die Innenpads auf der Modulunterseite liegen auf Lötstopplack. Die Pads 11 und 13 (XL1/XL2, nicht benutzt) fehlen absichtlich, dort läuft eine GND-Verbindung unter dem Modul durch.

| Netz | Modulpad | Platine |
|---|---|---|
| TASTE_OBEN | 4 (P0.28) | SW1, äußeres linkes Bein |
| TASTE_UNTEN | 6 (P1.13) | SW2, äußeres linkes Bein |
| LED_A | 7 (P0.02) | D1 Anode, D1 Kathode → R1 1 kΩ → GND |
| GND | 5, 21 | Taster (inneres rechtes Bein), R1, C1, Minuspad |
| VBAT | 19 (VDD), 23 (VDDH) | Durchkontaktierungen zur Plusfläche unten, C1, Testpunkt + |
| SWDIO / SWDCLK | 37 / 39 | unten am rechten Rand (außerhalb der Zelle) zu den Testpunkten IO / CK |

## Gehäuse

Gleiches Gehäuse, Variante `platine` in [`../gehaeuse`](../gehaeuse) (`python cadquery_export.py --platine`, Fusion-Skript: `VARIANTE = 'platine'`). Fertige STL-Dateien: [`../gehaeuse/export-platine/druck`](../gehaeuse/export-platine/druck).

- Außenmaße **25,2 × 28,2 × 13,0 mm** (0,3 mm flacher als frei verdrahtet), mit Clip 18,4 mm tief.
- Die Zelle sitzt 0,9 mm weiter links. Das Zellfach ist 3,65 mm hoch, damit die Minusfeder die Zelle gegen das Pluspad drückt.
- Tasterrahmen, LED-Ring, Modulanschlag und die Plusfeder-Tasche fallen weg. Neu ist ein dritter Niederhalter auf der Minuslasche.
- Kollisionsprüfung mit allen Teilen (Platine, Modul, Taster, LED, R1, C1, Lasche, Zelle und deren Herausziehweg): überall 0.

![Innen](../gehaeuse/export-platine/innen.png)

## Bestellen bei JLCPCB (oder PCBWay)

Datei: [`fertigung/satzball-e73-gerber.zip`](fertigung/satzball-e73-gerber.zip) hochladen. Einstellungen:

| Feld | Wert |
|---|---|
| Base Material | FR-4 |
| Layers | 2 |
| Dimensions | 21,7 × 24,7 mm (wird erkannt) |
| PCB Qty | 5 (Minimum) |
| **PCB Thickness** | **0,8 mm** (wichtig, das Gehäuse ist darauf ausgelegt) |
| Surface Finish | HASL bleifrei reicht. ENIG (vergoldet) ist für das Pluspad schöner, falls es kaum Aufpreis kostet |
| Mark on PCB (Bestellnummer) | „Specify a location“: Der Platzhalter `JLCJLCJLCJLC` liegt unter dem Modul |
| Via Covering | Tented |
| PCB Assembly | nein |

Geschätzte Kosten: ca. 2–5 $ für 5 Platinen plus ca. 9–10 $ Versand. Die 19 % MwSt. wird beim Bestellen erhoben, Zoll fällt nicht an. Insgesamt also ca. 12–15 € und ca. 1–2 Wochen Lieferzeit. Das sind Schätzwerte, kein Live-Angebot.

## Stückliste (Platinen-Variante)

| Ref. | Anz. | Bauteil | Hinweis |
|---|---|---|---|
| U1 | 1 | Ebyte E73-2G4M08S1C | wie bisher, 7,69 € |
| SW1, SW2 | 2 | DTS-61K (6 × 6 × 4,3 mm THT) | Beine kürzen und flach umbiegen |
| D1 | 1 | **LED rot, SMD 0805** | statt der 1,8-mm-LED. Bezugsquelle noch nicht geprüft (Reichelt und AliExpress führen solche LEDs) |
| R1 | 1 | 1 kΩ, SMD 0805 | Reichelt SMD-0805 1,00K |
| C1 | 1 | 100 µF 6,3 V X5R, 1206 | Reichelt GRM31CR60J107M |
| J1 | 1 | Messingstreifen 0,2 × 3,0 × ca. 22 mm | Minuskontakt, wie bisher, nur 2 mm länger für das Umbiegen |
| – | 1 | Platine (5er-Pack) | ca. 12–15 € |

Die Plusfeder, der Kupferlackdraht und die 1,8-mm-LED werden nicht mehr gebraucht.

## Löten

1. Modul ausrichten (Pad 1 oben links, Markierung „1“ auf der Platine) und mit zwei gegenüberliegenden Ecken anheften. Dann alle Randkontakte mit etwas Flussmittel verlöten. Wichtig sind 4, 5, 6, 7, 19, 21, 23, 37 und 39, die anderen halten nur mechanisch.
2. R1, D1 (Kathode links, zum Rand hin) und C1 löten.
3. Tasterbeine kürzen, flach biegen und auflöten.
4. Firmware aufspielen, solange noch keine Zelle drin ist: Pico an IO, CK, Minuspad (GND) und + (3,3 V). Anleitung: [`firmware/e73-board`](../../../firmware/e73-board/README.md).
5. Minusstreifen in die Bodennut legen, Platine einsetzen, Lasche umbiegen und auf das Minuspad löten. Dann die Zelle von unten einschieben und den Deckel aufrasten.

## Dateien

- `satzball-e73.kicad_pcb`: Platine (KiCad 7). Wird komplett von `tools/gen_pcb.py` erzeugt, Änderungen also dort machen.
- `tools/gen_pcb.py`: erzeugt Platine, DRC-Bericht (`drc.txt`), Vorschau (`platine.png`) und mit `--fertigung` die Gerber-/Bohrdaten.
- DRC: 0 Fehler, 0 offene Verbindungen. Die 11 Warnungen „library not in configuration“ entstehen nur, weil die Footprints im Skript gebaut werden.
- Einen KiCad-Schaltplan gibt es nicht. Die Schaltung steht in [`../elektronik/schaltplan.png`](../elektronik/schaltplan.png) und in der Tabelle oben.

## Offen

- Pad-Lage des E73 (Snapeda-Footprint) vor der Bestellung mit dem gelieferten Modul oder dem Ebyte-Datenblatt vergleichen.
- Nicht auf Hardware getestet. Vor allem prüfen: ob die Kontaktkraft der Minusfeder gegen das Pluspad reicht, und die Antennenreichweite.
