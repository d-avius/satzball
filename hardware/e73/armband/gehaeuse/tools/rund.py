"""Ersetzt die Aussenform (s0..s26) in haube/boden durch einen umlaufend gleichen Radius (Halbkreis, R = halbe Hoehe)."""
import re,sys,numpy as np
from scipy.interpolate import splprep,splev
src='/tmp/clipvar_alt/project/haube.part.txt'
H=6.6;R=H/2
t=open(src).read(); l=[x for x in t.splitlines() if x.startswith('  sketch s12 ')][0]
p=np.array([[float(a),float(b)] for a,b in re.findall(r'\[(-?[\d.]+) mm, (-?[\d.]+) mm\]',l)])
n=len(p); tck,_=splprep(np.vstack([p,p[:1]]).T,s=0,per=1); d=np.array(splev(np.linspace(0,1,4000,endpoint=False),tck)).T
# radial ueber Winkel, vier Viertel mitteln, Messrauschen glaetten
a=np.arctan2(d[:,1],d[:,0]); r=np.hypot(*d.T); o=np.argsort(a); g=np.linspace(-np.pi,np.pi,1440,endpoint=False)
f=lambda x:np.interp(x,a[o],r[o],period=2*np.pi); r=(f(g)+f(-g)+f(np.pi-g)+f(np.pi+g))/4
F=np.fft.rfft(r); k=np.arange(len(F)); F*=np.exp(-(k/34.)**4); r=np.fft.irfft(F,1440)
m=np.stack([r*np.cos(g),r*np.sin(g)],1)
# auf 36,9 x 42 halten
m*=[18.447/m[:,0].max(),21.0/m[:,1].max()]
e=np.roll(m,-1,0)-np.roll(m,1,0); nn=np.stack([e[:,1],-e[:,0]],1)/np.hypot(*e.T)[:,None]
kr=np.hypot(*(np.roll(nn,-1,0)-nn).T)/np.hypot(*(np.roll(m,-1,0)-m).T); print('kleinster Eckradius in der Draufsicht',round(1/kr.max(),2),'Abweichung zur Uhr max',round(np.abs(np.interp(a[o],g,r,period=2*np.pi)-np.hypot(*d[o].T)).max(),3))
s=np.r_[0,np.cumsum(np.hypot(*(np.roll(m,-1,0)-m).T))]; i0=720
N=96
c=np.array([np.interp(np.linspace(0,s[-1],N,endpoint=False),s,np.r_[v,v[:1]]) for v in np.roll(np.c_[m,nn],-i0,0).T]).T
c[:,2:]/=np.hypot(c[:,2],c[:,3])[:,None]
L=[]
for i,th in enumerate(np.linspace(-90,90,27)):
  z=R+R*np.sin(np.radians(th)); q=c[:,:2]-c[:,2:]*(R-R*np.cos(np.radians(th)))
  L.append(f"  sketch s{i} on xy({abs(z):.4f} mm) {{ o = spline(["+", ".join(f"[{x:.3f} mm, {y:.3f} mm]" for x,y in q)+"], closed: true) }")
alt=re.search(r'\](.*)$',l.rsplit(']',1)[0]+']'+l.rsplit(']',1)[1]).group(1); print('Ende alte Zeile:',l[-30:])
suf=l.rsplit(']',1)[1]
L=[x.split('], closed: true) }')[0]+']'+suf for x in L]
for fn in sys.argv[1:]:
  t=open(fn).read().splitlines(); 
  for j,x in enumerate(t):
    mm=re.match(r'  sketch s(\d+) on',x)
    if mm: t[j]=L[int(mm[1])]
  open(fn,'w').write('\n'.join(t)+'\n')
