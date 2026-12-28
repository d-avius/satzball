# Flache Clip-Version (28.12.2026)

38,4 × 43,5 × 5,2 mm, mit Clip 8,7 mm. Die CR2016 liegt neben dem Funkmodul in einem fertigen Federclip (MYOUNG MY-2016-02, LCSC C2979176), der Hosenclip ist Teil des Deckels.

**Nur am Modell geprüft, nicht gebaut und nicht bestellt.** Schaltung, Platine und Batteriekontakte vor dem Bestellen von jemandem mit Elektronik-Erfahrung prüfen lassen. Die Dateien der Armband-Version (Platine, Haube, Deckel) passen hier **nicht**.

## Dateien

- `haube.stl`: mit der Oberseite aufs Bett, PETG, ohne Stützen
- `deckel-mit-clip.stl`: hochkant (so exportiert), PETG, ohne Stützen, mit Brim
- `pcb/satzball-e73-flach.kicad_pcb`, `pcb/fertigung/satzball-e73-flach-gerber.zip`: Platine 33,7 × 33,1 × 0,8 mm, 2 Lagen
- `pcb/fertigung/jlcpcb-bom.csv`, `jlcpcb-cpl.csv`: für die optionale Bestückung (ohne E73). Drehlage aller Teile in der Vorschau prüfen, vor allem beim Federclip BT1: seine offene Seite muss zum rechten Platinenrand zeigen
- `STUECKLISTE.md`: Teile, Quellen, Kosten
- `flach.py`: erzeugt das 3D-Modell, `pcb/tools/gen_pcb_flach.py [--fertigung]`: erzeugt die Platine

## Programmieranschluss

Vier Löcher (1,0 mm, Raster 2,54 mm) am unteren Rand der Platine. Von oben gesehen, von links nach rechts:

| Loch | Signal | Pico mit debugprobe-Firmware |
|---|---|---|
| 1 (eckig) | GND | GND |
| 2 | 3V | 3V3 (Pin 36) |
| 3 | CLK (SWCLK) | GP2 |
| 4 | IO (SWDIO) | GP3 |

- Zum Programmieren den Deckel abnehmen; die Löcher sind dann von der Rückseite erreichbar. Von dort gesehen ist die Reihenfolge gespiegelt, die Beschriftung steht auf der Platine.
- **Vorher die Knopfzelle herausnehmen.** Das 3V-Loch hängt direkt an der Batterie, der Pico würde sie sonst laden.
- Eine 4-polige Stiftleiste nur einstecken und leicht schräg halten. Fest eingelötet passt sie nicht unter den Deckel (kein Platz unter der Platine).
- Danach ist der Anschluss für jedes weitere Update nutzbar.

## Zusammenbau

1. E73, Taster, LED, R1, C1 und den Federclip auf die Oberseite löten. Die offene, eingebuchtete Seite des Clips zeigt zum rechten Platinenrand. Auf die runde Kupferfläche darunter kommt **kein** Lötzinn, sie ist der Minuskontakt.
2. Firmware aufspielen (siehe oben, ohne Knopfzelle).
3. CR2016 von rechts unter den Clip schieben, **Plus nach oben zum Clip**. Verkehrt herum eingelegt wird die Schaltung verpolt und kann kaputtgehen.
4. Haube mit den Tasten nach unten hinlegen. Platine schräg halten, zuerst links hinter den Rand schieben, dann rechts hineinkippen. Kleben ist nicht nötig, der Deckel hält sie.
5. Deckel oben einhängen und unten einrasten.

Batteriewechsel: Deckel abnehmen, Platine rechts anheben und herausnehmen, Zelle nach rechts herausziehen.

## Geprüft

- Platine: KiCad-Regelprüfung ohne Fehler und ohne offene Verbindungen (nur Hinweise), Netze gegen die Pinbelegung der Firmware verglichen
- Gehäuse: keine Überschneidung mit Platine, Zelle und Federclip, 0,15 mm Luft zwischen Taste und Taster, 0,3 mm über dem Clip (unter den Tasten 0,55 mm)
- Einsetzen: Hineinkippen der Platine mit Zelle in drei Querschnitten durchgerechnet, geht mit wenig Spiel
- Maße des Federclips aus der Herstellerzeichnung vom 1.3.2022, kein Muster gemessen
- Nicht geprüft: Kontakt zwischen Zelle und Minusfläche, Rastung, Klemmkraft des Hosenclips, Funkreichweite
