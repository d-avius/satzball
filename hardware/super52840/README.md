# Flache Clip-Version mit Super52840 (29.12.2026)

43,2 × 43,5 × 7,6 mm, mit Clip 11,2 mm. Bluetooth-Board **Super52840** (nRF52840, Nachbau des Seeed XIAO nRF52840) neben einer CR2032 mit Lötfahnen, frei verdrahtet, **ohne eigene Platine**. Vier Druckteile, zwei Schrauben. Knöpfe wie bisher 28 × 12,4 mm.

**Nur am Modell geprüft, nichts gebaut, nichts bestellt.** Schaltung und Gehäuse vor dem Bau von jemandem mit Elektronik-Erfahrung prüfen lassen. Knopfzellen sind für kleine Kinder beim Verschlucken lebensgefährlich: Gerät nur verschraubt benutzen, Zellen wegschließen.

Die E73-Fassung in `hardware/e73/clip-flach` bleibt bestehen. Teile der beiden Fassungen passen nicht zusammen, auch der Clip nicht.

## Zuerst ein Board kaufen und zwei Dinge messen

1. **Gesamthöhe mit USB-Buchse.** Das Angebot nennt sie nicht, angenommen sind höchstens **4,5 mm**. Darüber passt die Haube nicht: dann in `flach.py` den Wert `H` um die Differenz erhöhen und neu exportieren. Auch die Grundfläche (21,0 × 17,8 mm) stammt aus dem Angebotsbild.
2. **Ruhestrom.** Für diese Nachbauten gibt es keine belastbare Angabe. Mit aufgespielter Firmware, über Diode an 3V3 versorgt, ohne USB, nach 1 bis 2 Minuten ohne Verbindung messen. Ziel: unter 5 µA. Bei 5 µA wären 220 mAh rechnerisch rund 5 Jahre reiner Schlaf, bei 50 µA nur rund 6 Monate; Spielzeit und Selbstentladung kommen dazu.

## Dateien

| Datei | Drucklage (liegt schon richtig) | Einstellung |
|---|---|---|
| `haube.stl` | Oberseite aufs Bett | PETG, 3 Wände |
| `bodenplatte.stl` | Außenseite aufs Bett | PETG, 4 Wände, 100 % |
| `einsatz.stl` | flach, Zapfen nach oben | PETG, 100 % |
| `clip.stl` | auf der Seite stehend | PETG, 4 Wände, 100 %, **mit Brim** |

Schichthöhe 0,2 mm, alles ohne Stützen. `flach.py` erzeugt das 3D-Modell, `druckcheck.py` prüft Überhänge, `verdrahtung.py` zeichnet den Plan. Teile und Preise: `STUECKLISTE.md`.

## Verdrahtung

![Verdrahtungsplan](verdrahtung.png)

Die Aufdrucke auf dem Board sind Chip-Pins: `112` = P1.12 = D7, `113` = P1.13 = D8.

| Von | Nach |
|---|---|
| Zelle Plus (Fahne unten) | BAT85, Seite **ohne** Ring |
| BAT85, Seite **mit** schwarzem Ring | Kontakt `3V3` |
| Zelle Minus (Fahne oben) | Taster OBEN, rechtes Bein, weiter zu `GND` |
| Taster UNTEN, rechtes Bein | `GND` |
| Taster OBEN, linkes Bein | `112` |
| Taster UNTEN, linkes Bein | `113` |
| Kondensator 100 µF | direkt auf `3V3` und `GND` gelötet |

- **Die Diode nicht weglassen.** Sie verhindert, dass bei eingestecktem USB Strom in die Zelle fließt. Lithium-Knopfzellen dürfen nicht geladen werden.
- **Nicht an `B+`/`B–` oder `5V` anschließen.** An `B+` sitzt die Ladeschaltung.

## Zusammenbau

1. **Board vorbereiten, noch ohne Zelle:** per USB-C anschließen, Reset zweimal schnell drücken. Es erscheint ein USB-Laufwerk. Darauf `INFO_UF2.TXT` öffnen: dort muss **SoftDevice S140 7.x** stehen. Dann `satzball-remote.uf2` (Projektdateien, Ordner `firmware`) aufs Laufwerk ziehen. Steht dort 6.x, die Datei **nicht** aufspielen, sie ist für 7.x gebaut und muss dann neu erzeugt werden.
2. **Test auf dem Tisch:** `112` und `113` kurz mit `GND` verbinden und in der App prüfen, ob links und rechts gezählt wird.
3. **Taster:** Von den vier Beinen je Taster nur zwei benutzen, schräg gegenüber: links das zur Mitte des Gehäuses, rechts das zum Rand. Diese flach nach außen biegen, die anderen zwei bündig abknipsen. Beim Biegen darf nichts unter den Tasterboden ragen.
4. **Zelle:** Lötfahnen flach biegen, Plus zeigt zur Haube. Nur an den Fahnen löten, nie an der Zelle selbst, und die Fahnen nicht gegeneinander kommen lassen.
5. **Diode und Drähte:** dünne isolierte Litze (AWG 30) nehmen, etwa 1 cm länger als nötig. So lässt sich das Board zum Aktualisieren herausklappen. Fahnen, Tasterbeine und Diodendrähte mit Kaptonband isolieren, besonders das linke Tasterbein neben der Zelle.
6. **Vor dem Anschließen der Zelle messen:** kein Durchgang zwischen `3V3` und `GND`; zwischen `112` und `GND` sowie `113` und `GND` nur bei gedrücktem Taster. Die Zelle zuletzt anlöten.
7. Alles in den **Einsatz** legen: Zelle links auf den dünnen Boden, Board rechts mit USB-C nach unten, Taster in ihre Fenster. Die Teile mit etwas Klebeband sichern, denn der Einsatz ist unter Board und Tastern offen. Drähte über die Stege legen, nicht über Taster oder USB-Buchse.
8. Haube mit den Tasten nach unten hinlegen, den Einsatz umgedreht hineinlegen (Zapfen zuerst, Zelle unter der linken Tastenhälfte, von vorn gesehen). Geriffelte Taste = oben.
9. Clip von oben in den Ausschnitt der Bodenplatte schieben. Bodenplatte oben schräg einhängen, unten zuklappen, zwei Senkkopfschrauben **M2 × 4** handfest eindrehen. Keine längeren nehmen.

Kein Lichtloch: Die LED des Boards liegt genau unter dem Schlitz an der Innenkante der unteren Taste und leuchtet dort durch.

**Batteriewechsel:** zwei Schrauben lösen, Einsatz herausheben, Zelle an den Fahnen ab- und neue anlöten. Ein fertiger Halter hätte das Lötfreie ermöglicht, macht das Gehäuse aber ca. 1 mm dicker (Einschätzung, z. B. MPD BU2032SM-JJ-MINI, 5,2 mm hoch).
**Firmware-Update:** ebenso öffnen, Board aus dem Einsatz klappen, USB anstecken. Die Zelle darf wegen der Diode dranbleiben.

## Geprüft (am Modell)

- Keine Überschneidung der Teile; Einhängen und Zuklappen der Bodenplatte in sechs Querschnitten durchgerechnet, geht frei
- Luft: 0,1 mm zwischen Taste und Taster, 0,4 mm über der USB-Buchse (bei 4,5 mm Bauhöhe), 0,8 mm über der Zelle
- Druck: alle vier Teile sind geschlossene Körper, jede 0,2-mm-Schicht liegt auf der darunter auf. Steiler als 45° sind nur die ersten Schichten der Außenrundung und schmale Ränder bis 0,3 mm
- Wandstärke der Haube hinter der Rundung mindestens ca. 0,75 mm, an der Nut des Clips und neben den Schraubenspitzen örtlich ca. 0,5 bis 0,7 mm
- Schraubenköpfe 0,37 bis 0,46 mm versenkt
- Tasten als Platte gerechnet (Schätzung, Taster mit 2,5 N angesetzt, laut Datenblatt sind es ca. 1 N): die äußere Hälfte beider Tasten löst mit ca. 2,5 bis 6 N aus, die obere rechts außen bei x = 11 mm erst mit ca. 12 N. **Nicht** ausgelöst wird ganz außen am rechten Rand, und bei der unteren Taste rechts innen, direkt über der USB-Buchse
- Firmware: Pins D7/D8 und Startadresse 0x27000 der vorhandenen `satzball-remote.uf2` passen zur Verdrahtung und zum XIAO. Es war kein neuer Build nötig, auf einem Super52840 wurde sie nicht ausprobiert
- Nicht geprüft: echte Maße des Boards und der Lötfahnen, Ruhestrom, Funkreichweite, Bruchfestigkeit des Clips, Halt der Schrauben

Taster-Maße: [Diptronics-Datenblatt DTS-61](https://raw.githubusercontent.com/watterott/StarterKit-Arduino/master/datasheets/DTS61.pdf).
