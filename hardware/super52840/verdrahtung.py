"""Zeichnet den Verdrahtungsplan (Blick von oben, Haube abgenommen, USB-C unten)."""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle,Rectangle,FancyBboxPatch
f,a=plt.subplots(figsize=(11,10.4)); a.set_aspect('equal'); a.axis('off'); a.set_xlim(-31,30); a.set_ylim(-29.5,23)
a.add_patch(FancyBboxPatch((-14.6,-14.8),29.2,29.6,boxstyle='round,pad=7',fc='#f1f2f4',ec='#9aa1aa',lw=1.5))
a.add_patch(Circle((-9.7,0),10,fc='#d3d7dc',ec='#555')); a.text(-9.7,0,'CR2032\nPlus oben\n(Minus unten)',ha='center',va='center',fontsize=11)
a.add_patch(Rectangle((-11.2,-11.2),3,3,fc='#e9c46a',ec='#555')); a.text(-9.7,-9.7,'+',ha='center',va='center',fontsize=14,weight='bold')
a.add_patch(Rectangle((-11.2,8.2),3,3,fc='#aab2bd',ec='#555')); a.text(-9.7,9.6,'–',ha='center',va='center',fontsize=14,weight='bold')
a.add_patch(FancyBboxPatch((3.2,-6.5),14.8,18,boxstyle='round,pad=1.5',fc='#2b2f36',ec='k'))
a.add_patch(Rectangle((6.15,-9.1),8.9,7.4,fc='#c9ccd1',ec='k')); a.text(10.6,-5.6,'USB-C',ha='center',va='center',fontsize=10)
a.add_patch(Rectangle((10,11),7,1.6,fc='#c0392b')); a.text(10.6,5,'Super52840',ha='center',va='center',fontsize=12,color='w')
pin={n:(2.6,2.5+2.54*(i-3)) for i,n in enumerate(['5V','GND','3V3','115','114','113','112'])}
for n,(x,y) in pin.items():
  a.add_patch(Circle((x,y),.75,fc='#e9c46a',ec='k',zorder=5)); a.text(x+1.2,y,n,color='w',fontsize=9,va='center')
a.add_patch(Rectangle((1.9,-2.9),1.5,3.1,fc='#b99a6b',ec='k',zorder=6)); a.text(2.65,-1.3,'C',ha='center',va='center',fontsize=9,zorder=7)
leg={}
for n,s,t in(('oben',1,'Taster OBEN\n(Punkt links)'),('unten',-1,'Taster UNTEN\n(Punkt rechts)')):
  y=s*12.6; a.add_patch(Rectangle((-5.7,y-3.1),6.2,6.2,fc='#4a4f57',ec='k')); a.add_patch(Circle((-2.6,y),1.75,fc='#777',ec='k'))
  leg[n]=((-6.6,y-s*2.25),(1.4,y+s*2.25))
  for x,yy in leg[n]: a.add_patch(Rectangle((x-.9,yy-.35),1.8,.7,fc='#d9dce0',ec='k',zorder=6))
  a.text(-2.6,s*18.6,t,ha='center',va='center',fontsize=10.5,weight='bold')
a.add_patch(Rectangle((-14.9,-15.95),3.9,1.9,fc='#d9782d',ec='k')); a.add_patch(Rectangle((-11.6,-15.95),.4,1.9,fc='k'))
a.text(-15.5,-17.6,'Diode BAT85\nschwarzer Ring zu 3V3',ha='center',va='top',fontsize=10)
def w(P,c): a.plot(*zip(*P),color=c,lw=3,solid_capstyle='round',solid_joinstyle='round',zorder=8,alpha=.9)
R,S,G,B='#d62828','#111111','#2a9d3a','#2a6fdb'
w([(-9.7,-11.2),(-9.7,-12.6),(-17,-12.6),(-17,-15),(-14.9,-15)],R)
w([(-11,-15),(-7.6,-15),(-7.6,-17),(3.8,-17),(3.8,-11.5),(.7,-9.2),(.7,-.04),pin['3V3']],R)
w([(-9.7,11.2),(-9.7,16.6),(2.9,16.6),(2.9,14.85),(1.4,14.85)],S)
w([(1.4,14.85),(1.3,14),(1.3,-2.2),pin['GND']],S); w([pin['GND'],(1.4,-4),(1.4,-14.85)],S)
w([leg['oben'][0],(-7.6,8.7),(-.2,8.7),(-.2,10.1),pin['112']],G)
w([leg['unten'][0],(-6.6,-8.4),(-.3,-8.4),(-.3,7.58),pin['113']],B)
for y,c,t in((-24.6,R,'Plus: Zelle + → Diode → 3V3'),(-26.1,S,'Minus/GND: Zelle –, beide Taster (Bein rechts), GND'),):
  a.plot([-29,-26.5],[y,y],color=c,lw=4); a.text(-26,y,t,va='center',fontsize=10.5)
for y,c,t in((-24.6,G,'Taster oben (Bein links innen) → 112 (D7)'),(-26.1,B,'Taster unten (Bein links innen) → 113 (D8)')):
  a.plot([3,5.5],[y,y],color=c,lw=4); a.text(6,y,t,va='center',fontsize=10.5)
a.text(-29,-27.8,'C = 100 µF (1206), direkt auf die Kontakte 3V3 und GND gelötet. 5V, B+ und B– bleiben frei.',fontsize=10.5,va='center')
a.set_title('Verdrahtung, Blick von oben ohne Haube, Clip-Umschlag oben, USB-C unten',fontsize=13)
f.savefig('verdrahtung.png',dpi=130,bbox_inches='tight')
