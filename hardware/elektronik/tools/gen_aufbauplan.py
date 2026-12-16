#!/usr/bin/env python3
"""Zeichnet den Lochraster-Aufbauplan (Oberseite und gespiegelte Unterseite) als SVG.
Spalten A-K (links nach rechts in Draufsicht), Reihen 1-15 (oben nach unten), USB-C unten."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'aufbau')
COLS, ROWS, P, S = 11, 15, 2.54, 14  # S = Pixel pro mm
def name(c, r): return f'{chr(65+c)}{r+1}'

SW = [  # (Spalte des linken Beins, Bezeichnung, {Loch: Funktion})
    (1, 'Taste LINKS (SW1)', {(1, 5): 'TASTE_LINKS', (3, 5): 'GND', (1, 0): 'mech', (3, 0): 'mech'}),
    (7, 'Taste RECHTS (SW2)', {(7, 5): 'GND', (9, 5): 'TASTE_RECHTS', (7, 0): 'mech', (9, 0): 'mech'}),
]
XL = ['D7', 'D8', 'D9', 'D10', '3V3', 'GND', '5V']   # Spalte C, Reihen 8-14
XR = ['D6', 'D5', 'D4', 'D3', 'D2', 'D1', 'D0']      # Spalte I, Reihen 8-14
BRIDGES = [
    ('GND', '#222', [(3, 5), (3, 12), (2, 12)]),
    ('GND', '#222', [(7, 5), (7, 6), (3, 6)]),
    ('TASTE_LINKS', '#1f6fd1', [(1, 5), (1, 14), (8, 14), (8, 13)]),
    ('TASTE_RECHTS', '#d1421f', [(9, 5), (9, 12), (8, 12)]),
]
USED = {(2, r) for r in range(7, 14)} | {(8, r) for r in range(7, 14)}
for _, _, d in SW: USED |= set(d)

def panel(ox, oy, mirror, title):
    W, H = COLS*P, ROWS*P
    def X(mmx): return ox + S*((W - mmx) if mirror else mmx)
    def Y(mmy): return oy + S*mmy
    def hx(c): return X(P/2 + P*c)
    def hy(r): return Y(P/2 + P*r)
    o = [f'<text x="{ox + S*W/2}" y="{oy - 34}" text-anchor="middle" font-size="17" font-weight="bold">{title}</text>']
    o.append(f'<rect x="{min(X(0), X(W))}" y="{Y(0)}" width="{S*W}" height="{S*H}" fill="#e9d7a8" stroke="#8a6d2c" stroke-width="2"/>')
    for c in range(COLS):
        o.append(f'<text x="{hx(c)}" y="{oy - 8}" text-anchor="middle" font-size="12" fill="#555">{chr(65+c)}</text>')
    for r in range(ROWS):
        tx = ox - 12 if not mirror else ox + S*W + 12
        o.append(f'<text x="{tx}" y="{hy(r) + 4}" text-anchor="middle" font-size="12" fill="#555">{r+1}</text>')
    for c in range(COLS):
        for r in range(ROWS):
            o.append(f'<circle cx="{hx(c)}" cy="{hy(r)}" r="{S*0.9}" fill="#c9a55a"/><circle cx="{hx(c)}" cy="{hy(r)}" r="{S*0.45}" fill="#fff"/>')
    if not mirror:
        # Bauteile auf der Oberseite
        for c0, lab, legs in SW:
            for (c, r) in legs:
                o.append(f'<circle cx="{hx(c)}" cy="{hy(r)}" r="{S*0.7}" fill="#e8c34a" stroke="#000"/>')
            cx, cy = P/2 + P*(c0+1), P/2 + P*2.5
            o.append(f'<rect x="{X(cx-6)}" y="{Y(cy-6)}" width="{S*12}" height="{S*12}" fill="#333" fill-opacity="0.82" rx="4"/>')
            o.append(f'<circle cx="{X(cx)}" cy="{Y(cy)}" r="{S*3.4}" fill="#555" stroke="#999"/>')
            o.append(f'<text x="{X(cx)}" y="{Y(cy+5)}" text-anchor="middle" font-size="11" fill="#fff">{lab}</text>')
        cx, cy = P/2 + P*5, P/2 + P*10
        o.append(f'<rect x="{X(cx-8.9)}" y="{Y(cy-10.5)}" width="{S*17.8}" height="{S*21}" fill="#1d5c3a" fill-opacity="0.85" rx="5"/>')
        o.append(f'<rect x="{X(cx-4.47)}" y="{Y(cy+7.3)}" width="{S*8.94}" height="{S*4.4}" fill="#bbb" stroke="#666" rx="3"/>')
        o.append(f'<text x="{X(cx)}" y="{Y(cy+10.2)}" text-anchor="middle" font-size="12">USB-C</text>')
        o.append(f'<text x="{X(cx)}" y="{Y(cy-3)}" text-anchor="middle" font-size="13" fill="#fff">XIAO nRF52840</text>')
        o.append(f'<text x="{X(cx)}" y="{Y(cy-0.5)}" text-anchor="middle" font-size="11" fill="#cfe">Bauteile oben, USB-C unten</text>')
        for i, n in enumerate(XL):
            o.append(f'<circle cx="{hx(2)}" cy="{hy(7+i)}" r="{S*0.7}" fill="#e8c34a" stroke="#000"/><text x="{hx(2)+16}" y="{hy(7+i)+4}" font-size="11" fill="#fff">{n}</text>')
        for i, n in enumerate(XR):
            o.append(f'<circle cx="{hx(8)}" cy="{hy(7+i)}" r="{S*0.7}" fill="#e8c34a" stroke="#000"/><text x="{hx(8)-16}" y="{hy(7+i)+4}" font-size="11" text-anchor="end" fill="#fff">{n}</text>')
    else:
        # Lötseite: Lötstellen und Drahtbrücken
        for (c, r) in USED:
            o.append(f'<circle cx="{hx(c)}" cy="{hy(r)}" r="{S*0.8}" fill="#aaa" stroke="#444"/>')
        for net, col, hs in BRIDGES:
            pts = ' '.join(f'{hx(c)},{hy(r)}' for c, r in hs)
            o.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="{S*0.55}" stroke-linecap="round" stroke-linejoin="round" opacity="0.9"/>')
        o.append(f'<circle cx="{hx(5)}" cy="{hy(11)}" r="{S*0.75}" fill="none" stroke="#c00" stroke-width="2.5"/>')
        o.append(f'<text x="{hx(5)}" y="{hy(11)+28}" text-anchor="middle" font-size="11" fill="#c00">Akkukabel (F12)</text>')
        for c, r, t in [(2, 12, 'GND'), (8, 13, 'D0'), (8, 12, 'D1')]:
            o.append(f'<text x="{hx(c)}" y="{hy(r)-13}" text-anchor="middle" font-size="10" font-weight="bold">{t}</text>')
    return '\n'.join(o)

W, H = COLS*P*S, ROWS*P*S
legend = [('#1f6fd1', 'TASTE_LINKS: B6 – B15 – I15 – I14 (D0)'),
          ('#d1421f', 'TASTE_RECHTS: J6 – J13 – I13 (D1)'),
          ('#222', 'GND: D6 – D13 – C13 (GND) und H6 – H7 – D7')]
leg = []
for i, (c, t) in enumerate(legend):
    y = 60 + H + 40 + i*22
    leg.append(f'<line x1="40" y1="{y-4}" x2="70" y2="{y-4}" stroke="{c}" stroke-width="7"/><text x="80" y="{y}" font-size="14">{t}</text>')
leg.append(f'<text x="40" y="{60 + H + 40 + 3*22}" font-size="13" fill="#555">Taster-Beine in Reihe 1 (B1, D1, H1, J1) nur anlöten (mechanisch). Rot markiert: freies Loch F12 für die Akkukabel (unter dem XIAO).</text>')
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{2*W + 200}" height="{H + 210}" font-family="Helvetica, Arial, sans-serif">
<rect width="100%" height="100%" fill="#fff"/>
{panel(50, 60, False, 'Oberseite (Bestückung), USB-C unten')}
{panel(W + 150, 60, True, 'Unterseite (Lötseite), gespiegelt')}
{chr(10).join(leg)}
</svg>'''
open(os.path.join(OUT, 'aufbauplan.svg'), 'w').write(svg)
print('ok')
