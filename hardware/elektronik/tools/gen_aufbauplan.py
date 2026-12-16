#!/usr/bin/env python3
"""Zeichnet den Lochraster-Aufbauplan (Oberseite und gespiegelte Unterseite) als SVG.
Spalten A-I (links nach rechts in Draufsicht), Reihen 1-19 (oben nach unten). USB-C rechts."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'aufbau')
COLS, ROWS, P, S = 9, 19, 2.54, 13  # S = Pixel pro mm
def name(c, r): return f'{chr(65+c)}{r+1}'

SWITCHES = [((4, 2.5), 'Taste OBEN (SW1)', [(3, 0), (5, 0), (3, 5), (5, 5)]),
            ((4, 15.5), 'Taste UNTEN (SW2)', [(3, 13), (5, 13), (3, 18), (5, 18)])]
XTOP = ['D6', 'D5', 'D4', 'D3', 'D2', 'D1', 'D0']        # Reihe 7, Spalten B-H
XBOT = ['D7', 'D8', 'D9', 'D10', '3V3', 'GND', '5V']     # Reihe 13, Spalten B-H
BRIDGES = [
    ('TASTE_OBEN', '#1f6fd1', [(5, 5), (5, 6)]),
    ('TASTE_UNTEN', '#d1421f', [(3, 13), (3, 12)]),
    ('GND', '#222', [(5, 13), (6, 13), (6, 12)]),
    ('GND', '#222', [(4, 13), (5, 13)]),
    ('GND', '#222', [(6, 11), (6, 12)]),
    ('GND', '#222', [(3, 5), (3, 4), (0, 4), (0, 14), (4, 14), (4, 13)]),
    ('VZELLE', '#c47f00', [(4, 5), (4, 4), (8, 4), (8, 8), (7, 8)]),
    ('3V3', '#2a9d4b', [(4, 8), (4, 11), (5, 11), (5, 12)]),
]
USED = {(c, r) for c in range(1, 8) for r in (6, 12)} | {(4, 5), (4, 13), (4, 8), (7, 8), (5, 11), (6, 11)}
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
    for c, r in [(0, 1), (8, 1), (0, 17), (8, 17)]:
        o.append(f'<circle cx="{hx(c)}" cy="{hy(r)}" r="{S*1.1}" fill="#fff" stroke="#c00" stroke-width="2.5"/><text x="{hx(c)}" y="{hy(r)+3.5}" text-anchor="middle" font-size="9" fill="#c00">M2</text>')
    mark = lambda c, r, col='#e8c34a': f'<circle cx="{hx(c)}" cy="{hy(r)}" r="{S*0.7}" fill="{col}" stroke="#000"/>'
    if not mirror:
        for (cc, rc), lab, legs in SWITCHES:
            cx, cy = P/2 + P*cc, P/2 + P*rc
            o.append(f'<rect x="{X(cx-6)}" y="{Y(cy-6)}" width="{S*12}" height="{S*12}" fill="#333" fill-opacity="0.8" rx="4"/>')
            o.append(f'<circle cx="{X(cx)}" cy="{Y(cy)}" r="{S*3.4}" fill="#555" stroke="#999"/>')
            o.append(f'<text x="{X(cx)}" y="{Y(cy+5)}" text-anchor="middle" font-size="11" fill="#fff">{lab}</text>')
            o += [mark(c, r) for c, r in legs]
        # Diode und C unter dem XIAO (zuerst bestücken)
        o.append(f'<rect x="{hx(4)+6}" y="{hy(8)-6}" width="{hx(7)-hx(4)-12}" height="12" fill="#7a1f1f" rx="5"/><rect x="{hx(4)+8}" y="{hy(8)-6}" width="4" height="12" fill="#ddd"/>')
        o.append(f'<rect x="{hx(5)-2}" y="{hy(11)-5}" width="{hx(6)-hx(5)+4}" height="10" fill="#b48a5a" stroke="#000"/>')
        o += [mark(4, 8, '#f39'), mark(7, 8, '#f39'), mark(5, 11, '#f39'), mark(6, 11, '#f39'), mark(4, 5, '#f90'), mark(4, 13, '#f90')]
        cx, cy = P/2 + P*4, P/2 + P*9
        o.append(f'<rect x="{X(cx-10.5)}" y="{Y(cy-8.9)}" width="{S*21}" height="{S*17.8}" fill="#1d5c3a" fill-opacity="0.55" stroke="#1d5c3a" stroke-width="2" rx="5"/>')
        o.append(f'<rect x="{X(cx+7.3)}" y="{Y(cy-4.47)}" width="{S*4.4}" height="{S*8.94}" fill="#bbb" stroke="#666" rx="3"/>')
        o.append(f'<text x="{X(cx+9.5)}" y="{Y(cy)+4}" text-anchor="middle" font-size="10" transform="rotate(90 {X(cx+9.5)} {Y(cy)})">USB-C</text>')
        o.append(f'<text x="{X(cx-1)}" y="{Y(cy-3.2)}" text-anchor="middle" font-size="12" fill="#fff">XIAO nRF52840 (darüber)</text>')
        for i, n in enumerate(XTOP):
            o.append(mark(1+i, 6) + f'<text x="{hx(1+i)}" y="{hy(6)+20}" text-anchor="middle" font-size="9" fill="#fff">{n}</text>')
        for i, n in enumerate(XBOT):
            o.append(mark(1+i, 12) + f'<text x="{hx(1+i)}" y="{hy(12)-12}" text-anchor="middle" font-size="9" fill="#fff">{n}</text>')
        o.append(f'<text x="{hx(5.5)}" y="{hy(9)+5}" text-anchor="middle" font-size="9" fill="#fff">D1 BAT85, Ring (Kathode) links</text>')
        o.append(f'<text x="{hx(6)+12}" y="{hy(11)+4}" font-size="9" fill="#fff">C1</text>')
    else:
        # Knopfzellenhalter (auf dieser Seite), Zelle Ø 20 mm
        ccx, ccy = P/2 + P*4, 29.4
        o.append(f'<circle cx="{X(ccx)}" cy="{Y(ccy)}" r="{S*10}" fill="#bbb" fill-opacity="0.35" stroke="#555" stroke-dasharray="6 4" stroke-width="2"/>')
        o.append(f'<text x="{X(ccx)}" y="{Y(ccy+6)}" text-anchor="middle" font-size="11" fill="#333">CR2032-Halter (BT1)</text>')
        for c, r in USED:
            o.append(f'<circle cx="{hx(c)}" cy="{hy(r)}" r="{S*0.8}" fill="#aaa" stroke="#444"/>')
        for c, r in [(4, 5), (4, 13)]:
            o.append(f'<circle cx="{hx(c)}" cy="{hy(r)}" r="{S*0.95}" fill="none" stroke="#f90" stroke-width="3"/>')
        for net, col, hs in BRIDGES:
            pts = ' '.join(f'{hx(c)},{hy(r)}' for c, r in hs)
            o.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="{S*0.5}" stroke-linecap="round" stroke-linejoin="round" opacity="0.92"/>')
        o.append(f'<text x="{hx(4)}" y="{hy(5)-11}" text-anchor="middle" font-size="10" font-weight="bold">+</text>')
        o.append(f'<text x="{hx(4)+16}" y="{hy(13)+4}" font-size="10" font-weight="bold">−</text>')
    return '\n'.join(o)

W, H = COLS*P*S, ROWS*P*S
legend = [('#1f6fd1', 'TASTE_OBEN: F6 – F7 (D2)'),
          ('#d1421f', 'TASTE_UNTEN: D14 – D13 (D9)'),
          ('#c47f00', 'Zelle +: E6 – E5 – I5 – I9 – H9 (Anode D1)'),
          ('#2a9d4b', '3V3: E9 (Kathode D1) – E12 – F12 (C1) – F13 (3V3)'),
          ('#222', 'GND: D6 – D5 – A5 – A15 – E15 – E14 (Zelle −) – F14 – G14 – G13 (GND) – G12 (C1)')]
leg = []
y0 = 60 + H + 36
for i, (c, t) in enumerate(legend):
    y = y0 + i*21
    leg.append(f'<line x1="30" y1="{y-4}" x2="60" y2="{y-4}" stroke="{c}" stroke-width="7"/><text x="70" y="{y}" font-size="13">{t}</text>')
leg.append(f'<text x="30" y="{y0 + 5*21}" font-size="12" fill="#555">Lötseite: Brücken mit isoliertem Draht, danach Kaptonband (der Batteriehalter liegt darauf).</text>')
leg.append(f'<text x="30" y="{y0 + 6*21}" font-size="12" fill="#555">Orange: Halter-Pins (auf 1,5 mm aufbohren). Rot: Befestigung M2 (auf 2,2 mm aufbohren). Rosa: D1, C1 vor dem XIAO bestücken.</text>')
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{2*W + 260}" height="{H + 240}" font-family="Helvetica, Arial, sans-serif">
<rect width="100%" height="100%" fill="#fff"/>
{panel(50, 60, False, 'Oberseite (Bestückung)')}
{panel(W + 190, 60, True, 'Unterseite (Lötseite), gespiegelt')}
{chr(10).join(leg)}
</svg>'''
open(os.path.join(OUT, 'aufbauplan.svg'), 'w').write(svg)
print('ok')
