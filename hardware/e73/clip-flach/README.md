# Flache Clip-Version (28.12.2026)

38,4 × 43,5 × 6,0 mm, mit Clip 9,6 mm. Die CR2016 liegt neben dem Funkmodul in einem fertigen Federclip (MYOUNG MY-2016-02, LCSC C2979176), das Gehäuse besteht aus drei Druckteilen (Haube, Bodenplatte, Hosenclip) und zwei Schrauben.

**Nur am Modell geprüft, nicht gebaut und nicht bestellt.** Schaltung, Platine und Batteriekontakte vor dem Bestellen von jemandem mit Elektronik-Erfahrung prüfen lassen. Die Dateien der Armband-Version (Platine, Haube, Deckel) passen hier **nicht**.

## Dateien

- `haube.stl`: Oberseite aufs Bett, PETG, 3 Wände, ohne Stützen
- `bodenplatte.stl`: Außenseite aufs Bett, PETG, 4 Wände, 100 % Füllung, ohne Stützen
- `clip.stl`: auf der Seite stehend, PETG, 4 Wände, 100 % Füllung, ohne Stützen, **mit Brim** (18 mm hoch, schmale Standfläche)
- Alle drei liegen schon in Drucklage, Schichthöhe 0,2 mm. `druckcheck.py` prüft sie Schicht für Schicht auf Überhänge
- Teile der alten Fassung (`deckel-mit-clip.stl`, alte `haube.stl` mit 5,2 mm) passen nicht zu den neuen
- `pcb/satzball-e73-flach.kicad_pcb`, `pcb/fertigung/satzball-e73-flach-gerber.zip`: Platine 33,7 × 33,1 × 0,8 mm, 2 Lagen
- `pcb/fertigung/jlcpcb-bom.csv`, `jlcpcb-cpl.csv`: für die optionale Bestückung (ohne E73). Drehlage aller Teile in der Vorschau prüfen, vor allem beim Federclip BT1: seine offene Seite muss zum rechten Platinenrand zeigen
- `STUECKLISTE.md`: Teile, Quellen, Kosten
- `flach.py`: erzeugt das 3D-Modell, `pcb/tools/gen_pcb_flach.py [--fertigung]`: erzeugt die Platine

## Programmieranschluss

Vier Löcher (1,0 mm, Raster 2,54 mm) an dem Platinenrand, der der LED gegenüberliegt. Von der Bauteilseite gesehen, LED oben, von links nach rechts:

| Loch | Signal | Pico mit debugprobe-Firmware |
|---|---|---|
| 1 (eckig) | GND | GND |
| 2 | 3V | 3V3 (Pin 36) |
| 3 | CLK (SWCLK) | GP2 |
| 4 | IO (SWDIO) | GP3 |

- Zum Programmieren die Bodenplatte abnehmen; die Löcher sind dann von der Rückseite erreichbar. Von dort gesehen ist die Reihenfolge gespiegelt, die Beschriftung steht auf der Platine.
- **Vorher die Knopfzelle herausnehmen.** Das 3V-Loch hängt direkt an der Batterie, der Pico würde sie sonst laden.
- Eine 4-polige Stiftleiste nur einstecken und leicht schräg halten. Fest eingelötet passt sie nicht über die Bodenplatte (kein Platz unter der Platine).
- Danach ist der Anschluss für jedes weitere Update nutzbar.

## Zusammenbau

1. E73, Taster, LED, R1, C1 und den Federclip auf die Oberseite löten. Die offene, eingebuchtete Seite des Clips zeigt zum rechten Platinenrand. Auf die runde Kupferfläche darunter kommt **kein** Lötzinn, sie ist der Minuskontakt.
2. Firmware `satzball-e73-clip-flach.hex` aufspielen (siehe oben, ohne Knopfzelle). In ihr sind die Tasten passend zur gedrehten Platine vertauscht; mit der alten `satzball-e73-komplett.hex` wären oben und unten vertauscht. Die Aufdrucke OBEN und UNTEN auf der Platine sind deshalb im Gehäuse umgekehrt.
3. CR2016 von rechts unter den Clip schieben, **Plus nach oben zum Clip**. Verkehrt herum eingelegt wird die Schaltung verpolt und kann kaputtgehen.
4. Haube mit den Tasten nach unten hinlegen und die Platine gerade hineinlegen, Bauteile nach unten. **Die LED gehört nach unten, zum Lichtloch zwischen den Schrauben** (die Platine liegt um 180° gedreht, anders passt die Hakenleiste nicht).
5. Clip vom oberen Rand her in den Ausschnitt der Bodenplatte schieben, bis die Spitze in der Nut sitzt.
6. Bodenplatte mit Clip oben schräg ansetzen, die Hakenleiste in die Nut der Haubenwand schieben, dann unten zuklappen.
7. Zwei Schrauben M2 × 4 mm mit Senkkopf (DIN 965 oder ISO 7046) unten eindrehen, nur handfest. Sie schneiden sich ihr Gewinde selbst ins 1,6-mm-Loch. **Keine 5 mm langen nehmen**, die drücken gegen die Oberseite.

Batteriewechsel: die zwei Schrauben lösen, Bodenplatte abnehmen, Platine herausheben, Zelle nach rechts herausziehen.

## Geprüft

- Schrauben (DIN 965, Kopf 3,8 mm) mitmodelliert: Die Köpfe liegen überall mindestens 0,35 mm unter der Außenfläche, die Spitzen enden 0,6 mm unter der Haubenoberseite innen und neben der Taste
- Obere Taste (Punkt links) mit sieben fühlbaren Rillen: 3,5 mm lang, 1,6 mm breit, 0,6 mm tief, Flanken 45°, Enden rund, darunter bleiben mindestens 1,1 mm. Eingelassen statt erhaben, weil die Haube mit den Tasten nach unten druckt; keine Stützen nötig. Bei zu dicht gedrückter erster Schicht werden sie schmaler, dann in der Slicer-Einstellung „Elefantenfuß-Kompensation“ nachstellen
- Schlitze der Tasten: Enden rund, Ecken mit 1,0 mm (innen) und 1,7 mm (außen) Radius
- Tasten: Querbalken innen und Gelenkstege ganz außen gegen Verkippen. Als Platte gerechnet (PETG, Taster 2,5 N, mit Aufsetzen auf Clip und Funkmodul) löst die Taste mittig bei ca. 3 N aus und außen auf der äußeren Tastenhälfte bei ca. 2,5–8 N (mit Rillen). Nicht ausgelöst wird in der Rechnung ganz am linken Rand auf Höhe des Federclips und innen nahe der Gehäusemitte neben dem Taster. Die Zahlen sind eine Schätzung, kein Versuch
- Hakenleiste des Clips: über die vollen 18 mm Clipbreite keilförmig abgestützt, am Fuß 4,2 mm statt vorher 0,8 mm dick
- Platine: KiCad-Regelprüfung ohne Fehler und ohne offene Verbindungen (nur Hinweise), Netze gegen die Pinbelegung der Firmware verglichen
- Gehäuse: keine Überschneidung der Teile; 0,1 mm Luft zwischen Taste und Taster, 0,3 mm über dem Federclip (unter den Tasten 0,6 mm)
- Druck: jede 0,2-mm-Schicht liegt auf der darunter auf; steiler als 45° sind nur die ersten Schichten der Außenrundung (höchstens rund 0,5 mm je Schicht, wie bei der ersten Haube)
- Zusammenbau: Einhängen und Zuklappen der Bodenplatte in fünf Querschnitten durchgerechnet, geht frei
- Maße des Federclips aus der Herstellerzeichnung vom 1.3.2022, kein Muster gemessen
- Nicht geprüft: Kontakt zwischen Zelle und Minusfläche, Halt der Schrauben im Kunststoff, Bruchfestigkeit und Klemmkraft des Hosenclips, Funkreichweite
