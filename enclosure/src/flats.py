"""Write per-part DXF, nested sheet DXF, shelf drilling template and a PDF of flats."""
import sys, os
import ezdxf, rectpack
from shapely.geometry import LineString
from shapely import affinity
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from panels import *
out = sys.argv[1]; os.makedirs(out+'/dxf', exist_ok=True)
LAY = [('CUT', 7), ('V_GROOVE_90', 1), ('HOLES', 5), ('TEXT', 8)]
warn = lambda p: f'ESTIMATED SIZE ({PENDING[p.name]}) - DO NOT CUT' if p.name in PENDING else ''
def new():
    d = ezdxf.new('R2010', setup=True); d.units = 4
    for n, c in LAY: d.layers.add(n, color=c)
    return d
def draw(m, p, f):
    poly, lines = p.flat()
    m.add_lwpolyline([f(*c) for c in list(poly.exterior.coords)[:-1]], close=True, dxfattribs={'layer': 'CUT'})
    for a, b in lines: m.add_line(f(*a), f(*b), dxfattribs={'layer': 'V_GROOVE_90'})
    for x, y, d in p.holes: m.add_circle(f(x, y), d/2, dxfattribs={'layer': 'HOLES'})
    for x, y, w, l in p.slots:
        s = LineString([(x, y-(l-w)/2), (x, y+(l-w)/2)])
        A = s.coords; k = w/2
        q = [(x+k, A[0][1], 1), (x+k, A[1][1], 0)]  # built as arcs below
        c0, c1 = f(x-k, A[0][1]), f(x+k, A[0][1]); c2, c3 = f(x+k, A[1][1]), f(x-k, A[1][1])
        rot = (c1[0]-c0[0])*(c2[1]-c1[1])-(c1[1]-c0[1])*(c2[0]-c1[0])
        b = 1 if rot > 0 else -1
        m.add_lwpolyline([(*c0, b), (*c1, 0), (*c2, b), (*c3, 0)], format='xyb', close=True, dxfattribs={'layer': 'HOLES'})
    m.add_text(p.name, height=10, dxfattribs={'layer': 'TEXT'}).set_placement(f(30, 45))
    if warn(p): m.add_text(warn(p), height=7, dxfattribs={'layer': 'TEXT'}).set_placement(f(30, 32))
P = build()
fix = lambda s: s.replace(' ', '-').lower()
for p in P:
    d = new(); draw(d.modelspace(), p, lambda x, y: (x, y)); d.saveas(f'{out}/dxf/{fix(p.name)}.dxf')
# shelf drilling template, seen from above, origin at shelf front left
d = new(); m = d.modelspace(); m.add_lwpolyline([(0, 0), (840, 0), (840, 390), (0, 390)], close=True, dxfattribs={'layer': 'TEXT'})
for s in (-1, 1): m.add_circle((CHUTE[0], CHUTE[1]+s*CHUTE[2]/2), 22, dxfattribs={'layer': 'HOLES'})
m.add_circle(HOSE, 12.5, dxfattribs={'layer': 'HOLES'}); d.saveas(out+'/dxf/shelf-drilling-template.dxf')
# nest. Gap 12. The lamp tray stays out: it is cut last.
def nest(W, H, names):
    k = rectpack.newPacker(mode=rectpack.PackingMode.Offline, rotation=True, pack_algo=rectpack.MaxRectsBssf, sort_algo=rectpack.SORT_AREA)
    for i in names:
        b = P[i].flat()[0].bounds; k.add_rect(round((b[2]-b[0]+12)*10), round((b[3]-b[1]+12)*10), rid=i)
    for _ in range(4): k.add_bin((W-20)*10, (H-20)*10)
    k.pack(); return k.rect_list()
allp = list(range(len(P)))
for W, H in ((2440, 1220), (3050, 1500)):
    r = nest(W, H, allp); assert len(r) == len(P)
    print(f'sheet {W}x{H}: {1+max(q[0] for q in r)} needed')
    d = new(); m = d.modelspace(); fig, ax = plt.subplots(figsize=(14, 6*(1+max(q[0] for q in r))))
    for b, x, y, w, h, i in r:
        p = P[i]; B = p.flat()[0].bounds; ox = x/10+10+6; oy = y/10+10+6+b*(H+200)
        rot = abs(w/10-12-(B[2]-B[0])) > .2
        f = (lambda u, v, B=B, ox=ox, oy=oy: (ox+B[3]-v, oy+u-B[0])) if rot else (lambda u, v, B=B, ox=ox, oy=oy: (ox+u-B[0], oy+v-B[1]))
        draw(m, p, f)
        c = [f(*q) for q in p.flat()[0].exterior.coords]; ax.fill(*zip(*c), alpha=.35, ec='k')
        ax.text(sum(q[0] for q in c)/len(c), sum(q[1] for q in c)/len(c), p.name, ha='center', fontsize=7)
    if PENDING: m.add_text('DO NOT CUT YET: '+', '.join(PENDING), height=30, dxfattribs={'layer': 'TEXT'}).set_placement((0, -60))
    for b in range(1+max(q[0] for q in r)):
        m.add_lwpolyline([(0, b*(H+200)), (W, b*(H+200)), (W, b*(H+200)+H), (0, b*(H+200)+H)], close=True, dxfattribs={'layer': 'TEXT'})
        ax.plot([0, W, W, 0, 0], [b*(H+200)+q for q in (0, 0, H, H, 0)], 'k', lw=1)
    ax.set_aspect('equal'); ax.axis('off'); d.saveas(f'{out}/dxf/nest-{W}x{H}.dxf'); fig.savefig(f'/tmp/w/nest-{W}.png', dpi=60, bbox_inches='tight'); plt.close(fig)
with PdfPages(out+'/Panels.pdf') as pdf:
    for i, p in enumerate(P):
        fig, ax = plt.subplots(figsize=(11.7, 8.3)); poly, L = p.flat(); b = poly.bounds
        ax.fill(*poly.exterior.xy, fc='#eef1f0', ec='k', lw=1.2)
        for a, c in L: ax.plot([a[0], c[0]], [a[1], c[1]], 'r--', lw=1)
        for x, y, q in p.holes: ax.add_patch(plt.Circle((x, y), q/2, fc='w', ec='b'))
        for x, y, w, l in p.slots: ax.fill(*LineString([(x, y-(l-w)/2), (x, y+(l-w)/2)]).buffer(w/2).exterior.xy, fc='w', ec='b')
        for x, y, q in p.holes:
            if q > 10: ax.annotate(f'Ø{q:g} at {x:g}, {y:g}', (x, y+q/2), fontsize=7, ha='center', va='bottom', color='b')
        for x, y, w, l in p.slots: ax.annotate(f'slot {w:g} x {l:g} at {x:g}, {y:g}', (x+w/2, y), fontsize=7, color='b')
        ft = ', '.join(f'{h:g}' for _, h, _, _ in p.folds)
        ax.set_title(f'{i+1}. {p.name}', loc='left', fontsize=15)
        if warn(p): ax.set_title(warn(p), loc='right', fontsize=12, color='r', weight='bold')
        fig.text(.125, .05, f'Flat {b[2]-b[0]:g} x {b[3]-b[1]:g} mm. Main face {p.lu:g} x {p.lv:g}.'+(f' Folds {ft} mm, all 90° toward this face (red).' if ft else ' No folds.')+f' {p.note}\nSeen from the groove face. Origin at the main face corner.', fontsize=9)
        ax.set_aspect('equal'); ax.margins(.05); ax.grid(alpha=.25); pdf.savefig(fig); plt.close(fig)
A = sum(p.flat()[0].area for p in P)/1e6
print(f'{len(P)} panels, {A:.2f} m2, {A*3.8:.1f} kg')
