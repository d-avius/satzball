"""Flache Clip-Version: Haube, Deckel mit Clip, Platine mit Federclip, Zelle. Ursprung Mitte, z=0 Rueckseite, +y oben."""
import numpy as np,json
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
D='/tmp/flach/project/'
import os,sys
HIER=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HIER,'pcb','tools'))
import umriss as M
X0=-1.3; SY=12.1; CX=M.ZELLE[0]
U=M.UHR  # Uhr-Umriss, rundum 0,75 groesser
FL=U.buffer(-2.9); OX,OY=16.3,18.4
k=max((x+y) for x,y in FL.exterior.coords)-.05; cx=OX+OY-k+.7
achteck=lambda a,b,c:Polygon([(-a,-b+c),(-a+c,-b),(a-c,-b),(a,-b+c),(a,b-c),(a-c,b),(-a+c,b),(-a,b-c)])
OEF=achteck(OX,OY,cx); print('Umriss',[round(v,2) for v in U.bounds],'Oeffnung in Flaeche',FL.buffer(.31).contains(OEF),'Fase',round(cx,2))
def spl(P,n=80):
  P=P.exterior; Q=[P.interpolate(i/n,normalized=True) for i in range(n)]
  return "spline(["+", ".join(f"[{q.x:.3f} mm, {q.y:.3f} mm]" for q in Q)+"])" 
def poly(P): 
  c=list(P.exterior.coords)[:-1]; return "polygon(["+", ".join(f"[{a:.3f} mm, {b:.3f} mm]" for a,b in c)+"])"
fr='  frame ursprung = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}\n'
# --- Haube
hb=f'''partdown 3
part "Haube mit zwei Tasten" {{
  material "PETG" (density: 1270 kg/m3)
  color "#e9e5dc"
  made by print(walls: 3, infill: 40)
  // why: Kante rundum ein Radius = halbe Höhe
  sketch umriss on xy {{ o = {spl(U)} }}
  koerper = extrude(umriss, 5.2 mm)
  kante = fillet(edges(koerper.start, koerper.sides) + edges(koerper.end, koerper.sides), 2.59 mm)
  // Innenraum, von unten; unten schmalere Öffnung, damit Platine und Zelle hinter dem Rand sitzen
  sketch innen on xy(4.3 mm) {{ r = {spl(U.buffer(-1.6))} }}
  raum = cut(innen, depth: 3.3 mm)
  sketch oeffnung on xy(1.1 mm) {{ r = {poly(OEF)} }}
  offen = cut(oeffnung, depth: 1.1 mm)
  // why: Aussparung im rechten Rand, damit die überstehende Zelle beim Hineinkippen vorbeikommt; der Deckel füllt sie
  sketch zellweg on xy(1.1 mm) {{ r = rect(3.0 mm, 9.8 mm, center: [16.05 mm, 0]) }}
  zellkerbe = cut(zellweg, depth: 1.1 mm)
  // why: Die Tasten sind über dem Federclip etwas dünner, damit sie beim Drücken nicht aufsetzen
  sketch clipluft on xy(4.55 mm) {{ r = repeat(rect(14.5 mm, 5.0 mm), at: [[7.55 mm, 8.5 mm], [7.55 mm, -8.5 mm]]) }}
  cliptasche = cut(clipluft, depth: 0.3 mm)
  // Tasche für die Haltelasche des Deckels (oben) und Rastnut (unten)
  sketch lasche on xy(1.95 mm) {{ r = rect(23.6 mm, 2.2 mm, center: [0, 18.75 mm]) }}
  laschentasche = cut(lasche, depth: 0.95 mm)
  sketch rast on yz(9 mm) {{ r = polygon([[-18.2 mm, 0.1 mm], [-18.85 mm, 0.55 mm], [-18.85 mm, 0.9 mm], [-18.2 mm, 1.2 mm]]) }}
  rastnut = cut(rast, depth: 18 mm)
  // why: Hebelkerbe für den Fingernagel
  sketch kerbe on xy(0.6 mm) {{ r = rect(8 mm, 1.4 mm, center: [0, -18.4 mm], corner: 0.6 mm) }}
  hebelkerbe = cut(kerbe, depth: 0.6 mm)
  // why: Zwei Tasten 28 x 12,4 mm. Je zwei schmale, dünne Stege zur Mitte sind das Gelenk; der Taster liegt fast in der Mitte darunter.
  sketch tasten on xy(5.2 mm) {{
    a = rect(29.4 mm, 13.8 mm, center: [0, 10.2 mm], corner: 4.7 mm) - rect(28 mm, 12.4 mm, center: [0, 10.2 mm], corner: 4.0 mm) - repeat(rect(5 mm, 1.6 mm), at: [[-7 mm, 3.65 mm], [7 mm, 3.65 mm]])
    b = rect(29.4 mm, 13.8 mm, center: [0, -10.2 mm], corner: 4.7 mm) - rect(28 mm, 12.4 mm, center: [0, -10.2 mm], corner: 4.0 mm) - repeat(rect(5 mm, 1.6 mm), at: [[-7 mm, -3.65 mm], [7 mm, -3.65 mm]])
    schlitze = repeat(rect(0.7 mm, 2.9 mm), at: [[-9.85 mm, 2.25 mm], [-4.15 mm, 2.25 mm], [4.15 mm, 2.25 mm], [9.85 mm, 2.25 mm], [-9.85 mm, -2.25 mm], [-4.15 mm, -2.25 mm], [4.15 mm, -2.25 mm], [9.85 mm, -2.25 mm]])
  }}
  schlitz = cut(tasten, depth: 0.95 mm)
  sketch gelenk on xy(4.6 mm) {{ g = repeat(rect(5.0 mm, 3.3 mm), at: [[-7 mm, 2.45 mm], [7 mm, 2.45 mm], [-7 mm, -2.45 mm], [7 mm, -2.45 mm]]) }}
  gelenke = cut(gelenk, depth: 0.3 mm)
  sketch nasen on xy(4.3 mm) {{ n = repeat(circle(d: 3.0 mm), at: [[{X0} mm, {SY} mm], [{X0} mm, -{SY} mm]]) }}
  druecker = extrude(nasen, 0.85 mm, down: true)
  // Anschläge: Chip, Zelle, linke Platinenecken
  sketch halt_chip on xy(4.3 mm) {{ h = rect(2.4 mm, 1.4 mm, center: [-15.0 mm, 0]) }}
  chiphalter = extrude(halt_chip, 0.4 mm, down: true)
  // why: Die Platine steckt links hinter dem Rand und wird mit eingesetzter Zelle schräg hineingekippt. Links gibt es deshalb keine Pfosten; dort hält der Anschlag über dem Chip.
  sketch pfosten_plan on xy(4.3 mm) {{ h = repeat(rect(3.0 mm, 2.6 mm), at: [[16.4 mm, 11.0 mm], [16.4 mm, -11.0 mm]]) }}
  pfosten = extrude(pfosten_plan, 2.45 mm, down: true)
  sketch anschlag_plan on xy(1.9 mm) {{ h = repeat(rect(1.5 mm, 2.6 mm), at: [[17.15 mm, 11.0 mm], [17.15 mm, -11.0 mm]]) }}
  anschlag = extrude(anschlag_plan, 0.9 mm, down: true)
  frame licht_oben = place(origin: [0, 18.0 mm, 5.2 mm], z: [0, 0, 1])
  licht = hole(licht_oben, at: [0, 0], d: 1.0 mm, depth: 1 mm)
  frame print_bed = place(origin: [0, 0, 5.2 mm], z: [0, 0, 1], x: [1, 0, 0])
'''
open(D+'haube.part.txt','w').write(hb+fr)
# --- Deckel mit Clip: Profil in y-z
T=1.0; A=1.5; G=2.0
yb=15.5; ri=G/2; cz=-ri
ring=Point(yb,cz).buffer(ri+A,quad_segs=40).difference(Point(yb,cz).buffer(ri,quad_segs=40)).intersection(box(yb,-9,30,0.3))
f=lambda y:-G+(G-.25)*min(max((yb-y)/(yb+6),0),1)**1.15
inn=[(y,f(y)) for y in np.linspace(yb+.05,-6,50)]+[(-7.2,-.3),(-9,-.5),(-11.5,-.95),(-16.6,-2.0)]
mid=LineString(inn).parallel_offset(A/2,'left',join_style=1)
if mid.centroid.y>LineString(inn).centroid.y: mid=LineString(inn).parallel_offset(A/2,'right',join_style=1)
arm=mid.buffer(A/2,quad_segs=20)
spalt=Polygon(inn+[(-24,-5),(-24,0),(yb,0)]).buffer(0).union(Point(yb,cz).buffer(ri,quad_segs=40))
P=unary_union([box(-18.25,0,18.25,T),ring,arm]).difference(spalt.difference(box(-30,-.0,30,5)))
P=P.buffer(-.3,quad_segs=8).buffer(.3,quad_segs=8)
P=P.buffer(.25,quad_segs=8).buffer(-.25,quad_segs=8).difference(spalt.difference(box(-30,0,30,5)).buffer(-.03))
P=P.union(box(-18.25,0,18.25,T)); P=max(P.geoms,key=lambda q:q.area) if hasattr(P,'geoms') else P
P=Polygon(P.exterior).simplify(.01); print('Deckelprofil',len(P.exterior.coords),[round(v,2) for v in P.bounds],P.is_valid)
json.dump(list(P.exterior.coords),open('/tmp/flachclip.json','w'))
LX=OX-.15; LY=18.25; LC=cx
def innen(P,d):
  P=np.array(P.exterior.coords)[:-1]; a=P-np.roll(P,1,0); b=np.roll(P,-1,0)-P; sg=1 if Polygon(P).exterior.is_ccw else -1
  r=lambda v:sg*np.stack([-v[:,1],v[:,0]],1)
  na=r(a)/np.hypot(*a.T)[:,None]; nb=r(b)/np.hypot(*b.T)[:,None]; m=na+nb; m*=(2/(m**2).sum(1))[:,None]; return Polygon(P+m*d)
Q=innen(P,.22); print('Fase ok',Q.is_valid)
ecke=lambda sx,sy:f"polygon([[{sx*(LX+.0):.2f} mm, {sy*(LY-LC):.2f} mm], [{sx*(LX-LC):.2f} mm, {sy*(LY):.2f} mm], [{sx*(LX-LC):.2f} mm, {sy*22:.2f} mm], [{sx*22:.2f} mm, {sy*22:.2f} mm], [{sx*22:.2f} mm, {sy*(LY-LC):.2f} mm]])" 
dk=f'''partdown 3
part "Deckel mit Clip" {{
  material "PETG" (density: 1270 kg/m3)
  color "#2b2f36"
  made by print(walls: 4, infill: 100)
  // why: Rückwand und Clip sind ein Teil, damit der Clip kaum aufträgt. Hochkant gedruckt laufen die Lagen entlang der Feder.
  sketch profil on yz(-{LX-.22:.2f} mm) {{ p = {poly(P)} }}
  deckel = extrude(profil, {2*LX-.44:.2f} mm)
  sketch rand_a on yz(-{LX} mm) {{ p = {poly(Q)} }}
  sketch rand_b on yz({LX-.22:.2f} mm) {{ p = {poly(P)} }}
  sketch rand_c on yz({LX} mm) {{ p = {poly(Q)} }}
  fase_a = loft([rand_a, profil])
  fase_b = loft([rand_b, rand_c])
  sketch ecken on xy(3 mm) {{ a = {ecke(1,1)}
    b = {ecke(-1,1)}
    c = {ecke(1,-1)}
    d = {ecke(-1,-1)} }}
  eckschnitt = cut(ecken, depth: 12 mm)
  // Haltelasche oben, greift hinter den Rand der Haube
  sketch lasche on xy(1.0 mm) {{ a = polygon([[-11.5 mm, 17.0 mm], [-3.6 mm, 17.0 mm], [-3.6 mm, 18.1 mm], [-5.0 mm, 19.5 mm], [-10.1 mm, 19.5 mm], [-11.5 mm, 18.1 mm]])
    b = polygon([[11.5 mm, 17.0 mm], [3.6 mm, 17.0 mm], [3.6 mm, 18.1 mm], [5.0 mm, 19.5 mm], [10.1 mm, 19.5 mm], [11.5 mm, 18.1 mm]]) }}
  haltelasche = extrude(lasche, 0.8 mm)
  // Zunge rechts, füllt die Aussparung im Rand der Haube
  sketch zunge_plan on xy(0.25 mm) {{ r = rect(1.6 mm, 9.4 mm, center: [16.55 mm, 0]) }}
  zunge = extrude(zunge_plan, 0.75 mm)
  // why: Schmaler Steg vor einem Schlitz federt beim Einrasten
  sketch schlitz on xy(1.0 mm) {{ s = slot(from: [-12 mm, -16.6 mm], to: [12 mm, -16.6 mm], width: 0.7 mm) }}
  federschlitz = cut(schlitz, depth: 1.0 mm)
  sketch rast on yz(-6 mm) {{ r = polygon([[-18.0 mm, 0.2 mm], [-18.25 mm, 0.2 mm], [-18.65 mm, 0.6 mm], [-18.65 mm, 0.7 mm], [-18.25 mm, 1.0 mm], [-18.0 mm, 1.0 mm]]) }}
  rastnase = extrude(rast, 12 mm)
  frame print_bed = place(origin: [-{LX} mm, 0, 0], z: [-1, 0, 0])
'''
open(D+'deckel.part.txt','w').write(dk+fr)
# --- Platine + Teile
b=M.platine()
pl=f'''partdown 3
part "Platine mit Modul und Tastern" {{
  material "FR4" (density: 1850 kg/m3)
  color "#1f6b3a"
  bought
  sketch p on xy(1.0 mm) {{ o = {poly(b)} }}
  platte = extrude(p, 0.8 mm)
  sketch m on xy(1.8 mm) {{ o = rect(13 mm, 18 mm, center: [-10.2 mm, 0]) }}
  modul = extrude(m, 2.05 mm)
  sketch t on xy(1.8 mm) {{ o = repeat(rect(5.1 mm, 5.1 mm), at: [[{X0} mm, {SY} mm], [{X0} mm, -{SY} mm]]) }}
  taster = extrude(t, 1.0 mm)
  sketch k on xy(2.8 mm) {{ o = repeat(circle(d: 2 mm), at: [[{X0} mm, {SY} mm], [{X0} mm, -{SY} mm]]) }}
  knopf = extrude(k, 0.5 mm)
  sketch c on xy(1.8 mm) {{ o = rect(3.2 mm, 1.6 mm, center: [12.1 mm, -12.6 mm]) }}
  kondensator = extrude(c, 1.6 mm)
  sketch l on xy(1.8 mm) {{ o = repeat(rect(2.0 mm, 1.25 mm), at: [[0, 17.35 mm], [0, 15.45 mm]]) }}
  led = extrude(l, 0.8 mm)
'''
open(D+'platine.part.txt','w').write(pl+fr)
open(D+'zelle.part.txt','w').write(f'''partdown 3
part "Knopfzelle CR2016" {{
  material "Steel" (density: 7900 kg/m3)
  color "#c9ccd1"
  bought
  sketch z on xy(1.8 mm) {{ o = circle(d: 20.0 mm, center: [{CX} mm, 0]) }}
  zelle = extrude(z, 1.6 mm)
'''+fr)
# Federclip MY-2016-02 nach Zeichnung: Blech 0,25, gesamt 2,2 hoch, Öffnung nach rechts
def um(P): return Polygon([(CX+a,b) for a,b in P])
u=[(-7.4,7.65),(-4.5,10.55),(5.0,10.55),(7.8,7.0),(6.3,0)]; u+=[(a,-b) for a,b in u[-2::-1]]
platte=um(u); innenkante=platte.buffer(-.25,join_style=2)
stopp=unary_union([um([(-7.4,7.65),(-4.5,10.55),(-4.32,10.37),(-7.22,7.47)]),um([(-7.4,-7.65),(-4.5,-10.55),(-4.32,-10.37),(-7.22,-7.47)])])
open(D+'kontakte.part.txt','w').write(f'''partdown 3
part "Federclip MY-2016-02" {{
  material "Phosphor bronze" (density: 8800 kg/m3)
  color "#d8b24a"
  bought
  sketch b on xy(4.0 mm) {{ a = {poly(platte)} }}
  blech = extrude(b, 0.25 mm, down: true)
  sketch s on xy(3.8 mm) {{ a = {poly(stopp.geoms[0])}
    b = {poly(stopp.geoms[1])} }}
  anschlag = extrude(s, 1.5 mm, down: true)
  sketch l on xy(3.8 mm) {{ a = repeat(rect(2.0 mm, 0.25 mm), at: [[{CX-1.55} mm, 10.425 mm], [{CX+1.55} mm, 10.425 mm], [{CX-1.55} mm, -10.425 mm], [{CX+1.55} mm, -10.425 mm]]) }}
  beine = extrude(l, 2.0 mm, down: true)
  sketch f on xy(2.05 mm) {{ a = repeat(rect(2.0 mm, 1.1 mm), at: [[{CX-1.55} mm, 10.85 mm], [{CX+1.55} mm, 10.85 mm], [{CX-1.55} mm, -10.85 mm], [{CX+1.55} mm, -10.85 mm]]) }}
  fuesse = extrude(f, 0.25 mm, down: true)
  sketch n on xy(3.8 mm) {{ a = repeat(rect(2.0 mm, 3.3 mm), at: [[{CX-1} mm, 5.6 mm], [{CX-1} mm, -5.6 mm]]) }}
  federn = extrude(n, 0.4 mm, down: true)
'''+fr)
u="\n".join(f'  use {n} = part("{n}.part")' for n in ('haube','deckel','platine','zelle','kontakte'))
j="\n".join(f'  joint {n}_sitz = fixed(haube.ursprung, {n}.ursprung, same_way: true)' for n in ('deckel','platine','zelle','kontakte'))
open(D+'main.asm.txt','w').write(f'partdown 3\nassembly "Satzball Fernbedienung, flach mit Clip" {{\n{u}\n{j}\n}}\n')
json.dump({"title":"Fertiger Federclip","reason":"Fertig kaufbarer Federclip MY-2016-02 statt gebogener Messingkontakte. Dicke unverändert 5,2 mm."},open(D+'change.json','w'),ensure_ascii=False)
