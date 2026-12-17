# Maße für das Gehäuse (flache, kurze Version)

Alle Maße in mm. Ursprung = **obere linke Ecke der Platine**, Blick auf die Bestückungsseite, x nach rechts, y nach unten, z nach oben ab Platinenoberseite. USB-C rechts, Knopfzelle unten, Taster am linken Rand.

## Platine

| Größe | Wert |
|---|---|
| Lochraster | 13 × 19 Löcher, 2,54 mm, beidseitig durchkontaktiert |
| Außenmaß | 33,02 × 48,26 mm |
| Dicke | 1,6 mm |
| Lochmitte Loch A1 | (1,27 \| 1,27) |
| Befestigung | 2 Löcher Ø 2,2 mm für M2 bei (1,27 \| 1,27) und (1,27 \| 46,99); im Umkreis von 2 mm frei |
| Unterseite | nur Drahtbrücken und Lötstellen, bis 1,2 mm unter der Platine |

## Tasten (2 × THT 6 × 6 mm, 4,3 mm hoch)

| | Taste OBEN (SW1) | Taste UNTEN (SW2) |
|---|---|---|
| Mittelpunkt (x \| y) | (6,35 \| 12,70) | (3,81 \| 35,56) |
| Körper | x 3,35–9,35, y 9,70–15,70 | x 0,81–6,81, y 32,56–38,56 |
| Stößel | Ø 3,5, Oberkante 4,3 über Platine | ebenso |
| Hub | ca. 0,25 | ca. 0,25 |

Die Taster sitzen am linken Rand: die obere Taste neben dem XIAO, die untere neben der Knopfzelle. Die Gehäusetasten (Federzungen) können trotzdem die ganze obere bzw. untere Hälfte des Deckels einnehmen. Der Druckpunkt (Noppe unter der Zunge) liegt dann links über dem Stößel; die Zunge also am besten von rechts nach links verlaufen lassen (Gelenk rechts, freies Ende links über dem Taster), damit sie überall gleich gut auslöst.

## XIAO nRF52840 (quer, flach aufgelötet)

| Größe | Wert |
|---|---|
| Modul | 21,0 × 17,8 mm, Mitte (21,59 \| 11,43) |
| Lage | x 11,09–32,09, y 2,53–20,33 |
| Unterkante Modul | ca. 0,1 über Platine (Kaptonband) |
| Höchster Punkt (USB-C) | ca. 4,3 über Platine (nicht gemessen, bitte 4,5 einplanen) |
| USB-C-Buchse | rechts, Steckseite bei x ≈ 32,4 (Platinenkante 33,02), Mitte y = 11,43, z ≈ 2,6; 8,9 breit × 3,2 hoch |
| RGB-LED, Reset-Taste | auf der Oberseite des XIAO nahe der USB-Buchse |

USB wird nur zum Flashen gebraucht. Vorschlag: Öffnung ca. 12 × 7 mm in der rechten Wand (Mitte y = 11,43, z ≈ 2,6), gern mit dünner Abdeckung.

## Knopfzelle (CR2032 in Halteklammer MPD BHX1-2032-PC)

| Größe | Wert |
|---|---|
| Zelle | Ø 20,0 × 3,2 |
| Zellmitte (x \| y) | (18,65 \| 34,86) |
| Klammer (Umriss) | Isolator 23,1 × 26,3: x 7,1–30,2, y 21,7–48,0; an den Pin-Laschen (y 27,5–30,8) 24,8 breit: x 6,25–31,05. Lage in y aus dem Datenblatt abgeschätzt, am Muster prüfen. |
| Pins | (6,35 \| 29,19) und (30,95 \| 29,19) |
| Höhe | 4,16 über Platine laut Datenblatt; mit Minusblech (0,2) ca. 4,4 |
| Zelle liegt | z ≈ 0,2 bis 3,4 |
| Zellwechsel | Die Zelle wird **parallel zur Platine zur Unterkante (y = 48,26) herausgeschoben**. Schlitz in der unteren Stirnseite ca. 21 × 4 mm (x 8,2–29,1, z 0–4), z. B. mit Schiebedeckel oder Klappe. Die Zellkante steht bei y ≈ 44,9, also ca. 3,4 vor der Platinenkante zurück: Griffmulde oder Zuglasche vorsehen. |

## Höhenstapel (z)

| Lage | von | bis |
|---|---|---|
| Lötseite: Brücken, Drahtenden | −2,8 | −1,6 |
| Platine | −1,6 | 0 |
| D1, C1 | 0 | 2,0 |
| Knopfzelle mit Klammer | 0 | 4,4 |
| Taster-Stößel | 0 | 4,3 |
| XIAO (USB-C) | 0 | ca. 4,5 (Reserve) |

Innenhöhe: ca. 7,3 mm (unverändert gegenüber der langen Version).

## Freiflächen zum Halten der Platine

- Oberkante: Streifen y 0–2,5 über die ganze Breite frei (oben und unten), dort liegt auch das obere M2-Loch.
- Linke untere Ecke x 0–7, y 40–48,26 oben frei (unteres M2-Loch).
- Rechte Kante x 31–33 neben der Zelle ist oben nur an den Pin-Laschen (y 27,5–30,8) belegt.
- Unterseite: nur flache Brücken (bis 1,2 mm), Auflage-Rippen am besten entlang der Längskanten.
