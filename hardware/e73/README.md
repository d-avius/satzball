# Variante E73: frei verdrahtet, klein und günstig

Alternative zur [XIAO-Variante](../elektronik/README.md) (die bleibt bestehen). Statt des Seeed XIAO nRF52840 steckt hier ein nacktes Funkmodul **Ebyte E73-2G4M08S1C** drin: derselbe Chip (nRF52840), dieselbe Firmware, aber ohne USB, ohne Laderegler und ohne Platine. Alle Teile liegen in passenden Mulden im Gehäuse und sind mit dünnem Kupferlackdraht verbunden.

| | XIAO-Variante | **Variante E73** |
|---|---|---|
| Gehäuse ohne Clip | 34,5 × 37,0 × 15,3 mm | **25,2 × 28,2 × 13,3 mm** (−45 % Volumen) |
| mit Clip (Tiefe) | 20,7 mm | 18,7 mm |
| Funkteil | XIAO 17,10 € inkl. Versand | E73-Modul **7,69 €** inkl. Versand |
| Platine, Zellhalter, Diode | Lochraster, KZH 20PCB-1/BHX1, BAT85 | entfallen (Zellfach und Kontakte im Gehäuse) |
| Neu dazu | – | LED + Widerstand (0,23 €), einmalig ein SWD-Programmer (Raspberry Pi Pico, ca. 4–6 €) |
| Aufspielen | USB-C, Datei aufs Laufwerk ziehen | per SWD mit dem Pico (Anleitung: [`firmware/e73-board`](../../firmware/e73-board/README.md)) |
| Ruhestrom (System OFF) | Board: einige µA | Chip allein ca. 0,4 µA, Modul < 2 µA |

> **Flach (6,6 mm):** Zelle (CR2016) neben dem Modul, alles in einer Ebene, 42,8 × 29,4 × 6,6 mm, mit eigener Platine und flachen SMD-Tastern: [`quer/`](quer/README.md).
>
> **Alternative mit Platine:** Dieselbe Schaltung auf einer eigenen kleinen Platine (21,7 × 24,7 mm, Fertigung z. B. bei JLCPCB). Das Modul wird direkt aufgelötet, es gibt keine Drähte, und die Plusfeder entfällt. Gehäuse 25,2 × 28,2 × 13,0 mm. Alles dazu in [`pcb/`](pcb/README.md).

![Vorschau](gehaeuse/export/vorschau.png)

## Aufbau

Von hinten nach vorne:

1. **Boden** mit der Schwalbenschwanz-Nut für den Clip (wie bei der XIAO-Variante).
2. **Zellfach:** Die CR2032 liegt in einer runden Tasche im massiven Unterteil. Plus (der Becher) wird seitlich links von einer V-Feder aus Messingblech berührt, Minus (der kleine Deckel) von einer Federzunge im Boden. Beide Bleche führen durch schmale Schlitze nach oben auf den Zwischenboden.
3. **Zwischenboden** (0,8 mm) über der Zelle. Darauf liegen:
   - das **E73-Modul** rechts, Schirmblech oben, mit dünnem doppelseitigem Klebeband aufgeklebt. Die Antenne (oberes Ende, 3,4 mm ohne Pads) ragt über den Zellrand hinaus und liegt nicht über Metall.
   - die **zwei 6×6-Taster** links übereinander in kleinen Rahmen (eingeklebt),
   - die **LED** (1,8 mm) in einem Ring zwischen den Tastern. Sie leuchtet durch den Schlitz zwischen den beiden Tastenzungen.
   - **C1** (100 µF, 1206) unter dem Modul neben den Versorgungspads.
4. **Deckel** mit zwei Federzungen als Tasten (obere und untere Hälfte), zwei Niederhaltern, die das Modul festhalten, und einem Steg, der den Zelldurchlass verschließt.

![Innen](gehaeuse/export/innen.png)

![Schnitte](gehaeuse/export/schnitt.png)

## Verdrahtung

![Verdrahtungsplan](elektronik/verdrahtung.png)

| Von | Nach | Hinweis |
|---|---|---|
| Plus-Lasche (Zelle +) | **Pad 19 VDD** und **Pad 23 VDDH** | beide verbinden: Normalbetrieb des nRF52840 mit 1,7–3,6 V |
| Minus-Lasche (Zelle −) | **Pad 21 GND** | |
| C1 | zwischen Pad 19 und Pad 21 | so nah wie möglich |
| **Pad 4** (P0.28) | Taste OBEN, ein Bein | = Punkt links |
| **Pad 6** (P1.13) | Taste UNTEN, ein Bein | = Punkt rechts |
| **Pad 5** GND | beide Taster (jeweils das **diagonal gegenüberliegende** Bein) und LED-Kathode | Diagonal: schaltet sicher, egal welche Beine intern verbunden sind |
| **Pad 7** (P0.02) | R1 1 kΩ → LED-Anode | R1 (0805) direkt in den Draht löten, mit Schrumpfschlauch oder Kaptonband isolieren |
| **Pad 37** SWDIO, **Pad 39** SWDCLK | je ca. 4 cm lose Ader | nur zum Programmieren; GND und VDD greift man an den Laschen ab |

Nicht anschließen: DCCH (25), VBUS (27), D+/D− (29/31), XL1/XL2 (11/13), RESET (26). Die Innenpads des Moduls (gerade Nummern 12–24 und 28–42) liegen auf der Unterseite und werden nicht gebraucht.

Pad-Nummern in Draufsicht aufs Schirmblech, Antenne oben: Pad 1 oben links, 1–10 die linke Kante hinunter, 11–25 (ungerade) an der unteren Kante von links nach rechts, 26–43 (ungerade) die rechte Kante hinauf. Bitte am gelieferten Modul mit dem Ebyte-Datenblatt vergleichen, bevor gelötet wird.

Schaltplan: [`elektronik/schaltplan.png`](elektronik/schaltplan.png) (auch als SVG). Beide Pläne erzeugt `elektronik/tools/gen_plaene.py` aus den Gehäusemaßen.

## Stückliste

| Ref. | Anz. | Bauteil | Bezug (geprüft 17.12.2026) | Preis |
|---|---|---|---|---|
| U1 | 1 | **Ebyte E73-2G4M08S1C** (nRF52840, Keramikantenne). Nicht „CX“ (das ist die Version mit Antennenbuchse) | [AliExpress, CDEBYTE Official Store](https://de.aliexpress.com/item/1005010470367755.html), Variante „E73-2G4M08S1C“, versandfrei, Lieferung ca. 28.12.–4.1. | 7,69 € |
| SW1, SW2 | 2 | Kurzhubtaster 6 × 6 mm THT, **4,3 mm hoch** | Reichelt DTS-61K | 2 × 0,25 € |
| D1 | 1 | LED 1,8 mm rot, hell | Reichelt LED 1,8MM SRT (200 mcd) | 0,20 € |
| R1 | 1 | Widerstand 1 kΩ, SMD 0805 | Reichelt SMD-0805 1,00K | 0,03 € |
| C1 | 1 | Keramikkondensator 100 µF, 6,3 V, X5R, 1206 | Reichelt GRM31CR60J107M | 0,13 € |
| BT1 | 1 | Knopfzelle CR2032 | Markenzelle | – |
| – | ca. 5 × 40 mm | Messing- oder Kupferblech 0,2 mm | für die zwei Kontakte | – |
| – | ca. 50 cm | Kupferlackdraht 0,2–0,3 mm | alle Verbindungen | – |
| – | – | Kaptonband, dünnes doppelseitiges Klebeband, etwas Sekundenkleber | Isolieren, Modul aufkleben, Taster und LED fixieren | – |
| – | 1 | Raspberry Pi Pico (als Programmer, einmalig) | z. B. AliExpress oder Reichelt | ca. 4–6 € (geschätzt) |

Gegenüber dem Reichelt-Warenkorb der XIAO-Variante: **KZH 20PCB-1, BAT 85 und LR-DS-46 werden nicht gebraucht**, dazu kommen LED 1,8MM SRT und SMD-0805 1,00K.

**Kosten der Elektronik ohne Zelle und Kleinmaterial:** ca. 8,55 € (statt ca. 18–20 € mit XIAO). Mit einem neuen Pico ca. 13–15 €.

## Kontakte aus Messingblech

| Kontakt | Zuschnitt | Biegen | Einbau |
|---|---|---|---|
| **Minus** | Streifen 3,0 × 20 mm | Die ersten 4 mm leicht nach oben biegen, sodass die Spitze ca. 0,6 mm hoch steht (Federzunge). Bei 13 mm von der Spitze 90° nach oben knicken. | Liegt in der Quernut im Fachboden, Spitze zur Fachmitte, der Rest steigt im rechten Schlitz nach oben. **Den Teil zwischen 4 mm und dem Knick mit Kaptonband bekleben:** Dort läuft der Streifen unter dem Rand der Zelle durch, und der ist Plus. |
| **Plus** | Streifen 2,5 × 14 mm | Die ersten 7 mm zu einem flachen V biegen (Spitze ca. 0,8 mm hoch), dann 90° nach oben. | V liegt in der Aussparung der linken Fachwand und drückt seitlich gegen den Zellbecher, das Ende steigt im Schlitz nach oben. |

Die Enden ragen 1–2 mm über den Zwischenboden und werden dort verlötet (vorher verzinnen). Messing lässt sich gut löten, Edelstahl nicht.

**Vor dem Verdrahten prüfen:** Zelle einlegen, mit dem Multimeter an den Laschen ca. 3 V messen. Zwischen Minus-Lasche und Zellbecher darf kein Durchgang sein.

## Zusammenbau

1. Gehäuse drucken (PETG, siehe unten). Bleche einsetzen, mit einem Tropfen Sekundenkleber an den Laschen fixieren, Prüfung wie oben.
2. Taster: Beine auf ca. 2 mm kürzen, flach nach außen (oben/unten) biegen, Taster in die Rahmen kleben. LED in den Ring kleben (Beine kurz umbiegen, Kathode merken).
3. Modul mit Klebeband aufkleben: rechts und oben an die Wand, links an den kleinen Anschlag.
4. Drähte nach Plan anlöten. An den Halblöchern des Moduls von oben mit wenig Zinn arbeiten, Kupferlackdraht vorher an der Spitze abisolieren und verzinnen.
5. Firmware aufspielen (siehe [`firmware/e73-board`](../../firmware/e73-board/README.md)). Danach blinkt die LED alle 3 s kurz: Die Fernbedienung sucht ein Tablet.
6. Die SWD-Adern in den Spalt rechts neben dem Modul legen, Deckel aufrasten.

## Gehäuse

Im Ordner [`gehaeuse/`](gehaeuse/README.md): Fusion-Skript, CadQuery-Export, STL zum Drucken, STEP, Vorschaubilder. Druck, Material und Clip wie bei der XIAO-Variante: PETG oder ASA, 0,2 mm Schichthöhe, 3 Wände.

**Batterie wechseln:** Deckel an der Kerbe oben aufhebeln, Zelle unten aus dem Fach ziehen (Fingernagel), neue Zelle mit **Plus nach vorne** (beschriftete Seite zum Deckel) einschieben, Deckel aufrasten.

![Batteriewechsel](gehaeuse/export/batteriewechsel.png)

## Offen, am Muster prüfen

- Pad-Belegung des gelieferten Moduls gegen das Datenblatt prüfen (siehe oben).
- Federkraft der Bleche: Die Zelle soll ohne Wackeln sitzen und sich mit dem Fingernagel herausziehen lassen. Zu fest → Federzunge flacher biegen.
- Höhe des Moduls inkl. Klebeband ist mit 2,5 mm eingeplant (Datenblatt nennt keine Dicke). Die Niederhalter im Deckel drücken genau auf diese Höhe; ist das Modul flacher, wird es nur vom Kleber gehalten, ist es höher, `modul_h` erhöhen.
- Reichweite durch den Kunststoff und am Körper testen (Antenne zeigt nach oben, nicht über Metall).
- Ruhestrom nachmessen (Ziel unter 3 µA).
