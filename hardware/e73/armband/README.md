# Satzball-Fernbedienung im Uhr-Gehäuse (Apple-Watch-Band, E73 + CR2016)

Gehäuse 36,9 × 42 × 6,6 mm, Entwurf nur am Modell geprüft, nicht gebaut. Vor dem Bau von jemandem mit Elektronik-Erfahrung prüfen lassen.

- **Lochraster (bevorzugt):** [`lochraster/lochraster-plan.pdf`](lochraster/lochraster-plan.pdf), 7 × 10 Löcher, 1,6 mm, runder Ausschnitt; liegt neben der Zelle. `python3 lochraster/plan.py` prüft die Verdrahtung und zeichnet neu. Drucken: `haube.stl` + `bodendeckel.stl`.
- **PCB:** [`pcb/`](pcb/), 21,0 × 25,6 × **0,6 mm** (Dicke beim Bestellen angeben), liegt über der Zelle, Pluskontakt als blanke Fläche (Oberfläche: bleifreies HASL reicht, ENIG hält länger blank, ist aber deutlich teurer). `python3 pcb/tools/gen_pcb_armband.py --fertigung`. Drucken: `haube.stl` + `bodendeckel-pcb.stl` (höhere Auflagen).

Bei beiden: Rand und Außenseite der Zelle sind Plus. Die Minusfeder muss bis 3 mm hinter den Zellrand mit Kapton isoliert sein. Der Bodendeckel ist nur gerastet, Knopfzellen gehören nicht in Kinderhände.
Haube mit der Oberseite aufs Druckbett, Bodendeckel mit der Außenseite nach unten, beide ohne Stützen.
