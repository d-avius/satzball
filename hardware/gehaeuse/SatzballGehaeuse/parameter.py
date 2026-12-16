"""Parameter und Geometrie des Satzball-Fernbedienungsgehäuses.

Diese Datei ist reines Python ohne Abhängigkeiten. Sie beschreibt das Gehäuse
als Liste einfacher Operationen (extrudierte Rechtecke, Polygone, Zylinder,
Verrundungen). Zwei Programme setzen diese Liste in Geometrie um:

* SatzballGehaeuse.py  – Skript für Autodesk Fusion
* ../cadquery_export.py – CadQuery, zum Prüfen und für STL/STEP ohne Fusion

So bauen beide garantiert dasselbe Gehäuse.

Alle Maße in mm. Koordinaten (getragenes Gerät von vorne gesehen):
  x nach rechts, y nach oben, z vom Körper weg (z = 0 ist die Rückseite
  des Unterteils, die Taster zeigen nach +z). Ursprung in der Mitte.

Platinen-Koordinaten aus der Elektronik (MASSE.md): Ursprung obere linke
Platinenecke, Bestückungsseite oben, x nach rechts, y nach unten.
Umrechnung: x = ex - pcb_b/2,  y = pcb_dy + pcb_l/2 - ey.
Die Taster liegen damit oben (nahe am Clip-Bügel), die USB-C-Buchse unten.
"""

import math

# ---------------------------------------------------------------------------
# Standardwerte. In Fusion lassen sich alle Werte als Benutzerparameter
# (Präfix "sb_") ändern; danach das Skript erneut ausführen.
# ---------------------------------------------------------------------------
STANDARD = {
    # Platine (Lochraster 11 x 15 Löcher)
    'pcb_b': 27.94,          # Breite (x)
    'pcb_l': 38.10,          # Länge (y)
    'pcb_t': 1.6,            # Dicke
    'pcb_spiel': 0.4,        # Luft rund um die Platine
    'kabel_spiel': 2.0,      # zusätzliche Luft oben für das Akkukabel

    # Höhen im Stapel
    'h_unten': 6.5,          # Akku (5 mit Polster) + 1,5 Lötstellen unter der Platine
    'h_oben': 8.6,           # Platinenoberseite bis Deckel-Innenseite
    'taster_h': 7.3,         # Stößel-Oberkante über Platine
    'taster_vorspann': 0.2,  # Luft zwischen Nase und Stößel (0 = liegt auf)

    # Taster-Mittelpunkte in Platinen-Koordinaten (ex, ey)
    'taster1_ex': 6.35, 'taster1_ey': 7.62,
    'taster2_ex': 21.59, 'taster2_ey': 7.62,

    # USB-C (Platinen-Koordinaten, Öffnung in der unteren Stirnwand)
    'usb_ex': 13.97,
    'usb_z': 5.1,            # Buchsenmitte über Platinenoberseite
    'usb_b': 12.0,           # Öffnung für die Steckerumspritzung
    'usb_h': 7.0,
    'usb_r': 2.0,

    # Wände
    'wand': 1.6,
    'boden': 2.5,            # inkl. Nut für den Clip
    'deckel': 1.4,
    'ecke_r': 3.0,           # Radius der senkrechten Außenkanten
    'kante_vorne_r': 1.5,    # Verrundung oben am Deckel
    'kante_hinten_r': 1.0,   # Verrundung hinten am Unterteil

    # Trennung Unterteil / Deckel mit Schnappverbindung
    'teilung_ueber_pcb': 1.0,  # Trennfuge über Platinenoberseite
    'falz_h': 2.5,           # Höhe des Falzes am Unterteil
    'falz_t': 1.0,           # Dicke des Falzes
    'passung': 0.15,         # Spiel Deckel/Unterteil
    'rast_r': 0.6,           # Rastwulst (Radius)
    'rast_ueberstand': 0.35, # so weit steht der Wulst vor
    'rast_l': 14.0,          # Länge des Wulstes

    # Platinenauflage (Rippen unter den freien Randstreifen)
    'rippe_b': 1.0,          # Unterseite der Randstreifen ist auf ganzer Länge frei
    # Niederhalter im Deckel auf den Randstreifen
    'halter_d': 2.0,
    'halter_ex': 1.25,       # Abstand von der linken/rechten Platinenkante
                             # (Oberseite der Randstreifen frei ab ey = 14,5)
    'halter_ey1': 20.0,
    'halter_ey2': 35.0,

    # Federzungen (Tasten) im Deckel
    'zunge_b': 11.0,
    'zunge_l': 16.0,
    'zunge_frei': 4.5,       # Tastermitte bis freies Zungenende (oben)
    'zunge_schlitz': 0.8,
    'zunge_t': 1.0,          # Dicke der Zunge (Deckel wird darunter ausgedünnt)
    'nase_d': 3.0,
    'steg_b': 1.6,           # Taststeg zwischen den Tasten
    'steg_h': 0.8,

    # Clip (separates Teil, wird von unten in die Schwalbenschwanz-Nut geschoben)
    'nut_b0': 8.0,           # Nutbreite an der Rückseite
    'nut_b1': 11.0,          # Nutbreite am Nutgrund
    'nut_t': 1.5,            # Nuttiefe
    'nut_anschlag': 3.0,     # Nut endet so weit vor der Oberkante
    'clip_passung': 0.15,
    'clip_b': 16.0,
    'clip_dicke': 2.0,       # Grundplatte und Zunge
    'clip_spalt_oben': 2.5,  # Spalt am Bügel
    'clip_spalt_spitze': 0.4,# Spalt an der Klemmstelle
    'clip_spitze_abstand': 2.0,  # Zungenende über Unterkante
    'clip_auslauf_l': 5.0,   # Einführschräge
    'clip_auslauf_h': 1.8,
    # Rastung gegen Herausrutschen: Wulst in der Nut (unten), Gegenwulst in
    # einer Rinne der Schiene; rastet erst auf den letzten Millimetern ein.
    'clip_rast_y': 3.0,      # Wulst in der Nut: Abstand von der Unterkante
    'clip_rast_d': 1.0,
    'clip_rast_l': 3.0,      # Breite (x)
    'clip_rast_tiefe': 0.4,  # so weit ragt der Wulst unter den Nutgrund
    'clip_rast_ueberdeckung': 0.2,
    'clip_rinne_t': 0.6,     # Rinne in der Schiene, in der der Wulst frei läuft
}

BOEGEN = 16  # Segmente pro Viertelbogen


def _rrect_pts(cx, cy, b, h, r, n=BOEGEN):
    """Punkte eines Rechtecks mit gerundeten Ecken (gegen den Uhrzeigersinn)."""
    r = max(0.0, min(r, b / 2 - 1e-3, h / 2 - 1e-3))
    pts = []
    ecken = [(cx + b / 2 - r, cy - h / 2 + r, -90),
             (cx + b / 2 - r, cy + h / 2 - r, 0),
             (cx - b / 2 + r, cy + h / 2 - r, 90),
             (cx - b / 2 + r, cy - h / 2 + r, 180)]
    for ex, ey, a0 in ecken:
        if r == 0:
            pts.append((ex, ey))
            continue
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((ex + r * math.cos(a), ey + r * math.sin(a)))
    return pts


def abgeleitet(p):
    """Abgeleitete Maße."""
    d = {}
    d['cav_b'] = p['pcb_b'] + 2 * p['pcb_spiel']
    d['cav_l'] = p['pcb_l'] + 2 * p['pcb_spiel'] + p['kabel_spiel']
    d['B'] = d['cav_b'] + 2 * p['wand']
    d['L'] = d['cav_l'] + 2 * p['wand']
    d['cav_r'] = max(0.5, p['ecke_r'] - p['wand'])
    d['pcb_dy'] = -p['kabel_spiel'] / 2       # Platine sitzt unten, Luft oben
    d['z_pcb_u'] = p['boden'] + p['h_unten']
    d['z_pcb_o'] = d['z_pcb_u'] + p['pcb_t']
    d['z_deckel_i'] = d['z_pcb_o'] + p['h_oben']
    d['H'] = d['z_deckel_i'] + p['deckel']
    d['z_teil'] = d['z_pcb_o'] + p['teilung_ueber_pcb']
    return d


def platine_xy(p, d, ex, ey):
    return ex - p['pcb_b'] / 2, d['pcb_dy'] + p['pcb_l'] / 2 - ey


def operationen(p=None):
    """Liefert (abgeleitete Maße, Liste der Operationen).

    Operationen (Tupel, erstes Element = Typ):
      ('rrect', koerper, op, z0, z1, cx, cy, b, l, r)  Rechteck in XY, extrudiert in z
      ('poly_z', koerper, op, z0, z1, [(x, y), ...])
      ('poly_x', koerper, op, x0, x1, [(y, z), ...])   Profil in YZ, extrudiert in x
      ('poly_y', koerper, op, y0, y1, [(x, z), ...])   Profil in XZ, extrudiert in y
      ('cyl_z', koerper, op, z0, z1, x, y, d)
      ('cyl_x', koerper, op, x0, x1, y, z, d)
      ('cyl_y', koerper, op, y0, y1, x, z, d)
      ('verrunden', koerper, z, r)  verrundet die Kanten der ebenen Fläche bei z
    koerper: Name oder Tupel von Namen; op: 'neu', 'vereinigen', 'abziehen'.
    """
    p = dict(STANDARD, **(p or {}))
    d = abgeleitet(p)
    B, L, H = d['B'], d['L'], d['H']
    zt = d['z_teil']
    ops = []
    U, D, C = 'Unterteil', 'Deckel', 'Clip'

    # ---------------- Unterteil ----------------
    ops.append(('rrect', U, 'neu', 0, zt, 0, 0, B, L, p['ecke_r']))
    ops.append(('verrunden', U, 0, p['kante_hinten_r']))
    falz_b = d['cav_b'] + 2 * p['falz_t']
    falz_l = d['cav_l'] + 2 * p['falz_t']
    ops.append(('rrect', U, 'vereinigen', zt - 0.01, zt + p['falz_h'], 0, 0,
                falz_b, falz_l, d['cav_r'] + p['falz_t']))
    ops.append(('rrect', U, 'abziehen', p['boden'], zt + p['falz_h'] + 1, 0, 0,
                d['cav_b'], d['cav_l'], d['cav_r']))
    # Rippen unter den Randstreifen links/rechts (ganze Länge)
    for sx in (-1, 1):
        bx = p['rippe_b'] + p['pcb_spiel']
        x = sx * (d['cav_b'] / 2 - bx / 2)
        ops.append(('rrect', U, 'vereinigen', p['boden'] - 0.01, d['z_pcb_u'],
                    x, 0, bx, d['cav_l'], 0))
    # Rastwulst am Falz (lange Seiten)
    zr = zt + p['falz_h'] / 2
    xr = falz_b / 2 - (p['rast_r'] - p['rast_ueberstand'])
    for s in (-1, 1):
        ops.append(('cyl_y', U, 'vereinigen', -p['rast_l'] / 2, p['rast_l'] / 2,
                    s * xr, zr, 2 * p['rast_r']))
    # Aufhebelkerbe an der oberen Stirnseite
    ops.append(('rrect', U, 'abziehen', zt - 0.8, zt + 0.01, 0,
                L / 2 - p['wand'] * 0.3, 6.0, p['wand'] * 0.6 + 0.02, 0))

    # Schwalbenschwanz-Nut für den Clip (von unten offen)
    nut_o = L / 2 - p['nut_anschlag']
    def nutb(z):
        return p['nut_b0'] + (p['nut_b1'] - p['nut_b0']) * z / p['nut_t']
    # Profil 1 mm unter z = 0 verlängert, damit der Schnitt sauber austritt
    nut = [(-nutb(-1) / 2, -1.0), (nutb(-1) / 2, -1.0),
           (p['nut_b1'] / 2, p['nut_t']), (-p['nut_b1'] / 2, p['nut_t'])]
    ops.append(('poly_y', U, 'abziehen', -L / 2 - 1, nut_o, nut))
    rd = p['clip_rast_d']
    y_rast = -L / 2 + p['clip_rast_y']
    z_wulst_u = p['nut_t'] - p['clip_rast_tiefe']
    ops.append(('cyl_x', U, 'vereinigen', -p['clip_rast_l'] / 2, p['clip_rast_l'] / 2,
                y_rast, z_wulst_u + rd / 2, rd))

    # ---------------- Deckel ----------------
    ops.append(('rrect', D, 'neu', zt, H, 0, 0, B, L, p['ecke_r']))
    ops.append(('verrunden', D, H, p['kante_vorne_r']))
    fb = falz_b + 2 * p['passung']
    fl = falz_l + 2 * p['passung']
    ops.append(('rrect', D, 'abziehen', zt - 1, zt + p['falz_h'] + p['passung'],
                0, 0, fb, fl, d['cav_r'] + p['falz_t'] + p['passung']))
    ops.append(('rrect', D, 'abziehen', zt - 1, d['z_deckel_i'], 0, 0,
                d['cav_b'], d['cav_l'], d['cav_r']))
    for s in (-1, 1):
        ops.append(('cyl_y', D, 'abziehen', -p['rast_l'] / 2 - 0.5, p['rast_l'] / 2 + 0.5,
                    s * xr, zr, 2 * (p['rast_r'] + p['passung'])))

    # Federzungen mit Nase über jedem Taster
    z_zunge_u = H - p['zunge_t']
    taster = [platine_xy(p, d, p['taster1_ex'], p['taster1_ey']),
              platine_xy(p, d, p['taster2_ex'], p['taster2_ey'])]
    for tx, ty in taster:
        zb, zl, s = p['zunge_b'], p['zunge_l'], p['zunge_schlitz']
        y_frei = ty + p['zunge_frei']
        y_gelenk = y_frei - zl
        # U-förmiger Schlitz, Gelenk unten
        x0, x1 = tx - zb / 2, tx + zb / 2
        u = [(x0 - s, y_gelenk), (x0, y_gelenk), (x0, y_frei), (x1, y_frei),
             (x1, y_gelenk), (x1 + s, y_gelenk), (x1 + s, y_frei + s), (x0 - s, y_frei + s)]
        ops.append(('poly_z', D, 'abziehen', d['z_deckel_i'] - 1, H + 1, u))
        ops.append(('rrect', D, 'abziehen', d['z_deckel_i'] - 0.5, z_zunge_u,
                    tx, (y_frei + y_gelenk) / 2, zb + 2 * s, zl, 0))
        z_nase = d['z_pcb_o'] + p['taster_h'] + p['taster_vorspann']
        if z_nase < z_zunge_u - 0.05:
            ops.append(('cyl_z', D, 'vereinigen', z_nase, z_zunge_u + 0.01, tx, ty, p['nase_d']))
    # Taststeg zwischen den Tasten
    ty_mittel = (taster[0][1] + taster[1][1]) / 2
    ops.append(('rrect', D, 'vereinigen', H - 0.01, H + p['steg_h'],
                (taster[0][0] + taster[1][0]) / 2, ty_mittel - 0.5, p['steg_b'], 12.0,
                p['steg_b'] / 2 - 0.01))
    # Niederhalter auf den Randstreifen
    for ex in (p['halter_ex'], p['pcb_b'] - p['halter_ex']):
        for ey in (p['halter_ey1'], p['halter_ey2']):
            hx, hy = platine_xy(p, d, ex, ey)
            ops.append(('cyl_z', D, 'vereinigen', d['z_pcb_o'], d['z_deckel_i'] + 0.01,
                        hx, hy, p['halter_d']))

    # USB-C-Öffnung in der unteren Stirnwand (durch Unterteil und Deckel)
    ux, _ = platine_xy(p, d, p['usb_ex'], 0)
    uz = d['z_pcb_o'] + p['usb_z']
    usb = _rrect_pts(ux, uz, p['usb_b'], p['usb_h'], p['usb_r'])
    ops.append(('poly_y', (U, D), 'abziehen', -L / 2 - 1, -d['cav_l'] / 2 + 0.5, usb))

    # ---------------- Clip ----------------
    t = p['clip_dicke']
    g0 = p['clip_spalt_oben']
    gs = p['clip_spalt_spitze']
    y0 = -L / 2 + 0.5
    y1 = L / 2 - 0.5
    R = t + g0 / 2
    uc = y1 - R
    vc = t + g0 / 2
    ut0 = y0 + p['clip_spitze_abstand']
    ut = ut0 + p['clip_auslauf_l']
    fh = p['clip_auslauf_h']
    prof = [(y0, 0.0)]
    for i in range(2 * BOEGEN + 1):            # äußerer Bogen
        a = math.radians(-90 + 180 * i / (2 * BOEGEN))
        prof.append((uc + R * math.cos(a), vc + R * math.sin(a)))
    prof += [(ut, t + gs + t), (ut0, t + gs + fh + t), (ut0, t + gs + fh), (ut, t + gs)]
    for i in range(2 * BOEGEN + 1):            # innerer Bogen, rückwärts
        a = math.radians(90 - 180 * i / (2 * BOEGEN))
        prof.append((uc + g0 / 2 * math.cos(a), vc + g0 / 2 * math.sin(a)))
    prof.append((y0, t))
    prof = [(y, -v) for y, v in prof]          # v zeigt vom Gehäuse weg -> z negativ
    ops.append(('poly_x', C, 'neu', -p['clip_b'] / 2, p['clip_b'] / 2, prof))
    # Schwalbenschwanz-Schiene
    cp = p['clip_passung']
    zs = p['nut_t'] - cp
    schiene = [(-nutb(-0.3) / 2 + cp, -0.3), (nutb(-0.3) / 2 - cp, -0.3),
               (nutb(zs) / 2 - cp, zs), (-nutb(zs) / 2 + cp, zs)]
    ops.append(('poly_y', C, 'vereinigen', y0, nut_o - cp, schiene))
    rinne_b = p['clip_rast_l'] + 1.0
    z_rinne = zs - p['clip_rinne_t']
    ops.append(('rrect', C, 'abziehen', z_rinne, zs + 1, 0, 0, rinne_b, L + 2, 0))
    z_gegen_o = z_wulst_u + p['clip_rast_ueberdeckung']
    ops.append(('cyl_x', C, 'vereinigen', -rinne_b / 2 - 0.01, rinne_b / 2 + 0.01,
                y_rast + rd + 0.1, z_gegen_o - rd / 2, rd))
    return d, ops
