#!/usr/bin/env python3
"""Erzeugt die Lochraster-Belegung als KiCad-Platine (benötigt KiCad-Python 'pcbnew').
Jedes Loch (Spalte c, Reihe r) liegt im 2,54-mm-Raster. Leiterbahnen auf B.Cu = Drahtbrücken auf der Lötseite.
Ansicht von oben (Bestückungsseite), USB-C unten."""
import os, pcbnew
HERE = os.path.dirname(os.path.abspath(__file__))
K = os.path.normpath(os.path.join(HERE, '..', 'kicad'))
COLS, ROWS, P = 11, 15, 2.54
OX, OY = 100.0, 100.0
mm = pcbnew.FromMM
def hole(c, r): return pcbnew.VECTOR2I(mm(OX + P/2 + P*c), mm(OY + P/2 + P*r))

b = pcbnew.NewBoard(os.path.join(K, 'satzball-fernbedienung.kicad_pcb'))
nets = {}
for n in ['GND', '/TASTE_LINKS', '/TASTE_RECHTS', '/VBAT']:
    ni = pcbnew.NETINFO_ITEM(b, n); b.Add(ni); nets[n] = ni

lib = os.path.join(K, 'satzball.pretty')
def place(fpname, ref, val, c, r, rot, padnets):
    fp = pcbnew.FootprintLoad(lib, fpname)
    fp.SetReference(ref); fp.SetValue(val)
    fp.SetFPIDAsString(f'satzball:{fpname}')
    b.Add(fp)
    fp.SetOrientationDegrees(rot)
    fp.SetPosition(hole(c, r))
    for p in fp.Pads():
        if p.GetNumber() in padnets: p.SetNet(nets[padnets[p.GetNumber()]])
    return fp

# Taster: Beine Reihe 0 (mechanisch) und Reihe 5 (verdrahtet)
place('SW_Tactile_12x12mm_Lochraster', 'SW1', 'Taste LINKS', 1, 0, 0, {'1': '/TASTE_LINKS', '2': 'GND'})
place('SW_Tactile_12x12mm_Lochraster', 'SW2', 'Taste RECHTS', 7, 0, 0, {'1': 'GND', '2': '/TASTE_RECHTS'})
# XIAO: Mitte Loch (5,10), um 180° gedreht -> USB-C unten
place('Seeed_XIAO_THT_Stiftleiste', 'U1', 'Seeed XIAO nRF52840', 5, 10, 180,
      {'1': '/TASTE_LINKS', '2': '/TASTE_RECHTS', '13': 'GND', '16': 'GND', '15': '/VBAT'})

W = mm(0.6)
def bridge(net, *holes):
    for (c1, r1), (c2, r2) in zip(holes, holes[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(hole(c1, r1)); t.SetEnd(hole(c2, r2))
        t.SetWidth(W); t.SetLayer(pcbnew.B_Cu); t.SetNet(nets[net]); b.Add(t)

BRIDGES = [
    ('GND', [(3, 5), (3, 12), (2, 12)]),
    ('GND', [(7, 5), (7, 6), (3, 6)]),
    ('/TASTE_LINKS', [(1, 5), (1, 14), (8, 14), (8, 13)]),
    ('/TASTE_RECHTS', [(9, 5), (9, 12), (8, 12)]),
]
for net, hs in BRIDGES: bridge(net, *hs)

# Platinenumriss
def line(x1, y1, x2, y2, layer, w=0.1):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(pcbnew.VECTOR2I(mm(x1), mm(y1))); s.SetEnd(pcbnew.VECTOR2I(mm(x2), mm(y2)))
    s.SetLayer(layer); s.SetWidth(mm(w)); b.Add(s)
X2, Y2 = OX + COLS*P, OY + ROWS*P
for a in [(OX, OY, X2, OY), (X2, OY, X2, Y2), (X2, Y2, OX, Y2), (OX, Y2, OX, OY)]:
    line(*a, pcbnew.Edge_Cuts)
# Lochraster als Zeichnung (Dwgs.User)
for c in range(COLS):
    for r in range(ROWS):
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_CIRCLE)
        s.SetCenter(hole(c, r)); s.SetEnd(hole(c, r) + pcbnew.VECTOR2I(mm(0.5), 0))
        s.SetLayer(pcbnew.Dwgs_User); s.SetWidth(mm(0.05)); b.Add(s)
# Durchführung für Akkukabel (freies Loch unter dem XIAO)
t = pcbnew.PCB_TEXT(b); t.SetText('Akku'); t.SetPosition(hole(5, 11) + pcbnew.VECTOR2I(0, mm(1.6)))
t.SetLayer(pcbnew.Dwgs_User); t.SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8))); b.Add(t)
for c, r in [(5, 11)]:
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_CIRCLE)
    s.SetCenter(hole(c, r)); s.SetEnd(hole(c, r) + pcbnew.VECTOR2I(mm(0.9), 0))
    s.SetLayer(pcbnew.Dwgs_User); s.SetWidth(mm(0.15)); b.Add(s)

ds = b.GetDesignSettings()
ds.m_CopperEdgeClearance = mm(0.3)  # Lochraster: Lötaugen reichen bis nah an die Kante
ds.SetAuxOrigin(pcbnew.VECTOR2I(mm(OX), mm(OY)))
b.Save(os.path.join(K, 'satzball-fernbedienung.kicad_pcb'))
print('ok')
