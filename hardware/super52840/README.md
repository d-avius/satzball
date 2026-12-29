# Flache Clip-Version mit Super52840 (29.12.2026)

44,4 × 44,5 × 8,6 mm, mit Clip 12,2 mm. Bluetooth-Board **Super52840** (nRF52840, Nachbau des Seeed XIAO nRF52840) neben einer CR2032 im **fertigen Halter Keystone 1058** (David, 29.12.: Zellwechsel ohne Löten), frei verdrahtet, **ohne eigene Platine**. Vier Druckteile, zwei Schrauben. Knöpfe wie bisher 28 × 12,4 mm.

**Nur am Modell geprüft, nichts gebaut, nichts bestellt.** Schaltung und Gehäuse vor dem Bau von jemandem mit Elektronik-Erfahrung prüfen lassen. Knopfzellen sind für kleine Kinder beim Verschlucken lebensgefährlich: Gerät nur verschraubt benutzen, Zellen wegschließen.

Die E73-Fassung in `hardware/e73/clip-flach` bleibt bestehen. Teile der beiden Fassungen passen nicht zusammen, auch der Clip nicht. Ebenso wenig passen STLs der ersten Super52840-Fassung (7,6 mm, Zelle mit Lötfahnen).

## Zuerst ein Board kaufen und zwei Dinge messen

1. **Gesamthöhe mit USB-Buchse.** Das Angebot nennt sie nicht, angenommen sind höchstens **4,5 mm**. Bis zur Haube bleiben dann noch 1,4 mm Luft, bis etwa 5,2 mm passt es also ohne Änderung. Auch die Grundfläche (21,0 × 17,8 mm) stammt aus dem Angebotsbild.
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
| Halter, Plus-Kontakt | BAT85, Seite **ohne** Ring |
| BAT85, Seite **mit** schwarzem Ring | Kontakt `3V3` |
| Halter, Minus-Kontakt | Taster OBEN, äußeres Bein, weiter zu `GND` |
| Taster UNTEN, äußeres Bein | `GND` |
| Taster OBEN, inneres Bein | `112` |
| Taster UNTEN, inneres Bein | `113` |
| Kondensator 100 µF | direkt auf `3V3` und `GND` gelötet |

„Innen“ heißt zur Gehäusemitte, „außen“ zum oberen bzw. unteren Rand.

- **Die Diode nicht weglassen.** Sie verhindert, dass bei eingestecktem USB Strom in die Zelle fließt. Lithium-Knopfzellen dürfen nicht geladen werden.
- **Nicht an `B+`/`B–` oder `5V` anschließen.** An `B+` sitzt die Ladeschaltung.

## Zusammenbau

1. **Board vorbereiten, noch ohne Zelle:** per USB-C anschließen, Reset zweimal schnell drücken. Es erscheint ein USB-Laufwerk. Darauf `INFO_UF2.TXT` öffnen: dort muss **SoftDevice S140 7.x** stehen. Dann `satzball-remote.uf2` (Projektdateien, Ordner `firmware`) aufs Laufwerk ziehen. Steht dort 6.x, die Datei **nicht** aufspielen, sie ist für 7.x gebaut und muss dann neu erzeugt werden.
2. **Test auf dem Tisch:** `112` und `113` kurz mit `GND` verbinden und in der App prüfen, ob links und rechts gezählt wird.
3. **Taster:** Die beiden linken Beine bündig abknipsen (sie sind mit den rechten verbunden). Die beiden rechten kurz schneiden und seitlich am Taster hochbiegen, höchstens 0,8 mm Abstand. Nichts darf unter den Tasterboden ragen.
4. **Halter Keystone 1058, ohne Zelle:** Welche Seite Plus ist, steht im Halterboden (`+`). Die zwei Lötfahnen an der Stirnseite **zur offenen Seite hin umbiegen**, sodass sie flach an der Stirnseite anliegen, und dort die Drähte anlöten. Der Lötpunkt darf höchstens 0,5 mm auftragen und mindestens 1,5 mm unter der Bodenfläche des Halters liegen, sonst stößt die Taste daran. Kurz löten, damit der Kunststoff nicht weich wird.
5. **Diode und Drähte:** dünne isolierte Litze (AWG 30) nehmen, etwa 1 cm länger als nötig. So lässt sich das Board zum Aktualisieren herausklappen. Blanke Stellen mit Kaptonband isolieren.
6. **Messen, bevor Zelle und Board zusammenkommen:** kein Durchgang zwischen `3V3` und `GND`; zwischen `112` und `GND` sowie `113` und `GND` nur bei gedrücktem Taster. Dann die Zelle einlegen und die Polung am Halter nachmessen.
7. Haube mit den Tasten nach unten hinlegen. Den **Halter mit der offenen Seite nach oben** (also zur späteren Rückseite) auf die Seite ohne Zapfen legen, zwischen die zwei Eckpfosten; von hinten gesehen ist das rechts. Plus zeigt zum Rand mit den Schraubdomen.
8. Board, Taster und Diode in den **Einsatz** stecken, USB-C zu den Schraubdomen, und mit etwas Klebeband oder einem Tropfen Kleber sichern (die Taster haben links keinen Steg). Den Einsatz umgedreht neben den Halter legen, Zapfen voran. Drähte in die Lücken neben dem Halter und über die Stege legen, nicht über Taster, USB-Buchse oder Halter.
9. Clip von oben in den Ausschnitt der Bodenplatte schieben. Bodenplatte oben schräg einhängen, unten zuklappen, zwei Senkkopfschrauben **M2 × 4** handfest eindrehen. Keine längeren nehmen.

Kein Lichtloch: Die LED des Boards liegt genau unter dem Schlitz an der Innenkante der unteren Taste und leuchtet dort durch.

**Batteriewechsel, ohne Löten:** zwei Schrauben lösen, Bodenplatte mit Clip abnehmen. Die Zelle liegt offen da, mit einem Kunststoff- oder Holzstäbchen heraushebeln, neue eindrücken. Laut Zeichnung liegt die Minusfeder am Halterboden, die bedruckte Plusseite der Zelle zeigt also zu dir.
**Firmware-Update:** ebenso öffnen, Board aus dem Einsatz klappen, USB anstecken. Die Zelle darf wegen der Diode drinbleiben.

## Geprüft (am Modell)

- Keine Überschneidung der Teile; Einhängen und Zuklappen der Bodenplatte in sieben Querschnitten durchgerechnet, geht frei
- Luft: 0,1 mm zwischen Taste und Taster, 0,7 mm über dem Halter, 1,4 mm über der USB-Buchse (bei 4,5 mm Bauhöhe)
- Druck: alle vier Teile sind geschlossene Körper, jede 0,2-mm-Schicht liegt auf der darunter auf. Steiler als 45° sind nur die ersten Schichten der Außenrundung und schmale Ränder bis 0,3 mm
- Wandstärke der Haube hinter der Rundung mindestens ca. 0,65 mm, an der Kante der Clip-Nut örtlich ca. 0,5 mm
- Schraubenköpfe 0,36 bis 0,46 mm versenkt
- Tasten als Platte gerechnet (Schätzung, Taster mit 2,5 N angesetzt, laut Datenblatt sind es ca. 1 N): Auf der rechten Seite und in der Mitte lösen sie mit ca. 2,5 bis 6,5 N aus, auch ganz rechts. Links außen über dem Halter braucht es ca. 5 bis 12 N, ganz links innen nahe der Gehäusemitte löst nichts aus
- Obere Taste mit fünf statt sieben fühlbaren Rillen (0,6 mm tief): Über dem Halter ist die Taste dafür zu dünn
- Firmware: Pins D7/D8 und Startadresse 0x27000 der vorhandenen `satzball-remote.uf2` passen zur Verdrahtung und zum XIAO. Es war kein neuer Build nötig, auf einem Super52840 wurde sie nicht ausprobiert
- Nicht geprüft: echte Maße des Boards, Sitz und Kontakt der Zelle im Halter, Ruhestrom, Funkreichweite, Bruchfestigkeit des Clips, Halt der Schrauben

Halter-Maße: [Keystone-Zeichnung 1058](https://cdn-reichelt.de/documents/datenblatt/D600/1058_DS.pdf) (28,4 × 16,0 × 5,08 mm, Toleranz 0,25 mm). Taster-Maße: [Diptronics-Datenblatt DTS-61](https://raw.githubusercontent.com/watterott/StarterKit-Arduino/master/datasheets/DTS61.pdf).
