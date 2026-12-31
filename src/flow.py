"""Measure the water path on the exported mesh, then estimate how the supply divides.

Usage: python src/flow.py v5
The geometry section asserts. The flow section is a hand calculation (Manning n=0.01 in
the groove, sharp-crested weir at each tap) and is not evidence of real delivery.
"""
from pathlib import Path
import sys
import numpy as np
import trimesh

root = Path(sys.argv[1] if len(sys.argv) > 1 else 'v5')
P = trimesh.load(root/'export.3mf', force='scene').geometry

def hits(name, x, y):
    """Surface heights on a vertical line, highest first."""
    p = P[name].ray.intersects_location([[x+.0137, y+.0171, 400]], [[0, 0, -1]])[0]
    return sorted({round(float(q[2]), 2) for q in p}, reverse=True)

def ok(label, value, low, high=1e9):
    print(f'{label:52} {value:7.2f}')
    assert low <= value <= high, label

for name, mesh in P.items():
    assert mesh.is_volume and mesh.body_count == 1, name

# deck, tap x, basket y, side of the feed, deck height
taps = [('Source deck', 105, 300, 1, 142.5), ('Source deck', 355, 300, 1, 142.5),
        ('Turn deck', 704, 300, 1, 119), ('Turn deck', 572, 90, -1, 119),
        ('Drop deck', 280, 90, -1, 100), ('Drop deck', 160, 90, -1, 100)]
sills = []
for i, (n, x, y, s, z) in enumerate(taps, 1):
    floor = hits(n, x+6, y-44*s)[0]
    sill = hits(n, x, y-36.6*s)[0]
    landing = hits(n, x, y-33.2*s)[0]
    ok(f'Tap {i} sill above groove floor', sill-floor, .4, .6)
    ok(f'Tap {i} fall to landing', sill-landing, .4)
    port = hits(f'Basket {i}', x, y-28*s)
    tunnel = [q for q in port if q < z+11.4]
    ok(f'Basket {i} port open height', tunnel[0]-tunnel[1], 3.9)
    ok(f'Basket {i} foam seat above port roof', z+11.5-tunnel[0], 1.5)
    ok(f'Basket {i} landing above port floor', landing-tunnel[1], .5)
    sills.append((sill-floor)/1000)

for label, n, x0, x1, y, rise in [('Rear supply', 'Source deck', 30, 410, 256, -.01),
        ('Turn rear supply', 'Turn deck', 445, 770, 256, -.01), ('Turn front supply', 'Turn deck', 445, 770, 134, .01),
        ('Drop supply', 'Drop deck', 45, 410, 134, .01), ('Drain tray', 'Drain tray', 85, 420, 300, .02),
        ('Turn rear return', 'Root turn', 425, 770, 300, .02), ('Turn front return', 'Root turn', 425, 770, 90, -.02),
        ('Upper return', 'Upper root tray', 45, 430, 90, -.02)]:
    g = (hits(n, x1, y)[0]-hits(n, x0, y)[0])/(x1-x0)
    print(f'{label:52} {100*g:7.2f} % slope')
    assert abs(g-rise) < .0005, label

wall = hits('Drain tray', 442.8, 300)[0]
crest = hits('Overflow tail', 40+12, 390-111)[0]
drain = hits('Drain tail', 40+12, 390-69)[0]
ok('Overflow crest above drain lip', crest-drain, 4)
ok('Spill wall above overflow crest', wall-crest, 6)
ok('Rear lap gap', hits('Root turn', 442.8, 300)[-1]-wall, 3)
front = hits('Root turn', 421.3, 90)[0]
ok('Front lap gap', hits('Upper root tray', 421.3, 90)[-1]-front, 3)
ok('Front lap wall above floor', front-hits('Root turn', 430, 90)[0], 3)
for tray, deck, pts in [('Drain tray', 'Source deck', [(105, 360), (345, 360)]),
        ('Upper root tray', 'Drop deck', [(105, 35), (345, 35)]), ('Root turn', 'Turn deck', [(565, 355), (705, 30)])]:
    for x, y in pts:
        ok(f'{deck} locating post engagement', hits(tray, x, y)[0]-P[deck].bounds[0][2], 2)
        assert not hits(deck, x, y), deck

def weir(b, h): return 1.77*b*max(h, 0)**1.5*6e7
def depth(q):
    lo, hi = 0, .03
    for _ in range(50):
        h = (lo+hi)/2; a = .0152*h
        if 100*a*(a/(.0152+2*h))**(2/3)*.1*6e7 < q: lo = h
        else: hi = h
    return h
starts = [160-hits('Source deck', 30, 256)[0], 137.6-hits('Turn deck', 445, 256)[0], 114.2-hits('Drop deck', 430, 134)[0]]
print('\nEstimated mL/min. Depths at the start of each groove run against the depth available', np.round(starts, 1))
for q0 in (300, 500, 800, 1000, 1200):
    q = q0; out = []; d = [depth(q)*1000]
    for i, s in enumerate(sills):
        t = min(q, weir(.0024, depth(q)-s)); q -= t; out.append(round(t))
        if i in (1, 3): d.append(depth(q)*1000)
    print(q0, 'taps', out, 'bulk', round(q), 'depth', np.round(d, 1))
    assert all(a < b for a, b in zip(d, starts))
print('\nAll geometry checks passed. Flow figures are estimates until a water test.')
