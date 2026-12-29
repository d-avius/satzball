# Firmware der Satzball-Fernbedienung

Zwei Tasten, kein Schalter, Betrieb mit einer Knopfzelle (CR2032, unter der Platine). Die Fernbedienung meldet sich am Tablet als Bluetooth-Tastatur **„Satzball“** und sendet die Tasten, die die Satzball-App schon versteht. An der App ändert sich nichts.

## Bedienung

| Geste | Aktion in der App | gesendete Taste |
|---|---|---|
| obere Taste kurz | Punkt links (startet nach Satzende auch den nächsten Satz) | Pfeil ← |
| untere Taste kurz | Punkt rechts | Pfeil → |
| **beide gleichzeitig** | Rückgängig | Backspace |
| beide 1,5 s halten (LED blinkt blau, dann loslassen) | Wiederholen | Pfeil ↑ |
| beide 6 s halten (LED blinkt türkis) | Kopplungen löschen, neu koppeln | – |
| eine Taste 3 s halten | Status: Knopfzelle grün/gelb/rot (VDD ≥ 2,6 V / ≥ 2,4 V / darunter), danach blau = verbunden, schnell blau = sucht | – |

**Wie Einzel- und Doppeldruck unterschieden werden:** Ausgewertet wird beim Loslassen, nicht beim Drücken. Eine Geste dauert vom ersten Drücken bis beide Tasten wieder los sind. Waren dazwischen irgendwann beide gleichzeitig gedrückt, ist es Rückgängig, sonst ein Punkt. Es ist also egal, welche Taste minimal früher kam oder zuerst losgelassen wird, und ein Doppeldruck zählt nie versehentlich einen Punkt. Ein Punkt kommt dadurch etwa 0,1 s nach dem Drücken an, also beim Loslassen. Entprellung: 25 ms. Auch ein langer Druck (bis 3 s) zählt noch als Punkt.

Grüner LED-Blitz = Taste gesendet. Roter Blitz statt grün = Knopfzelle bald leer (VDD < 2,3 V in Ruhe). Die LED-Blitze sind absichtlich nur 5 ms kurz, weil die LED mehr Strom zieht als der ganze Chip.

## Ohne Schalter: Tiefschlaf

- Im Betrieb bleibt die Verbindung stehen, die CPU schläft zwischen den Tastenabfragen. Die Verbindungsparameter (15–30 ms, Slave-Latenz 20) halten den Funk in Ruhe sparsam, ein Tastendruck geht trotzdem sofort raus.
- **15 min ohne Tastendruck** (oder **60 s ohne Verbindung**) geht der nRF52840 in **System OFF**: Funk, Takt und RAM aus, nur die zwei Tasten-Pins überwachen den Pegel. Erwartet sind wenige µA (laut Elektronik-Thread ca. 2,4 µA gemessen). Der Onboard-Akkuteiler ist abgeschaltet und zieht nichts. Grob geschätzt hält eine CR2032 (ca. 220 mAh) damit 2 bis 4 Jahre, wenn ein paar Stunden pro Woche gespielt wird; das muss am fertigen Aufbau gemessen werden.
- **Aufwecken mit jeder Taste.** Die Fernbedienung startet neu und verbindet sich mit dem gekoppelten Tablet (etwa 1–2 s). Der Weckdruck geht nicht verloren: Er wird gesendet, sobald die Verbindung verschlüsselt steht, aber nur innerhalb von 5 s. Sonst wird er verworfen, damit kein veralteter Punkt ankommt.
- **Klemmende Taste** (im Gehäuse, Hosentasche): Eine Taste, die 30 s ohne Änderung gedrückt bleibt, schickt die Fernbedienung schlafen. Diese Taste weckt dann nur beim Loslassen, und die Firmware schläft sofort weiter, ohne Bluetooth zu starten. So leert eine eingeklemmte Taste die Knopfzelle nicht.
- **Zelle leer:** VDD unter 1,9 V (in Ruhe gemessen) sofort Tiefschlaf (3× rot). Der Ladestand geht als Bluetooth-Batteriedienst ans Tablet.
- **Knopfzellenfreundlich:** Sendeleistung 0 dBm (reicht übers Spielfeld), kurze LED-Blitze, Spannung wird intern über VDD gemessen, ohne Teiler.
- Der unbenutzte QSPI-Flash auf dem XIAO wird in Deep Power-Down geschaltet.

## Hardware und Pinbelegung

Abgestimmt mit dem Elektronik-Thread (Doku dort: `hardware/elektronik/README.md`).

| Funktion | XIAO-Pin | nRF52840 | Hinweis |
|---|---|---|---|
| Taste OBEN = Punkt links (Draufsicht, USB-C rechts) | D7 | P1.12 | gegen GND, interner Pull-up |
| Taste UNTEN = Punkt rechts | D8 | P1.13 | gegen GND, interner Pull-up |
| Zellspannung | – | intern (VDD) | VDD = Zelle − Schottky (0,2–0,4 V) |
| Teiler-Enable | – | P0.14 | Eingang, Onboard-Teiler bleibt aus |
| LED rot/grün/blau | – | P0.26 / P0.30 / P0.06 | Onboard-RGB, aktiv LOW |
| Knopfzelle | 3V3 / GND | – | CR2032 über Schottky BAT85 an 3V3, 100 µF Keramik als Puffer |

Board: **Seeed XIAO nRF52840** (ohne „Sense“). Der Nachbau **Super52840** hat dieselben Pins (`112` = D7, `113` = D8) und nutzt dieselbe Datei, Aufbau in `hardware/super52840`; vor dem Aufspielen in `INFO_UF2.TXT` prüfen, dass SoftDevice S140 7.x drauf ist. Andere Pins stellt man in `satzball-remote/config.h` ein.

## Bauen und Aufspielen

**Einfach (ohne Entwicklungsumgebung):** XIAO per USB-C anschließen, den Reset-Taster zweimal schnell drücken. Es erscheint ein USB-Laufwerk (z. B. `XIAO-SENSE`). Die Datei `satzball-remote.uf2` aus den Projektdateien darauf ziehen. Fertig.

**Mit der Arduino-IDE:**

1. Unter *Einstellungen › Zusätzliche Boardverwalter-URLs* eintragen: `https://files.seeedstudio.com/arduino/package_seeeduino_boards_index.json`
2. Im Boardverwalter **„Seeed nRF52 Boards“** installieren (nicht „Seeed nRF52 mbed-enabled Boards“, das hat kein Bluefruit).
3. Board **„Seeed XIAO nRF52840“** wählen, `firmware/satzball-remote/satzball-remote.ino` öffnen, hochladen.

Getestet: Kompiliert mit Seeed nRF52 Boards 1.1.13 (122 KB Flash, 15 KB RAM). Die Tastenauswertung hat einen Host-Test: `make -C firmware/test`.

USB darf beim Aufspielen stecken, während die Zelle drin ist: Die Schottky-Diode sperrt den Rückstrom in die Zelle.

**Debuggen:** In `config.h` `DEBUG_SERIAL 1` setzen; Meldungen kommen über USB-Seriell (115200).

## Variante E73 (frei verdrahtet, ohne XIAO)

Für die kleinere, günstigere Bauform mit dem Funkmodul Ebyte E73-2G4M08S1C ([`hardware/e73`](../hardware/e73/README.md)) gibt es eine eigene Board-Definition in [`e73-board/`](e73-board/README.md). Der Code ist derselbe; mit dem Board „Satzball E73“ gelten andere Pins, eine einfarbige LED (Blinkmuster statt Farben) und Spannungsschwellen ohne Diode. Aufgespielt wird per SWD mit einem Raspberry Pi Pico.

## Koppeln

1. Erste Inbetriebnahme: Knopfzelle einlegen oder eine Taste drücken. Die LED blitzt alle 3 s kurz blau.
2. Am Tablet unter Bluetooth **„Satzball“** koppeln. Danach verbindet sich die Fernbedienung nach jedem Aufwachen von selbst.
3. Neues Tablet: beide Tasten 6 s halten, dann ist die Fernbedienung 3 min lang für eine neue Kopplung sichtbar.

Hinweis iPad/Android: Solange eine Bluetooth-Tastatur verbunden ist, blendet das Tablet die Bildschirmtastatur meist aus. Zum Eintippen neuer Spielernamen die Fernbedienung kurz schlafen lassen oder am Tablet trennen.

## Was noch auf echter Hardware zu prüfen ist

- Ruhestrom in System OFF nachmessen (Ziel < 5 µA).
- Ob die Zelle beim Verbindungsaufbau stabil bleibt (mit Elko parallel zur Zelle, siehe Elektronik).
- Dass der Weckdruck nach dem Aufwachen ankommt, mit iPad und Android (Wiederverbindungszeit hängt vom Tablet ab; bei Bedarf `WAKE_SEND_TIMEOUT_MS` anpassen).
- Ob `GPREGRET2` den Neustart aus System OFF übersteht (Bootloader). Falls nicht, funktioniert alles weiter, nur weckt eine klemmende Taste beim Loslassen dann für 60 s Bluetooth, bevor die Fernbedienung wieder schläft.
