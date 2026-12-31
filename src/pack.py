from design import *
import numpy as np,trimesh as tr,zipfile
D={};p=out/'Print';p.mkdir(exist_ok=True)
for n,b in tr.load('export.3mf',force='scene').geometry.items():
 assert b.is_volume,n
 b.apply_transform(tr.transformations.rotation_matrix(math.atan(job[n]),[0,1,0]))
 if n.startswith('Saddle'):
  b.apply_transform(tr.transformations.rotation_matrix(math.pi/2,[0,1,0]))
  b.apply_transform(tr.transformations.rotation_matrix(math.pi/2,[0,0,1]))
 if n.endswith('guard'):b.apply_transform(tr.transformations.rotation_matrix(math.pi,[1,0,0]))
 if n=='Overflow tail' or n=='Drain tail':b.apply_transform(tr.transformations.rotation_matrix(math.pi,[1,0,0]))
 b.apply_translation(-b.bounds[0]);b.vertices=np.round(b.vertices,6)
 D[n]=b
 dest=p/(n.replace(' ','-')+'.stl');b.export(dest);assert tr.load(dest).is_volume
seen=[]
def place(i,rows,gap):
 g=tr.Scene();H=[max(D[n].extents[1] for n in r) for r in rows]
 y=(500-sum(H)-gap*(len(rows)-1))/2
 for j,row in enumerate(rows):
  x=(500-sum(D[n].extents[0] for n in row)-12*(len(row)-1))/2
  for n in row:
   b=D[n].copy();w,l,h=b.extents
   b.apply_translation((x,y,0));g.add_geometry(b,node_name=n,geom_name=n)
   lo,hi=b.bounds;assert min(lo[:2])>=15 and max(hi[:2])<=485 and abs(lo[2])<.00001
   x+=w+12;seen.append(n)
  y+=H[j]+gap
 f=p/f'Plate-{i}.3mf';g.export(f)
 t=tr.load(f,force='scene');print(f,len(t.geometry),t.bounds)
 assert all(b.is_volume for b in t.geometry.values()) and len(t.geometry)==len(g.geometry)
place(1,[['Root turn'],['Source shade'],['Drop shade'],['Saddle 3']],12)
place(2,[['Drain tray'],['Upper root tray'],['Turn shade'],['Saddle 4']],12)
place(3,[['Turn deck'],[n for n in D if n.startswith('Basket')],['Drain tail','Overflow tail','Drain guard','Overflow guard']],15)
place(4,[['Source deck'],['Drop deck'],['Saddle 1'],['Saddle 2']],15)
assert len(set(seen))==len(D)==23
