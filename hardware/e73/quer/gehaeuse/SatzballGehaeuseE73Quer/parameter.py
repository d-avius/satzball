"""Parameter und Geometrie des Gehäuses, Variante "E73 quer" (flach).

Reines Python ohne Abhängigkeiten, gleiches Operationsformat wie
../../../gehaeuse/SatzballGehaeuseE73/parameter.py (Fusion-Skript und
CadQuery setzen die Liste in Geometrie um).

Zelle: CR2016 (Ø 20 x 1,6 mm). Mit der Variante 'cr2032' (--cr2032) entsteht
die frühere, 7,5 mm hohe Auslegung.

Aufbau: alles in EINER Ebene auf dem Boden, damit das Gehäuse flach wird.
  * links die CR2032, Minus nach unten auf einer Federzunge aus Messing in
    einer Nut im Boden, Plus seitlich über eine V-Feder; ein niedriger Rand
    (Zellrand) hält sie seitlich, eine Rippe im Deckel drückt sie nach unten.
  * rechts die Platine (../../pcb, 0,8 mm) mit dem E73 quer (Antenne am
    rechten Außenrand), je einem flachen SMD-Taster darüber und darunter.
  * Deckel: links fest (über der Zelle), rechts zwei lange Federzungen
    (obere und untere Hälfte), Gelenk links, mit Nase über dem Taster.
  * Clip wie bei den anderen Varianten (Schwalbenschwanz, von unten).

Koordinaten: x nach rechts, y nach oben, z vom Körper weg (z = 0 Rückseite),
Ursprung in der Mitte. Alle Maße in mm.
"""

import math

STANDARD = {
    'innen_b': 39.8,
    'innen_l': 26.4,
    'wand': 1.5,
    'boden': 2.2,            # inkl. Nut für den Clip (1,4) und 0,8 Haut darüber
    'deckel': 1.4,
    'ecke_r': 3.0,
    'kante_vorne_r': 1.2,
    'kante_hinten_r': 0.8,
    'h_innen': 2.95,         # Bodenoberseite bis Deckel-Innenseite; höchstes Teil ist jetzt
                             # das Modul (Platine 0,8 + 2,05), 0,6 Luft bis zur Zungenunterseite

    # Knopfzelle CR2016 (links an der Innenwand); CR2032 siehe VARIANTEN unten
    'zelle_d': 20.0,
    'zelle_t': 1.6,
    'zelle_spiel': 0.25,
    'zelle_unten': 0.35,     # Zellunterseite über dem Boden (Federzunge zusammengedrückt)
    'zellrand_h': 1.0,       # niedriger Rand um die Zelle
    # Minus: Federzunge in einer schrägen Nut, steigt rechts neben der Zelle hoch
    'minus_b': 3.2,
    'minus_nut_t': 0.3,
    'minus_spitze': (-10.15, -3.0),
    'minus_ende': (-0.3, -8.3),
    # Plus: V-Feder in einer Tasche im Zellrand, oben rechts an der Zelle
    'plus_winkel': 40.0,
    'plus_tasche_b': 1.2,
    'plus_tasche_l': 6.0,
    'rippe_x': -10.5,        # Rippe im Deckel, drückt die Zelle
    'rippe_b': 2.0,
    'rippe_l': 14.0,

    # Platine (Maße und Lage wie in ../../pcb/tools/gen_pcb_quer.py)
    'pcb_x0': 0.85,
    'pcb_x1': 19.75,
    'pcb_l': 26.1,
    'pcb_t': 0.8,
    'pcb_stifte': ((17.5, 10.8), (14.8, 11.0)),
    'stift_d': 0.9,
    'stift_h': 0.7,
    'modul_x': 10.7,
    'modul_b': 18.0,         # quer
    'modul_l': 13.0,
    'modul_h': 2.05,
    # Taster TS-1187A 5,1 x 5,1 x 1,5
    'taster_x': 9.5,
    'taster1_y': 10.0,       # OBEN
    'taster2_y': -10.0,      # UNTEN
    'taster_h': 1.5,
    'taster_vorspann': 0.2,
    'led_xy': (2.6, 11.5),
    'led_loch_d': 1.4,

    # Teilung Unterteil / Deckel
    'teilung_ueber_boden': 1.0,
    'falz_h': 1.6,
    'falz_t': 1.0,
    'passung': 0.15,
    'rast_r': 0.6,
    'rast_ueberstand': 0.35,
    'rast_l': 16.0,

    # Federzungen: Gelenk links (über der Zelle), freies Ende rechts
    'zunge_gelenk_x': -6.0,
    'zunge_spalt_mitte': 1.0,
    'zunge_rand': 0.6,
    'zunge_schlitz': 0.8,
    'zunge_t': 0.9,
    'nase_d': 3.0,
    'steg_l': 10.0,
    'steg_b': 1.6,
    'steg_h': 0.8,

    # Nut und Clip (Schwalbenschwanz, von unten eingeschoben), wie XIAO-Variante
    'nut_b0': 15.0,
    'nut_b1': 17.0,
    'nut_t': 1.4,
    'nut_anschlag': 2.5,
    'clip_passung': 0.15,
    'clip_dicke': 1.8,
    'clip_wurzel_l': 6.0,
    'clip_spalt_oben': 1.8,
    'clip_spalt_spitze': 0.4,
    'clip_griff': 1.5,
    'clip_spitze_abstand': 2.0,
    'clip_auslauf_l': 4.0,
    'clip_auslauf_h': 1.6,
    'clip_rast_y': 1.1,
    'clip_rast_d': 1.0,
    'clip_rast_l': 3.0,
    'clip_rast_tiefe': 0.4,
    'clip_rast_ueberdeckung': 0.2,
    'clip_rinne_t': 0.5,
}

# Frühere Auslegung mit CR2032 (3,2 mm): 42,8 x 29,4 x 7,5 mm
CR2032 = dict(STANDARD, zelle_t=3.2, boden=2.3, h_innen=3.8, teilung_ueber_boden=1.4,
              falz_h=2.2)

VARIANTEN = {'quer': STANDARD, 'cr2032': CR2032}


def aus_argv(argv=None):
    """Standard: CR2016 nach ./export; mit --cr2032 die dickere Zelle nach ./export-cr2032."""
    import sys
    argv = sys.argv if argv is None else argv
    if '--cr2032' in argv:
        return 'cr2032', CR2032, 'export-cr2032'
    return 'quer', STANDARD, 'export'


BOEGEN = 16


def abgeleitet(p):
    d = {}
    d['cav_b'] = p['innen_b']
    d['cav_l'] = p['innen_l']
    d['B'] = d['cav_b'] + 2 * p['wand']
    d['L'] = d['cav_l'] + 2 * p['wand']
    d['cav_r'] = max(0.5, p['ecke_r'] - p['wand'])
    d['r_tasche'] = p['zelle_d'] / 2 + p['zelle_spiel']
    d['zelle_x'] = -d['cav_b'] / 2 + d['r_tasche']
    d['zelle_y'] = 0.0
    d['z_boden'] = p['boden']
    d['z_deckel_i'] = p['boden'] + p['h_innen']
    d['H'] = d['z_deckel_i'] + p['deckel']
    d['z_teil'] = p['boden'] + p['teilung_ueber_boden']
    d['z_pcb'] = p['boden'] + p['pcb_t']          # Platinenoberseite
    d['modul_x'] = p['modul_x']
    d['modul_y'] = 0.0
    return d


def _streifen(a, b, breite):
    """Rechteck (Polygon) der Breite breite von Punkt a nach b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy)
    nx, ny = -dy / n * breite / 2, dx / n * breite / 2
    return [(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny),
            (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)]


def _rechteck_gedreht(c, l, b, w):
    """Rechteck mit Mitte c, Länge l entlang Winkel w (Grad), Breite b."""
    r = math.radians(w)
    ux, uy = math.cos(r), math.sin(r)
    vx, vy = -uy, ux
    return [(c[0] + s * ux * l / 2 + t * vx * b / 2, c[1] + s * uy * l / 2 + t * vy * b / 2)
            for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def operationen(p=None):
    p = dict(STANDARD, **(p or {}))
    d = abgeleitet(p)
    B, L, H = d['B'], d['L'], d['H']
    zt = d['z_teil']
    zb = d['z_boden']
    pa = p['passung']
    ops = []
    U, D, C = 'Unterteil', 'Deckel', 'Clip'

    # ---------------- Unterteil ----------------
    ops.append(('rrect', U, 'neu', 0, zt, 0, 0, B, L, p['ecke_r']))
    ops.append(('verrunden', U, 0, p['kante_hinten_r']))
    falz_b = d['cav_b'] + 2 * p['falz_t']
    falz_l = d['cav_l'] + 2 * p['falz_t']
    ops.append(('rrect', U, 'vereinigen', zt - 0.01, zt + p['falz_h'], 0, 0,
                falz_b, falz_l, d['cav_r'] + p['falz_t']))
    ops.append(('rrect', U, 'abziehen', zb, zt + p['falz_h'] + 1, 0, 0,
                d['cav_b'], d['cav_l'], d['cav_r']))

    # Zellrand: Block links bis zur Platine, rund um die Zelle ausgespart
    zx, zy, rt = d['zelle_x'], d['zelle_y'], d['r_tasche']
    x_rand = p['pcb_x0'] - 0.25
    ops.append(('rrect', U, 'vereinigen', zb - 0.01, zb + p['zellrand_h'],
                (-d['cav_b'] / 2 + x_rand) / 2, 0, x_rand + d['cav_b'] / 2, d['cav_l'], 0))
    ops.append(('cyl_z', U, 'abziehen', zb, zb + p['zellrand_h'] + 0.1, zx, zy, 2 * rt))
    # Minus: schräge Nut im Boden, am Ende eine Aussparung im Rand, in der die Lasche hochsteigt
    a, e = p['minus_spitze'], p['minus_ende']
    ops.append(('poly_z', U, 'abziehen', zb - p['minus_nut_t'], zb + 0.01,
                _streifen(a, e, p['minus_b'])))
    w = math.degrees(math.atan2(e[1] - a[1], e[0] - a[0]))
    ops.append(('poly_z', U, 'abziehen', zb - p['minus_nut_t'], zb + p['zellrand_h'] + 0.1,
                _rechteck_gedreht(e, 1.0, p['minus_b'] + 0.4, w)))
    # Plus: Tasche für die V-Feder am Zellrand
    wp = math.radians(p['plus_winkel'])
    rx, ry = math.cos(wp), math.sin(wp)
    pc = (zx + (rt + p['plus_tasche_b'] / 2 - 0.1) * rx, zy + (rt + p['plus_tasche_b'] / 2 - 0.1) * ry)
    ops.append(('poly_z', U, 'abziehen', zb, zb + p['zellrand_h'] + 0.1,
                _rechteck_gedreht(pc, p['plus_tasche_l'], p['plus_tasche_b'],
                                  p['plus_winkel'] + 90)))
    # Passstifte für die Platine
    for sx, sy in p['pcb_stifte']:
        ops.append(('cyl_z', U, 'vereinigen', zb - 0.01, zb + p['stift_h'], sx, sy, p['stift_d']))

    # Rastwulst am Falz (linke/rechte Seite)
    zr = zt + p['falz_h'] / 2
    xr = falz_b / 2 - (p['rast_r'] - p['rast_ueberstand'])
    for s in (-1, 1):
        ops.append(('cyl_y', U, 'vereinigen', -p['rast_l'] / 2, p['rast_l'] / 2,
                    s * xr, zr, 2 * p['rast_r']))
    # Aufhebelkerbe an der oberen Seite
    ops.append(('rrect', U, 'abziehen', zt - 0.8, zt + 0.01, 0,
                L / 2 - p['wand'] * 0.3, 6.0, p['wand'] * 0.6 + 0.02, 0))

    # Schwalbenschwanz-Nut für die Clip-Grundplatte (von unten offen)
    def nutb(z):
        return p['nut_b0'] + (p['nut_b1'] - p['nut_b0']) * z / p['nut_t']
    nut_o = L / 2 - p['nut_anschlag']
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
    fb = falz_b + 2 * pa
    fl = falz_l + 2 * pa
    ops.append(('rrect', D, 'abziehen', zt - 1, zt + p['falz_h'] + pa,
                0, 0, fb, fl, d['cav_r'] + p['falz_t'] + pa))
    ops.append(('rrect', D, 'abziehen', zt - 1, d['z_deckel_i'], 0, 0,
                d['cav_b'], d['cav_l'], d['cav_r']))
    for s in (-1, 1):
        ops.append(('cyl_y', D, 'abziehen', -p['rast_l'] / 2 - 0.5, p['rast_l'] / 2 + 0.5,
                    s * xr, zr, 2 * (p['rast_r'] + pa)))

    # Federzungen: Gelenk links bei zunge_gelenk_x, freies Ende rechts
    s = p['zunge_schlitz']
    z_zunge_u = H - p['zunge_t']
    xg = p['zunge_gelenk_x']
    xf = d['cav_b'] / 2 - p['zunge_rand'] - s
    z_nase = d['z_pcb'] + p['taster_h'] + p['taster_vorspann']
    for ty in (p['taster1_y'], p['taster2_y']):
        sg = 1 if ty > 0 else -1
        va = p['zunge_spalt_mitte'] + s
        vb = d['cav_l'] / 2 - p['zunge_rand'] - s
        v0, v1 = sorted((sg * va, sg * vb))
        pts = [(xg, v0 - s), (xf + s, v0 - s), (xf + s, v1 + s), (xg, v1 + s),
               (xg, v1), (xf, v1), (xf, v0), (xg, v0)]
        ops.append(('poly_z', D, 'abziehen', d['z_deckel_i'] - 1, H + 1, pts))
        ops.append(('rrect', D, 'abziehen', d['z_deckel_i'] - 0.5, z_zunge_u,
                    (xg + xf) / 2, (v0 + v1) / 2, xf - xg, v1 - v0 + 2 * s, 0))
        ops.append(('cyl_z', D, 'vereinigen', z_nase, z_zunge_u + 0.01,
                    p['taster_x'], ty, p['nase_d']))
    # Über dem Modul (auch unter der Mittelleiste und dem rechten Rand) ist der
    # Deckel so dünn wie die Zungen, damit das Modul Luft hat
    mx = d['modul_x']
    m0 = mx - p['modul_b'] / 2 - 0.3
    ops.append(('rrect', D, 'abziehen', d['z_deckel_i'] - 0.5, z_zunge_u,
                (m0 + d['cav_b'] / 2) / 2, 0, d['cav_b'] / 2 - m0, p['modul_l'] + 0.6, 0))
    # Tastbare Leiste zwischen den Zungen
    ops.append(('rrect', D, 'vereinigen', H - 0.01, H + p['steg_h'],
                p['taster_x'], 0, p['steg_l'], p['steg_b'], p['steg_b'] / 2 - 0.01))
    # Lichtloch über der LED
    lx, ly = p['led_xy']
    ops.append(('cyl_z', D, 'abziehen', d['z_deckel_i'] - 1, H + 1, lx, ly, p['led_loch_d']))
    # Rippe, die die Zelle auf die Minusfeder drückt
    z_rippe = zb + p['zelle_unten'] + p['zelle_t']
    ops.append(('rrect', D, 'vereinigen', z_rippe, d['z_deckel_i'] + 0.01,
                p['rippe_x'], 0, p['rippe_b'], p['rippe_l'], 0))

    # ---------------- Clip (wie XIAO-Variante) ----------------
    cp = p['clip_passung']
    zs = p['nut_t'] - cp
    y0 = -L / 2 - p['clip_griff']
    y1 = nut_o - cp
    clip_b = nutb(zs) - 2 * cp
    platte = [(-nutb(0) / 2 + cp, 0.0), (nutb(0) / 2 - cp, 0.0),
              (nutb(zs) / 2 - cp, zs), (-nutb(zs) / 2 + cp, zs)]
    ops.append(('poly_y', C, 'neu', y0, y1, platte))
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
    for i in range(2 * BOEGEN + 1):
        a = math.radians(-90 + 180 * i / (2 * BOEGEN))
        prof.append((uc + R * math.cos(a), vc + R * math.sin(a)))
    prof += [(ut, gs + t), (ut0, gs + fh + t), (ut0, gs + fh), (ut, gs)]
    for i in range(2 * BOEGEN + 1):
        a = math.radians(90 - 180 * i / (2 * BOEGEN))
        prof.append((uc + g0 / 2 * math.cos(a), vc + g0 / 2 * math.sin(a)))
    prof.append((y_w, t))
    prof = [(y, -v) for y, v in prof]
    ops.append(('poly_x', C, 'vereinigen', -clip_b / 2, clip_b / 2, prof))
    ops.append(('rrect', C, 'vereinigen', -0.3, 0.3, 0, (y_w + uc) / 2,
                nutb(0) - 2 * cp - 0.4, uc - y_w, 0))
    rinne_b = p['clip_rast_l'] + 1.0
    z_rinne = zs - p['clip_rinne_t']
    ops.append(('rrect', C, 'abziehen', z_rinne, zs + 1, 0, 0, rinne_b, L + 2, 0))
    z_gegen_o = z_wulst_u + p['clip_rast_ueberdeckung']
    ops.append(('cyl_x', C, 'vereinigen', -rinne_b / 2 - 0.01, rinne_b / 2 + 0.01,
                y_rast + rd + 0.1, z_gegen_o - rd / 2, rd))
    return d, ops
