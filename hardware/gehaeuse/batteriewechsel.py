"""Rendert die Schritte des Batteriewechsels nach export/batteriewechsel.png.

    xvfb-run -a python batteriewechsel.py
"""
import os
import sys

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
    zelle = dm['Zelle']
    basis = {'Unterteil': k['Unterteil'], 'Deckel': k['Deckel'], 'Clip': k['Clip'],
             'Platine': dm['Platine']}
    schritte = [
        ('1  Daumen in die Mulde unten am Deckel', (0, 0, 0)),
        ('2  Zelle nach unten durch den Schlitz schieben', (0, -12, 0)),
        ('3  Zelle herausnehmen', (0, -26, 0)),
        ('4  Neue Zelle einschieben, bis sie einrastet', (0, -8, 0)),
    ]
    w = vtk.vtkRenderWindow()
    w.SetOffScreenRendering(1)
    gr = (700, 900)
    w.SetSize(gr[0] * len(schritte), gr[1])
    for i, (titel, zv) in enumerate(schritte):
        r = vtk.vtkRenderer()
        r.SetViewport(i / len(schritte), 0, (i + 1) / len(schritte), 1)
        r.SetBackground(1, 1, 1)
        for name, sh in basis.items():
            r.AddActor(V._actor(sh, V.FARBEN.get(name, '#888')))
        r.AddActor(V._actor(zelle, V.FARBEN['Zelle'], zv))
        cam = r.GetActiveCamera()
        cam.SetFocalPoint(0, -35, 5)
        cam.SetPosition(70, -110, 90)
        cam.SetViewUp(0, 0, 1)
        r.ResetCamera(-18, 18, -68, -5, -6, 14)
        cam.Zoom(1.1)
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
