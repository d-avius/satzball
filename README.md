# Satzball

Badminton-Punktezähler für Tablet oder E-Book-Reader am Spielfeldrand. Bedienung per Antippen oder mit einer kleinen Bluetooth-Maus.

Satzball ist eine statische Web-App (PWA) ohne Server, Konto oder Build-System. Spiele werden auf dem Gerät gespeichert und ausgewertet: Rangliste und Partner-Analyse für Doppel.

| Datei | Inhalt |
|---|---|
| `index.html` | Oberfläche |
| `style.css` | Gestaltung, inkl. E-Ink-Modus |
| `app.js` | Zählung, Spielerliste, Speicherung, Auswertung, Import/Export |
| `sw.js` | Service Worker: App läuft nach dem ersten Aufruf offline |
| `manifest.webmanifest`, `icons/` | Installation auf dem Startbildschirm |

## Bedienung

| Eingabe | Aktion |
|---|---|
| Hälfte antippen | Punkt für diese Seite |
| Linksklick / Rechtsklick (überall) | Punkt für links / rechts |
| Mausrad ↓ oder Mittelklick | Rückgängig |
| Mausrad ↑ | Wiederholen |
| Pfeiltasten ← / → (z. B. Presenter-Fernbedienung) | Punkt für links / rechts |
| Pfeil ↓ / Backspace, Pfeil ↑ | Rückgängig, Wiederholen |
| Leertaste / Enter | Nächsten Satz starten |

Mit der Maus muss man nicht zielen, nur die richtige Taste drücken. Eine einstellbare **Doppelklick-Sperre** verhindert versehentliche Doppelpunkte.

## Funktionen

- Zählung nach offiziellen Regeln: 21 Punkte mit 2 Punkten Abstand, höchstens 30. Alternativ 15 (max. 21) oder 11 (max. 15) Punkte.
- 1 Satz, 2 aus 3 oder 3 aus 5 Sätze.
- Einzel und Doppel. Im Doppel werden die Aufschlagpositionen nach den Regeln mitgeführt. Ein Mini-Spielfeld zeigt, wer von wo zu wem aufschlägt.
- Pause bei der Hälfte der Satzpunkte (60-s-Countdown) und zwischen den Sätzen (2 min).
- Automatischer Seitenwechsel nach jedem Satz und im Entscheidungssatz bei 11.
- Unbegrenztes Rückgängig/Wiederholen, Punkteverlauf, Satzergebnisse, Spieldauer.
- Spielerliste: Spieler werden beim neuen Spiel ausgewählt statt getippt. Teams lassen sich zufällig mischen oder nach Wertung ausgleichen. Revanche mit einem Klick.
- Die Teamfarben wandern beim Seitenwechsel mit.
- **Zwei Ansichten:** „Große Zahlen“ oder „Spielfeld“. Die Spielfeld-Ansicht zeigt ein maßstabsgetreues Badmintonfeld mit allen Linien. Nach jedem Punkt laufen die Spieler-Markierungen in ihre neuen Aufschlagfelder; Aufschläger, Rückschläger, beide Aufschlagfelder und die Aufschlagrichtung sind hervorgehoben. Vorher erscheint nach jedem Punkt kurz der Spielstand bildschirmfüllend über dem abgedunkelten Feld; erst wenn er wieder verschwunden ist, beginnt die Aufschlag-Animation.
- **Drei Anzeigen:** „Schwarz“ (Standard: weiße Schrift auf Schwarz), „Weiß“ für E-Ink (dieselbe Gestaltung umgekehrt, ohne Animationen) und „Farbe“. Die aufschlagende Seite erkennt man an einem Balken oben und der Markierung „Aufschlag von rechts/links“.
- Der laufende Spielstand übersteht ein Neuladen.
- Bildschirm bleibt an (Wake Lock API), Vollbild-Taste.

## Speicherung und Auswertung

- Jedes beendete Spiel mit Spielern aus der Liste wird automatisch gespeichert (Datum, Teams, Satzergebnisse, Sieger). Nimmt man den letzten Punkt zurück, wird der Eintrag wieder entfernt.
- **Rangliste** mit Elo-Wertung: Alle starten bei 1000, ein Sieg gegen stärkere Gegner bringt mehr. Im Doppel zählt der Schnitt beider Partner. Dazu Form der letzten 5 Spiele, Siegquote, Satz- und Punktebilanz. Platzierung ab 3 Spielen.
- **Wer passt zusammen?** Für jedes Doppelpaar (ab 2 gemeinsamen Spielen) werden die tatsächlichen Siege mit den erwarteten verglichen. Plus heißt: Die beiden gewinnen zusammen öfter, als ihre Einzelstärke vermuten lässt. Filterbar nach Spieler.
- Filter nach Spielart (Einzel/Doppel) und Zeitraum. Spiele können gelöscht werden.
- Ohne eigene Daten zeigt die Auswertung auf Wunsch erfundene Beispieldaten an. Diese werden nicht gespeichert.

## Daten und Abgleich zweier Tablets

Die Daten liegen nur im Browser des Geräts (`localStorage`). Unter **Menü › Spieler & Daten**:

- **Exportieren / Teilen**: speichert alle Spieler und Spiele als JSON-Datei.
- **Importieren**: führt eine Exportdatei mit den eigenen Daten zusammen. Vorhandene Spiele werden über ihre ID erkannt und nicht doppelt gezählt, gelöschte Spiele bleiben gelöscht. Spieler mit gleichem Namen werden zusammengeführt.

Zwei Tablets gleicht man ab, indem man auf beiden exportiert und die Datei jeweils auf dem anderen importiert. Der Export dient zugleich als Sicherung: Wer die Browserdaten löscht, löscht auch die Spiele.

Das Datenformat ist so angelegt, dass später ein automatischer Abgleich über einen Cloud-Dienst (z. B. Supabase) ergänzt werden kann.

## Auf dem Tablet nutzen

1. Den Ordner über HTTPS bereitstellen, z. B. mit GitHub Pages, Netlify oder Cloudflare Pages. Service Worker, Wake Lock und Vollbild brauchen HTTPS. Die Spieldaten liegen nicht im Repository, sondern nur auf dem Tablet. Das Repository kann also auch öffentlich sein.
2. Im Browser öffnen und „Zum Startbildschirm hinzufügen“ bzw. „App installieren“. Danach startet Satzball auch ohne Internet.
3. Nach Änderungen an den App-Dateien `VERSION` in `sw.js` erhöhen, damit die Tablets die neue Version laden.
4. Gegen versehentliches Verlassen: unter Android **App anheften**, auf dem iPad **Geführter Zugriff**.

**Eigene Fernbedienung:** Unter [`firmware/`](firmware/README.md) liegt die Firmware für eine selbstgebaute Zwei-Tasten-Fernbedienung (Seeed XIAO nRF52840, Bluetooth-Tastatur, ohne Schalter). Links/rechts zählt einen Punkt, beide gleichzeitig nimmt ihn zurück. Eine kleinere, günstigere Bauform ohne XIAO und ohne Platine steht unter [`hardware/e73/`](hardware/e73/README.md).

> Hinweis: Viele günstige „Mini-Bluetooth-Fernbedienungen“ senden Lauter/Leiser-Tasten statt Mausklicks. Die kann ein Browser nicht abfangen. Für solche Geräte bräuchte man eine kleine native Hülle (z. B. Capacitor) um dieselbe Web-App.

## Geeignete Geräte

Zwei Stunden Akku schafft praktisch jedes Tablet, auch gebraucht. Wichtiger sind ein Display ab 10 Zoll und eine matte Oberfläche bzw. matte Schutzfolie gegen Spiegelungen vom Hallenlicht.

| Gerät | Display | Bemerkung |
|---|---|---|
| Apple iPad 6./7./8. Gen | 9,7–10,2" | Gut verarbeitet, helles Display, Bluetooth-Maus ab iPadOS 13.4 |
| Samsung Galaxy Tab A8 | 10,5" | Solide und günstig |
| Samsung Galaxy Tab A9+ / Xiaomi Redmi Pad SE | 11" | Größer, länger mit Updates versorgt |
| Lenovo Tab M10 (Plus) | 10,1–10,6" | Am günstigsten, Display etwas dunkler |
| Onyx Boox (z. B. Note Air) | 10,3" E-Ink | Perfekt ablesbar, lange Laufzeit, aber teuer und träge |

Kindle und Tolino eignen sich nicht: Ihr Browser ist zu eingeschränkt, und Bluetooth-Mäuse werden nicht unterstützt.

## Ideen für später

- Automatischer Abgleich über einen Cloud-Dienst statt per Datei
- Paarungsvorschläge für den Abend: wer als Nächstes mit wem spielt, damit alle gleich oft drankommen
- Direkter Vergleich zweier Spieler oder Teams
- Sprachansage des Spielstands („14 – 12, Aufschlag Clara“)
- Zweites Gerät als Zuschaueranzeige spiegeln
- Turniermodus mit Spielplan und Ergebnisliste
- Optionaler Signalton bei Satz- oder Matchball
