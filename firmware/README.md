# Firmware der Satzball-Fernbedienung

Zwei Tasten, kein Schalter. Die Fernbedienung meldet sich am Tablet als Bluetooth-Tastatur **„Satzball“** und sendet die Tasten, die die Satzball-App schon versteht. An der App ändert sich nichts.

## Bedienung

| Geste | Aktion in der App | gesendete Taste |
|---|---|---|
| links kurz | Punkt links (startet nach Satzende auch den nächsten Satz) | Pfeil ← |
| rechts kurz | Punkt rechts | Pfeil → |
| **beide gleichzeitig** | Rückgängig | Backspace |
| beide 1,5 s halten (LED blinkt blau, dann loslassen) | Wiederholen | Pfeil ↑ |
| beide 6 s halten (LED blinkt türkis) | Kopplungen löschen, neu koppeln | – |
| eine Taste 3 s halten | Status: Akku grün/gelb/rot, danach blau = verbunden, schnell blau = sucht | – |

**Wie Einzel- und Doppeldruck unterschieden werden:** Ausgewertet wird beim Loslassen, nicht beim Drücken. Eine Geste dauert vom ersten Drücken bis beide Tasten wieder los sind. Waren dazwischen irgendwann beide gleichzeitig gedrückt, ist es Rückgängig, sonst ein Punkt. Es ist also egal, welche Taste minimal früher kam oder zuerst losgelassen wird, und ein Doppeldruck zählt nie versehentlich einen Punkt. Ein Punkt kommt dadurch etwa 0,1 s nach dem Drücken an, also beim Loslassen. Entprellung: 25 ms. Auch ein langer Druck (bis 3 s) zählt noch als Punkt.

Grüner LED-Blitz = Taste gesendet. Roter Blitz statt grün = Akku bald leer (< 3,5 V).

## Ohne Schalter: Tiefschlaf

- Im Betrieb bleibt die Verbindung stehen, die CPU schläft zwischen den Tastenabfragen. Die Verbindungsparameter (15–30 ms, Slave-Latenz 20) halten den Funk in Ruhe sparsam, ein Tastendruck geht trotzdem sofort raus.
- **15 min ohne Tastendruck** (oder **60 s ohne Verbindung**) geht der nRF52840 in **System OFF**: Funk, Takt und RAM aus, nur die zwei Tasten-Pins überwachen den Pegel. Erwartet sind wenige µA (laut Elektronik-Thread ca. 2,4 µA gemessen; dazu kommen ca. 2,7 µA für den Akku-Spannungsteiler, der laut Seeed-Wiki dauerhaft aktiv bleiben muss). Ein 300-mAh-Akku hält so im Schlaf weit über ein Jahr.
- **Aufwecken mit jeder Taste.** Die Fernbedienung startet neu und verbindet sich mit dem gekoppelten Tablet (etwa 1–2 s). Der Weckdruck geht nicht verloren: Er wird gesendet, sobald die Verbindung verschlüsselt steht, aber nur innerhalb von 5 s. Sonst wird er verworfen, damit kein veralteter Punkt ankommt.
- **Klemmende Taste** (im Gehäuse, Hosentasche): Eine Taste, die 30 s ohne Änderung gedrückt bleibt, schickt die Fernbedienung schlafen. Diese Taste weckt dann nur beim Loslassen, und die Firmware schläft sofort weiter, ohne Bluetooth zu starten. So leert eine eingeklemmte Taste den Akku nicht.
- **Akkuschutz:** unter 3,3 V sofort Tiefschlaf (3× rot). Der Akkustand geht als Bluetooth-Batteriedienst ans Tablet.
- Der unbenutzte QSPI-Flash auf dem XIAO wird in Deep Power-Down geschaltet.

## Hardware und Pinbelegung

Abgestimmt mit dem Elektronik-Thread (Doku dort: `hardware/elektronik/README.md`).

| Funktion | XIAO-Pin | nRF52840 | Hinweis |
|---|---|---|---|
| Taste LINKS (Draufsicht, USB-C unten) | D0 | P0.02 | gegen GND, interner Pull-up |
| Taste RECHTS | D1 | P0.03 | gegen GND, interner Pull-up |
| Akkuspannung | – | P0.31 (AIN7) | Onboard-Teiler 1 MΩ/510 kΩ |
| Teiler-Enable | – | P0.14 | **dauerhaft LOW** |
| LED rot/grün/blau | – | P0.26 / P0.30 / P0.06 | Onboard-RGB, aktiv LOW |
| Ladestrom | – | P0.13 | LOW = 100 mA (Standard hier), Eingang = 50 mA |
| Akku | BAT+/BAT− | – | LiPo 1S, z. B. 402535 (ca. 300 mAh), Laden über USB-C |

Board: **Seeed XIAO nRF52840** (ohne „Sense“). Andere Pins stellt man in `satzball-remote/config.h` ein.

## Bauen und Aufspielen

**Einfach (ohne Entwicklungsumgebung):** XIAO per USB-C anschließen, den Reset-Taster zweimal schnell drücken. Es erscheint ein USB-Laufwerk (z. B. `XIAO-SENSE`). Die Datei `satzball-remote.uf2` aus den Projektdateien darauf ziehen. Fertig.

**Mit der Arduino-IDE:**

1. Unter *Einstellungen › Zusätzliche Boardverwalter-URLs* eintragen: `https://files.seeedstudio.com/arduino/package_seeeduino_boards_index.json`
2. Im Boardverwalter **„Seeed nRF52 Boards“** installieren (nicht „Seeed nRF52 mbed-enabled Boards“, das hat kein Bluefruit).
3. Board **„Seeed XIAO nRF52840“** wählen, `firmware/satzball-remote/satzball-remote.ino` öffnen, hochladen.

Getestet: Kompiliert mit Seeed nRF52 Boards 1.1.13 (122 KB Flash, 15 KB RAM). Die Tastenauswertung hat einen Host-Test: `make -C firmware/test`.

**Debuggen:** In `config.h` `DEBUG_SERIAL 1` setzen; Meldungen kommen über USB-Seriell (115200).

## Koppeln

1. Erste Inbetriebnahme: Akku anschließen oder eine Taste drücken. Die LED blitzt alle 3 s kurz blau.
2. Am Tablet unter Bluetooth **„Satzball“** koppeln. Danach verbindet sich die Fernbedienung nach jedem Aufwachen von selbst.
3. Neues Tablet: beide Tasten 6 s halten, dann ist die Fernbedienung 3 min lang für eine neue Kopplung sichtbar.

Hinweis iPad/Android: Solange eine Bluetooth-Tastatur verbunden ist, blendet das Tablet die Bildschirmtastatur meist aus. Zum Eintippen neuer Spielernamen die Fernbedienung kurz schlafen lassen oder am Tablet trennen.

## Was noch auf echter Hardware zu prüfen ist

- Ruhestrom in System OFF nachmessen (Ziel < 6 µA mit Teiler).
- Dass der Weckdruck nach dem Aufwachen ankommt, mit iPad und Android (Wiederverbindungszeit hängt vom Tablet ab; bei Bedarf `WAKE_SEND_TIMEOUT_MS` anpassen).
- Ob `GPREGRET2` den Neustart aus System OFF übersteht (Bootloader). Falls nicht, funktioniert alles weiter, nur weckt eine klemmende Taste beim Loslassen dann für 60 s Bluetooth, bevor die Fernbedienung wieder schläft.
