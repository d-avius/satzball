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
    for ex, ey in p['loecher']:
        lx, ly = xy(ex, ey)
        pl = pl.cut(cq.Solid.makeCylinder(1.1, 5, cq.Vector(lx, ly, d['z_pcb_u'] - 1)))
    teile['Platine'] = pl
    for i in (1, 2):
        tx, ty = xy(p['taster%d_ex' % i], p['taster%d_ey' % i])
        k = box(tx - 3, tx + 3, ty - 3, ty + 3, zo, zo + 3.5)
        k = k.fuse(cq.Solid.makeCylinder(1.75, p['taster_h'] - 3.5, cq.Vector(tx, ty, zo + 3.5)))
        teile['Taster%d' % i] = k
    (x0, y0), (x1, y1) = xy(6.01, 30.49), xy(27.01, 12.69)
    teile['XIAO'] = box(x0, x1, y0, y1, zo + 0.1, zo + 4.5)
    (x0, y0), (x1, y1) = xy(1.57, 70.9), xy(26.37, 44.6)
    teile['Halter'] = box(x0, x1, y0, y1, zo, zo + 4.4).cut(
        box(x0 - 1, x1 + 1, y0 - 1, y1 + 1, zo + 0.2, zo + 3.4))
    zx, zy = xy(p['zelle_ex'], p['zelle_ey'])
    teile['Zelle'] = cq.Solid.makeCylinder(10, 3.2, cq.Vector(zx, zy, zo + 0.2))
    # Weg der Zelle beim Herausschieben durch den Schlitz nach außen
    teile['Zellweg'] = box(zx - 10, zx + 10, -d['L'] / 2 - 3, zy, zo + 0.25, zo + 3.35)
    return teile


if __name__ == '__main__':
    d, k = ce.bauen()
    p = P.STANDARD
    t = dummies(p, d)
    for tn, ts in t.items():
        for kn in (('Unterteil',) if tn == 'Zellweg' else ('Unterteil', 'Deckel')):
            # Zellweg nur gegen das Unterteil: der Deckel ist beim Wechsel ab
            v = ts.intersect(k[kn]).Volume()
            print('%-8s / %-9s Überschneidung %.3f mm³' % (tn, kn, v))
