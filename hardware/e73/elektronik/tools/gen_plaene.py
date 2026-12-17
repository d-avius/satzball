"""Zeichnet Verdrahtungsplan und Schaltplan der Variante E73 (SVG + PNG).

    python3 gen_plaene.py        # braucht matplotlib

Die Lage der Teile kommt aus dem Gehäuse (../../gehaeuse/SatzballGehaeuseE73/
parameter.py), die Pads aus dem Footprint des E73-2G4M08S1C (Draufsicht auf
das Schirmblech, Antenne oben, Pad 1 oben links).
"""
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle  # noqa: E402

HIER = os.path.dirname(os.path.abspath(__file__))
AUS = os.path.normpath(os.path.join(HIER, '..'))
sys.path.insert(0, os.path.join(HIER, '..', '..', 'gehaeuse', 'SatzballGehaeuseE73'))
import parameter as G  # noqa: E402

# Pads am Modulrand (Halblöcher): Nummer -> (fx, fy) im Footprint (y nach unten)
# und Bezeichnung. Innenliegende Pads (12-24 gerade, 28-42 gerade) sind nur
# von unten erreichbar und werden nicht benutzt.
PADS = {
    1: (-6.5, -5.03, 'P1.11'), 2: (-6.5, -3.76, 'P1.10'), 3: (-6.5, -2.49, 'P0.03'),
    4: (-6.5, -1.22, 'P0.28'), 5: (-6.5, 0.05, 'GND'), 6: (-6.5, 1.32, 'P1.13'),
    7: (-6.5, 2.59, 'P0.02'), 8: (-6.5, 3.86, 'P0.29'), 9: (-6.5, 5.13, 'P0.31'),
    10: (-6.5, 6.4, 'P0.30'),
    11: (-4.44, 9, 'XL1'), 13: (-3.17, 9, 'XL2'), 15: (-1.9, 9, 'P0.05'),
    17: (-0.63, 9, 'P1.09'), 19: (0.64, 9, 'VDD'), 21: (1.91, 9, 'GND'),
    23: (3.18, 9, 'VDDH'), 25: (4.45, 9, 'DCCH'),
    26: (6.5, 6.4, 'RESET'), 27: (6.5, 5.13, 'VBUS'), 29: (6.5, 3.86, 'D−'),
    31: (6.5, 2.59, 'D+'), 33: (6.5, 1.32, 'P0.13'), 35: (6.5, 0.05, 'P0.24'),
    37: (6.5, -1.22, 'SWDIO'), 39: (6.5, -2.49, 'SWDCLK'), 41: (6.5, -3.76, 'P0.09'),
    43: (6.5, -5.03, 'P0.10'),
}
BENUTZT = {4, 5, 6, 7, 19, 21, 23, 37, 39}

FARBE = {'plus': '#d32f2f', 'gnd': '#212121', 'oben': '#f9a825', 'unten': '#2e7d32',
         'led': '#1565c0', 'swd': '#8e24aa'}


def pad_xy(d, n):
    fx, fy, _ = PADS[n]
    return d['modul_x'] + fx, d['modul_y'] - fy


def draht(ax, pts, farbe, lw=2.2, ls='-'):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=farbe, lw=lw, ls=ls, solid_capstyle='round', zorder=5)
    for x, y in (pts[0], pts[-1]):
        ax.add_patch(Circle((x, y), 0.28, color=farbe, zorder=6))


def verdrahtung():
    p = G.STANDARD
    d = G.abgeleitet(p)
    fig, ax = plt.subplots(figsize=(11, 11.5), dpi=150)
    cb, cl = d['cav_b'], d['cav_l']
    ax.add_patch(FancyBboxPatch((-cb / 2, -cl / 2), cb, cl, boxstyle='round,pad=0,rounding_size=1.4',
                                fc='#eceff1', ec='#546e7a', lw=1.5))
    # Zelle (unter dem Träger) gestrichelt
    zx, zy = p['zelle_x'], d['zelle_y']
    ax.add_patch(Circle((zx, zy), p['zelle_d'] / 2, fill=False, ls='--', ec='#90a4ae', lw=1.2))
    # Modul
    mx, my, mb, ml = d['modul_x'], d['modul_y'], p['modul_b'], p['modul_l']
    ax.add_patch(Rectangle((mx - mb / 2, my - ml / 2), mb, ml, fc='#cfd8dc', ec='#37474f', lw=1.5))
    ax.add_patch(Rectangle((mx - mb / 2, my + ml / 2 - p['antenne_l']), mb, p['antenne_l'],
                           fc='#fff3e0', ec='#37474f', lw=0.8, hatch='//'))
    ax.text(mx, my + ml / 2 - p['antenne_l'] / 2, 'Antenne (frei lassen)', ha='center',
            va='center', fontsize=8)
    ax.text(mx, my + 0.6, 'E73-2G4M08S1C\nSchirmblech oben', ha='center', va='center',
            fontsize=10, weight='bold')
    for n, (fx, fy, name) in PADS.items():
        x, y = pad_xy(d, n)
        horiz = abs(fx) > 6
        w, h = (1.0, 0.6) if horiz else (0.6, 1.0)
        ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h,
                               fc='#ffd54f' if n in BENUTZT else '#bdbdbd', ec='#5d4037', lw=0.5,
                               zorder=4))
        txt = '%d %s' % (n, name) if n in BENUTZT else str(n)
        fs = 7.5 if n in BENUTZT else 5.5
        if fx < -6:
            ax.text(x + 0.7, y, txt, fontsize=fs, va='center', ha='left', zorder=7)
        elif fx > 6:
            ax.text(x - 0.7, y, txt, fontsize=fs, va='center', ha='right', zorder=7)
        else:
            ax.text(x, y + 0.8, txt, fontsize=fs, va='bottom', ha='center', rotation=90, zorder=7)
    # Taster
    tx = p['taster_x']
    beine = {}
    for name, ty in (('OBEN', p['taster1_y']), ('UNTEN', p['taster2_y'])):
        ax.add_patch(Rectangle((tx - 3, ty - 3), 6, 6, fc='#424242', ec='k', zorder=3))
        ax.add_patch(Circle((tx, ty), 1.75, fc='#616161', ec='k', zorder=3))
        ax.text(tx, ty, 'Taste\n' + name, color='w', ha='center', va='center', fontsize=8, zorder=4)
        s = 1 if ty > 0 else -1
        # Beine nach außen (vom LED weg) a, nach innen (zur LED) b
        beine[name] = {'aussen': (tx + 2.25, ty + s * 4.3), 'innen': (tx + 2.25, ty - s * 4.3),
                       'aussen2': (tx - 2.25, ty + s * 4.3), 'innen2': (tx - 2.25, ty - s * 4.3)}
        for b in beine[name].values():
            ax.add_patch(Rectangle((b[0] - 0.35, min(b[1], ty + (b[1] - ty) * 0.68) - 0.0),
                                   0.7, abs(b[1] - ty) * 0.32, fc='#9e9e9e', ec='k', lw=0.4,
                                   zorder=3))
    # LED und Widerstand
    ly = (p['taster1_y'] + p['taster2_y']) / 2
    ax.add_patch(Circle((tx, ly), 0.9, fc='#ef5350', ec='k', zorder=4))
    ax.text(tx, ly - 1.25, 'LED', ha='center', va='top', fontsize=7.5)
    anode, kathode = (tx + 0.6, ly + 0.4), (tx + 0.6, ly - 0.4)
    # Kondensator unter dem Modul
    cx, cy = mx + 1.3, my - ml / 2 - 2.0
    ax.add_patch(Rectangle((cx - 1.6, cy - 0.8), 3.2, 1.6, fc='#bcaaa4', ec='k', zorder=4))
    ax.text(cx, cy - 1.5, 'C1 100 µF', ha='center', va='top', fontsize=8)
    # Kontaktlaschen aus dem Zellfach
    plus = (zx - d['r_tasche'] + 0.1, d['plus_y'] + p['plus_tasche_l'] / 2 - p['plus_kanal_l'] / 2)
    minus = (d['minus_kanal_x'], d['minus_y'])
    for (x, y), t, f in ((plus, 'Plus-\nlasche', FARBE['plus']), (minus, 'Minus-\nlasche', FARBE['gnd'])):
        ax.add_patch(Rectangle((x - 0.4, y - 1.0), 0.8, 2.0, fc='#c9a227', ec=f, lw=1.5, zorder=4))
    ax.text(plus[0] + 0.9, plus[1] - 1.5, 'Plus-Lasche', fontsize=7.5, color=FARBE['plus'])
    ax.text(minus[0] + 0.5, minus[1] - 3.5, 'Minus-\nLasche', fontsize=7.5, color=FARBE['gnd'],
            ha='right', va='top')

    P = lambda n: pad_xy(d, n)  # noqa: E731
    # Drahtgassen im Spalt zwischen Tastern (rechte Kante -4,7) und Modul (-3,0)
    x_gnd, x_sig, x_plus = -4.45, -3.95, -3.5
    # GND: Pad 5 -> Gasse -> innere Beine beider Taster und LED-Kathode
    g = P(5)
    bo, bu = beine['OBEN']['innen'], beine['UNTEN']['innen']
    draht(ax, [g, (x_gnd, g[1]), (x_gnd, bu[1]), bu], FARBE['gnd'])
    draht(ax, [(x_gnd, bo[1]), bo], FARBE['gnd'], lw=1.6)
    draht(ax, [kathode, (x_gnd, kathode[1])], FARBE['gnd'], lw=1.6)
    # Taste OBEN an Pad 4 (P0.28), Taste UNTEN an Pad 6 (P1.13). Signal und GND an
    # diagonal gegenüberliegenden Beinen: das schaltet sicher, egal welche Beine intern
    # verbunden sind.
    a = beine['OBEN']['aussen2']
    draht(ax, [P(4), (x_sig, P(4)[1]), (x_sig, cl / 2 - 0.4), (a[0], cl / 2 - 0.4), a], FARBE['oben'])
    a = beine['UNTEN']['aussen2']
    draht(ax, [P(6), (x_sig, P(6)[1]), (x_sig, -cl / 2 + 0.4), (a[0], -cl / 2 + 0.4), a],
          FARBE['unten'])
    # LED: Pad 7 (P0.02) -> R1 1 kΩ -> Anode
    draht(ax, [P(7), (anode[0] + 0.3, P(7)[1]), (anode[0] + 0.3, anode[1]), anode], FARBE['led'])
    ax.add_patch(Rectangle((-6.2, P(7)[1] - 0.35), 1.2, 0.7, fc='#90caf9', ec='k', zorder=6))
    ax.text(-5.6, P(7)[1] + 0.5, 'R1 1 kΩ', fontsize=7, ha='center', va='bottom', zorder=7)
    # Plus: Lasche -> unter der LED durch -> Gasse -> unter dem Modul zu VDD (19) und VDDH (23)
    y_p = ly - 2.3
    y_u = P(19)[1] - 1.1
    draht(ax, [plus, (plus[0], y_p), (x_plus, y_p), (x_plus, y_u), (P(23)[0], y_u), P(23)],
          FARBE['plus'])
    draht(ax, [(P(19)[0], y_u), P(19)], FARBE['plus'], lw=1.6)
    draht(ax, [(cx - 1.6, cy), (cx - 2.0, cy), (cx - 2.0, y_u)], FARBE['plus'], lw=1.6)
    # GND: Minus-Lasche und C1− an Pad 21
    y_g = cy - 1.2
    draht(ax, [minus, (minus[0], y_g), (P(21)[0], y_g), P(21)], FARBE['gnd'])
    draht(ax, [(cx + 1.6, cy), (cx + 1.9, cy), (cx + 1.9, y_g)], FARBE['gnd'], lw=1.6)
    # SWD-Adern zum Programmieren (lose Enden im Spalt rechts)
    for n in (37, 39):
        x, y = P(n)
        draht(ax, [(x, y), (x + 1.2, y)], FARBE['swd'], lw=1.4, ls='--')
    ax.text(cb / 2 + 1.3, P(39)[1] + 0.9, 'SWD: ca. 4 cm\nlose Adern', fontsize=7,
            color=FARBE['swd'], ha='right', va='bottom', zorder=8,
            bbox=dict(fc='w', ec='none', alpha=0.85, pad=0.5))
    ax.text(zx, -cl / 2 - 1.2, 'gestrichelter Kreis: CR2032 im Fach darunter (Plus = Becher, '
            'Minus = kleiner Deckel unten)', fontsize=8, ha='center', va='top', color='#607d8b')

    ax.set_xlim(-cb / 2 - 1.5, cb / 2 + 1.5)
    ax.set_ylim(-cl / 2 - 3.5, cl / 2 + 1.5)
    ax.set_aspect('equal')
    ax.set_xticks(range(-11, 12, 1), minor=True)
    ax.grid(alpha=0.25, which='both')
    ax.set_title('Verdrahtung Variante E73: Blick von vorne in das geöffnete Gehäuse (Maße in mm)',
                 fontsize=11)
    leg = [('Plus (Zelle +, VDD, VDDH)', 'plus'), ('GND (Zelle −)', 'gnd'),
           ('Taste OBEN – Pad 4', 'oben'), ('Taste UNTEN – Pad 6', 'unten'),
           ('LED – Pad 7 über 1 kΩ', 'led'), ('SWD (nur Programmieren)', 'swd')]
    for i, (t, k) in enumerate(leg):
        ax.plot([], [], color=FARBE[k], lw=3, label=t)
    ax.legend(loc='lower center', ncol=3, fontsize=8, bbox_to_anchor=(0.5, -0.02), frameon=False)
    fig.tight_layout()
    for ext in ('svg', 'png'):
        fig.savefig(os.path.join(AUS, 'verdrahtung.' + ext))
    plt.close(fig)


def schaltplan():
    fig, ax = plt.subplots(figsize=(11, 6.5), dpi=150)
    ax.set_xlim(0, 110)
    ax.set_ylim(0, 65)
    ax.axis('off')

    def box(x, y, w, h, t, fc='#eceff1'):
        ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec='k', lw=1.2))
        ax.text(x + w / 2, y + h / 2, t, ha='center', va='center', fontsize=9)

    def linie(pts, f='k', lw=1.4):
        xs, ys = zip(*pts)
        ax.plot(xs, ys, color=f, lw=lw)

    def punkt(x, y):
        ax.add_patch(Circle((x, y), 0.6, color='k'))

    def masse(x, y):
        linie([(x, y), (x, y - 2)])
        linie([(x - 2, y - 2), (x + 2, y - 2)])
        linie([(x - 1.2, y - 2.8), (x + 1.2, y - 2.8)])
        linie([(x - 0.5, y - 3.6), (x + 0.5, y - 3.6)])

    # Modul
    box(40, 12, 30, 42, '', fc='#cfd8dc')
    ax.text(55, 50.5, 'U1  E73-2G4M08S1C\n(nRF52840)', ha='center', va='center', fontsize=10,
            weight='bold')
    links = [(44, 'Pad 4  P0.28'), (38, 'Pad 6  P1.13'), (32, 'Pad 7  P0.02'), (20, 'Pad 5  GND')]
    for y, t in links:
        ax.text(41, y, t, fontsize=8.5, va='center')
    rechts = [(44, 'VDD  Pad 19'), (40, 'VDDH  Pad 23'), (30, 'SWDIO  Pad 37'),
              (26, 'SWDCLK  Pad 39'), (16, 'GND  Pad 21')]
    for y, t in rechts:
        ax.text(69, y, t, fontsize=8.5, va='center', ha='right')
    # Taster
    for y, n, t in ((44, 'SW1', 'OBEN = Punkt links'), (38, 'SW2', 'UNTEN = Punkt rechts')):
        linie([(40, y), (26, y)])
        linie([(26, y), (24, y + 1.6)])
        linie([(23.5, y), (18, y)])
        ax.text(25, y + 2.6, '%s  %s' % (n, t), fontsize=8, ha='center')
        linie([(18, y), (18, 20)])
    # LED
    linie([(40, 32), (34, 32)])
    box(29, 31, 5, 2, 'R1 1k', fc='#bbdefb')
    linie([(29, 32), (12, 32), (12, 29)])
    ax.add_patch(plt.Polygon([(10.5, 29), (13.5, 29), (12, 26.6)], fc='#ef5350', ec='k'))
    linie([(10.5, 26.6), (13.5, 26.6)])
    ax.text(14.5, 27.8, 'D1 LED rot', fontsize=8)
    linie([(12, 26.6), (12, 20)])
    linie([(40, 20), (12, 20)])
    punkt(18, 20)
    masse(26, 20)
    # Versorgung
    linie([(70, 44), (84, 44)])
    linie([(70, 40), (78, 40), (78, 44)])
    punkt(78, 44)
    linie([(84, 44), (96, 44), (96, 36)])
    linie([(93, 36), (99, 36)])
    linie([(94.2, 34.6), (97.8, 34.6)])
    linie([(96, 34.6), (96, 16)])
    ax.text(100, 35, 'BT1 CR2032\n(Messingkontakte\nim Gehäuse)', fontsize=8, va='center')
    linie([(84, 44), (84, 31)])
    punkt(84, 44)
    linie([(82, 31), (86, 31)])
    linie([(82, 29.6), (86, 29.6)])
    linie([(84, 29.6), (84, 16)])
    ax.text(87, 30.3, 'C1 100 µF\n6,3 V X5R', fontsize=8, va='center')
    linie([(70, 16), (96, 16)])
    punkt(84, 16)
    masse(78, 16)
    # SWD
    for y in (30, 26):
        linie([(70, y), (76, y)], f='#8e24aa')
        ax.add_patch(Circle((76.6, y), 0.6, fill=False, ec='#8e24aa'))
    ax.text(76.6, 23.2, 'nur zum Programmieren', fontsize=7.5, color='#8e24aa', va='center', ha='center')
    ax.text(55, 4, 'Keine Diode, kein Regler: Die Zelle versorgt VDD und VDDH direkt (Normalbetrieb '
            'des nRF52840).\nNicht angeschlossen: DCCH, VBUS, D+/D−, XL1/XL2 (kein Quarz, Firmware '
            'nutzt den RC-Oszillator), RESET.', ha='center', fontsize=8.5)
    ax.set_title('Schaltplan Satzball-Fernbedienung, Variante E73', fontsize=12)
    fig.tight_layout()
    for ext in ('svg', 'png'):
        fig.savefig(os.path.join(AUS, 'schaltplan.' + ext))
    plt.close(fig)


if __name__ == '__main__':
    verdrahtung()
    schaltplan()
    print('geschrieben nach', AUS)
