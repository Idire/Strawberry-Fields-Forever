"""Single source for the BROR enclosure. Units mm.
World axes match the planter: X from left, Y from front, Z=0 is the top of the
chamber shelf, over the 840 x 390 shelf footprint.
A panel is a rectangle seen from its groove (inside) face, with folds toward
that face. Sizes are OUTSIDE sizes, so a fold line lies on the outside corner."""
from shapely.geometry import box, Point, LineString
from shapely.ops import unary_union

T = 3.0                # sandwich panel thickness
SHELF_W, SHELF_D = 840, 390
POST = 40              # ASSUMED visible width of a post seen from the front
POST_IN = 850/2-POST   # half opening between front posts
# BROR hooks look about 200 apart in IKEA's photo, and a shelf is 50 deep, so an
# 800 bay is about 750 clear. The box is 735 high.
BAY, TANK_BAY = 800, 600
TOP = 735
Z_WIN = TOP-201        # underside of the clear window
Z_TRAY = TOP-46        # underside of the lamp tray
TANK_H = 320
LAMPS_X = [136, 278, 420, 562, 704]
LAMPS_Y = [55, 145, 235, 325]
LAMP_CABLE = 12        # cable hole behind each surface-mount E27 holder
SOCKET_D, SOCKET_H = 88, 60  # LARGEST holder that fits, real size not measured
BULB_OUT = 82          # 107 long A60 bulb, about 25 of it inside the holder
SCREW_PITCH = None     # set to the holder's screw spacing to add the screw holes
# group for each (column,row): every group reaches both ends and all rows
GROUP = lambda c, r: (2*c+r) % 4 + 1
CHUTE = (40, 300, 42)  # x, y, spacing of the two planter tails
HOSE = (36, 212)

AX = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1),
      '-x': (-1, 0, 0), '-y': (0, -1, 0), '-z': (0, 0, -1)}


class Panel:
    def __init__(s, name, o, u, v, n, lu, lv, folds=(), holes=(), slots=(), qty=1, note='', color='#E9ECEB'):
        s.name, s.o, s.lu, s.lv, s.folds = name, o, lu, lv, list(folds)
        s.u, s.v, s.n = AX[u], AX[v], AX[n]
        s.holes, s.slots, s.qty, s.note, s.color = list(holes), list(slots), qty, note, color

    def world(s, a, b, c):
        return [s.o[i]+a*s.u[i]+b*s.v[i]+c*s.n[i] for i in range(3)]

    def bbox(s, a0, a1, b0, b1, c0, c1):
        p, q = s.world(a0, b0, c0), s.world(a1, b1, c1)
        return [min(x) for x in zip(p, q)], [max(x) for x in zip(p, q)]

    def solids(s):
        out = [s.bbox(0, s.lu, 0, s.lv, 0, T)]
        for e, h, a, b in s.folds:
            r = {'u0': (0, T, a, b), 'u1': (s.lu-T, s.lu, a, b),
                 'v0': (a, b, 0, T), 'v1': (a, b, s.lv-T, s.lv)}[e]
            out.append(s.bbox(*r, 0, h))
        return out

    def flat(s):
        """outline polygon, fold lines"""
        r, lines = [box(0, 0, s.lu, s.lv)], []
        for e, h, a, b in s.folds:
            r.append({'u0': box(-h, a, 0, b), 'u1': box(s.lu, a, s.lu+h, b),
                      'v0': box(a, -h, b, 0), 'v1': box(a, s.lv, b, s.lv+h)}[e])
            lines.append({'u0': ((0, a), (0, b)), 'u1': ((s.lu, a), (s.lu, b)),
                          'v0': ((a, 0), (b, 0)), 'v1': ((a, s.lv), (b, s.lv))}[e])
        return unary_union(r).simplify(0), lines

    def cut_area(s):
        a = s.flat()[0].area
        a -= sum(Point(x, y).buffer(d/2).area for x, y, d in s.holes)
        return a-sum(LineString([(x, y-(l-w)/2), (x, y+(l-w)/2)]).buffer(w/2).area for x, y, w, l in s.slots)


def four(x, y, p, d):
    return [(x+i*p, y+j*p, d) for i in (-1, 1) for j in (-1, 1)]


def build():
    P = []
    add = lambda *a, **k: P.append(Panel(*a, **k))
    r = 4.2
    cx, cy, cs = CHUTE
    # 1 pan and cap: outermost, so wall condensate runs into the pan
    add('Floor tray', (4, 3, 0), 'x', 'y', 'z', 832, 384,
        [('u0', 30, 0, 384), ('u1', 30, 0, 384), ('v0', 30, 3.5, 828.5), ('v1', 30, 3.5, 828.5)],
        holes=[(HOSE[0]-4, HOSE[1]-3, 25)], slots=[(cx-4, cy-3, 44, cs+44)],
        note='Seal the four corners. Folds up.')
    add('Top cap', (4, 387, TOP), 'x', '-y', '-z', 832, 384,
        [('u0', 20, 0, 384), ('u1', 20, 0, 384), ('v0', 20, 3.5, 828.5), ('v1', 20, 3.5, 828.5)],
        note='Folds down over the walls. Lifts off.')
    # 2 walls
    def side(nm, left):
        def h(y, z, d):
            return ((y-6.5) if left else (383.5-y), z-3, d)
        ho = [h(195, TOP-123, 114)]+[h(195+a, TOP-123+b, 4.3) for a in (-52.5, 52.5) for b in (-52.5, 52.5)]
        zc = 275 if left else TOP-316
        ho += [h(195, zc, 152)]+[h(195+a, zc+b, 4.3) for a in (-85, 85) for b in (-85, 85)]
        if left:
            ho += [h(195, TOP-291, 38)]+[h(195+a, TOP-291+b, 3.2) for a in (-16, 16) for b in (-16, 16)]
        else:
            ho += [h(95, 260, 50), h(290, 260, 38)]
        ho += [h(y, Z_WIN-12, r) for y in (60, 195, 330)]+[h(y, TOP-35, r) for y in (40, 175, 310)]
        fr, bk = ('u0', 'u1') if left else ('u1', 'u0')
        o = (7.5, 6.5, 3) if left else (832.5, 383.5, 3)
        add(nm, o, 'y' if left else '-y', 'z', 'x' if left else '-x', 377, TOP-6,
            [(fr, 55, 0, TOP-6), (bk, 25, 0, TOP-6)], holes=ho, note='Wide fold is the front frame.')
    side('Left wall', True)
    side('Right wall', False)
    hb = [(829-x, z-3, r) for x in (20, 820) for z in (40, 205, 370, TOP-200, TOP-31)]
    hb += [(829-x, Z_WIN-18, r) for x in (120, 270, 420, 570, 720)]
    hb += [(829-45, TOP-94, 20), (829-795, TOP-94, 20), (829-795, TOP-249, 20)]
    add('Back wall', (829, 377.5, 3), '-x', 'z', 'y', 818, TOP-6, holes=hb, note='Flat. Rivets to the wall rear folds.')
    # 3 window supports. Face = vertical leg
    for nm, o, u in (('Front window rail', (11, 9.5, Z_WIN), 'x'), ('Rear window rail', (829, 377.5, Z_WIN), '-x')):
        add(nm, o, u, '-z', 'y' if u == 'x' else '-y', 818, 28, [('v0', 25, 0, 818)], note='Carries the clear window.')
    for nm, o, u, n in (('Left window ledge', (10.5, 352, Z_WIN), '-y', 'x'), ('Right window ledge', (829.5, 35, Z_WIN), 'y', '-x')):
        add(nm, o, u, '-z', n, 317, 25, [('v0', 25, 0, 317)], note='Carries the clear window.')
    add('Window centre bar', (405, 374, Z_WIN-3), 'x', '-y', '-z', 30, 361, [('u0', 25, 26, 335)], note='Under both rails, supports the window joint.')
    # 4 lamp compartment
    for nm, o, u, n in (('Left lamp rail', (10.5, 13, Z_TRAY-3), 'y', 'x'), ('Right lamp rail', (829.5, 335, Z_TRAY-3), '-y', '-x')):
        add(nm, o, u, 'z', n, 322, 25, [('v0', 70, 0, 322)], note='Lamp tray slides on the 70 leg.')
    lh = [(x-64, y-6.5, LAMP_CABLE) for x in LAMPS_X for y in LAMPS_Y]
    if SCREW_PITCH:
        lh += [(x-64+i*SCREW_PITCH/2, y-6.5, 4.3) for x in LAMPS_X for y in LAMPS_Y for i in (-1, 1)]
    add('Lamp tray', (64, 6.5, Z_TRAY), 'x', 'y', 'z', 712, 365.5,
        [('u0', 20, 0, 365.5), ('u1', 20, 0, 365.5), ('v0', 20, 3.5, 708.5), ('v1', 20, 3.5, 708.5)],
        holes=lh, note='Cable holes only. Mark the screw holes from the lamp holder. Holder base 88 mm at most.', color='#D9B64A')
    add('Lamp fascia', (48, 6.5, Z_WIN+1), 'x', 'z', '-y', 744, 178,
        holes=[(x-48, 166, r) for x in (90, 255, 420, 585, 750)], note='Flat. Rivets to the lamp tray front fold.', color='#235F55')
    # 5 door
    add('Door', (792, -12, 34), '-x', 'z', 'y', 744, Z_WIN-36,
        [('u0', 15.5, 0, Z_WIN-36), ('u1', 15.5, 0, Z_WIN-36), ('v1', 15.5, 3.5, 740.5), ('v0', 27, 17, 727)],
        note='Long bottom fold drips into the tray.', color='#235F55')
    # 6 covers and tank lid
    add('Left port cover', (4.5, 100, 180), 'y', 'z', 'x', 190, 190, holes=four(95, 95, 85, 4.3), note='Closes the air conditioner return until fitted.', color='#679787')
    add('Right port cover', (835.5, 290, TOP-411), '-y', 'z', '-x', 190, 190, holes=four(95, 95, 85, 4.3), note='Closes the air conditioner supply until fitted.', color='#679787')
    zl = -TANK_BAY+TANK_H+3
    add('Tank lid', (0, 349, zl), 'x', '-y', '-z', 408, 308,
        [('u0', 20, 0, 308), ('u1', 20, 0, 308), ('v0', 20, 3.5, 404.5), ('v1', 20, 3.5, 404.5)],
        holes=[(HOSE[0], 349-HOSE[1], 25), (330, 80, 60), (330, 160, 16), (330, 200, 16), (330, 240, 16)],
        slots=[(cx, 349-cy, 50, cs+50)], note='For a 400 x 300 x 320 box. Measure yours first.', color='#679787')
    for p in P:  # flats are drawn from the groove face, so each frame must be right-handed
        u, v, n = p.u, p.v, p.n
        assert tuple(u[(i+1) % 3]*v[(i+2) % 3]-u[(i+2) % 3]*v[(i+1) % 3] for i in range(3)) == n, p.name
    return P
