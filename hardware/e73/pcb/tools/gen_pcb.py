#!/usr/bin/env python3
"""Erzeugt die Platine der Variante E73 (KiCad 7) und prüft sie.

    python3 hardware/e73/pcb/tools/gen_pcb.py            # Platine + DRC
    python3 hardware/e73/pcb/tools/gen_pcb.py --fertigung # zusätzlich Gerber/Bohrdaten (ZIP)

Die Platine ersetzt den Zwischenboden des Gehäuses (0,8 mm) und liegt direkt
auf der Knopfzelle. Oberseite: Modul, Taster, LED, R, C, Testpunkte.
Unterseite: ganzflächig Plus (VBAT); in der Mitte ein freiliegendes rundes
Pad, auf das der Becher der CR2032 (Plus) von unten drückt. Signale liegen
fast nur oben; die zwei SWD-Leitungen laufen am rechten Rand unten
(abgedeckt von Lötstopplack).

Koordinaten in mm, Ursprung in der Platinenmitte, KiCad-Richtung (y nach
unten). Gehäuse-y = -KiCad-y. Antenne zeigt nach oben (negatives y).
"""

import os
import subprocess
import sys
import zipfile

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
PCB_DIR = os.path.dirname(HIER)
DATEI = os.path.join(PCB_DIR, 'satzball-e73.kicad_pcb')
FP_LIB = '/usr/share/kicad/footprints'

# Platinenmitte im KiCad-Blatt
OX, OY = 100.0, 100.0

# ---------------------------------------------------------------- Maße
PLATINE_B = 21.7          # Gehäuse innen 22,0 (0,15 Spiel je Seite)
PLATINE_L = 24.7          # Gehäuse innen 25,0
ECKE_R = 1.3
DICKE = 0.8
# Kerbe rechts für die Minuslasche (Gehäuse-Schlitz bei x 10,35..10,95)
KERBE_X = 10.0
KERBE_Y0, KERBE_Y1 = 5.35, 9.15

MODUL = (3.0, -3.1)       # Mitte des E73 (Gehäuse: x 3,0, y 3,1)
SW1 = (-7.6, -6.8)        # Taste OBEN
SW2 = (-7.6, 6.8)         # Taste UNTEN
LED = (-6.0, -0.5)
R1 = (-6.4, 1.45)
C1 = (2.0, 8.6)
ZELLE = (-1.2, 2.25)      # Zellmitte (Gehäuse: zelle_x -1,2, zelle_y -2,25)
PLUS_PAD_D = 10.0
MINUS_PAD = (8.25, 5.75, 9.7, 8.75)   # x0, y0, x1, y1
TP = {'SWDIO': (9.4, 11.3), 'SWDCLK': (7.4, 11.3), 'VBAT': (5.4, 11.3)}
TP_D = 1.3

SPUR = 0.2
SPUR_SWD = 0.15
VIA_D, VIA_BOHR = 0.6, 0.3

# E73-2G4M08S1C: Randpads (nach dem Snapeda-Footprint, Draufsicht, Antenne oben)
E73_LINKS = {n: -5.03 + 1.27 * (n - 1) for n in range(1, 11)}            # x -6,5
E73_UNTEN = {15: -1.9, 17: -0.63, 19: 0.64, 21: 1.91,
             23: 3.18, 25: 4.45}                                           # y +9
E73_RECHTS = {26: 6.4, 27: 5.13, 29: 3.86, 31: 2.59, 33: 1.32, 35: 0.05,
              37: -1.22, 39: -2.49, 41: -3.76, 43: -5.03}                  # x +6,5

NETZE = {4: 'TASTE_OBEN', 5: 'GND', 6: 'TASTE_UNTEN', 7: 'LED_A', 19: 'VBAT',
         21: 'GND', 23: 'VBAT', 37: 'SWDIO', 39: 'SWDCLK'}


def mm(v):
    return pcbnew.FromMM(v)


def pt(x, y):
    return pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))


class Bau:
    def __init__(self):
        self.b = pcbnew.BOARD()
        self.netze = {}
        ds = self.b.GetDesignSettings()
        ds.SetBoardThickness(mm(DICKE))
        ds.m_TrackMinWidth = mm(0.127)
        ds.m_MinClearance = mm(0.127)
        ds.m_CopperEdgeClearance = mm(0.25)
        ds.m_ViasMinSize = mm(0.5)
        ds.m_MinThroughDrill = mm(0.3)
        ds.m_HoleClearance = mm(0.2)
        ds.m_SolderMaskMinWidth = mm(0.0)
        nc = ds.m_NetSettings.m_DefaultNetClass
        nc.SetClearance(mm(0.15))
        nc.SetTrackWidth(mm(SPUR))
        nc.SetViaDiameter(mm(VIA_D))
        nc.SetViaDrill(mm(VIA_BOHR))

    def netz(self, name):
        if name is None:
            return None
        if name not in self.netze:
            n = pcbnew.NETINFO_ITEM(self.b, name)
            self.b.Add(n)
            self.netze[name] = n
        return self.netze[name]

    # ---- Grundelemente
    def kante(self, a, b):
        s = pcbnew.PCB_SHAPE(self.b)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(pt(*a))
        s.SetEnd(pt(*b))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(mm(0.05))
        self.b.Add(s)

    def bogen(self, mitte, r, w0):
        import math
        s = pcbnew.PCB_SHAPE(self.b)
        s.SetShape(pcbnew.SHAPE_T_ARC)
        p = [(mitte[0] + r * math.cos(math.radians(w)), mitte[1] + r * math.sin(math.radians(w)))
             for w in (w0, w0 + 45, w0 + 90)]
        s.SetArcGeometry(pt(*p[0]), pt(*p[1]), pt(*p[2]))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(mm(0.05))
        self.b.Add(s)

    def spur(self, punkte, netz, breite=SPUR, lage=pcbnew.F_Cu):
        for a, c in zip(punkte, punkte[1:]):
            t = pcbnew.PCB_TRACK(self.b)
            t.SetStart(pt(*a))
            t.SetEnd(pt(*c))
            t.SetWidth(mm(breite))
            t.SetLayer(lage)
            t.SetNet(self.netz(netz))
            self.b.Add(t)

    def via(self, p, netz):
        v = pcbnew.PCB_VIA(self.b)
        v.SetPosition(pt(*p))
        v.SetWidth(mm(VIA_D))
        v.SetDrill(mm(VIA_BOHR))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetNet(self.netz(netz))
        self.b.Add(v)

    def fp_neu(self, ref, wert, mitte):
        fp = pcbnew.FOOTPRINT(self.b)
        fp.SetReference(ref)
        fp.SetValue(wert)
        fp.SetPosition(pt(*mitte))
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        self.b.Add(fp)
        return fp

    def pad(self, fp, nr, mitte_fp, rel, groesse, netz, form=pcbnew.PAD_SHAPE_RECT,
            unten=False):
        p = pcbnew.PAD(fp)
        p.SetNumber(str(nr))
        p.SetShape(form)
        p.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
        ls = pcbnew.LSET()
        if unten:
            ls.AddLayer(pcbnew.B_Cu)
            ls.AddLayer(pcbnew.B_Mask)
        else:
            ls.AddLayer(pcbnew.F_Cu)
            ls.AddLayer(pcbnew.F_Mask)
        p.SetLayerSet(ls)
        p.SetSize(pcbnew.VECTOR2I(mm(groesse[0]), mm(groesse[1])))
        p.SetPos0(pcbnew.VECTOR2I(mm(rel[0]), mm(rel[1])))
        p.SetPosition(pt(mitte_fp[0] + rel[0], mitte_fp[1] + rel[1]))
        if netz:
            p.SetNet(self.netz(netz))
        fp.Add(p)
        return p

    def lib(self, lib, name, ref, wert, mitte, netze, rot=0):
        fp = pcbnew.FootprintLoad(os.path.join(FP_LIB, lib + '.pretty'), name)
        fp.SetReference(ref)
        fp.SetValue(wert)
        self.b.Add(fp)
        fp.SetPosition(pt(*mitte))
        if rot:
            fp.SetOrientationDegrees(rot)
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        for p in fp.Pads():
            n = netze.get(p.GetNumber())
            if n:
                p.SetNet(self.netz(n))
        return fp

    def zone(self, lage, netz, ecken, regel=False):
        z = pcbnew.ZONE(self.b)
        if lage is not None:
            z.SetLayer(lage)
        if regel:
            z.SetIsRuleArea(True)
            z.SetDoNotAllowCopperPour(True)
            z.SetDoNotAllowTracks(True)
            z.SetDoNotAllowVias(True)
            z.SetDoNotAllowPads(False)
            z.SetDoNotAllowFootprints(False)
            ls = pcbnew.LSET()
            ls.AddLayer(pcbnew.F_Cu)
            ls.AddLayer(pcbnew.B_Cu)
            z.SetLayerSet(ls)
        else:
            z.SetNet(self.netz(netz))
            z.SetLocalClearance(mm(0.25))
            z.SetMinThickness(mm(0.25))
            z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
            z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        o = z.Outline()
        o.NewOutline()
        for x, y in ecken:
            o.Append(mm(OX + x), mm(OY + y))
        self.b.Add(z)
        return z

    def text(self, s, p, groesse=0.8, lage=pcbnew.F_SilkS):
        t = pcbnew.PCB_TEXT(self.b)
        t.SetText(s)
        t.SetPosition(pt(*p))
        t.SetLayer(lage)
        t.SetTextSize(pcbnew.VECTOR2I(mm(groesse), mm(groesse)))
        t.SetTextThickness(mm(0.12))
        self.b.Add(t)


def baue():
    B = Bau()
    b2, l2, r = PLATINE_B / 2, PLATINE_L / 2, ECKE_R

    # ---------------- Umriss mit Kerbe rechts
    B.kante((-b2 + r, -l2), (b2 - r, -l2))
    B.bogen((b2 - r, -l2 + r), r, -90)
    B.kante((b2, -l2 + r), (b2, KERBE_Y0))
    B.kante((b2, KERBE_Y0), (KERBE_X, KERBE_Y0))
    B.kante((KERBE_X, KERBE_Y0), (KERBE_X, KERBE_Y1))
    B.kante((KERBE_X, KERBE_Y1), (b2, KERBE_Y1))
    B.kante((b2, KERBE_Y1), (b2, l2 - r))
    B.bogen((b2 - r, l2 - r), r, 0)
    B.kante((b2 - r, l2), (-b2 + r, l2))
    B.bogen((-b2 + r, l2 - r), r, 90)
    B.kante((-b2, l2 - r), (-b2, -l2 + r))
    B.bogen((-b2 + r, -l2 + r), r, 180)

    # ---------------- U1 E73-2G4M08S1C (nur Randpads, Innenpads bleiben frei)
    mx, my = MODUL
    u1 = B.fp_neu('U1', 'E73-2G4M08S1C', MODUL)
    for n, y in E73_LINKS.items():
        B.pad(u1, n, MODUL, (-6.5, y), (2.0, 1.0), NETZE.get(n))
    for n, x in E73_UNTEN.items():
        B.pad(u1, n, MODUL, (x, 9.0), (1.0, 2.0), NETZE.get(n))
    for n, y in E73_RECHTS.items():
        B.pad(u1, n, MODUL, (6.5, y), (2.0, 1.0), NETZE.get(n))
    # Umriss des Moduls auf Fab/Silk (nur außerhalb der Pads sichtbar)
    for lage in (pcbnew.F_Fab,):
        for a, c in (((-6.5, -9.0), (6.5, -9.0)), ((6.5, -9.0), (6.5, 9.0)),
                     ((6.5, 9.0), (-6.5, 9.0)), ((-6.5, 9.0), (-6.5, -9.0))):
            s = pcbnew.PCB_SHAPE(B.b)
            s.SetShape(pcbnew.SHAPE_T_SEGMENT)
            s.SetStart(pt(mx + a[0], my + a[1]))
            s.SetEnd(pt(mx + c[0], my + c[1]))
            s.SetLayer(lage)
            s.SetWidth(mm(0.1))
            B.b.Add(s)
    # Markierung Pad 1 / Antennenende auf dem Silk, links oberhalb von Pad 1
    B.text('1', (mx - 6.5 - 1.6 + 0.6, my - 5.03 - 1.1), 0.8)

    # ---------------- SW1/SW2: 6x6-Taster THT, Beine flach nach außen gebogen
    # Diagonal: inneres rechtes Bein = GND, äußeres linkes Bein = Signal.
    for ref, mitte, sig in (('SW1', SW1, 'TASTE_OBEN'), ('SW2', SW2, 'TASTE_UNTEN')):
        fp = B.fp_neu(ref, 'DTS-61K', mitte)
        aussen = -1 if mitte[1] < 0 else 1      # Seite zum Platinenrand
        beine = {
            '1': ((-2.25, aussen * 4.0), sig),    # außen links: Signal
            '2': ((2.25, aussen * 4.0), None),
            '3': ((-2.25, -aussen * 4.0), None),
            '4': ((2.25, -aussen * 4.0), 'GND'),  # innen rechts: GND
        }
        for nr, (rel, n) in beine.items():
            B.pad(fp, nr, mitte, rel, (1.0, 1.6), n)
        # Gehäuse des Tasters auf Silk (6 x 6), nur die Ecken
        for sx in (-1, 1):
            for sy in (-1, 1):
                ex, ey = mitte[0] + sx * 3.0, mitte[1] + sy * 3.0
                for d in ((-sx * 0.8, 0), (0, -sy * 0.8)):
                    s = pcbnew.PCB_SHAPE(B.b)
                    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
                    s.SetStart(pt(ex, ey))
                    s.SetEnd(pt(ex + d[0], ey + d[1]))
                    s.SetLayer(pcbnew.F_Fab)
                    s.SetWidth(mm(0.1))
                    B.b.Add(s)

    # ---------------- D1, R1, C1
    # LED: Pad 1 = Kathode (links), Pad 2 = Anode (rechts, direkt an Modulpad 7)
    B.lib('LED_SMD', 'LED_0805_2012Metric', 'D1', 'LED rot 0805', LED,
          {'1': 'LED_K', '2': 'LED_A'})
    B.lib('Resistor_SMD', 'R_0805_2012Metric', 'R1', '1k', R1,
          {'1': 'LED_K', '2': 'GND'})
    B.lib('Capacitor_SMD', 'C_1206_3216Metric', 'C1', '100u 6V3 X5R', C1,
          {'1': 'GND', '2': 'VBAT'})

    # ---------------- Testpunkte (SWD + VBAT), GND = Minuspad
    for name, p in TP.items():
        fp = B.fp_neu('TP_' + name, name, p)
        B.pad(fp, 1, p, (0, 0), (TP_D, TP_D), name, form=pcbnew.PAD_SHAPE_CIRCLE)

    # ---------------- Zellkontakte
    # Minus: Lasche aus Messing kommt rechts in der Kerbe hoch und wird umgebogen
    x0, y0, x1, y1 = MINUS_PAD
    fp = B.fp_neu('J1', 'Zelle minus', ((x0 + x1) / 2, (y0 + y1) / 2))
    B.pad(fp, 1, ((x0 + x1) / 2, (y0 + y1) / 2), (0, 0), (x1 - x0, y1 - y0), 'GND')
    # Plus: rundes Pad auf der Unterseite
    fp = B.fp_neu('J2', 'Zelle plus', ZELLE)
    B.pad(fp, 1, ZELLE, (0, 0), (PLUS_PAD_D, PLUS_PAD_D), 'VBAT',
          form=pcbnew.PAD_SHAPE_CIRCLE, unten=True)

    # ---------------- Leiterbahnen oben
    def mp(n):
        if n in E73_LINKS:
            return (mx - 6.5, my + E73_LINKS[n])
        if n in E73_UNTEN:
            return (mx + E73_UNTEN[n], my + 9.0)
        return (mx + 6.5, my + E73_RECHTS[n])

    # Pad 4 -> SW1 Signal (außen links), unter dem Tastergehäuse durch
    p4 = mp(4)
    sw1s = (SW1[0] - 2.25, SW1[1] - 4.0)
    B.spur([p4, (-4.75, p4[1]), (-4.75, SW1[1]), (sw1s[0], SW1[1]), sw1s], 'TASTE_OBEN')
    # Pad 6 -> SW2 Signal: unter dem Modul nach unten, dann unter SW2 durch
    p6 = mp(6)
    sw2s = (SW2[0] - 2.25, SW2[1] + 4.0)
    B.spur([p6, (-2.0, p6[1]), (-2.0, 4.4), (-4.75, 4.4), (-4.75, SW2[1]),
            (sw2s[0], SW2[1]), sw2s], 'TASTE_UNTEN')
    # GND: SW1 (innen rechts) -> Pad 5
    p5 = mp(5)
    sw1g = (SW1[0] + 2.25, SW1[1] + 4.0)
    B.spur([sw1g, (sw1g[0], p5[1]), p5], 'GND')
    # GND: SW1 -> links um LED/R1 herum -> SW2 (innen rechts)
    sw2g = (SW2[0] + 2.25, SW2[1] - 4.0)
    B.spur([sw1g, (sw1g[0], -1.5), (-8.4, -1.5), (-8.4, 2.6), (sw2g[0], 2.6), sw2g], 'GND')
    # R1 Pad 2 -> SW2 GND (liegt direkt daneben)
    r1b = (R1[0] + 0.9125, R1[1])
    B.spur([r1b, (sw2g[0], r1b[1]), (sw2g[0], sw2g[1])], 'GND')
    # LED-Kathode -> R1 Pad 1
    B.spur([(LED[0] - 0.9375, LED[1]), (R1[0] - 0.9125, R1[1])], 'LED_K')
    # Pad 7 -> LED-Anode
    B.spur([mp(7), (LED[0] + 0.9375, LED[1])], 'LED_A')

    # Versorgung: Pad 19 / 23 per Via auf die Plus-Fläche unten, C1 an Pad 19
    p19, p21, p23 = mp(19), mp(21), mp(23)
    B.via((p19[0], p19[1] + 0.5), 'VBAT')
    B.via((p23[0], p23[1] + 0.5), 'VBAT')
    c1p = (C1[0] + 1.475, C1[1])
    c1m = (C1[0] - 1.475, C1[1])
    B.spur([p19, (p19[0], c1p[1])], 'VBAT', 0.3)
    B.via(c1p, 'VBAT')
    # GND: Pad 21, C1 und Minuspad
    B.spur([p21, (p21[0], 10.2)], 'GND', 0.3)
    B.spur([c1m, (c1m[0], 10.2), (9.0, 10.2), (9.0, MINUS_PAD[3] - 0.3)], 'GND', 0.3)
    # GND links (Pad 5) und rechts (Pad 21) auch auf der Platine verbinden:
    # unter dem Modul durch; die Pads 11 und 13 (XL1/XL2, unbenutzt) entfallen dafür.
    B.spur([p5, (-1.6, p5[1]), (-1.6, c1m[1]), c1m], 'GND')
    # VBAT-Testpunkt
    B.via(TP['VBAT'], 'VBAT')

    # SWD: Via im Modulpad, unten am rechten Rand nach unten, Via im Testpunkt
    p37, p39 = mp(37), mp(39)
    v37 = (p37[0] + 0.5, p37[1])
    v39 = (p39[0] + 0.5, p39[1])
    B.via(v37, 'SWDIO')
    B.via(v39, 'SWDCLK')
    B.spur([p37, v37], 'SWDIO', SPUR_SWD)
    B.spur([p39, v39], 'SWDCLK', SPUR_SWD)
    io, ck = TP['SWDIO'], TP['SWDCLK']
    # Beide bleiben außerhalb des Zellumrisses (Abstand zur Zellmitte > 10,4 mm).
    B.spur([v37, (9.65, v37[1] + 0.35), (9.65, io[1] - 0.25), io], 'SWDIO',
           SPUR_SWD, pcbnew.B_Cu)
    B.spur([v39, (9.25, v39[1] + 0.75), (9.25, 10.3), (ck[0], 10.3), ck], 'SWDCLK',
           SPUR_SWD, pcbnew.B_Cu)
    B.via(io, 'SWDIO')
    B.via(ck, 'SWDCLK')

    # ---------------- Flächen
    rand = [(-b2, -l2), (b2, -l2), (b2, l2), (-b2, l2)]
    B.zone(pcbnew.B_Cu, 'VBAT', rand)
    # Antennenbereich: kein Kupfer (beide Lagen) über die ganze Breite rechts
    # vom Taster, 3,4 mm ab Modulende plus Rand
    ant_y = my - 9.0 + 3.4 + 0.3
    B.zone(None, None, [(-4.3, -l2 - 1), (b2 + 1, -l2 - 1), (b2 + 1, ant_y), (-4.3, ant_y)],
           regel=True)
    # Unten zusätzlich die ganze obere Kante frei halten (Tasterpads sind oben)
    z = pcbnew.ZONE(B.b)
    z.SetIsRuleArea(True)
    z.SetDoNotAllowCopperPour(True)
    z.SetDoNotAllowTracks(False)
    z.SetDoNotAllowVias(False)
    z.SetLayer(pcbnew.B_Cu)
    o = z.Outline()
    o.NewOutline()
    for x, y in [(-b2 - 1, -l2 - 1), (b2 + 1, -l2 - 1), (b2 + 1, ant_y), (-b2 - 1, ant_y)]:
        o.Append(mm(OX + x), mm(OY + y))
    B.b.Add(z)

    # Beschriftung (Silk, außerhalb der Pads)
    B.text('E73 v1', (1.5, 11.5), 0.8)
    # Platzhalter für die JLCPCB-Bestellnummer: liegt unter dem Modul und ist
    # nach dem Löten unsichtbar (bei der Bestellung "Specify a location" wählen)
    B.text('JLCJLCJLCJLC', (MODUL[0], MODUL[1] + 2.0), 0.8)
    return B.b


def drc(datei):
    b = pcbnew.LoadBoard(datei)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pcbnew.SaveBoard(datei, b)
    bericht = os.path.join(PCB_DIR, 'drc.txt')
    pcbnew.WriteDRCReport(b, bericht, pcbnew.EDA_UNITS_MILLIMETRES, True)
    return bericht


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
                    '--excellon-separate-th', '--generate-map', '--map-format', 'gerberx2',
                    '-o', gerb + '/', DATEI], check=True)
    z = os.path.join(aus, 'satzball-e73-gerber.zip')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(os.listdir(gerb)):
            zf.write(os.path.join(gerb, f), f)
    return z


# ---------------------------------------------------------------- Vorschau
def vorschau(datei=DATEI):
    """Zeichnet Ober- und Unterseite mit Beschriftung (matplotlib)."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon, Circle

    b = pcbnew.LoadBoard(datei)

    def polys(ps):
        out = []
        for i in range(ps.OutlineCount()):
            o = ps.Outline(i)
            out.append([(pcbnew.ToMM(o.CPoint(j).x) - OX, -(pcbnew.ToMM(o.CPoint(j).y) - OY))
                        for j in range(o.PointCount())])
            for h in range(ps.HoleCount(i)):
                hh = ps.Hole(i, h)
                out.append(('loch', [(pcbnew.ToMM(hh.CPoint(j).x) - OX,
                                      -(pcbnew.ToMM(hh.CPoint(j).y) - OY))
                                     for j in range(hh.PointCount())]))
        return out

    def kontur(ax):
        ps = pcbnew.SHAPE_POLY_SET()
        b.GetBoardPolygonOutlines(ps)
        for p in polys(ps):
            if isinstance(p, tuple):
                continue
            ax.add_patch(Polygon(p, closed=True, fc='#1f5f3a', ec='k', lw=1.2, zorder=0))

    beschr = {
        'U1': 'E73-2G4M08S1C', 'SW1': 'Taste OBEN', 'SW2': 'Taste UNTEN', 'D1': 'LED',
        'R1': '1k', 'C1': '100µ', 'TP_SWDIO': 'IO', 'TP_SWDCLK': 'CK', 'TP_VBAT': '+',
        'J1': '−', 'J2': 'Zelle +',
    }
    fig, axs = plt.subplots(1, 2, figsize=(11, 6.6))
    for ax, seite in zip(axs, ('oben', 'unten')):
        kontur(ax)
        lage = pcbnew.F_Cu if seite == 'oben' else pcbnew.B_Cu
        farbe = '#d9a441' if seite == 'oben' else '#c98a3a'
        andere = '#2e7d4f'
        for z in b.Zones():
            if z.GetIsRuleArea():
                continue
            for l in (pcbnew.F_Cu, pcbnew.B_Cu):
                if not z.IsOnLayer(l):
                    continue
                for p in polys(z.GetFilledPolysList(l)):
                    if isinstance(p, tuple):
                        ax.add_patch(Polygon(p[1], closed=True, fc='#1f5f3a', lw=0, zorder=1))
                    else:
                        ax.add_patch(Polygon(p, closed=True, lw=0, zorder=1 if l == lage else 0.5,
                                             fc='#3f8f5f' if l == lage else andere,
                                             alpha=1 if l == lage else 0.4))
        for t in b.GetTracks():
            if t.GetClass() == 'PCB_VIA':
                c = t.GetPosition()
                ax.add_patch(Circle((pcbnew.ToMM(c.x) - OX, -(pcbnew.ToMM(c.y) - OY)),
                                    pcbnew.ToMM(t.GetWidth()) / 2, fc='#b0b0b0', ec='k',
                                    lw=0.3, zorder=4))
                continue
            if t.GetLayer() != lage:
                continue
            a, e = t.GetStart(), t.GetEnd()
            ax.plot([pcbnew.ToMM(a.x) - OX, pcbnew.ToMM(e.x) - OX],
                    [-(pcbnew.ToMM(a.y) - OY), -(pcbnew.ToMM(e.y) - OY)],
                    color='#b8742a', lw=pcbnew.ToMM(t.GetWidth()) * 13, solid_capstyle='round',
                    zorder=3)
        for fp in b.GetFootprints():
            for pad in fp.Pads():
                if not pad.IsOnLayer(lage):
                    continue
                for p in polys(pad.GetEffectivePolygon()):
                    if not isinstance(p, tuple):
                        ax.add_patch(Polygon(p, closed=True, fc=farbe, ec='#7a5a20', lw=0.3,
                                             zorder=5))
            ref = fp.GetReference()
            if ref in beschr and (seite == 'oben') == (ref != 'J2'):
                c = fp.GetPosition()
                x, y = pcbnew.ToMM(c.x) - OX, -(pcbnew.ToMM(c.y) - OY)
                dy = {'U1': 2.0, 'SW1': 0, 'SW2': 0, 'D1': 0.0, 'R1': 0.0}.get(ref, 0)
                ax.text(x, y + dy, beschr[ref], ha='center', va='center', fontsize=7,
                        color='white', zorder=8,
                        bbox=dict(boxstyle='round,pad=0.15', fc='#00000088', ec='none'))
        if seite == 'oben':
            # Modul- und Tasterumrisse andeuten
            mx, my = MODUL
            ax.add_patch(Polygon([(mx - 6.5, -my + 9), (mx + 6.5, -my + 9), (mx + 6.5, -my - 9),
                                  (mx - 6.5, -my - 9)], closed=True, fill=False, ec='white',
                                 lw=0.8, ls='--', zorder=6))
            ax.add_patch(Polygon([(mx - 6.5, -my + 9), (mx + 6.5, -my + 9),
                                  (mx + 6.5, -my + 9 - 3.4), (mx - 6.5, -my + 9 - 3.4)],
                                 closed=True, fc='#ffffff22', ec='none', zorder=6))
            ax.text(mx, -my + 9 - 1.7, 'Antenne', ha='center', va='center', fontsize=7,
                    color='white', zorder=8)
            for s in (SW1, SW2):
                ax.add_patch(Polygon([(s[0] - 3, -s[1] - 3), (s[0] + 3, -s[1] - 3),
                                      (s[0] + 3, -s[1] + 3), (s[0] - 3, -s[1] + 3)],
                                     closed=True, fill=False, ec='white', lw=0.8, ls='--',
                                     zorder=6))
        else:
            ax.add_patch(Circle((ZELLE[0], -ZELLE[1]), 10.0, fill=False, ec='white', lw=0.8,
                                ls='--', zorder=6))
            ax.text(ZELLE[0], -ZELLE[1] - 7.5, 'Umriss CR2032', ha='center', fontsize=7,
                    color='white', zorder=8)
            ax.invert_xaxis()    # von unten gesehen: gespiegelt
        ax.set_aspect('equal')
        ax.set_xlim(-12.5, 12.5) if seite == 'oben' else ax.set_xlim(12.5, -12.5)
        ax.set_ylim(-13.5, 13.5)
        ax.set_title('Oberseite' if seite == 'oben' else 'Unterseite (von unten gesehen)',
                     fontsize=10)
        ax.set_xlabel('mm')
        ax.grid(alpha=0.2)
    fig.suptitle(f'Satzball E73 – Platine {PLATINE_B} × {PLATINE_L} × {DICKE} mm, 2 Lagen',
                 fontsize=11)
    fig.tight_layout()
    ziel = os.path.join(PCB_DIR, 'platine.png')
    fig.savefig(ziel, dpi=170)
    return ziel


if __name__ == '__main__':
    board = baue()
    pcbnew.SaveBoard(DATEI, board)
    bericht = drc(DATEI)
    print(open(bericht).read())
    print(vorschau())
    if '--fertigung' in sys.argv:
        print(fertigung())
