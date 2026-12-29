"""Flache Clip-Version mit Super52840 (XIAO-Klon): Haube, Bodenplatte, Clip und Einsatz, alles ohne Stuetzen druckbar. Ursprung Mitte, z=0 Rueckseite, +y oben."""
import numpy as np,json
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
from shapely.affinity import rotate
D='/tmp/flach/project/'
import os
HIER=os.path.dirname(os.path.abspath(__file__))
UHR=Polygon(json.load(open(os.path.join(HIER,'uhr-umriss.json')))).buffer(0.75,quad_segs=32)
BREIT,HOCH=3.0,0.5                 # jede Haelfte um so viel nach aussen gerueckt, Rundungen bleiben gleich
U=Polygon([(x+(BREIT if x>0 else -BREIT if x<0 else 0),y*(1+HOCH/21.75)) for x,y in UHR.exterior.coords]).buffer(0)
H=8.6; T=1.8; R=4.29      # Gesamthoehe, Bodenplatte (= Trennfuge), Kantenradius
DECKE=H-.9
X0,SY=-2.6,13.5           # Taster
CX=-10.3                  # Mitte Zelle und Halter
HZ=1.9; HH=5.08           # Halter Keystone 1058: Unterkante (offene Seite zur Bodenplatte), Hoehe laut Zeichnung
BX,BB,BL=11.2,17.8,21.0   # Board: Mitte, Breite, Laenge
BY=2.5                    # Board nach oben geschoben, damit die untere Taste nicht vorher auf der USB-Buchse aufsetzt (Masse aus dem Angebotsbild)
HALTER=unary_union([Point(CX,0).buffer(11.18,quad_segs=48).intersection(box(CX-8,-12,CX+8,12)),box(CX-3.45,-14.2,CX+3.45,14.2)]).buffer(.6,quad_segs=8).buffer(-.6,quad_segs=8)
HALTER=HALTER.union(Point(CX,0).buffer(.1)).buffer(0)
ZELLE=Point(CX,0).buffer(10.0,quad_segs=48)
FAHNEN=box(CX-1.75,-15.0,CX+1.75,15.0)   # am Halterende umgebogen, mit Loetstelle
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
rrect=lambda w,h,cy,r:box(-w/2+r,cy-h/2+r,w/2-r,cy+h/2-r).buffer(r,quad_segs=24)
SLOT=rrect(29.4,13.8,10.2,4.7)
def tasten(s,HB=5.0):
  taste=unary_union([rrect(28,12.4,10.2,4.0),box(14-HB,-6,14,8.2),box(-14,-6,-14+HB,8.2)]).buffer(1.7,quad_segs=10).buffer(-1.7,quad_segs=10)  # Schlitzecken innen r=1,0, aussen r=1,7
  sl=taste.buffer(.7,join_style=2).difference(taste).intersection(box(-20,.8,20,10.2)).union(rrect(29.4,13.8,10.2,4.7).difference(taste).intersection(box(-20,10.2,20,18)))
  sl=sl.buffer(.02,join_style=2).buffer(-.02,join_style=2).buffer(-.345,quad_segs=8).buffer(.345,quad_segs=8).simplify(.004)  # runde Schlitzenden
  t=[Polygon(p.exterior) for p in getattr(sl,'geoms',[sl]) if p.area>.1]; assert all(not p.interiors for p in sl.geoms); return [Polygon([(x,s*y) for x,y in p.exterior.coords]) for p in t]
SCHL=''.join(f"    s{i} = {poly(p)}\n" for i,p in enumerate(tasten(1)+tasten(-1)))
def balken():
  k=rrect(28,12.4,10.2,4.0).buffer(-.3)
  t=k.intersection(unary_union([box(-13.4,14.6,X0-3.3,15.9),box(X0+3.3,11,13.4,15.4)])).difference(box(X0-3.4,10,X0+3.4,20))
  return [q for s in(1,-1) for q in [Polygon([(x,s*y) for x,y in p.exterior.coords]) for p in t.geoms]]
BALK=''.join(f"    b{i} = {poly(p)}\n" for i,p in enumerate(balken()))
RT=.6; RX=[2.6*i for i in range(-2,3)]   # Rillentiefe, Lage
SX,SYS=8.0,-16.95         # Schrauben
WAND=20.5                 # innere Wand oben (gerade), dahinter die Nut fuer die Hakenleiste
def poly2(L): return ' '.join(f'\n    e{i} = {poly(p)}' for i,p in enumerate(L))+'\n  '
def eck(d): return box(-30,6.0,-15.25,20).intersection(U.buffer(-d)).difference(unary_union([HALTER.buffer(.35),ZELLE.buffer(.35),SLOT.buffer(.3)]))
def eckp(d):
  e=eck(d).buffer(-.5,quad_segs=8).buffer(.5,quad_segs=8).simplify(.01); e=max(getattr(e,'geoms',[e]),key=lambda q:q.area); return [e,Polygon([(x,-y) for x,y in e.exterior.coords])]
ECK,ECKW=eckp(2.0),eckp(1.4)
print('Eckpfosten',[(round(e.area,1),[round(v,1) for v in e.bounds]) for e in ECK])
# --- Haube
hb=f"""partdown 3
part "Haube mit zwei Tasten" {{
  material "PETG" (density: 1270 kg/m3)
  color "#e9e5dc"
  made by print(walls: 3, infill: 40)
{RUND}  boden_ab = cut(below: xy({T} mm))
  // why: Der Innenraum ist ein gerader Topf ohne nach innen ragenden Rand, damit nichts in der Luft gedruckt wird
  // why: Zur Oberseite hin wird der Innenraum in Stufen enger, damit die Wand hinter der grossen Aussenrundung überall über 0,7 mm dick bleibt
  sketch innen on xy({DECKE} mm) {{ r = {spl(U.buffer(-3.0))} }}
  raum = cut(innen, depth: {DECKE-T:.2f} mm)
  sketch innen_b on xy(7.4 mm) {{ r = {spl(U.buffer(-2.5))} }}
  raum_b = cut(innen_b, depth: {7.4-T:.2f} mm)
  sketch innen_d on xy(7.05 mm) {{ r = {spl(U.buffer(-2.1))} }}
  raum_d = cut(innen_d, depth: {7.05-T:.2f} mm)
  sketch innen_c on xy(6.5 mm) {{ r = {spl(U.buffer(-1.6))} }}
  raum_c = cut(innen_c, depth: {6.5-T:.2f} mm)
  // why: Oben ist die Wand innen gerade. Die V-Nut darin hält die Hakenleiste des Clips; ihre Flanken haben 45 Grad und drucken ohne Stützen.
  sketch wand on xy(6.4 mm) {{ r = rect(20 mm, 0.4 mm, center: [0, {WAND+.2} mm]) }}
  wand_oben = extrude(wand, {6.4-T:.2f} mm, down: true)
  sketch nut on yz(-9.5 mm) {{ r = polygon([[{WAND-.1} mm, 2.35 mm], [{WAND+.65} mm, 3.1 mm], [{WAND+.65} mm, 3.2 mm], [{WAND-.1} mm, 3.95 mm]]) }}
  hakennut = cut(nut, depth: -19 mm)
  // Zwei volle Schraubdome am unteren Rand
  // why: Die Schrauben sitzen so weit innen, dass die Köpfe ganz in der ebenen Rückseite versinken. Der Dom reicht dafür unter die Tastenkante; dort ist er 45 Grad abgeschrägt, damit die Taste frei bleibt und er ohne Stützen druckt.
  sketch dome on xy({DECKE} mm) {{ d = repeat(rect(4.2 mm, 3.05 mm), at: [[-{SX} mm, -18.275 mm], [{SX} mm, -18.275 mm]]) }}
  schraubdome = extrude(dome, {DECKE-2.5:.2f} mm, down: true)
  sketch dome_b on xy(6.5 mm) {{ d = repeat(rect(4.2 mm, 4.15 mm), at: [[-{SX} mm, -18.825 mm], [{SX} mm, -18.825 mm]]) }}
  schraubdome_b = extrude(dome_b, 4.0 mm, down: true)
  sketch domfuss on yz({SX+2.1} mm) {{ d = polygon([[-18 mm, 2.5 mm], [-15.35 mm, 2.5 mm], [-15.35 mm, 4.7 mm], [-16.75 mm, 6.2 mm], [-18 mm, 6.2 mm]]) }}
  domfuss_a = extrude(domfuss, 4.2 mm, down: true)
  sketch domfuss_l on yz(-{SX-2.1} mm) {{ d = polygon([[-18 mm, 2.5 mm], [-15.35 mm, 2.5 mm], [-15.35 mm, 4.7 mm], [-16.75 mm, 6.2 mm], [-18 mm, 6.2 mm]]) }}
  domfuss_b = extrude(domfuss_l, 4.2 mm, down: true)
  // why: Zwei Tasten 28 x 12,4 mm. Die Gelenkstege sitzen ganz außen und sind so dick wie die Taste, damit sie beim Drücken an der Seite nicht verkippt.
  sketch tasten on xy({H} mm) {{
{SCHL}  }}
  schlitz = cut(tasten, depth: 0.95 mm)
  // why: Balken über die Tastenbreite, damit der Taster auch beim Drücken am Rand auslöst (Wunsch von David). Über dem Batteriehalter ist er bis an den Tastenrand ausgespart, über dem Taster sitzt eine runde Nase.
  sketch balken_tief on xy({DECKE} mm) {{
{BALK}  }}
  balken = extrude(balken_tief, {DECKE-6.2:.2f} mm, down: true)
  sketch balken_flach on xy({DECKE} mm) {{ m = repeat(rect(6.8 mm, 4.4 mm), at: [[{X0} mm, 13.2 mm], [{X0} mm, -13.2 mm]]) }}
  balken_mitte = extrude(balken_flach, {DECKE-6.5:.2f} mm, down: true)
  sketch nasen on xy({DECKE} mm) {{ n = repeat(circle(d: 4.4 mm), at: [[{X0} mm, {SY} mm], [{X0} mm, -{SY} mm]]) }}
  druecker = extrude(nasen, {DECKE-6.2:.2f} mm, down: true)
  // why: Fünf fühlbare Rillen auf der oberen Taste. Sie sind eingelassen, weil die Haube mit den Tasten nach unten druckt, und haben 45-Grad-Flanken, damit sie ohne Stützen und ohne breite Brücken drucken. Sie liegen nur über dem dicken Balken.
  sketch rillen on xy({H} mm) {{ r = repeat(slot(from: [0, 12.2 mm], to: [0, 14.1 mm], width: 1.6 mm), at: [{', '.join(f'[{x:.1f} mm, 0]' for x in RX)}]) }}
  griffrillen = cut(rillen, depth: {RT} mm, draft: 45 deg)
  // Anschläge zwischen den Tasten: links über dem Batteriehalter, rechts über dem Board
  sketch halt_a on xy({DECKE} mm) {{ h = rect(4.0 mm, 1.4 mm, center: [{CX} mm, 0]) }}
  halter_zelle = extrude(halt_a, {DECKE-HZ-HH-.1:.2f} mm, down: true)
  sketch halt_b on xy({DECKE} mm) {{ h = rect(5.0 mm, 1.4 mm, center: [{BX} mm, 0]) }}
  halter_board = extrude(halt_b, {DECKE-4.4:.2f} mm, down: true)
  // why: Zwei Eckpfosten halten den Batteriehalter an der linken Seite; sie stehen neben den Tasten und drucken ohne Stützen
  sketch ecken_plan on xy({DECKE} mm) {{ {poly2(ECK)} }}
  eckpfosten = extrude(ecken_plan, {DECKE-T-.15:.2f} mm, down: true)
  sketch ecken_wand on xy(6.4 mm) {{ {poly2(ECKW)} }}
  eckpfosten_wand = extrude(ecken_wand, {6.4-T-.15:.2f} mm, down: true)
  // why: 1,6 mm für selbstfurchende M2-Schrauben
  sketch kern on xy(2.0 mm) {{ k = repeat(circle(d: 1.6 mm), at: [[-{SX} mm, {SYS} mm], [{SX} mm, {SYS} mm]]) }}
  kernloch = cut(kern, depth: -2.75 mm)
  frame print_bed = place(origin: [0, 0, {H} mm], z: [0, 0, 1], x: [1, 0, 0])
"""
hb=hb.replace('hakennut = cut(nut, depth: -19 mm)','hakennut = cut(nut, depth: 19 mm)').replace('sketch nut on yz(-9.5 mm)','sketch nut on yz(9.5 mm)')
hb=hb.replace('sketch kern on xy(2.0 mm)','sketch kern on xy(4.75 mm)').replace('cut(kern, depth: -2.75 mm)','cut(kern, depth: 2.75 mm)')
open(D+'haube.part.txt','w').write(hb+fr)
# --- Clip: Fuss in der Bodenplatte, Haken oben hinter der Haubenwand, Arm unten
A=1.6; G=2.0; YE=-5.0; BC=9.0
yb=16.4; ri=G/2; cz=-ri
fuss=Polygon([(YE,0),(YE,.25),(YE-.65,.9),(YE,1.55),(YE,T),(17.1,T),(17.1,2.4),(18.3,3.6),(20.6,3.6),(WAND+.5,3.2),(WAND+.5,3.15),(WAND-.15,2.5),(WAND-.15,T),(26,T),(26,0)])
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
  // why: Die Hakenleiste ist über die ganze Clipbreite keilförmig abgestützt, damit sie nicht abbricht (Wunsch von David).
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
  sketch polster on xy({T} mm) {{ p = repeat(rect(4.2 mm, 4.0 mm, corner: 0.4 mm), at: [[-{SX} mm, -17.25 mm], [{SX} mm, -17.25 mm]]) }}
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
# --- Einsatz: Rahmen, der Zelle, Board, Taster und Diode festhaelt
innen=U.buffer(-1.8,quad_segs=24)
taster=[box(X0-3.3,s*SY-3.3,X0+3.3,s*SY+3.3) for s in(1,-1)]
beine=[box(X0,s*SY+q*2.25-.9,1.35,s*SY+q*2.25+.9) for s in(1,-1) for q in(1,-1)]  # beide rechten Beine, hochgebogen
frei=[HALTER.buffer(.35),ZELLE.buffer(.25),FAHNEN.buffer(.4),box(BX-BB/2-.2,BY-BL/2-.2,BX+BB/2+.3,BY+BL/2+.2),box(BX-4.8,BY-12.2,BX+4.8,BY-10),box(-40,-40,-5.5,40),
  box(4.0,-13.8,10.0,-11.6),box(-9.7,16.8,9.7,30),box(-SX-2.4,-30,-SX+2.4,-15.1),box(SX-2.4,-30,SX+2.4,-15.1)]+taster+beine
ein=innen.difference(unary_union(frei)); ein=ein.buffer(-.34,quad_segs=8).buffer(.34,quad_segs=8)
teile=sorted(getattr(ein,'geoms',[ein]),key=lambda q:-q.area); print('Einsatz',[(round(q.area,1),[round(v,1) for v in q.bounds]) for q in teile])
teile=[teile[0].simplify(.01)]; ein=teile[0]
def loch(P):
  t=poly(P)
  for i in P.interiors: t+=" - "+poly(Polygon(i))
  return t
zapf=[Polygon(q.exterior).simplify(.01) for q in unary_union([box(15.4,sy*11.6,19.2,sy*14.6 if sy<0 else 16.6) for sx in(1,) for sy in(1,-1)]).intersection(U.buffer(-3.2)).intersection(ein).buffer(-.3).buffer(.3).geoms]
print('Zapfen',[round(z.area,1) for z in zapf])
open(D+'einsatz.part.txt','w').write(f'''partdown 3
part "Einsatz (Halter für die Elektronik)" {{
  material "PETG" (density: 1270 kg/m3)
  color "#7f8a94"
  made by print(walls: 3, infill: 100)
  // why: Hält Board, Taster und Diode an ihrem Platz und den Batteriehalter von rechts, ohne eigene Platine. Unten offen, die Teile liegen auf der Bodenplatte auf.
  sketch rahmen on xy(1.9 mm) {{
{chr(10).join(f'    r{i} = {loch(q)}' for i,q in enumerate(teile))} }}
  platte = extrude(rahmen, 2.5 mm)
  // why: Zwei Zapfen reichen bis unter die Haube und halten den Einsatz unten. Sie stehen neben den Tasten.
  sketch zapfen on xy(4.4 mm) {{
'''+"".join(f"    z{i} = {poly(z)}\n" for i,z in enumerate(zapf))+f'''  }}
  stuetzen = extrude(zapfen, {DECKE-.1-4.4:.2f} mm)
  frame print_bed = place(origin: [0, 0, 1.9 mm], z: [0, 0, -1])
'''+fr)
# --- Kaufteile
xl,yu=BX-BB/2,BY-BL/2
pads=", ".join(f"[{x:.2f} mm, {BY+2.54*i:.2f} mm]" for x in(xl+.9,BX+BB/2-.9) for i in range(-3,4))
open(D+'board.part.txt','w').write(f'''partdown 3
part "Super52840 (nRF52840-Board)" {{
  material "FR4" (density: 1850 kg/m3)
  color "#23262b"
  bought
  // rough: Umriss und Lage der Teile aus dem Angebotsbild; Höhe mit USB-Buchse angenommen 4,5 mm (bitte messen)
  sketch p on xy(1.8 mm) {{ o = rect({BB} mm, {BL} mm, center: [{BX} mm, {BY} mm], corner: 1.8 mm) }}
  platte = extrude(p, 1.1 mm)
  sketch l on xy(2.9 mm) {{ o = repeat(circle(d: 1.0 mm), at: [{pads}]) }}
  loecher = cut(l, depth: 1.1 mm)
  sketch u on xy(2.9 mm) {{ o = rect(8.9 mm, 7.4 mm, center: [{BX} mm, {yu-1.1+3.7:.2f} mm], corner: 0.3 mm) }}
  usb_buchse = extrude(u, 3.4 mm)
  sketch m on xz({-(yu-1.1):.2f} mm) {{ o = slot(from: [{BX-2.9} mm, 4.6 mm], to: [{BX+2.9} mm, 4.6 mm], width: 2.5 mm) }}
  usb_oeffnung = cut(m, depth: 5 mm)
  sketch c on xy(2.9 mm) {{ o = rect(7.2 mm, 7.2 mm, center: [{xl+9.1:.2f} mm, {BY+4.6} mm])
    f = rect(2.4 mm, 3.6 mm, center: [{BX+4.9:.2f} mm, {BY+5.4} mm]) }}
  chips = extrude(c, 0.9 mm)
  sketch a on xy(2.9 mm) {{ o = rect(7.0 mm, 1.8 mm, center: [{xl+11.8:.2f} mm, {BY+9.3} mm]) }}
  antenne = extrude(a, 1.1 mm)
  sketch d on xy(2.9 mm) {{ o = rect(1.2 mm, 1.2 mm, center: [{xl+3.2:.2f} mm, {yu+3.9:.2f} mm]) }}
  led = extrude(d, 0.7 mm)
  sketch t on xy(2.9 mm) {{ o = rect(2.0 mm, 2.8 mm, center: [{BX+BB/2-3.0:.2f} mm, {yu+2.4:.2f} mm]) }}
  reset = extrude(t, 0.8 mm)
'''+fr)
open(D+'zelle.part.txt','w').write(f'''partdown 3
part "Knopfzelle CR2032" {{
  material "Steel" (density: 7900 kg/m3)
  color "#c9ccd1"
  bought
  // rough: Höhenlage im Halter geschätzt
  sketch z on xy({HZ+.8:.2f} mm) {{ o = circle(d: 20.0 mm, center: [{CX} mm, 0]) }}
  zelle = extrude(z, 3.2 mm)
'''+fr)
bl=HALTER.difference(Point(CX,0).buffer(10.135,quad_segs=48))
open(D+'halter.part.txt','w').write(f'''partdown 3
part "Batteriehalter Keystone 1058" {{
  material "PPS" (density: 1600 kg/m3)
  color "#cdb98f"
  bought
  designation "Keystone 1058"
  // rough: Umriss nach der Herstellerzeichnung, Federn vereinfacht; offene Seite zeigt zur Bodenplatte
  sketch o on xy({HZ+HH:.2f} mm) {{ o = {poly(HALTER)} }}
  boden = extrude(o, 1.0 mm, down: true)
  sketch w on xy({HZ+HH-.9:.2f} mm) {{ {poly2([p.buffer(-.02).simplify(.01) for p in bl.geoms if p.area>1])} }}
  wand = extrude(w, {HH-.9:.2f} mm, down: true)
'''+fr)
open(D+'fahnen.part.txt','w').write(f'''partdown 3
part "Lötfahnen des Halters" {{
  material "Phosphor bronze" (density: 8800 kg/m3)
  color "#d8b24a"
  bought
  // why: Die Fahnen sind an der Stirnseite des Halters umgebogen, damit sie nicht unter der Taste liegen
  sketch f on xy({HZ+HH:.2f} mm) {{ o = repeat(rect(3.5 mm, 0.18 mm), at: [[{CX} mm, 14.3 mm], [{CX} mm, -14.3 mm]]) }}
  fahnen = extrude(f, 1.9 mm, down: true)
'''+fr)
for n,s in(('oben',1),('unten',-1)):
  y=s*SY
  open(D+f'taster_{n}.part.txt','w').write(f'''partdown 3
part "Taster 6 x 6 x 4,3 ({n})" {{
  material "PA66" (density: 1400 kg/m3)
  color "#2f3338"
  bought
  sketch g on xy(1.8 mm) {{ o = rect(6.2 mm, 6.2 mm, center: [{X0} mm, {y} mm]) }}
  gehaeuse = extrude(g, 3.5 mm)
  sketch k on xy(5.3 mm) {{ o = circle(d: 3.5 mm, center: [{X0} mm, {y} mm]) }}
  knopf = extrude(k, 0.8 mm)
  sketch q on xy(5.3 mm) {{ o = repeat(circle(d: 0.8 mm), at: [{', '.join(f'[{X0+a*2.15:.2f} mm, {y+c_*2.15:.2f} mm]' for a in (1,-1) for c_ in (1,-1))}]) }}
  nieten = extrude(q, 0.5 mm)
  // Genutzt werden die beiden rechten Beine, am Gehäuse hochgebogen; die linken sind abgeknipst
  sketch b on xy(1.9 mm) {{ a = repeat(rect(0.3 mm, 0.7 mm), at: [[{X0+3.3} mm, {y-2.25} mm], [{X0+3.3} mm, {y+2.25} mm]]) }}
  beine = extrude(b, 2.0 mm)
'''+fr)
open(D+'diode.part.txt','w').write(f'''partdown 3
part "Diode BAT85" {{
  material "Glass" (density: 2500 kg/m3)
  color "#c8742e"
  bought
  sketch d on yz(5.05 mm) {{ o = circle(d: 1.9 mm, center: [-12.7 mm, 2.8 mm]) }}
  koerper = extrude(d, 3.9 mm)
  sketch w on yz(4.3 mm) {{ o = circle(d: 0.5 mm, center: [-12.7 mm, 2.8 mm]) }}
  draht = extrude(w, 5.3 mm)
'''+fr)
open(D+'kondensator.part.txt','w').write(f'''partdown 3
part "Kondensator 100 µF (1206)" {{
  material "Alumina" (density: 3900 kg/m3)
  color "#b99a6b"
  bought
  sketch k on xy(2.9 mm) {{ o = rect(1.6 mm, 3.2 mm, center: [{xl+.9:.2f} mm, {BY-3.81:.2f} mm]) }}
  koerper = extrude(k, 1.6 mm)
'''+fr)
NAMEN=('haube','bodenplatte','clip','einsatz','schraube_1','schraube_2','board','halter','fahnen','zelle','taster_oben','taster_unten','diode','kondensator')
u="\n".join(f'  use {n} = part("{n}.part")' for n in NAMEN)
j="\n".join(f'  joint {n}_sitz = fixed(haube.ursprung, {n}.ursprung, same_way: true)' for n in NAMEN[1:])
open(D+'main.asm.txt','w').write(f'partdown 3\nassembly "Satzball Fernbedienung, flach mit Clip" {{\n{u}\n{j}\n}}\n')
json.dump({"title":"Steckbarer Batteriehalter","reason":"Zellwechsel ohne Löten."},open(D+'change.json','w'),ensure_ascii=False)
