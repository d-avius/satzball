#!/usr/bin/env python3
"""Platine der flachen Variante "E73 quer" (Zelle neben dem Modul), KiCad 7.

    python3 hardware/e73/quer/pcb/tools/gen_pcb_quer.py              # Platine + DRC + Bild
    python3 hardware/e73/quer/pcb/tools/gen_pcb_quer.py --fertigung  # + Gerber, BOM, CPL

Die Platine liegt im Gehäuse rechts neben der CR2032 direkt auf dem Boden.
Darauf: E73-Modul quer (Antenne zeigt nach rechts zum Außenrand), je ein
flacher SMD-Taster (TS-1187A, 5,1 x 5,1 x 1,5 mm) über und unter dem Modul,
LED, R1, C1, Pads für die Messinglaschen der Zelle (+ oben links, − unten
links) und zwei SWD-Testpunkte unten rechts. Unterseite: GND-Fläche.

Koordinaten in mm wie im Gehäuse (Ursprung Gehäusemitte), aber in
KiCad-Richtung: x nach rechts, y nach UNTEN (Gehäuse-y = -KiCad-y).
"""

import csv
import math
import os
import subprocess
import sys
import zipfile

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
PCB_DIR = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(PCB_DIR, '..', '..', 'pcb', 'tools'))
import gen_pcb as G  # noqa: E402  (Hilfsklasse Bau, mm, pt)

DATEI = os.path.join(PCB_DIR, 'satzball-e73-quer.kicad_pcb')
mm, pt, OX, OY = G.mm, G.pt, G.OX, G.OY

# ---------------------------------------------------------------- Maße
X0, X1 = 0.85, 19.75          # Platine links (neben der Zelle) / rechts (Innenwand - 0,15)
Y0, Y1 = -13.05, 13.05
ECKE_R = 1.4                  # rechte Ecken (Gehäuse-Innenecke r 1,5)
DICKE = 0.8

MODUL = (10.7, 0.0)           # Mitte E73, quer, Antenne rechts
SW1 = (9.5, -10.0)            # Taste OBEN (Gehäuse y +10)
SW2 = (9.5, 10.0)             # Taste UNTEN
LED = (2.6, -11.5)
R1 = (4.6, -10.6)             # senkrecht
C1 = (4.4, 10.6)              # senkrecht
PLUS_PAD = (1.1, -9.6, 3.3, -7.0)
MINUS_PAD = (1.1, 7.0, 3.3, 9.6)
TP = {'SWDIO': (15.2, 11.4), 'SWDCLK': (17.4, 11.4)}
TP_D = 1.3
LOECHER = [(17.5, -10.8), (14.8, -11.0)]    # Passstifte im Boden (NPTH)
LOCH_D = 1.1

SPUR = 0.2
VIA_D, VIA_BOHR = 0.6, 0.3

# Randpads E73 im Original-Footprint (Antenne oben): Nummer -> (x, y)
E73 = {}
for n in range(1, 11):
    E73[n] = (-6.5, -5.03 + 1.27 * (n - 1))
for n, x in {11: -4.44, 13: -3.17, 15: -1.9, 17: -0.63, 19: 0.64, 21: 1.91,
             23: 3.18, 25: 4.45}.items():
    E73[n] = (x, 9.0)
for n, y in {26: 6.4, 27: 5.13, 29: 3.86, 31: 2.59, 33: 1.32, 35: 0.05,
             37: -1.22, 39: -2.49, 41: -3.76, 43: -5.03}.items():
    E73[n] = (6.5, y)
NETZE = {4: 'TASTE_OBEN', 5: 'GND', 6: 'TASTE_UNTEN', 7: 'LED_R', 19: 'VBAT',
         21: 'GND', 23: 'VBAT', 37: 'SWDIO', 39: 'SWDCLK'}
# Überstand der Platinenpads über die Modulkante (zum Löten mit der Spitze)
UEBERSTAND = {'oben': 0.8, 'unten': 0.8, 'links': 0.6}


def drehen(x, y):
    """Original (Antenne oben) -> eingebaut (Antenne rechts): 90° im Uhrzeigersinn."""
    return -y, x


def modulpad(n):
    """(Mitte, Größe, Kante) des Platinenpads für Modulpad n, absolut."""
    ox, oy = E73[n]
    x, y = drehen(ox, oy)
    if abs(y + 6.5) < 1e-6:
        kante, ue = 'oben', UEBERSTAND['oben']
        y0, y1 = -6.5 - ue, -6.5 + 1.0
        return (MODUL[0] + x, MODUL[1] + (y0 + y1) / 2), (1.0, y1 - y0), kante
    if abs(y - 6.5) < 1e-6:
        ue = UEBERSTAND['unten']
        y0, y1 = 6.5 - 1.0, 6.5 + ue
        return (MODUL[0] + x, MODUL[1] + (y0 + y1) / 2), (1.0, y1 - y0), 'unten'
    ue = UEBERSTAND['links']
    x0, x1 = -9.0 - ue, -9.0 + 1.0
    return (MODUL[0] + (x0 + x1) / 2, MODUL[1] + y), (x1 - x0, 1.0), 'links'


def aussen(n, d=0.4):
    """Punkt im überstehenden Teil des Pads (für Via/Leiterbahn)."""
    (cx, cy), _, k = modulpad(n)
    if k == 'oben':
        return (cx, MODUL[1] - 6.5 - d)
    if k == 'unten':
        return (cx, MODUL[1] + 6.5 + d)
    return (MODUL[0] - 9.0 - d + 0.1, cy)


def baue():
    B = G.Bau()
    ds = B.b.GetDesignSettings()
    ds.SetBoardThickness(mm(DICKE))
    r = ECKE_R
    # Umriss: links eckig (liegt frei neben der Zelle), rechts gerundet
    B.kante((X0, Y0), (X1 - r, Y0))
    B.bogen((X1 - r, Y0 + r), r, -90)
    B.kante((X1, Y0 + r), (X1, Y1 - r))
    B.bogen((X1 - r, Y1 - r), r, 0)
    B.kante((X1 - r, Y1), (X0, Y1))
    B.kante((X0, Y1), (X0, Y0))

    # ---- U1: nur die Randpads; 11, 13 (XL1/XL2) und 15, 17 entfallen
    u1 = B.fp_neu('U1', 'E73-2G4M08S1C', MODUL)
    for n in E73:
        if n in (11, 13, 15, 17):
            continue
        (cx, cy), gr, _ = modulpad(n)
        B.pad(u1, n, MODUL, (cx - MODUL[0], cy - MODUL[1]), gr, NETZE.get(n))
    mx, my = MODUL
    for a, c in (((-9, -6.5), (9, -6.5)), ((9, -6.5), (9, 6.5)), ((9, 6.5), (-9, 6.5)),
                 ((-9, 6.5), (-9, -6.5))):
        s = pcbnew.PCB_SHAPE(B.b)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(pt(mx + a[0], my + a[1]))
        s.SetEnd(pt(mx + c[0], my + c[1]))
        s.SetLayer(pcbnew.F_Fab)
        s.SetWidth(mm(0.1))
        B.b.Add(s)
    # Markierung Pad 1 (oben rechts am Modul, Antennenseite)
    p1 = modulpad(1)[0]
    B.text('1', (p1[0] + 0.1, p1[1] - 1.35), 0.8)

    # ---- Taster TS-1187A (Footprint wie ALPS SKQG): Pads 1 (oben) / 2 (unten) je
    # paarweise intern verbunden, geschaltet wird zwischen 1 und 2
    sw1 = B.lib('Button_Switch_SMD', 'SW_SPST_SKQG_WithoutStem', 'SW1', 'TS-1187A-B-A-B',
                SW1, {'1': 'GND', '2': 'TASTE_OBEN'})
    sw2 = B.lib('Button_Switch_SMD', 'SW_SPST_SKQG_WithoutStem', 'SW2', 'TS-1187A-B-A-B',
                SW2, {'1': 'TASTE_UNTEN', '2': 'GND'})
    for fp, nc in ((sw1, ((-1, '1'), (-1, '2'))), (sw2, ((1, '1'), (-1, '2')))):
        for g in list(fp.GraphicalItems()):
            if g.GetLayer() == pcbnew.F_SilkS:
                g.SetLayer(pcbnew.F_Fab)
            elif g.GetLayer() == pcbnew.F_CrtYd:
                # Der Bibliotheks-Courtyard schließt die Pads großzügig ein; R1, C1 und
                # die LED sitzen näher (Kupferabstand trotzdem >= 0,2 mm).
                fp.Remove(g)
        for z in list(fp.Zones()):      # Sperrflächen des Bibliotheks-Footprints entfernen
            fp.Remove(z)
        # Je Paar ist nur ein Pad angeschlossen (das andere ist intern verbunden)
        mx_fp = pcbnew.ToMM(fp.GetPosition().x)
        for q in fp.Pads():
            seite = 1 if pcbnew.ToMM(q.GetPosition().x) > mx_fp else -1
            if (seite, q.GetNumber()) in nc:
                q.SetNetCode(0)

    # ---- LED, R1, C1
    B.lib('LED_SMD', 'LED_0805_2012Metric', 'D1', 'LED rot 0805', LED,
          {'1': 'GND', '2': 'LED_A'})
    r1 = B.lib('Resistor_SMD', 'R_0805_2012Metric', 'R1', '1k', R1, {}, rot=90)
    c1 = B.lib('Capacitor_SMD', 'C_1206_3216Metric', 'C1', '100u 6V3 X5R', C1, {}, rot=90)

    def oben_unten(fp, netz_oben, netz_unten):
        pads = sorted(fp.Pads(), key=lambda q: q.GetPosition().y)
        pads[0].SetNet(B.netz(netz_oben))
        pads[1].SetNet(B.netz(netz_unten))
        return [(pcbnew.ToMM(q.GetPosition().x) - OX, pcbnew.ToMM(q.GetPosition().y) - OY)
                for q in pads]
    r1o, r1u = oben_unten(r1, 'LED_A', 'LED_R')
    c1o, c1u = oben_unten(c1, 'VBAT', 'GND')

    # ---- Laschen-Pads und Testpunkte
    for ref, (x0, y0, x1, y1), netz in (('J1', PLUS_PAD, 'VBAT'), ('J2', MINUS_PAD, 'GND')):
        c = ((x0 + x1) / 2, (y0 + y1) / 2)
        fp = B.fp_neu(ref, 'Zelle ' + ('+' if netz == 'VBAT' else '-'), c)
        B.pad(fp, 1, c, (0, 0), (x1 - x0, y1 - y0), netz)
    for name, p in TP.items():
        fp = B.fp_neu('TP_' + name, name, p)
        B.pad(fp, 1, p, (0, 0), (TP_D, TP_D), name, form=pcbnew.PAD_SHAPE_CIRCLE)
    for i, p in enumerate(LOECHER):
        fp = B.fp_neu('H%d' % (i + 1), 'Passloch', p)
        h = pcbnew.PAD(fp)
        h.SetAttribute(pcbnew.PAD_ATTRIB_NPTH)
        h.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
        h.SetSize(pcbnew.VECTOR2I(mm(LOCH_D), mm(LOCH_D)))
        h.SetDrillSize(pcbnew.VECTOR2I(mm(LOCH_D), mm(LOCH_D)))
        ls = pcbnew.LSET()
        ls.AddLayer(pcbnew.F_Cu)
        ls.AddLayer(pcbnew.B_Cu)
        ls.AddLayer(pcbnew.F_Mask)
        ls.AddLayer(pcbnew.B_Mask)
        h.SetLayerSet(ls)
        h.SetPosition(pt(*p))
        fp.Add(h)

    # ---- Verbindungen
    B_ = pcbnew.B_Cu
    # Taste OBEN: Pad 4 direkt hoch in SW1 Pad 2 (rechts)
    p4 = aussen(4)
    B.spur([modulpad(4)[0], (p4[0], SW1[1] + 1.85)], 'TASTE_OBEN')
    # Taste UNTEN: Pad 6 per Via, unten zu SW2 Pad 1 (links)
    v6 = aussen(6)
    sw2s = (SW2[0] - 3.1, SW2[1] - 1.85)
    B.via(v6, 'TASTE_UNTEN')
    B.via(sw2s, 'TASTE_UNTEN')
    B.spur([v6, (v6[0], -4.0), (sw2s[0], 4.0), sw2s], 'TASTE_UNTEN', lage=B_)
    # LED: Pad 7 per Via -> unten -> R1 (unteres Pad) -> R1 oben -> LED-Anode
    v7 = aussen(7)
    vr = (R1[0], -8.4)
    B.via(v7, 'LED_R')
    B.via(vr, 'LED_R')
    B.spur([v7, (v7[0], vr[1]), vr], 'LED_R', lage=B_)
    B.spur([vr, r1u], 'LED_R')
    B.spur([r1o, (r1o[0], LED[1]), (LED[0] + 0.9375, LED[1])], 'LED_A')
    # LED-Kathode -> GND-Via
    vk = (LED[0] - 0.9375, -10.2)
    B.spur([(LED[0] - 0.9375, LED[1]), vk], 'GND')
    B.via(vk, 'GND')
    # GND-Vias in Pad 5, 21, Tasterpads, C1, Minuspad
    for p in (aussen(5), (MODUL[0] - 9.0 - 0.6 + 0.35, modulpad(21)[0][1]),
              (SW1[0] + 3.1, SW1[1] - 1.85), (SW2[0] + 3.1, SW2[1] + 1.85),
              c1u, (2.2, 8.9)):
        B.via(p, 'GND')
    # VBAT: Pluspad -> unten -> Pad 19, Pad 23, C1
    vx = MODUL[0] - 9.0 + 0.6
    vp = (2.2, -7.7)
    v19 = (vx, modulpad(19)[0][1])
    v23 = (vx, modulpad(23)[0][1])
    vc = c1o
    for v in (vp, v19, v23, vc):
        B.via(v, 'VBAT')
    B.spur([vp, (vx, -4.0), v19, v23, (vx, 6.0), vc], 'VBAT', 0.3, B_)
    # SWD: Via im Pad 37/39 (unten am Modul), unten zu den Testpunkten
    for n, name in ((37, 'SWDIO'), (39, 'SWDCLK')):
        v = aussen(n)
        B.via(v, name)
        t = TP[name]
        B.spur([v, (v[0], 8.8), (t[0], t[1] - 1.6), t], name, 0.15, B_)
        B.via(t, name)

    # ---- Flächen: unten GND, Antennenbereich frei
    B.zone(pcbnew.B_Cu, 'GND', [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)])
    ant_x = MODUL[0] + 9.0 - 3.4 - 0.3
    B.zone(None, None, [(ant_x, -8.0), (X1 + 1, -8.0), (X1 + 1, 8.0), (ant_x, 8.0)], regel=True)

    B.text('E73q v1', (8.0, 0.0), 0.8, pcbnew.B_SilkS)
    B.text('JLCJLCJLCJLC', (MODUL[0] - 1.5, MODUL[1] + 2.5), 0.8)
    return B.b


def drc():
    b = pcbnew.LoadBoard(DATEI)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pcbnew.SaveBoard(DATEI, b)
    bericht = os.path.join(PCB_DIR, 'drc.txt')
    pcbnew.WriteDRCReport(b, bericht, pcbnew.EDA_UNITS_MILLIMETRES, True)
    return bericht


# LCSC-Nummern (JLCPCB "Basic" Parts, geprüft 17.12.2026) für optionale Bestückung
LCSC = {'SW1': 'C318884', 'SW2': 'C318884', 'D1': 'C84256', 'R1': 'C17513', 'C1': 'C15008'}


def fertigung():
    aus = os.path.join(PCB_DIR, 'fertigung')
    gerb = os.path.join(aus, 'gerber')
    os.makedirs(gerb, exist_ok=True)
    for f in os.listdir(gerb):
        os.remove(os.path.join(gerb, f))
    lagen = 'F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,B.SilkS,F.Paste,B.Paste,Edge.Cuts'
    subprocess.run(['kicad-cli', 'pcb', 'export', 'gerbers', '--layers', lagen,
                    '--subtract-soldermask', '--no-x2', '-o', gerb + '/', DATEI], check=True)
    subprocess.run(['kicad-cli', 'pcb', 'export', 'drill', '--format', 'excellon',
                    '--excellon-separate-th', '-o', gerb + '/', DATEI], check=True)
    z = os.path.join(aus, 'satzball-e73-quer-gerber.zip')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(os.listdir(gerb)):
            zf.write(os.path.join(gerb, f), f)
    # BOM und Bestückungsliste (CPL) im JLCPCB-Format, nur die kleinen Teile
    b = pcbnew.LoadBoard(DATEI)
    with open(os.path.join(aus, 'jlcpcb-bom.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC Part #'])
        gruppen = {}
        for fp in b.GetFootprints():
            ref = fp.GetReference()
            if ref in LCSC:
                key = (fp.GetValue(), str(fp.GetFPID().GetLibItemName()), LCSC[ref])
                gruppen.setdefault(key, []).append(ref)
        for (wert, fpn, lcsc), refs in sorted(gruppen.items()):
            w.writerow([wert, ','.join(sorted(refs)), fpn, lcsc])
    with open(os.path.join(aus, 'jlcpcb-cpl.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
        for fp in b.GetFootprints():
            ref = fp.GetReference()
            if ref in LCSC:
                c = fp.GetPosition()
                # gleiche Koordinaten wie in den Gerber-Dateien (KiCad: Y gespiegelt)
                w.writerow([ref, '%.3fmm' % pcbnew.ToMM(c.x),
                            '%.3fmm' % -pcbnew.ToMM(c.y), 'Top',
                            '%.0f' % fp.GetOrientationDegrees()])
    return z


def vorschau():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon, Circle

    b = pcbnew.LoadBoard(DATEI)

    def P(v):
        return (pcbnew.ToMM(v.x) - OX, -(pcbnew.ToMM(v.y) - OY))

    def polys(ps):
        out = []
        for i in range(ps.OutlineCount()):
            o = ps.Outline(i)
            out.append(([P(o.CPoint(j)) for j in range(o.PointCount())], False))
            for h in range(ps.HoleCount(i)):
                hh = ps.Hole(i, h)
                out.append(([P(hh.CPoint(j)) for j in range(hh.PointCount())], True))
        return out

    namen = {'U1': 'E73 (Antenne →)', 'SW1': 'Taste OBEN', 'SW2': 'Taste UNTEN', 'D1': 'LED',
             'R1': '1k', 'C1': '100µ', 'TP_SWDIO': 'IO', 'TP_SWDCLK': 'CK', 'J1': '+', 'J2': '−'}
    fig, axs = plt.subplots(1, 2, figsize=(11, 7))
    ps = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(ps)
    for ax, lage, titel in ((axs[0], pcbnew.F_Cu, 'Oberseite'),
                            (axs[1], pcbnew.B_Cu, 'Unterseite (durchsichtig von oben)')):
        for p, loch in polys(ps):
            ax.add_patch(Polygon(p, closed=True, fc='white' if loch else '#1f5f3a', ec='k',
                                 lw=1.0, zorder=0))
        for z in b.Zones():
            if z.GetIsRuleArea():
                ax.add_patch(Polygon([P(z.Outline().CVertex(i))
                                      for i in range(z.Outline().TotalVertices())],
                                     closed=True, fc='#ffffff30', ec='w', ls=':', zorder=7))
                continue
            if z.IsOnLayer(lage):
                for p, loch in polys(z.GetFilledPolysList(lage)):
                    ax.add_patch(Polygon(p, closed=True, lw=0, zorder=1,
                                         fc='#1f5f3a' if loch else '#3f8f5f'))
        for t in b.GetTracks():
            if t.GetClass() == 'PCB_VIA':
                ax.add_patch(Circle(P(t.GetPosition()), pcbnew.ToMM(t.GetWidth()) / 2,
                                    fc='#b0b0b0', ec='k', lw=0.3, zorder=6))
            elif t.GetLayer() == lage:
                a, e = P(t.GetStart()), P(t.GetEnd())
                ax.plot([a[0], e[0]], [a[1], e[1]], color='#b8742a', zorder=3,
                        lw=pcbnew.ToMM(t.GetWidth()) * 10, solid_capstyle='round')
        for fp in b.GetFootprints():
            for pad in fp.Pads():
                if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                    ax.add_patch(Circle(P(pad.GetPosition()), LOCH_D / 2, fc='white', ec='k',
                                        lw=0.4, zorder=6))
                    continue
                if pad.IsOnLayer(lage):
                    for p, _ in polys(pad.GetEffectivePolygon()):
                        ax.add_patch(Polygon(p, closed=True, fc='#d9a441', ec='#7a5a20',
                                             lw=0.3, zorder=5))
            if lage == pcbnew.F_Cu and fp.GetReference() in namen:
                x, y = P(fp.GetPosition())
                ax.text(x, y, namen[fp.GetReference()], ha='center', va='center', fontsize=7,
                        color='white', zorder=9,
                        bbox=dict(boxstyle='round,pad=0.15', fc='#00000088', ec='none'))
        if lage == pcbnew.F_Cu:
            mx, my = MODUL
            ax.add_patch(Polygon([(mx - 9, my - 6.5), (mx + 9, my - 6.5), (mx + 9, my + 6.5),
                                  (mx - 9, my + 6.5)], closed=True, fill=False, ec='w',
                                 ls='--', lw=0.8, zorder=8))
            for s in (SW1, SW2):
                ax.add_patch(Polygon([(s[0] - 2.55, -s[1] - 2.55), (s[0] + 2.55, -s[1] - 2.55),
                                      (s[0] + 2.55, -s[1] + 2.55), (s[0] - 2.55, -s[1] + 2.55)],
                                     closed=True, fill=False, ec='w', ls='--', lw=0.8, zorder=8))
        # Zelle links daneben (Gehäusemaß)
        ax.add_patch(Circle((-9.65, 0), 10.0, fill=False, ec='#555', ls='--', lw=0.8))
        ax.text(-9.65, 0, 'CR2032\n(im Gehäuse)', ha='center', va='center', fontsize=8,
                color='#555')
        ax.set_aspect('equal')
        ax.set_xlim(-21, 21)
        ax.set_ylim(-14.5, 14.5)
        ax.set_title(titel, fontsize=10)
        ax.grid(alpha=0.2)
    fig.suptitle('Satzball E73 quer – Platine %.2f × %.1f × %.1f mm, 2 Lagen'
                 % (X1 - X0, Y1 - Y0, DICKE), fontsize=11)
    fig.tight_layout()
    ziel = os.path.join(PCB_DIR, 'platine.png')
    fig.savefig(ziel, dpi=170)
    return ziel


if __name__ == '__main__':
    pcbnew.SaveBoard(DATEI, baue())
    print(open(drc()).read())
    print(vorschau())
    if '--fertigung' in sys.argv:
        print(fertigung())
