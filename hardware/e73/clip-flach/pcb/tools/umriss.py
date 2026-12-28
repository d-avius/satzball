"""Platinenumriss der flachen Clip-Version (Gehäusekoordinaten: y nach oben, mm)."""
import json
import os

from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

HIER = os.path.dirname(os.path.abspath(__file__))
UHR = Polygon(json.load(open(os.path.join(HIER, '..', '..', 'uhr-umriss.json')))).buffer(0.75, quad_segs=32)
ZELLE = (7.3, 0.0)
# Öffnung der Haube: rechts und oben muss die Platine hindurchpassen, links liegt sie hinter dem Rand
OX, OY, OSUM = 16.3, 18.4, 29.4


def platine():
    p = unary_union([box(-17.45, -14.75, 17.45, 14.75), box(-3.2, 14, 3.2, 18.3)])
    p = p.difference(Point(ZELLE).buffer(10.3, quad_segs=40)).intersection(UHR.buffer(-1.75))
    r = OX - 0.1
    k = OSUM - 0.25
    p = p.intersection(Polygon([(-20, -20), (k - 20, -20), (r, r - k), (r, k - r), (k - 20, 20), (-20, 20)]))
    p = p.difference(box(13.2, -9.2, 20, 9.2))      # Spitzen neben der Zelle weg
    p = max(p.geoms, key=lambda q: q.area) if hasattr(p, 'geoms') else p
    p = p.buffer(-0.7, quad_segs=8).buffer(1.3, quad_segs=8).buffer(-0.6, quad_segs=8)
    return Polygon(p.exterior).simplify(0.01)


if __name__ == '__main__':
    p = platine()
    print([round(v, 2) for v in p.bounds], round(p.area), 'mm2', len(p.exterior.coords), 'Punkte')
