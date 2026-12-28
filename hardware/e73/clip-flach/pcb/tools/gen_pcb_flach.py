#!/usr/bin/env python3
"""PCB der flachen Clip-Version, KiCad 7.

    python3 gen_pcb_flach.py                # Platine + DRC + Bild
    python3 gen_pcb_flach.py --fertigung    # + Gerber, BOM, CPL

0,8 mm dick, C-förmig um die CR2016 herum, liegt direkt auf dem Deckel und
steckt links hinter dem Rand der Haube, rechts halten sie zwei Pfosten. Modul hochkant links (Antenne
oben), Zelle rechts daneben, Taster über und unter der Zellmitte.
Batteriekontakte aus Messing 0,2 mm: Plus oben auf J1 (unterer Arm) gelötet,
drückt von oben auf die Zelle; Minus unten auf J2 (oberer Arm) gelötet, läuft
in einer Rille des Deckels unter die Zelle.

Koordinaten: x wie im Gehäuse, y nach UNTEN (Gehäuse-y = -KiCad-y).
"""
import math
import os
import sys

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
sys.path.insert(0, os.path.join(HIER, '..', '..', '..', 'quer', 'pcb', 'tools'))
import gen_pcb_quer as Q  # noqa: E402
import umriss as M  # noqa: E402

G = Q.G
OX, OY = G.OX, G.OY
Q.PCB_DIR = os.path.dirname(HIER)
Q.DATEI = os.path.join(Q.PCB_DIR, 'satzball-e73-flach.kicad_pcb')

DICKE = 0.8
MODUL = (-10.2, 0.0)
SW1, SW2 = (-0.8, -12.0), (-0.8, 12.0)
LED, R1, C1 = (0.0, -17.35), (0.0, -15.45), (12.1, 12.6)
PLUS, MINUS, KONTAKT = (7.3, 12.9), (7.3, -12.9), (3.6, 2.6)
# Programmieranschluss: vier Löcher im 2,54-mm-Raster für eine Stiftleiste
PROG = {'GND': (-12.9, 11.95), 'VBAT': (-10.36, 11.95), 'SWDCLK': (-7.82, 11.95), 'SWDIO': (-5.28, 11.95)}
OBEN, UNTEN = pcbnew.F_Cu, pcbnew.B_Cu
UEBER = 0.42                    # Überstand der Pads über die Modulkante


def modulpad(n):
    x, y = Q.E73[n]
    if abs(x) == 6.5 and n not in (11, 13, 15, 17, 19, 21, 23, 25):
        s = 1 if x > 0 else -1
        return (MODUL[0] + s * (6.5 + UEBER - 0.7), MODUL[1] + y), (1.36, 0.9)
    return (MODUL[0] + x, MODUL[1] + 9.0 - 0.15), (0.9, 1.5)


def baue():
    B = G.Bau()
    B.b.GetDesignSettings().SetBoardThickness(G.mm(DICKE))
    p = [(x, -y) for x, y in M.platine().exterior.coords]
    for a, c in zip(p, p[1:]):
        B.kante(a, c)

    u1 = B.fp_neu('U1', 'E73-2G4M08S1C', MODUL)
    for n in Q.E73:
        if n in (11, 13, 15, 17):
            continue
        (cx, cy), gr = modulpad(n)
        B.pad(u1, n, MODUL, (cx - MODUL[0], cy - MODUL[1]), gr, Q.NETZE.get(n))
    B.text('1', (MODUL[0] - 5.0, MODUL[1] - 5.0), 0.8)

    for ref, m, n1, n2 in (('SW1', SW1, 'GND', 'TASTE_OBEN'), ('SW2', SW2, 'TASTE_UNTEN', 'GND')):
        fp = B.lib('Button_Switch_SMD', 'SW_SPST_SKQG_WithoutStem', ref, 'TS-1187A-B-A-B', m, {})
        for g in list(fp.GraphicalItems()):
            if g.GetLayer() == pcbnew.F_SilkS:
                g.SetLayer(pcbnew.F_Fab)
            elif g.GetLayer() == pcbnew.F_CrtYd:
                fp.Remove(g)
        for z in list(fp.Zones()):
            fp.Remove(z)
        for q in fp.Pads():
            q.SetSize(pcbnew.VECTOR2I(G.mm(1.45), G.mm(1.0)))
            links = q.GetPosition().x < fp.GetPosition().x
            netz = n1 if q.GetNumber() == '1' else n2
            # Die Paare sind im Taster verbunden, je Signal genügt das linke Pad
            if netz == 'GND' or links:
                q.SetNet(B.netz(netz))
    B.lib('LED_SMD', 'LED_0805_2012Metric', 'D1', 'LED rot 0805', LED, {'1': 'GND', '2': 'LED_A'})
    B.lib('Resistor_SMD', 'R_0805_2012Metric', 'R1', '1k', R1, {'1': 'LED_R', '2': 'LED_A'})
    B.lib('Capacitor_SMD', 'C_1206_3216Metric', 'C1', '100u 6V3 X5R', C1, {'1': 'VBAT', '2': 'GND'})

    j1 = B.fp_neu('J1', 'Zelle + (Messing, oben)', PLUS)
    B.pad(j1, 1, PLUS, (0, 0), KONTAKT, 'VBAT')
    j2 = B.fp_neu('J2', 'Zelle - (Messing, unten)', MINUS)
    B.pad(j2, 1, MINUS, (0, 0), KONTAKT, 'GND', unten=True)
    fp = B.fp_neu('J3', 'Programmieren', PROG['VBAT'])
    for i, (name, q) in enumerate(PROG.items()):
        h = pcbnew.PAD(fp)
        h.SetNumber(str(i + 1))
        h.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
        h.SetShape(pcbnew.PAD_SHAPE_RECT if i == 0 else pcbnew.PAD_SHAPE_CIRCLE)
        h.SetSize(pcbnew.VECTOR2I(G.mm(1.5), G.mm(1.5)))
        h.SetDrillSize(pcbnew.VECTOR2I(G.mm(1.0), G.mm(1.0)))
        h.SetLayerSet(pcbnew.PAD.PTHMask())
        h.SetNet(B.netz(name))
        fp.Add(h)
        h.SetPos0(G.pt(*q) - G.pt(*PROG['VBAT']))
        h.SetPosition(G.pt(*q))
    vl, vr = -16.82, -3.6                       # Vias in den überstehenden Modulpads
    y = {n: modulpad(n)[0][1] for n in (4, 5, 6, 7, 37, 39)}
    s1, s2 = (SW1[0] - 3.1, SW1[1] + 1.85), (SW2[0] - 3.1, SW2[1] - 1.85)
    # Taste OBEN: unten unter dem Modul nach rechts, zwischen Modul und Zelle hoch
    B.via((vl, y[4]), 'TASTE_OBEN')
    B.via(s1, 'TASTE_OBEN')
    B.spur([(vl, y[4]), (-13.5, -4.6), (-4.3, -4.6), (-2.9, -6.0), (-2.9, -9.15), s1], 'TASTE_OBEN', lage=UNTEN)
    # Taste UNTEN: unten bis unter das Modul, dann oben quer zum Taster
    B.via((vl, y[6]), 'TASTE_UNTEN')
    vu = (-13.5, 10.6)
    B.via(vu, 'TASTE_UNTEN')
    B.spur([(vl, y[6]), (-13.5, y[6] - vl - 13.5), vu], 'TASTE_UNTEN', lage=UNTEN)
    B.spur([vu, (s2[0] - 0.45, 10.6), s2], 'TASTE_UNTEN')
    # LED: kreuzt die Taste UNTEN einmal oben, dann unten hoch zu R1 und LED
    q1, q2, q3 = (-15.3, 9.8), (-11.4, 9.8), (R1[0] - 0.9125, R1[1])
    for q in ((vl, y[7]), q1, q2, q3):
        B.via(q, 'LED_R')
    B.spur([(vl, y[7]), (vl, 8.28), q1], 'LED_R', lage=UNTEN)
    B.spur([q1, q2], 'LED_R')
    B.spur([q2, (-11.4, -2.9), (-10.4, -3.9), (-4.2, -3.9), (-2.3, -5.8), (-2.3, -9.0),
            (q3[0], -9.0 - (q3[0] + 2.3)), q3], 'LED_R', lage=UNTEN)
    B.spur([(R1[0] + 0.9125, R1[1]), (LED[0] + 0.9375, LED[1])], 'LED_A')
    # SWD: unten unter dem Modul zum Programmieranschluss
    B.via((vr, y[37]), 'SWDIO')
    B.via((vr, y[39]), 'SWDCLK')
    B.spur([(vr, y[37]), (-4.5, y[37] + 0.9), (-4.5, 11.17), PROG['SWDIO']], 'SWDIO', lage=UNTEN)
    B.spur([(vr, y[39]), (-5.2, y[39] + 1.6), (-5.2, 9.33), PROG['SWDCLK']], 'SWDCLK', lage=UNTEN)
    # VBAT: Modulpads 19 und 23 unten zum Programmieranschluss, weiter zu Pluskontakt und C1
    v19, v23 = (modulpad(19)[0][0], 9.3), (modulpad(23)[0][0], 9.3)
    vp = (4.6, PLUS[1])
    for q in (v19, v23, vp):
        B.via(q, 'VBAT')
    B.spur([v23, (v23[0] - 0.7, 10.0), (v19[0] - 0.05, 10.0)], 'VBAT', 0.3, UNTEN)
    B.spur([v19, (v19[0], 10.3), PROG['VBAT']], 'VBAT', 0.3, UNTEN)
    B.spur([PROG['VBAT'], (-9.19, 13.12), (4.38, 13.12), vp], 'VBAT', 0.35, UNTEN)
    B.spur([vp, PLUS, (C1[0] - 1.475, C1[1])], 'VBAT', 0.5)
    # GND
    for q in ((vl, y[5]), (modulpad(21)[0][0], 9.2), (C1[0] + 1.475, C1[1] + 0.5), (LED[0] - 0.9375, LED[1]),
              (SW1[0] - 3.1, SW1[1] - 1.85), (SW1[0] + 3.1, SW1[1] - 1.85),
              (SW2[0] - 3.1, SW2[1] + 1.95), (SW2[0] + 3.1, SW2[1] + 1.95), (-11.0, 14.0), (9.5, -10.9 - 2)):
        B.via(q, 'GND')
    B.zone(UNTEN, 'GND', [(-18, -19), (18, -19), (18, 15), (-18, 15)])
    B.zone(OBEN, 'GND', [(-18, 11.0), (18, 11.0), (18, 15), (-18, 15)])
    B.zone(OBEN, 'GND', [(-4.8, -19), (18, -19), (18, -9.3), (-4.8, -9.3)])
    # Antenne: kein Kupfer unter dem Modulende und links oben
    B.zone(None, None, [(-18, -5.3), (-3.75, -5.3), (-3.75, -9.2), (-4.9, -9.2), (-4.9, -15), (-18, -15)], regel=True)
    B.text('E73f v1', (-10.25, 2.0), 0.9)
    B.text('+', (7.3, 11.0), 0.9)
    for (name, q), t in zip(PROG.items(), ('G', '3V', 'CK', 'IO')):
        B.text(t, (q[0], q[1] + 1.55), 0.8, pcbnew.B_SilkS)
    B.text('E73f v1', (-9.5, 2.0), 1.0, pcbnew.B_SilkS)
    return B.b


def bild():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Polygon, Rectangle
    b = pcbnew.LoadBoard(Q.DATEI)

    def P(v):
        return pcbnew.ToMM(v.x) - OX, OY - pcbnew.ToMM(v.y)

    fig, axs = plt.subplots(1, 2, figsize=(14, 9))
    um = M.platine().exterior.coords
    for ax, lage, titel in ((axs[0], OBEN, 'Oberseite'), (axs[1], UNTEN, 'Unterseite (von oben durchgesehen)')):
        ax.add_patch(Polygon(M.UHR.exterior.coords, fc='#f3f0e8', ec='#999'))
        ax.add_patch(Polygon(um, fc='#1f5f3a', ec='k'))
        for z in b.Zones():
            if z.GetIsRuleArea():
                ax.add_patch(Polygon([P(z.Outline().CVertex(i)) for i in range(z.Outline().TotalVertices())],
                                     fc='none', ec='w', ls=':', zorder=7))
            elif z.IsOnLayer(lage):
                ps = z.GetFilledPolysList(lage)
                for i in range(ps.OutlineCount()):
                    o = ps.Outline(i)
                    ax.add_patch(Polygon([P(o.CPoint(j)) for j in range(o.PointCount())], lw=0, fc='#3f8f5f'))
        for t in b.GetTracks():
            if t.GetClass() == 'PCB_VIA':
                ax.add_patch(Circle(P(t.GetPosition()), 0.3, fc='#c8c8c8', ec='k', lw=0.4, zorder=6))
            elif t.GetLayer() == lage:
                a, e = P(t.GetStart()), P(t.GetEnd())
                ax.plot([a[0], e[0]], [a[1], e[1]], color='#e0963c', lw=pcbnew.ToMM(t.GetWidth()) * 11, zorder=4)
        for fp in b.GetFootprints():
            for p in fp.Pads():
                if p.IsOnLayer(lage):
                    o = p.GetEffectivePolygon().Outline(0)
                    ax.add_patch(Polygon([P(o.CPoint(j)) for j in range(o.PointCount())], fc='#d9a441',
                                         ec='#5a4010', lw=0.4, zorder=5))
        ax.add_patch(Circle(M.ZELLE, 10, fc='#d5d8dc', ec='#666', zorder=3))
        if lage == OBEN:
            ax.add_patch(Rectangle((MODUL[0] - 6.5, -9), 13, 18, fill=False, ec='w', ls='--', zorder=8))
            for s in (SW1, SW2):
                ax.add_patch(Rectangle((s[0] - 2.55, -s[1] - 2.55), 5.1, 5.1, fill=False, ec='w', ls='--', zorder=8))
            ax.add_patch(Rectangle((PLUS[0] - 1.5, -PLUS[1] - 1), 3, 12.5, fc='#e8c860c0', ec='#7a5a20', zorder=8))
            texte = [(-10.25, 0, 'E73\nAntenne oben'), (-0.8, 12, 'Taste oben'), (-0.8, -12, 'Taste unten'), (0, 17.35, 'LED'),
                     (0, 15.45, '1k'), (12.1, -12.6, '100µ'), (-9, -13.6, 'Programmieren'), (7.3, -6, 'Plus-Lasche\n(oben auf der Zelle)')]
        else:
            ax.add_patch(Rectangle((MINUS[0] - 1.5, -MINUS[1] - 11.5), 3, 12.5, fc='#e8c860c0', ec='#7a5a20', zorder=8))
            texte = [(-12.9, -13.6, 'GND'), (-10.4, -13.6, '3V'), (-7.8, -13.6, 'CLK'), (-5.3, -13.6, 'IO'), (7.3, 6, 'Minus-Feder\n(unter der Zelle)')]
        for x, y, s in texte:
            ax.text(x, y, s, color='w', ha='center', va='center', fontsize=8, zorder=9,
                    bbox=dict(boxstyle='round,pad=0.2', fc='#000000a0', ec='none'))
        ax.set_aspect('equal')
        ax.set_xlim(-20, 20)
        ax.set_ylim(-22.5, 22.5)
        ax.set_title(titel)
    x0, y0, x1, y1 = M.platine().bounds
    fig.suptitle('PCB der flachen Clip-Version: %.1f × %.1f × %.1f mm, 2 Lagen (grau: CR2016)' % (x1 - x0, y1 - y0, DICKE))
    fig.tight_layout()
    fig.savefig(os.path.join(Q.PCB_DIR, 'platine.png'), dpi=130)


if __name__ == '__main__':
    pcbnew.SaveBoard(Q.DATEI, baue())
    print(open(Q.drc()).read())
    bild()
    if '--fertigung' in sys.argv:
        z = Q.fertigung()
        os.replace(z, z.replace('quer', 'flach'))
