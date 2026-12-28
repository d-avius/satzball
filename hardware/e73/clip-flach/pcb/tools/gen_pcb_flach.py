#!/usr/bin/env python3
"""PCB der flachen Clip-Version, KiCad 7.

    python3 gen_pcb_flach.py                # Platine + DRC + Bild
    python3 gen_pcb_flach.py --fertigung    # + Gerber, BOM, CPL

0,8 mm dick, liegt direkt auf dem Deckel und steckt links hinter dem Rand der
Haube. Modul hochkant links (Antenne oben), rechts daneben die CR2016 im
fertigen Federclip MYOUNG MY-2016-02 (LCSC C2979176, 2,2 mm hoch): der Clip ist
Plus, die blanke Kupferfläche unter der Zelle Minus. Die Zelle wird von rechts
eingeschoben. Taster über und unter der Mitte.

Koordinaten: x wie im Gehäuse, y nach UNTEN (Gehäuse-y = -KiCad-y).
"""
import math
import os
import sys

import pcbnew
from shapely.geometry import Point, box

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
SW1, SW2 = (-1.3, -12.1), (-1.3, 12.1)
LED, R1, C1 = (0.0, -17.35), (0.0, -15.45), (12.1, 12.6)
CLIP = M.ZELLE                  # Mitte des Clips = Mitte der Zelle
CLIPPAD, CLIP_Y = (5.6, 1.75), 10.875   # Lötflächen laut Zeichnung: außen 23,5 mm
MINUS_D = 12.0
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


# Beschriftung der Modulpads: Nummer, bei angeschlossenen Pads auch die Funktion
PADTEXT = {4: 'OBEN', 5: 'GND', 6: 'UNTEN', 7: 'LED', 19: '3V', 21: 'GND', 23: '3V', 37: 'IO', 39: 'CLK'}


def beschriften(B):
    """Bestückungsdruck. Unter der Zelle bleibt er weg, damit sie flach auf der Minusfläche liegt."""
    def t(s, p, lage=pcbnew.F_SilkS, aus=0, dreh=0, h=1.0):
        x = pcbnew.PCB_TEXT(B.b)
        x.SetText(s)
        x.SetLayer(lage)
        x.SetTextSize(pcbnew.VECTOR2I(G.mm(h), G.mm(h)))
        x.SetTextThickness(G.mm(0.15))
        x.SetHorizJustify({-1: pcbnew.GR_TEXT_H_ALIGN_LEFT, 0: pcbnew.GR_TEXT_H_ALIGN_CENTER,
                           1: pcbnew.GR_TEXT_H_ALIGN_RIGHT}[aus])
        x.SetTextAngleDegrees(dreh)
        x.SetMirrored(lage == pcbnew.B_SilkS)
        x.SetPosition(G.pt(*p))
        B.b.Add(x)

    for n in Q.E73:
        if n in (11, 13, 15, 17):
            continue
        (px, py), _ = modulpad(n)
        s = ('%d %s' % (n, PADTEXT.get(n, ''))).strip()
        if n <= 10:
            t(s, (-15.4, py), aus=-1)
        elif n >= 26:
            t(s, (-4.85, py), aus=1)
        elif n == 25:
            t(s, (px - 0.45, 10.4))
        else:
            t(PADTEXT[n], (px, 7.7), aus=-1, dreh=90)
    t('ANTENNE', (MODUL[0], -8.0))
    t('U1 E73', (MODUL[0], -6.5))
    for m, name, oben, unten in ((SW1, 'OBEN', 'GND', 'OBEN'), (SW2, 'UNTEN', 'UNTEN', 'GND')):
        t(oben, (m[0], m[1] - 1.85))
        t(unten, (m[0], m[1] + 1.85))
    t('SW1', SW1)
    t('SW2', SW2)
    t('D1 LED  R1 1k', (9.0, -13.9))
    t('SW1 OBEN', (7.3, -12.6))
    t('BT1', (13.0, -10.7))
    t('UNTEN', (6.0, 14.05))
    t('K', (LED[0] - 2.4, LED[1]))
    t('A', (LED[0] + 2.4, LED[1]))
    t('C1', (13.1, 10.7))
    t('3V', (7.9, 12.75))
    t('GND', (15.25, 11.9), dreh=90)
    for v in (-1, 1):
        t('+', (3.6, v * 11.2))
    for (name, q), k, dx in zip(PROG.items(), ('GND', '3V', 'CK', 'IO'), (-0.3, 0, -0.25, -0.6)):
        t(k, (q[0] + dx, q[1] + 1.65))
    h = pcbnew.B_SilkS
    for (name, q), k, dx in zip(PROG.items(), ('GND', '3V', 'CLK', 'IO'), (-0.3, 0, 0, 0.2)):
        t(k, (q[0] + dx, q[1] + 1.65), h)
    t('J3 PROGRAMMIEREN', (-9.1, 10.2), h)
    t('SATZBALL E73 v2', (6.5, -9.0), h, h=1.2)
    t('CR2016', (6.5, -3.0), h, h=1.5)
    t('PLUS ZUM CLIP', (6.5, -0.5), h, h=1.2)
    t('ZUM FLASHEN', (6.5, 3.0), h)
    t('ZELLE RAUS', (6.5, 4.6), h)
    t('ANTENNE', (-10.2, -8.5), h)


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

    # eigene Beschriftung statt der Rahmen aus der Bibliothek
    for fp in B.b.GetFootprints():
        if fp.GetReference() in ('D1', 'C1', 'R1'):
            for g in list(fp.GraphicalItems()):
                if g.GetLayer() == pcbnew.F_SilkS:
                    g.SetLayer(pcbnew.F_Fab)
    bt = B.fp_neu('BT1', 'MY-2016-02', CLIP)
    for v in (-1, 1):
        q = B.pad(bt, 1, CLIP, (0, v * CLIP_Y), CLIPPAD, 'VBAT')
        ls = q.GetLayerSet()
        ls.AddLayer(pcbnew.F_Paste)
        q.SetLayerSet(ls)
    # Minusfläche: blankes Kupfer ohne Lotpaste, die Zelle liegt darauf
    m = pcbnew.PAD(bt)
    m.SetNumber('2')
    m.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
    m.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    m.SetSize(pcbnew.VECTOR2I(G.mm(MINUS_D), G.mm(MINUS_D)))
    lagen = pcbnew.LSET()
    lagen.AddLayer(pcbnew.F_Cu)
    lagen.AddLayer(pcbnew.F_Mask)
    m.SetLayerSet(lagen)
    m.SetNet(B.netz('GND'))
    bt.Add(m)
    m.SetPosition(G.pt(*CLIP))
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
    vp = (4.6, 12.9)
    for q in (v19, v23, vp):
        B.via(q, 'VBAT')
    B.spur([v23, (v23[0] - 0.7, 10.0), (v19[0] - 0.05, 10.0)], 'VBAT', 0.3, UNTEN)
    B.spur([v19, (v19[0], 10.3), PROG['VBAT']], 'VBAT', 0.3, UNTEN)
    B.spur([PROG['VBAT'], (-9.19, 13.12), (4.38, 13.12), vp], 'VBAT', 0.35, UNTEN)
    B.spur([vp, (C1[0] - 1.775, 12.9), (C1[0] - 1.475, C1[1])], 'VBAT', 0.5)
    B.spur([(5.2, 12.9), (5.2, CLIP_Y)], 'VBAT', 0.5)
    # zweiter Fuß des Clips, unten rechts um die Minusfläche herum
    for v in (-1, 1):
        B.via((11.2, v * CLIP_Y), 'VBAT')
        B.spur([(11.2, v * CLIP_Y), (CLIP[0] + 2.0, v * CLIP_Y)], 'VBAT', 0.5)
    B.spur([(11.2, CLIP_Y), (15.0, CLIP_Y - 3.8), (15.0, 3.8 - CLIP_Y), (11.2, -CLIP_Y)], 'VBAT', 0.5, UNTEN)
    # GND
    for q in ((vl, y[5]), (modulpad(21)[0][0], 9.2), (C1[0] + 1.475, C1[1] + 0.5), (LED[0] - 0.9375, LED[1]),
              (SW1[0] - 3.1, SW1[1] - 1.85), (SW1[0] + 3.1, SW1[1] - 1.85),
              (SW2[0] - 3.1, SW2[1] + 1.95), (SW2[0] + 3.1, SW2[1] + 1.95), (-11.0, 14.0), (9.5, -13.4),
              (CLIP[0] - 4, 0), (CLIP[0] + 4, 0), (CLIP[0], 4), (CLIP[0], -4)):
        B.via(q, 'GND')
    B.zone(UNTEN, 'GND', [(-18, -19), (18, -19), (18, 15), (-18, 15)])
    B.zone(OBEN, 'GND', [(-18, 11.0), (18, 11.0), (18, 15), (-18, 15)])
    # Oben kein Kupfer unter dem Rand der Zelle (der Rand ist Plus)
    oben = box(-4.8, -19, 18, -9.3).difference(Point(CLIP).buffer(10.8, quad_segs=24))
    oben = max(oben.geoms, key=lambda g: g.area) if hasattr(oben, 'geoms') else oben
    B.zone(OBEN, 'GND', list(oben.exterior.coords)[:-1])
    # Antenne: kein Kupfer unter dem Modulende und links oben
    B.zone(None, None, [(-18, -5.3), (-3.75, -5.3), (-3.75, -9.2), (-4.9, -9.2), (-4.9, -15), (-18, -15)], regel=True)
    beschriften(B)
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
        if lage == OBEN:
            ax.add_patch(Circle(M.ZELLE, 10, fc='#d5d8dc', ec='#666', zorder=7))
        if lage == OBEN:
            ax.add_patch(Rectangle((MODUL[0] - 6.5, -9), 13, 18, fill=False, ec='w', ls='--', zorder=8))
            for s in (SW1, SW2):
                ax.add_patch(Rectangle((s[0] - 2.55, -s[1] - 2.55), 5.1, 5.1, fill=False, ec='w', ls='--', zorder=8))
            u = [(-7.4, 7.65), (-4.5, 10.55), (5.0, 10.55), (7.8, 7.0), (6.3, 0)]
            u += [(a, -c) for a, c in u[-2::-1]]
            ax.add_patch(Polygon([(CLIP[0] + a, c) for a, c in u], fc='#c9b88ac0', ec='#6a5a30', zorder=8))
            texte = [(-10.25, 0, 'E73\nAntenne oben'), (-1.3, 12.1, 'Taste oben'), (-1.3, -12.1, 'Taste unten'), (0, 17.35, 'LED'),
                     (0, 15.45, '1k'), (12.1, -12.6, '100µ'), (-9, -13.6, 'Programmieren'), (7.3, 0, 'Federclip MY-2016-02 (Plus)\ndarunter CR2016')]
        else:
            texte = [(-12.9, -13.6, 'GND'), (-10.4, -13.6, '3V'), (-7.8, -13.6, 'CLK'), (-5.3, -13.6, 'IO')]
        for x, y, s in texte:
            ax.text(x, y, s, color='w', ha='center', va='center', fontsize=8, zorder=9,
                    bbox=dict(boxstyle='round,pad=0.2', fc='#000000a0', ec='none'))
        ax.set_aspect('equal')
        ax.set_xlim(-20, 20)
        ax.set_ylim(-22.5, 22.5)
        ax.set_title(titel)
    x0, y0, x1, y1 = M.platine().bounds
    fig.suptitle('PCB der flachen Clip-Version: %.1f × %.1f × %.1f mm, 2 Lagen' % (x1 - x0, y1 - y0, DICKE))
    fig.tight_layout()
    fig.savefig(os.path.join(Q.PCB_DIR, 'platine.png'), dpi=130)


if __name__ == '__main__':
    pcbnew.SaveBoard(Q.DATEI, baue())
    print(open(Q.drc()).read())
    bild()
    if '--fertigung' in sys.argv:
        Q.LCSC['BT1'] = 'C2979176'
        z = Q.fertigung()
        os.replace(z, z.replace('quer', 'flach'))
        # Öffnung des Clips zeigt nach rechts, in der Herstellerzeichnung nach unten
        cpl = os.path.join(os.path.dirname(z), 'jlcpcb-cpl.csv')
        zeilen = [t[:-1] + '90' if t.startswith('BT1,') else t for t in open(cpl).read().split('\n')]
        with open(cpl, 'w') as f:
            f.write('\n'.join(zeilen))
