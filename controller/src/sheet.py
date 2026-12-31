"""Small drawing kit for make_schematic.py: symbols, wires, labels, and a check that the drawing says what parts.py says.

Coordinates are in grid units of 1.27 mm from the top left corner of the current page, y down.
All pages sit side by side on one KiCad sheet, so net names and symbol ids do not depend on the page a part is drawn on.
"""
import re, uuid
from collections import defaultdict
from parts import parts, BY

U = 1.27
NS = uuid.UUID("5f0c9b0a-2f3c-4e58-9d5c-6b1f7a1c0001")
ROOT = str(uuid.uuid5(NS, "root"))
PW, PH, GAP, MARGIN, COLS = 200, 140, 8, 12, 4         # page size, distance between pages, sheet margin, pages per row
P, I, O, B, W, WO = "passive", "input", "output", "bidirectional", "power_in", "power_out"
RED, GREEN, GREY, INK = (190, 0, 0), (0, 120, 60), (120, 120, 120), (40, 40, 40)
_ids = defaultdict(int)


def u(*a): return str(uuid.uuid5(NS, "/".join(map(str, a))))


def fresh(kind):
    _ids[kind] += 1
    return u(kind, _ids[kind])


def mm(v): return round(v * U, 4)
def font(size=1.27, bold=False, color=None):
    c = f' (color {color[0]} {color[1]} {color[2]} 1)' if color else ""
    return f'(font (size {size} {size}){" (bold yes)" if bold else ""}{c})'
def width(s, size=1.27): return sum(.55 if c in "il1.,:'()| " else 1.12 if c in "MWmw" else .93 for c in s) * size / U


# ---------------------------------------------------------------- symbols
defs, pins, body = {}, {}, {}       # library text; {num: (x, y, outward dx, dy)} with y down; body box (x0, y0, x1, y1)


def std(syms, name, lib, src):
    t = open(f"{syms}/{lib}.kicad_sym").read()
    s = re.search(r'\t\(symbol "%s"\n.*?\n\t\)' % re.escape(src), t, re.S).group(0)
    defs[name] = s.replace(f'(symbol "{src}"', f'(symbol "{name}"').replace(f'(symbol "{src}_', f'(symbol "{name}_')
    pins[name] = {}
    for x, y, a, num in re.findall(r'\(pin \S+ \S+\s+\(at (\S+) (\S+) (\S+)\).*?\(number "([^"]*)"', s, re.S):
        d = {0: (-1, 0), 180: (1, 0), 90: (0, 1), 270: (0, -1)}[int(float(a))]
        pins[name][num] = (round(float(x) / U), round(-float(y) / U), *d)
    body[name] = {"NMOS": (-2, -2.4, 2.6, 2.4), "GND": (-1, 0, 1, 2), "PWR_FLAG": (-1, -2, 1, 0), "D_Schottky": (-1, -1, 1, 1), "D": (-1, -1, 1, 1), "LED": (-1.3, -1.9, 1.3, 1)}.get(name, (-1, -2, 1, 2))


def custom(name, box, plist, art=None, names=True, numbers=True):
    """box = (x0, y0, x1, y1); plist = (number, name, type, x, y, side) with (x, y) the wire end and side one of l r t b."""
    x0, y0, x1, y1 = box
    s = f'\t(symbol "{name}"\n'
    if not numbers: s += "\t\t(pin_numbers (hide yes))\n"
    s += f'\t\t(pin_names (offset 0.8){"" if names else " (hide yes)"})\n\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n'
    for k in ("Reference", "Value", "Footprint", "Datasheet", "Description"):
        s += f'\t\t(property "{k}" "{"U" if k == "Reference" else ""}" (at 0 0 0) (effects {font()}{"" if k in ("Reference", "Value") else " (hide yes)"}))\n'
    s += f'\t\t(symbol "{name}_0_1"\n'
    if art is None:
        s += (f'\t\t\t(rectangle (start {mm(x0)} {mm(-y0)}) (end {mm(x1)} {mm(-y1)}) (stroke (width 0.254) (type default)) (fill (type background)))\n')
    for a in art or []: s += "\t\t\t" + a + "\n"
    s += f'\t\t)\n\t\t(symbol "{name}_1_1"\n'
    pins[name] = {}
    for num, nm, ty, x, y, side in plist:
        ang, dx, dy = {"l": (0, -1, 0), "r": (180, 1, 0), "t": (270, 0, -1), "b": (90, 0, 1)}[side]
        ln = {"l": x0 - x, "r": x - x1, "t": y0 - y, "b": y - y1}[side]
        pins[name][num] = (x, y, dx, dy)
        s += f'\t\t\t(pin {ty} line (at {mm(x)} {mm(-y)} {ang}) (length {mm(ln)}) (name "{nm}" (effects {font()})) (number "{num}" (effects {font(1.0)})))\n'
    defs[name] = s + "\t\t)\n\t\t(embedded_fonts no)\n\t)"
    body[name] = box


def line_art(*pts, w=.254, dash=False, fill="none"):
    return (f'(polyline (pts {" ".join(f"(xy {mm(x)} {mm(-y)})" for x, y in pts)}) (stroke (width {w}) (type {"dash" if dash else "default"})) (fill (type {fill})))')


def connector(name, side, rows, w=12, pitch=3):
    """rows from top to bottom: (pin number, printed name) or None for a gap; side = where the wires leave."""
    plist = [(str(r[0]), r[1], P, (w / 2 + 2) * (1 if side == "r" else -1), i * pitch, side) for i, r in enumerate(rows) if r]
    custom(name, (-w / 2, -2, w / 2, (len(rows) - 1) * pitch + 2), plist)


# ---------------------------------------------------------------- what has been drawn
out, segs, texts, solids, placed, labels, ports, frames = [], [], [], [], {}, [], [], []
ncs = []
page = 0
ox = oy = 0


def start(n, title, sub=""):
    global page, ox, oy
    page = n; c, r = (n - 1) % COLS, (n - 1) // COLS
    ox, oy = MARGIN + c * (PW + GAP), MARGIN + r * (PH + GAP)
    frames.append((n, title, ox, oy))
    shape(0, 0, PW, PH, INK, .3); graphic((0, 11), (PW, 11), color=INK, w=.3)
    note(4, 6, f"{n}   {title}", 3, True, INK, check=False)
    note(4, PH - 3, sub, 1.27, False, GREY, check=False)
    s = f"Strawberry grow controller, revision 3    page {n} of 12"
    note(PW - 4 - width(s), PH - 3, s, 1.27, False, GREY, check=False)


def at(x, y): return f"{mm(ox + x)} {mm(oy + y)}"


def note(x, y, s, size=1.4, bold=False, color=GREEN, check=True, center=False):
    s = s.strip("\n")
    lines = s.split("\n"); w = max(map(lambda t: width(t, size), lines)); h = len(lines) * size * 1.62 / U
    if not s: return
    if center: x -= w / 2
    esc = s.replace("\n", "\\n")
    out.append(f'\t(text "{esc}" (exclude_from_sim no) (at {at(x, y)} 0) (effects {font(size, bold, color)} '
               f'(justify left {"" if len(lines) == 1 else "top"})) (uuid "{fresh("t")}"))'.replace("left )", "left)"))
    if check: texts.append((page, x, y - (size / U * .6 if len(lines) == 1 else 0), x + w, y + (size / U * .6 if len(lines) == 1 else h), s[:30]))


def shape(x0, y0, x1, y1, color=GREY, w=.2, dash=False, fill=None):
    f = f'(type color) (color {fill[0]} {fill[1]} {fill[2]} {fill[3]})' if fill else "(type none)"
    out.append(f'\t(rectangle (start {at(x0, y0)}) (end {at(x1, y1)}) (stroke (width {w}) (type {"dash" if dash else "default"}) (color {color[0]} {color[1]} {color[2]} 1)) '
               f'(fill {f}) (uuid "{fresh("r")}"))')


def graphic(*pts, color=GREY, w=.2, dash=False):
    out.append(f'\t(polyline (pts {" ".join(f"(xy {at(x, y)})" for x, y in pts)}) (stroke (width {w}) (type {"dash" if dash else "default"}) (color {color[0]} {color[1]} {color[2]} 1)) '
               f'(fill (type none)) (uuid "{fresh("g")}"))')


def arrow(*pts, color=GREY, w=.35):
    graphic(*pts, color=color, w=w)
    (xa, ya), (x, y) = pts[-2:]
    dx, dy = (x > xa) - (x < xa), (y > ya) - (y < ya)
    graphic((x - 1.6 * dx - .9 * dy, y - 1.6 * dy - .9 * dx), (x, y), (x - 1.6 * dx + .9 * dy, y - 1.6 * dy + .9 * dx), color=color, w=w)


def mains_zone(x0, y0, x1, y1, s="230 V"):
    shape(x0, y0, x1, y1, RED, .2, True, (255, 60, 40, .07)); note(x0 + 1.5, y0 + 2.2, s, 1.4, True, RED)


def turn(x, y, rot, mir):
    x, y = {0: (x, y), 90: (y, -x), 180: (-x, -y), 270: (-y, x)}[rot]
    return (-x if mir else x), y


_pw = [0, 0]


def _symbol(ref, name, x, y, rot, mir, fields, dnp=False, bom=True):
    s = (f'\t(symbol (lib_id "sff:{name}") (at {at(x, y)} {rot}){" (mirror y)" if mir else ""} (unit 1) (exclude_from_sim no) (in_bom {"yes" if bom else "no"}) '
         f'(on_board yes) (dnp {"yes" if dnp else "no"}) (uuid "{u("s", ref)}")\n')
    flip = mir or rot in (90, 180)
    for k, v, px, py, j, vis, size in fields:
        if flip and j in ("left", "right"): j = "right" if j == "left" else "left"
        just = f" (justify {j})" if j else ""
        s += f'\t\t(property "{k}" "{v}" (at {at(px, py)} {90 if rot in (90, 270) else 0}) (effects {font(size)}{just}{"" if vis else " (hide yes)"}))\n'
    for num in pins[name]: s += f'\t\t(pin "{num}" (uuid "{u("p", ref, num)}"))\n'
    out.append(s + f'\t\t(instances (project "controller" (path "/{ROOT}" (reference "{ref}") (unit 1)))))')
    x0, y0, x1, y1 = body[name]
    c = [turn(a, b, rot, mir) for a, b in ((x0, y0), (x1, y1))]
    solids.append((page, x + min(c[0][0], c[1][0]), y + min(c[0][1], c[1][1]), x + max(c[0][0], c[1][0]), y + max(c[0][1], c[1][1]), ref))


def part(tag, x, y, rot=0, mir=False, sym=None, fld=None, value=None):
    """fld = (x offset, y offset, justify) of the reference; the value goes on the line below."""
    p = BY[tag]; name = sym or p["sym"]; assert tag not in placed, tag
    x0, y0, x1, y1 = body[name]
    if fld is None:
        if name in ("R", "C", "L", "Fuse", "Polyfuse", "C_Polarized", "Varistor", "NTC", "D_Schottky", "D", "LED"):
            vertical = (rot in (90, 270)) == (name in ("D_Schottky", "D", "LED"))
            fld = (1.9, -.9, "left") if vertical else (0, -5 if name == "NTC" else -4.1, "")
        elif name == "NMOS": fld = (4.2, -.9, "left")
        else: fld = (x0 if not mir else -x1, y0 - 3.6, "left")
    fx, fy, j = fld
    v = p["value"]; r = p["ref"]
    f = [("Reference", r, x + fx, y + fy, j, True, 1.27), ("Value", v, x + fx, y + fy + 1.9, j, True, 1.27)]
    f += [(k, p[q], x, y, "", False, 1.27) for k, q in (("Footprint", "fp"), ("LCSC", "lcsc"), ("MPN", "mpn"))] + [("Datasheet", "", x, y, "", False, 1.27)]
    _symbol(r, name, x, y, rot, mir, f, p["dnp"], p["sym"] != "PE")
    for s, yy in ((r, y + fy), (v, y + fy + 1.9)):
        w = width(s); a = x + fx - (0 if j == "left" else w if j == "right" else w / 2)
        texts.append((page, a, yy - .75, a + w, yy + .75, s))
    placed[tag] = {n: (x + turn(a, b, rot, mir)[0], y + turn(a, b, rot, mir)[1], *turn(dx, dy, rot, mir)) for n, (a, b, dx, dy) in pins[name].items()}
    placed[tag]["page"] = page
    for num, net in p["nets"].items():
        if net is None:
            a, b = placed[tag][num][:2]; ncs.append((page, a, b))
            out.append(f'\t(no_connect (at {at(a, b)}) (uuid "{u("nc", r, num)}"))')


def pin(s):
    tag, num = s.rsplit(".", 1)
    return placed[tag][num][:2]


def wire(*pts):
    """Orthogonal wire through points, each (x, y), "tag.pin", or a corner rule "h" / "v": go that way first."""
    q, rule = [], None
    for a in pts:
        if a in ("h", "v"): rule = a; continue
        a = pin(a) if isinstance(a, str) else a
        if rule: q.append((a[0], q[-1][1]) if rule == "h" else (q[-1][0], a[1])); rule = None
        q.append(a)
    for a, b in zip(q, q[1:]):
        if a == b: continue
        assert a[0] == b[0] or a[1] == b[1], ("slanted wire", page, pts, a, b)
        segs.append((page, a, b))


def label(net, a, d="r", why=""):
    """A name where a wire leaves the page (or is worth naming). The pages it continues on are added at the end."""
    x, y = pin(a) if isinstance(a, str) else a
    labels.append((page, x, y, net, d, why))


def out_pin(a, net, n=3, why=""):
    tag, num = a.rsplit(".", 1); x, y, dx, dy = placed[tag][num]
    wire((x, y), (x + dx * n, y + dy * n)); label(net, (x + dx * n, y + dy * n), {(1, 0): "r", (-1, 0): "l"}[(dx, dy)], why)


def gnd(a, n=0):
    x, y = pin(a) if isinstance(a, str) else a
    if n: wire((x, y), (x, y + n)); y += n
    _pw[0] += 1; r = f"#PWR{_pw[0]:03d}"
    _symbol(r, "GND", x, y, 0, False, [("Reference", r, x, y, "", False, 1.27), ("Value", "GND", x, y, "", False, 1.27)], bom=False)
    ports.append((page, x, y, "GND"))


def rail(a, net, n=2):
    """Supply rail: a bar with its name on top."""
    x, y = pin(a) if isinstance(a, str) else a
    w = max(3, width(net)); h = round(w / 2 + .3); t = y - n
    wire((x, y), (x, t), (x - h, t)); graphic((x, t), (x + h, t), color=(0, 132, 0), w=.15)
    out.append(f'\t(label "{net}" (at {at(x - h, t)} 0) (effects {font()} (justify left bottom)) (uuid "{fresh("l")}"))')
    ports.append((page, x - h, t, net)); texts.append((page, x - h, t - 1.6, x - h + width(net), t - .3, net))


def flag(a, net):
    x, y = pin(a) if isinstance(a, str) else a
    _pw[1] += 1; r = f"#FLG{_pw[1]:02d}"
    _symbol(r, "PWR_FLAG", x, y, 0, False, [("Reference", r, x, y, "", False, 1.27), ("Value", "PWR_FLAG", x, y, "", False, 1.27)], bom=False)
    ports.append((page, x, y, net))


# ---------------------------------------------------------------- finish: junctions, checks, page references
def finish():
    where = defaultdict(set)
    for pg, x, y, net, d, why in labels: where[net].add(pg)
    for pg, x, y, net, d, why in labels:
        j, a = ("left", 0) if d == "r" else ("right", 180)
        out.append(f'\t(label "{net}" (at {mm(P0(pg)[0] + x)} {mm(P0(pg)[1] + y)} {a}) (effects {font()} (justify {j} bottom)) (uuid "{fresh("l")}"))')
        w = width(net); s = 1 if d == "r" else -1
        texts.append((pg, min(x + s * .1, x + s * w), y - 1.6, max(x + s * .1, x + s * w), y - .3, net))
        rest = sorted(where[net] - {pg}); t = (why + "  " if why else "") + (("pages " if len(rest) > 1 else "page ") + ", ".join(map(str, rest)) if rest and not why.endswith("|") else "")
        t = t.replace("|", "").strip()
        if t:
            globals().update(page=pg, ox=P0(pg)[0], oy=P0(pg)[1])
            tw = width(t, 1.1); note(x + 1.2 + w if d == "r" else x - w - 1.2 - tw, y - .9, t, 1.1, False, GREY)
    problems = []
    # split wires where another wire, pin or label touches them, drop duplicates
    pts = defaultdict(set)
    for pg, a, b in segs: pts[pg] |= {a, b}
    for tag, d in placed.items():
        for n, v in d.items():
            if n != "page": pts[d["page"]].add(v[:2])
    for pg, x, y, *_ in labels + ports: pts[pg].add((x, y))
    bits = set()
    for pg, a, b in segs:
        if a[0] == b[0]: on = sorted((p for p in pts[pg] if p[0] == a[0] and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])), key=lambda p: p[1])
        else: on = sorted(p for p in pts[pg] if p[1] == a[1] and min(a[0], b[0]) <= p[0] <= max(a[0], b[0]))
        bits |= {(pg, c, d) for c, d in zip(on, on[1:])}
    up = {}
    def find(a):
        while up.setdefault(a, a) != a: a = up[a]
        return a
    ends = defaultdict(int)
    for pg, a, b in bits: up[find((pg, *a))] = find((pg, *b)); ends[(pg, *a)] += 1; ends[(pg, *b)] += 1
    at_pin = defaultdict(int)
    names, members = defaultdict(set), defaultdict(set)
    for tag, d in placed.items():
        for n, v in d.items():
            if n == "page": continue
            k = (d["page"], *v[:2]); at_pin[k] += 1
            net = BY[tag]["nets"].get(n)
            if net is None:
                if ends[k]: problems.append(f"wire on unused pin {tag}.{n}")
                continue
            if not ends[k] and at_pin[k] < 2 and not any((q[0], q[1], q[2]) == k for q in labels + ports): problems.append(f"nothing on {tag}.{n} {net}")
            members[find(k)].add((net, tag, n)); names.setdefault(find(k), set())
    for pg, x, y, net, *_ in labels + ports: names[find((pg, x, y))].add(net); members.setdefault(find((pg, x, y)), set())
    total = defaultdict(set); groups = defaultdict(int)
    for q in parts:
        for n, net in q["nets"].items(): total[net].add((net, q["tag"], n))
    color = {}
    for g, m in members.items():
        nets = {i[0] for i in m} | names[g]
        if len(nets) != 1: problems.append(f"joined {nets} at page {g}"); continue
        net = nets.pop(); color[g] = net
        if not names[g] and m != total[net]: problems.append(f"{net} on page {g[0]} has no name but is only part of the net: missing {total[net] - m}")
    named = defaultdict(int)
    for g, net in color.items():
        if names[g]: named[net] += 1
    for net in {n for n in color.values()}:
        if net != "GND" and not named[net]: labels_missing.append(net)
    for (pg, *k), n in ends.items():
        if not n: continue
        n += at_pin[(pg, *k)]
        if n == 1 and not any((q[0], q[1], q[2]) == (pg, *k) for q in labels + ports): problems.append(f"loose wire end page {pg} {k}")
        if n >= 3: out.append(f'\t(junction (at {mm(P0(pg)[0] + k[0])} {mm(P0(pg)[1] + k[1])}) (diameter 0) (color 0 0 0 0) (uuid "{fresh("j")}"))')
        if n > 3: problems.append(f"four-way joint page {pg} {k}")
    for pg, a, b in sorted(bits):
        hot = color.get(find((pg, *a)), "").startswith("M_")
        st = '(stroke (width 0.35) (type default) (color 200 0 0 1))' if hot else "(stroke (width 0) (type default))"
        (x, y) = P0(pg)
        out.append(f'\t(wire (pts (xy {mm(x + a[0])} {mm(y + a[1])}) (xy {mm(x + b[0])} {mm(y + b[1])})) {st} (uuid "{fresh("w")}"))')
    for q in parts:
        if q["tag"] not in placed: problems.append(f"not drawn: {q['tag']}")
    # nothing may be drawn on top of something else
    hit = lambda a, b, m=.05: a[0] == b[0] and a[1] < b[3] - m and b[1] < a[3] - m and a[2] < b[4] - m and b[2] < a[4] - m
    for i, a in enumerate(texts):
        for b in texts[i + 1:]:
            if hit(a, b): problems.append(f"text on text, page {a[0]}: {a[5]!r} / {b[5]!r} at {a[1]:.0f},{a[2]:.0f}")
        for b in solids:
            if hit(a, b): problems.append(f"text on symbol, page {a[0]}: {a[5]!r} / {b[5]} at {a[1]:.0f},{a[2]:.0f}")
        for pg, c, d in bits:
            if hit(a, (pg, min(c[0], d[0]) - .06, min(c[1], d[1]) - .06, max(c[0], d[0]) + .06, max(c[1], d[1]) + .06)): problems.append(f"wire through text, page {pg}: {a[5]!r} {c}{d}")
        if a[1] < 1 or a[3] > PW - 1 or a[4] > PH - 1: problems.append(f"text off page {a[0]}: {a[5]!r}")
    for b in solids:
        for pg, c, d in bits:
            if hit(b, (pg, min(c[0], d[0]) - .02, min(c[1], d[1]) - .02, max(c[0], d[0]) + .02, max(c[1], d[1]) + .02), .1): problems.append(f"wire through {b[5]}, page {pg}: {c}{d}")
    for i, a in enumerate(solids):
        for b in solids[i + 1:]:
            if hit(a, b): problems.append(f"{a[5]} on {b[5]}, page {a[0]}")
    lst = sorted(bits)
    cross = 0
    for i, (pg, a, b) in enumerate(lst):
        for pg2, c, d in lst[i + 1:]:
            if pg2 != pg: break
            for (p, q), (r, s) in (((a, b), (c, d)), ((c, d), (a, b))):
                if p[1] == q[1] and r[0] == s[0] and p[0] < r[0] < q[0] and r[1] < p[1] < s[1]: cross += 1; print(f"  crossing on page {pg} at {r[0]},{p[1]}")
    return problems + [f"net {n} has no visible name" for n in labels_missing], cross


labels_missing = []
def P0(n): return MARGIN + (n - 1) % COLS * (PW + GAP), MARGIN + (n - 1) // COLS * (PH + GAP)
