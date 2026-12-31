import os,json,math,solidcraft as sc
from pathlib import Path
out=Path.cwd()
green='#235F55'; ivory='#EBE7D7'; rust='#D67B54'; dark='#263F3C';sage='#679787'
steps=[];job={};cols={}
def send(k,**kw):steps.append(dict(command=k,params=kw))
def args(n,c,op):
 if op:return dict(operation=op,targets=[n])
 cols.setdefault(c,[]).append(n);job[n]=0
 return dict(body_name=n,name=n)
def block(n,x,y,z,w,l,h,r=0,c=green,op=None,top=None):
 p=args(n,c,op);top=r if top==None else top
 if not r and not top:send('solid.box',corner=[x,y,z],length=w,width=l,height=h,**p)
 else:send('solid.wedge',corner=[x,y,z],length=w,width=l,height=h,top_x_min=0,top_x_max=w,top_z_min=r,top_z_max=h+top,**p)
def cut(n,*a,**kw):block(n,*a,**kw,op='cut')
def add(n,*a,**kw):block(n,*a,**kw,op='join')
def cyl(n,x,y,z,d,h,c=green,op=None):send('solid.cylinder',base=[x,y,z],height=h,diameter=d,**args(n,c,op))
def hole(n,*a):cyl(n,*a,op='cut')
for k,v in [('DrainBore',22),('InletBore',12),('TapWidth',2.4),('BasketHole',52),('BasketBore',45)]:
 send('parameters.add',name=k,expression=f'{v} mm',favorite=True)
def F(i,y):return [-4+.02*(y-20),16+.02*(y-420),25.2+.02*(780-y),42+.02*(444-y)][i]
n='Drain tray'
block(n,25,16,F(0,16)-2.8,130,428,140.1-F(0,16)+2.8,8.56,top=0)
cut(n,27.6,18.6,F(0,18.6),124.8,422.8,150,.02*422.8)
cut(n,27.6,440,9.5,124.8,6,150)
# Main drain at a=69 and overflow at a=111. Both take the same tail and root guard and
# empty into the enclosure's chute.
DS=40;DF=F(0,DS);CREST=2.0
add(n,26.5,17.5,-5,127,DS-17.5,DF+.02*(DS-17.5)+5,0,top=-.02*(DS-17.5)) # end floor falls to the drain
hole(n,69,DS,-12,26.6,20);hole(n,69,DS,DF-1.2,40,10)
cyl(n,111,DS,DF-1.2,34,CREST-DF,op='join');hole(n,111,DS,-12,26.6,20)
def key(n,a,y,floor,seat,wall):
 # Post on the tray wall that rises through a slot in the deck. wall is -1 (rear) or 1 (front).
 add(n,a-1.5 if wall<0 else a,y,floor-1,5.1,10,seat-floor+1)
 add(n,a,y,seat-1,3.6,10,3.3)
def slot(n,a,y,z):cut(n,a-.4,y-.4,z-4,4.4,10.8,6)
for y in (100,340):key(n,28,y,F(0,y),140.1,-1)
job[n]=.02
n='Upper root tray'
block(n,240,16,F(3,16)-2.8,120,428,97.6-F(3,16)+2.8,-8.56,top=0)
cut(n,242.6,18.6,F(3,18.6),114.8,427,80,-.02*427)
cut(n,239,437,37,122,3,3.55) # drip groove
for y in (100,340):key(n,353.4,y,F(3,y+10),97.6,1)
job[n]=-.02
n='Root turn'
block(n,30,420,13,335,394,103.6)
cut(n,150,419,12,85,361,120)
cut(n,234,419,97.6,132,26,30)
cut(n,32.6,419,F(1,419),114.8,361,135,.02*361)
cut(n,237.6,422.6,F(2,422.6),124.8,357.4,125,-.02*357.4)
cut(n,237.6,419,36.6,124.8,6,100)
cut(n,32.6,780,23.2,164.4,31.4,116)
cut(n,197,780,25.2,165.4,31.4,116)
cut(n,29,424,12,122,3,2.2) # drip groove
key(n,33,560,F(1,560),116.6,-1);key(n,358.4,700,F(2,710),116.6,1)
for i,y in enumerate([69,386,488,758]):
 n='Saddle '+str(i+1);b=-19;rf=F(0,y)-2.8 if i<2 else 13;ff=F(3,y)-2.8 if i<2 else 13
 block(n,21,y,b,348,14,4,c=dark)
 for x,w,z,m in [(25,130,rf,.02 if i<2 else 0),(235,130,ff,-.02 if i<2 else 0)]:
  for xx in [x+4,x+w-10]:add(n,xx,y,b+3,6,14,z-2-b-3,0,top=14*m)
  add(n,x+4,y,z-4,w-8,14,4,m*14)
 for x,z in [(21 if i<2 else 26,rf),(361 if i<2 else 366,ff)]:add(n,x,y,b+3,3,14,z-b+2)
R=142.5;U=119;B=100;SILL=.5
def side(a,d,w):return a+d if a==90 else a-d-w
sites=[(90,105,R),(90,355,R),(90,704,U),(300,572,U),(300,280,B),(300,160,B)]
GO,GW=37.4,15.2 # supply groove offset and width. Leaves a 1.6 wall at the water gate and 1.8 outside.
def run(n,a,y,l,z,h,ys,keys,floor):
 # floor(s) is the supply groove floor. Every tap sill sits SILL above it.
 for j in ys:
  cyl(n,a,j,z-.5,71,3,op='join');hole(n,a,j,z,66,4)
 add(n,side(a,33.6,20.8),y,z-.5,20.8,l,h+.5)
 for j in ys:
  hole(n,a,j,z-4,'BasketHole',6);cut(n,a-1.5,j-29,z-4,3,58,6)
  add(n,side(a,32.6,6),j-5.6,z-.6,6,11.2,h+.6)
  cut(n,side(a,32,3.8),j-3.1,z+6.6,3.8,6.2,h)
  cut(n,side(a,35,5),str(j)+' mm - TapWidth/2',floor(j)+SILL,5,'TapWidth',z+h+1-floor(j)-SILL)
 for j in keys:
  add(n,side(a,53,7.8),j-4.4,z-.5,7.8,8.8,h+.5)
  cyl(n,side(a,56.9,0),j,z+h-.3,4,1.9,op='join')
def roof(n,a,z,h,ys,keys):
 for j in ys:add(n,side(a,32.4,4),j-6.6,z+h,4,13.2,2)
 for j in keys:
  add(n,side(a,53,7.8),j-4.4,z+h,7.8,8.8,2)
  hole(n,side(a,56.9,0),j,z+h-.5,4.7,3)
def G(i,y):return [153.3-.01*(y-18.5),132-.01*(y-422.5),124.2+.01*(y-422.5),105.3+.01*(y-18.5)][i]
for a,z,h,Y,keys in [(90,R,17.5,[105,355],[61,393]),(300,B,14.2,[160,280],[64,385])]:
 s='Source' if a==90 else 'Drop'
 n=s+' deck'
 block(n,25 if a==90 else 235,16,z-2.4,130,428,2.4,c=sage)
 run(n,a,16,428,z,h,Y,keys,lambda y:G(0 if a==90 else 3,y))
 for y in (100,340):slot(n,28 if a==90 else 353.4,y,z)
 cut(n,side(a,GO,GW),18.5,G(0 if a==90 else 3,18.5),GW,423,25,-4.23 if a==90 else 4.23)
 cut(n,side(a,38,14),427 if a==90 else 20,z-4,14,14,22)
 if a==300:
  for x in [237,360]:add(n,x,418,z-.4,2.2,26,16.5)
  add(n,238,441.8,z-.4,122,2.2,14.6)
 n=s+' shade'
 block(n,side(a,33,22),16,z+h,22,428,2,c=ivory)
 roof(n,a,z,h,Y,keys)
 if a==90:hole(n,134,32,z+h-1,'InletBore',5)
 else:cut(n,248,423,z+h-1,16,17,5)
n='Turn deck';h=18.6
block(n,30,420,U-2.4,335,394,2.4,c=sage)
cut(n,150,419,U-4,85,361,6)
for a,Y in [(90,[704]),(300,[572])]:run(n,a,420,384,U,h,Y,[487,749],lambda y:G(1 if a==90 else 2,y))
slot(n,33,560,U);slot(n,358.4,700,U)
add(n,127,780,U-.4,136,24,h+.4)
cut(n,side(90,GO,GW),422.5,G(1,422.5),GW,378,25,-3.78)
cut(n,side(300,GO,GW),422.5,G(2,422.5),GW,378,25,3.78)
cut(n,133,783,128.2,62,17,21)
cut(n,195,783,127.95,62,17,21)
cut(n,side(300,38,14),425,U-4,14,14,22)
for x in [31,146.8]:add(n,x,420,U-.4,2.2,25,21)
add(n,32,420,U-.4,116,2.2,19)
n='Turn shade'
block(n,123,420,137.6,22,384,2,c=ivory)
add(n,123,779,137.6,144,26,2)
add(n,245,420,137.6,22,384,2)
cut(n,126,425,136,16,18,6)
for a,Y in [(90,[704]),(300,[572])]:roof(n,a,U,h,Y,[487,749])
for i,(a,y,z) in enumerate(sites):
 n='Basket '+str(i+1)
 if i==0:
  cyl(n,a,y,z-38,50,37,rust)
  send('solid.cone',base=[a,y,z-1],radius=25,top_radius=32,height=7,operation='join',targets=[n])
  cyl(n,a,y,z+6,64,11.6,op='join')
  hole(n,a,y,z-35.6,'BasketBore',25.6)
  # Wide Ø36 neck, except for a roofed 12 wide feed spout that reaches to radius 12.
  send('solid.cone',base=[a,y,z-10],radius=22.5,top_radius=12,height=10.5,operation='cut',targets=[n])
  hole(n,a,y,z+.5,24,12)
  send('solid.cylinder',base=[a,y,z-5.5],height=18,diameter=36,body_name='Neck tool',name='Neck tool')
  send('solid.cone',base=[a,y,z-10],radius=22.5,top_radius=18,height=4.5,operation='join',targets=['Neck tool'])
  cut('Neck tool',a+5,y-6,z-11,30,12,25)
  send('solid.combine',target=n,tools=['Neck tool'],operation='cut')
  hole(n,a,y,z+11.5,45.6,8)
  cut(n,a+9,y-3.5,z+5.9,26,7,4)
  for j in (-11,0,11):
   cut(n,a-28,y+j-2.7,z-33.5,56,5.4,21)
   cut(n,a+j-2.7,y-28,z-33.5,5.4,56,21)
  for j,l in [(-16,22),(-8,34),(0,39),(8,34),(16,22)]:cut(n,a-l/2,y+j-2.3,z-39,l,4.6,5)
  cut(n,a-33,y-1.6,z+15.6,6,3.2,4)
 else:
  send('solid.move',bodies=['Basket 1'],copy=True,origin=[90,105,R],angle='180 deg' if a==300 else '0 deg',translate=[a-90,y-105,z-R],body_name=n)
  job[n]=0;cols[rust].append(n)
 n='Insert '+str(i+1)
 cyl(n,a,y,z+11.5,45.2,12,dark if i!=5 else sage)
 if i!=5:
  hole(n,a,y,z+10,16,15)
  cut(n,side(a,-24,24),y-.4,z+10,24,.8,11)
for name,a,top,end in [('Drain',69,DF,-51),('Overflow',111,CREST,-51)]:
 n=name+' tail'
 cyl(n,a,DS,top-1.2,34,1.2,dark);cyl(n,a,DS,end,26,top-end-1,op='join');hole(n,a,DS,end-1,'DrainBore',top-end+2)
 n=name+' guard';b=DF-1.2 if name=='Drain' else F(0,DS+19.7)
 cyl(n,a,DS,b,39.4,20,dark);hole(n,a,DS,b-1,34.6,19)
 for j in (-9.6,-3.2,3.2,9.6):
  cut(n,a-21,DS+j-2,b+1.2,42,4,13.8);cut(n,a+j-2,DS-21,b+1.2,4,42,13.8)
for col,names in cols.items():send('appearance.assign',bodies=names,color=col)
send('solid.move',bodies=list(job),origin=[0,0,0],angle='-90 deg',axis=[0,0,1],translate=[0,390,0],name='Cabinet orientation')
def cam(y=.31,p=.75,d=792,a=[410,195,66]):return dict(fov=0,yaw=y,pitch=p,distance=d,target=a)
fn=out/'Strawberry-v5.sc'
if __name__=='__main__':
 with sc.headless() as d:
  print(d.tool('version'))
  for i,s in enumerate(steps):
   try:d.call(s['command'],**s['params'])
   except Exception as e:print(i,s);raise
  for k,c in [('Assembled',cam()),('Plan',cam(0,1.57079,740)),('Nursery',cam(.1,1,345,[222,90,81]))]:d.cmd.view.save(name=k,camera=c)
  print(d.tool('save',path=str(fn)))
 with sc.headless(design=str(fn)) as d:
  print(d.cmd.timeline.compute_all())
  mm=d.measure(summary=True); print(mm['body_count'],[b['name'] for b in mm['bodies'] if not b['closed']])
  r=d.cmd.inspect.interference();print('interference',r['count'],'unchecked',r['pairs_not_checked'],r['interferences'])
  print(str(d.cmd.file.export(path=str(fn.with_suffix('.step')),format='step'))[:200])
  print(d.cmd.file.export(path=str(out/'export.3mf'),format='3mf',bodies=[n for n in job if not n.startswith('Insert')],chord=.05,curved_faces='chord'))
  for f,c in [('plan',cam(0,1.57079,745)),('view',cam())]:print(d.screenshot(path=str(out/(f+'.png')),camera=c,width=1200,height=700,grid=False,axes=False))
