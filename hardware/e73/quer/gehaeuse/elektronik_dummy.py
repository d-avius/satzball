"""Platzhalter der Elektronik (Variante E73 quer) zur Kollisionsprüfung.

    python elektronik_dummy.py
"""
import os
import sys

import cadquery as cq

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, 'SatzballGehaeuseE73Quer'))
import cadquery_export as ce  # noqa: E402
import parameter as P  # noqa: E402

# Bauteilmitten in Gehäusekoordinaten (= gen_pcb_quer.py mit y gespiegelt)
PCB_R1 = (4.6, 10.6)
PCB_C1 = (4.4, -10.6)


def box(x0, x1, y0, y1, z0, z1):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def dummies(p, d):
    zb, zp = d['z_boden'], d['z_pcb']
    t = {}
    t['Zelle'] = cq.Solid.makeCylinder(p['zelle_d'] / 2, p['zelle_t'],
                                       cq.Vector(d['zelle_x'], d['zelle_y'], zb + p['zelle_unten']))
    # Platine mit Ecken r 1,4 rechts und Passlöchern
    x0, x1, l2 = p['pcb_x0'], p['pcb_x1'], p['pcb_l'] / 2
    pcb = (cq.Workplane('XY').workplane(offset=zb).center((x0 + x1) / 2, 0)
           .rect(x1 - x0, 2 * l2).extrude(p['pcb_t'])
           .edges('|Z and >X').fillet(1.4))
    for sx, sy in p['pcb_stifte']:
        pcb = pcb.cut(cq.Workplane('XY').workplane(offset=zb - 1).center(sx, sy)
                      .circle(0.55).extrude(3))
    t['Platine'] = pcb.val()
    mx = d['modul_x']
    t['Modul'] = box(mx - 9, mx + 9, -6.5, 6.5, zp + 0.05, zp + p['modul_h'])
    for i, ty in ((1, p['taster1_y']), (2, p['taster2_y'])):
        tx = p['taster_x']
        k = box(tx - 2.55, tx + 2.55, ty - 2.55, ty + 2.55, zp, zp + 0.9)
        k = k.fuse(cq.Solid.makeCylinder(1.2, p['taster_h'] - 0.9, cq.Vector(tx, ty, zp + 0.9)))
        for sx in (-1, 1):
            for sy in (-1.85, 1.85):
                k = k.fuse(box(tx + sx * 2.55, tx + sx * 3.6, ty + sy - 0.35, ty + sy + 0.35,
                               zp, zp + 0.3))
        t['Taster%d' % i] = k
    lx, ly = p['led_xy']
    t['LED'] = box(lx - 1.0, lx + 1.0, ly - 0.65, ly + 0.65, zp, zp + 0.8)
    t['R1'] = box(PCB_R1[0] - 0.65, PCB_R1[0] + 0.65, PCB_R1[1] - 1.0, PCB_R1[1] + 1.0,
                  zp, zp + 0.5)
    t['C1'] = box(PCB_C1[0] - 0.8, PCB_C1[0] + 0.8, PCB_C1[1] - 1.6, PCB_C1[1] + 1.6,
                  zp, zp + 1.7)
    return t


if __name__ == '__main__':
    _, p, _ = P.aus_argv()
    d, k = ce.bauen(p)
    t = dummies(p, d)
    for tn, ts in t.items():
        for kn in ('Unterteil', 'Deckel'):
            v = ts.intersect(k[kn]).Volume()
            print('%-8s / %-9s Überschneidung %.3f mm³' % (tn, kn, v))
    # Abstände nach oben
    print('Luft Modul -> Zungenunterseite: %.2f mm' % (d['H'] - p['zunge_t'] - d['z_pcb']
                                                     - p['modul_h']))
