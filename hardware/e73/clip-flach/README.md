# Flache Clip-Version (28.12.2026)

38,4 × 43,5 × 5,2 mm, mit Clip 8,7 mm. Die CR2016 liegt neben dem Funkmodul, der Clip ist Teil des Deckels.

**Nur am Modell geprüft, nicht gebaut und nicht bestellt.** Schaltung, Platine und Batteriekontakte vor dem Bestellen von jemandem mit Elektronik-Erfahrung prüfen lassen. Die Dateien der Armband-Version (Platine, Haube, Deckel) passen hier **nicht**.

## Dateien

- `haube.stl`: mit der Oberseite aufs Bett, PETG, ohne Stützen
- `deckel-mit-clip.stl`: hochkant (so exportiert), PETG, ohne Stützen, mit Brim
- `pcb/satzball-e73-flach.kicad_pcb`, `pcb/fertigung/satzball-e73-flach-gerber.zip`: Platine 33,7 × 33,1 × 0,8 mm, 2 Lagen
- `pcb/fertigung/jlcpcb-bom.csv`, `jlcpcb-cpl.csv`: für die optionale Bestückung (ohne E73). Drehlage der Teile in der Vorschau prüfen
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

1. E73, Taster, LED, R1, C1 auf die Oberseite löten.
2. Pluslasche: Messing 0,2 × 3 × ca. 13 mm auf das Pad J1 (Oberseite) löten, am Zellrand um ca. 1,1 mm hochbiegen, sodass sie oben auf der Zelle federnd aufliegt.
3. Minusfeder: Messing 0,2 × 3 × ca. 13 mm unter die Platine auf das Pad J2 löten, leicht nach unten und am Ende wieder nach oben biegen. Die Oberseite dort, wo sie den Zellrand kreuzt (ca. y 7 bis 11 mm), mit Kapton abkleben. Der Rand der Zelle ist Plus, ohne Kapton droht ein Kurzschluss.
4. Firmware aufspielen (siehe oben), dann die Platine links hinter den Rand der Haube schieben, rechts hinunterdrücken und an den beiden rechten Pfosten mit je einem Tropfen Kleber halten.
5. CR2016 mit **Plus zur Tastenseite** einlegen, Deckel einhängen und einrasten.

## Geprüft

- Platine: KiCad-Regelprüfung ohne Fehler und ohne offene Verbindungen (nur Hinweise), Netze gegen die Pinbelegung der Firmware verglichen
- Gehäuse: keine Überschneidung mit Platine, Zelle und Kontakten, 0,15 mm Luft zwischen Taste und Taster
- Nicht geprüft: Federkraft der Kontakte, Rastung, Klemmkraft des Clips, Funkreichweite
