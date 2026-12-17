#!/usr/bin/env python3
"""Erzeugt Projekt-Symbolbibliothek und Footprints (Lochraster) der Satzball-Fernbedienung."""
import os, uuid
HERE = os.path.dirname(os.path.abspath(__file__))
K = os.path.join(HERE, '..', 'kicad')
U = lambda: str(uuid.uuid4())
F = '(effects (font (size 1.27 1.27)))'
FH = '(effects (font (size 1.27 1.27)) hide)'

# ---------- Symbol Seeed XIAO nRF52840 ----------
left = [(f'D{i}', f'{i+1}' if i < 7 else f'{i+1}') for i in range(11)]
# Padnummern wie Footprint (DIP-Zählung, Draufsicht USB oben):
# 1..7 = D0..D6 links oben->unten, 8=D7 rechts unten .. 11=D10, 12=3V3, 13=GND, 14=5V rechts oben
gpio = {0:'P0.02',1:'P0.03',2:'P0.28',3:'P0.29',4:'P0.04',5:'P0.05',6:'P1.11',7:'P1.12',8:'P1.13',9:'P1.14',10:'P1.15'}
pins = []
for i in range(11):
    y = 12.7 - 2.54*i
    pins.append(f'(pin bidirectional line (at -12.7 {y:.2f} 0) (length 2.54) (name "D{i}/{gpio[i]}" {F}) (number "{i+1}" {F}))')
right = [('5V','14','power_out',12.7), ('3V3','12','power_out',10.16), ('BAT+','15','power_in',2.54),
         ('BAT-','16','passive',-2.54), ('GND','13','power_in',-12.7)]
for n, num, t, y in right:
    pins.append(f'(pin {t} line (at 12.7 {y:.2f} 180) (length 2.54) (name "{n}" {F}) (number "{num}" {F}))')
sym = f'''(kicad_symbol_lib (version 20220914) (generator satzball_gen)
  (symbol "Seeed_XIAO_nRF52840" (pin_names (offset 1.016)) (in_bom yes) (on_board yes)
    (property "Reference" "U" (at 0 17.78 0) {F})
    (property "Value" "Seeed_XIAO_nRF52840" (at 0 -17.78 0) {F})
    (property "Footprint" "satzball:Seeed_XIAO_Lochraster_flach" (at 0 -20.32 0) {FH})
    (property "Datasheet" "https://wiki.seeedstudio.com/XIAO_BLE/" (at 0 -22.86 0) {FH})
    (property "ki_description" "Seeed Studio XIAO nRF52840 (BLE 5, LiPo-Lader, USB-C). BAT+/BAT- sind Lötpads auf der Unterseite." (at 0 0 0) {FH})
    (symbol "Seeed_XIAO_nRF52840_0_1"
      (rectangle (start -10.16 15.24) (end 10.16 -15.24) (stroke (width 0.254) (type default)) (fill (type background)))
    )
    (symbol "Seeed_XIAO_nRF52840_1_1"
      {chr(10).join("      "+p for p in pins)}
    )
  )
)
'''
open(os.path.join(K, 'satzball.kicad_sym'), 'w').write(sym)

# ---------- Footprint XIAO auf Stiftleiste ----------
def pad(n, x, y, shape='circle'):
    return f'  (pad "{n}" thru_hole {shape} (at {x:.2f} {y:.2f}) (size 1.7 1.7) (drill 1.0) (layers "*.Cu" "*.Mask") (tstamp {U()}))'
def cpad(n, x, y):
    return f'  (pad "{n}" smd roundrect (at {x:.2f} {y:.2f}) (size 1.6 1.2) (layers "F.Cu" "F.Mask") (roundrect_rratio 0.25) (tstamp {U()}))'
lines = []
for n in range(1, 8):
    lines.append(cpad(n, -7.62, -7.62 + 2.54*(n-1)))
for n in range(8, 15):
    lines.append(cpad(n, 7.62, 7.62 - 2.54*(n-8)))
# BAT+/BAT- liegen auf der XIAO-Unterseite und werden hier nicht benutzt.
# Platzhalter-Pads (klein, F.Cu, am USB-fernen Ende), damit Symbol und Footprint zusammenpassen.
lines.append(f'  (pad "15" smd rect (at -1.3 9.8) (size 0.8 0.8) (layers "F.Cu") (tstamp {U()}))')
lines.append(f'  (pad "16" smd rect (at 1.3 9.8) (size 0.8 0.8) (layers "F.Cu") (tstamp {U()}))')
def rect(layer, x1, y1, x2, y2, w):
    return '\n'.join(f'  (fp_line (start {a} {b}) (end {c} {d}) (stroke (width {w}) (type solid)) (layer "{layer}") (tstamp {U()}))'
                     for a,b,c,d in [(x1,y1,x2,y1),(x2,y1,x2,y2),(x2,y2,x1,y2),(x1,y2,x1,y1)])
fp = f'''(footprint "Seeed_XIAO_Randkontakte" (version 20221018) (generator satzball_gen)
  (layer "F.Cu")
  (descr "Seeed XIAO (21 x 17,8 mm) flach auf die Lochrasterplatine geklebt, Anschluss über kurze isolierte Drähte an den Randkontakten (nichts durch die Platine), Reihenabstand 15,24 mm. USB-C an der Schmalseite bei -y. Pads 15/16 = BAT+/BAT- (nur Platzhalter, nicht verwendet).")
  (tags "XIAO nRF52840 Seeed Lochraster")
  (attr smd)
  (fp_text reference "REF**" (at 0 -12) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))) (tstamp {U()}))
  (fp_text value "Seeed_XIAO_Randkontakte" (at 0 12) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))) (tstamp {U()}))
  (fp_text user "USB-C" (at 0 -8.5) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))) (tstamp {U()}))
{rect("F.Fab", -8.9, -10.5, 8.9, 10.5, 0.1)}
{rect("F.SilkS", -9.0, -10.6, 9.0, 10.6, 0.12)}
{rect("F.Fab", -4.47, -11.7, 4.47, -7.3, 0.1)}
{rect("F.CrtYd", -9.2, -11.9, 9.2, 10.8, 0.05)}
{chr(10).join(lines)}
)
'''
open(os.path.join(K, 'satzball.pretty', 'Seeed_XIAO_Randkontakte.kicad_mod'), 'w').write(fp)

# ---------- Footprint Taster 6x6 auf Lochraster, nur zwei Beine ----------
# Die intern verbundenen Beine (6,5 mm Abstand) liegen hier waagerecht (auf 7,62 mm gebogen), geschaltet wird
# zwischen oben und unten (4,5 mm, auf 5,08 mm gebogen). Die beiden Beine der rechten Seite werden vor dem
# Einsetzen abgeknipst, so dass nur Pad 1 und 2 (linke Seite) durch die Platine gehen. Ursprung = Pad 1.
pads = [pad('1', 0, 0, 'rect'), pad('2', 0, 5.08)]
cx, cy = 3.81, 2.54
fp2 = f'''(footprint "SW_Tactile_6x6mm_Lochraster_2Beine" (version 20221018) (generator satzball_gen)
  (layer "F.Cu")
  (descr "Kurzhubtaster 6 x 6 mm THT (6x6x4,3 mm), Beine auf 7,62 x 5,08 mm gebogen, nur die zwei Beine einer Seite eingelötet (die anderen abgeknipst)")
  (tags "tact switch 6mm Lochraster")
  (attr through_hole)
  (fp_text reference "REF**" (at {cx} -1.8) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))) (tstamp {U()}))
  (fp_text value "SW_6x6" (at {cx} {cy}) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))) (tstamp {U()}))
{rect("F.Fab", cx-3, cy-3, cx+3, cy+3, 0.1)}
{rect("F.CrtYd", cx-3.3, cy-3.3, cx+3.3, cy+3.3, 0.05)}
  (fp_circle (center {cx} {cy}) (end {cx+1.75} {cy}) (stroke (width 0.12) (type solid)) (fill none) (layer "F.SilkS") (tstamp {U()}))
{chr(10).join(pads)}
)
'''
open(os.path.join(K, 'satzball.pretty', 'SW_Tactile_6x6mm_Lochraster_2Beine.kicad_mod'), 'w').write(fp2)

# ---------- Knopfzellen-Halter MPD BHX1-2032-PC auf der Platinenunterseite (Ursprung = Zellmitte) ----------
# Datenblatt: Pins 24,6 mm auseinander, Bohrung 2,03 mm, Pinlinie 5,67 mm von der Zellmitte (zur geschlossenen Seite),
# Isolator 23,11 x 26,3 mm, an den Pin-Laschen 24,8 mm breit, 4,16 mm hoch, Minuskontakt 5 x 5 mm auf der Platine.
# Hier sitzt der Halter UNTEN: Pins von unten durch die Platine, oben verlötet. Minusfläche = Blech auf der Lötseite.
# Die Zelle wird zur -y-Seite (Platinenoberkante) herausgeschoben. Das Minusblech hat eine 2 mm breite Lasche bis 6,1 mm
# unter die Zellmitte, dort geht ein Draht durch ein Loch zur Oberseite (bleibt innerhalb der Minusfläche der CR2032).
bpads = [f'  (pad "1" thru_hole circle (at 12.3 5.67) (size 2.6 2.6) (drill 2.03) (layers "*.Cu" "*.Mask") (tstamp {U()}))',
         f'  (pad "" thru_hole circle (at -12.3 5.67) (size 2.6 2.6) (drill 2.03) (layers "*.Cu" "*.Mask") (tstamp {U()}))',
         f'  (pad "2" smd rect (at 0 0) (size 5.0 5.0) (layers "B.Cu" "B.Mask") (tstamp {U()}))',
         f'  (pad "2" smd rect (at 0 4.3) (size 2.0 3.6) (layers "B.Cu" "B.Mask") (tstamp {U()}))']  # Lasche zum Draht (Loch 5,08 unter der Mitte)
fp4 = f'''(footprint "BatteryHolder_MPD_BHX1-2032-PC_Unterseite" (version 20221018) (generator satzball_gen)
  (layer "F.Cu")
  (descr "MPD BHX1-2032-PC, Halteklammer CR2032, THT, 4,16 mm hoch, auf der Platinenunterseite montiert. Minuskontakt 5 x 5 mm auf der Unterseite (auf Lochraster: verzinntes Blech). https://memoryprotectiondevices.com/datasheets/BHX1-2032-PC/BHX1-2032-PC-datasheet.pdf")
  (tags "CR2032 coin cell retainer bottom")
  (attr through_hole)
  (fp_text reference "REF**" (at 0 -11) (layer "B.SilkS") (effects (font (size 1 1) (thickness 0.15)) (justify mirror)) (tstamp {U()}))
  (fp_text value "BHX1-2032-PC" (at 0 8.5) (layer "B.Fab") (effects (font (size 1 1) (thickness 0.15)) (justify mirror)) (tstamp {U()}))
  (fp_circle (center 0 0) (end 10 0) (stroke (width 0.1) (type solid)) (fill none) (layer "B.Fab") (tstamp {U()}))
{rect("B.Fab", -11.55, -13.15, 11.55, 13.15, 0.1)}
{rect("B.CrtYd", -12.5, -13.4, 12.5, 13.4, 0.05)}
  (fp_text user "Zelle raus" (at 0 -8.0) (layer "B.Fab") (effects (font (size 0.8 0.8) (thickness 0.12)) (justify mirror)) (tstamp {U()}))
{chr(10).join(bpads)}
)
'''
open(os.path.join(K, 'satzball.pretty', 'BatteryHolder_MPD_BHX1-2032-PC_Unterseite.kicad_mod'), 'w').write(fp4)

# ---------- 1206-Kondensator quer über zwei benachbarte Lötaugen ----------
fp3 = f'''(footprint "C_1206_Lochraster" (version 20221018) (generator satzball_gen)
  (layer "F.Cu")
  (descr "SMD-Keramikkondensator 1206 (3,2 x 1,6 mm), quer über zwei benachbarte Lötaugen (2,54 mm) gelötet")
  (tags "capacitor 1206 Lochraster")
  (attr through_hole)
  (fp_text reference "REF**" (at 1.27 -1.8) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))) (tstamp {U()}))
  (fp_text value "C_1206" (at 1.27 1.8) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))) (tstamp {U()}))
{rect("F.Fab", -0.33, -0.8, 2.87, 0.8, 0.1)}
{rect("F.CrtYd", -1.2, -1.2, 3.74, 1.2, 0.05)}
{pad('1', 0, 0, 'rect')}
{pad('2', 2.54, 0)}
)
'''
open(os.path.join(K, 'satzball.pretty', 'C_1206_Lochraster.kicad_mod'), 'w').write(fp3)

open(os.path.join(K, 'sym-lib-table'), 'w').write('(sym_lib_table\n  (lib (name "satzball")(type "KiCad")(uri "${KIPRJMOD}/satzball.kicad_sym")(options "")(descr "Satzball-Fernbedienung"))\n)\n')
open(os.path.join(K, 'fp-lib-table'), 'w').write('(fp_lib_table\n  (lib (name "satzball")(type "KiCad")(uri "${KIPRJMOD}/satzball.pretty")(options "")(descr "Satzball-Fernbedienung, Lochraster"))\n)\n')
print('ok')
