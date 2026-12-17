"""Platzhalter der frei verdrahteten Elektronik (Variante E73) zur Kollisionsprüfung.

    PYTHONPATH=SatzballGehaeuseE73 python elektronik_dummy.py
"""
import cadquery as cq

import cadquery_export as ce
import parameter as P


def box(x0, x1, y0, y1, z0, z1):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def dummies(p, d):
    zr = d['z_traeger']
    t = {}
    # Zelle liegt auf der Minusfeder (0,2 Blech + Federweg) im Fach
    zx, zy = p['zelle_x'], d['zelle_y']
    rz = p['zelle_d'] / 2
    zz0 = d['z_tasche0'] + 0.35
    t['Zelle'] = cq.Solid.makeCylinder(rz, p['zelle_t'], cq.Vector(zx, zy, zz0))
    # Weg der Zelle beim Herausschieben nach unten
    t['Zellweg'] = box(zx - rz, zx + rz, -d['L'] / 2 - 3, zy, zz0 + 0.05, zz0 + p['zelle_t'] - 0.05)
    # Funkmodul
    mx, my = d['modul_x'], d['modul_y']
    t['Modul'] = box(mx - p['modul_b'] / 2, mx + p['modul_b'] / 2,
                     my - p['modul_l'] / 2, my + p['modul_l'] / 2, zr + 0.2, zr + p['modul_h'])
    # Taster (Körper 6x6x3,5, Stößel Ø3,5) mit umgebogenen Beinen
    for i, ty in ((1, p['taster1_y']), (2, p['taster2_y'])):
        tx = p['taster_x']
        k = box(tx - 3, tx + 3, ty - 3, ty + 3, zr, zr + 3.5)
        k = k.fuse(cq.Solid.makeCylinder(1.75, p['taster_h'] - 3.5, cq.Vector(tx, ty, zr + 3.5)))
        for sx in (-2.25, 2.25):
            for sy in (-1, 1):
                k = k.fuse(box(tx + sx - 0.35, tx + sx + 0.35, ty + sy * 3, ty + sy * 5,
                               zr, zr + 0.4))
        t['Taster%d' % i] = k
    # LED 1,8 mm
    ly = (p['taster1_y'] + p['taster2_y']) / 2
    t['LED'] = cq.Solid.makeCylinder(0.9, 3.0, cq.Vector(p['taster_x'], ly, zr + 0.2))
    # Kondensator 1206 unter dem Modul (an Pad 19/21)
    cx, cy = mx + 1.3, my - p['modul_l'] / 2 - 2.0
    t['C1'] = box(cx - 1.6, cx + 1.6, cy - 0.8, cy + 0.8, zr, zr + 1.7)
    return t


if __name__ == '__main__':
    d, k = ce.bauen()
    p = P.STANDARD
    t = dummies(p, d)
    for tn, ts in t.items():
        for kn in (('Unterteil',) if tn == 'Zellweg' else ('Unterteil', 'Deckel')):
            v = ts.intersect(k[kn]).Volume()
            print('%-8s / %-9s Überschneidung %.3f mm³' % (tn, kn, v))
