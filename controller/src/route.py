"""Stage 2: a small grid router. Reads geo.json, writes routes.json. Top and bottom carry signals; the inner
layers are planes, so a plane net only needs to reach a via inside its own area."""
import json, sys, time, heapq
import numpy as np
from numba import njit
from scipy import ndimage as nd
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import contains_xy
import layout as L
WORK = sys.argv[1]
S = 0.1; N = int(100 / S) + 1; CLR = 0.14; EPS = 0.09; VR, VD = 0.3, 0.15
XX, YY = np.meshgrid(np.arange(N) * S, np.arange(N) * S)
geo = json.load(open(f"{WORK}/geo.json"))


def raster(g):
    m = np.zeros((N, N), bool)
    if g.is_empty: return m
    x0, y0, x1, y1 = g.bounds
    a, b, c, d = max(0, int(x0 / S)), min(N, int(x1 / S) + 2), max(0, int(y0 / S)), min(N, int(y1 / S) + 2)
    if a < b and c < d: m[c:d, a:b] = contains_xy(g, XX[c:d, a:b], YY[c:d, a:b])
    return m


def edt(empty):
    """distance in mm to the nearest False cell; far away everywhere when there is none"""
    return np.full(empty.shape, 99.0) if empty.all() else nd.distance_transform_edt(empty) * S


nets = {}                        # net -> {F: [geoms], B: [geoms], drill: [(x, y, r)]}
def get(n): return nets.setdefault(n, dict(F=[], B=[], links=[]))
drills, smd, npth = [], [], []
for i, p in enumerate(geo["pads"]):
    pol = Polygon(p["poly"]) if len(p["poly"]) > 2 else Point(p["x"], p["y"]).buffer(p["drill"] / 2)
    if p["drill"]: drills.append((p["x"], p["y"], p["drill"] / 2))
    n = p["net"]
    if not n:
        if p["drill"] and p["drill"] >= 3: pol = Point(p["x"], p["y"]).buffer(3.2)
        elif p["drill"]: pol = pol.buffer(.08)
        n = f"__nc{i}"; g = get(n)
        for l in ("F", "B") if p["drill"] else p["layers"]: g[l].append(pol)
        continue
    g = get(n)
    for l in p["layers"]: g[l].append(pol)
    if p["drill"]: g["links"].append((p["x"], p["y"]))
    else: smd.append(pol)
for n, l, w, pts in L.TRK: get(n)[l].append(LineString(pts).buffer(w / 2))
for n, pol in L.FPOLY: get(n)["F"].append(Polygon(pol))
for n, x, y in L.VIA:
    g = get(n); g["F"].append(Point(x, y).buffer(VR)); g["B"].append(Point(x, y).buffer(VR)); g["links"].append((x, y)); drills.append((x, y, VD))
keep = raster(Polygon(L.KEEPOUT))
region = {n: Polygon(p).buffer(-.5) for n, p in L.IN2}
region["+3V3"] = box(.4, .4, 99.6, 61.2).buffer(-.5).difference(unary_union([Polygon(L.KEEPOUT).buffer(.6), Polygon(dict(L.IN2)["+12V"]).buffer(.7)]))
region["GND"] = box(.9, .9, 99.1, 99.1).difference(Polygon(L.KEEPOUT).buffer(.6))
REG = {n: raster(g) for n, g in region.items()}
fixed = {n: (raster(unary_union(g["F"])), raster(unary_union(g["B"]))) for n, g in nets.items()}
smdD = edt(~raster(unary_union(smd)))
edge = np.minimum(np.minimum(XX, 100 - XX), np.minimum(YY, 100 - YY))
real = [n for n in nets if not n.startswith("__")]
W = {n: L.WIDTH.get(n, .6 if n in ("+12V", "12V_PUMP", "12V_FAN") else .25 if n in ("GND", "+3V3") else .2) for n in real}
cnt = np.zeros((2, N, N), np.int16)
for a, b in fixed.values(): cnt[0] += a; cnt[1] += b

routes = {n: [] for n in real}   # list of (paths, vias, rasterF, rasterB)
hist = np.zeros((2, N, N), np.float32)


@njit(cache=True)
def astar(src, tgt, ok, cost, viaok, viacost, bb, plane):
    N = src.shape[1]; INF = 1e18
    dist = np.full(2 * N * N, INF); prev = np.full(2 * N * N, -1, np.int64); done = np.zeros(2 * N * N, np.uint8)
    h = [(0.0, 0.0, 0)]; h.pop()
    def H(y, x):
        if plane: return 0.0
        dy = max(bb[0] - y, 0, y - bb[1]); dx = max(bb[2] - x, 0, x - bb[3])
        return max(dx, dy) + 0.4142 * min(dx, dy)
    for l in range(2):
        for y in range(N):
            for x in range(N):
                if src[l, y, x]:
                    i = l * N * N + y * N + x; dist[i] = 0; heapq.heappush(h, (H(y, x), 0.0, i))
    while h:
        f, g0, i = heapq.heappop(h)
        if done[i]: continue
        done[i] = 1; l = i // (N * N); r = i % (N * N); y = r // N; x = r % N; g = dist[i]
        if tgt[l, y, x] and not src[l, y, x]:
            out = [i]
            while prev[out[-1]] >= 0: out.append(prev[out[-1]])
            return out, g
        if plane and viaok[y, x]:
            out = [i]
            while prev[out[-1]] >= 0: out.append(prev[out[-1]])
            return out, g
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy == 0 and dx == 0: continue
                yy = y + dy; xx = x + dx
                if yy < 0 or xx < 0 or yy >= N or xx >= N or not ok[l, yy, xx]: continue
                ng = g + (1.4142 if dy and dx else 1.0) * cost[l, yy, xx]; j = l * N * N + yy * N + xx
                if ng < dist[j]: dist[j] = ng; prev[j] = i; heapq.heappush(h, (ng + H(yy, xx), ng, j))
        if viaok[y, x] and not plane:
            j = (1 - l) * N * N + r; ng = g + viacost
            if ng < dist[j]: dist[j] = ng; prev[j] = i; heapq.heappush(h, (ng + H(y, x), ng, j))
    return [-1], INF


def comps(n):
    """label this net's copper on both layers, joining layers at drills"""
    F, B = fixed[n][0].copy(), fixed[n][1].copy(); lk = list(nets[n]["links"])
    for _, v, a, b in routes[n]: F |= a; B |= b; lk += v
    lf, nf = nd.label(F, np.ones((3, 3))); lb, nbb = nd.label(B, np.ones((3, 3))); lb[lb > 0] += nf
    par = list(range(nf + nbb + 1))
    def find(a):
        while par[a] != a: a = par[a]
        return a
    planar = set()
    for x, y in lk:
        r = int(round(y / S)), int(round(x / S)); a, b = lf[r], lb[r]
        if a and b: par[find(a)] = find(b)
        if n in REG and REG[n][r] and (a or b): planar.add(a or b)
    if planar:
        k = list(planar)
        for q in k[1:]: par[find(q)] = find(k[0])
    m = np.array([find(i) for i in range(len(par))]); m[0] = 0
    return m[lf], m[lb], (find(next(iter(planar))) if planar else None)


def soft_map(n):
    soft = np.zeros((2, N, N), bool)
    for m in real:
        if m == n: continue
        for _, _, a, b in routes[m]: soft[0] |= a; soft[1] |= b
    return soft


def allv():
    return [v for r in routes.values() for q in r for v in q[1]]


DBASE = np.zeros((N, N), bool)
def disc(m, x, y, r):
    a, b, c, d = max(0, int((x - r) / S)), int((x + r) / S) + 2, max(0, int((y - r) / S)), int((y + r) / S) + 2
    m[c:d, a:b] |= (XX[c:d, a:b] - x) ** 2 + (YY[c:d, a:b] - y) ** 2 < r * r
for x, y, r in drills: disc(DBASE, x, y, r + VD + .30)


def drillmap():
    m = DBASE.copy()
    for x, y in allv(): disc(m, x, y, 2 * VD + .30)
    return m


DH = {}
def hard_dist(n):
    if n not in DH:
        h = np.stack([cnt[k] - fixed[n][k] > 0 for k in (0, 1)]); h[:, keep] = True
        DH[n] = np.stack([edt(~h[k]) for k in (0, 1)]).astype(np.float32)
    return DH[n]


LOCK = {"USB_DN", "USB_DP", "FB", "COMP", "BOOT"}
def lockmap():
    m = np.zeros((2, N, N), bool)
    for q in LOCK:
        for _, _, a, b in routes.get(q, []): m[0] |= a; m[1] |= b
    return m


def route(n):
    """connect one more component of net n. returns 'done', 'fail' or a set of ripped nets"""
    lf, lb, pl = comps(n)
    ids = [i for i in np.unique(np.concatenate([np.unique(lf), np.unique(lb)])) if i]
    plane = n in REG
    if plane:
        ids = [i for i in ids if i != pl]
        if not ids: return "done"
    elif len(ids) <= 1: return "done"
    w = W[n]
    soft = soft_map(n)
    dh = hard_dist(n); ds = np.stack([edt(~soft[k]) for k in (0, 1)])
    need = w / 2 + CLR + EPS
    ok = (dh >= need - 1e-6) & (edge >= w / 2 + .3)
    # start and finish inside own copper even where a neighbour pad is close
    own = np.stack([(lf > 0), (lb > 0)])
    bad = ds < need - 1e-6
    cost = 1 + PEN * bad + hist
    if n not in LOCK: cost += 200 * (np.stack([edt(~LK[k]) for k in (0, 1)]) < need) if (LK := lockmap()).any() else 0
    vneed = VR + CLR + EPS
    vh = (dh.min(0) >= vneed) & (smdD >= VR + .1) & (edge >= VR + .4) & ~drillmap()
    vs = ds.min(0) < vneed
    viaok = vh & ~vs
    if plane: viaok &= REG[n]
    # start from the smallest component
    size = {i: (lf == i).sum() + (lb == i).sum() for i in ids}; s = min(ids, key=size.get)
    src = np.stack([lf == s, lb == s])
    if plane:
        tgt = np.stack([lf == pl, lb == pl]) if pl else np.zeros_like(src)
        bb = (0, N, 0, N)
    else:
        tgt = own & ~src; q = np.argwhere(tgt.any(0)); bb = (*[int(v) for v in (q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max())],)
    path, c = astar(src, tgt, ok | own, cost.astype(np.float64), viaok, 12.0, bb, plane)
    if path[0] < 0:
        return "fail"
    pts = [(int(i // (N * N)), (i % (N * N)) % N, (i % (N * N)) // N) for i in path][::-1]
    vias, segs, cur = [], [], [pts[0]]
    for a, bq in zip(pts, pts[1:]):
        if a[0] != bq[0]: segs.append(cur); vias.append((round(a[1] * S, 2), round(a[2] * S, 2))); cur = [bq]
        else: cur.append(bq)
    segs.append(cur)
    e = pts[-1]
    if plane and not tgt[e[0], e[2], e[1]]: vias.append((round(e[1] * S, 2), round(e[2] * S, 2)))
    out = []
    for sg in segs:
        if len(sg) < 2: continue
        k = [sg[0]]
        for a, b, c2 in zip(sg, sg[1:], sg[2:]):
            if (b[1] - a[1], b[2] - a[2]) != (c2[1] - b[1], c2[2] - b[2]): k.append(b)
        k.append(sg[-1]); out.append(("FB"[k[0][0]], [(round(q[1] * S, 2), round(q[2] * S, 2)) for q in k]))
    g = {"F": [Point(v).buffer(VR) for v in vias], "B": [Point(v).buffer(VR) for v in vias]}
    for l, k in out: g[l].append(LineString(k).buffer(w / 2))
    rf, rb = raster(unary_union(g["F"]) if g["F"] else Polygon()), raster(unary_union(g["B"]) if g["B"] else Polygon())
    routes[n].append((out, vias, rf, rb))
    # rip whatever now sits too close
    ripped = set()
    if bad[0][rf].any() or bad[1][rb].any() or any(vs[int(round(v[1] / S)), int(round(v[0] / S))] for v in vias):
        cl = [edt(~r) < CLR + EPS for r in (rf, rb)]
        for m in real:
            if m != n and any((a & cl[0]).any() or (b & cl[1]).any() for _, _, a, b in routes[m]):
                ripped.add(m)
                for _, _, a, b in routes[m]: hist[0][nd.binary_dilation(a & cl[0], iterations=2)] += 1.5; hist[1][nd.binary_dilation(b & cl[1], iterations=2)] += 1.5
                routes[m] = []
    return ripped


t0 = time.time(); PEN = 12.0
def span(n):
    g = unary_union(nets[n]["F"] + nets[n]["B"]).bounds; return (g[2] - g[0]) + (g[3] - g[1])
first = ["BOOT", "SW", "FB", "COMP", "COMP_Z", "SS", "USB_DN", "USB_DP", "BUCK_OUT"]
queue = first + sorted([n for n in real if n not in first and n not in REG], key=span) + sorted([n for n in real if n in REG], key=lambda n: n != "12V_LAMP")
fails = {}; steps = 0
import os, pickle
STATE = f"{WORK}/route_state.pkl"
if os.path.exists(STATE): routes, hist, queue = pickle.load(open(STATE, "rb")); print("resumed,", len(queue), "nets open")
while queue and time.time() - t0 < 100:
    n = queue.pop(0)
    while True:
        r = route(n); steps += 1
        if r == "done": break
        if r == "fail":
            fails[n] = fails.get(n, 0) + 1; print("no path:", n, flush=True)
            break
        for m in r:
            if m not in queue: queue.append(m)
        if r: print(f"{time.time() - t0:.0f}s {n} ripped {sorted(r)}; {len(queue)} left", flush=True)
pickle.dump((routes, hist, queue), open(STATE, "wb"))
print(f"{steps} connections in {time.time() - t0:.0f}s, failures: {fails}, open queue: {queue}")
# ground stitching wherever there is room
allc = np.stack([cnt[0] > 0, cnt[1] > 0]); allc[:, keep] = True
for r in routes.values():
    for _, _, a, b in r: allc[0] |= a; allc[1] |= b
d = np.minimum(*[edt(~allc[k]) for k in (0, 1)]); dm = drillmap(); st = []
for y in np.arange(3, 98, 4.0):
    for x in np.arange(3, 98, 4.0):
        i, j = int(round(y / S)), int(round(x / S))
        if d[i, j] > .7 and not dm[i, j] and REG["GND"][i, j]: st.append((round(float(x), 2), round(float(y), 2)))
json.dump(dict(tracks=[(n, l, W[n], k) for n, r in routes.items() for o, *_ in r for l, k in o],
               vias=[(n, *v) for n, r in routes.items() for q in r for v in q[1]] + [("GND", *v) for v in st]), open(f"{WORK}/routes.json", "w"))
