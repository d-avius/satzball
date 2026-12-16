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
    fp='satzball:Seeed_XIAO_THT_Stiftleiste', refpos=(XX, XY-17.78), valpos=(XX, XY+17.78),
    extra={'Bezug': 'Seeed Studio 102010448 (ohne Sense), mit oder ohne vorgelötete Stiftleiste'})
L = XX - 12.7; R = XX + 12.7
pin_y = lambda ly: round(XY - ly, 2)
# D0 = Taste LINKS, D1 = Taste RECHTS, D2..D10 frei
for i in range(2, 11):
    nc(L, pin_y(12.7 - 2.54*i))
nc(R, pin_y(12.7)); nc(R, pin_y(10.16))  # 5V, 3V3

# ---- Taster ----
yL, yR = pin_y(12.7), pin_y(10.16)   # 88.9, 91.44
SX = 101.6
sym('Switch:SW_Push', 'SW1', 'Taste LINKS', SX, 88.9, ['1', '2'], rot=180, fp='satzball:SW_Tactile_12x12mm_Lochraster',
    refpos=(SX, 85.09), valpos=(SX, 92.71), extra={'Bezug': 'Kurzhubtaster 12x12x7,3 mm THT + Kappe'})
sym('Switch:SW_Push', 'SW2', 'Taste RECHTS', SX, 104.14, ['1', '2'], fp='satzball:SW_Tactile_12x12mm_Lochraster',
    refpos=(SX, 100.33), valpos=(SX, 107.95), extra={'Bezug': 'Kurzhubtaster 12x12x7,3 mm THT + Kappe'})
wire((SX + 5.08, 88.9), (L, 88.9)); label('TASTE_LINKS', 111.76, 88.9)
wire((SX + 5.08, 104.14), (119.38, 104.14), (119.38, 91.44), (L, 91.44)); label('TASTE_RECHTS', 121.92, 91.44)
wire((SX - 5.08, 88.9), (SX - 5.08, 104.14), (SX - 5.08, 111.76)); junction(SX - 5.08, 104.14)
pwr('GND', SX - 5.08, 111.76)

# ---- Masse und Akku ----
gy = pin_y(-12.7)  # 114.3
wire((R, gy), (R + 2.54, gy), (R + 2.54, gy + 5.08))
pwr('GND', R + 2.54, gy + 5.08)
wire((SX - 5.08, 111.76), (SX - 10.16, 111.76)); pwr('FLAG', SX - 10.16, 111.76)
bp, bm = pin_y(2.54), pin_y(-2.54)   # 99.06, 104.14
BX = 193.04
sym('Device:Battery_Cell', 'BT1', 'LiPo 3,7 V 402535', BX, bp + 5.08, ['1', '2'], on_board=False,
    refpos=(BX + 3.81, bp + 2.54), valpos=(BX + 3.81, bp + 6.35),
    extra={'Bezug': 'LiPo 1S 402535 (~300 mAh) mit Schutzschaltung (PCM), Kabel direkt an XIAO-Pads BAT+/BAT-'})
wire((R, bp), (180.34, bp), (BX, bp)); pwr('FLAG', 180.34, bp); junction(180.34, bp)
label('VBAT', 170.18, bp)
wire((R, bm), (172.72, bm), (172.72, bm + 7.62))
wire((BX, bp + 7.62), (BX, bp + 12.7))
pwr('GND', 172.72, bm + 7.62); pwr('GND', BX, bp + 12.7)

notes = [
 'Satzball-Fernbedienung: 2 Taster, kein Ein/Aus-Schalter.',
 'Taster schalten gegen GND, interne Pull-ups des nRF52840 (ca. 13 kOhm), keine externen Bauteile.',
 'Ruhezustand: System OFF, Aufwecken über GPIO-SENSE (low) an D0/D1. Ruhestrom ca. 2-3 uA.',
 'Laden über USB-C des XIAO (Onboard-Lader BQ25101, 50 oder 100 mA).',
 'Akkuspannung: Onboard-Teiler an P0.31 (AIN7), Freigabe P0.14 = LOW (nie HIGH setzen).',
 'BAT+/BAT- sind Lötpads auf der XIAO-Unterseite, nicht auf dem Lochraster.',
 'Beide Tasten gleichzeitig = Rückgängig (Firmware).',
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
    (rev "1")
    (comment 1 "Seeed XIAO nRF52840, 2 Taster, LiPo, Lochraster 11 x 15")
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
