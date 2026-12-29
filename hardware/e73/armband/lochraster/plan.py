#!/usr/bin/env python3
"""Belegungsplan Lochraster für das Uhr-Gehäuse: prüft die Verdrahtung und zeichnet lochraster-plan.pdf/.png.

Koordinaten in mm wie im Gehäuse (x nach rechts, y nach oben, Draufsicht).
Löcher heißen wie auf dem Plan: Spalte A–G (links nach rechts), Reihe 1–10 (oben nach unten).
"""
import math
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle, Polygon, Rectangle

HIER = os.path.dirname(os.path.abspath(__file__))
SP = {c: -1.81 + 2.54 * i for i, c in enumerate('ABCDEFG')}
RE = {n: 11.43 - 2.54 * (n - 1) for n in range(1, 11)}
ZELLE, KERBE_R = (-3.7, 0.0), 10.4
RING, BOHR, ZUSATZ_D = 1.9, 1.0, 1.2
ZUSATZ = (9.62, 7.62)                       # zusätzliches Loch zwischen E2, F2, E3, F3
FARBE = {'GND': '#222222', 'VBAT': '#d02020', 'TASTE_OBEN': '#1f77d0', 'TASTE_UNTEN': '#109050',
         'LED_R': '#c07000', 'LED_A': '#8a5a00', 'SWDIO': '#8030a0', 'SWDCLK': '#d050a0'}


def loch(name):
    return SP[name[0]], RE[int(name[1:])]


# Modulpads (E73 quer, Antenne rechts): Mitte (5,7 | 0)
def pad(n):
    if n <= 10:
        return 5.7 + 5.03 - 1.27 * (n - 1), 6.5
    if n >= 26:
        y = {26: 6.4, 27: 5.13, 29: 3.86, 31: 2.59, 33: 1.32, 35: 0.05, 37: -1.22, 39: -2.49, 41: -3.76, 43: -5.03}[n]
        return 5.7 - y, -6.5
    return -3.3, -{11: -4.44, 13: -3.17, 15: -1.9, 17: -0.63, 19: 0.64, 21: 1.91, 23: 3.18, 25: 4.45}[n]


# Bauteilanschlüsse auf Lötringen
TEILE = {
    ('SW1', 'GND'): ['C1', 'E1'], ('SW1', 'TASTE_OBEN'): ['C2', 'E2'],
    ('SW2', 'TASTE_UNTEN'): ['C9', 'E9'], ('SW2', 'GND'): ['C10', 'E10'],
    ('D1 Kathode', 'GND'): ['F1'], ('D1 Anode', 'LED_A'): ['F2'],
    ('R1', 'LED_A'): ['F2'], ('R1 ', 'LED_R'): ['G2'],
    ('C1', 'VBAT'): ['A1'], ('C1 ', 'GND'): ['B1'],
    ('Plusfeder', 'VBAT'): ['A1'], ('Minusfeder', 'GND'): ['B10'],
    ('Messpunkt SWDIO', 'SWDIO'): ['F9'], ('Messpunkt SWDCLK', 'SWDCLK'): ['G9'],
}
MODUL = {4: 'TASTE_OBEN', 5: 'GND', 6: 'TASTE_UNTEN', 7: 'LED_R', 19: 'VBAT', 23: 'VBAT', 37: 'SWDIO', 39: 'SWDCLK'}
# (Nr, Netz, Start, Ende, Seite, blank?, Weg)
DRAHT = [
    (1, 'GND', 'B1', 'F1', 'unten', True, []),
    (2, 'GND', 'B10', 'E10', 'unten', True, []),
    (3, 'GND', 'E1', 'E10', 'unten', False, [(9.45, 10.5), (9.45, -10.5)]),
    (4, 'TASTE_OBEN', 4, 'E2', 'oben', False, [(6.92, 7.0)]),
    (5, 'GND', 5, 'F1', 'oben', False, [(5.65, 7.15), (9.75, 7.15), (9.75, 10.6)]),
    (6, 'TASTE_UNTEN', 6, 'E9', 'beide', False, [(4.38, 7.3), (9.62, 7.3), ZUSATZ, (9.85, 6.5), (9.85, -7.4)]),
    (7, 'LED_R', 7, 'G2', 'oben', False, [(3.11, 7.45), (13.43, 7.45)]),
    (8, 'VBAT', 19, 'A1', 'oben', False, [(-3.9, -0.64), (-3.9, 10.3)]),
    (9, 'VBAT', 23, 19, 'oben', False, [(-3.9, -3.18), (-3.9, -0.64)]),
    (10, 'SWDIO', 37, 'F9', 'oben', False, [(6.92, -7.2), (9.9, -7.4)]),
    (11, 'SWDCLK', 39, 'G9', 'oben', False, [(8.19, -7.0), (12.0, -7.0)]),
]

ZWISCHEN = {1: ['C1', 'E1'], 2: ['C10']}


def pruefen():
    fehler, netz = [], {}
    for (teil, n), ls in TEILE.items():
        for l in ls:
            if netz.setdefault(l, n) != n:
                fehler.append('%s: %s trifft auf %s' % (l, n, netz[l]))
            x, y = loch(l)
            if math.hypot(x - ZELLE[0], y - ZELLE[1]) < KERBE_R + RING / 2 - 0.1:
                fehler.append(l + ' wird vom Ausschnitt angeschnitten')
    eltern = {}

    def find(a):
        eltern.setdefault(a, a)
        return a if eltern[a] == a else find(eltern[a])
    for (teil, n), ls in TEILE.items():
        for l in ls:
            eltern[find(l)] = find(ls[0])
    for nr, n, a, e, *_ in DRAHT:
        for p in (a, e):
            soll = MODUL[p] if isinstance(p, int) else netz.get(p)
            if soll != n:
                fehler.append('Draht %d: %s ist %s statt %s' % (nr, p, soll, n))
        eltern[find(a)] = find(e)
        for p in ZWISCHEN.get(nr, []):         # blanker Draht, unterwegs angelötet
            if netz.get(p) != n:
                fehler.append('Draht %d: %s gehört nicht zu %s' % (nr, p, n))
            eltern[find(p)] = find(e)
    punkte = {}
    for k, n in list(netz.items()) + list(MODUL.items()):
        punkte.setdefault(n, set()).add(find(k))
    for n, gruppen in punkte.items():
        if len(gruppen) != 1:
            fehler.append('%s ist nicht durchgehend verbunden' % n)
    wurzeln = [next(iter(g)) for g in punkte.values()]
    if len(set(wurzeln)) != len(wurzeln):
        fehler.append('zwei Netze sind verbunden')
    # blanke Drähte: Abstand zu Ringen anderer Netze
    for nr, n, a, e, seite, blank, weg in DRAHT:
        pts = [pad(p) if isinstance(p, int) else loch(p) for p in (a,)] + weg + [pad(e) if isinstance(e, int) else loch(e)]
        for l, ln in netz.items():
            if blank and ln != n and abst(loch(l), pts) < RING / 2 + 0.25 + 0.2:
                fehler.append('Draht %d blank zu nah an %s' % (nr, l))
        if seite in ('unten', 'beide'):       # der Zellring im Boden lässt unter der Platine nur 0,1 mm
            teil = pts if seite == 'unten' else pts[pts.index(ZUSATZ):]
            if abst(ZELLE, teil) < 11.2:
                fehler.append('Draht %d liegt über dem Zellring' % nr)
            for s in ((4.54, 10.16), (7.08, 10.16), (4.54, -10.16), (7.08, -10.16), (12.16, 7.62), (12.16, -7.62)):
                if abst(s, teil) < 0.7 + 0.3:
                    fehler.append('Draht %d liegt auf einer Auflage' % nr)
    for l in netz:
        if 'F' <= l[0] and abs(loch(l)[1]) < 7.3:
            fehler.append(l + ' unter der Antenne belegt')
    for c in 'EF':
        for r in (2, 3):
            if math.hypot(SP[c] - ZUSATZ[0], RE[r] - ZUSATZ[1]) < RING / 2 + ZUSATZ_D / 2 + 0.15:
                fehler.append('Zusatzloch zu nah an %s%d' % (c, r))
    return fehler


def abst(p, pts):
    m = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        l2 = (bx - ax) ** 2 + (by - ay) ** 2 or 1e-9
        t = max(0, min(1, ((p[0] - ax) * (bx - ax) + (p[1] - ay) * (by - ay)) / l2))
        m = min(m, math.hypot(p[0] - ax - t * (bx - ax), p[1] - ay - t * (by - ay)))
    return m


def umriss():
    x0, x1, y1, r = -3.08, 14.70, 12.70, 2.7
    p = [(x0, y1)]
    p += [(x1 - r + r * math.sin(math.radians(a)), y1 - r + r * math.cos(math.radians(a))) for a in range(0, 91, 6)]
    p += [(x1 - r + r * math.cos(math.radians(a)), -y1 + r - r * math.sin(math.radians(a))) for a in range(0, 91, 6)]
    p += [(x0, -y1)]
    w = math.degrees(math.acos((x0 - ZELLE[0]) / KERBE_R))
    p += [(ZELLE[0] + KERBE_R * math.cos(math.radians(a)), KERBE_R * math.sin(math.radians(a)))
          for a in [-w + 2 * w * k / 60 for k in range(61)]]
    return p


def zeichne(ax, seite, schablone=False):
    s = -1 if seite == 'unten' else 1          # Unterseite so, wie man sie umgedreht sieht
    T = lambda p: (s * p[0], p[1])
    ax.add_patch(Polygon([T(p) for p in umriss()], fc='#f4ecd6', ec='k', lw=1.2))
    for c, x in SP.items():
        for r, y in RE.items():
            if math.hypot(x - ZELLE[0], y) < KERBE_R + BOHR / 2:
                continue
            weg = c in 'FG' and abs(y) < 7
            if not schablone:
                ax.add_patch(Circle(T((x, y)), RING / 2, fc='none' if weg else '#e0b050', ec='#999' if weg else '#8a6a20', lw=0.6, ls=':' if weg else '-'))
            ax.add_patch(Circle(T((x, y)), BOHR / 2, fc='white', ec='k', lw=0.4))
    ax.add_patch(Circle(T(ZUSATZ), ZUSATZ_D / 2, fc='white', ec='#109050', lw=1.6))
    if schablone:
        return
    ax.add_patch(Circle(T(ZELLE), 10, fill=False, ls='--', ec='#888'))
    for c, x in SP.items():
        ax.text(s * x, 13.5, c, ha='center', va='center', fontsize=10, weight='bold')
    for r, y in RE.items():
        ax.text(s * 15.8, y, str(r), ha='center', va='center', fontsize=10, weight='bold')
    if seite == 'oben':
        ax.add_patch(Rectangle((-3.3, -6.5), 18, 13, fc='#c8ccd0b0', ec='k', lw=1))
        ax.add_patch(Rectangle((11.3, -6.5), 3.4, 13, fc='#ffffff90', ec='k', lw=0.5, ls=':'))
        ax.text(13, 0, 'Antenne', rotation=90, ha='center', va='center', fontsize=9)
        ax.text(4.6, 0, 'E73-2G4M08S1C\n(Schirmblech oben,\nKapton darunter)', ha='center', va='center', fontsize=9)
        for n in list(range(1, 11)) + [19, 21, 23, 37, 39]:
            x, y = pad(n)
            ax.add_patch(Rectangle((x - 0.4, y - 0.4), 0.8, 0.8, fc=FARBE.get(MODUL.get(n), '#ddd'), ec='k', lw=0.4, zorder=6))
            if n in MODUL or n == 1:
                dx, dy = (0, -0.9) if y > 6 else (0, 0.9) if y < -6 else (0.9, 0)
                ax.text(x + dx, y + dy, str(n), ha='center', va='center', fontsize=7.5, zorder=7)
        for m, t in (((5.81, 10.16), 'Taste oben'), ((5.81, -10.16), 'Taste unten')):
            ax.add_patch(Rectangle((m[0] - 2.55, m[1] - 2.55), 5.1, 5.1, fc='#55555590', ec='k', zorder=3))
            for a in (-3.1, 3.1):
                for b in (-1.85, 1.85):
                    ax.add_patch(Rectangle((m[0] + a - 0.55, m[1] + b - 0.35), 1.1, 0.7, fc='#bbb', ec='k', lw=0.5, zorder=3))
            ax.text(*m, t, color='w', ha='center', va='center', fontsize=8.5, zorder=8)
        for x, y, b, h, t in ((10.89, 10.16, 1.25, 2, 'LED'), (12.16, 8.65, 2, 1.25, '1k'), (-0.54, 11.5, 3.2, 1.6, '100µ')):
            ax.add_patch(Rectangle((x - b / 2, y - h / 2), b, h, fc='#ffe0d0', ec='k', zorder=5))
            ax.text(x, y, t, ha='center', va='center', fontsize=7, zorder=8, rotation=90 if t == 'LED' else 0)
        ax.text(12.3, 11.0, 'Kathode\noben', fontsize=7, va='center', bbox=dict(fc='w', ec='none', pad=0.5), zorder=8)
        ax.plot([-1.81, -2.6, -5.2], [11.43, 9.6, 6.0], color='#c08a20', lw=9, alpha=0.6, zorder=2)
        ax.text(-6.2, 7.6, 'Plusfeder\nauf die Zelle', fontsize=8, ha='right', va='center')
    else:
        ax.plot([-0.73, -0.45, 4.2], [-11.43, -10.4, 2.5], color='#c08a20', lw=14, alpha=0.5, zorder=2)
        ax.text(6.2, -2.0, 'Minusfeder\nunter die Zelle\n(bis 3 mm nach dem\nZellrand mit Kapton)', fontsize=8, ha='left', va='center')
    for nr, n, a, e, wo, blank, weg in DRAHT:
        pts = [pad(a) if isinstance(a, int) else loch(a)] + weg + [pad(e) if isinstance(e, int) else loch(e)]
        if wo == 'beide':
            i = pts.index(ZUSATZ)
            pts = pts[:i + 1] if seite == 'oben' else pts[i:]
        elif wo != seite:
            continue
        q = [T(p) for p in pts]
        ax.plot([p[0] for p in q], [p[1] for p in q], color=FARBE[n], lw=3.4 if blank else 2, zorder=9, solid_capstyle='round')
        k = max(range(len(q) - 1), key=lambda j: math.dist(q[j], q[j + 1]))
        f = 0.35 if nr in (3, 6, 8) else 0.62
        m = [q[k][j] + (q[k + 1][j] - q[k][j]) * f for j in (0, 1)]
        ax.text(*m, str(nr), color='w', fontsize=7.5, ha='center', va='center', zorder=10,
                bbox=dict(boxstyle='circle,pad=0.2', fc=FARBE[n], ec='w', lw=0.5))
    for l, t in (('F9', 'IO'), ('G9', 'CLK')):
        x, y = loch(l)
        ax.text(s * x, y - 1.4, t, fontsize=8.5, ha='center', va='center', color=FARBE['SWDIO'], weight='bold')


SCHRITTE = """Reihenfolge

1.  Doppelseitige, durchkontaktierte Lochrasterplatte (2,54 mm, höchstens 1,65 mm dick) auf 7 × 10 Löcher
    sägen. Schablone (unten, 100 %) aufkleben, runden Ausschnitt und Ecken feilen. Zusatzloch 1,2 mm bohren.
2.  Kupferringe F3–F8 und G3–G8 auf beiden Seiten entfernen (Antenne). Kanten am Ausschnitt entgraten, dort
    keine Kupferreste stehen lassen.
3.  Unterseite: Drähte 1 (an B1, C1, E1, F1) und 2 (an B10, C10, E10) blank 0,4 mm, Draht 3 isoliert.
    Lötstellen flach, höchstens 0,8 mm hoch.
4.  Taster, LED (Kathode an F1), 1 kΩ und 100 µF von oben auf die Ringe löten.
5.  Kaptonband 20 × 15 mm unter das Modul kleben, sonst schließen die Ringe die Modulpads kurz. Modul mit
    dünnem Klebeband fixieren, Pad 1 oben rechts, Antenne zum rechten Rand.
6.  Drähte 4–11 aus Kupferlackdraht 0,2 mm. Draht 6 geht durch das Zusatzloch nach unten.
7.  Plusfeder (Messing 0,2 mm, 1,5 × 12 mm) oben an A1, Ende nach unten auf die Zelle gebogen. Minusfeder
    (Messing 0,2 mm, 3 × 18 mm) unten an B10, liegt in der Nut im Boden.
    WICHTIG: Rand und Außenseite der Zelle sind PLUS. Minusfeder bis 3 mm hinter den Zellrand mit Kapton
    isolieren, sonst ist die Zelle kurzgeschlossen.
8.  Vor dem Einlegen der Zelle messen: A1 gegen B1 kein Durchgang; Taste oben schließt E2 gegen E1,
    Taste unten E9 gegen E10.
9.  Programmieren bei offenem Bodendeckel von unten: F9 = SWDIO, G9 = SWDCLK, B1 = GND, A1 = 3 V.

Pad-Nummern bitte vor dem Löten am gelieferten Modul mit dem Ebyte-Datenblatt vergleichen."""


def main():
    f = pruefen()
    print('Verdrahtung:', f or 'in Ordnung')
    fig, axs = plt.subplots(1, 2, figsize=(11.69, 7.2))
    for ax, seite, t in ((axs[0], 'oben', 'Oberseite'), (axs[1], 'unten', 'Unterseite (Platine umgedreht)')):
        zeichne(ax, seite)
        ax.set_aspect('equal')
        ax.set_xlim(*((-14.3, 16.8) if seite == 'oben' else (-16.8, 14.3)))
        ax.set_ylim(-13.6, 14.5)
        ax.axis('off')
        ax.set_title(t, fontsize=13)
    fig.suptitle('Satzball Uhr-Gehäuse: Lochraster 7 × 10 (17,8 × 25,4 mm)', fontsize=15)
    fig.legend(handles=[plt.Line2D([], [], color=c, lw=3, label=n) for n, c in FARBE.items()], loc='lower center', ncol=8, fontsize=9)
    fig.tight_layout(rect=(0, 0.05, 1, 0.97))
    fig2 = plt.figure(figsize=(8.27, 11.69))
    fig2.text(0.07, 0.95, 'Aufbau Lochraster', fontsize=16, weight='bold')
    fig2.text(0.07, 0.92, SCHRITTE, fontsize=9.3, va='top', linespacing=1.5)
    b, h = 40 / 210, 30 / 297
    ax = fig2.add_axes([0.07, 0.1, b, h])
    zeichne(ax, 'oben', schablone=True)
    ax.set_xlim(-20, 20)
    ax.set_ylim(-15, 15)
    ax.axis('off')
    fig2.text(0.07, 0.215, 'Sägeschablone 1:1 (Oberseite). Kontrolle: Linie = 20 mm', fontsize=9.3)
    ax.plot([-10, 10], [-14.5, -14.5], 'k', lw=1)
    with PdfPages(os.path.join(HIER, 'lochraster-plan.pdf')) as pdf:
        fig.savefig(pdf, format='pdf')
        fig2.savefig(pdf, format='pdf')
    fig.savefig(os.path.join(HIER, 'lochraster-plan.png'), dpi=150)
    fig2.savefig('/tmp/seite2.png', dpi=90)
    return bool(f)


if __name__ == '__main__':
    raise SystemExit(main())
