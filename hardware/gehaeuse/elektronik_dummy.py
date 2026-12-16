"""Grobe Platzhalter der Elektronik (nach MASSE.md) zur Kollisionsprüfung.

    python elektronik_dummy.py
"""
import cadquery as cq

import cadquery_export as ce
import parameter as P


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def dummies(p, d):
    def xy(ex, ey):
        return P.platine_xy(p, d, ex, ey)
    zo = d['z_pcb_o']
    teile = {}
    (x0, y0), (x1, y1) = xy(0, p['pcb_l']), xy(p['pcb_b'], 0)
    teile['Platine'] = box(x0, x1, y0, y1, d['z_pcb_u'], zo)
    for i in (1, 2):
        tx, ty = xy(p['taster%d_ex' % i], p['taster%d_ey' % i])
        k = box(tx - 6, tx + 6, ty - 6, ty + 6, zo, zo + 3.6)
        k = k.fuse(cq.Solid.makeCylinder(1.75, p['taster_h'] - 3.6, cq.Vector(tx, ty, zo + 3.6)))
        teile['Taster%d' % i] = k
    (x0, y0), (x1, y1) = xy(5.07, 37.17), xy(22.87, 16.17)
    teile['XIAO'] = box(x0, x1, y0, y1, zo + 2.5, zo + 6.5)
    ux, uy = xy(p['usb_ex'], p['pcb_l'] + 0.3)
    teile['USB-C'] = box(ux - 4.45, ux + 4.45, uy, uy + 7.5, zo + 5.1 - 1.6, zo + 5.1 + 1.6)
    cx, cy = xy(p['pcb_b'] / 2, p['pcb_l'] / 2)
    teile['Akku'] = box(cx - 12.5, cx + 12.5, cy - 17.5, cy + 17.5, p['boden'], p['boden'] + 5)
    return teile


if __name__ == '__main__':
    d, k = ce.bauen()
    p = P.STANDARD
    t = dummies(p, d)
    for tn, ts in t.items():
        for kn in ('Unterteil', 'Deckel'):
            v = ts.intersect(k[kn]).Volume()
            print('%-8s / %-9s Überschneidung %.3f mm³' % (tn, kn, v))
