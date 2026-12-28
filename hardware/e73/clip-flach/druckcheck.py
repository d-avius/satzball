"""Prueft die STL-Dateien Schicht fuer Schicht (0,2 mm): Was liegt nicht auf der Schicht darunter auf?
Aufruf: python3 druckcheck.py haube.stl bodenplatte.stl clip.stl (Dateien liegen in Drucklage, z=0 = Bett)"""
import sys
import numpy as np, trimesh
from shapely.ops import unary_union
from shapely.geometry import Polygon
H = 0.2
def schicht(m, z):
    s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if s is None: return Polygon()
    p, T = s.to_2D(to_2D=np.eye(4)) if hasattr(s, 'to_2D') else s.to_planar(to_2D=np.eye(4))
    return unary_union(p.polygons_full).buffer(0)
for f in sys.argv[1:]:
    m = trimesh.load(f); m.apply_translation([0, 0, -m.bounds[0][2]])
    n = int(round(m.extents[2] / H)); alt = schicht(m, H / 2)
    print(f"\n{f}: {m.extents.round(2)} mm, dicht {m.is_watertight}, Koerper {m.body_count}, erste Schicht {alt.area:.0f} mm2")
    for i in range(1, n):
        neu = schicht(m, (i + .5) * H)
        # 45 Grad = eine Schichthoehe seitlich; 0,3 mm Zugabe
        frei = neu.difference(alt.buffer(H + .02))
        teile = [g for g in getattr(frei, 'geoms', [frei]) if g.area > .05]
        for g in teile:
            tief = 0
            while not g.buffer(-.05 * (tief + 1)).is_empty: tief += 1
            print(f"  z {(i)*H:.1f}: {g.area:.2f} mm2 ueber 45 Grad, Breite ca. {.1*(tief+1):.1f} mm, bei {np.round(g.representative_point().coords[0],1)}, beruehrt Vorschicht: {g.distance(alt) < H+.03}")
        # duenne Stellen
        d = neu.difference(neu.buffer(-.38, join_style=2).buffer(.4, join_style=2))
        dd = [g for g in getattr(d, 'geoms', [d]) if g.area > .4]
        if dd: print(f"  z {i*H:.1f}: duenner als 0,76 mm:", [(round(g.area, 1), tuple(np.round(g.representative_point().coords[0], 1))) for g in dd][:6])
        alt = neu
