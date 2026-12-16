"""Grobe Platzhalter der Elektronik (nach MASSE.md, Knopfzellen-Version) zur Kollisionsprüfung.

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
    pl = box(x0, x1, y0, y1, d['z_pcb_u'], zo)
    for ex in (p['loch_ex'], p['pcb_b'] - p['loch_ex']):
        for ey in (p['loch_ey1'], p['loch_ey2']):
            lx, ly = xy(ex, ey)
            pl = pl.cut(cq.Solid.makeCylinder(1.1, 5, cq.Vector(lx, ly, d['z_pcb_u'] - 1)))
    teile['Platine'] = pl
    for i in (1, 2):
        tx, ty = xy(p['taster%d_ex' % i], p['taster%d_ey' % i])
        k = box(tx - 6, tx + 6, ty - 6, ty + 6, zo, zo + 3.6)
        k = k.fuse(cq.Solid.makeCylinder(1.75, p['taster_h'] - 3.6, cq.Vector(tx, ty, zo + 3.6)))
        teile['Taster%d' % i] = k
    (x0, y0), (x1, y1) = xy(0.93, 33.03), xy(21.93, 15.23)
    teile['XIAO'] = box(x0, x1, y0, y1, zo + 2.5, zo + 6.7)
    ux, uy = xy(p['pcb_b'] + 0.3, p['usb_ey'])
    teile['USB-C'] = box(ux - 7.5, ux, uy - 4.45, uy + 4.45, zo + 5.1 - 1.6, zo + 5.1 + 1.6)
    zu = d['z_pcb_u']
    (x0, y0), (x1, y1) = xy(-0.3, 40.7), xy(p['pcb_b'] + 0.3, 11.8)
    teile['Halter'] = box(x0, x1, y0, y1, zu - 1.2 - 6.0, zu - 1.2)
    # Weg der Zelle beim Herausschieben bis zur unteren Innenwand
    zx, zy = xy(p['pcb_b'] / 2, p['zelle_ey'])
    y_end = -d['cav_l'] / 2 + 0.01
    teile['Zellweg'] = box(zx - 10, zx + 10, y_end, zy, zu - 1.2 - 4.5, zu - 1.2 - 1.3)
    return teile


if __name__ == '__main__':
    d, k = ce.bauen()
    p = P.STANDARD
    t = dummies(p, d)
    for tn, ts in t.items():
        for kn in ('Unterteil', 'Deckel'):
            v = ts.intersect(k[kn]).Volume()
            print('%-8s / %-9s Überschneidung %.3f mm³' % (tn, kn, v))
