# Stückliste Satzball-Fernbedienung, flache Clip-Version

Preise vom 27.12.2026 für **ein** Gerät. Platine am 28.12.2026 bei JLCPCB hochgeladen und berechnet (schwarz, 0,8 mm). Nichts bestellt, nicht auf Hardware getestet. Schaltung, Platine und Batteriekontakte vor dem Bau von jemandem mit Elektronik-Erfahrung prüfen lassen.

## Teile

| Pos. | Menge | Teil | Genaue Bezeichnung | Günstigste gefundene Quelle | Warenpreis |
|---|---|---|---|---|---|
| PCB | 1 (min. 5) | Platine 33,7 × 33,1 × **0,8 mm**, 2-lagig | `pcb/fertigung/satzball-e73-flach-gerber.zip`, **grün** (Davids Wahl vom 28.12. wegen der Bestückung), HASL bleifrei (nicht das voreingestellte OSP) | JLCPCB | 5,10 $ für 5 Stück |
| U1 | 1 | Bluetooth-Modul nRF52840 | **Ebyte E73-2G4M08S1C** (nicht M04S1B) | AliExpress, [COJXU, Artikel 1005002481454577](https://de.aliexpress.com/item/1005002481454577.html) (28.12.: 7,59 € versandfrei, 2 Stück 14,22 € mit Rabatt); gleichwertig: CDEBYTE Official Store, [Artikel 1005010470367755](https://de.aliexpress.com/item/1005010470367755.html), 7,69 € | 7,59 € |
| SW1, SW2 | 2 | Taster SMD, 4 Beine, 5,1 × 5,1 mm, Bauhöhe **1,5 mm** | XKB **TS-1187A-B-A-B** (LCSC C318884) oder maßgleich | AliExpress Choice, 100 Stück „5.2×5.2×1.5“ | 3,58 € |
| D1 | 1 | LED rot, 0805 | LCSC C84256 (NCD0805R1, bestückt JLCPCB); einzeln z. B. Everlight 17-21/R6C | Reichelt „EVL 17-21/R6C-A“ | 0,05 € |
| R1 | 1 | Widerstand 1 kΩ, 0805 | LCSC C17513 | Reichelt „SMD-0805 1,00K“ | 0,03 € |
| C1 | 1 | Kondensator 100 µF, 6,3 V, X5R, 1206 | Murata **GRM31CR60J107M** (LCSC C15008) | Reichelt | 0,13 € |
| – | 1 | Knopfzelle CR2016, 3 V | Markenzelle | Reichelt „CR 2016 GP“ | 0,64 € |
| BT1 | 1 (min. 5) | Federclip für CR2016, SMD, 2,2 mm hoch, gleichzeitig Pluskontakt | **MYOUNG MY-2016-02** (LCSC C2979176) | [LCSC](https://www.lcsc.com/product-detail/C2979176.html), 2.250 auf Lager (28.12.) | 0,83 $ für 5 Stück |
| – | 3 g | Lötzinn, Flussmittel | – | meist vorhanden | – |

## Gehäuse (selbst gedruckt, PETG, zusammen ca. 6 g)

| Menge | Datei | Drucklage |
|---|---|---|
| 1 | `haube.stl` | Oberseite aufs Bett, ohne Stützen |
| 1 | `bodenplatte.stl` | Außenseite aufs Bett, ohne Stützen |
| 1 | `clip.stl` | auf der Seite stehend wie exportiert, ohne Stützen, mit Brim |

Dazu 2 Senkkopfschrauben M2 × 4 mm (DIN 965 oder ISO 7046, Kopf 3,8 mm). Preis nicht geprüft, meist nur im Beutel zu haben. Nicht länger als 4 mm.

## Einmalig zum Aufspielen der Firmware

| Menge | Teil | Quelle | Preis |
|---|---|---|---|
| 1 | Raspberry Pi Pico mit debugprobe-Firmware | Reichelt „RASP PI PICO“ | 4,75 € |
| 1 | Stiftleiste 4-polig, 2,54 mm (nur zum Einstecken) | meist vorhanden | – |
| 4 | Steckkabel (Dupont) | meist vorhanden | – |

## Kosten samt Versand, Zoll und Mehrwertsteuer

| Bestellung | Ware | Versand | Zoll, Gebühr, MwSt | Summe |
|---|---|---|---|---|
| JLCPCB, 5 schwarze Platinen unbestückt | 3,10 $ | 1,50 $ (Global Standard Direct Line) | 3–5 € + 19 % | ca. 8,70–11,10 € |
| AliExpress, E73 | 7,59 € | frei | 3–5 € (MwSt im Preis) | ca. 10,60–12,60 € |
| AliExpress, Taster | 3,58 € | frei | 3–5 € (MwSt im Preis) | ca. 6,60–8,60 € |
| Reichelt, LED, R, C, Zelle | 0,85 € | 5,95 € | keine | 6,80 € |
| LCSC, 5 Federclips | 0,83 $ | nicht abgefragt | 3–5 € + 19 % | ca. 4,50–7 € **ohne Versand** |
| **A: alles selbst löten** | | | | **ca. 38–46 €, dazu der LCSC-Versand** |
| **B (gewählt): 5 grüne Platinen, 2 davon von JLCPCB bestückt** mit Taster, LED, R, C und Federclip | 20,52 $ − 5,10 $ Gutschein | 1,50 $ | 3–5 € + 19 % | ca. 22–25 € bei JLCPCB, **mit E73 ca. 33–38 €, dazu Knopfzelle** |
| **C: schwarze Platine, JLCPCB bestückt** (nur „Standard“ möglich) | | | Bestückung ca. 45 $ (geschätzt) | **ca. 70–75 €, dazu Knopfzelle (geschätzt)** |
| Pico, einmalig | 4,75 € | im Reichelt-Paket | keine | + 4,75 € |

JLCPCB lässt die günstige „Economic“-Bestückung bei 0,8 mm nur mit grüner Platine zu (28.12. im Bestellformular geprüft: Schwarz mit 0,8 mm gesperrt, Grün mit 0,8 mm und Schwarz mit 1,6 mm frei). Bei „Standard“ kommen außerdem Randstege an die Platine, die abgetrennt werden müssen.

Bei B und C kommt der Federclip aufgelötet mit, nur das E73 lötest du selbst. LCSC-Ware lässt sich laut LCSC auch mit einer JLCPCB-Bestellung zusammen verschicken, das kann A günstiger machen.

Sind Pico und CR2016 schon da, entfällt bei B und C die ganze Reichelt-Bestellung.

## Annahmen und Unsicherheiten

- Preis B stammt aus dem Warenkorb vom 28.12. (Platine 5,10 $, Bestückung 15,42 $). JLCPCB stuft den Federclip als schwierig ein und kann nach Prüfung einen Aufpreis verlangen, die Nachricht kommt per E-Mail. Preis C ist nur aus der [Preisliste](https://jlcpcb.com/help/article/pcb-assembly-price) überschlagen.
- Zoll: seit 1.7.2026 pauschal 3 € je Warenart, seit 1.11.2026 dazu 2 € EU-Bearbeitungsgebühr je Position. Ob sie jeweils anfallen, zeigt erst die Kasse, daher die Spannen. Quellen: [JLCPCB](https://jlcpcb.com/help/article/eu-customs-reform-faq), Europäisches Verbraucherzentrum (evz.de).
- Der JLCPCB-Platinenpreis ist ein Aktionspreis (Stand 28.12.). JLCPCB weist darauf hin, dass die Kombination Schwarz und 0,8 mm selten ist und Aufpreis kosten kann; er ist in den 3,10 $ schon enthalten, soweit angezeigt. Umrechnung 1 € = 1,0695 $.
- Taster von AliExpress: Es gibt mehrere Bauformen mit ähnlichen Maßen. Vor dem Kauf Beinabstand und Höhe mit dem Datenblatt der TS-1187A vergleichen, sonst passen sie nicht auf die Platine oder unter die Tasten.
- Amazon konnte nicht geprüft werden.
