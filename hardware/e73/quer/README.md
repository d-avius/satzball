# Variante E73 quer: flach, Zelle neben dem Modul (CR2016)

Die flachste Variante: Zelle, Funkmodul und Taster liegen nebeneinander in **einer Ebene** auf dem Gehäuseboden, nichts ist gestapelt. Schaltung, Pins und Firmware sind dieselben wie bei den anderen E73-Varianten ([`../README.md`](../README.md)), nur die Taster sind flache SMD-Taster.

| | E73 frei verdrahtet | E73 Platine | **E73 quer** |
|---|---|---|---|
| Gehäuse ohne Clip | 25,2 × 28,2 × 13,3 mm | 25,2 × 28,2 × 13,0 mm | **42,8 × 29,4 × 6,6 mm** (6,55) |
| mit Clip (Tiefe) | 18,7 mm | 18,4 mm | **12,0 mm** |
| Zelle | CR2032 | CR2032 | **CR2016** (Ø 20 × 1,6 mm, ca. 90 mAh) |
| Tasten | Zungen 15,6 × 10 mm | dto. | **Zungen 24,5 × 10 mm** (oben/unten) |

![Vorschau](gehaeuse/export/vorschau.png)

![Innen](gehaeuse/export/innen.png)

## Aufbau

- **Links:** eine CR2016. Minus nach unten auf einer Federzunge aus Messing, die in einer schrägen Nut im Boden liegt. Plus über eine V-Feder in einer Tasche oben rechts am Zellrand. Ein 1 mm hoher Rand hält die Zelle seitlich, eine Rippe im Deckel drückt sie auf die Feder. Zum Wechseln den Deckel abhebeln und die Zelle herausheben.
- **Rechts:** Platine 18,9 × 26,1 × 0,8 mm (Bild unten), mit zwei Passstiften im Boden und dünnem doppelseitigem Klebeband fixiert. Darauf das **E73 quer**: Die Antenne zeigt zum rechten Außenrand, unter ihr ist kein Kupfer und neben ihr nichts aus Metall. Je ein **TS-1187A** (5,1 × 5,1 × 1,5 mm) sitzt über und unter dem Modul.
- **Deckel:** Links über der Zelle ist er fest. Rechts davon liegen zwei lange Federzungen (obere und untere Hälfte, je ca. 24,5 × 10 mm) mit Gelenk links und einer Nase über dem Taster. Man kann also fast überall auf die obere oder untere Hälfte drücken. Dazwischen liegt eine tastbare Leiste, über der LED ein kleines Lichtloch.
- **Höhen:** Boden mit Clip-Nut 2,2 + Innenraum 2,95 + Deckel 1,4 = **6,55 mm**. Mit der dünnen Zelle bestimmt jetzt das Modul die Höhe (Platine 0,8 + Modul 2,05). Über dem Modul ist der Deckel deshalb so dünn wie die Zungen (0,9 mm), es bleiben 0,6 mm Luft. Die Zelle (1,6 mm) liegt mit viel Reserve darunter, eine 1 mm hohe Rippe im Deckel drückt sie auf die Minusfeder.

Kollisionsprüfung (`gehaeuse/elektronik_dummy.py`): Zelle, Platine, Modul, Taster, LED, R1 und C1 berühren weder Unterteil noch Deckel (überall 0 mm³). Die drei Gehäuseteile überschneiden sich ebenfalls nicht.

![Schnitte](gehaeuse/export/schnitt.png)

## Platine

![Platine](pcb/platine.png)

- 2 Lagen, 0,8 mm. Oben Bauteile und kurze Leitungen, unten eine GND-Fläche plus wenige Leitungen (Taste UNTEN, LED, VBAT, SWD).
- Pads: **+** (oben links) und **−** (unten links) für die umgebogenen Enden der Messingfedern. **IO** und **CK** unten rechts sind die SWD-Testpunkte. GND und 3,3 V zum Programmieren greift man an − und + ab (Firmware aufspielen, bevor die Zelle drin ist).
- Pins wie gehabt: Taste OBEN an Pad 4 (P0.28), Taste UNTEN an Pad 6 (P1.13), LED über 1 kΩ an Pad 7 (P0.02), VDD/VDDH 19/23, GND 5/21, SWD 37/39. Die Firmware bleibt unverändert.
- DRC: 0 offene Verbindungen. Es gibt nur Warnungen (Bibliothekspfade, Silk) und eine Courtyard-Überlappung von LED und R1, die direkt miteinander verbunden sind.
- Erzeugt von [`pcb/tools/gen_pcb_quer.py`](pcb/tools/gen_pcb_quer.py) (KiCad 7). Mit `--fertigung` entstehen Gerber-ZIP, BOM und Bestückungsliste.

## Bestellen

[`pcb/fertigung/satzball-e73-quer-gerber.zip`](pcb/fertigung/satzball-e73-quer-gerber.zip) bei JLCPCB hochladen: 2 Lagen, **0,8 mm**, 5 Stück, HASL bleifrei, Bestellnummer „Specify a location“ (Platzhalter liegt unter dem Modul).

**Option A, selbst löten:** ca. 12–15 € inkl. Versand für 5 Platinen (Schätzung wie bei der anderen Platine). Die Kleinteile kommen dazu, siehe Stückliste.

**Option B, Kleinteile von JLCPCB bestücken lassen (empfohlen):** Alle vier Kleinteile sind bei JLCPCB „Basic Parts“, damit fallen keine Zusatzgebühren an. `jlcpcb-bom.csv` und `jlcpcb-cpl.csv` liegen in `pcb/fertigung/`. Geschätzt kommen ca. 11–13 $ dazu (Economic: Einrichtung 8,18 $, Schablone 1,53 $, Teile unter 1 $). Selbst löten musst du dann nur noch das Modul. Die Drehung der Bauteile in JLCPCBs Vorschau kontrollieren, bevor du bestellst.

## Stückliste

| Ref. | Anz. | Bauteil | Bezug |
|---|---|---|---|
| U1 | 1 | Ebyte E73-2G4M08S1C | AliExpress CDEBYTE, 7,69 € |
| SW1, SW2 | 2 | **TS-1187A-B-A-B**, SMD-Taster 5,1 × 5,1 × 1,5 mm, 1,6 N | LCSC/JLCPCB C318884 (Basic, ca. 0,02 $), auf AliExpress als „5.1x5.1x1.5 SMD tactile“ |
| D1 | 1 | LED rot 0805 | LCSC C84256 (Basic) |
| R1 | 1 | 1 kΩ 0805 | LCSC C17513 (Basic) oder Reichelt SMD-0805 1,00K |
| C1 | 1 | 100 µF 6,3 V X5R 1206 | LCSC C15008 (Basic) oder Reichelt GRM31CR60J107M |
| – | 2 | Messingstreifen 0,2 mm: Minus 3,0 × ca. 22 mm, Plus **1,5** × ca. 14 mm (nicht höher als die 1,6-mm-Zelle) | |
| BT1 | 1 | **CR2016** | Markenzelle |
| – | 1 | Platine | siehe oben |

Die Taster-Pads entsprechen dem KiCad-Footprint ALPS SKQG (4 Pads bei ±3,1 / ±1,85 mm), der üblichen Anschlussform dieser 5,1-mm-Taster. Vor der Bestellung mit dem Datenblatt des gelieferten Tasters vergleichen.

## Zelle

Seit dem 26.12. mit **einer CR2016** (vorher CR2032). Dadurch wird das Gehäuse 0,9 mm flacher (7,5 → 6,55 mm). Noch flacher geht es nur mit einem flacheren Modul, denn die Zelle ist nicht mehr das höchste Teil.

- **Laufzeit:** ca. 90 statt ca. 225 mAh, also rund 40 % der Laufzeit mit CR2032.
- **Spannungseinbruch:** Eine CR2016 hat einen höheren Innenwiderstand. Beim Senden (einige mA für Millisekunden) puffert C1 (100 µF). Wenn die Batteriewarnung zu früh kommt, die Schwellen in `firmware/satzball-remote/config.h` (E73: 2,55 V / 2,15 V) etwas senken.
- **Zurück zur CR2032:** `python cadquery_export.py --cr2032` (STL in `gehaeuse/export-cr2032/`), im Fusion-Skript `VARIANTE = 'cr2032'`. Platine und Breite bleiben gleich, Höhe 7,5 mm.
- Eine CR1632 (Ø 16 × 3,2 mm) würde nur die Breite verringern (ca. 4,5 mm), ist aber dicker als die CR2016.

## Gehäuse-Dateien

`gehaeuse/` ist wie bei den anderen Varianten aufgebaut. `SatzballGehaeuseE73Quer/parameter.py` enthält Maße und Geometrie, `SatzballGehaeuseE73Quer.py` ist das Fusion-Skript (Parameter-Präfix `sbq_`). `cadquery_export.py --pruefen` baut die Teile ohne Fusion, `elektronik_dummy.py` prüft auf Kollisionen, `vorschau.py` erzeugt die Bilder (ohne Bildschirm: `xvfb-run -a`). Die druckfertigen STL-Dateien liegen in `gehaeuse/export/druck/`.

## Offen

- Nicht auf Hardware getestet: Kontaktkraft der Federn, Tastgefühl der langen Zungen, Reichweite.
- Pad-Lage des E73 und der Taster vor der Bestellung mit den Datenblättern vergleichen.
- Die Messingfedern werden umgebogen und auf + und − gelötet. Wie genau sie gebogen werden, zeige ich gern mit einer Skizze, sobald die Teile da sind.
