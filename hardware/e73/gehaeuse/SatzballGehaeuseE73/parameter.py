"""Parameter und Geometrie des Gehäuses, Variante E73 (frei verdrahtet).

Reines Python ohne Abhängigkeiten. Das Gehäuse ist eine Liste einfacher
Operationen (extrudierte Rechtecke, Polygone, Zylinder, Verrundungen), die
zwei Programme in Geometrie umsetzen:

* SatzballGehaeuseE73.py – Skript für Autodesk Fusion
* ../cadquery_export.py  – CadQuery, zum Prüfen und für STL/STEP ohne Fusion

Aufbau (von hinten nach vorne):
  * Boden mit Schwalbenschwanz-Nut für den Clip
  * Zellfach: Die CR2032 liegt in einer runden Tasche im massiven Unterteil,
    Minus (kleiner Deckel der Zelle) nach hinten auf einer Federzunge aus
    Messingblech, Plus (Becher) seitlich links an einer V-Feder. Gewechselt
    wird bei abgenommenem Deckel: Die Zelle gleitet durch einen Durchlass in
    der unteren Stirnwand heraus. Ein Steg am Deckel verschließt ihn.
  * Zwischenboden ("Träger") über der Zelle: darauf liegen das Funkmodul
    (aufgeklebt, rechts, Antenne oben über den Zellrand hinaus), die zwei
    6x6-Taster (links übereinander, in kleinen Rahmen), die LED (zwischen den
    Tastern) und der Kondensator. Alles ist mit dünnem Draht verbunden,
    keine Platine.
  * Deckel mit zwei Federzungen (obere/untere Hälfte) als Tasten, wie bei
    der XIAO-Variante.

Zweite Variante "platine" (PLATINE unten): Statt des Zwischenbodens liegt eine
0,8 mm starke Platine (../../pcb) direkt auf der Zelle. Das Modul ist
aufgelötet, Taster/LED/R/C sitzen auf der Platine, Plus kommt über ein Pad auf
der Platinenunterseite (die Zelle wird von der Minusfeder dagegen gedrückt).
Dafür entfallen Plusfeder, Tasterrahmen, LED-Ring und Modulanschlag.

Alle Maße in mm. Koordinaten (getragenes Gerät von vorne gesehen): x nach
rechts, y nach oben, z vom Körper weg (z = 0 Rückseite). Ursprung in der Mitte.
"""

import math

STANDARD = {
    'platine': 0,            # 0 = frei verdrahtet, 1 = mit Platine (siehe PLATINE)
    # Innenraum über dem Träger
    'innen_b': 22.0,         # Breite (x)
    'innen_l': 25.0,         # Länge (y)

    # Knopfzelle CR2032
    'zelle_d': 20.0,
    'zelle_t': 3.2,
    'zelle_spiel': 0.25,     # radial
    'zelle_x': -0.3,         # Mitte der Zelltasche in x (rechts Platz für den Minus-Schlitz)
    'tasche_h': 3.9,         # Höhe des Zellfachs: Zelle 3,2 + Minusfeder 0,2 + Federweg/Luft
    'traeger_t': 0.8,        # Zwischenboden über der Zelle

    # Kontakte aus 0,2-mm-Messingblech
    'minus_b': 3.2,          # Breite der Nut im Fachboden
    'minus_nut_t': 0.3,      # Tiefe der Nut
    'minus_y_abstand': 5.0,  # Nut verläuft so weit unter der Zellmitte (Federzunge sitzt dort)
    'minus_kanal_b': 0.6,    # Schlitz, durch den die Lasche nach oben geht
    'plus_tasche_b': 1.2,    # Aussparung für die V-Feder in der linken Fachwand
    'plus_tasche_l': 7.0,
    'plus_kanal_l': 2.0,

    # Höhen über dem Träger
    'h_oben': 4.9,           # Trägeroberseite bis Deckel-Innenseite (Taster 4,3)
    'taster_h': 4.3,
    'taster_vorspann': 0.2,  # Luft zwischen Nase und Stößel (0 = liegt auf)

    # Taster 6x6 (Beine auf 2 mm gekürzt, nach oben/unten flach umgebogen)
    'taster_x': -7.7,
    'taster1_y': 7.2,        # OBEN
    'taster2_y': -7.2,       # UNTEN
    'rahmen_t': 0.8,
    'rahmen_h': 1.2,
    'rahmen_spiel': 0.15,
    'rahmen_luecke': 5.4,    # Lücke oben/unten im Rahmen für die Beine

    # Funkmodul E73-2G4M08S1C, Schirmblech oben, aufgeklebt
    'modul_b': 13.0,
    'modul_l': 18.0,
    'modul_h': 2.5,          # inkl. Klebeband und Reserve
    'modul_rand_r': 1.0,     # Abstand zur rechten Innenwand (Drähte an den Pads 26-43)
    'modul_rand_o': 0.4,     # Abstand zur oberen Innenwand
    'antenne_l': 3.4,        # Antennenbereich am oberen Modulende (ohne Pads)
    'anschlag_h': 1.0,       # Anschlagleiste links neben dem Antennenbereich

    # LED 1,8 mm zwischen den Tastern, unter dem Schlitz zwischen den Zungen
    'led_ring_d': 3.2,
    'led_ring_i': 2.3,
    'led_ring_h': 1.0,

    # Wände
    'wand': 1.6,
    'boden': 2.3,            # inkl. Nut für den Clip
    'deckel': 1.4,
    'ecke_r': 3.0,
    'kante_vorne_r': 1.2,
    'kante_hinten_r': 0.8,

    # Trennung Unterteil / Deckel mit Schnappverbindung
    'teilung_ueber_traeger': 1.0,
    'falz_h': 2.2,
    'falz_t': 1.0,
    'passung': 0.15,
    'rast_r': 0.6,
    'rast_ueberstand': 0.35,
    'rast_l': 16.0,

    # Niederhalter im Deckel auf dem Modul (x, y), nur außerhalb der Zungen
    'halter': ((8.4, 9.6), (8.4, -3.4)),
    'halter_d': 1.6,

    # Federzungen (Tasten) im Deckel: quer, Gelenk rechts, freies Ende links
    'zunge_spalt_mitte': 1.0,
    'zunge_l': 15.6,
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

# Variante mit Platine: Positionen passen zu ../../pcb/tools/gen_pcb.py
# (dort KiCad-Koordinaten, y gespiegelt).
PLATINE = dict(
    STANDARD,
    platine=1,
    zelle_x=-1.2,            # weiter links: SWD-Leiterbahnen rechts bleiben außerhalb der Zelle
    tasche_h=3.65,           # Zelle 3,2 + Minusfeder 0,2 + 0,25 Federweg bis zum Pluspad
    traeger_t=0.8,           # hier: Platinendicke
    minus_kanal_x=10.65,     # Schlitz der Minuslasche bleibt am rechten Rand (Kerbe in der Platine)
    taster_x=-7.6,
    taster1_y=6.8,
    taster2_y=-6.8,
    modul_rand_r=1.5,        # Modulmitte x = 3,0
    modul_h=2.1,             # Modul 2,0 + Lot
    halter=((8.4, 9.6), (8.4, -3.4)),
    halter_lasche=(9.0, -7.25),   # drückt die umgebogene Minuslasche auf ihr Pad
    lasche_h=0.5,            # Messing 0,2 + Lot
    pcb_b=21.7,
    pcb_l=24.7,
)

VARIANTEN = {'draht': STANDARD, 'platine': PLATINE}


def aus_argv(argv=None):
    """('draht' | 'platine', Werte, Exportordner) aus der Kommandozeile (--platine)."""
    import sys
    argv = sys.argv if argv is None else argv
    if '--platine' in argv:
        return 'platine', PLATINE, 'export-platine'
    return 'draht', STANDARD, 'export'


BOEGEN = 16


def abgeleitet(p):
    d = {}
    d['cav_b'] = p['innen_b']
    d['cav_l'] = p['innen_l']
    d['B'] = d['cav_b'] + 2 * p['wand']
    d['L'] = d['cav_l'] + 2 * p['wand']
    d['cav_r'] = max(0.5, p['ecke_r'] - p['wand'])
    d['r_tasche'] = p['zelle_d'] / 2 + p['zelle_spiel']
    d['zelle_y'] = -d['cav_l'] / 2 + d['r_tasche']
    d['z_tasche0'] = p['boden']
    d['z_tasche1'] = p['boden'] + p['tasche_h']
    d['z_traeger'] = d['z_tasche1'] + p['traeger_t']
    d['z_deckel_i'] = d['z_traeger'] + p['h_oben']
    d['H'] = d['z_deckel_i'] + p['deckel']
    d['z_teil'] = d['z_traeger'] + p['teilung_ueber_traeger']
    # Modul
    d['modul_x'] = d['cav_b'] / 2 - p['modul_rand_r'] - p['modul_b'] / 2
    d['modul_y'] = d['cav_l'] / 2 - p['modul_rand_o'] - p['modul_l'] / 2
    # Kontakte
    d['minus_y'] = d['zelle_y'] - p['minus_y_abstand']
    d['minus_kanal_x'] = p.get('minus_kanal_x') or (
        p['zelle_x'] + d['r_tasche'] + 0.4 + p['minus_kanal_b'] / 2)
    d['plus_x'] = p['zelle_x'] - d['r_tasche'] - p['plus_tasche_b'] / 2 + 0.1
    d['plus_y'] = d['zelle_y']
    return d


def operationen(p=None):
    """Liefert (abgeleitete Maße, Liste der Operationen), Format wie parameter.py
    der XIAO-Variante:
      ('rrect', koerper, op, z0, z1, cx, cy, b, l, r)
      ('poly_z', koerper, op, z0, z1, [(x, y), ...])
      ('poly_x', koerper, op, x0, x1, [(y, z), ...])
      ('poly_y', koerper, op, y0, y1, [(x, z), ...])
      ('cyl_z' | 'cyl_x' | 'cyl_y', koerper, op, a0, a1, u, v, d)
      ('verrunden', koerper, z, r)
    """
    p = dict(STANDARD, **(p or {}))
    d = abgeleitet(p)
    B, L, H = d['B'], d['L'], d['H']
    zt = d['z_teil']
    zr0 = d['z_traeger']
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
    # Innenraum über dem Träger (mit Platine: ab Platinenunterseite, die Platine
    # liegt auf dem Rand um das Zellfach)
    pl = bool(p.get('platine'))
    z_innen = d['z_tasche1'] if pl else zr0
    ops.append(('rrect', U, 'abziehen', z_innen, zt + p['falz_h'] + 1, 0, 0,
                d['cav_b'], d['cav_l'], d['cav_r']))

    # Zellfach: runde Tasche + gerader Weg zur unteren Stirnwand
    zx, zy, rt = p['zelle_x'], d['zelle_y'], d['r_tasche']
    z0, z1 = d['z_tasche0'], d['z_tasche1']
    ops.append(('cyl_z', U, 'abziehen', z0, z1, zx, zy, 2 * rt))
    ops.append(('rrect', U, 'abziehen', z0, z1, zx, (zy - d['cav_l'] / 2) / 2,
                2 * rt, zy + d['cav_l'] / 2 + 0.02, 0))
    # Durchlass in der unteren Stirnwand, nach oben offen; der Deckelsteg füllt ihn
    z_oben = zt + p['falz_h']
    ops.append(('rrect', U, 'abziehen', z0, z_oben + 1, zx,
                -((L + d['cav_l']) / 4 + 0.5), 2 * rt + 2 * pa,
                (L - d['cav_l']) / 2 + 1, 0))

    # Minuskontakt: Nut im Fachboden (quer, unter der Zellmitte) bis zum
    # Schlitz rechts neben dem Fach, durch den die Lasche nach oben geht.
    my_ = d['minus_y']
    kx = d['minus_kanal_x']
    x_a = zx - 2.0
    ops.append(('rrect', U, 'abziehen', z0 - p['minus_nut_t'], z0 + 0.01,
                (x_a + kx + p['minus_kanal_b'] / 2) / 2, my_,
                kx + p['minus_kanal_b'] / 2 - x_a, p['minus_b'], 0))
    ops.append(('rrect', U, 'abziehen', z0 - p['minus_nut_t'], zr0 + 0.01, kx, my_,
                p['minus_kanal_b'], p['minus_b'] + 0.2, 0))
    # Pluskontakt: Aussparung in der linken Fachwand für die V-Feder, Schlitz nach oben
    px, py = d['plus_x'], d['plus_y']
    if not pl:
        ops.append(('rrect', U, 'abziehen', z0, z1, px, py, p['plus_tasche_b'],
                    p['plus_tasche_l'], 0))
        # Der Schlitz liegt am Fachrand: Die Lasche darf den Zellbecher (Plus) berühren.
        ops.append(('rrect', U, 'abziehen', z0, zr0 + 0.01, zx - rt + 0.1,
                    py + p['plus_tasche_l'] / 2 - p['plus_kanal_l'] / 2,
                    0.8, p['plus_kanal_l'], 0))

    # Rahmen für die Taster
    tb = 6.0 + 2 * p['rahmen_spiel']
    rt_ = p['rahmen_t']
    zh = zr0 + p['rahmen_h']
    for ty in (() if pl else (p['taster1_y'], p['taster2_y'])):
        tx = p['taster_x']
        for s in (-1, 1):
            # Seitenleisten (links/rechts)
            ops.append(('rrect', U, 'vereinigen', zr0 - 0.01, zh, tx + s * (tb + rt_) / 2, ty,
                        rt_, tb + 2 * rt_, 0))
            # Eckstücke oben/unten, Lücke in der Mitte für die Beine
            ecke = (tb + 2 * rt_ - p['rahmen_luecke']) / 2
            for sy in (-1, 1):
                ops.append(('rrect', U, 'vereinigen', zr0 - 0.01, zh,
                            tx + s * (tb / 2 + rt_ - ecke / 2), ty + sy * (tb + rt_) / 2,
                            ecke, rt_, 0))
    # LED-Ring zwischen den Tastern
    ly = (p['taster1_y'] + p['taster2_y']) / 2
    mx, my = d['modul_x'], d['modul_y']
    if not pl:
        ops.append(('cyl_z', U, 'vereinigen', zr0 - 0.01, zr0 + p['led_ring_h'],
                    p['taster_x'], ly, p['led_ring_d']))
        ops.append(('cyl_z', U, 'abziehen', zr0, zr0 + p['led_ring_h'] + 0.1,
                    p['taster_x'], ly, p['led_ring_i']))
        # Anschlag links neben dem Antennenende des Moduls
        ops.append(('rrect', U, 'vereinigen', zr0 - 0.01, zr0 + p['anschlag_h'],
                    mx - p['modul_b'] / 2 - 0.15 - 0.4, my + p['modul_l'] / 2 - p['antenne_l'] / 2,
                    0.8, p['antenne_l'], 0))

    # Rastwulst am Falz (lange Seiten)
    zr = zt + p['falz_h'] / 2
    xr = falz_b / 2 - (p['rast_r'] - p['rast_ueberstand'])
    for s in (-1, 1):
        ops.append(('cyl_y', U, 'vereinigen', -p['rast_l'] / 2, p['rast_l'] / 2,
                    s * xr, zr, 2 * p['rast_r']))
    # Aufhebelkerbe an der oberen Stirnseite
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

    # Federzungen: quer, Gelenk rechts, freies Ende links über den Tastern
    z_zunge_u = H - p['zunge_t']
    s = p['zunge_schlitz']
    zl = p['zunge_l']
    ty_mitte = (p['taster1_y'] + p['taster2_y']) / 2
    z_nase = zr0 + p['taster_h'] + p['taster_vorspann']
    u_frei = -d['cav_b'] / 2 + p['zunge_rand'] + s
    u_gelenk = u_frei + zl
    for ty in (p['taster1_y'], p['taster2_y']):
        sg = 1 if ty >= ty_mitte else -1
        va = p['zunge_spalt_mitte'] + s
        vb = d['cav_l'] / 2 - p['zunge_rand'] - s
        zb = vb - va
        vm = ty_mitte + sg * (va + vb) / 2
        v0, v1 = vm - zb / 2, vm + zb / 2
        uf2 = u_frei - s
        pts = [(u_gelenk, v0 - s), (u_gelenk, v0), (u_frei, v0), (u_frei, v1),
               (u_gelenk, v1), (u_gelenk, v1 + s), (uf2, v1 + s), (uf2, v0 - s)]
        ops.append(('poly_z', D, 'abziehen', d['z_deckel_i'] - 1, H + 1, pts))
        ops.append(('rrect', D, 'abziehen', d['z_deckel_i'] - 0.5, z_zunge_u,
                    (u_frei + u_gelenk) / 2, vm, zl, zb + 2 * s, 0))
        if z_nase < z_zunge_u - 0.05:
            ops.append(('cyl_z', D, 'vereinigen', z_nase, z_zunge_u + 0.01,
                        p['taster_x'], ty, p['nase_d']))
    ops.append(('rrect', D, 'vereinigen', H - 0.01, H + p['steg_h'],
                u_frei + zl / 2 + 1.0, ty_mitte, p['steg_l'], p['steg_b'],
                p['steg_b'] / 2 - 0.01))
    # Niederhalter auf dem Modul
    for hx, hy in p['halter']:
        ops.append(('cyl_z', D, 'vereinigen', zr0 + p['modul_h'], d['z_deckel_i'] + 0.01,
                    hx, hy, p['halter_d']))
    if pl:
        # drückt die umgebogene Minuslasche (und damit die Platine) nach unten
        hx, hy = p['halter_lasche']
        ops.append(('cyl_z', D, 'vereinigen', zr0 + p['lasche_h'], d['z_deckel_i'] + 0.01,
                    hx, hy, p['halter_d']))
    # Steg, der den Durchlass verschließt und die Zelle im Fach hält
    ops.append(('rrect', D, 'vereinigen', z0 + pa, z_oben + pa + 0.01, zx,
                -(L + d['cav_l']) / 4, 2 * rt, (L - d['cav_l']) / 2, 0))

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
