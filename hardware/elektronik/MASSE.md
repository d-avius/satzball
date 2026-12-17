# Maße für das Gehäuse (Version CR1632)

Alle Maße in mm. Ursprung = **obere linke Ecke der Platine**, Blick auf die Bestückungsseite, x nach rechts, y nach unten, z nach oben ab Platinenoberseite. USB-C rechts, Knopfzelle unten rechts, Taster am linken Rand.

## Platine

| Größe | Wert |
|---|---|
| Lochraster | 12 × 15 Löcher, 2,54 mm, beidseitig durchkontaktiert |
| Außenmaß | **30,48 × 38,10** mm |
| Dicke | 1,6 mm |
| Lochmitte Loch A1 | (1,27 \| 1,27) |
| Befestigung | 1 Loch Ø 2,2 mm für M2 bei (8,89 \| 36,83) (Loch D15), im Umkreis von 2 mm frei. Die Platine sollte zusätzlich an den Kanten gehalten werden. |
| Unterseite | nur Drahtbrücken und Lötstellen, bis 1,2 mm unter der Platine |

## Tasten (2 × THT 6 × 6 mm, 4,3 mm hoch)

| | Taste OBEN (SW1) | Taste UNTEN (SW2) |
|---|---|---|
| Mittelpunkt (x \| y) | (3,81 \| 7,62) | (3,81 \| 30,48) |
| Körper | x 0,81–6,81, y 4,62–10,62 | x 0,81–6,81, y 27,48–33,48 |
| Stößel | Ø 3,5, Oberkante 4,3 über Platine | ebenso |
| Hub | ca. 0,25 | ca. 0,25 |

Beide Taster sitzen jetzt genau übereinander am linken Rand (gleiches x), die obere neben dem XIAO, die untere neben der Knopfzelle. Abstand der Stößel 22,86. Die Gehäusetasten können die obere bzw. untere Hälfte des Deckels einnehmen (Trennfuge etwa bei y = 19), Druckpunkt links über dem Stößel, Gelenk der Zunge rechts.

## XIAO nRF52840 (quer, flach aufgelötet)

| Größe | Wert |
|---|---|
| Modul | 21,0 × 17,8 mm, Mitte (19,05 \| 8,89) |
| Lage | x 8,55–29,55, y 0–17,8 (bündig mit der Oberkante der Platine) |
| Unterkante Modul | ca. 0,1 über Platine (Kaptonband) |
| Höchster Punkt (USB-C) | ca. 4,3 über Platine (nicht gemessen, bitte 4,5 einplanen) |
| USB-C-Buchse | rechts, Steckseite bei x ≈ 29,9 (Platinenkante 30,48), Mitte y = 8,89, z ≈ 2,6; 8,9 breit × 3,2 hoch |
| RGB-LED, Reset-Taste | auf der Oberseite des XIAO nahe der USB-Buchse |

## Knopfzelle (CR1632 in Halteklammer Keystone 2897)

| Größe | Wert |
|---|---|
| Zelle | Ø 16,0 × 3,2 |
| Zellmitte (x \| y) | (20,32 \| 26,67) |
| Zelle liegt | x 12,32–28,32, y 18,67–34,67, z ≈ 0,2 bis 3,4 |
| Klammer (Umriss) | ca. 17,0 × 15,8 (Katalog), ca. x 11,8–28,8, y 18,3–35,0. Genaue Lage am Muster prüfen. |
| Pins | in den Löchern E11 (11,43 \| 26,67) und L11 (29,21 \| 26,67) |
| Höhe | 3,4 über Platine laut Katalog; mit Minusblech (0,2) ca. 3,6 |
| Minuskontakt | Blech 4 × 4 mittig unter der Zelle |
| Zellwechsel | Die Zelle wird unter die Haltezunge geschoben und **zur Unterkante (y = 38,10) herausgeschoben**. Durchlass ca. 17 × 4 mm (x 11,8–28,8, z 0–4). Die Zellkante steht bei y ≈ 34,7, also ca. 3,4 vor der Platinenkante zurück. |

Zwischen Klammer und XIAO bleiben nur ca. 0,4 mm.

## Höhenstapel (z)

| Lage | von | bis |
|---|---|---|
| Lötseite: Brücken, Drahtenden | −2,8 | −1,6 |
| Platine | −1,6 | 0 |
| D1, C1 | 0 | 2,0 |
| Knopfzelle mit Klammer | 0 | 3,6 |
| Taster-Stößel | 0 | 4,3 |
| XIAO (USB-C) | 0 | ca. 4,5 (Reserve) |

Innenhöhe: ca. 7,3 mm wie bisher (XIAO und Taster bestimmen die Höhe, nicht die Zelle).

## Freiflächen zum Halten der Platine

- Linke obere Ecke x 0–8,5, y 0–3,5 frei.
- Linke Kante zwischen den Tastern (x 0–2, y 11–27): oben frei, nur C1 bei B8/B9 (x 0,3–3,5, y 18,5–22,3, 2 mm hoch) steht nahe der Kante.
- Untere Kante y 35,5–38,1: oben frei bis auf das M2-Loch bei (8,89 \| 36,83); der Durchlass für die Zelle liegt bei x 11,8–28,8.
- Rechte Kante x 29–30,5 neben der Zelle: nur der rechte Klammer-Pin bei y 26,67.
- Unterseite: nur flache Brücken (bis 1,2 mm), Auflage-Rippen am besten entlang der Längskanten.
