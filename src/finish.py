from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
import zipfile,glob
c=Canvas('Layout-v5.pdf',pagesize=(800,680))
def t(x,y,s,b=12,col='#1C453E',bold=0):
 c.setFont('Helvetica-Bold' if bold else 'Helvetica',b);c.setFillColor(HexColor(col));c.drawString(x,680-y,s)
t(32,32,'STRAWBERRY NFT     /     REVISION 05                                     ROOT CLEARANCE    /    mm',11,bold=1)
t(32,71,'Two shallow starter positions at the front',26,bold=1)
t(32,97,'Each label gives the vertical distance from the bottom of the basket to the channel floor at its centre.')
c.drawImage('plan.png',40,152,720,420)
for x,y,s in [(185,197,'107'),(361,197,'102'),(605,197,'59'),(224,452,'14'),(308,452,'17'),(514,452,'52')]:
 t(x-10,y,s,15,'#18483C' if y<300 or x>400 else '#9A361F',1)
t(32,136,'REAR    /    Fruiting plants    /    250 and 349 mm apart',12,bold=1)
t(32,506,'FRONT    /    Starters 120 mm apart at left. The right socket has 52 mm below the basket.',12,bold=1)
t(32,553,'What changed from v4',16,bold=1)
for i,s in enumerate(['Every tray, deck, basket and saddle changed. Do not mix v4 and v5 parts. The three shades are the same.', 'New: overflow, two root guards, two drain tails, deck locating posts and a spill ring around each basket.', 'The green blank marks the optional sixth site. Keep it covered until a young plant needs it.', 'Set the pump to 1.0 L/min, 1.2 at most, then check each outlet with clean water before planting.']):t(32,580+i*21,s)
c.showPage();c.save()
with zipfile.ZipFile('Strawberry-v5-print.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in glob.glob('Print/*')+['Layout-v5.pdf']:z.write(f)
 z.writestr('Readme.txt','Use the 4 plates OR the individual STLs. All parts are in mm. Plates are for 500 x 500 mm beds. Keep their orientation. Do not mix with v4 parts. Drop a tail into each drain hole, then a guard over each. The front-most hole is the overflow. Seat the decks over the posts on the tray walls. Fit the front deck and shade first, then the turn and finally the rear deck. Use split soft collars for five plants and a solid disc for the spare. The front pair are at 160 and 280 mm from left. Put the small dry rim notch away from the feed. Keep gravity laps clear. Test for leaks and blockage in secondary containment before use. No water tests or physical prints have been run.')
with zipfile.ZipFile('Strawberry-v5-print.zip') as z:print(z.testzip())
