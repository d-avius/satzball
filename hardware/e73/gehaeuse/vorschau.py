"""Rendert Vorschaubilder nach export/ (braucht cadquery, vtk und matplotlib).

Ohne Bildschirm:  xvfb-run -a python vorschau.py
"""
import os
import sys

import cadquery as cq
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import PathPatch  # noqa: E402
from matplotlib.path import Path  # noqa: E402
import vtk  # noqa: E402

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, 'SatzballGehaeuseE73'))
import cadquery_export as ce  # noqa: E402
import elektronik_dummy as ed  # noqa: E402
import parameter as P  # noqa: E402

FARBEN = {'Unterteil': '#3a3d44', 'Deckel': '#dcdcdc', 'Clip': '#e8742a',
          'Modul': '#9aa3ab', 'LED': '#e53935', 'C1': '#b0855a',
          'Taster1': '#212121', 'Taster2': '#212121', 'Platine': '#1f6f43',
          'R1': '#303030', 'Lasche': '#c9a646', 'Zellweg': '#c8c8ff', 'Zelle': '#c0c4c8'}


def _rgb(h):
    return matplotlib.colors.to_rgb(h)


def _actor(shape, farbe, dx=(0, 0, 0)):
    verts, tris = shape.tessellate(0.03, 0.15)
    pts = vtk.vtkPoints()
    for p in verts:
        pts.InsertNextPoint(p.x + dx[0], p.y + dx[1], p.z + dx[2])
    cells = vtk.vtkCellArray()
    for t in tris:
        cells.InsertNextCell(3, t)
    pd = vtk.vtkPolyData()
    pd.SetPoints(pts)
    pd.SetPolys(cells)
    nrm = vtk.vtkPolyDataNormals()
    nrm.SetInputData(pd)
    nrm.SetFeatureAngle(35)
    m = vtk.vtkPolyDataMapper()
    m.SetInputConnection(nrm.GetOutputPort())
    a = vtk.vtkActor()
    a.SetMapper(m)
    a.GetProperty().SetColor(*_rgb(farbe))
    a.GetProperty().SetSpecular(0.2)
    return a


def render(teile, datei, ansichten, versatz=None, groesse=(900, 700)):
    versatz = versatz or {}
    w = vtk.vtkRenderWindow()
    w.SetOffScreenRendering(1)
    w.SetSize(groesse[0] * len(ansichten), groesse[1])
    for i, (titel, pos, up) in enumerate(ansichten):
        r = vtk.vtkRenderer()
        r.SetViewport(i / len(ansichten), 0, (i + 1) / len(ansichten), 1)
        r.SetBackground(1, 1, 1)
        for name, s in teile.items():
            if s.Volume() > 1e-6:
                r.AddActor(_actor(s, FARBEN.get(name, '#888888'), versatz.get(name, (0, 0, 0))))
        cam = r.GetActiveCamera()
        cam.SetFocalPoint(0, 0, 8)
        cam.SetPosition(*pos)
        cam.SetViewUp(*up)
        r.ResetCamera()
        cam.Zoom(1.15)
        t = vtk.vtkTextActor()
        t.SetInput(titel)
        t.GetTextProperty().SetColor(0.2, 0.2, 0.2)
        t.GetTextProperty().SetFontSize(22)
        t.SetPosition(20, groesse[1] - 40)
        r.AddActor2D(t)
        w.AddRenderer(r)
    w.Render()
    f = vtk.vtkWindowToImageFilter()
    f.SetInput(w)
    png = vtk.vtkPNGWriter()
    png.SetFileName(datei)
    png.SetInputConnection(f.GetOutputPort())
    png.Write()


def _schnittflaechen(s, ebene, wert):
    if ebene == 'x':
        f = cq.Face.makePlane(200, 200, cq.Vector(wert, 0, 0), cq.Vector(1, 0, 0))
    else:
        f = cq.Face.makePlane(200, 200, cq.Vector(0, wert, 0), cq.Vector(0, 1, 0))
    return s.intersect(f).Faces()


def _pfad(face, ebene):
    verts, codes = [], []
    for wire in [face.outerWire()] + face.innerWires():
        pts = []
        for e in wire.Edges():
            n = 2 if e.geomType() == 'LINE' else 24
            seg = [e.positionAt(i / n) for i in range(n + 1)]
            if pts and (seg[-1] - pts[-1]).Length < (seg[0] - pts[-1]).Length:
                seg.reverse()
            if not pts and len(wire.Edges()) > 1:
                nxt = wire.Edges()[1]
                a, b = nxt.positionAt(0), nxt.positionAt(1)
                if min((seg[0] - a).Length, (seg[0] - b).Length) < \
                        min((seg[-1] - a).Length, (seg[-1] - b).Length):
                    seg.reverse()
            pts += seg[:-1]
        ps = [((p.y if ebene == 'x' else p.x), p.z) for p in pts]
        verts += ps + [ps[0]]
        codes += [Path.MOVETO] + [Path.LINETO] * (len(ps) - 1) + [Path.CLOSEPOLY]
    return Path(verts, codes)


def schnitte(teile, datei, liste):
    fig, axs = plt.subplots(1, len(liste), figsize=(7 * len(liste), 5.5), dpi=130)
    for ax, (titel, ebene, wert) in zip(axs, liste):
        for name, s in teile.items():
            for f in _schnittflaechen(s, ebene, wert):
                ax.add_patch(PathPatch(_pfad(f, ebene), facecolor=FARBEN.get(name, '#888'),
                                       edgecolor='k', lw=0.4, alpha=0.9))
        ax.set_aspect('equal')
        ax.autoscale_view()
        ax.set_title(titel)
        ax.set_xlabel('y [mm]' if ebene == 'x' else 'x [mm]')
        ax.set_ylabel('z [mm]')
        ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(datei)


def main():
    variante, p, ordner = P.aus_argv()
    d, k = ce.bauen(p)
    dm = ed.dummies(p, d)
    aus = os.path.join(HIER, ordner)
    os.makedirs(aus, exist_ok=True)
    render(k, os.path.join(aus, 'vorschau.png'), [
        ('Vorne (Tasten oben)', (60, -110, 120), (0, 1, 0.3)),
        ('Hinten: Clip', (-70, -60, -90), (0, 1, 0)),
        ('Seite', (130, 10, 10), (0, 0, 1)),
    ])
    teile = dict(k)
    teile.update({n: v for n, v in dm.items() if n != 'Zellweg'})
    render(teile, os.path.join(aus, 'explosion.png'), [
        ('Explosion mit Elektronik-Platzhaltern', (110, -120, 90), (0, 0, 1)),
    ], versatz={'Deckel': (0, 0, 14), 'Clip': (0, 0, -12)}, groesse=(1100, 900))
    innen = {n: v for n, v in teile.items() if n not in ('Deckel', 'Clip')}
    render(innen, os.path.join(aus, 'innen.png'), [
        ('Ohne Deckel: Platine mit Modul rechts, Taster links' if p.get('platine') else
         'Ohne Deckel: Modul rechts, Taster links, LED dazwischen', (0, -30, 160), (0, 1, 0)),
    ], groesse=(1000, 900))
    schnitte(teile, os.path.join(aus, 'schnitt.png'), [
        ('Längsschnitt durch die Taster (x = %.1f)' % p['taster_x'], 'x', p['taster_x']),
        ('Längsschnitt durch das Modul (x = %.1f)' % d['modul_x'], 'x', d['modul_x']),
        ('Querschnitt durch Taste OBEN (y = %.1f)' % p['taster1_y'], 'y', p['taster1_y']),
    ])


if __name__ == '__main__':
    main()
