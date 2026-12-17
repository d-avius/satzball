# Maße für das Gehäuse (Version CR2032 unter der Platine)

Alle Maße in mm. Ursprung = **obere linke Ecke der Platine**, Blick auf die Bestückungsseite (Oberseite), x nach rechts, y nach unten, z nach oben ab Platinenoberseite. USB-C rechts, Taster am linken Rand, Knopfzelle auf der Unterseite.

## Platine

| Größe | Wert |
|---|---|
| Lochraster | 12 × 13 Löcher, 2,54 mm, beidseitig durchkontaktiert |
| Außenmaß | **30,48 × 33,02** mm |
| Dicke | 1,6 mm |
| Lochmitte Loch A1 | (1,27 \| 1,27) |
| Befestigung | keine Schraublöcher mehr (kein Platz); Platine an den Kanten halten, siehe unten |

## Tasten (2 × THT 6 × 6 mm, 4,3 mm hoch)

| | Taste OBEN (SW1) | Taste UNTEN (SW2) |
|---|---|---|
| Mittelpunkt (x \| y) | (5,08 \| 3,81) | (5,08 \| 29,21) |
| Körper | x 2,08–8,08, y 0,81–6,81 | x 2,08–8,08, y 26,21–32,21 |
| Stößel | Ø 3,5, Oberkante 4,3 über Platine | ebenso |
| Hub | ca. 0,25 | ca. 0,25 |

Abstand der Stößel 25,4, beide auf gleicher Höhe in x. Die Gehäusetasten können die obere bzw. untere Hälfte des Deckels einnehmen (Trennfuge bei y ≈ 16,5), Druckpunkt links über dem Stößel, Gelenk der Zunge rechts.

## XIAO nRF52840 (quer, flach aufgeklebt)

| Größe | Wert |
|---|---|
| Modul | 21,0 × 17,8 mm, Mitte (19,05 \| 8,89) |
| Lage | x 8,55–29,55, y 0–17,8 (bündig mit der Oberkante) |
| Unterkante Modul | ca. 0,2 über Platine (Klebeband) |
| Höchster Punkt (USB-C) | ca. 4,3 über Platine (nicht gemessen, bitte 4,5 einplanen) |
| USB-C-Buchse | rechts, Steckseite bei x ≈ 29,9 (Platinenkante 30,48), Mitte y = 8,89, z ≈ 2,6 |
| Oberseite sonst | D1 und C1 (bis 2,0 hoch) und die Pins der Halteklammer (ca. 1,5 hoch) im Streifen y 18–33 |

## Knopfzelle (CR2032 in Halteklammer MPD BHX1-2032-PC, auf der Unterseite)

z ist hier negativ: Platinenunterseite = −1,6.

| Größe | Wert |
|---|---|
| Zelle | Ø 20,0 × 3,2 |
| Zellmitte (x \| y) | (16,51 \| 13,97) |
| Zelle liegt | x 6,51–26,51, y 3,97–23,97, z ≈ −1,8 bis −5,0 |
| Klammer (Umriss) | Isolator 23,1 × 26,3: x 4,96–28,06, y 0,82–27,12; an den Pin-Laschen 24,8 breit (x 4,1–28,9). Lage aus dem Datenblatt, am Muster prüfen. |
| Pins | (4,21 \| 19,64) und (28,81 \| 19,64), oben ca. 1,5 überstehend |
| Höhe | 4,16 unter der Platine laut Datenblatt; mit Minusblech (0,2) ca. 4,4, also bis z ≈ −6,0 |
| Zellwechsel | Die Zelle wird **parallel zur Platine zur Oberkante (y = 0) herausgeschoben**. Die Zellkante steht bei y ≈ 4,0, also ca. 4 vor der Platinenkante zurück. Durchlass in der oberen Stirnseite ca. 21 breit (x 6–27), z −1,6 bis −6,0, oder Wechsel mit abgenommenem Boden. |

## Höhenstapel (z)

| Lage | von | bis |
|---|---|---|
| Unterseite: Knopfzelle mit Klammer | −6,0 | −1,6 |
| Unterseite außerhalb der Zelle: Brücken, Lötstellen | −2,8 | −1,6 |
| Platine | −1,6 | 0 |
| D1, C1 | 0 | 2,0 |
| Taster-Stößel | 0 | 4,3 |
| XIAO (USB-C) | 0 | ca. 4,5 (Reserve) |

Innenhöhe: ca. **10,5 mm** (vorher 7,3). Gehäuse damit ca. 34,5 × 37 × 15 mm.

## Freiflächen zum Halten der Platine

- Linke Kante x 0–2: oben zwischen den Tastern (y 7–26) frei, unten liegt dort eine Brücke (Spalte A, bis 1,2 tief).
- Rechte Kante x 29–30,5: oben unterhalb des XIAO (y 18–33) nur Pin bei y 19,6 und D1-Ende bei y 31,8; unten frei bis auf den Pin und die Lötstellen in Spalte L (y 28–33).
- Untere Kante y 31–33: unten Brücken in Reihe 13 (bis 1,2 tief), oben SW2 links und D1 rechts.
- Oberkante: oben XIAO bündig, unten nur die Ecken frei (x 0–4,5 und 28,5–30,5), dazwischen liegt der Schiebeweg der Zelle.
- Am einfachsten: Platine auf vier Eckstützen bzw. Rippen an der linken und rechten Kante legen, Deckel drückt von oben auf den Rand neben dem XIAO.
