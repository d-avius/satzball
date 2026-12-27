# Stückliste Satzball-Fernbedienung, Uhr-Gehäuse mit 0,8-mm-PCB

Preise vom 27.12.2026 für **ein** Gerät. Nichts bestellt, nicht auf Hardware getestet. Schaltung, Platine und Batteriekontakte vor dem Bau von jemandem mit Elektronik-Erfahrung prüfen lassen.

## Teile

| Pos. | Menge | Teil | Genaue Bezeichnung | Günstigste gefundene Quelle | Warenpreis |
|---|---|---|---|---|---|
| PCB | 1 (min. 5) | Platine 21,0 × 25,6 × **0,8 mm**, 2-lagig | `pcb/fertigung/satzball-e73-armband-gerber.zip`, HASL bleifrei | JLCPCB | 3,20 $ für 5 Stück |
| U1 | 1 | Bluetooth-Modul nRF52840 | **Ebyte E73-2G4M08S1C** (nicht M04S1B) | AliExpress, CDEBYTE Official Store, [Artikel 1005010470367755](https://www.aliexpress.com/item/1005010470367755.html) | 7,69 € |
| SW1, SW2 | 2 | Taster SMD, 4 Beine, 5,1 × 5,1 mm, Bauhöhe **1,5 mm** | XKB **TS-1187A-B-A-B** (LCSC C318884) oder maßgleich | AliExpress Choice, 100 Stück „5.2×5.2×1.5“ | 3,58 € |
| D1 | 1 | LED rot, 0805 | Everlight 17-21/R6C (LCSC C84256) | Reichelt „EVL 17-21/R6C-A“ | 0,05 € |
| R1 | 1 | Widerstand 1 kΩ, 0805 | LCSC C17513 | Reichelt „SMD-0805 1,00K“ | 0,03 € |
| C1 | 1 | Kondensator 100 µF, 6,3 V, X5R, 1206 | Murata **GRM31CR60J107M** (LCSC C15008) | Reichelt | 0,13 € |
| BT1 | 1 | Knopfzelle CR2016, 3 V | Markenzelle | Reichelt „CR 2016 GP“ | 0,64 € |
| – | 1 | Minusfeder | Messing federhart, 0,2 × 3 × ca. 18 mm | eBay, [Messingband 0,05–0,4 mm, CuZn37](https://www.ebay.de/sch/i.html?_nkw=Messingband+0.05-0.4mm+Folieband+CuZn37+Flach+2.0321+Messingfolie), Stärke 0,2 wählen | ab 5,90 € versandfrei |
| – | ca. 3 cm | Kapton zum Isolieren der Minusfeder | Polyimid, selbstklebend | Reichelt „Kapton sheets“ 60 × 10 mm | 4,90 € |
| – | 3 g | Lötzinn, Flussmittel | – | meist vorhanden | – |

## Gehäuse (selbst gedruckt, PETG, zusammen ca. 10 g)

| Menge | Datei | Drucklage |
|---|---|---|
| 1 | `gehaeuse/haube.stl` | Oberseite aufs Bett, ohne Stützen |
| 1 | `gehaeuse/bodendeckel-pcb.stl` (Stand 0,8 mm) | Außenseite aufs Bett, ohne Stützen |
| 1 | `gehaeuse/klammer.stl` (nur für die Hose) | flach auf die Seite, wie exportiert, ohne Stützen, 4 Wände, 100 % Füllung |
| 1 | Apple-Watch-Band 38/40/41/42 mm (nur fürs Handgelenk) | – |

## Einmalig zum Aufspielen der Firmware

| Menge | Teil | Quelle | Preis |
|---|---|---|---|
| 1 | Raspberry Pi Pico mit debugprobe-Firmware | Reichelt „RASP PI PICO“ | 4,75 € |
| 4 | dünne Drähte | meist vorhanden | – |

## Kosten samt Versand, Zoll und Mehrwertsteuer

| Bestellung | Ware | Versand | Zoll, Gebühr, MwSt | Summe |
|---|---|---|---|---|
| JLCPCB, 5 Platinen | 3,20 $ | 1,50 $ | 3–5 € + 19 % | ca. 8,80–11,20 € |
| AliExpress, E73 | 7,69 € | frei | 3–5 € (MwSt im Preis) | ca. 10,70–12,70 € |
| AliExpress, Taster | 3,58 € | frei | 3–5 € (MwSt im Preis) | ca. 6,60–8,60 € |
| Reichelt, LED, R, C, Zelle, Kapton | 5,75 € | 5,95 € | keine | 11,70 € |
| eBay, Messing | 5,90 € | frei | keine | 5,90 € |
| **A: alles selbst löten** | | | | **ca. 44–50 €** |
| **B: JLCPCB bestückt Taster, LED, R, C** (min. 2 Platinen) | | | + ca. 11,50–12 €, dafür entfallen Taster und Kleinteile | **ca. 48–53 €** |
| Pico, einmalig | 4,75 € | im Reichelt-Paket | keine | + 4,75 € |

B kostet etwa 3–5 € mehr, spart aber das feine Löten und eine Bestellung. Das E73 lötet man in beiden Fällen selbst; bei JLCPCB ist es deutlich teurer (2 Stück 15,54 $ plus die teurere Standard-Bestückung).

Sind Pico, CR2016 und Kapton schon da, entfällt bei B die ganze Reichelt-Bestellung. Damit ist B dann der günstigere Weg.

## Annahmen und Unsicherheiten

- Zoll: seit 1.7.2026 pauschal 3 € je Warenart, seit 1.11.2026 dazu 2 € EU-Bearbeitungsgebühr je Position. Ob sie jeweils anfallen, zeigt erst die Kasse, daher die Spannen. Quellen: [JLCPCB](https://jlcpcb.com/help/article/eu-customs-reform-faq), Europäisches Verbraucherzentrum (evz.de).
- Der JLCPCB-Platinenpreis ist ein Aktionspreis. Umrechnung 1 € = 1,0695 $.
- Taster von AliExpress: Es gibt mehrere Bauformen mit ähnlichen Maßen. Vor dem Kauf Beinabstand und Höhe mit dem Datenblatt der TS-1187A vergleichen, sonst passen sie nicht auf die Platine oder unter die Tasten.
- Beim Messing wurde der Preis der günstigsten Auswahl gelesen, nicht der für genau 0,2 mm.
- Amazon konnte nicht geprüft werden.
