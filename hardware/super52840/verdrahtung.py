"""Zeichnet den Verdrahtungsplan (Blick von oben, Haube abgenommen, USB-C unten)."""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle,Rectangle,FancyBboxPatch
f,a=plt.subplots(figsize=(11,10.4)); a.set_aspect('equal'); a.axis('off'); a.set_xlim(-31,30); a.set_ylim(-29.5,23)
a.add_patch(FancyBboxPatch((-15.2,-15.25),30.4,30.5,boxstyle='round,pad=7',fc='#f1f2f4',ec='#9aa1aa',lw=1.5))
CX=-10.3
a.add_patch(Circle((CX,0),10,fc='#d3d7dc',ec='#555'))
a.add_patch(Rectangle((CX-8,-7.8),16,15.6,fc='#cdb98f',ec='#555')); a.add_patch(Rectangle((CX-3.45,-14.2),6.9,28.4,fc='#cdb98f',ec='#555'))
a.text(CX,0,'Halter\nKeystone 1058\n(von oben ist nur\nsein Boden zu sehen)',ha='center',va='center',fontsize=10)
for y,t in((14.5,'–'),(-14.5,'+')):
  a.add_patch(Rectangle((CX-1.75,y-.5),3.5,1,fc='#e9c46a',ec='k',zorder=6)); a.text(CX,y*.86,t,ha='center',va='center',fontsize=17,weight='bold')
a.add_patch(FancyBboxPatch((3.8,-6.5),14.8,18,boxstyle='round,pad=1.5',fc='#2b2f36',ec='k'))
a.add_patch(Rectangle((6.75,-9.1),8.9,7.4,fc='#c9ccd1',ec='k')); a.text(11.2,-5.6,'USB-C',ha='center',va='center',fontsize=10)
a.add_patch(Rectangle((10.6,11),7,1.6,fc='#c0392b')); a.text(12.3,5,'Super52840',ha='center',va='center',fontsize=12,color='w')
pin={n:(3.2,2.5+2.54*(i-3)) for i,n in enumerate(['5V','GND','3V3','115','114','113','112'])}
for n,(x,y) in pin.items():
  a.add_patch(Circle((x,y),.75,fc='#e9c46a',ec='k',zorder=5)); a.text(x+1.2,y,n,color='w',fontsize=9,va='center')
a.add_patch(Rectangle((2.5,-2.9),1.5,3.1,fc='#b99a6b',ec='k',zorder=6)); a.text(3.25,-1.3,'C',ha='center',va='center',fontsize=9,zorder=7)
leg={}
for n,s,t in(('oben',1,'Taster OBEN (Punkt links)'),('unten',-1,'Taster UNTEN (Punkt rechts)')):
  y=s*13.5; a.add_patch(Rectangle((-5.7,y-3.1),6.2,6.2,fc='#4a4f57',ec='k')); a.add_patch(Circle((-2.6,y),1.75,fc='#777',ec='k'))
  leg[n]=((.9,y-s*2.25),(.9,y+s*2.25))
  for x,yy in leg[n]: a.add_patch(Rectangle((x-.45,yy-.4),.9,.8,fc='#d9dce0',ec='k',zorder=6))
  a.text(-2.6,s*18.6,t,ha='center',va='center',fontsize=10.5,weight='bold')
a.add_patch(Rectangle((5.05,-13.65),3.9,1.9,fc='#d9782d',ec='k')); a.add_patch(Rectangle((5.35,-13.65),.4,1.9,fc='k'))
a.text(10.2,-12.7,'Diode BAT85\nschwarzer Ring\nzum Board (3V3)',ha='left',va='center',fontsize=9.5)
def w(P,c): a.plot(*zip(*P),color=c,lw=3,solid_capstyle='round',solid_joinstyle='round',zorder=8,alpha=.9)
R,S,G,B='#d62828','#111111','#2a9d3a','#2a6fdb'
w([(CX,-14.7),(CX,-17.4),(10,-17.4),(10,-14.6),(9.4,-12.7),(8.95,-12.7)],R)
w([(5.05,-12.7),(4,-12.7),(1.9,-9.5),(1.9,-.04),pin['3V3']],R)
w([(CX,14.7),(CX,17.4),(2.2,17.4),(2.2,15.75),leg['oben'][1]],S)
w([leg['oben'][1],(1.6,14.6),(1.6,-1.6),pin['GND']],S); w([pin['GND'],(2.4,-4.2),(2.4,-15.75),leg['unten'][1]],S)
w([leg['oben'][0],(.9,9.2),pin['112']],G)
w([leg['unten'][0],(.9,6.2),pin['113']],B)
for y,c,t in((-24.6,R,'Plus: Halter + → Diode → 3V3'),(-26.1,S,'Minus/GND: Halter –, beide Taster (äußeres Bein), GND'),):
  a.plot([-29,-26.5],[y,y],color=c,lw=4); a.text(-26,y,t,va='center',fontsize=10.5)
for y,c,t in((-24.6,G,'Taster oben (inneres Bein) → 112 (D7)'),(-26.1,B,'Taster unten (inneres Bein) → 113 (D8)')):
  a.plot([3,5.5],[y,y],color=c,lw=4); a.text(6,y,t,va='center',fontsize=10.5)
a.text(-29,-27.8,'C = 100 µF (1206), direkt auf die Kontakte 3V3 und GND gelötet. 5V, B+ und B– bleiben frei.',fontsize=10.5,va='center')
a.set_title('Verdrahtung, Blick von oben ohne Haube, Clip-Umschlag oben, USB-C unten',fontsize=13)
f.savefig('verdrahtung.png',dpi=130,bbox_inches='tight')
