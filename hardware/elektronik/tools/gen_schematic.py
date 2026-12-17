#!/usr/bin/env python3
"""Erzeugt den KiCad-Schaltplan der Satzball-Fernbedienung (KiCad 7-Format, öffnet in 7/8/9)."""
import os, re, uuid
HERE = os.path.dirname(os.path.abspath(__file__))
K = os.path.join(HERE, '..', 'kicad')
SYS = '/usr/share/kicad/symbols'
U = lambda: str(uuid.uuid4())
PROJ = 'satzball-fernbedienung'
ROOT = U()
F = '(effects (font (size 1.27 1.27)))'
FH = '(effects (font (size 1.27 1.27)) hide)'

def extract(path, name, prefix):
    s = open(path).read()
    i = s.index(f'(symbol "{name}"')
    d = 0
    for j in range(i, len(s)):
        if s[j] == '(': d += 1
        elif s[j] == ')':
            d -= 1
            if d == 0: break
    blk = s[i:j+1]
    return blk.replace(f'(symbol "{name}"', f'(symbol "{prefix}:{name}"', 1)

libsyms = [
    extract(os.path.join(K, 'satzball.kicad_sym'), 'Seeed_XIAO_nRF52840', 'satzball'),
    extract(f'{SYS}/Switch.kicad_sym', 'SW_Push', 'Switch'),
    extract(f'{SYS}/Device.kicad_sym', 'Battery_Cell', 'Device'),
    extract(f'{SYS}/Device.kicad_sym', 'D_Schottky', 'Device'),
    extract(f'{SYS}/Device.kicad_sym', 'C', 'Device'),
    extract(f'{SYS}/power.kicad_sym', 'GND', 'power'),
    extract(f'{SYS}/power.kicad_sym', 'PWR_FLAG', 'power'),
]

items = []
pwr_n = [0]
def sym(lib_id, ref, val, x, y, pins, fp='', rot=0, extra=None, on_board=True, refpos=None, valpos=None, hide_ref=False):
    rp = refpos or (x, y-3.81); vp = valpos or (x, y+3.81)
    props = [f'(property "Reference" "{ref}" (at {rp[0]} {rp[1]} 0) {FH if hide_ref else F})',
             f'(property "Value" "{val}" (at {vp[0]} {vp[1]} 0) {F})',
             f'(property "Footprint" "{fp}" (at {x} {y} 0) {FH})',
             f'(property "Datasheet" "~" (at {x} {y} 0) {FH})']
    for k, v in (extra or {}).items():
        props.append(f'(property "{k}" "{v}" (at {x} {y} 0) {FH})')
    items.append(f'''  (symbol (lib_id "{lib_id}") (at {x} {y} {rot}) (unit 1) (in_bom {"yes" if on_board else "yes"}) (on_board {"yes" if on_board else "no"}) (dnp no)
    (uuid {U()})
    {chr(10).join("    "+p for p in props)}
    {" ".join(f'(pin "{p}" (uuid {U()}))' for p in pins)}
    (instances (project "{PROJ}" (path "/{ROOT}" (reference "{ref}") (unit 1))))
  )''')

def pwr(kind, x, y):
    pwr_n[0] += 1
    if kind == 'GND':
        sym('power:GND', f'#PWR0{pwr_n[0]:02d}', 'GND', x, y, ['1'], hide_ref=True, valpos=(x, y+3.81))
    else:
        sym('power:PWR_FLAG', f'#FLG0{pwr_n[0]:02d}', 'PWR_FLAG', x, y, ['1'], hide_ref=True, valpos=(x, y-3.81))

def wire(*pts):
    for (a, b), (c, d) in zip(pts, pts[1:]):
        items.append(f'  (wire (pts (xy {a} {b}) (xy {c} {d})) (stroke (width 0) (type default)) (uuid {U()}))')
def label(t, x, y):
    items.append(f'  (label "{t}" (at {x} {y} 0) (fields_autoplaced) (effects (font (size 1.27 1.27)) (justify left bottom)) (uuid {U()}))')
def nc(x, y):
    items.append(f'  (no_connect (at {x} {y}) (uuid {U()}))')
def text(t, x, y, size=1.27):
    t = t.replace('"', '\\"')
    items.append(f'  (text "{t}" (at {x} {y} 0) (effects (font (size {size} {size})) (justify left bottom)) (uuid {U()}))')
def junction(x, y):
    items.append(f'  (junction (at {x} {y}) (diameter 0) (color 0 0 0 0) (uuid {U()}))')

# ---- XIAO ----
XX, XY = 152.4, 101.6
sym('satzball:Seeed_XIAO_nRF52840', 'U1', 'Seeed XIAO nRF52840', XX, XY, [str(i) for i in range(1, 17)],
    fp='satzball:Seeed_XIAO_Randkontakte', refpos=(XX, XY-17.78), valpos=(XX, XY+17.78),
    extra={'Bezug': 'Seeed Studio XIAO nRF52840 (ohne Sense), ohne Stiftleiste, flach aufgeklebt, Drähte an den Randkontakten'})
L = XX - 12.7; R = XX + 12.7
pin_y = lambda ly: round(XY - ly, 2)
dy = lambda i: pin_y(12.7 - 2.54*i)   # Zeile von D<i>
# D7 = Taste OBEN, D8 = Taste UNTEN, Rest frei
for i in [0, 1, 2, 3, 4, 5, 6, 9, 10]:
    nc(L, dy(i))
for ly in (12.7, 2.54, -2.54):   # 5V, BAT+, BAT- bleiben frei
    nc(R, pin_y(ly))

# ---- Taster ----
SX = 101.6
yO, yU = dy(2), dy(9)
sym('Switch:SW_Push', 'SW1', 'Taste OBEN', SX, yO, ['1', '2'], rot=180, fp='satzball:SW_Tactile_6x6mm_Lochraster_2Beine',
    refpos=(SX, yO - 3.81), valpos=(SX, yO + 3.81), extra={'Bezug': 'Kurzhubtaster 6x6x4,3 mm THT (z. B. C&K PTS636 SP43)'})
sym('Switch:SW_Push', 'SW2', 'Taste UNTEN', SX, yU, ['1', '2'], fp='satzball:SW_Tactile_6x6mm_Lochraster_2Beine',
    refpos=(SX, yU - 3.81), valpos=(SX, yU + 3.81), extra={'Bezug': 'Kurzhubtaster 6x6x4,3 mm THT (z. B. C&K PTS636 SP43)'})
wire((SX + 5.08, yO), (SX + 12.7, yO)); label('TASTE_OBEN', SX + 6.35, yO)
wire((SX + 5.08, yU), (SX + 12.7, yU)); label('TASTE_UNTEN', SX + 6.35, yU)  # Pin 2 = Signal, Pin 1 = GND
wire((L - 10.16, dy(7)), (L, dy(7))); label('TASTE_OBEN', L - 10.16, dy(7))
wire((L - 10.16, dy(8)), (L, dy(8))); label('TASTE_UNTEN', L - 10.16, dy(8))
wire((SX - 5.08, yO), (SX - 5.08, yU), (SX - 5.08, yU + 5.08)); junction(SX - 5.08, yU)
pwr('GND', SX - 5.08, yU + 5.08)
wire((SX - 5.08, yU + 5.08), (SX - 10.16, yU + 5.08)); pwr('FLAG', SX - 10.16, yU + 5.08)

# ---- Masse ----
gy = pin_y(-12.7)
wire((R, gy), (R + 2.54, gy), (R + 2.54, gy + 5.08))
pwr('GND', R + 2.54, gy + 5.08)

# ---- Knopfzelle -> Schottky-Diode -> 3V3 (Regler des XIAO umgangen) ----
v3 = pin_y(10.16)   # 3V3
CX, DX, BX = 175.26, 185.42, 200.66
wire((R, v3), (CX, v3), (DX - 3.81, v3)); junction(CX, v3)
label('3V3', R + 1.27, v3)
sym('Device:C', 'C1', '100µ 6,3 V X5R', CX, v3 + 6.35, ['1', '2'], fp='satzball:C_1206_Lochraster',
    refpos=(CX + 3.81, v3 + 5.08), valpos=(CX + 3.81, v3 + 7.62), extra={'Bezug': 'Keramik 100 µF 6,3 V X5R, 1206 (geringer Leckstrom)'})
wire((CX, v3), (CX, v3 + 2.54))
wire((CX, v3 + 10.16), (CX, v3 + 12.7)); pwr('GND', CX, v3 + 12.7)
sym('Device:D_Schottky', 'D1', 'BAT85', DX, v3, ['1', '2'], fp='Diode_THT:D_DO-35_SOD27_P7.62mm_Horizontal',
    refpos=(DX, v3 - 3.81), valpos=(DX, v3 + 3.81), extra={'Bezug': 'Schottky BAT85 (DO-35): verhindert, dass USB die Knopfzelle lädt'})
wire((DX + 3.81, v3), (BX, v3))
pwr('FLAG', BX, v3)
label('VZELLE', DX + 5.08, v3)
sym('Device:Battery_Cell', 'BT1', 'CR2032', BX, v3 + 5.08, ['1', '2'], fp='satzball:BatteryHolder_MPD_BHX1-2032-PC_Unterseite',
    refpos=(BX + 3.81, v3 + 2.54), valpos=(BX + 3.81, v3 + 6.35),
    extra={'Bezug': 'Knopfzelle CR2032 in Halteklammer MPD BHX1-2032-PC auf der Platinenunterseite'})
wire((BX, v3 + 7.62), (BX, v3 + 12.7)); pwr('GND', BX, v3 + 12.7)

notes = [
 'Satzball-Fernbedienung: 2 Taster, Knopfzelle CR2032, kein Ein/Aus-Schalter.',
 'Taster schalten gegen GND, interne Pull-ups des nRF52840, keine externen Widerstände.',
 'Ruhezustand: System OFF, Aufwecken über GPIO-SENSE (low) an D7/D8.',
 'Die Zelle speist über D1 direkt den 3V3-Pin (Spannungsregler des XIAO umgangen).',
 'D1 sperrt, wenn USB steckt: dann versorgt der XIAO sich selbst, die Zelle wird nicht geladen.',
 'BAT+/BAT- des XIAO bleiben frei (Lader nie an die Knopfzelle!).',
 'C1 puffert die Funk-Stromspitzen (ca. 10 mA) für die hochohmige Knopfzelle.',
]
for i, n in enumerate(notes):
    text(n, 30.48, 137.16 + i*3.81)
text('Satzball-Fernbedienung (BLE-HID), Elektronik', 30.48, 30.48, 2.54)

sch = f'''(kicad_sch (version 20230121) (generator eeschema)
  (uuid {ROOT})
  (paper "A4")
  (title_block
    (title "Satzball-Fernbedienung")
    (date "2026-12-16")
    (rev "6")
    (comment 1 "Seeed XIAO nRF52840, 2 Taster, CR2032 unten, Lochraster 12 x 13")
  )
  (lib_symbols
{chr(10).join(libsyms)}
  )
{chr(10).join(items)}
  (sheet_instances (path "/" (page "1")))
)
'''
open(os.path.join(K, f'{PROJ}.kicad_sch'), 'w').write(sch)
print('ok')
