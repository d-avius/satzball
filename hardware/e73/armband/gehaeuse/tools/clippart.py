import json,numpy as np
P=json.load(open('/tmp/clip.json'))['P']
from shapely.geometry import Polygon
def innen(P,d):
  P=np.array(P); a=P-np.roll(P,1,0); b=np.roll(P,-1,0)-P
  if Polygon(P).exterior.is_ccw: r=lambda v:np.stack([-v[:,1],v[:,0]],1)
  else: r=lambda v:np.stack([v[:,1],-v[:,0]],1)
  na=r(a)/np.hypot(*a.T)[:,None]; nb=r(b)/np.hypot(*b.T)[:,None]; m=na+nb; m*= (2/(m**2).sum(1))[:,None]
  return P+m*d
Q=innen(P,.45); q=Polygon(Q); print('Fase gueltig',q.is_valid,'Flaeche',Polygon(P).area,q.area, 'soll',Polygon(P).buffer(-.45).area)
w=np.array([-17.099,2.232]); u=np.array([-.85223533,-.52315863]); n=np.array([.52315863,-.85223533])
f=lambda L:"["+", ".join(f"[{a:.3f} mm, {b:.3f} mm]" for a,b in L)+"]"
def nase(t): return f([w+u*a+n*b for a,b in ((-.45,-.7),(1.25,-.7),(1.25-.35*0,-.18),(.95,t),(-.1,t),(-.45,-.18))])
open('/tmp/clipvar/project/clip.part.txt','w').write(f'''partdown 3
part "Hosenclip" {{
  material "PETG" (density: 1270 kg/m3)
  color "#2b2f36"
  made by print(walls: 4, infill: 100%)
  // why: ein durchgehendes Profil, seitlich liegend gedruckt: die Lagen laufen entlang der Federzunge, keine Stützen
  param breite = 20.0 mm
  sketch profil on yz(-breite / 2 + 0.45 mm) {{ umriss = polygon({f(P)}) }}
  clip = extrude(profil, breite - 0.9 mm)
  // why: 45-Grad-Fasen rundum, damit nichts an Stoff oder Haut kratzt und der Clip leicht in die Nuten findet
  sketch rand_a on yz(-breite / 2) {{ umriss = polygon({f(Q)}) }}
  sketch rand_b on yz(breite / 2 - 0.45 mm) {{ umriss = polygon({f(P)}) }}
  sketch rand_c on yz(breite / 2) {{ umriss = polygon({f(Q)}) }}
  fase_a = loft([rand_a, profil])
  fase_b = loft([rand_b, rand_c])
  // why: Rastnase springt in die Tasche, in der sonst die Zunge des Armbands sitzt; schräge Enden, damit der Clip mit Kraft wieder herausgeht
  sketch n0 on yz(-5.1 mm) {{ a = polygon({nase(-.17)}) }}
  sketch n1 on yz(-4.1 mm) {{ a = polygon({nase(.3)}) }}
  sketch n2 on yz(4.1 mm) {{ a = polygon({nase(.3)}) }}
  sketch n3 on yz(5.1 mm) {{ a = polygon({nase(-.17)}) }}
  nase_a = loft([n0, n1])
  nase_b = loft([n1, n2])
  nase_c = loft([n2, n3])
  zweite_nase = mirror(nase_a + nase_b + nase_c, across: xz)
  frame ursprung = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}
''')
