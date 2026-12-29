"""Flache Clip-Version, drei Druckteile ohne Stuetzen: Haube, Bodenplatte, Clip; dazu Platine mit Federclip, Zelle. Ursprung Mitte, z=0 Rueckseite, +y oben."""
import numpy as np,json
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
from shapely.affinity import rotate
D='/tmp/flach/project/'
import os,sys
HIER=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HIER,'pcb','tools'))
import umriss as M
# Die Platine liegt um 180 Grad gedreht (LED unten), damit oben Platz fuer die breite Stuetze der Hakenleiste ist.
X0=1.3; SY=12.1; CX=-M.ZELLE[0]
U=M.UHR  # Uhr-Umriss, rundum 0,75 groesser
H=6.0; T=1.8; R=2.99; DZ=T-1.0   # Gesamthoehe, Bodenplatte (= Trennfuge), Kantenradius, Hoehenlage der Platine
DECKE=H-.9
def spl(P,n=80):
  P=P.exterior; Q=[P.interpolate(i/n,normalized=True) for i in range(n)]
  return "spline(["+", ".join(f"[{q.x:.3f} mm, {q.y:.3f} mm]" for q in Q)+"])" 
def poly(P): 
  c=list(P.exterior.coords)[:-1]; return "polygon(["+", ".join(f"[{a:.3f} mm, {b:.3f} mm]" for a,b in c)+"])"
fr='  frame ursprung = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}\n'
RUND=f"""  // why: Kante rundum ein Radius = halbe Höhe, geht über alle drei Druckteile durch
  sketch umriss on xy {{ o = {spl(U)} }}
  koerper = extrude(umriss, {H} mm)
  kante = fillet(edges(koerper.start, koerper.sides) + edges(koerper.end, koerper.sides), {R} mm)
"""
b=rotate(M.platine(),180,origin=(0,0))
rrect=lambda w,h,cy,r:box(-w/2+r,cy-h/2+r,w/2-r,cy+h/2-r).buffer(r,quad_segs=24)
SLOT=rrect(29.4,13.8,10.2,4.7)
def tasten(s,HB=5.0):
  taste=unary_union([rrect(28,12.4,10.2,4.0),box(14-HB,-6,14,8.2),box(-14,-6,-14+HB,8.2)]).buffer(1.7,quad_segs=10).buffer(-1.7,quad_segs=10)  # Schlitzecken innen r=1,0, aussen r=1,7
  sl=taste.buffer(.7,join_style=2).difference(taste).intersection(box(-20,.8,20,10.2)).union(rrect(29.4,13.8,10.2,4.7).difference(taste).intersection(box(-20,10.2,20,18)))
  sl=sl.buffer(.02,join_style=2).buffer(-.02,join_style=2).buffer(-.345,quad_segs=8).buffer(.345,quad_segs=8).simplify(.004)  # runde Schlitzenden
  t=[Polygon(p.exterior) for p in getattr(sl,'geoms',[sl]) if p.area>.1]; assert all(not p.interiors for p in sl.geoms); return [Polygon([(x,s*y) for x,y in p.exterior.coords]) for p in t]
SCHL=''.join(f"    s{i} = {poly(p)}\n" for i,p in enumerate(tasten(1)+tasten(-1)))
def balken():
  k=rrect(28,12.4,10.2,4.0).buffer(-.3); q=k.intersection(box(-13.4,11,13.4,15.3))
  oben=q.difference(box(-20,10,-9.5,14.4)).difference(box(-2,10,4.6,20)); unten=q.difference(box(-2,10,4.6,20))
  return list(oben.geoms)+[Polygon([(x,-y) for x,y in p.exterior.coords]) for p in unten.geoms]
BALK=''.join(f"    b{i} = {poly(p)}\n" for i,p in enumerate(balken()))
RT=.6; RX=[2.6*i for i in range(-3,4)]   # Rillentiefe, Lage
SX,SYS=7.0,-17.5          # Schrauben
WAND=20.0                 # innere Wand oben (gerade), dahinter die Nut fuer die Hakenleiste
ECK=box(-19,9.7,-12.0,17).intersection(U.buffer(-1.2)).difference(b.buffer(.2)).difference(SLOT.buffer(.25))
ECK=max(ECK.geoms,key=lambda q:q.area) if hasattr(ECK,'geoms') else ECK
ECK=ECK.buffer(-.35).buffer(.35).simplify(.01); print('Eckpfosten',[round(v,2) for v in ECK.bounds],round(ECK.area,1))
ECKU=Polygon([(x,-y) for x,y in ECK.exterior.coords]); assert ECKU.distance(b)>.15
# --- Haube
hb=f"""partdown 3
part "Haube mit zwei Tasten" {{
  material "PETG" (density: 1270 kg/m3)
  color "#e9e5dc"
  made by print(walls: 3, infill: 40)
{RUND}  boden_ab = cut(below: xy({T} mm))
  // why: Der Innenraum ist ein gerader Topf ohne nach innen ragenden Rand, damit nichts in der Luft gedruckt wird
  sketch innen on xy({DECKE} mm) {{ r = {spl(U.buffer(-1.6))} }}
  raum = cut(innen, depth: {DECKE-T:.2f} mm)
  // why: Oben ist die Wand innen gerade. Die V-Nut darin hält die Hakenleiste des Clips; ihre Flanken haben 45 Grad und drucken ohne Stützen.
  sketch wand on xy({DECKE} mm) {{ r = rect(20 mm, 0.4 mm, center: [0, {WAND+.2} mm]) }}
  wand_oben = extrude(wand, {DECKE-T:.2f} mm, down: true)
  sketch nut on yz(-9.5 mm) {{ r = polygon([[{WAND-.1} mm, 2.35 mm], [{WAND+.65} mm, 3.1 mm], [{WAND+.65} mm, 3.2 mm], [{WAND-.1} mm, 3.95 mm]]) }}
  hakennut = cut(nut, depth: -19 mm)
  // why: Über Federclip und Funkmodul sind die Tasten innen etwas dünner, damit sie beim Drücken nicht vorzeitig aufsetzen
  sketch clipluft on xy({DECKE+.3} mm) {{ r = repeat(rect(14.6 mm, 5.7 mm), at: [[-7.0 mm, 8.05 mm], [-7.0 mm, -8.05 mm]])
    m = repeat(rect(11.1 mm, 4.3 mm), at: [[8.75 mm, 7.35 mm], [8.75 mm, -7.35 mm]]) }}
  luft = cut(clipluft, depth: 0.35 mm)
  // Zwei volle Schraubdome am unteren Rand
  // why: Die Schrauben sitzen so weit innen, dass die Köpfe ganz in der ebenen Rückseite versinken. Der Dom reicht dafür unter die Tastenkante; dort ist er 45 Grad abgeschrägt, damit die Taste frei bleibt und er ohne Stützen druckt.
  sketch dome on xy({DECKE} mm) {{ d = repeat(rect(4.2 mm, 3.9 mm), at: [[-{SX} mm, -18.7 mm], [{SX} mm, -18.7 mm]]) }}
  schraubdome = extrude(dome, {DECKE-2.5:.2f} mm, down: true)
  sketch domfuss on yz({SX+2.1} mm) {{ d = polygon([[-18 mm, 2.5 mm], [-15.9 mm, 2.5 mm], [-15.9 mm, 3.75 mm], [-16.75 mm, 4.6 mm], [-18 mm, 4.6 mm]]) }}
  domfuss_a = extrude(domfuss, 4.2 mm, down: true)
  sketch domfuss_l on yz(-{SX-2.1} mm) {{ d = polygon([[-18 mm, 2.5 mm], [-15.9 mm, 2.5 mm], [-15.9 mm, 3.75 mm], [-16.75 mm, 4.6 mm], [-18 mm, 4.6 mm]]) }}
  domfuss_b = extrude(domfuss_l, 4.2 mm, down: true)
  // why: Zwei Tasten 28 x 12,4 mm. Die Gelenkstege sitzen ganz außen und sind so dick wie die Taste, damit sie beim Drücken an der Seite nicht verkippt.
  sketch tasten on xy({H} mm) {{
{SCHL}  }}
  schlitz = cut(tasten, depth: 0.95 mm)
  // why: Balken über die Tastenbreite, damit der Taster auch beim Drücken am Rand auslöst (Wunsch von David). Oben links ist er für den Kondensator ausgespart, in der Mitte flacher über dem Taster.
  sketch balken_tief on xy({DECKE} mm) {{
{BALK}  }}
  balken = extrude(balken_tief, 1.2 mm, down: true)
  sketch balken_flach on xy({DECKE} mm) {{ m = repeat(rect(6.8 mm, 4.3 mm), at: [[1.3 mm, 13.15 mm], [1.3 mm, -13.15 mm]]) }}
  balken_mitte = extrude(balken_flach, 0.8 mm, down: true)
  // why: Sieben fühlbare Rillen auf der oberen Taste. Sie sind eingelassen, weil die Haube mit den Tasten nach unten druckt, und haben 45-Grad-Flanken, damit sie ohne Stützen und ohne breite Brücken drucken. Sie liegen nur über dem dicken Balken.
  sketch rillen on xy({H} mm) {{ r = repeat(slot(from: [0, 12.2 mm], to: [0, 14.1 mm], width: 1.6 mm), at: [{', '.join(f'[{x:.1f} mm, 0]' for x in RX)}]) }}
  griffrillen = cut(rillen, depth: {RT} mm, draft: 45 deg)
  sketch nasen on xy({DECKE} mm) {{ n = repeat(circle(d: 3.0 mm), at: [[{X0} mm, {SY} mm], [{X0} mm, -{SY} mm]]) }}
  druecker = extrude(nasen, 0.9 mm, down: true)
  // Anschläge: über dem Chip und an den linken Platinenecken; rechts hält die Wand
  sketch halt_chip on xy({DECKE} mm) {{ h = rect(2.4 mm, 1.4 mm, center: [15.0 mm, 0]) }}
  chiphalter = extrude(halt_chip, 0.35 mm, down: true)
  sketch pfosten_plan on xy({DECKE} mm) {{ h = repeat(rect(3.0 mm, 2.6 mm), at: [[-16.4 mm, 11.0 mm], [-16.4 mm, -11.0 mm]]) }}
  pfosten = extrude(pfosten_plan, {DECKE-T-.9:.2f} mm, down: true)
  sketch ecken_plan on xy({DECKE} mm) {{ a = {poly(ECK)}
    b = {poly(ECKU)} }}
  eckpfosten = extrude(ecken_plan, {DECKE-T-.15:.2f} mm, down: true)
  // why: 1,6 mm für selbstfurchende M2-Schrauben
  sketch kern on xy(2.0 mm) {{ k = repeat(circle(d: 1.6 mm), at: [[-{SX} mm, {SYS} mm], [{SX} mm, {SYS} mm]]) }}
  kernloch = cut(kern, depth: -2.75 mm)
  frame licht_oben = place(origin: [0, -18.0 mm, {H} mm], z: [0, 0, 1])
  licht = hole(licht_oben, at: [0, 0], d: 1.0 mm, depth: 1 mm)
  frame print_bed = place(origin: [0, 0, {H} mm], z: [0, 0, 1], x: [1, 0, 0])
"""
hb=hb.replace('hakennut = cut(nut, depth: -19 mm)','hakennut = cut(nut, depth: 19 mm)').replace('sketch nut on yz(-9.5 mm)','sketch nut on yz(9.5 mm)')
hb=hb.replace('sketch kern on xy(2.0 mm)','sketch kern on xy(4.75 mm)').replace('cut(kern, depth: -2.75 mm)','cut(kern, depth: 2.75 mm)')
open(D+'haube.part.txt','w').write(hb+fr)
# --- Clip: Fuss in der Bodenplatte, Haken oben hinter der Haubenwand, Arm unten
A=1.6; G=2.0; YE=-5.0; BC=9.0
yb=16.4; ri=G/2; cz=-ri
fuss=Polygon([(YE,0),(YE,.25),(YE-.65,.9),(YE,1.55),(YE,T),(15.6,T),(15.6,2.4),(16.8,3.6),(20.1,3.6),(WAND+.5,3.2),(WAND+.5,3.15),(WAND-.15,2.5),(WAND-.15,T),(26,T),(26,0)])
ring=Point(yb,cz).buffer(ri+A,quad_segs=40).difference(Point(yb,cz).buffer(ri,quad_segs=40)).intersection(box(yb,-9,30,.9))
f=lambda y:-G+(G-.25)*min(max((yb-y)/(yb+6),0),1)**1.15
inn=[(y,f(y)) for y in np.linspace(yb+.05,-6,50)]+[(-7.2,-.3),(-9,-.55),(-11,-1.0),(-14.0,-1.9)]
mid=LineString(inn).parallel_offset(A/2,'left',join_style=1)
if mid.centroid.y>LineString(inn).centroid.y: mid=LineString(inn).parallel_offset(A/2,'right',join_style=1)
P=unary_union([ring,mid.buffer(A/2,quad_segs=20)])
spalt=Polygon(inn+[(-24,-5),(-24,0),(yb,0)]).buffer(0).union(Point(yb,cz).buffer(ri,quad_segs=40))
P=P.difference(spalt); P=max(P.geoms,key=lambda q:q.area) if hasattr(P,'geoms') else P
P=P.buffer(-.5,quad_segs=8).buffer(.5,quad_segs=8)
P=Polygon(P.exterior).simplify(.02); print('Cliparm',[round(v,2) for v in P.bounds],P.is_valid)
def innen(P,d):
  P=np.array(P.exterior.coords)[:-1]; a=P-np.roll(P,1,0); b_=np.roll(P,-1,0)-P; sg=1 if Polygon(P).exterior.is_ccw else -1
  r=lambda v:sg*np.stack([-v[:,1],v[:,0]],1)
  na=r(a)/np.hypot(*a.T)[:,None]; nb=r(b_)/np.hypot(*b_.T)[:,None]; m=na+nb; m*=(2/(m**2).sum(1))[:,None]; return Polygon(P+m*d)
Q=innen(P,.4); assert Q.is_valid
cl=f"""partdown 3
part "Hosenclip" {{
  material "PETG" (density: 1270 kg/m3)
  color "#2b2f36"
  made by print(walls: 4, infill: 100)
{RUND}  // Fuß: füllt den Ausschnitt der Bodenplatte, unten mit Federkante, oben mit Hakenleiste.
  // why: Die Hakenleiste ist über die ganze Clipbreite keilförmig abgestützt, damit sie nicht abbricht (Wunsch von David). Dafür liegt die Platine um 180 Grad gedreht.
  oben_ab = cut(above: xy({T} mm))
  sketch fuss on yz({BC} mm) {{ f = {poly(fuss.intersection(box(-9,0,26,T)))} }}
  fuss_form = cut(fuss, outside: true)
  sketch breite on xy {{ r = rect({2*BC} mm, 60 mm) }}
  fuss_breite = cut(breite, outside: true)
  sketch haken on yz(-{BC} mm) {{ f = {poly(fuss.intersection(box(15,1.0,WAND+.6,4.5)))} }}
  hakenleiste = extrude(haken, {2*BC} mm)
  // why: Arm und Fuß sind ein Teil. Auf der Seite gedruckt laufen die Lagen entlang der Feder, so bricht sie nicht zwischen den Lagen.
  sketch profil on yz(-{BC-.4} mm) {{ p = {poly(P)} }}
  arm = extrude(profil, {2*BC-.8} mm)
  sketch rand_a on yz(-{BC} mm) {{ p = {poly(Q)} }}
  sketch rand_b on yz({BC-.4} mm) {{ p = {poly(P)} }}
  sketch rand_c on yz({BC} mm) {{ p = {poly(Q)} }}
  fase_a = loft([rand_a, profil])
  fase_b = loft([rand_b, rand_c])
  // why: Die schrägen Flanken halten die Bodenplatte an der Haube und bleiben auf der Seite gedruckt stützfrei
  sketch flanken on xz {{
    a = polygon([[{BC+.1} mm, 0.4 mm], [{BC+.1} mm, {T+.15:.2f} mm], [{BC-T-.15+.5:.2f} mm, {T+.15:.2f} mm]])
    b = polygon([[-{BC+.1} mm, 0.4 mm], [-{BC+.1} mm, {T+.15:.2f} mm], [-{BC-T-.15+.5:.2f} mm, {T+.15:.2f} mm]]) }}
  flanke = cut(flanken)
  frame print_bed = place(origin: [-{BC} mm, 0, 0], z: [-1, 0, 0])
"""
open(D+'clip.part.txt','w').write(cl+fr)
# --- Bodenplatte
c=.15
KEG="".join(f"""  sketch kegel_a{n} on xy(0.29 mm) {{ k = circle(d: 4.1 mm, center: [{x} mm, {SYS} mm]) }}
  sketch kegel_b{n} on xy(1.19 mm) {{ k = circle(d: 2.3 mm, center: [{x} mm, {SYS} mm]) }}
  senkung{n} = cut(loft: [kegel_a{n}, kegel_b{n}])
""" for n,x in ((1,-SX),(2,SX)))
bp=f"""partdown 3
part "Bodenplatte" {{
  material "PETG" (density: 1270 kg/m3)
  color "#2b2f36"
  made by print(walls: 4, infill: 100)
{RUND}  oben_ab = cut(above: xy({T} mm))
  // Ausschnitt für den Clip, von oben eingeschoben; die Flanken sind 45 Grad geneigt
  sketch ausschnitt on xz({-(YE-c)} mm) {{ a = polygon([[-{BC+c} mm, -1 mm], [{BC+c} mm, -1 mm], [{BC+c} mm, {.4+c:.2f} mm], [{BC+c-1.5+.0} mm, {.4+c+1.5:.2f} mm], [-{BC+c-1.5} mm, {.4+c+1.5:.2f} mm], [-{BC+c} mm, {.4+c:.2f} mm]]) }}
  clipfenster = cut(ausschnitt, depth: 30 mm)
  sketch federnut on yz(9.4 mm) {{ n = polygon([[{YE-c+.02:.2f} mm, 0.13 mm], [{YE-c-.75:.2f} mm, 0.9 mm], [{YE-c+.02:.2f} mm, 1.67 mm]]) }}
  nut_unten = cut(federnut, depth: 18.8 mm)
  // why: Verdickung unter den Schrauben, damit der Senkkopf Material hat; sie zentriert zugleich die Haube
  sketch polster on xy({T} mm) {{ p = repeat(rect(4.2 mm, 4.0 mm, corner: 0.4 mm), at: [[-{SX} mm, -17.8 mm], [{SX} mm, -17.8 mm]]) }}
  schraubpolster = extrude(polster, 0.6 mm)
  sketch loch on xy(2.4 mm) {{ l = repeat(circle(d: 2.3 mm), at: [[-{SX} mm, {SYS} mm], [{SX} mm, {SYS} mm]]) }}
  durchgang = cut(loch, depth: 2.4 mm)
  // Senkung für M2 Senkkopf (Kopf 3,8 mm)
  sketch kopf on xy(0.3 mm) {{ k = repeat(circle(d: 4.1 mm), at: [[-{SX} mm, {SYS} mm], [{SX} mm, {SYS} mm]]) }}
  kopfraum = cut(kopf, depth: 0.3 mm)
{KEG}  frame print_bed = place(origin: [0, 0, 0], z: [0, 0, -1])
"""
open(D+'bodenplatte.part.txt','w').write(bp+fr)
# --- Schrauben: DIN 965 M2 x 4, Kopf 3,8 mm; Kopfoberseite dort, wo der Kegel aufsitzt
ZK=.46
sc={n:f"""  sketch s{n}a on xy({ZK} mm) {{ k = circle(d: 3.8 mm, center: [{x} mm, {SYS} mm]) }}
  sketch s{n}b on xy({ZK+.9:.2f} mm) {{ k = circle(d: 2.0 mm, center: [{x} mm, {SYS} mm]) }}
  kopf{n} = loft([s{n}a, s{n}b])
  sketch s{n}c on xy({ZK+.89:.2f} mm) {{ k = circle(d: 2.0 mm, center: [{x} mm, {SYS} mm]) }}
  schaft{n} = extrude(s{n}c, {2.45-ZK-.89:.2f} mm)
  sketch s{n}d on xy(2.44 mm) {{ k = circle(d: 1.55 mm, center: [{x} mm, {SYS} mm]) }}
  gewinde{n} = extrude(s{n}d, {ZK+4-2.44:.2f} mm)
  sketch s{n}e on xy({ZK+.5:.2f} mm) {{ k = rect(1.9 mm, 0.45 mm, center: [{x} mm, {SYS} mm]) + rect(0.45 mm, 1.9 mm, center: [{x} mm, {SYS} mm]) }}
  kreuz{n} = cut(s{n}e, depth: 0.5 mm)
""" for n,x in ((1,-SX),(2,SX))}
for n in sc: open(D+f'schraube_{n}.part.txt','w').write(f"""partdown 3
part "Senkkopfschraube M2 x 4 ({n})" {{
  material "304 stainless"
  color "#b8bcc2"
  bought
  designation "DIN 965 M2 x 4"
  // rough: Gewinde vereinfacht; im Dom ist nur der Kern (1,55 mm) gezeichnet, weil sich das Gewinde dort einschneidet
{sc[n]}"""+fr)
# --- Platine + Teile
pl=f'''partdown 3
part "Platine mit Modul und Tastern" {{
  material "FR4" (density: 1850 kg/m3)
  color "#1f6b3a"
  bought
  sketch p on xy(1.8 mm) {{ o = {poly(b)} }}
  platte = extrude(p, 0.8 mm)
  sketch m on xy(2.6 mm) {{ o = rect(13 mm, 18 mm, center: [10.2 mm, 0]) }}
  modul = extrude(m, 2.05 mm)
  sketch t on xy(2.6 mm) {{ o = repeat(rect(5.1 mm, 5.1 mm), at: [[{X0} mm, {SY} mm], [{X0} mm, -{SY} mm]]) }}
  taster = extrude(t, 1.0 mm)
  sketch k on xy(3.6 mm) {{ o = repeat(circle(d: 2 mm), at: [[{X0} mm, {SY} mm], [{X0} mm, -{SY} mm]]) }}
  knopf = extrude(k, 0.5 mm)
  sketch c on xy(2.6 mm) {{ o = rect(3.2 mm, 1.6 mm, center: [-12.1 mm, 12.6 mm]) }}
  kondensator = extrude(c, 1.6 mm)
  sketch l on xy(2.6 mm) {{ o = repeat(rect(2.0 mm, 1.25 mm), at: [[0, -17.35 mm], [0, -15.45 mm]]) }}
  led = extrude(l, 0.8 mm)
'''
open(D+'platine.part.txt','w').write(pl+fr)
open(D+'zelle.part.txt','w').write(f'''partdown 3
part "Knopfzelle CR2016" {{
  material "Steel" (density: 7900 kg/m3)
  color "#c9ccd1"
  bought
  sketch z on xy(2.6 mm) {{ o = circle(d: 20.0 mm, center: [{CX} mm, 0]) }}
  zelle = extrude(z, 1.6 mm)
'''+fr)
# Federclip MY-2016-02 nach Zeichnung: Blech 0,25, gesamt 2,2 hoch, Öffnung nach links
def um(P): return Polygon([(CX-a,-b) for a,b in P])
u=[(-7.4,7.65),(-4.5,10.55),(5.0,10.55),(7.8,7.0),(6.3,0)]; u+=[(a,-b) for a,b in u[-2::-1]]
platte=um(u); innenkante=platte.buffer(-.25,join_style=2)
stopp=unary_union([um([(-7.4,7.65),(-4.5,10.55),(-4.32,10.37),(-7.22,7.47)]),um([(-7.4,-7.65),(-4.5,-10.55),(-4.32,-10.37),(-7.22,-7.47)])])
open(D+'kontakte.part.txt','w').write(f'''partdown 3
part "Federclip MY-2016-02" {{
  material "Phosphor bronze" (density: 8800 kg/m3)
  color "#d8b24a"
  bought
  sketch b on xy(4.8 mm) {{ a = {poly(platte)} }}
  blech = extrude(b, 0.25 mm, down: true)
  sketch s on xy(4.6 mm) {{ a = {poly(stopp.geoms[0])}
    b = {poly(stopp.geoms[1])} }}
  anschlag = extrude(s, 1.5 mm, down: true)
  sketch l on xy(4.6 mm) {{ a = repeat(rect(2.0 mm, 0.25 mm), at: [[{CX-1.55} mm, 10.425 mm], [{CX+1.55} mm, 10.425 mm], [{CX-1.55} mm, -10.425 mm], [{CX+1.55} mm, -10.425 mm]]) }}
  beine = extrude(l, 2.0 mm, down: true)
  sketch f on xy(2.85 mm) {{ a = repeat(rect(2.0 mm, 1.1 mm), at: [[{CX-1.55} mm, 10.85 mm], [{CX+1.55} mm, 10.85 mm], [{CX-1.55} mm, -10.85 mm], [{CX+1.55} mm, -10.85 mm]]) }}
  fuesse = extrude(f, 0.25 mm, down: true)
  sketch n on xy(4.6 mm) {{ a = repeat(rect(2.0 mm, 3.3 mm), at: [[{CX+1} mm, 5.6 mm], [{CX+1} mm, -5.6 mm]]) }}
  federn = extrude(n, 0.4 mm, down: true)
'''+fr)
u="\n".join(f'  use {n} = part("{n}.part")' for n in ('haube','bodenplatte','clip','schraube_1','schraube_2','platine','zelle','kontakte'))
j="\n".join(f'  joint {n}_sitz = fixed(haube.ursprung, {n}.ursprung, same_way: true)' for n in ('bodenplatte','clip','schraube_1','schraube_2','platine','zelle','kontakte'))
open(D+'main.asm.txt','w').write(f'partdown 3\nassembly "Satzball Fernbedienung, flach mit Clip" {{\n{u}\n{j}\n}}\n')
json.dump({"title":"Ecken an Schlitzen und Rillen verrundet","reason":"Wunsch: keine spitzen Ecken mehr."},open(D+'change.json','w'),ensure_ascii=False)
