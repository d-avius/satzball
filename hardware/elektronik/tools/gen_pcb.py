#!/usr/bin/env python3
"""Erzeugt die Lochraster-Belegung als KiCad-Platine (benötigt KiCad-Python 'pcbnew').
Jedes Loch (Spalte c, Reihe r) liegt im 2,54-mm-Raster. Leiterbahnen auf B.Cu = Drahtbrücken auf der Lötseite.
Ansicht von oben: XIAO quer und flach oben rechts (USB-C rechts), Taste OBEN oben links, Taste UNTEN unten links.
Die Knopfzelle CR2032 sitzt in der Halteklammer auf der UNTERSEITE (zur Platinenoberkante herausschieben).
Leiterbahnen auf F.Cu = isolierte Drähte auf der Oberseite, B.Cu = Drahtbrücken auf der Lötseite. Unter der Zelle
(Kreis r = 10,6 mm) und auf ihrem Schiebeweg liegt auf der Unterseite nichts außer dem Minusblech."""
import os, pcbnew
HERE = os.path.dirname(os.path.abspath(__file__))
K = os.path.normpath(os.path.join(HERE, '..', 'kicad'))
SYSFP = '/usr/share/kicad/footprints'
COLS, ROWS, P = 12, 13, 2.54
OX, OY = 100.0, 100.0
CELL = (16.51, 13.97)     # Zellmitte relativ zur Platinenecke (Zelle unten)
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

SWFP = 'SW_Tactile_6x6mm_Lochraster_2Beine'
sw1 = place(LIB, SWFP, 'satzball', 'SW1', 'Taste OBEN', hole(0, 0), 0, {'1': '/TASTE_OBEN', '2': 'GND'})
sw2 = place(LIB, SWFP, 'satzball', 'SW2', 'Taste UNTEN', hole(0, 10), 0, {'1': 'GND', '2': '/TASTE_UNTEN'})
u1 = place(LIB, 'Seeed_XIAO_Randkontakte', 'satzball', 'U1', 'Seeed XIAO nRF52840', hole(7, 3), 270,
           {'8': '/TASTE_OBEN', '9': '/TASTE_UNTEN', '12': '/3V3', '13': 'GND'})
d1 = place_rot(f'{SYSFP}/Diode_THT.pretty', 'D_DO-35_SOD27_P7.62mm_Horizontal', 'Diode_THT', 'D1', 'BAT85', hole(8, 12),
               {'1': '/3V3', '2': '/VZELLE'}, [('1', (8, 12)), ('2', (11, 12))])
c1 = place_rot(LIB, 'C_1206_Lochraster', 'satzball', 'C1', '100µ', hole(10, 11), {'1': '/3V3', '2': 'GND'}, [('1', (10, 11)), ('2', (9, 11))])
bt = place(LIB, 'BatteryHolder_MPD_BHX1-2032-PC_Unterseite', 'satzball', 'BT1', 'CR2032', xy(*CELL), 0, {'1': '/VZELLE', '2': 'GND'})
PIN_L, PIN_R = (CELL[0] - 12.3, CELL[1] + 5.67), (CELL[0] + 12.3, CELL[1] + 5.67)

def chk(fp, exp):
    pads = [p for p in fp.Pads()]
    for num, (c, r) in exp:
        assert any(p.GetNumber() == num and at_hole(p, c, r) for p in pads), (fp.GetReference(), num, c, r)
chk(u1, [('1', (10, 0)), ('8', (4, 6)), ('9', (5, 6)), ('12', (8, 6)), ('13', (9, 6)), ('14', (10, 6))])
chk(sw1, [('1', (0, 0)), ('2', (0, 2))])
chk(sw2, [('1', (0, 10)), ('2', (0, 12))])

W = mm(0.5)
def pt(h): return xy(*h) if isinstance(h[0], float) else hole(*h)
def track(layer, net, *pts):
    for p1, p2 in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(pt(p1)); t.SetEnd(pt(p2))
        t.SetWidth(W if layer == pcbnew.B_Cu else mm(0.4)); t.SetLayer(layer); t.SetNet(nets[net]); b.Add(t)
def via(net, c, r):
    v = pcbnew.PCB_VIA(b); v.SetPosition(hole(c, r)); v.SetWidth(mm(1.6)); v.SetDrill(mm(1.0)); v.SetNet(nets[net]); b.Add(v)

TOP = [   # isolierte Drähte auf der Oberseite (von den XIAO-Randkontakten)
    ('/TASTE_OBEN', [(4, 6), (4, 7), (2, 7), (1, 6)]),
    ('/TASTE_UNTEN', [(5, 6), (5, 12)]),
    ('GND', [(9, 6), (9, 11)]),
    ('GND', [(6, 7), (6, 11)]),
    ('/3V3', [(8, 6), (8, 12)]),
    ('/VZELLE', [(11, 12), (11, 9), PIN_R]),
]
BRIDGES = [   # Lötseite, nur außerhalb von Zelle und Schiebeweg
    ('/TASTE_OBEN', [(1, 6), (1, 0), (0, 0)]),
    ('GND', [(0, 2), (0, 11), (9, 11)]),
    ('/TASTE_UNTEN', [(5, 12), (0, 12)]),
    ('/3V3', [(8, 12), (10, 12), (10, 11)]),
]
for net, hs in TOP: track(pcbnew.F_Cu, net, *hs)
for net, hs in BRIDGES: track(pcbnew.B_Cu, net, *hs)
for net, (c, r) in [('/TASTE_OBEN', (1, 6)), ('GND', (6, 11)), ('/TASTE_UNTEN', (5, 12))]: via(net, c, r)
# Minusblech auf der Unterseite, Draht durch Loch G8 nach oben (als Via dargestellt)
via('GND', 6, 7)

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
