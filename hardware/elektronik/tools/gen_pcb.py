#!/usr/bin/env python3
"""Erzeugt die Lochraster-Belegung als KiCad-Platine (benötigt KiCad-Python 'pcbnew').
Jedes Loch (Spalte c, Reihe r) liegt im 2,54-mm-Raster. Leiterbahnen auf B.Cu = Drahtbrücken auf der Lötseite.
Ansicht von oben: XIAO quer und flach oben rechts (USB-C rechts), Knopfzelle darunter, beide Tasten am linken Rand
(Taste OBEN neben dem XIAO, Taste UNTEN neben der Zelle). Die Zelle wird zur Unterkante herausgeschoben. Alles auf der Oberseite, Unterseite nur Brücken."""
import os, pcbnew
HERE = os.path.dirname(os.path.abspath(__file__))
K = os.path.normpath(os.path.join(HERE, '..', 'kicad'))
SYSFP = '/usr/share/kicad/footprints'
COLS, ROWS, P = 13, 19, 2.54
OX, OY = 100.0, 100.0
CELL = (18.65, 34.86)     # Zellmitte relativ zur Platinenecke
mm = pcbnew.FromMM
def xy(x, y): return pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))
def hole(c, r): return xy(P/2 + P*c, P/2 + P*r)
def at_hole(pad, c, r, tol=0.45):
    d = pad.GetPosition() - hole(c, r)
    return abs(d.x) <= mm(tol) and abs(d.y) <= mm(tol)

b = pcbnew.NewBoard(os.path.join(K, 'satzball-fernbedienung.kicad_pcb'))
nets = {}
for n in ['GND', '/TASTE_OBEN', '/TASTE_UNTEN', '/VZELLE', '/3V3']:
    ni = pcbnew.NETINFO_ITEM(b, n); b.Add(ni); nets[n] = ni

def place(lib, fpname, libnick, ref, val, pos, rot, padnets):
    fp = pcbnew.FootprintLoad(lib, fpname)
    fp.SetReference(ref); fp.SetValue(val)
    fp.SetFPIDAsString(f'{libnick}:{fpname}')
    b.Add(fp)
    fp.SetPosition(pos)
    fp.SetOrientationDegrees(rot)
    for p in fp.Pads():
        if p.GetNumber() in padnets: p.SetNet(nets[padnets[p.GetNumber()]])
    return fp

LIB = os.path.join(K, 'satzball.pretty')
def place_rot(lib, fpname, libnick, ref, val, pos, padnets, want):
    """Probiert die Drehungen durch, bis die Pads auf den gewünschten Löchern liegen."""
    for rot in (0, 90, 180, 270):
        fp = place(lib, fpname, libnick, ref, val, pos, rot, padnets)
        if all(any(p.GetNumber() == n and at_hole(p, c, r) for p in fp.Pads()) for n, (c, r) in want):
            return fp
        b.Remove(fp)
    raise SystemExit(f'{ref}: keine passende Drehung')

# Tasten links: SW1 neben dem XIAO, SW2 neben der Knopfzelle; verdrahtet werden die Beine zur Mitte hin
sw1 = place(LIB, 'SW_Tactile_6x6mm_Lochraster', 'satzball', 'SW1', 'Taste OBEN', hole(3, 6), 180, {'1': 'GND', '2': '/TASTE_OBEN'})
sw2 = place(LIB, 'SW_Tactile_6x6mm_Lochraster', 'satzball', 'SW2', 'Taste UNTEN', hole(2, 15), 180, {'1': 'GND', '2': '/TASTE_UNTEN'})
u1 = place(LIB, 'Seeed_XIAO_Lochraster_flach', 'satzball', 'U1', 'Seeed XIAO nRF52840', hole(8, 4), 270,
           {'3': '/TASTE_OBEN', '10': '/TASTE_UNTEN', '12': '/3V3', '13': 'GND'})
d1 = place(f'{SYSFP}/Diode_THT.pretty', 'D_DO-35_SOD27_P7.62mm_Horizontal', 'Diode_THT', 'D1', 'BAT85', hole(1, 7), 270,
           {'1': '/3V3', '2': '/VZELLE'})
c1 = place_rot(LIB, 'C_1206_Lochraster', 'satzball', 'C1', '100µ', hole(2, 8), {'1': '/3V3', '2': 'GND'}, [('1', (2, 8)), ('2', (2, 7))])
bt = place(LIB, 'BatteryHolder_MPD_BHX1-2032-PC', 'satzball', 'BT1', 'CR2032', xy(*CELL), 0, {'1': '/VZELLE', '2': 'GND'})
for i, (c, r) in enumerate([(0, 0), (0, 18)]):
    place(f'{SYSFP}/MountingHole.pretty', 'MountingHole_2.2mm_M2', 'MountingHole', f'H{i+1}', 'M2', hole(c, r), 0, {})

def chk(fp, exp):
    pads = [p for p in fp.Pads()]
    for num, (c, r) in exp:
        assert any(p.GetNumber() == num and at_hole(p, c, r) for p in pads), (fp.GetReference(), num, c, r)
chk(u1, [('1', (11, 1)), ('3', (9, 1)), ('10', (7, 7)), ('12', (9, 7)), ('13', (10, 7)), ('14', (11, 7))])
chk(sw1, [('1', (3, 3)), ('2', (1, 3)), ('', (1, 6)), ('', (3, 6))])
chk(sw2, [('1', (2, 12)), ('2', (0, 12)), ('', (0, 15)), ('', (2, 15))])
chk(d1, [('1', (1, 7)), ('2', (1, 10))])
chk(bt, [('1', (2, 11))])

W = mm(0.5)
def bridge(net, *holes):
    for (c1_, r1), (c2, r2) in zip(holes, holes[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(hole(c1_, r1)); t.SetEnd(hole(c2, r2))
        t.SetWidth(W); t.SetLayer(pcbnew.B_Cu); t.SetNet(nets[net]); b.Add(t)

BRIDGES = [
    ('/TASTE_OBEN', [(1, 3), (1, 2), (9, 2), (9, 1)]),
    ('/TASTE_UNTEN', [(0, 12), (0, 9), (7, 9), (7, 7)]),
    ('GND', [(3, 3), (2, 3), (2, 7)]),
    ('GND', [(2, 5), (10, 5), (10, 7)]),
    ('GND', [(10, 7), (10, 13), (7, 13)]),
    ('GND', [(2, 12), (2, 13), (7, 13)]),
    ('/3V3', [(9, 7), (9, 6), (4, 6), (4, 8), (1, 8), (1, 7)]),
    ('/VZELLE', [(1, 10), (1, 11), (2, 11)]),
]
for net, hs in BRIDGES: bridge(net, *hs)
# Minusfläche des Halters: Blech auf der Oberseite, Draht durch Loch H14 nach unten (als Via dargestellt)
v = pcbnew.PCB_VIA(b); v.SetPosition(hole(7, 13)); v.SetWidth(mm(1.6)); v.SetDrill(mm(1.0)); v.SetNet(nets['GND']); b.Add(v)

def line(x1, y1, x2, y2, layer, w=0.1):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(xy(x1, y1)); s.SetEnd(xy(x2, y2)); s.SetLayer(layer); s.SetWidth(mm(w)); b.Add(s)
W_, H_ = COLS*P, ROWS*P
for a in [(0, 0, W_, 0), (W_, 0, W_, H_), (W_, H_, 0, H_), (0, H_, 0, 0)]:
    line(*a, pcbnew.Edge_Cuts)
for c in range(COLS):
    for r in range(ROWS):
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_CIRCLE)
        s.SetCenter(hole(c, r)); s.SetEnd(hole(c, r) + pcbnew.VECTOR2I(mm(0.5), 0))
        s.SetLayer(pcbnew.Dwgs_User); s.SetWidth(mm(0.05)); b.Add(s)

ds = b.GetDesignSettings()
ds.m_CopperEdgeClearance = mm(0.3)
ds.SetAuxOrigin(xy(0, 0))
b.Save(os.path.join(K, 'satzball-fernbedienung.kicad_pcb'))
print('ok')
