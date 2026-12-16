#!/usr/bin/env python3
"""Erzeugt die Lochraster-Belegung als KiCad-Platine (benötigt KiCad-Python 'pcbnew').
Jedes Loch (Spalte c, Reihe r) liegt im 2,54-mm-Raster. Leiterbahnen auf B.Cu = Drahtbrücken auf der Lötseite
(wegen des Batteriehalters darüber mit isoliertem Draht ausführen).
Ansicht von oben (Bestückungsseite): Taste OBEN, XIAO quer (USB-C rechts), Taste UNTEN; Knopfzellenhalter auf der Unterseite."""
import os, pcbnew
HERE = os.path.dirname(os.path.abspath(__file__))
K = os.path.normpath(os.path.join(HERE, '..', 'kicad'))
SYSFP = '/usr/share/kicad/footprints'
COLS, ROWS, P = 9, 19, 2.54
OX, OY = 100.0, 100.0
mm = pcbnew.FromMM
def hole(c, r): return pcbnew.VECTOR2I(mm(OX + P/2 + P*c), mm(OY + P/2 + P*r))
def at_hole(pad, c, r, tol=0.3):
    d = pad.GetPosition() - hole(c, r)
    return abs(d.x) <= mm(tol) and abs(d.y) <= mm(tol)

b = pcbnew.NewBoard(os.path.join(K, 'satzball-fernbedienung.kicad_pcb'))
nets = {}
for n in ['GND', '/TASTE_OBEN', '/TASTE_UNTEN', '/VZELLE', '/3V3']:
    ni = pcbnew.NETINFO_ITEM(b, n); b.Add(ni); nets[n] = ni

def place(lib, fpname, libnick, ref, val, c, r, rot, padnets, back=False):
    fp = pcbnew.FootprintLoad(lib, fpname)
    fp.SetReference(ref); fp.SetValue(val)
    fp.SetFPIDAsString(f'{libnick}:{fpname}')
    b.Add(fp)
    fp.SetPosition(hole(c, r))
    if back: fp.Flip(hole(c, r), False)
    fp.SetOrientationDegrees(rot)
    for p in fp.Pads():
        if p.GetNumber() in padnets: p.SetNet(nets[padnets[p.GetNumber()]])
    return fp

LIB = os.path.join(K, 'satzball.pretty')
# Taster: verdrahtete Beine zur Platinenmitte (Reihe 5 bzw. 13), mechanische Beine außen (Reihe 0 bzw. 18)
sw1 = place(LIB, 'SW_Tactile_12x12mm_Lochraster', 'satzball', 'SW1', 'Taste OBEN', 3, 0, 0, {'1': 'GND', '2': '/TASTE_OBEN'})
sw2 = place(LIB, 'SW_Tactile_12x12mm_Lochraster', 'satzball', 'SW2', 'Taste UNTEN', 5, 18, 180, {'1': 'GND', '2': '/TASTE_UNTEN'})
# XIAO quer: Mitte Loch (4,9), USB-C rechts
u1 = place(LIB, 'Seeed_XIAO_THT_Stiftleiste', 'satzball', 'U1', 'Seeed XIAO nRF52840', 4, 9, 270,
           {'3': '/TASTE_OBEN', '10': '/TASTE_UNTEN', '12': '/3V3', '13': 'GND'})
# Schottky-Diode und Puffer-C oben, unter dem XIAO (Bauhöhe < 2,5 mm)
d1 = place(f'{SYSFP}/Diode_THT.pretty', 'D_DO-35_SOD27_P7.62mm_Horizontal', 'Diode_THT', 'D1', 'BAT85', 4, 8, 0,
           {'1': '/3V3', '2': '/VZELLE'})
c1 = place(LIB, 'C_1206_Lochraster', 'satzball', 'C1', '100µ', 5, 11, 0, {'1': '/3V3', '2': 'GND'})
# Knopfzellenhalter auf der Lötseite, Pin + bei (4,5), Pin - bei (4,13)
bt = None
for rot in (0, 90, 180, 270):
    for p in []: pass
    tmp = place(f'{SYSFP}/Battery.pretty', 'BatteryHolder_Keystone_103_1x20mm', 'Battery', 'BT1', 'CR2032', 4, 5, rot,
                {'1': '/VZELLE', '2': 'GND'}, back=True)
    pads = {p.GetNumber(): p for p in tmp.Pads()}
    if at_hole(pads['1'], 4, 5) and at_hole(pads['2'], 4, 13):
        bt = tmp; break
    b.Remove(tmp)
assert bt, 'Lage des Halters nicht gefunden'

# Plausibilitätsprüfung: Pads liegen auf den erwarteten Löchern
pads = {p.GetNumber(): p for p in u1.Pads()}
for num, (c, r) in {'1': (7, 6), '2': (6, 6), '3': (5, 6), '10': (3, 12), '12': (5, 12), '13': (6, 12), '14': (7, 12)}.items():
    assert at_hole(pads[num], c, r), (num, pads[num].GetPosition())
for fp, exp in [(sw1, {'2': (5, 5), '1': (3, 5)}), (sw2, {'2': (3, 13), '1': (5, 13)}), (d1, {'1': (4, 8), '2': (7, 8)}), (c1, {'1': (5, 11), '2': (6, 11)})]:
    pp = {p.GetNumber(): p for p in fp.Pads() if p.GetNumber()}
    for num, (c, r) in exp.items(): assert at_hole(pp[num], c, r), (fp.GetReference(), num)

# Befestigungslöcher M2 (Lochrasterloch auf 2,2 mm aufbohren): A2, I2, A18, I18
for i, (c, r) in enumerate([(0, 1), (8, 1), (0, 17), (8, 17)]):
    place(f'{SYSFP}/MountingHole.pretty', 'MountingHole_2.2mm_M2', 'MountingHole', f'H{i+1}', 'M2', c, r, 0, {})

W = mm(0.5)
def bridge(net, *holes):
    for (c1_, r1), (c2, r2) in zip(holes, holes[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(hole(c1_, r1)); t.SetEnd(hole(c2, r2))
        t.SetWidth(W); t.SetLayer(pcbnew.B_Cu); t.SetNet(nets[net]); b.Add(t)

BRIDGES = [
    ('/TASTE_OBEN', [(5, 5), (5, 6)]),
    ('/TASTE_UNTEN', [(3, 13), (3, 12)]),
    ('GND', [(5, 13), (6, 13), (6, 12)]),
    ('GND', [(4, 13), (5, 13)]),
    ('GND', [(6, 11), (6, 12)]),
    ('GND', [(3, 5), (3, 4), (0, 4), (0, 14), (4, 14), (4, 13)]),
    ('/VZELLE', [(4, 5), (4, 4), (8, 4), (8, 8), (7, 8)]),
    ('/3V3', [(4, 8), (4, 11), (5, 11), (5, 12)]),
]
for net, hs in BRIDGES: bridge(net, *hs)

def line(x1, y1, x2, y2, layer, w=0.1):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(pcbnew.VECTOR2I(mm(x1), mm(y1))); s.SetEnd(pcbnew.VECTOR2I(mm(x2), mm(y2)))
    s.SetLayer(layer); s.SetWidth(mm(w)); b.Add(s)
X2, Y2 = OX + COLS*P, OY + ROWS*P
for a in [(OX, OY, X2, OY), (X2, OY, X2, Y2), (X2, Y2, OX, Y2), (OX, Y2, OX, OY)]:
    line(*a, pcbnew.Edge_Cuts)
for c in range(COLS):
    for r in range(ROWS):
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_CIRCLE)
        s.SetCenter(hole(c, r)); s.SetEnd(hole(c, r) + pcbnew.VECTOR2I(mm(0.5), 0))
        s.SetLayer(pcbnew.Dwgs_User); s.SetWidth(mm(0.05)); b.Add(s)

ds = b.GetDesignSettings()
ds.m_CopperEdgeClearance = mm(0.3)
ds.SetAuxOrigin(pcbnew.VECTOR2I(mm(OX), mm(OY)))
b.Save(os.path.join(K, 'satzball-fernbedienung.kicad_pcb'))
bb = bt.GetCourtyard(pcbnew.B_CrtYd).BBox() if hasattr(bt, 'GetCourtyard') else None
print('Halter-Rotation', bt.GetOrientationDegrees(), 'Courtyard', [pcbnew.ToMM(v) for v in ((bb.GetX()), bb.GetY(), bb.GetRight(), bb.GetBottom())] if bb else '')
print('ok')
