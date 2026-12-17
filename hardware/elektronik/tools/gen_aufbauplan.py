#!/usr/bin/env python3
"""Zeichnet den Lochraster-Aufbauplan (Oberseite und gespiegelte Unterseite) als SVG.
Spalten A-M (links nach rechts in Draufsicht), Reihen 1-19 (oben nach unten). USB-C rechts."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'aufbau')
COLS, ROWS, P, S = 13, 19, 2.54, 12  # S = Pixel pro mm
CELL = (18.65, 34.86)
XIAO = (8, 4)                      # Mittelloch des XIAO
XTOP = ['D6', 'D5', 'D4', 'D3', 'D2', 'D1', 'D0']        # Reihe 2, Spalten F-L
XBOT = ['D7', 'D8', 'D9', 'D10', '3V3', 'GND', '5V']     # Reihe 8, Spalten F-L
SWITCHES = [((2, 4.5), 'OBEN', [(1, 3), (3, 3), (1, 6), (3, 6)]),
            ((1, 13.5), 'UNTEN', [(0, 12), (2, 12), (0, 15), (2, 15)])]
MOUNT = [(0, 0), (0, 18)]
D1 = ((1, 7), (1, 10))             # Kathode, Anode
C1 = ((2, 8), (2, 7))              # 3V3, GND
BRIDGES = [
    ('TASTE_OBEN', '#1f6fd1', [(1, 3), (1, 2), (9, 2), (9, 1)]),
    ('TASTE_UNTEN', '#d1421f', [(0, 12), (0, 9), (7, 9), (7, 7)]),
    ('GND', '#222', [(3, 3), (2, 3), (2, 7)]),
    ('GND', '#222', [(2, 5), (10, 5), (10, 7)]),
    ('GND', '#222', [(10, 7), (10, 13), (7, 13)]),
    ('GND', '#222', [(2, 12), (2, 13), (7, 13)]),
    ('3V3', '#2a9d4b', [(9, 7), (9, 6), (4, 6), (4, 8), (1, 8), (1, 7)]),
    ('VZELLE', '#c47f00', [(1, 10), (1, 11), (2, 11)]),
]
xc, yc = XIAO
USED = {(c, r) for c in range(xc - 3, xc + 4) for r in (yc - 3, yc + 3)} | set(D1) | set(C1) | {(2, 11), (7, 13)}
for _, _, legs in SWITCHES: USED |= set(legs)
PIN_R = (CELL[0] + 12.3, CELL[1] - 5.67)   # rechter Klammer-Pin (mechanisch, eigene Bohrung)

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
    pins = [(ccx - 12.3, ccy - 5.67), PIN_R]
    if not mirror:
        o.append(f'<rect x="{X(ccx-11.55)}" y="{Y(ccy-13.15)}" width="{S*23.1}" height="{S*26.3}" fill="#ddd" fill-opacity="0.5" stroke="#777" stroke-dasharray="5 3" rx="8"/>')
        o.append(f'<circle cx="{X(ccx)}" cy="{Y(ccy)}" r="{S*10}" fill="#c8c8c8" fill-opacity="0.8" stroke="#555" stroke-width="2"/>')
        o.append(f'<rect x="{X(ccx-2.5)}" y="{Y(ccy-2.5)}" width="{S*5}" height="{S*5}" fill="#b87333" stroke="#000"/>')
        o.append(f'<text x="{X(ccx)}" y="{Y(ccy+5.5)}" text-anchor="middle" font-size="11">CR2032 im Halter BT1</text>')
        o.append(f'<text x="{X(ccx)}" y="{Y(ccy+7.5)}" text-anchor="middle" font-size="9">Minusfläche: Blech 5×5 mm</text>')
        o.append(f'<text x="{X(ccx)}" y="{Y(47.6)}" text-anchor="middle" font-size="10" fill="#c00">↓ Zelle hier herausschieben</text>')
        for (cc, rc), lab, legs in SWITCHES:
            cx, cy = P/2 + P*cc, P/2 + P*rc
            o.append(f'<rect x="{X(cx-3)}" y="{Y(cy-3)}" width="{S*6}" height="{S*6}" fill="#333" fill-opacity="0.85" rx="2"/>')
            o.append(f'<circle cx="{X(cx)}" cy="{Y(cy)}" r="{S*1.75}" fill="#666"/>')
            o.append(f'<text x="{X(cx)}" y="{Y(cy)+4}" text-anchor="middle" font-size="9" fill="#fff">{lab}</text>')
            o += [mark(c, r) for c, r in legs]
        cx, cy = P/2 + P*xc, P/2 + P*yc
        o.append(f'<rect x="{X(cx-10.5)}" y="{Y(cy-8.9)}" width="{S*21}" height="{S*17.8}" fill="#1d5c3a" fill-opacity="0.6" stroke="#1d5c3a" stroke-width="2" rx="5"/>')
        o.append(f'<rect x="{X(cx+7.3)}" y="{Y(cy-4.47)}" width="{S*3.5}" height="{S*8.94}" fill="#bbb" stroke="#666" rx="3"/>')
        o.append(f'<text x="{X(cx+9.0)}" y="{Y(cy)+4}" text-anchor="middle" font-size="9" transform="rotate(90 {X(cx+9.0)} {Y(cy)})">USB-C</text>')
        o.append(f'<text x="{X(cx-1.5)}" y="{Y(cy)}" text-anchor="middle" font-size="11" fill="#fff">XIAO (flach)</text>')
        for i, n in enumerate(XTOP):
            o.append(mark(xc-3+i, yc-3) + f'<text x="{hx(xc-3+i)}" y="{hy(yc-3)+18}" text-anchor="middle" font-size="8" fill="#fff">{n}</text>')
        for i, n in enumerate(XBOT):
            o.append(mark(xc-3+i, yc+3) + f'<text x="{hx(xc-3+i)}" y="{hy(yc+3)-11}" text-anchor="middle" font-size="8" fill="#fff">{n}</text>')
        (kc, kr), (ac, ar) = D1
        o.append(f'<rect x="{hx(kc)-5}" y="{hy(kr)+5}" width="10" height="{hy(ar)-hy(kr)-10}" fill="#7a1f1f" rx="4"/><rect x="{hx(kc)-5}" y="{hy(kr)+6}" width="10" height="3" fill="#ddd"/>')
        o.append(f'<text x="{hx(kc)+9}" y="{hy(kr+1.6)}" font-size="8">D1</text>')
        (pc, pr), (gc, gr) = C1
        o.append(f'<rect x="{hx(pc)-4}" y="{hy(gr)-2}" width="8" height="{hy(pr)-hy(gr)+4}" fill="#b48a5a" stroke="#000"/>')
        o.append(f'<text x="{hx(pc)+9}" y="{hy(gr+0.6)}" font-size="8">C1</text>')
        o += [mark(*D1[0], '#f39'), mark(*D1[1], '#f39'), mark(*C1[0], '#f39'), mark(*C1[1], '#f39'), mark(7, 13, '#b87333')]
        for x, y in pins:
            o.append(f'<circle cx="{X(x)}" cy="{Y(y)}" r="{S*1.0}" fill="#f90" stroke="#000"/>')
    else:
        o.append(f'<circle cx="{X(ccx)}" cy="{Y(ccy)}" r="{S*10}" fill="none" stroke="#999" stroke-dasharray="5 3"/>')
        for c, r in USED:
            o.append(f'<circle cx="{hx(c)}" cy="{hy(r)}" r="{S*0.8}" fill="#aaa" stroke="#444"/>')
        for x, y in pins:
            o.append(f'<circle cx="{X(x)}" cy="{Y(y)}" r="{S*1.0}" fill="none" stroke="#f90" stroke-width="3"/>')
        for net, col, hs in BRIDGES:
            pts = ' '.join(f'{hx(c)},{hy(r)}' for c, r in hs)
            o.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="{S*0.5}" stroke-linecap="round" stroke-linejoin="round" opacity="0.92"/>')
        o.append(f'<text x="{hx(7)}" y="{hy(13)+20}" text-anchor="middle" font-size="9">H14: Draht zur Minusfläche</text>')
    return '\n'.join(o)

W, H = COLS*P*S, ROWS*P*S
legend = [('#1f6fd1', 'TASTE_OBEN: B4 – B3 – J3 – J2 (D2)'),
          ('#d1421f', 'TASTE_UNTEN: A13 – A10 – H10 – H8 (D9)'),
          ('#222', 'GND: D4 – C4 – C8 (C1) · C6 – K6 – K8 (GND) – K14 – H14 · C13 (SW2) – C14 – H14 (Minusfläche)'),
          ('#2a9d4b', '3V3: J8 – J7 – E7 – E9 – B9 – B8 (D1 Kathode); C9 (C1) liegt auf E9 – B9'),
          ('#c47f00', 'Zelle +: B11 (D1 Anode) – B12 – C12 (linker Halter-Pin)')]
leg = []
y0 = 60 + H + 36
for i, (c, t) in enumerate(legend):
    y = y0 + i*20
    leg.append(f'<line x1="30" y1="{y-4}" x2="60" y2="{y-4}" stroke="{c}" stroke-width="7"/><text x="70" y="{y}" font-size="12">{t}</text>')
leg.append(f'<text x="30" y="{y0 + 5*20}" font-size="11" fill="#555">Orange: Halter-Pins (C12 auf 2 mm aufbohren, rechter Pin: eigene Bohrung 2 mm bei x 30,95 / y 29,19). Rot: M2. Rosa: D1 (Ring = Kathode oben), C1.</text>')
leg.append(f'<text x="30" y="{y0 + 6*20}" font-size="11" fill="#555">Taster-Beine B7/D7 und A16/C16 nur mechanisch. XIAO auf Kaptonband, mit kurzen Drahtstiften durch Randkontakte und Lochraster verbunden.</text>')
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{2*W + 260}" height="{H + 250}" font-family="Helvetica, Arial, sans-serif">
<rect width="100%" height="100%" fill="#fff"/>
{panel(50, 60, False, 'Oberseite (Bestückung)')}
{panel(W + 190, 60, True, 'Unterseite (Lötseite), gespiegelt')}
{chr(10).join(leg)}
</svg>'''
open(os.path.join(OUT, 'aufbauplan.svg'), 'w').write(svg)
print('ok')
