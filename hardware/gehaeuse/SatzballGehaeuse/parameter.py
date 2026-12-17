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
Umrechnung: x = ex - pcb_b/2,  y = pcb_l/2 - ey.
Taste OBEN liegt damit oben am Clip-Bügel, die Knopfzelle am unteren Ende.

Batteriewechsel: Deckel abnehmen (aufhebeln an den Kerben oben oder unten).
Die Knopfzelle steckt in einer flachen Klammer und wird parallel zur Platine
durch einen Durchlass in der unteren Stirnwand des Unterteils herausgeschoben.
Ein Steg am Deckel verschließt den Durchlass, solange der Deckel drauf ist.
"""

import math

# ---------------------------------------------------------------------------
# Standardwerte. In Fusion lassen sich alle Werte als Benutzerparameter
# (Präfix "sb_") ändern; danach das Skript erneut ausführen.
# ---------------------------------------------------------------------------
STANDARD = {
    # Platine (Lochraster 12 x 13 Löcher, CR2032 unter der Platine)
    'pcb_b': 30.48,          # Breite (x)
    'pcb_l': 33.02,          # Länge (y)
    'pcb_t': 1.6,            # Dicke
    'pcb_spiel': 0.4,        # Luft rund um die Platine

    # Höhen im Stapel
    'h_unten': 4.8,          # Batterieklammer 4,4 unter der Platine + Luft
    'h_oben': 5.2,           # Platinenoberseite bis Deckel-Innenseite (XIAO 4,5, Klammer 4,4)
    'taster_h': 4.3,         # Stößel-Oberkante über Platine (6x6-Taster)
    'taster_vorspann': 0.2,  # Luft zwischen Nase und Stößel (0 = liegt auf)

    # Taster-Mittelpunkte in Platinen-Koordinaten (ex, ey)
    'taster1_ex': 5.08, 'taster1_ey': 3.81,     # OBEN
    'taster2_ex': 5.08, 'taster2_ey': 29.21,    # UNTEN

    # USB-C rechts: nur zum Flashen bei geöffnetem Gehäuse, daher standardmäßig
    # keine Öffnung. usb_b > 0 schneidet eine Öffnung in die rechte Seitenwand.
    'usb_ey': 8.89,
    'usb_z': 2.6,            # Buchsenmitte über Platinenoberseite
    'usb_b': 0.0,            # 0 = keine Öffnung; 12 passt für die Steckerumspritzung
    'usb_h': 7.0,
    'usb_r': 2.0,

    # Knopfzelle (CR2032 in Klammer MPD BHX1-2032-PC auf der Platinenunterseite)
    'zelle_ex': 16.51, 'zelle_ey': 13.97,
    'zelle_d': 20.0,
    'zelle_z0': -5.0,        # Unterkante der Zelle relativ zur Platinenoberseite
    'zelle_t': 3.2,
    'klammer': (4.96, 28.06, 0.82, 27.12, -6.0, -1.6),  # ex0, ex1, ey0, ey1, z0, z1
    # Durchlass in der Stirnwand, durch den die Zelle bei abgenommenem Deckel
    # herausgeschoben wird (dient auch als Griff zum Anheben der Platine).
    'schlitz_seite': 1,      # +1 = obere Stirnseite (y = 0 der Platine), -1 = untere
    'schlitz_ex0': 6.0, 'schlitz_ex1': 27.0,   # Durchlass in der unteren Stirnwand

    # Wände
    'wand': 1.6,
    'boden': 2.3,            # inkl. Nut für den Clip
    'deckel': 1.4,
    'ecke_r': 3.0,           # Radius der senkrechten Außenkanten
    'kante_vorne_r': 1.2,    # Verrundung oben am Deckel
    'kante_hinten_r': 0.8,   # Verrundung hinten am Unterteil

    # Trennung Unterteil / Deckel mit Schnappverbindung
    'teilung_ueber_pcb': 1.0,  # Trennfuge über Platinenoberseite
    'falz_h': 2.2,           # Höhe des Falzes am Unterteil
    'falz_t': 1.0,           # Dicke des Falzes
    'passung': 0.15,         # Spiel Deckel/Unterteil
    'rast_r': 0.6,           # Rastwulst (Radius)
    'rast_ueberstand': 0.35, # so weit steht der Wulst vor
    'rast_l': 20.0,          # Länge des Wulstes

    # Platinenhalter: Leisten an den Längskanten, Stützen mit Zapfen in den M2-Löchern
    'leiste_ex': 0.5,        # Leisten reichen bis ex = 0,5 bzw. pcb_b - 0,5 (neben den Brücken)
    'loecher': (),           # keine Schraublöcher
    'stuetze_d': 4.0,
    'zapfen_d': 1.8,         # in den M2-Löchern (Ø 2,2)
    'zapfen_h': 1.2,
    # Niederhalter im Deckel auf freien Randflächen (ex, ey)
    'halter': ((0.7, 1.0), (0.7, 12.0), (0.7, 21.0), (0.7, 32.3), (29.8, 22.0), (29.8, 28.0)),
    'halter_d': 1.2,

    # Federzungen (Tasten) im Deckel. zunge_achse 'x': Zunge läuft quer,
    # Gelenk rechts, freies Ende links über den Tastern (Taster am linken Rand).
    # zunge_achse 'y': Gelenk zur Mitte, freies Ende nach oben/unten.
    'zunge_achse': 'x',
    'zunge_b': 0.0,          # Breite quer zur Zungenrichtung; 0 = ganze Deckelhälfte
    'zunge_spalt_mitte': 1.0,  # nur Achse 'x' mit zunge_b = 0: halber Abstand der Zungen
    'zunge_l': 26.0,         # Länge vom freien Ende bis zum Gelenk
    'zunge_rand': 1.9,       # Abstand freies Ende (bzw. Schlitz) zur Innenwand
    'zunge_frei': 5.0,       # nur Achse 'y': Tastermitte bis freies Zungenende
    'zunge_schlitz': 0.8,
    'zunge_t': 0.9,          # Dicke der Zunge (Deckel wird darunter ausgedünnt)
    'nase_d': 3.0,
    'steg_l': 14.0,          # Taststeg quer zwischen den Tasten
    'steg_b': 1.6,
    'steg_h': 0.8,

    # Nut und Clip (Schwalbenschwanz, von unten eingeschoben)
    'nut_b0': 22.0,          # Nutbreite an der Rückseite
    'nut_b1': 24.0,          # Nutbreite am Nutgrund
    'nut_t': 1.4,            # Nuttiefe
    'nut_anschlag': 2.5,     # Nut endet so weit vor der Oberkante
    'clip_passung': 0.15,
    'clip_dicke': 1.8,
    'clip_wurzel_l': 8.0,    # Länge des Sockels oben auf der Grundplatte
    'clip_spalt_oben': 1.8,  # Spalt am Bügel
    'clip_spalt_spitze': 0.4,# Spalt zwischen Zunge und Gehäuserückseite
    'clip_griff': 1.5,       # Grundplatte steht unten so weit über (zum Herausziehen)
    'clip_spitze_abstand': 2.0,  # Zungenende über Unterkante der Grundplatte
    'clip_auslauf_l': 5.0,   # Einführschräge
    'clip_auslauf_h': 1.6,
    # Rastung: Wulst im Nutgrund unter der unteren Stirnwand, Gegenwulst am
    # unteren Ende der Grundplatte in einer Rinne; rastet erst auf den letzten
    # Millimetern ein.
    'clip_rast_y': 1.1,      # Wulst: Abstand über der Unterkante des Gehäuses
    'clip_rast_d': 1.0,
    'clip_rast_l': 3.0,      # Breite (x)
    'clip_rast_tiefe': 0.4,  # so weit ragt der Wulst unter den Nutgrund
    'clip_rast_ueberdeckung': 0.2,
    'clip_rinne_t': 0.5,     # Rinne in der Grundplatte, in der der Wulst frei läuft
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
    d['cav_l'] = p['pcb_l'] + 2 * p['pcb_spiel']
    d['B'] = d['cav_b'] + 2 * p['wand']
    d['L'] = d['cav_l'] + 2 * p['wand']
    d['cav_r'] = max(0.5, p['ecke_r'] - p['wand'])
    d['z_pcb_u'] = p['boden'] + p['h_unten']
    d['z_pcb_o'] = d['z_pcb_u'] + p['pcb_t']
    d['z_deckel_i'] = d['z_pcb_o'] + p['h_oben']
    d['H'] = d['z_deckel_i'] + p['deckel']
    d['z_teil'] = d['z_pcb_o'] + p['teilung_ueber_pcb']
    return d


def platine_xy(p, d, ex, ey):
    return ex - p['pcb_b'] / 2, p['pcb_l'] / 2 - ey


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

    def pxy(ex, ey):
        return platine_xy(p, d, ex, ey)

    # ---------------- Unterteil ----------------
    ops.append(('rrect', U, 'neu', 0, zt, 0, 0, B, L, p['ecke_r']))
    ops.append(('verrunden', U, 0, p['kante_hinten_r']))
    falz_b = d['cav_b'] + 2 * p['falz_t']
    falz_l = d['cav_l'] + 2 * p['falz_t']
    ops.append(('rrect', U, 'vereinigen', zt - 0.01, zt + p['falz_h'], 0, 0,
                falz_b, falz_l, d['cav_r'] + p['falz_t']))
    ops.append(('rrect', U, 'abziehen', p['boden'], zt + p['falz_h'] + 1, 0, 0,
                d['cav_b'], d['cav_l'], d['cav_r']))
    # Auflageleisten an den Längskanten und Stützen mit Zapfen in den M2-Löchern
    lb = p['leiste_ex'] + p['pcb_spiel']
    y_cav_u = -d['cav_l'] / 2
    for sx in (-1, 1):
        ops.append(('rrect', U, 'vereinigen', p['boden'] - 0.01, d['z_pcb_u'],
                    sx * (d['cav_b'] / 2 - lb / 2), 0, lb, d['cav_l'], 0))
    for ex, ey in p['loecher']:
        hx, hy = pxy(ex, ey)
        ops.append(('cyl_z', U, 'vereinigen', p['boden'] - 0.01, d['z_pcb_u'], hx, hy,
                    p['stuetze_d']))
        ops.append(('cyl_z', U, 'vereinigen', d['z_pcb_u'] - 0.01,
                    d['z_pcb_u'] + p['zapfen_h'], hx, hy, p['zapfen_d']))
    # Rastwulst am Falz (lange Seiten)
    zr = zt + p['falz_h'] / 2
    xr = falz_b / 2 - (p['rast_r'] - p['rast_ueberstand'])
    for s in (-1, 1):
        ops.append(('cyl_y', U, 'vereinigen', -p['rast_l'] / 2, p['rast_l'] / 2,
                    s * xr, zr, 2 * p['rast_r']))
    # Aufhebelkerbe an der oberen Stirnseite
    ops.append(('rrect', U, 'abziehen', zt - 0.8, zt + 0.01, 0,
                -p['schlitz_seite'] * (L / 2 - p['wand'] * 0.3), 6.0,
                p['wand'] * 0.6 + 0.02, 0))

    # Schwalbenschwanz-Nut für die Clip-Grundplatte (von unten offen)
    def nutb(z):
        return p['nut_b0'] + (p['nut_b1'] - p['nut_b0']) * z / p['nut_t']
    nut_o = L / 2 - p['nut_anschlag']
    nut = [(-nutb(-1) / 2, -1.0), (nutb(-1) / 2, -1.0),
           (p['nut_b1'] / 2, p['nut_t']), (-p['nut_b1'] / 2, p['nut_t'])]
    ops.append(('poly_y', U, 'abziehen', -L / 2 - 1, nut_o, nut))
    # Rastwulst im Nutgrund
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

    # Federzungen mit Nase über jedem Taster (Gelenk zur Gerätemitte)
    z_zunge_u = H - p['zunge_t']
    taster = [pxy(p['taster1_ex'], p['taster1_ey']), pxy(p['taster2_ex'], p['taster2_ey'])]
    ty_mitte = (taster[0][1] + taster[1][1]) / 2
    quer = p['zunge_achse'] == 'x'
    zb, zl, s = p['zunge_b'], p['zunge_l'], p['zunge_schlitz']
    z_nase = d['z_pcb_o'] + p['taster_h'] + p['taster_vorspann']
    gelenke = []
    for tx, ty in taster:
        if quer:
            # lokale Koordinaten: u entlang der Zunge (= x), v quer (= y)
            u_frei = -d['cav_b'] / 2 + p['zunge_rand'] + s
            richt = 1                          # Gelenk liegt bei größerem u
            u_gelenk = u_frei + zl
            if p['zunge_b'] > 0:
                vm = ty
            else:
                sg = 1 if ty >= ty_mitte else -1
                va = p['zunge_spalt_mitte'] + s
                vb = d['cav_l'] / 2 - p['zunge_rand'] - s
                zb = vb - va
                vm = ty_mitte + sg * (va + vb) / 2
        else:
            richt = 1 if ty >= ty_mitte else -1
            u_frei = ty + richt * p['zunge_frei']
            u_gelenk = u_frei - richt * zl
            richt = -richt
            vm = tx
        gelenke.append(u_gelenk)
        v0, v1 = vm - zb / 2, vm + zb / 2
        uf2 = u_frei - richt * s
        loc = [(u_gelenk, v0 - s), (u_gelenk, v0), (u_frei, v0), (u_frei, v1),
               (u_gelenk, v1), (u_gelenk, v1 + s), (uf2, v1 + s), (uf2, v0 - s)]
        u = [(a, b) if quer else (b, a) for a, b in loc]
        ops.append(('poly_z', D, 'abziehen', d['z_deckel_i'] - 1, H + 1, u))
        um, ul = (u_frei + u_gelenk) / 2, abs(u_gelenk - u_frei)
        if quer:
            ops.append(('rrect', D, 'abziehen', d['z_deckel_i'] - 0.5, z_zunge_u,
                        um, vm, ul, zb + 2 * s, 0))
        else:
            ops.append(('rrect', D, 'abziehen', d['z_deckel_i'] - 0.5, z_zunge_u,
                        vm, um, zb + 2 * s, ul, 0))
        if z_nase < z_zunge_u - 0.05:
            ops.append(('cyl_z', D, 'vereinigen', z_nase, z_zunge_u + 0.01, tx, ty, p['nase_d']))
    # Taststeg zwischen den Tasten
    if quer:
        u_frei = -d['cav_b'] / 2 + p['zunge_rand'] + s
        ops.append(('rrect', D, 'vereinigen', H - 0.01, H + p['steg_h'],
                    u_frei + zl / 2, ty_mitte, p['steg_l'], p['steg_b'], p['steg_b'] / 2 - 0.01))
    else:
        ops.append(('rrect', D, 'vereinigen', H - 0.01, H + p['steg_h'],
                    0, (gelenke[0] + gelenke[1]) / 2, p['steg_l'], p['steg_b'],
                    p['steg_b'] / 2 - 0.01))
    # Niederhalter auf den freien Ecken
    for ex, ey in p['halter']:
        if True:
            hx, hy = pxy(ex, ey)
            ops.append(('cyl_z', D, 'vereinigen', d['z_pcb_o'], d['z_deckel_i'] + 0.01,
                        hx, hy, p['halter_d']))

    # Optionale USB-C-Öffnung in der rechten Seitenwand (durch Unterteil und Deckel)
    _, uy = pxy(0, p['usb_ey'])
    uz = d['z_pcb_o'] + p['usb_z']
    if p['usb_b'] > 0:
        usb = _rrect_pts(uy, uz, p['usb_b'], p['usb_h'], p['usb_r'])
        ops.append(('poly_x', (U, D), 'abziehen', d['cav_b'] / 2 - 0.5, B / 2 + 1, usb))

    # Durchlass für die Knopfzelle in der unteren Stirnwand des Unterteils.
    # Bei aufgesetztem Deckel füllt ein Steg am Deckel ihn aus; nur mit
    # abgenommenem Deckel lässt sich die Zelle herausschieben.
    sx0, _ = pxy(p['schlitz_ex0'], 0)
    sx1, _ = pxy(p['schlitz_ex1'], 0)
    sy = p['schlitz_seite']
    pa = p['passung']
    z0 = d['z_pcb_o'] + p['zelle_z0'] - 0.3
    z_oben = zt + p['falz_h']
    ops.append(('rrect', U, 'abziehen', z0, z_oben + 1, (sx0 + sx1) / 2,
                sy * ((L + d['cav_l']) / 4 + 0.5), sx1 - sx0 + 2 * pa,
                (L - d['cav_l']) / 2 + 1, 0))
    ops.append(('rrect', D, 'vereinigen', z0 + pa, z_oben + pa + 0.01, (sx0 + sx1) / 2,
                sy * (L + d['cav_l']) / 4, sx1 - sx0, (L - d['cav_l']) / 2, 0))
    # Aufhebelkerben neben dem Steg
    for sx in (-1, 1):
        ops.append(('rrect', U, 'abziehen', zt - 0.8, zt + 0.01,
                    (sx0 + sx1) / 2 + sx * ((sx1 - sx0) / 2 + pa + 1.5),
                    sy * (L / 2 - p['wand'] * 0.3), 2.0, p['wand'] * 0.6 + 0.02, 0))

    # ---------------- Clip ----------------
    cp = p['clip_passung']
    zs = p['nut_t'] - cp                     # Oberkante der Grundplatte im Nutgrund
    y0 = -L / 2 - p['clip_griff']
    y1 = nut_o - cp
    clip_b = nutb(zs) - 2 * cp               # überall gleich breit (druckt auf der Seite)
    # Grundplatte = Batteriedeckel (Schwalbenschwanz, bündig mit der Rückseite)
    platte = [(-nutb(0) / 2 + cp, 0.0), (nutb(0) / 2 - cp, 0.0),
              (nutb(zs) / 2 - cp, zs), (-nutb(zs) / 2 + cp, zs)]
    ops.append(('poly_y', C, 'neu', y0, y1, platte))
    # Bügel: Sockel oben, Bogen, Zunge nach unten mit Einführschräge
    t = p['clip_dicke']
    g0 = p['clip_spalt_oben']
    gs = p['clip_spalt_spitze']
    R = t + g0 / 2
    uc = y1 - R
    vc = t + g0 / 2
    y_w = uc - p['clip_wurzel_l']
    ut0 = y0 + p['clip_spitze_abstand']
    ut = ut0 + p['clip_auslauf_l']
    fh = p['clip_auslauf_h']
    prof = [(y_w, 0.0)]
    for i in range(2 * BOEGEN + 1):            # äußerer Bogen
        a = math.radians(-90 + 180 * i / (2 * BOEGEN))
        prof.append((uc + R * math.cos(a), vc + R * math.sin(a)))
    prof += [(ut, gs + t), (ut0, gs + fh + t), (ut0, gs + fh), (ut, gs)]
    for i in range(2 * BOEGEN + 1):            # innerer Bogen, rückwärts
        a = math.radians(90 - 180 * i / (2 * BOEGEN))
        prof.append((uc + g0 / 2 * math.cos(a), vc + g0 / 2 * math.sin(a)))
    prof.append((y_w, t))
    prof = [(y, -v) for y, v in prof]          # v zeigt vom Gehäuse weg -> z negativ
    ops.append(('poly_x', C, 'vereinigen', -clip_b / 2, clip_b / 2, prof))
    # Verbindungssteg Bügel/Grundplatte (schmaler als die Nutöffnung)
    ops.append(('rrect', C, 'vereinigen', -0.3, 0.3, 0, (y_w + uc) / 2,
                nutb(0) - 2 * cp - 0.4, uc - y_w, 0))
    # Rinne und Gegenwulst für die Rastung
    rinne_b = p['clip_rast_l'] + 1.0
    z_rinne = zs - p['clip_rinne_t']
    ops.append(('rrect', C, 'abziehen', z_rinne, zs + 1, 0, 0, rinne_b, L + 2, 0))
    z_gegen_o = z_wulst_u + p['clip_rast_ueberdeckung']
    ops.append(('cyl_x', C, 'vereinigen', -rinne_b / 2 - 0.01, rinne_b / 2 + 0.01,
                y_rast + rd + 0.1, z_gegen_o - rd / 2, rd))
    return d, ops
