"""Build the assembly in headless SolidCraft and check it. Usage: model.py OUT [planter.step dz]"""
import sys, math, itertools, solidcraft as sc
from pathlib import Path
from panels import *
out = Path(sys.argv[1]).resolve(); step = sys.argv[2] if len(sys.argv) > 2 else None
dz = float(sys.argv[3]) if step else 0
P = build()
CLEAR, STEEL, WHITE, TANK = '#CFE6EE', '#2B2B2B', '#F4F1E6', '#3C3F41'
with sc.headless() as d:
    C = d.cmd
    def bx(n, lo, hi, op=None, col=None):
        k = dict(corner=lo, length=hi[0]-lo[0], width=hi[1]-lo[1], height=hi[2]-lo[2])
        if op: C.solid.box(operation=op, targets=[n], **k)
        else: C.solid.box(body_name=n, **k); cols.setdefault(col, []).append(n)
    def cy(n, b, dia, h, ax=(0, 0, 1), op=None, col=None):
        k = dict(base=b, diameter=dia, height=h, axis=list(ax))
        if op: C.solid.cylinder(operation=op, targets=[n], **k)
        else: C.solid.cylinder(body_name=n, **k); cols.setdefault(col, []).append(n)
    cols = {}
    for p in P:
        s = p.solids(); bx(p.name, *s[0], col=p.color)
        for q in s[1:]: bx(p.name, *q, op='join')
        for x, y, q in p.holes: cy(p.name, p.world(x, y, -1), q, T+2, p.n, op='cut')
        for x, y, w, l in p.slots:
            bx(p.name, *p.bbox(x-w/2, x+w/2, y-(l-w)/2, y+(l-w)/2, -1, T+1), op='cut')
            for e in (-1, 1): cy(p.name, p.world(x, y+e*(l-w)/2, -1), w, T+2, p.n, op='cut')
    # window, two sheets
    bx('Window left', [11.5, 13, Z_WIN], [419.5, 377, Z_WIN+3], col=CLEAR); bx('Window right', [420.5, 13, Z_WIN], [828.5, 377, Z_WIN+3], col=CLEAR)
    # printed chute: flange on the tray, oval tube through the shelf
    x, y, c = CHUTE
    def oval(n, w, z, h, op=None, col=None):
        bx(n, [x-w/2, y-c/2, z], [x+w/2, y+c/2, z+h], op, col)
        for e in (-1, 1): cy(n, [x, y+e*c/2, z], w, h, op='join' if op != 'cut' else 'cut')
    oval('Drain chute', 54, 3, 2.4, col='#D67B54'); zc = -TANK_BAY+TANK_H+8  # ends above the tank rim, so the tank slides out
    oval('Drain chute', 42.8, zc, 4-zc, op='join'); oval('Drain chute', 38, zc-1, 8-zc, op='cut')
    # tank, simplified
    y0, y1 = TANK_Y-TANK_D/2, TANK_Y+TANK_D/2
    bx('Tank', [TANK_X, y0, -TANK_BAY], [TANK_X+TANK_W, y1, TANK_H-TANK_BAY], col=TANK); bx('Tank', [TANK_X+4, y0+4, 4-TANK_BAY], [TANK_X+TANK_W-4, y1-4, TANK_H-TANK_BAY+1], op='cut')
    cy('Pump', [TANK_X+TANK_W-120, TANK_Y, 4-TANK_BAY], 50, 45, col='#679787')
    cy('Supply hose', [HOSE[0], HOSE[1], 60-TANK_BAY], 16, 120+TANK_BAY, col='#679787')
    bx('Humidifier envelope', [600, 95, -TANK_BAY], [800, 295, 300-TANK_BAY], col='#B9C7C5')
    # controller revision 2: one closed box, lid forward, 120 kept free on its left for plugs and 60 on its right
    bx('Controller', [270, 40, BAY], [570, 160, BAY+220], col='#679787')
    # BROR, simplified from measurements of IKEA's 3D models: angle posts, shelves
    # with a rim and one crossbar in the middle. Hook tips reach about 4 past the post skin.
    for i, (px, sx) in enumerate(((-5, 1), (845, -1))):
        for j, (py, sy) in enumerate(((-5, 1), (395, -1))):
            n = f'Post {i*2+j+1}'
            lo = lambda a, b, s: [min(a, a+s*b), max(a, a+s*b)]
            X, Y = lo(px, POST, sx), lo(py, 2, sy); bx(n, [X[0], Y[0], -TANK_BAY-60], [X[1], Y[1], 1840-TANK_BAY], col=STEEL)
            X, Y = lo(px, 2, sx), lo(py, POST, sy); bx(n, [X[0], Y[0], -TANK_BAY-60], [X[1], Y[1], 1840-TANK_BAY], op='join')
    for n, z in (('Shelf tank', -TANK_BAY), ('Shelf chamber', 0), ('Shelf above', BAY)):
        bx(n, [-1.3, -.7, z-SHELF_T], [841.3, 390.7, z], col='#4A4A4A'); bx(n, [.2, .8, z-SHELF_T-1], [839.8, 389.2, z-1.5], op='cut')
        bx(n, [415, 0, z-SHELF_T], [424.5, 390, z-1], op='join')
    bx('Shelf chamber', [x-22, y-c/2, -5], [x+22, y+c/2, 5], op='cut')
    for e in (-1, 1): cy('Shelf chamber', [x, y+e*c/2, -5], 44, 10, op='cut')
    cy('Shelf chamber', [*HOSE, -5], 25, 10, op='cut')
    # lamps: 60 mm bulb below its holder
    for (a, xx), (b, yy) in itertools.product(enumerate(LAMPS_X), enumerate(LAMPS_Y)):
        g = GROUP(a, b); n = f'Lamp {a+1}{b+1} group {g}'
        cy(n, [xx, yy, Z_TRAY-SOCKET_H-BULB_OUT], 60, BULB_OUT+SOCKET_H, col=['#FFF3B0', '#FFD166', '#F4A261', '#E9C46A'][g-1])
        cy(n, [xx, yy, Z_TRAY-25], SOCKET_D, 25, op='join')
    own = [b['name'] for b in d.measure(summary=True)['bodies']]
    for k, v in cols.items(): C.appearance.assign(bodies=v, color=k, **({'opacity': .35} if k == CLEAR else {}))
    plant = []
    if step:
        C.file.insert_step(path=str(Path(step).resolve()), translate=[0, 0, 0])
        plant = [b['name'] for b in d.measure(summary=True)['bodies'] if b['name'] not in own]
        C.solid.move(bodies=plant, translate=[0, 0, dz])
        q = {b['name']: b for b in d.measure()['bodies']}; print('lowest planter point', min(q[n]['bbox']['min'][2] for n in plant), 'highest', max(q[n]['bbox']['max'][2] for n in plant))
    r = C.inspect.interference()
    print('bodies', len(own), '+ planter', len(plant), 'interference', r['count'], 'unchecked', r['pairs_not_checked'])
    for q in r['interferences'][:30]: print('  ', q['a'], '/', q['b'], {k: v for k, v in q.items() if 'vol' in k})
    m = d.measure(summary=True); print('open bodies', [b['name'] for b in m['bodies'] if not b['closed']])
    vol = {b['name']: b for b in d.measure()['bodies']}
    for p in P:   # model must equal the flat pattern, less the material shared at each fold
        ex = p.cut_area()*T-sum(T*T*(b-a) for _, _, a, b in p.folds)
        v = [vol[p.name][k] for k in vol[p.name] if k.startswith('vol')][0]
        assert abs(v-ex) < 5e-3*ex, (p.name, v, ex)
    print('all panel volumes match their flat patterns')
    C.file.save(path=str(out/'BROR-enclosure.sc'))
    C.file.export(path=str(out/'BROR-enclosure.step'), format='step', bodies=own)
    C.file.export(path=str(out/'Drain-chute.stl'), format='stl', bodies=['Drain chute'])
    cam = lambda y, p, D, t: dict(fov=0, yaw=y, pitch=p, distance=D, target=t)
    kw = dict(width=1300, height=1300, grid=False, axes=False)
    d.screenshot(path=str(out/'closed.png'), camera=cam(.45, .3, 2150, [420, 195, 210]), **kw)
    C.browser.visibility(visible=False, items=['Door', 'Lamp fascia', 'Tank lid', 'Post 1', 'Post 3'])
    d.screenshot(path=str(out/'open.png'), camera=cam(.3, .22, 2150, [420, 195, 210]), **kw)
