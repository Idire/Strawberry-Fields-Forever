"""Single source for the BROR enclosure. Units mm.
World axes match the planter: X from left, Y from front, Z=0 is the top of the
chamber shelf, over the 840 x 390 shelf footprint.
A panel is a rectangle seen from its groove (inside) face, with folds toward
that face. Sizes are OUTSIDE sizes, so a fold line lies on the outside corner."""
import os
from shapely.geometry import box, Point, LineString
from shapely.ops import unary_union

# ---- MEASURE THESE, then rerun flats.py and model.py ----
# HOOK and POST come from IKEA's own 3D models, SOCKET_D and SOCKET_H from the owner.
# The screw and tank sizes are still estimates.
M = dict(
    HOOK=200,          # BROR hook spacing up the post
    POST=43,           # width of a front post, 40 leg plus hook bosses
    SOCKET_D=60,       # E27 holder base diameter, measured
    SOCKET_H=50,       # E27 holder total height, measured
    SCREW_PITCH=40,    # ESTIMATE between its two screw holes, slots allow +/- 8
    SCREW_D=4.3,       # ESTIMATE of the slot width for its screws
    BULB_L=110,        # IKEA SOLHETTA E27 806 lm, 60 mm wide
    TANK_W=380, TANK_D=290, TANK_H=315,  # outside, BAMBOX 24 L from its listing
)
# parts that still rest on an estimate. Remove a name once its sizes are measured.
PENDING = {'Lamp tray': 'holder screws', 'Tank lid': 'tank'}
# try other values without editing: BROR_SET="POST=45,TANK_H=220" python ...
for kv in filter(None, os.environ.get('BROR_SET', '').split(',')):
    k, v = kv.split('='); assert k.strip() in M, k; M[k.strip()] = float(v)
HOOK, POST, SOCKET_D, SOCKET_H, SCREW_PITCH, SCREW_D, BULB_L, TANK_W, TANK_D, TANK_H = M.values()

# ---- derived ----
T = 3.0                # sandwich panel thickness
SHELF_W, SHELF_D = 840, 390
BAY, TANK_BAY = 4*HOOK, 3*HOOK   # shelf pitches: above the chamber, below it
SHELF_T = 52           # shelf edge depth, 51.6 in IKEA's model
TOP = BAY-SHELF_T-13   # 13 spare
Z_TRAY = TOP-46        # underside of the lamp tray
BULB_OUT = BULB_L-25   # about 25 of the bulb sits inside the holder
Z_WIN = Z_TRAY-max(SOCKET_H+BULB_OUT+20, 140)-3  # underside of the clear window
DOOR_W = 850-2*POST-26
DOOR_X = 420-DOOR_W/2
FOLD = DOOR_X+7        # front frame fold, gives the door 14.5 overlap
TRAY_X = DOOR_X+16
TRAY_W = 840-2*TRAY_X
RAIL = DOOR_X+22
LAMP_DX = int(TRAY_W/5)
LAMPS_X = [420+LAMP_DX*i for i in range(-2, 3)]
LAMPS_Y = [55, 145, 235, 325]
LAMP_CABLE = 12        # cable hole behind each surface-mount holder
TANK_X = 6
TANK_Y = min(205, 380-TANK_D/2)  # centre, back far enough to leave lid behind the chute hole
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
    ZF = (Z_WIN+3+Z_TRAY)/2  # lamp fan centre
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
        ho = [h(195, ZF, 114)]+[h(195+a, ZF+b, 4.3) for a in (-52.5, 52.5) for b in (-52.5, 52.5)]
        zc = 275 if left else Z_WIN-115
        ho += [h(195, zc, 152)]+[h(195+a, zc+b, 4.3) for a in (-85, 85) for b in (-85, 85)]
        if left:
            ho += [h(195, Z_WIN-90, 38)]+[h(195+a, Z_WIN-90+b, 3.2) for a in (-16, 16) for b in (-16, 16)]
        else:
            ho += [h(95, 260, 50), h(290, 260, 38)]
        ho += [h(y, Z_WIN-12, r) for y in (60, 195, 330)]+[h(y, TOP-35, r) for y in (40, 175, 310)]
        fr, bk = ('u0', 'u1') if left else ('u1', 'u0')
        o = (7.5, 6.5, 3) if left else (832.5, 383.5, 3)
        add(nm, o, 'y' if left else '-y', 'z', 'x' if left else '-x', 377, TOP-6,
            [(fr, FOLD, 0, TOP-6), (bk, 25, 0, TOP-6)], holes=ho, note='Wide fold is the front frame.')
    side('Left wall', True)
    side('Right wall', False)
    hb = [(829-x, z-3, r) for x in (20, 820) for z in (40, 205, 370, Z_WIN+1, TOP-31)]
    hb += [(829-x, Z_WIN-18, r) for x in (120, 270, 420, 570, 720)]
    hb += [(829-45, TOP-94, 20), (829-795, TOP-94, 20), (829-795, Z_WIN-48, 20)]
    add('Back wall', (829, 377.5, 3), '-x', 'z', 'y', 818, TOP-6, holes=hb, note='Flat. Rivets to the wall rear folds.')
    # 3 window supports. Face = vertical leg
    for nm, o, u in (('Front window rail', (11, 9.5, Z_WIN), 'x'), ('Rear window rail', (829, 377.5, Z_WIN), '-x')):
        add(nm, o, u, '-z', 'y' if u == 'x' else '-y', 818, 28, [('v0', 25, 0, 818)], note='Carries the clear window.')
    for nm, o, u, n in (('Left window ledge', (10.5, 352, Z_WIN), '-y', 'x'), ('Right window ledge', (829.5, 35, Z_WIN), 'y', '-x')):
        add(nm, o, u, '-z', n, 317, 25, [('v0', 25, 0, 317)], note='Carries the clear window.')
    add('Window centre bar', (405, 374, Z_WIN-3), 'x', '-y', '-z', 30, 361, [('u0', 25, 26, 335)], note='Under both rails, supports the window joint.')
    # 4 lamp compartment
    for nm, o, u, n in (('Left lamp rail', (10.5, 13, Z_TRAY-3), 'y', 'x'), ('Right lamp rail', (829.5, 335, Z_TRAY-3), '-y', '-x')):
        add(nm, o, u, 'z', n, 322, 25, [('v0', RAIL, 0, 322)], note='Lamp tray slides on the wide leg.')
    lh = [(x-TRAY_X, y-6.5, LAMP_CABLE) for x in LAMPS_X for y in LAMPS_Y]
    ls = [(x-TRAY_X, y-6.5+i*SCREW_PITCH/2, SCREW_D, SCREW_D+8) for x in LAMPS_X for y in LAMPS_Y for i in (-1, 1)]
    add('Lamp tray', (TRAY_X, 6.5, Z_TRAY), 'x', 'y', 'z', TRAY_W, 365.5,
        [('u0', 20, 0, 365.5), ('u1', 20, 0, 365.5), ('v0', 20, 3.5, TRAY_W-3.5), ('v1', 20, 3.5, TRAY_W-3.5)],
        holes=lh, slots=ls, note=f'Slots take holder screws {SCREW_PITCH-8:g} to {SCREW_PITCH+8:g} mm apart.', color='#D9B64A')
    add('Lamp fascia', (DOOR_X, 6.5, Z_WIN+1), 'x', 'z', '-y', DOOR_W, TOP-23-Z_WIN,
        holes=[(DOOR_W/2+i*165*DOOR_W/744, Z_TRAY+11-Z_WIN, r) for i in range(-2, 3)], note='Flat. Rivets to the lamp tray front fold.', color='#235F55')
    # 5 door
    add('Door', (DOOR_X+DOOR_W, -12, 34), '-x', 'z', 'y', DOOR_W, Z_WIN-36,
        [('u0', 15.5, 0, Z_WIN-36), ('u1', 15.5, 0, Z_WIN-36), ('v1', 15.5, 3.5, DOOR_W-3.5), ('v0', 27, 17, DOOR_W-17)],
        note='Long bottom fold drips into the tray.', color='#235F55')
    # 6 covers and tank lid
    add('Left port cover', (4.5, 100, 180), 'y', 'z', 'x', 190, 190, holes=four(95, 95, 85, 4.3), note='Closes the air conditioner return until fitted.', color='#679787')
    add('Right port cover', (835.5, 290, Z_WIN-210), '-y', 'z', '-x', 190, 190, holes=four(95, 95, 85, 4.3), note='Closes the air conditioner supply until fitted.', color='#679787')
    zl = -TANK_BAY+TANK_H+3
    lx, lw, ld, ly, px = TANK_X-6, TANK_W+12, TANK_D+12, TANK_Y+TANK_D/2+6, TANK_W-66
    add('Tank lid', (lx, ly, zl), 'x', '-y', '-z', lw, ld,
        [('u0', 20, 0, ld), ('u1', 20, 0, ld), ('v0', 20, 3.5, lw-3.5), ('v1', 20, 3.5, lw-3.5)],
        holes=[(HOSE[0]-lx, ly-HOSE[1], 25), (HOSE[0]-lx+60, ly-HOSE[1], 40), (px, 60, 60)]+[(px, ld/2+a, 16) for a in (0, 35, 70)],
        slots=[(cx-lx, ly-cy, 50, cs+50)], note='Sits over the tank rim with 3 mm spare each side. The 40 mm hole passes the pump plug and return hose.', color='#679787')
    # fit rules: fail loudly instead of drawing a box that cannot be built
    for ok, why in (
        (LAMPS_Y[1]-LAMPS_Y[0] >= SOCKET_D+2 and LAMP_DX >= SOCKET_D+2, 'lamp holders touch each other'),
        (SCREW_PITCH/2+SCREW_D/2+4 <= SOCKET_D/2-2 and SCREW_PITCH/2-SCREW_D/2-4 > LAMP_CABLE/2+3, 'screw slots miss the holder base or hit the cable hole'),
        (LAMPS_X[0]-SOCKET_D/2 >= 10.5+RAIL+1, 'end lamps hit the lamp rail'),
        (DOOR_X-7.5 >= 10 and TRAY_W > 600, 'post too wide or too narrow'),
        (Z_WIN >= 188+250, 'under 250 mm left for the plants'),
        (Z_WIN-90-21 >= 370 and Z_WIN-191 >= 285, 'side openings overlap'),
        (TANK_D <= 340 and TANK_Y+TANK_D/2+6-(cy+cs/2+25) >= 8, 'tank too deep, or too shallow for the drain opening'),
        (TANK_Y-TANK_D/2 >= 5 and TANK_W >= 250 and TANK_X+TANK_W <= 590, 'tank width or position leaves no room for the humidifier'),
        (TANK_H+3+30 <= TANK_BAY-SHELF_T, 'tank too tall for its shelf')):
        assert ok, why
    for p in P:  # flats are drawn from the groove face, so each frame must be right-handed
        u, v, n = p.u, p.v, p.n
        assert tuple(u[(i+1) % 3]*v[(i+2) % 3]-u[(i+2) % 3]*v[(i+1) % 3] for i in range(3)) == n, p.name
    return P
