# Gehäuse, Variante E73

Clip-Gehäuse für die frei verdrahtete Variante (Übersicht: [`../README.md`](../README.md)). Gleiches Prinzip und gleicher Clip wie bei der XIAO-Variante, aber mit Zellfach, Zwischenboden und Halterungen für Modul, Taster und LED.

![Vorschau](export/vorschau.png)

Außenmaße ohne Clip **25,2 × 28,2 × 13,3 mm**, mit Clip 18,7 mm tief.

| Teil | Beschreibung | Druck |
|---|---|---|
| **Unterteil** | Massive Wanne mit rundem Zellfach (Durchlass nach unten), Nut und Schlitzen für die Messingkontakte, Zwischenboden mit Tasterrahmen, LED-Ring und Modulanschlag | Rückseite aufs Bett, ohne Stützen (Fach und Nuten sind Brücken unter 21 mm) |
| **Deckel** | Zwei Federzungen als Tasten, Gelenk rechts; Niederhalter auf dem Modul; Steg, der den Zelldurchlass verschließt. Rastet mit Wulst und Falz | Oberseite aufs Bett |
| **Clip** | wie XIAO-Variante, schmaler (15–17 mm Nut) | auf der Seite liegend |

## Dateien

| Datei | Inhalt |
|---|---|
| `SatzballGehaeuseE73/parameter.py` | Alle Maße und die Geometrie (reines Python) |
| `SatzballGehaeuseE73/SatzballGehaeuseE73.py` | Fusion-Skript (Parameter mit Präfix `sbe_`, damit sie sich nicht mit der XIAO-Variante mischen) |
| `cadquery_export.py` | Baut dieselbe Geometrie mit CadQuery, exportiert STEP und druckfertige STL |
| `elektronik_dummy.py` | Platzhalter für Zelle, Modul, Taster, LED, C1; prüft auf Kollisionen |
| `vorschau.py`, `batteriewechsel.py` | Bilder in `export/` |
| `export/druck/*.stl` | druckfertig ausgerichtet |
| `export/satzball_fernbedienung.step` | Baugruppe für jedes CAD |

In Fusion: wie bei der XIAO-Variante, nur den Ordner `SatzballGehaeuseE73` als Skript hinzufügen.

## Prüfen und exportieren ohne Fusion

```sh
pip install cadquery vtk matplotlib
python cadquery_export.py --pruefen
PYTHONPATH=SatzballGehaeuseE73 python elektronik_dummy.py
xvfb-run -a python vorschau.py && xvfb-run -a python batteriewechsel.py
```

Stand: Alle Teile gültige Volumenkörper, keine Überschneidung untereinander und keine Kollision mit den Platzhaltern; der Weg der Zelle durch den Durchlass ist frei.

## Wichtige Parameter

| Parameter | Standard | Wofür |
|---|---|---|
| `innen_b`, `innen_l` | 22,0 / 25,0 | Innenraum über dem Zwischenboden |
| `tasche_h` | 3,9 | Höhe des Zellfachs (Zelle 3,2 + Minusfeder). Zelle klemmt → größer |
| `zelle_spiel` | 0,25 | radiale Luft der Zelle |
| `modul_h` | 2,5 | Modul inkl. Klebeband; Niederhalter drücken auf diese Höhe |
| `h_oben` | 4,9 | Zwischenboden bis Deckel innen |
| `taster_vorspann` | 0,2 | Luft Nase/Stößel: Taste schwammig → 0; löst selbst aus → größer |
| `zunge_t` | 0,9 | Dicke der Federzungen |
| `rahmen_spiel` | 0,15 | Spiel der Taster im Rahmen |
| `passung`, `clip_passung` | 0,15 | Spiel Deckel/Unterteil bzw. Clip/Nut |
