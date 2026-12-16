# Maße für das Gehäuse

Alle Maße in mm. Ursprung = **obere linke Ecke der Platine**, Blick auf die Bestückungsseite (Tasten oben), x nach rechts, y nach unten, z nach oben ab Platinenoberseite. USB-C liegt rechts (x = 22,86).

## Platine

| Größe | Wert |
|---|---|
| Lochraster | 9 × 19 Löcher, 2,54 mm |
| Außenmaß | 22,86 × 48,26 mm |
| Dicke | 1,6 mm |
| Lochmitte Loch A1 | (1,27 \| 1,27) |
| Befestigung | 4 Löcher Ø 2,2 mm für M2 bei (1,27 \| 3,81), (21,59 \| 3,81), (1,27 \| 44,45), (21,59 \| 44,45); oben und unten im Umkreis von 2 mm frei |

## Tasten (2 × THT 12 × 12 mm, Stößel 7,3 mm hoch)

| | Taste OBEN (SW1) | Taste UNTEN (SW2) |
|---|---|---|
| Mittelpunkt (x \| y) | (11,43 \| 7,62) | (11,43 \| 40,64) |
| Körper | x 5,43–17,43, y 1,62–13,62 | x 5,43–17,43, y 34,64–46,64 |
| Körperhöhe | ca. 3,5 | ca. 3,5 |
| Stößel-Oberkante | 7,3 über Platine | 7,3 |
| Hub | ca. 0,3 | ca. 0,3 |

Die Gehäusetasten dürfen größer sein als der Taster: oben ca. 22 × 15 mm (y 0–15), unten ca. 22 × 15 mm (y 33,5–48,3), solange sie mittig auf den Stößel drücken. Zwischen Tasterkörper und XIAO bleiben 1,6 mm.

## XIAO nRF52840 (quer, auf 2,5-mm-Stiftleiste)

| Größe | Wert |
|---|---|
| Modul | 21,0 × 17,8 mm, Mitte (11,43 \| 24,13) |
| Lage | x 0,93–21,93, y 15,23–33,03 |
| Unterkante Modul-Platine | 2,5 über Platine |
| Höchster Punkt (USB-C-Buchse) | ca. 6,7 über Platine |
| USB-C-Buchse | rechts; 8,9 breit × 3,2 hoch, Mitte bei y = 24,13, z ≈ 5,1; Steckseite bei x ≈ 23,1 (0,3 über die Platinenkante) |
| RGB-LED, Reset-Taste | auf der Oberseite des XIAO nahe der USB-Buchse (Lage am Modul prüfen) |

USB wird nur noch zum Flashen gebraucht. Vorschlag: eine kleine Öffnung (ca. 12 × 7 mm, Mitte y = 24,13, z ≈ 5,1) behalten, damit Firmware-Updates ohne Aufschrauben gehen; sie darf auch von innen mit einer dünnen, ausbrechbaren Wand verschlossen sein.

## Knopfzellenhalter (Keystone 103, auf der Unterseite)

| Größe | Wert |
|---|---|
| Zelle | CR2032, Ø 20,0 × 3,2 |
| Zellmitte (x \| y) | ca. (11,43 \| 29,4) |
| Umriss Halter | ca. x 0–22,9, y 11,8–40,7 (aus dem KiCad-Footprint, Halter steht seitlich bis ca. 0,3 über) |
| Pins | Plus-Klammer bei (11,43 \| 13,97), Minus-Kontakt bei (11,43 \| 34,3) |
| Höhe unter der Platine | ca. 5 (nicht verifiziert, 6 einplanen; bitte am Datenblatt oder Muster prüfen) |
| Zellwechsel | Schiebehalter: die Zelle wird parallel zur Platine eingeschoben, voraussichtlich vom unteren Ende (y groß) her, weg von der Plus-Klammer. Die Öffnung im Gehäuseboden braucht deshalb ca. 21 × 30 mm (Langloch in y-Richtung), nicht nur einen runden Ausschnitt. |

Ein Halter, aus dem die Zelle senkrecht nach hinten herauskommt, wäre für den Clip-Deckel praktischer. Bei den gängigen Haltern dieser Art braucht der Minuskontakt aber eine große Kupferfläche auf der Platine, die eine Lochrasterplatine nicht hat. Falls das Gehäuse eine senkrechte Entnahme zwingend braucht, bitte melden.

## Höhenstapel (z)

| Lage | von | bis |
|---|---|---|
| Batteriehalter mit Zelle (Reserve) | −8,8 | −2,8 |
| Lötseite: isolierte Brücken, Kapton | −2,8 | −1,6 |
| Platine | −1,6 | 0 |
| D1, C1 (unter dem XIAO) | 0 | 2,0 |
| XIAO (höchster Punkt) | 0 | 6,7 |
| Taster-Stößel | 0 | 7,3 |

Innenhöhe ohne Tastenkappe: ca. 16,1 mm (mit 6 mm Halter-Reserve).

## Freiflächen zum Halten der Platine

- Die vier Ecken (je ca. 5 × 7 mm, x 0–5 bzw. 17,9–22,86, y 0–10 bzw. 41–48,26) sind oben und unten frei, dort liegen auch die M2-Löcher.
- Oben sind die Randstreifen links und rechts außerhalb der Tasten (x 0–5 und 17,9–22,86) frei, außer unter dem XIAO (y 15,2–33,0), wo das Modul 2,5 mm über der Platine übersteht.
- Unten deckt der Batteriehalter y 11,8–40,7 auf ganzer Breite ab.
