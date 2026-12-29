"""Variante E73 quer. Baut das Gehäuse mit CadQuery aus parameter.py und exportiert STEP/STL.

    pip install cadquery
    python cadquery_export.py            # schreibt nach ./export/
    python cadquery_export.py --pruefen  # zusätzlich Kollisionsprüfung
    python cadquery_export.py --cr2032   # frühere Auslegung mit CR2032, nach ./export-cr2032/

Die STL-Dateien unter export/druck/ sind schon druckfertig ausgerichtet.
"""

import math
import os
import sys

import cadquery as cq

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, 'SatzballGehaeuseE73Quer'))
import parameter  # noqa: E402


def _extr(plane, pts, a, b):
    """Polygon auf einer Ebene von a bis b entlang der Ebenennormalen."""
    wp = cq.Workplane(plane, origin=(0, 0, 0))
    return wp.workplane(offset=a).polyline(pts).close().extrude(b - a).val()


def _solid(op):
    typ = op[0]
    if typ == 'rrect':
        _, _, _, z0, z1, cx, cy, b, l, r = op
        sk = cq.Sketch().rect(b, l)
        if r > 0:
            sk = sk.vertices().fillet(min(r, b / 2 - 1e-3, l / 2 - 1e-3))
        return (cq.Workplane('XY').workplane(offset=z0).center(cx, cy)
                .placeSketch(sk).extrude(z1 - z0).val())
    if typ == 'poly_z':
        _, _, _, z0, z1, pts = op
        return _extr('XY', pts, z0, z1)
    if typ == 'poly_x':
        # YZ-Ebene: lokale x = Welt-y, lokale y = Welt-z, Normale = +x
        _, _, _, x0, x1, pts = op
        return _extr('YZ', pts, x0, x1)
    if typ == 'poly_y':
        # XZ-Ebene: lokale x = Welt-x, lokale y = Welt-z, Normale = -y
        _, _, _, y0, y1, pts = op
        return _extr('XZ', pts, -y1, -y0)
    if typ == 'cyl_z':
        _, _, _, z0, z1, x, y, dd = op
        return cq.Solid.makeCylinder(dd / 2, z1 - z0, cq.Vector(x, y, z0), cq.Vector(0, 0, 1))
    if typ == 'cyl_x':
        _, _, _, x0, x1, y, z, dd = op
        return cq.Solid.makeCylinder(dd / 2, x1 - x0, cq.Vector(x0, y, z), cq.Vector(1, 0, 0))
    if typ == 'cyl_y':
        _, _, _, y0, y1, x, z, dd = op
        return cq.Solid.makeCylinder(dd / 2, y1 - y0, cq.Vector(x, y0, z), cq.Vector(0, 1, 0))
    raise ValueError(typ)


def bauen(werte=None):
    d, ops = parameter.operationen(werte)
    k = {}
    for op in ops:
        if op[0] == 'verrunden':
            _, name, z, r = op
            s = k[name]
            flaechen = [f for f in s.Faces()
                        if f.geomType() == 'PLANE' and abs(f.Center().z - z) < 1e-4
                        and abs(abs(f.normalAt().z) - 1) < 1e-6]
            kanten = [e for f in flaechen for e in f.Edges()]
            k[name] = s.fillet(r, kanten)
            continue
        namen = op[1] if isinstance(op[1], tuple) else (op[1],)
        werkzeug = _solid(op)
        for name in namen:
            if op[2] == 'neu':
                k[name] = werkzeug
            elif op[2] == 'vereinigen':
                k[name] = k[name].fuse(werkzeug).clean()
            else:
                k[name] = k[name].cut(werkzeug).clean()
    return d, k


def main():
    _, werte, ordner = parameter.aus_argv()
    d, k = bauen(werte)
    aus = os.path.join(HIER, ordner)
    os.makedirs(os.path.join(aus, 'druck'), exist_ok=True)
    baugruppe = cq.Assembly()
    farben = {'Unterteil': (0.2, 0.2, 0.22), 'Deckel': (0.85, 0.85, 0.85), 'Clip': (0.9, 0.45, 0.1)}
    for name, s in k.items():
        baugruppe.add(s, name=name, color=cq.Color(*farben[name]))
    baugruppe.save(os.path.join(aus, 'satzball_fernbedienung.step'))
    # Druckausrichtung: Unterteil wie gebaut (Rückseite aufs Bett),
    # Deckel umgedreht (Oberseite aufs Bett), Clip auf der Seite liegend.
    druck = {
        'Unterteil': k['Unterteil'],
        'Deckel': k['Deckel'].rotate((0, 0, 0), (1, 0, 0), 180),
        'Clip': k['Clip'].rotate((0, 0, 0), (0, 1, 0), 90),
    }
    for name, s in druck.items():
        bb = s.BoundingBox()
        s = s.translate(cq.Vector(-bb.center.x, -bb.center.y, -bb.zmin))
        cq.exporters.export(s, os.path.join(aus, 'druck', f'{name.lower()}.stl'),
                            tolerance=0.02, angularTolerance=0.1)
    print('Außenmaße ohne Clip: %.1f x %.1f x %.1f mm' % (d['B'], d['L'], d['H']))
    cb = k['Clip'].BoundingBox()
    print('mit Clip: Tiefe %.1f mm' % (d['H'] - cb.zmin))
    for name, s in k.items():
        print('%-10s Volumen %.2f cm³, gültig: %s' % (name, s.Volume() / 1000, s.isValid()))
    if '--pruefen' in sys.argv:
        for a, b in (('Unterteil', 'Deckel'), ('Unterteil', 'Clip'), ('Deckel', 'Clip')):
            v = k[a].intersect(k[b]).Volume()
            print('Überschneidung %s/%s: %.3f mm³' % (a, b, v))
    return d, k


if __name__ == '__main__':
    main()
