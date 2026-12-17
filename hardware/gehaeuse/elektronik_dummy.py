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
    (x0, y0), (x1, y1) = xy(8.55, 17.8), xy(29.55, 0.0)
    teile['XIAO'] = box(x0, x1, y0, y1, zo + 0.1, zo + 4.5)
    ex0, ex1, ey0, ey1, kz0, kz1 = p['klammer']
    (x0, y0), (x1, y1) = xy(ex0, ey1), xy(ex1, ey0)
    zt0, zt1 = zo + p['zelle_z0'], zo + p['zelle_z0'] + p['zelle_t']
    teile['Halter'] = box(x0, x1, y0, y1, zo + kz0, zo + kz1).cut(
        box(x0 - 1, x1 + 1, y0 - 1, y1 + 1, zt0, zt1))
    zx, zy = xy(p['zelle_ex'], p['zelle_ey'])
    rz = p['zelle_d'] / 2
    teile['Zelle'] = cq.Solid.makeCylinder(rz, p['zelle_t'], cq.Vector(zx, zy, zt0))
    # Weg der Zelle beim Herausschieben durch den Durchlass nach außen
    sy = p['schlitz_seite']
    ya, yb = sorted((zy, sy * (d['L'] / 2 + 3)))
    teile['Zellweg'] = box(zx - rz, zx + rz, ya, yb, zt0 + 0.05, zt1 - 0.05)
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
