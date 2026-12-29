"""Aussenform als eigenes Bauteil: Umriss + eine umlaufende Verrundung R3,29 (exakt statt Loft). Aufruf: rund2.py PROJEKT..."""
import re,sys
for d in sys.argv[1:]:
  h=open(d+'/haube.part.txt').read().splitlines()
  u=[x for x in h if re.match(r'  sketch s13 on',x)]
  if not u: continue
  u=re.sub(r'sketch s13 on xy\([^)]*\)','sketch umriss on xy',u[0])
  form=[u,'  koerper = extrude(umriss, 6.6 mm)','  kante = fillet(edges(koerper.start, koerper.sides) + edges(koerper.end, koerper.sides), 3.29 mm)']
  o=[]
  for x in h:
    if re.match(r'  sketch s\d+ on',x): continue
    o+=form if x.startswith('  koerper = loft') else [x]
  open(d+'/haube.part.txt','w').write('\n'.join(o)+'\n')
  b=open(d+'/boden.part.txt').read().splitlines(); o=[]
  for x in b:
    if re.match(r'  sketch s\d+ on',x): continue
    o.append('  form = cut(import: "aussenform.part", outside: true)' if x.startswith('  form = cut(loft') else x)
  open(d+'/boden.part.txt','w').write('\n'.join(o)+'\n')
  open(d+'/aussenform.part.txt','w').write('partdown 3\npart "Außenform (Umriss der Uhr, ein Radius)" {\n  material "PETG"\n'+'\n'.join(form)+'\n}\n')
