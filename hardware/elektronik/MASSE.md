# Maße für das Gehäuse

Alle Maße in mm. Ursprung = **obere linke Ecke der Platine**, Blick auf die Bestückungsseite (Taster oben), x nach rechts, y nach unten, z nach oben ab Platinenoberseite. USB-C liegt an der Unterkante (y = 38,1).

## Platine

| Größe | Wert |
|---|---|
| Lochraster | 11 × 15 Löcher, 2,54 mm |
| Außenmaß | 27,94 × 38,10 mm |
| Dicke | 1,6 mm |
| Lochmitte Loch A1 | (1,27 \| 1,27) |
| Lötseite (unten) | Lötstellen und Drahtbrücken bis 1,5 mm, mit Kaptonband abgedeckt |
| Befestigung | keine Bohrungen; Platine seitlich halten (siehe unten) |

## Taster (2 × THT 12 × 12 mm, Höhe 7,3 mm)

| | Taste LINKS (SW1) | Taste RECHTS (SW2) |
|---|---|---|
| Mittelpunkt (x \| y) | (6,35 \| 7,62) | (21,59 \| 7,62) |
| Körper | 12,0 × 12,0, x 0,35–12,35, y 1,62–13,62 | 12,0 × 12,0, x 15,59–27,59, y 1,62–13,62 |
| Körperhöhe | ca. 3,5 über Platine | ca. 3,5 |
| Stößel-Oberkante | 7,3 über Platine | 7,3 |
| Hub | ca. 0,3 | ca. 0,3 |

Abstand der Tasterkörper: 3,24 mm (Platz für eine Gehäusewand oder einen Steg). Mittenabstand 15,24 mm. Die Tasterkappe sitzt auf dem Stößel; alternativ drückt eine Gehäusetaste auf den Stößel.

## XIAO nRF52840 (auf 2,5-mm-Stiftleiste)

| Größe | Wert |
|---|---|
| Modul | 21,0 × 17,8 mm, mittig bei x = 13,97 |
| Lage | x 5,07–22,87, y 16,17–37,17 |
| Unterkante Modul-Platine | 2,5 über Platine |
| Höchster Punkt (USB-C-Buchse) | ca. 6,7 über Platine |
| USB-C-Buchse | 8,9 breit × 3,2 hoch, Mitte bei x = 13,97, z ≈ 5,1; Steckseite bei y ≈ 38,4 (ca. 0,3 über die Platinenkante hinaus) |
| Reset-Taste, RGB-LED | auf der Oberseite des XIAO, nahe der USB-Buchse (Lage am Modul prüfen); LED-Licht kann durch ein kleines Loch oder dünne Wand sichtbar sein |

Für den USB-C-Stecker braucht die Gehäuseöffnung ca. 12 × 7 mm (Steckerumspritzung), Mitte bei x = 13,97, z ≈ 5,1.

## Akku (LiPo 402535)

| Größe | Wert |
|---|---|
| Maße | 4,0 × 25 × 35 mm (Fertigungstoleranz bis ca. +1 mm) |
| Lage | unter der Platine, mittig; Kabel kommen an einer Schmalseite raus |
| Einplanen | 5,0 mm Höhe inkl. Klebeband; LiPos dürfen nicht gequetscht werden |

## Höhenstapel (z, ohne Gehäusewände)

| Lage | von | bis |
|---|---|---|
| Akku | −8,1 | −3,1 |
| Lötseite, Drahtbrücken, Kapton | −3,1 | −1,6 |
| Platine | −1,6 | 0 |
| XIAO (höchster Punkt) | 0 | 6,7 |
| Taster-Stößel | 0 | 7,3 |

Innenhöhe ohne Tasterkappe: ca. 15,4 mm.

## Freiflächen zum Halten der Platine

- Spalten A und K (Randstreifen links x 0–2,5 und rechts x 25,4–27,94): auf der Unterseite über die ganze Länge frei, auf der Oberseite frei ab y = 14,5.
- Reihe 15 (unten, y 35,6–38,1): auf der Unterseite liegt dort eine Drahtbrücke (B15–I15), oben ist sie bis auf den XIAO frei.
- Oberkante (Reihe 1): Tasterbeine, nicht als Auflage nutzen.

Vorschlag: Platine liegt mit den Randstreifen links und rechts auf Rippen bzw. auf dem Akku, Deckel drückt von oben auf die Randstreifen ab y = 14,5.
