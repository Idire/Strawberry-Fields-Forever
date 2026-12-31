from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
import zipfile,glob
c=Canvas('Layout-v4.pdf',pagesize=(800,680))
def t(x,y,s,b=12,col='#1C453E',bold=0):
 c.setFont('Helvetica-Bold' if bold else 'Helvetica',b);c.setFillColor(HexColor(col));c.drawString(x,680-y,s)
t(32,32,'STRAWBERRY NFT     /     REVISION 04                                     ROOT CLEARANCE    /    mm',11,bold=1)
t(32,71,'Two shallow starter positions at the front',26,bold=1)
t(32,97,'Each label gives the vertical distance from the bottom of the basket to the channel floor at its centre.')
c.drawImage('plan.png',40,152,720,420)
for x,y,s in [(185,197,'103'),(361,197,'98'),(605,197,'59'),(224,452,'14'),(308,452,'17'),(514,452,'50')]:
 t(x-10,y,s,15,'#18483C' if y<300 or x>400 else '#9A361F',1)
t(32,136,'REAR    /    Fruiting plants    /    250 and 349 mm apart',12,bold=1)
t(32,506,'FRONT    /    Starters 120 mm apart at left. The right socket has 50 mm below the basket.',12,bold=1)
t(32,553,'Updating an existing v3 build',16,bold=1)
for i,s in enumerate(['Replace the Turn deck, Turn shade, Drop deck and Drop shade. Keep the baskets, saddles and root trays.', 'The green blank marks the optional sixth site. Keep it covered until a young plant needs it.', 'The 1% supply and 2% return slopes are unchanged. Test the two new dribbles with clean water before planting.', 'The floor clearance measures open space. It does not predict root volume or oxygen availability.']):t(32,580+i*21,s)
c.showPage();c.save()
with zipfile.ZipFile('Strawberry-v4-print.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in glob.glob('Print/*')+['Layout-v4.pdf']:z.write(f)
 z.writestr('Readme.txt','Use the 4 plates OR the individual STLs. All parts are in mm. Plates are for 500 x 500 mm beds. Keep their orientation. For v3 upgrades, print only Turn-deck, Turn-shade, Drop-deck and Drop-shade. Fit the front deck and shade first, then the turn and finally the rear deck. Use split soft collars for five plants and a solid disc for the spare. The front pair are at 160 and 280 mm from left. Put the small dry rim notch away from the feed. Keep gravity laps clear. Test for leaks and blockage in secondary containment before use. No water tests or physical prints have been run.')
with zipfile.ZipFile('Strawberry-v4-print.zip') as z:print(z.testzip())
