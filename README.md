# Satzball

Badminton-Punktezähler für Tablet oder E-Book-Reader am Spielfeldrand. Bedienung per Antippen oder mit einer kleinen Bluetooth-Maus.

Satzball ist eine einzelne HTML-Datei (`index.html`). Sie braucht keinen Server, kein Konto und kein Build-System: im Browser öffnen, fertig.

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
- Spielernamen; die Teamfarben wandern beim Seitenwechsel mit.
- **E-Ink-Modus**: reines Schwarz/Weiß, keine Animationen, die aufschlagende Seite wird invertiert dargestellt.
- Der Spielstand wird im Browser gespeichert (`localStorage`) und übersteht ein Neuladen.
- Bildschirm bleibt an (Wake Lock API), Vollbild-Taste.

## Auf dem Tablet nutzen

1. Die Datei über HTTPS bereitstellen, z. B. mit GitHub Pages. Wake Lock und Vollbild brauchen einen sicheren Kontext.
2. Im Browser öffnen und „Zum Startbildschirm hinzufügen“.
3. Gegen versehentliches Verlassen: unter Android **App anheften**, auf dem iPad **Geführter Zugriff**.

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

- Offline-Installation als PWA (Manifest und Service Worker)
- Sprachansage des Spielstands („14 – 12, Aufschlag Clara“)
- Zweites Gerät als Zuschaueranzeige spiegeln
- Vereins- oder Turniermodus mit gespeicherten Spielern, Statistik und Ergebnisliste
- Optionaler Signalton bei Satz- oder Matchball
