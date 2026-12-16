"""Rendert die Schritte des Batteriewechsels nach export/batteriewechsel.png.

    xvfb-run -a python batteriewechsel.py
"""
import os
import sys

import cadquery as cq
import vtk

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, 'SatzballGehaeuse'))
import cadquery_export as ce  # noqa: E402
import elektronik_dummy as ed  # noqa: E402
import parameter as P  # noqa: E402
import vorschau as V  # noqa: E402

V.FARBEN['Zelle'] = '#c0c4c8'


def main():
    p = P.STANDARD
    d, k = ce.bauen()
    dm = ed.dummies(p, d)
    zx, zy = P.platine_xy(p, d, p['pcb_b'] / 2, p['zelle_ey'])
    z_zelle = d['z_pcb_u'] - 1.2 - 4.5
    zelle = cq.Solid.makeCylinder(10, 3.2, cq.Vector(zx, zy, z_zelle))
    basis = {'Unterteil': k['Unterteil'], 'Platine': dm['Platine'], 'Halter': dm['Halter']}
    # Halter halbtransparent wäre schöner; hier nur als flacher Block, damit die Zelle sichtbar bleibt
    schritte = [
        ('1  Fernbedienung von hinten', {'Clip': (0, 0, 0)}, (0, 0, 0)),
        ('2  Clip nach unten herausziehen', {'Clip': (0, -30, -6)}, (0, 0, 0)),
        ('3  Zelle im Langloch nach unten schieben', None, (0, -9, 0)),
        ('4  Zelle herausnehmen, neue einsetzen, Clip einrasten', None, (0, -22, -14)),
    ]
    w = vtk.vtkRenderWindow()
    w.SetOffScreenRendering(1)
    gr = (700, 900)
    w.SetSize(gr[0] * len(schritte), gr[1])
    for i, (titel, vs, zv) in enumerate(schritte):
        r = vtk.vtkRenderer()
        r.SetViewport(i / len(schritte), 0, (i + 1) / len(schritte), 1)
        r.SetBackground(1, 1, 1)
        teile = dict(basis)
        if vs is not None:
            teile['Clip'] = k['Clip']
        vs = vs or {}
        for name, s in teile.items():
            if name == 'Halter':
                continue
            r.AddActor(V._actor(s, V.FARBEN.get(name, '#888'), vs.get(name, (0, 0, 0))))
        r.AddActor(V._actor(zelle, V.FARBEN['Zelle'], zv))
        cam = r.GetActiveCamera()
        cam.SetFocalPoint(0, -15, 5)
        cam.SetPosition(-60, -75, -110)
        cam.SetViewUp(0, 1, 0)
        r.ResetCamera(-20, 20, -70, 30, -15, 25)
        cam.Zoom(1.25)
        t = vtk.vtkTextActor()
        t.SetInput(titel)
        t.GetTextProperty().SetColor(0.15, 0.15, 0.15)
        t.GetTextProperty().SetFontSize(22)
        t.SetPosition(16, gr[1] - 40)
        r.AddActor2D(t)
        w.AddRenderer(r)
    w.Render()
    f = vtk.vtkWindowToImageFilter()
    f.SetInput(w)
    png = vtk.vtkPNGWriter()
    png.SetFileName(os.path.join(HIER, 'export', 'batteriewechsel.png'))
    png.SetInputConnection(f.GetOutputPort())
    png.Write()


if __name__ == '__main__':
    main()
