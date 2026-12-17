#!/usr/bin/env python3
"""Zeichnet den Lochraster-Aufbauplan (Oberseite und gespiegelte Unterseite) als SVG.
Spalten A-L (links nach rechts in Draufsicht), Reihen 1-13 (oben nach unten). USB-C rechts.
Knopfzelle CR2032 in der Halteklammer auf der Unterseite."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'aufbau')
COLS, ROWS, P, S = 12, 13, 2.54, 12  # S = Pixel pro mm
CELL = (16.51, 13.97)              # Zellmitte (Unterseite)
XIAO = (7, 3)                      # Mittelloch des XIAO
XBOT = ['D7', 'D8', 'D9', 'D10', '3V3', 'GND', '5V']     # Randkontakte unten, Spalten E-K
SWITCHES = [((0, 0), 'OBEN'), ((0, 10), 'UNTEN')]       # Pad 1 (die beiden Beine liegen in Spalte A)
D1 = ((8, 12), (11, 12))           # Kathode, Anode
C1 = ((10, 11), (9, 11))           # 3V3, GND
NEG = (6, 7)                       # Draht vom Minusblech nach oben
PINS = [(CELL[0] - 12.3, CELL[1] + 5.67), (CELL[0] + 12.3, CELL[1] + 5.67)]
COL = {'TASTE_OBEN': '#1f6fd1', 'TASTE_UNTEN': '#d1421f', 'GND': '#222', '3V3': '#2a9d4b', 'VZELLE': '#c47f00'}
TOP = [('TASTE_OBEN', [(4, 6), (4, 7), (2, 7), (1, 6)]),
       ('TASTE_UNTEN', [(5, 6), (5, 12)]),
       ('GND', [(9, 6), (9, 11)]),
       ('GND', [(6, 7), (6, 11)]),
       ('3V3', [(8, 6), (8, 12)]),
       ('VZELLE', [(11, 12), (11, 9), 'PIN_R'])]
BOTTOM = [('TASTE_OBEN', [(1, 6), (1, 0), (0, 0)]),
          ('GND', [(0, 2), (0, 11), (9, 11)]),
          ('TASTE_UNTEN', [(5, 12), (0, 12)]),
          ('3V3', [(8, 12), (10, 12), (10, 11)])]
SOLDER = {(0, 0), (0, 2), (0, 10), (0, 12), (1, 6), (6, 11), (5, 12), NEG} | set(D1) | set(C1)

def panel(ox, oy, mirror, title):
    W, H = COLS*P, ROWS*P
    X = lambda v: ox + S*((W - v) if mirror else v)
    Y = lambda v: oy + S*v
    hx = lambda c: X(P/2 + P*c); hy = lambda r: Y(P/2 + P*r)
    def pt(h):
        if h == 'PIN_R': return X(PINS[1][0]), Y(PINS[1][1])
        return hx(h[0]), hy(h[1])
    o = [f'<text x="{ox + S*W/2}" y="{oy - 32}" text-anchor="middle" font-size="16" font-weight="bold">{title}</text>',
         f'<rect x="{ox}" y="{oy}" width="{S*W}" height="{S*H}" fill="#e9d7a8" stroke="#8a6d2c" stroke-width="2"/>']
    for c in range(COLS):
        o.append(f'<text x="{hx(c)}" y="{oy - 8}" text-anchor="middle" font-size="12" fill="#555">{chr(65+c)}</text>')
    for r in range(ROWS):
        tx = ox - 13 if not mirror else ox + S*W + 13
        o.append(f'<text x="{tx}" y="{hy(r) + 4}" text-anchor="middle" font-size="11" fill="#555">{r+1}</text>')
    for c in range(COLS):
        for r in range(ROWS):
            o.append(f'<circle cx="{hx(c)}" cy="{hy(r)}" r="{S*0.9}" fill="#c9a55a"/><circle cx="{hx(c)}" cy="{hy(r)}" r="{S*0.45}" fill="#fff"/>')
    mark = lambda c, r, col='#e8c34a': f'<circle cx="{hx(c)}" cy="{hy(r)}" r="{S*0.7}" fill="{col}" stroke="#000"/>'
    ccx, ccy = CELL
    wires = lambda lst, w, dash='': [f'<polyline points="{" ".join(f"{a},{b}" for a, b in map(pt, hs))}" fill="none" stroke="{COL[n]}" stroke-width="{S*w}" stroke-linecap="round" stroke-linejoin="round" opacity="0.92"{dash}/>' for n, hs in lst]
    if not mirror:
        o.append(f'<circle cx="{X(ccx)}" cy="{Y(ccy)}" r="{S*10}" fill="none" stroke="#888" stroke-dasharray="6 4" stroke-width="1.5"/>')
        o.append(f'<text x="{X(ccx - 6)}" y="{Y(ccy + 8.6)}" font-size="9" fill="#777">Zelle (unten)</text>')
        for (c, r), lab in SWITCHES:
            cx, cy = P/2 + P*c + 3.81, P/2 + P*r + 2.54
            o.append(f'<rect x="{X(cx-3)}" y="{Y(cy-3)}" width="{S*6}" height="{S*6}" fill="#333" fill-opacity="0.85" rx="2"/>')
            o.append(f'<circle cx="{X(cx)}" cy="{Y(cy)}" r="{S*1.75}" fill="#666"/>')
            o.append(f'<text x="{X(cx)}" y="{Y(cy)+4}" text-anchor="middle" font-size="9" fill="#fff">{lab}</text>')
            o += [mark(c, r), mark(c, r + 2)]
        cx, cy = P/2 + P*XIAO[0], P/2 + P*XIAO[1]
        o.append(f'<rect x="{X(cx-10.5)}" y="{Y(cy-8.9)}" width="{S*21}" height="{S*17.8}" fill="#1d5c3a" fill-opacity="0.6" stroke="#1d5c3a" stroke-width="2" rx="5"/>')
        o.append(f'<rect x="{X(cx+7.3)}" y="{Y(cy-4.47)}" width="{S*3.5}" height="{S*8.94}" fill="#bbb" stroke="#666" rx="3"/>')
        o.append(f'<text x="{X(cx+9.0)}" y="{Y(cy)+4}" text-anchor="middle" font-size="9" transform="rotate(90 {X(cx+9.0)} {Y(cy)})">USB-C</text>')
        o.append(f'<text x="{X(cx-1.5)}" y="{Y(cy-1)}" text-anchor="middle" font-size="11" fill="#fff">XIAO (flach geklebt)</text>')
        for i, n in enumerate(XBOT):
            c = XIAO[0] - 3 + i
            o.append(f'<rect x="{hx(c)-6}" y="{Y(cy+8.9)-9}" width="12" height="9" fill="#d4af37" stroke="#000"/>'
                     f'<text x="{hx(c)}" y="{Y(cy+8.9)-12}" text-anchor="middle" font-size="8" fill="#fff">{n}</text>')
        (kc, kr), (ac, ar) = D1
        o.append(f'<rect x="{hx(kc)+5}" y="{hy(kr)-5}" width="{hx(ac)-hx(kc)-10}" height="10" fill="#7a1f1f" rx="4"/><rect x="{hx(kc)+6}" y="{hy(kr)-5}" width="3" height="10" fill="#ddd"/>')
        o.append(f'<text x="{hx(kc+1.2)}" y="{hy(kr)-8}" font-size="8">D1</text>')
        (pc, pr), (gc, gr) = C1
        o.append(f'<rect x="{hx(gc)-2}" y="{hy(gr)-4}" width="{hx(pc)-hx(gc)+4}" height="8" fill="#b48a5a" stroke="#000"/>')
        o.append(f'<text x="{hx(gc+0.6)}" y="{hy(gr)-8}" font-size="8">C1</text>')
        o += wires(TOP, 0.35, ' stroke-dasharray="1 0"')
        o += [mark(*D1[0], '#f39'), mark(*D1[1], '#f39'), mark(*C1[0], '#f39'), mark(*C1[1], '#f39'), mark(*NEG, '#b87333')]
        for x, y in PINS:
            o.append(f'<circle cx="{X(x)}" cy="{Y(y)}" r="{S*1.0}" fill="#f90" stroke="#000"/>')
    else:
        o.append(f'<rect x="{X(ccx+11.55)}" y="{Y(ccy-13.15)}" width="{S*23.1}" height="{S*26.3}" fill="#ddd" fill-opacity="0.45" stroke="#777" stroke-dasharray="5 3" rx="8"/>')
        o.append(f'<circle cx="{X(ccx)}" cy="{Y(ccy)}" r="{S*10}" fill="#c8c8c8" fill-opacity="0.85" stroke="#555" stroke-width="2"/>')
        o.append(f'<rect x="{X(ccx+2.5)}" y="{Y(ccy-2.5)}" width="{S*5}" height="{S*5}" fill="#b87333" stroke="#000"/>')
        o.append(f'<rect x="{X(ccx+1)}" y="{Y(ccy+2.5)}" width="{S*2}" height="{S*3.6}" fill="#b87333" stroke="#000"/>')
        o.append(f'<text x="{X(ccx)}" y="{Y(ccy-4)}" text-anchor="middle" font-size="11">CR2032 im Halter BT1</text>')
        o.append(f'<text x="{X(ccx)}" y="{Y(ccy-6)}" text-anchor="middle" font-size="9">Minusblech 5×5 mit Lasche</text>')
        o.append(f'<text x="{X(ccx)}" y="{Y(ccy-10.6)}" text-anchor="middle" font-size="10" fill="#c00">↑ Zelle nach oben herausschieben</text>')
        o += [mark(c, r, '#aaa') for c, r in SOLDER]
        o += wires(BOTTOM, 0.5)
        for x, y in PINS:
            o.append(f'<circle cx="{X(x)}" cy="{Y(y)}" r="{S*1.0}" fill="#f90" stroke="#000"/>')
    return '\n'.join(o)

W, H = COLS*P*S, ROWS*P*S
legend = [('TASTE_OBEN', 'TASTE_OBEN: Randkontakt D7 – E8 – C8 – B7 (oben, isoliert) · B7 – B1 – A1 (SW1) unten'),
          ('TASTE_UNTEN', 'TASTE_UNTEN: Randkontakt D8 – F13 (oben, isoliert) · F13 – A13 (SW2) unten'),
          ('GND', 'GND: Randkontakt GND – J12 (C1) oben · Minusblech G8 – G12 oben · A3 (SW1) – A12 – J12 unten, A11 (SW2) liegt darauf'),
          ('3V3', '3V3: Randkontakt 3V3 – I13 (D1 Kathode) oben · I13 – K13 – K12 (C1) unten'),
          ('VZELLE', 'Zelle +: L13 (D1 Anode) – L10 – rechter Halter-Pin (oben)')]
leg = []
y0 = 60 + H + 36
for i, (n, t) in enumerate(legend):
    y = y0 + i*20
    leg.append(f'<line x1="30" y1="{y-4}" x2="60" y2="{y-4}" stroke="{COL[n]}" stroke-width="7"/><text x="70" y="{y}" font-size="12">{t}</text>')
notes = ['Oberseite: Linien = isolierte Drähte (z. B. Kupferlackdraht), an den Randkontakten des XIAO angelötet. Unterseite: blanke Brücken.',
         'Orange: Halter-Pins (eigene Bohrungen 2,1 mm, siehe README). Unter der Zelle und auf dem Weg nach oben liegt unten nichts außer dem Minusblech.',
         'Taster: nur die zwei Beine der linken Seite einlöten (Spalte A), die anderen beiden vorher abknipsen.']
for i, t in enumerate(notes):
    leg.append(f'<text x="30" y="{y0 + (5+i)*20}" font-size="11" fill="#555">{t}</text>')
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{max(2*W + 260, 1040)}" height="{H + 270}" font-family="Helvetica, Arial, sans-serif">
<rect width="100%" height="100%" fill="#fff"/>
{panel(50, 60, False, 'Oberseite (Bestückung)')}
{panel(W + 190, 60, True, 'Unterseite (Lötseite, Knopfzelle), gespiegelt')}
{chr(10).join(leg)}
</svg>'''
open(os.path.join(OUT, 'aufbauplan.svg'), 'w').write(svg)
print('ok')
