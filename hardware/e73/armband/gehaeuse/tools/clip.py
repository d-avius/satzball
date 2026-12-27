"""Hosenclip fuer die Bandaufnahme: ein Profil (y-z), entlang x gezogen, wird seitlich in beide Bandnuten geschoben."""
import json,math,trimesh,numpy as np
from shapely.geometry import Polygon,LineString,box
from shapely.ops import unary_union
from shapely import affinity
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
H=trimesh.load('/tmp/h.stl'); Bo=trimesh.load('/tmp/bodenpcb.stl')
def sec(m,x):
  s=m.section(plane_origin=[x,0,0],plane_normal=[1,0,0]); ps=[Polygon(e[:,1:]).buffer(0) for e in s.discrete if len(e)>3]
  ps.sort(key=lambda p:-p.area); r=ps[0]
  for p in ps[1:]: r=r.symmetric_difference(p)
  return r
g=json.load(open('/tmp/geo.json')); slot=Polygon(g['nut']).buffer(0)
case=unary_union([sec(H,x) for x in (6.5,8,9.9)]+[sec(H,0)]+[sec(Bo,x) for x in (0,8)])
full=case.buffer(.6).buffer(-.6)          # Innenraum egal, nur Aussenform und Nut zaehlen
case=case.union(box(-15.5,0.05,15.5,6.5))
case=case.difference(slot).difference(affinity.scale(slot,-1,1,origin=(0,0)))
W=20.0; T0,T1=1.4,2.0; Z0=-0.2; GAP=2.6
ZB=Z0-T0; ZT=ZB-GAP
from scipy.interpolate import splprep,splev
def kurve(p,n=40):
  p=np.array(p,float); t,_=splprep(p.T,s=0,k=3); return list(zip(*splev(np.linspace(0,1,n),t)))
kern=slot.buffer(.05)
def arm(s):
  aus=kurve([(-20.75,3.55),(-21.35,2.4),(-21.5,1.0),(-21.1,-.4),(-20.0,-1.3),(-18.4,ZB)]) if s<0 else kurve([(-20.75,3.55),(-21.4,2.2),(-21.75,.6),(-21.9,-1.2),(-21.9,-2.9)])+[(-18.6,-2.9)]
  p=Polygon(aus+[(-15.5,ZB),(-15.5,Z0),(-18.4,1.5),(-17.0,2.4),(-17,5),(-19.0,5.0)]).buffer(0)
  p=unary_union([p,slot.intersection(box(-20.9,0,0,9)).intersection(LineString([(-17,4.6),(-21.4,.4)]).buffer(2.6))])
  return p if s<0 else affinity.scale(p,-1,1,origin=(0,0))
base=box(-19.2,ZB,19.2,Z0)
# Bogen oben (+y) und Federzunge, Spitze unten (-y)
yb=18.6; cz=ZB-GAP/2
bow=affinity.translate(LineString([(0,0),(.01,0)]).buffer(1),0,0)
ri=GAP/2
from shapely.geometry import Point
ring=Point(yb,cz).buffer(ri+T1,quad_segs=48).difference(Point(yb,cz).buffer(ri,quad_segs=48)).intersection(box(yb,-20,40,10))
ring=ring.intersection(box(0,ZB-GAP-T1,60,ZB+T0+.0))
def y2z(y):    # Innenseite der Zunge
  t=(yb-y)/(yb+13.5); t=min(max(t,0),1); return ZT+(GAP-0.5)*(t**1.25)
ys=np.linspace(yb,-13.5,60)
inn=[(y,y2z(y)) for y in ys]+[(-15.0,ZB-.8),(-17.0,ZB-1.7),(-18.8,ZB-2.8)]
L=LineString(inn).parallel_offset(T1/2,'left',join_style=1)
if L.centroid.y>LineString(inn).centroid.y: L=LineString(inn).parallel_offset(T1/2,'right',join_style=1)
tongue=L.buffer(T1/2,quad_segs=24,cap_style=1).union(box(yb-.3,ZT-T1,yb+.05,ZT))
P=unary_union([arm(1),arm(-1),base,ring,tongue])
P=P.buffer(.3,quad_segs=24).buffer(-.3,quad_segs=24)   # Aussenlinie glatt ziehen, Spalt danach wieder oeffnen
gapcut=Polygon(inn+[(-19.4,ZB-3.2),(-24,ZB-5),(-24,ZB-.6),(-20.2,ZB-.35),(-18.6,ZB),(yb,ZB-.001)]).buffer(0)
rund=Point(yb,cz).buffer(ri,quad_segs=32)
P=P.difference(gapcut.union(rund).buffer(-.02).buffer(.02))
P=P.difference(case.buffer(.15,quad_segs=8))
P=max(P.geoms,key=lambda q:q.area) if hasattr(P,'geoms') else P
P=P.buffer(-.6,quad_segs=10).buffer(.6,quad_segs=10)
P=max(P.geoms,key=lambda q:q.area) if hasattr(P,'geoms') else P
P=Polygon(P.exterior).simplify(.012)
print('Punkte',len(P.exterior.coords),'bounds',[round(v,2) for v in P.bounds],'Loecher',len(P.interiors),'Abstand Gehaeuse',round(P.distance(case),3),'Ueberlappung',P.intersection(case).area)
t=Polygon(g['tas']); u=np.array([-19.075+17.099,1.019-2.232]);u/=np.hypot(*u); n=np.array([-u[1],u[0]]); n=n if n[1]<0 else -n
wand=np.array([-17.099,2.232]); print('u',u,'n',n,'Taschentiefe',[round(float((np.array(q)-wand)@n),3) for q in g['tas']],'laengs',[round(float((np.array(q)-wand)@u),3) for q in g['tas']])
json.dump({'P':list(P.exterior.coords)[:-1]},open('/tmp/clip.json','w'))
f,a=plt.subplots(figsize=(18,8)); 
for q in getattr(case,'geoms',[case]):
  a.plot(*q.exterior.xy,'k')
  for i in q.interiors:a.plot(*i.xy,'k')
a.fill(*P.exterior.xy,'orange',alpha=.6); a.plot(*Polygon(g['tas']).exterior.xy,'r'); a.set_aspect('equal'); a.grid(True); a.set_yticks(range(-8,8)); plt.savefig('/tmp/clip.png',dpi=60)
