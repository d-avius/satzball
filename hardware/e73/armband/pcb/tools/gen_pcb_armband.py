#!/usr/bin/env python3
"""PCB für das Uhr-Gehäuse (Armband), KiCad 7. Alternative zum Lochraster-Aufbau.

    python3 gen_pcb_armband.py                # Platine + DRC + Bild
    python3 gen_pcb_armband.py --fertigung    # + Gerber, BOM, CPL

0,6 mm dick, liegt ÜBER der CR2016. Die Oberseite sitzt auf derselben Höhe
(z 3,35) wie beim 1,6-mm-Lochraster, das neben der Zelle liegt; deshalb passt
dieselbe Haube, nur der Bodendeckel hat höhere Auflagen. Unten ist die Fläche
über der Zelle blankes VBAT-Kupfer (Pluskontakt), die Minusfeder drückt die
Zelle dagegen.

Koordinaten: x wie im Gehäuse, y nach UNTEN (Gehäuse-y = -KiCad-y).
"""
import math
import os
import sys

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, '..', '..', '..', 'quer', 'pcb', 'tools'))
import gen_pcb_quer as Q  # noqa: E402

G = Q.G
OX, OY = G.OX, G.OY
Q.PCB_DIR = os.path.dirname(HIER)
Q.DATEI = os.path.join(Q.PCB_DIR, 'satzball-e73-armband.kicad_pcb')

X0, X1, Y0, Y1 = -6.3, 14.7, -12.8, 12.8
ECKE_R = 2.7
DICKE = 0.6
ZELLE, ZELLE_R = (-3.7, 0.0), 10.0
SW1, SW2 = (5.81, -10.16), (5.81, 10.16)
LED, R1, C1 = (10.89, -10.16), (13.0, -8.6), (-0.54, -11.43)
MINUS = (0.73, 11.43)
TP = {'SWDIO': (10.89, 8.89), 'SWDCLK': (13.43, 8.89)}
Q.MODUL = (5.7, 0.0)
Q.UEBERSTAND = {'oben': 0.7, 'unten': 0.7, 'links': 0.6}
UNTEN = pcbnew.B_Cu


def baue():
    B = G.Bau()
    B.b.GetDesignSettings().SetBoardThickness(G.mm(DICKE))
    r = ECKE_R
    B.kante((X0, Y0), (X1 - r, Y0))
    B.bogen((X1 - r, Y0 + r), r, -90)
    B.kante((X1, Y0 + r), (X1, Y1 - r))
    B.bogen((X1 - r, Y1 - r), r, 0)
    B.kante((X1 - r, Y1), (X0, Y1))
    B.kante((X0, Y1), (X0, Y0))

    u1 = B.fp_neu('U1', 'E73-2G4M08S1C', Q.MODUL)
    for n in Q.E73:
        if n in (11, 13, 15, 17):
            continue
        (cx, cy), gr, _ = Q.modulpad(n)
        B.pad(u1, n, Q.MODUL, (cx - Q.MODUL[0], cy - Q.MODUL[1]), gr, Q.NETZE.get(n))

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
            q.SetSize(pcbnew.VECTOR2I(G.mm(1.8), G.mm(1.0)))    # 0,05 weniger je Seite für den Randabstand
            rechts = q.GetPosition().x > fp.GetPosition().x
            # Die Paare sind im Taster verbunden, ein Signalpad je Taster genügt
            benutzt = {'SW1': rechts, 'SW2': not rechts}[ref]
            netz = n1 if q.GetNumber() == '1' else n2
            if netz == 'GND' or benutzt:
                q.SetNet(B.netz(netz))
    B.lib('LED_SMD', 'LED_0805_2012Metric', 'D1', 'LED rot 0805', LED,
          {'1': 'GND', '2': 'LED_A'}, rot=-90)
    r1 = B.lib('Resistor_SMD', 'R_0805_2012Metric', 'R1', '1k', R1, {'1': 'LED_A', '2': 'LED_R'})
    for g in list(r1.GraphicalItems()):
        if g.GetLayer() == pcbnew.F_CrtYd:
            r1.Remove(g)        # steht dicht an der LED (gleiches Netz, Bauteilabstand ca. 0,4 mm)
    B.lib('Capacitor_SMD', 'C_1206_3216Metric', 'C1', '100u 6V3 X5R', C1, {'1': 'VBAT', '2': 'GND'})

    plus = B.fp_neu('J1', 'Zelle +', ZELLE)
    B.pad(plus, 1, ZELLE, (1.7, 0), (7.6, 8.0), 'VBAT', unten=True)
    minus = B.fp_neu('J2', 'Zelle - (Messingfeder)', MINUS)
    B.pad(minus, 1, MINUS, (0, 0), (3.0, 1.7), 'GND', unten=True)
    for name, p in TP.items():
        fp = B.fp_neu('TP_' + name, name, p)
        B.pad(fp, 1, p, (0, 0), (1.5, 1.5), name, form=pcbnew.PAD_SHAPE_CIRCLE, unten=True)

    V = {n: Q.aussen(n, 0.4) for n in (4, 5, 6, 37, 39)}
    # Taste OBEN: unten quer zum rechten Pad, damit oben der Weg für die LED frei bleibt
    s1 = (SW1[0] + 3.1, SW1[1] + 1.85)
    B.via(V[4], 'TASTE_OBEN')
    B.via(s1, 'TASTE_OBEN')
    B.spur([V[4], s1], 'TASTE_OBEN', lage=UNTEN)
    # LED: oben im Spalt zwischen Modulpads und Taster
    p7 = Q.modulpad(7)[0]
    B.spur([p7, (p7[0], -7.48), (R1[0] + 0.9125, -7.48), (R1[0] + 0.9125, R1[1])], 'LED_R')
    B.spur([(LED[0], LED[1] + 0.9375), (R1[0] - 0.9125, LED[1] + 0.9375),
            (R1[0] - 0.9125, R1[1])], 'LED_A')
    # Taste UNTEN: unten rechts an der Zelle vorbei
    s2 = (SW2[0] - 3.1, SW2[1] - 1.85)
    B.via(V[6], 'TASTE_UNTEN')
    B.via(s2, 'TASTE_UNTEN')
    B.spur([V[6], (7.4, V[6][1] + 7.4 - V[6][0]), (7.4, 4.0), s2], 'TASTE_UNTEN', lage=UNTEN)
    # SWD: unten zu den Testpunkten (bei offenem Bodendeckel erreichbar)
    for n, name, weg in ((37, 'SWDIO', [(7.9, 8.0), (10.0, 8.0)]), (39, 'SWDCLK', [(8.64, 7.4), (11.94, 7.4)])):
        B.via(V[n], name)
        B.spur([V[n]] + weg + [TP[name]], name, 0.15, UNTEN)
    # VBAT: Modulpads und C1 auf die Kontaktfläche der Zelle
    for n in (19, 23):
        p = (Q.MODUL[0] - 9.0 + 0.5, Q.modulpad(n)[0][1])
        B.via(p, 'VBAT')
    c = (C1[0] - 1.475, C1[1])
    B.via(c, 'VBAT')
    B.spur([c, (c[0], -9.0)], 'VBAT', 0.5, UNTEN)
    # GND
    p21 = Q.modulpad(21)[0]
    v21 = (-5.2, 11.6)
    B.spur([p21, (-5.2, p21[1]), v21], 'GND', 0.3)
    B.via(v21, 'GND')
    for p in (V[5], (C1[0] + 1.475, C1[1]), (LED[0], LED[1] - 0.9375),
              (SW1[0] - 3.1, SW1[1] - 1.85), (SW1[0] + 3.1, SW1[1] - 1.85),
              (SW2[0] - 3.1, SW2[1] + 1.85), (SW2[0] + 3.1, SW2[1] + 1.85)):
        B.via(p, 'GND')

    # Unter der ganzen Zelle liegt nur VBAT: verkratzter Lack kann nichts kurzschließen
    kreis = [(max(X0, ZELLE[0] + 10.25 * math.cos(w)), 10.25 * math.sin(w))
             for w in (math.radians(k) for k in range(-104, 105, 4))]
    B.zone(UNTEN, 'VBAT', kreis)
    zonen = list(B.b.Zones())
    zonen[-1].SetAssignedPriority(1)
    B.zone(UNTEN, 'GND', [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)])
    ant = Q.MODUL[0] + 9.0 - 3.4 - 0.3
    B.zone(None, None, [(ant, -7.25), (X1 + 1, -7.25), (X1 + 1, 7.25), (ant, 7.25)], regel=True)
    B.text('E73a v1', (3.0, 3.0), 0.8)
    B.text('+', (-5.4, -7.4), 1.0)
    return B.b


def pruefe_zelle():
    """Unter der Zelle (Radius 10 mm) darf auf der Unterseite nur VBAT liegen."""
    b = pcbnew.LoadBoard(Q.DATEI)
    fehler = []
    for t in b.GetTracks():
        if t.GetNetname() == 'VBAT' or not t.IsOnLayer(UNTEN):
            continue
        a, e = t.GetStart(), t.GetEnd()
        for k in range(51):
            x = pcbnew.ToMM(a.x + (e.x - a.x) * k / 50) - OX
            y = pcbnew.ToMM(a.y + (e.y - a.y) * k / 50) - OY
            if math.hypot(x - ZELLE[0], y - ZELLE[1]) - pcbnew.ToMM(t.GetWidth()) / 2 < ZELLE_R:
                fehler.append((t.GetNetname(), round(x, 2), round(y, 2)))
                break
    return fehler


def bild():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Polygon
    b = pcbnew.LoadBoard(Q.DATEI)

    def P(v):
        return pcbnew.ToMM(v.x) - OX, OY - pcbnew.ToMM(v.y)

    fig, axs = plt.subplots(1, 2, figsize=(12, 8))
    umriss = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(umriss)
    for ax, lage, titel in ((axs[0], pcbnew.F_Cu, 'Oberseite'),
                            (axs[1], UNTEN, 'Unterseite (von oben durchgesehen)')):
        o = umriss.Outline(0)
        ax.add_patch(Polygon([P(o.CPoint(i)) for i in range(o.PointCount())], fc='#1f5f3a', ec='k'))
        for z in b.Zones():
            if z.GetIsRuleArea():
                ax.add_patch(Polygon([P(z.Outline().CVertex(i)) for i in range(z.Outline().TotalVertices())],
                                     fc='none', ec='w', ls=':', zorder=7))
            elif z.IsOnLayer(lage):
                ps = z.GetFilledPolysList(lage)
                for i in range(ps.OutlineCount()):
                    o = ps.Outline(i)
                    ax.add_patch(Polygon([P(o.CPoint(j)) for j in range(o.PointCount())], lw=0,
                                         fc='#a0503c' if z.GetNetname() == 'VBAT' else '#3f8f5f'))
        for t in b.GetTracks():
            if t.GetClass() == 'PCB_VIA':
                ax.add_patch(Circle(P(t.GetPosition()), 0.3, fc='#c8c8c8', ec='k', lw=0.4, zorder=6))
            elif t.GetLayer() == lage:
                a, e = P(t.GetStart()), P(t.GetEnd())
                ax.plot([a[0], e[0]], [a[1], e[1]], color='#e0963c', lw=pcbnew.ToMM(t.GetWidth()) * 13, zorder=4)
        for fp in b.GetFootprints():
            for p in fp.Pads():
                if p.IsOnLayer(lage):
                    ps = p.GetEffectivePolygon()
                    o = ps.Outline(0)
                    ax.add_patch(Polygon([P(o.CPoint(j)) for j in range(o.PointCount())], fc='#d9a441',
                                         ec='#5a4010', lw=0.4, zorder=5))
        ax.add_patch(Circle((ZELLE[0], -ZELLE[1]), ZELLE_R, fill=False, ls='--', ec='#888', zorder=8))
        texte = ([(5.7, 0, 'E73 (Antenne rechts)'), (5.81, 10.16, 'Taste oben'), (5.81, -10.16, 'Taste unten'),
                  (10.89, 10.2, 'LED'), (13, 8.6, '1k'), (-0.54, 11.43, '100µ')] if lage == pcbnew.F_Cu else
                 [(-2, 0, 'Plus: Zelle liegt hier an'), (0.73, -11.43, 'Minusfeder'), (10.7, -9.9, 'IO'), (13.4, -9.9, 'CLK')])
        for x, y, s in texte:
            ax.text(x, y, s, color='w', ha='center', va='center', fontsize=8, zorder=9,
                    bbox=dict(boxstyle='round,pad=0.2', fc='#000000a0', ec='none'))
        ax.set_aspect('equal')
        ax.set_xlim(-14.5, 16)
        ax.set_ylim(-14, 14)
        ax.set_title(titel)
    fig.suptitle('PCB für das Uhr-Gehäuse: %.1f × %.1f × %.1f mm, 2 Lagen (gestrichelt: CR2016)' % (X1 - X0, Y1 - Y0, DICKE))
    fig.tight_layout()
    fig.savefig(os.path.join(Q.PCB_DIR, 'platine.png'), dpi=130)


if __name__ == '__main__':
    pcbnew.SaveBoard(Q.DATEI, baue())
    print(open(Q.drc()).read())
    print('Unter der Zelle, nicht VBAT:', pruefe_zelle())
    bild()
    if '--fertigung' in sys.argv:
        z = Q.fertigung()
        os.replace(z, z.replace('quer', 'armband'))
