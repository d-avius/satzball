# Stückliste Satzball-Fernbedienung, flache Clip-Version

Preise vom 27.12.2026 für **ein** Gerät. Der Platinenpreis galt für 21,0 × 25,6 mm und wurde für die neue Größe nicht neu abgefragt. Nichts bestellt, nicht auf Hardware getestet. Schaltung, Platine und Batteriekontakte vor dem Bau von jemandem mit Elektronik-Erfahrung prüfen lassen.

## Teile

| Pos. | Menge | Teil | Genaue Bezeichnung | Günstigste gefundene Quelle | Warenpreis |
|---|---|---|---|---|---|
| PCB | 1 (min. 5) | Platine 33,7 × 33,1 × **0,8 mm**, 2-lagig | `pcb/fertigung/satzball-e73-flach-gerber.zip`, HASL bleifrei | JLCPCB | 3,20 $ für 5 Stück |
| U1 | 1 | Bluetooth-Modul nRF52840 | **Ebyte E73-2G4M08S1C** (nicht M04S1B) | AliExpress, CDEBYTE Official Store, [Artikel 1005010470367755](https://www.aliexpress.com/item/1005010470367755.html) | 7,69 € |
| SW1, SW2 | 2 | Taster SMD, 4 Beine, 5,1 × 5,1 mm, Bauhöhe **1,5 mm** | XKB **TS-1187A-B-A-B** (LCSC C318884) oder maßgleich | AliExpress Choice, 100 Stück „5.2×5.2×1.5“ | 3,58 € |
| D1 | 1 | LED rot, 0805 | Everlight 17-21/R6C (LCSC C84256) | Reichelt „EVL 17-21/R6C-A“ | 0,05 € |
| R1 | 1 | Widerstand 1 kΩ, 0805 | LCSC C17513 | Reichelt „SMD-0805 1,00K“ | 0,03 € |
| C1 | 1 | Kondensator 100 µF, 6,3 V, X5R, 1206 | Murata **GRM31CR60J107M** (LCSC C15008) | Reichelt | 0,13 € |
| – | 1 | Knopfzelle CR2016, 3 V | Markenzelle | Reichelt „CR 2016 GP“ | 0,64 € |
| BT1 | 1 (min. 5) | Federclip für CR2016, SMD, 2,2 mm hoch, gleichzeitig Pluskontakt | **MYOUNG MY-2016-02** (LCSC C2979176) | [LCSC](https://www.lcsc.com/product-detail/C2979176.html), 2.250 auf Lager (28.12.) | 0,83 $ für 5 Stück |
| – | 3 g | Lötzinn, Flussmittel | – | meist vorhanden | – |

## Gehäuse (selbst gedruckt, PETG, zusammen ca. 6 g)

| Menge | Datei | Drucklage |
|---|---|---|
| 1 | `haube.stl` | Oberseite aufs Bett, ohne Stützen |
| 1 | `deckel-mit-clip.stl` | hochkant wie exportiert, ohne Stützen, mit Brim |

## Einmalig zum Aufspielen der Firmware

| Menge | Teil | Quelle | Preis |
|---|---|---|---|
| 1 | Raspberry Pi Pico mit debugprobe-Firmware | Reichelt „RASP PI PICO“ | 4,75 € |
| 1 | Stiftleiste 4-polig, 2,54 mm (nur zum Einstecken) | meist vorhanden | – |
| 4 | Steckkabel (Dupont) | meist vorhanden | – |

## Kosten samt Versand, Zoll und Mehrwertsteuer

| Bestellung | Ware | Versand | Zoll, Gebühr, MwSt | Summe |
|---|---|---|---|---|
| JLCPCB, 5 Platinen | 3,20 $ | 1,50 $ | 3–5 € + 19 % | ca. 8,80–11,20 € |
| AliExpress, E73 | 7,69 € | frei | 3–5 € (MwSt im Preis) | ca. 10,70–12,70 € |
| AliExpress, Taster | 3,58 € | frei | 3–5 € (MwSt im Preis) | ca. 6,60–8,60 € |
| Reichelt, LED, R, C, Zelle | 0,85 € | 5,95 € | keine | 6,80 € |
| LCSC, 5 Federclips | 0,83 $ | nicht abgefragt | 3–5 € + 19 % | ca. 4,50–7 € **ohne Versand** |
| **A: alles selbst löten** | | | | **ca. 38–46 €, dazu der LCSC-Versand** |
| **B: JLCPCB bestückt Taster, LED, R, C und Federclip** (min. 2 Platinen) | | | Einzelpreis Clip 0,17 $, dazu eine Gebühr für Sonderteile (Höhe erst im Warenkorb sichtbar) | **ca. 40–50 € (geschätzt)** |
| Pico, einmalig | 4,75 € | im Reichelt-Paket | keine | + 4,75 € |

**B ist hier der bequemere Weg:** Der Federclip kommt gleich aufgelötet mit, die eigene LCSC-Bestellung samt Versand entfällt. Nur das E73 lötest du selbst. LCSC-Ware lässt sich laut LCSC auch mit einer JLCPCB-Bestellung zusammen verschicken, das kann A günstiger machen.

Sind Pico und CR2016 schon da, entfällt bei B die ganze Reichelt-Bestellung.

## Annahmen und Unsicherheiten

- Summe B ist aus der Abfrage vom 27.12. (ca. 48–53 €) fortgeschrieben: Messing und Kapton (10,80 €) fallen weg, der Federclip mit Gebühr kommt dazu. Nicht neu im Warenkorb berechnet.
- Zoll: seit 1.7.2026 pauschal 3 € je Warenart, seit 1.11.2026 dazu 2 € EU-Bearbeitungsgebühr je Position. Ob sie jeweils anfallen, zeigt erst die Kasse, daher die Spannen. Quellen: [JLCPCB](https://jlcpcb.com/help/article/eu-customs-reform-faq), Europäisches Verbraucherzentrum (evz.de).
- Der JLCPCB-Platinenpreis ist ein Aktionspreis. Die neue Platine ist größer, liegt aber weiter unter 100 × 100 mm; ich nehme deshalb denselben Preis an. Verbindlich ist erst die Anzeige nach dem Hochladen. Umrechnung 1 € = 1,0695 $.
- Taster von AliExpress: Es gibt mehrere Bauformen mit ähnlichen Maßen. Vor dem Kauf Beinabstand und Höhe mit dem Datenblatt der TS-1187A vergleichen, sonst passen sie nicht auf die Platine oder unter die Tasten.
- Amazon konnte nicht geprüft werden.
