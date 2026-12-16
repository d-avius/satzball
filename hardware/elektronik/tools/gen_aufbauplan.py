#!/usr/bin/env python3
"""Zeichnet den Lochraster-Aufbauplan (Oberseite und gespiegelte Unterseite) als SVG.
Spalten A-I (links nach rechts in Draufsicht), Reihen 1-19 (oben nach unten). USB-C rechts."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'aufbau')
COLS, ROWS, P, S = 11, 28, 2.54, 11  # S = Pixel pro mm
CELL = (13.97, 57.74)
def name(c, r): return f'{chr(65+c)}{r+1}'

SWITCHES = [((5, 1.5), 'OBEN', [(4, 0), (6, 0), (4, 3), (6, 3)]),
            ((5, 14.5), 'UNTEN', [(4, 13), (6, 13), (4, 16), (6, 16)])]
XTOP = ['D6', 'D5', 'D4', 'D3', 'D2', 'D1', 'D0']        # Reihe 6, Spalten D-J
XBOT = ['D7', 'D8', 'D9', 'D10', '3V3', 'GND', '5V']     # Reihe 12, Spalten D-J
MOUNT = [(0, 1), (10, 1), (0, 13)]
BRIDGES = [
    ('TASTE_OBEN', '#1f6fd1', [(6, 3), (6, 4), (7, 4), (7, 5)]),
    ('TASTE_UNTEN', '#d1421f', [(4, 13), (4, 12), (5, 12), (5, 11)]),
    ('GND', '#222', [(4, 3), (1, 3), (1, 14), (6, 14), (6, 13)]),
    ('GND', '#222', [(8, 11), (8, 12), (8, 13), (7, 13), (6, 13)]),
    ('GND', '#222', [(6, 14), (7, 14), (7, 21), (5, 21), (5, 22)]),
    ('3V3', '#2a9d4b', [(7, 11), (7, 10), (10, 10), (10, 12), (9, 12)]),
    ('VZELLE', '#c47f00', [(10, 15), (10, 20)]),
]
USED = {(c, r) for c in range(3, 10) for r in (5, 11)} | {(10, 12), (10, 15), (8, 12), (9, 12), (0, 20), (10, 20), (5, 22)}
for _, _, legs in SWITCHES: USED |= set(legs)

def panel(ox, oy, mirror, title):
    W, H = COLS*P, ROWS*P
    X = lambda v: ox + S*((W - v) if mirror else v)
    Y = lambda v: oy + S*v
    hx = lambda c: X(P/2 + P*c); hy = lambda r: Y(P/2 + P*r)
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
    for c, r in MOUNT:
        o.append(f'<circle cx="{hx(c)}" cy="{hy(r)}" r="{S*1.1}" fill="#fff" stroke="#c00" stroke-width="2.5"/><text x="{hx(c)}" y="{hy(r)+3.5}" text-anchor="middle" font-size="8" fill="#c00">M2</text>')
    ccx, ccy = CELL
    if not mirror:
        o.append(f'<rect x="{X(ccx-12.4)}" y="{Y(ccy-13.15)}" width="{S*24.8}" height="{S*26.3}" fill="#ddd" fill-opacity="0.5" stroke="#777" stroke-dasharray="5 3" rx="6"/>')
        o.append(f'<circle cx="{X(ccx)}" cy="{Y(ccy)}" r="{S*10}" fill="#c8c8c8" fill-opacity="0.75" stroke="#555" stroke-width="2"/>')
        o.append(f'<rect x="{X(ccx-2.5)}" y="{Y(ccy-2.5)}" width="{S*5}" height="{S*5}" fill="#b87333" stroke="#000"/>')
        o.append(f'<text x="{X(ccx)}" y="{Y(ccy+5.5)}" text-anchor="middle" font-size="11">CR2032 im Halter BT1</text>')
        o.append(f'<text x="{X(ccx)}" y="{Y(ccy+7.5)}" text-anchor="middle" font-size="9">Minusfläche: Blech 5×5 mm</text>')
        o.append(f'<text x="{X(ccx)}" y="{Y(70.4)}" text-anchor="middle" font-size="10" fill="#c00">↓ Zelle hier herausschieben</text>')
        for (cc, rc), lab, legs in SWITCHES:
            cx, cy = P/2 + P*cc, P/2 + P*rc
            o.append(f'<rect x="{X(cx-3)}" y="{Y(cy-3)}" width="{S*6}" height="{S*6}" fill="#333" fill-opacity="0.85" rx="2"/>')
            o.append(f'<circle cx="{X(cx)}" cy="{Y(cy)}" r="{S*1.75}" fill="#666"/>')
            o.append(f'<text x="{X(cx)}" y="{Y(cy)+4}" text-anchor="middle" font-size="9" fill="#fff">{lab}</text>')
            o += [mark(c, r) for c, r in legs]
        cx, cy = 16.51, 21.59
        o.append(f'<rect x="{X(cx-10.5)}" y="{Y(cy-8.9)}" width="{S*21}" height="{S*17.8}" fill="#1d5c3a" fill-opacity="0.6" stroke="#1d5c3a" stroke-width="2" rx="5"/>')
        o.append(f'<rect x="{X(cx+7.3)}" y="{Y(cy-4.47)}" width="{S*4.4}" height="{S*8.94}" fill="#bbb" stroke="#666" rx="3"/>')
        o.append(f'<text x="{X(cx+9.5)}" y="{Y(cy)+4}" text-anchor="middle" font-size="9" transform="rotate(90 {X(cx+9.5)} {Y(cy)})">USB-C</text>')
        o.append(f'<text x="{X(cx-1.5)}" y="{Y(cy)}" text-anchor="middle" font-size="11" fill="#fff">XIAO (flach)</text>')
        for i, n in enumerate(XTOP):
            o.append(mark(3+i, 5) + f'<text x="{hx(3+i)}" y="{hy(5)+18}" text-anchor="middle" font-size="8" fill="#fff">{n}</text>')
        for i, n in enumerate(XBOT):
            o.append(mark(3+i, 11) + f'<text x="{hx(3+i)}" y="{hy(11)-11}" text-anchor="middle" font-size="8" fill="#fff">{n}</text>')
        o.append(f'<rect x="{hx(10)-5}" y="{hy(12)+5}" width="10" height="{hy(15)-hy(12)-10}" fill="#7a1f1f" rx="4"/><rect x="{hx(10)-5}" y="{hy(12)+6}" width="10" height="3" fill="#ddd"/>')
        o.append(f'<text x="{hx(10)-9}" y="{hy(13.6)}" text-anchor="end" font-size="8">D1</text>')
        o.append(f'<rect x="{hx(8)-2}" y="{hy(12)-4}" width="{hx(9)-hx(8)+4}" height="8" fill="#b48a5a" stroke="#000"/>')
        o.append(f'<text x="{hx(8.5)}" y="{hy(12)+15}" text-anchor="middle" font-size="8">C1</text>')
        o += [mark(10, 12, '#f39'), mark(10, 15, '#f39'), mark(8, 12, '#f39'), mark(9, 12, '#f39'), mark(5, 22, '#b87333')]
        for x in (ccx - 12.3, ccx + 12.3):
            o.append(f'<circle cx="{X(x)}" cy="{Y(ccy-5.67)}" r="{S*1.0}" fill="#f90" stroke="#000"/>')
    else:
        o.append(f'<circle cx="{X(ccx)}" cy="{Y(ccy)}" r="{S*10}" fill="none" stroke="#999" stroke-dasharray="5 3"/>')
        for c, r in USED:
            o.append(f'<circle cx="{hx(c)}" cy="{hy(r)}" r="{S*0.8}" fill="#aaa" stroke="#444"/>')
        for net, col, hs in BRIDGES:
            pts = ' '.join(f'{hx(c)},{hy(r)}' for c, r in hs)
            o.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="{S*0.5}" stroke-linecap="round" stroke-linejoin="round" opacity="0.92"/>')
        o.append(f'<text x="{hx(5)}" y="{hy(22)+20}" text-anchor="middle" font-size="9">F23: Draht zur Minusfläche</text>')
    return '\n'.join(o)

W, H = COLS*P*S, ROWS*P*S
legend = [('#1f6fd1', 'TASTE_OBEN: G4 – G5 – H5 – H6 (D2)'),
          ('#d1421f', 'TASTE_UNTEN: E14 – E13 – F13 – F12 (D9)'),
          ('#222', 'GND: E4 – B4 – B15 – G15 – G14 · I12 – I13 – I14 – H14 – G14 · G15 – H15 – H22 – F22 – F23'),
          ('#2a9d4b', '3V3: H12 – H11 – K11 – K13 (D1 Kathode) – J13 (C1)'),
          ('#c47f00', 'Zelle +: K16 (D1 Anode) – K21 (Halter +)')]
leg = []
y0 = 60 + H + 36
for i, (c, t) in enumerate(legend):
    y = y0 + i*20
    leg.append(f'<line x1="30" y1="{y-4}" x2="60" y2="{y-4}" stroke="{c}" stroke-width="7"/><text x="70" y="{y}" font-size="12">{t}</text>')
leg.append(f'<text x="30" y="{y0 + 5*20}" font-size="11" fill="#555">Orange: Halter-Pins (A21/K21 auf 2 mm aufbohren). Rot: M2 (auf 2,2 mm aufbohren). Rosa: D1 (Ring = Kathode oben), C1.</text>')
leg.append(f'<text x="30" y="{y0 + 6*20}" font-size="11" fill="#555">Taster-Beine in Reihe 1 und 17 nur mechanisch. XIAO liegt auf Kaptonband, verbunden mit kurzen Drahtstiften durch Randkontakte und Lochraster.</text>')
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{2*W + 260}" height="{H + 250}" font-family="Helvetica, Arial, sans-serif">
<rect width="100%" height="100%" fill="#fff"/>
{panel(50, 60, False, 'Oberseite (Bestückung)')}
{panel(W + 190, 60, True, 'Unterseite (Lötseite), gespiegelt')}
{chr(10).join(leg)}
</svg>'''
open(os.path.join(OUT, 'aufbauplan.svg'), 'w').write(svg)
print('ok')
