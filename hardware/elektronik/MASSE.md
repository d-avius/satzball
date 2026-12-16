# Maße für das Gehäuse (flache Version)

Alle Maße in mm. Ursprung = **obere linke Ecke der Platine**, Blick auf die Bestückungsseite, x nach rechts, y nach unten, z nach oben ab Platinenoberseite. USB-C rechts, Knopfzelle am unteren Ende.

## Platine

| Größe | Wert |
|---|---|
| Lochraster | 11 × 28 Löcher, 2,54 mm, beidseitig durchkontaktiert |
| Außenmaß | 27,94 × 71,12 mm |
| Dicke | 1,6 mm |
| Lochmitte Loch A1 | (1,27 \| 1,27) |
| Befestigung | 3 Löcher Ø 2,2 mm für M2 bei (1,27 \| 3,81), (26,67 \| 3,81), (1,27 \| 34,29); im Umkreis von 2 mm frei |
| Unterseite | nur Drahtbrücken und Lötstellen, bis 1,2 mm unter der Platine |

## Tasten (2 × THT 6 × 6 mm, 4,3 mm hoch)

| | Taste OBEN (SW1) | Taste UNTEN (SW2) |
|---|---|---|
| Mittelpunkt (x \| y) | (13,97 \| 5,08) | (13,97 \| 38,10) |
| Körper | x 10,97–16,97, y 2,08–8,08 | x 10,97–16,97, y 35,10–41,10 |
| Stößel | Ø 3,5, Oberkante 4,3 über Platine | ebenso |
| Hub | ca. 0,25 | ca. 0,25 |

Die Gehäusetasten (Federzungen im Deckel) dürfen so groß sein wie gewünscht, sie brauchen nur einen Druckpunkt über dem Stößel.

## XIAO nRF52840 (quer, flach aufgelötet)

| Größe | Wert |
|---|---|
| Modul | 21,0 × 17,8 mm, Mitte (16,51 \| 21,59) |
| Lage | x 6,01–27,01, y 12,69–30,49 |
| Unterkante Modul | ca. 0,1 über Platine (Kaptonband) |
| Höchster Punkt (USB-C) | ca. 4,3 über Platine (nicht gemessen, bitte 4,5 einplanen) |
| USB-C-Buchse | rechts, Steckseite bei x ≈ 27,3 (praktisch bündig mit der Platinenkante 27,94), Mitte y = 21,59, z ≈ 2,6; 8,9 breit × 3,2 hoch |
| RGB-LED, Reset-Taste | auf der Oberseite des XIAO nahe der USB-Buchse |

USB wird nur zum Flashen gebraucht. Vorschlag: Öffnung ca. 12 × 7 mm in der rechten Wand (Mitte y = 21,59, z ≈ 2,6), gern mit dünner Abdeckung.

## Knopfzelle (CR2032 in Halteklammer MPD BHX1-2032-PC)

| Größe | Wert |
|---|---|
| Zelle | Ø 20,0 × 3,2 |
| Zellmitte (x \| y) | (13,97 \| 57,74) |
| Klammer (Umriss) | 24,8 × 26,3, ca. x 1,57–26,37, y 44,6–70,9 (Lage in y aus dem Datenblatt abgeschätzt, am Muster prüfen) |
| Pins | (1,67 \| 52,07) und (26,27 \| 52,07) |
| Höhe | 4,16 über Platine laut Datenblatt; mit Minusblech (0,2) ca. 4,4 |
| Zelle liegt | z ≈ 0,2 bis 3,4 |
| Zellwechsel | Die Zelle wird **parallel zur Platine zur Unterkante (y = 71,12) herausgeschoben**. Die untere Stirnseite des Gehäuses braucht dafür einen Schlitz ca. 21 × 4 mm (x 3,5–24,5, z 0–4), z. B. mit Schiebedeckel oder Klappe. Die Zelle steht bis y ≈ 67,7, also ca. 3,4 vor der Platinenkante zurück; zum Herausziehen eine Griffmulde oder ein Stoffband vorsehen. |

## Höhenstapel (z)

| Lage | von | bis |
|---|---|---|
| Lötseite: Brücken, Drahtenden | −2,8 | −1,6 |
| Platine | −1,6 | 0 |
| D1, C1 | 0 | 2,0 |
| Knopfzelle mit Klammer | 0 | 4,4 |
| Taster-Stößel | 0 | 4,3 |
| XIAO (USB-C) | 0 | ca. 4,5 (Reserve) |

Innenhöhe: ca. 7,3 mm (vorher 16,1 mm).

## Freiflächen zum Halten der Platine

- Spalte A und K (Randstreifen links x 0–2,5 und rechts x 25,4–27,94) sind oben von y 0 bis 12 und von y 31 bis 44 frei (rechts liegt bei y 31–40 die Diode D1, x 25,7–27,6).
- Unten über die ganze Fläche nur flache Brücken (bis 1,2 mm); Auflage-Rippen am besten entlang der Längskanten.
- Unter der Klammer (y 44,6–70,9) ist die Platine oben komplett belegt.
