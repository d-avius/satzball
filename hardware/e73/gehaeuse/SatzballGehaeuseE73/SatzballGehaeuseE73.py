"""Fusion-Skript: baut das Gehäuse der Satzball-Fernbedienung, Variante E73.

Installation: In Fusion  Dienstprogramme > Add-Ins > Skripte und Add-Ins,
beim Reiter "Skripte" auf "+" klicken und diesen Ordner (SatzballGehaeuseE73)
auswählen. Dann "Ausführen".

Das Skript legt ein neues Konstruktionsdokument an mit den Körpern
Unterteil, Deckel und Clip und schreibt alle Maße als Benutzerparameter
(Präfix "sbe_", damit sie sich nicht mit der XIAO-Variante mischen) hinein.

Maße ändern: Im erzeugten Dokument  Ändern > Parameter ändern  die
sbe_-Werte anpassen, dann das Skript bei geöffnetem Dokument erneut
ausführen. Es übernimmt die Werte des aktiven Dokuments und baut ein neues
Dokument damit. Alternativ die Standardwerte in parameter.py ändern.

Welche Variante gebaut wird, steht in VARIANTE weiter unten ('platine' oder
'draht').

Die Geometrie selbst steht in parameter.py und wird identisch auch von
cadquery_export.py gebaut (zum Prüfen und für STL/STEP ohne Fusion).
"""

import importlib
import os
import sys
import traceback

import adsk.core
import adsk.fusion

HIER = os.path.dirname(os.path.realpath(__file__))
if HIER not in sys.path:
    sys.path.insert(0, HIER)
import parameter  # noqa: E402

PRAEFIX = 'sbe_'
# 'platine' = Variante mit Platine (../../pcb), 'draht' = frei verdrahtet
VARIANTE = 'platine'
CM = 0.1  # Fusion rechnet intern in cm


def _p3(x, y, z):
    return adsk.core.Point3D.create(x * CM, y * CM, z * CM)


class Bauer:
    def __init__(self, design):
        self.design = design
        self.root = design.rootComponent
        self.koerper = {}
        self._ebenen = {}

    # ---------- Ebenen und Skizzen ----------
    def _basis(self, achse):
        r = self.root
        return {'z': r.xYConstructionPlane, 'y': r.xZConstructionPlane,
                'x': r.yZConstructionPlane}[achse]

    def _normalvorzeichen(self, achse):
        """+1, wenn die Ebenennormale in die positive Achsrichtung zeigt."""
        sk = self.root.sketches.add(self._basis(achse))
        v = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[achse]
        p = sk.modelToSketchSpace(adsk.core.Point3D.create(*v))
        sk.deleteMe()
        return 1 if p.z > 0 else -1

    def _skizze(self, achse, a, b):
        """Skizze auf einer Ebene senkrecht zur Achse; liefert (Skizze, Länge).

        Die Ebene liegt so, dass eine positive Extrusion um (b - a) genau den
        Bereich a..b der Achse füllt.
        """
        s = self._ns.setdefault(achse, self._normalvorzeichen(achse))
        start = a if s > 0 else b
        versatz = round(s * start, 6)
        schluessel = (achse, versatz)
        if versatz == 0:
            ebene = self._basis(achse)
        elif schluessel in self._ebenen:
            ebene = self._ebenen[schluessel]
        else:
            ebenen = self.root.constructionPlanes
            ei = ebenen.createInput()
            ei.setByOffset(self._basis(achse), adsk.core.ValueInput.createByReal(versatz * CM))
            ebene = ebenen.add(ei)
            ebene.isLightBulbOn = False
            self._ebenen[schluessel] = ebene
        sk = self.root.sketches.add(ebene)
        sk.isLightBulbOn = False
        return sk, b - a

    _ns = {}

    @staticmethod
    def _sp(sk, x, y, z):
        return sk.modelToSketchSpace(_p3(x, y, z))

    def _polygon(self, sk, punkte3d):
        sk.isComputeDeferred = True
        lines = sk.sketchCurves.sketchLines
        pts = [self._sp(sk, *p) for p in punkte3d]
        erste = lines.addByTwoPoints(pts[0], pts[1])
        letzte = erste
        for p in pts[2:]:
            letzte = lines.addByTwoPoints(letzte.endSketchPoint, p)
        lines.addByTwoPoints(letzte.endSketchPoint, erste.startSketchPoint)
        sk.isComputeDeferred = False

    def _rrect(self, sk, z, cx, cy, b, l, r):
        r = max(0.0, min(r, b / 2 - 1e-3, l / 2 - 1e-3))
        if r <= 1e-6:
            self._polygon(sk, [(cx - b / 2, cy - l / 2, z), (cx + b / 2, cy - l / 2, z),
                               (cx + b / 2, cy + l / 2, z), (cx - b / 2, cy + l / 2, z)])
            return
        sk.isComputeDeferred = True
        arcs = sk.sketchCurves.sketchArcs
        lines = sk.sketchCurves.sketchLines
        k = 0.7071067811865476
        ecken = [(cx + b / 2 - r, cy - l / 2 + r, (0, -1), (k, -k), (1, 0)),
                 (cx + b / 2 - r, cy + l / 2 - r, (1, 0), (k, k), (0, 1)),
                 (cx - b / 2 + r, cy + l / 2 - r, (0, 1), (-k, k), (-1, 0)),
                 (cx - b / 2 + r, cy - l / 2 + r, (-1, 0), (-k, -k), (0, -1))]
        boegen = []
        for ex, ey, s0, sm, s1 in ecken:
            a0 = self._sp(sk, ex + r * s0[0], ey + r * s0[1], z)
            am = self._sp(sk, ex + r * sm[0], ey + r * sm[1], z)
            a1 = self._sp(sk, ex + r * s1[0], ey + r * s1[1], z)
            boegen.append((arcs.addByThreePoints(a0, am, a1), a0, a1))

        def naechster(bogen, punkt):
            s, e = bogen.startSketchPoint, bogen.endSketchPoint
            return s if s.geometry.distanceTo(punkt) < e.geometry.distanceTo(punkt) else e

        for i in range(4):
            b1, _, ende = boegen[i]
            b2, anfang, _ = boegen[(i + 1) % 4]
            lines.addByTwoPoints(naechster(b1, ende), naechster(b2, anfang))
        sk.isComputeDeferred = False

    # ---------- Features ----------
    def _extrudieren(self, sk, laenge, namen, op):
        profile = adsk.core.ObjectCollection.create()
        if sk.profiles.count == 0:
            raise RuntimeError('Skizze ohne geschlossenes Profil (%s)' % (namen,))
        # Bei Kreisen/Polygonen gibt es genau ein Profil; sonst das größte nehmen.
        bestes = max((sk.profiles.item(i) for i in range(sk.profiles.count)),
                     key=lambda pr: pr.areaProperties().area)
        profile.add(bestes)
        feats = self.root.features.extrudeFeatures
        art = {'neu': adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
               'vereinigen': adsk.fusion.FeatureOperations.JoinFeatureOperation,
               'abziehen': adsk.fusion.FeatureOperations.CutFeatureOperation}[op]
        ei = feats.createInput(profile, art)
        ei.setDistanceExtent(False, adsk.core.ValueInput.createByReal(laenge * CM))
        if op != 'neu':
            ei.participantBodies = [self.koerper[n] for n in namen]
        f = feats.add(ei)
        if op == 'neu':
            k = f.bodies.item(0)
            k.name = namen[0]
            self.koerper[namen[0]] = k

    def _verrunden(self, name, z, r):
        k = self.koerper[name]
        kanten = adsk.core.ObjectCollection.create()
        for i in range(k.faces.count):
            f = k.faces.item(i)
            g = f.geometry
            if g.objectType != adsk.core.Plane.classType():
                continue
            if abs(abs(g.normal.z) - 1) > 1e-6 or abs(f.pointOnFace.z / CM - z) > 1e-3:
                continue
            for j in range(f.edges.count):
                kanten.add(f.edges.item(j))
        if kanten.count == 0:
            return
        fillets = self.root.features.filletFeatures
        fi = fillets.createInput()
        wert = adsk.core.ValueInput.createByReal(r * CM)
        try:
            fi.edgeSetInputs.addConstantRadiusEdgeSet(kanten, wert, True)
        except AttributeError:  # ältere Fusion-Versionen
            fi.addConstantRadiusEdgeSet(kanten, wert, True)
        fi.isRollingBallCorner = True
        fillets.add(fi)

    def ausfuehren(self, op):
        typ = op[0]
        if typ == 'verrunden':
            self._verrunden(op[1], op[2], op[3])
            return
        namen = op[1] if isinstance(op[1], tuple) else (op[1],)
        art = op[2]
        if typ == 'rrect':
            _, _, _, z0, z1, cx, cy, b, l, r = op
            sk, h = self._skizze('z', z0, z1)
            self._rrect(sk, z0, cx, cy, b, l, r)
        elif typ == 'poly_z':
            _, _, _, z0, z1, pts = op
            sk, h = self._skizze('z', z0, z1)
            self._polygon(sk, [(x, y, z0) for x, y in pts])
        elif typ == 'poly_x':
            _, _, _, x0, x1, pts = op
            sk, h = self._skizze('x', x0, x1)
            self._polygon(sk, [(x0, y, z) for y, z in pts])
        elif typ == 'poly_y':
            _, _, _, y0, y1, pts = op
            sk, h = self._skizze('y', y0, y1)
            self._polygon(sk, [(x, y0, z) for x, z in pts])
        elif typ in ('cyl_x', 'cyl_y', 'cyl_z'):
            achse = typ[-1]
            _, _, _, a, b, u, v, dm = op
            sk, h = self._skizze(achse, a, b)
            mitte = {'x': (a, u, v), 'y': (u, a, v), 'z': (u, v, a)}[achse]
            sk.sketchCurves.sketchCircles.addByCenterRadius(self._sp(sk, *mitte), dm / 2 * CM)
        else:
            raise ValueError(typ)
        self._extrudieren(sk, h, namen, art)


def _werte_aus_dokument(app):
    werte = {}
    design = adsk.fusion.Design.cast(app.activeProduct)
    if not design:
        return werte
    for k, v in parameter.VARIANTEN[VARIANTE].items():
        if not isinstance(v, (int, float)) or k == 'platine':
            continue
        up = design.userParameters.itemByName(PRAEFIX + k)
        if up:
            werte[k] = up.value / CM
    return werte


def _parameter_schreiben(design, werte):
    for k, v in werte.items():
        if not isinstance(v, (int, float)) or k == 'platine':
            continue  # Positionslisten und die Variante bleiben in parameter.py
        design.userParameters.add(PRAEFIX + k, adsk.core.ValueInput.createByString('%.4f mm' % v),
                                  'mm', 'Satzball-Gehäuse E73; nach Änderung Skript erneut ausführen')


def run(context):
    app = adsk.core.Application.get()
    ui = app.userInterface
    try:
        importlib.reload(parameter)
        werte = dict(parameter.VARIANTEN[VARIANTE])
        aus_dok = _werte_aus_dokument(app)
        werte.update(aus_dok)
        _, ops = parameter.operationen(werte)

        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        design = adsk.fusion.Design.cast(app.activeProduct)
        design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        design.fusionUnitsManager.distanceDisplayUnits = adsk.fusion.DistanceUnits.MillimeterDistanceUnits
        _parameter_schreiben(design, werte)

        bauer = Bauer(design)
        Bauer._ns = {}
        for op in ops:
            try:
                bauer.ausfuehren(op)
            except Exception:
                raise RuntimeError('Fehler bei Operation %s:\n%s' % (op[:3], traceback.format_exc()))
        app.activeViewport.fit()
        quelle = 'aus dem aktiven Dokument' if aus_dok else 'Standardwerte'
        ui.messageBox('Satzball-Gehäuse E73 erstellt (%s).\n\nKörper: %s\n'
                      'Maße ändern: Ändern > Parameter ändern (sbe_...), dann Skript erneut ausführen.'
                      % (quelle, ', '.join(bauer.koerper)))
    except Exception:
        ui.messageBox('Satzball-Gehäuse E73: Fehler\n\n' + traceback.format_exc())
