"""Write controller.kicad_sch and the sff symbol library from parts.py.

usage: python make_schematic.py <kicad symbols dir> <output dir>
"""
import re, sys, uuid, os
from parts import parts

SYMS, OUT = sys.argv[1], sys.argv[2]
NS = uuid.UUID("5f0c9b0a-2f3c-4e58-9d5c-6b1f7a1c0001")
ROOT = str(uuid.uuid5(NS, "root"))
u = lambda *a: str(uuid.uuid5(NS, "/".join(map(str, a))))

# ---------- symbols taken from the KiCad library, renamed into ours
STD = {"R": ("Device", "R"), "C": ("Device", "C"), "C_Polarized": ("Device", "C_Polarized"), "L": ("Device", "L"),
       "D_Schottky": ("Device", "D_Schottky"), "LED": ("Device", "LED"), "Polyfuse": ("Device", "Polyfuse"),
       "Fuse": ("Device", "Fuse"), "NMOS": ("Transistor_FET", "Q_NMOS_GSD"), "Varistor": ("Device", "Varistor"), "NTC": ("Device", "Thermistor_NTC"),
              "GND": ("power", "GND"), "PWR_FLAG": ("power", "PWR_FLAG")}
# ---------- box symbols: name -> (left pins, right pins), pin = (number, name, type)
P, I, O, B, W, WO, N = "passive", "input", "output", "bidirectional", "power_in", "power_out", "no_connect"
BOX = {
    "Conn_2P": ([], [("1", "1", P), ("2", "2", P)]),
    "TPS54331": ([("2", "VIN", W), ("3", "EN", I), ("4", "SS", P), ("7", "GND", W)],
                 [("1", "BOOT", P), ("8", "PH", O), ("5", "VSENSE", I), ("6", "COMP", P)]),
    "AMS1117": ([("3", "VI", W), ("1", "GND", W)], [("2", "VO", WO)]),
    "Conn_3P": ([], [(str(n), str(n), P) for n in (1, 2, 3)]), "Conn_4P": ([], [(str(n), str(n), P) for n in (1, 2, 3, 4)]),
    "Module_M3": ([], [(str(i + 1), n, P) for i, n in enumerate("GND TX RX IO1 IO2 IO42 IO41 IO40 IO39 IO38 IO37 IO36 IO35 IO0 IO45 IO48 IO47 IO21 IO20 IO19 GND GND".split())]),
    "Module_M1": ([], [(str(i + 1), n, P) for i, n in enumerate("3V3 3V3 RST IO4 IO5 IO6 IO7 IO15 IO16 IO17 IO18 IO8 IO3 IO46 IO9 IO10 IO11 IO12 IO13 IO14 5V GND".split())]),
    "RelayNO": ([("1", "COIL", P), ("4", "COIL", P)], [("2", "COM", P), ("3", "NO", P)]),
    "HLK20M12": ([("2", "AC", P), ("1", "AC", P)], [("4", "+12V", WO), ("3", "0V", WO)]),
    "PE": ([], [("1", "PE", P)]),
    "IRRX": ([("4", "VCC", W), ("1", "GND", W), ("2", "GND", W)], [("3", "OUT", O)]),
    "Jack35": ([], [("T", "TIP", P), ("R1", "RING1", P), ("R2", "RING2", P), ("S", "SLEEVE", P)]),
    "XL9555": ([("24", "VCC", W), ("22", "SCL", I), ("23", "SDA", B), ("1", "INT", O), ("21", "A0", I), ("2", "A1", I), ("3", "A2", I),
                ("12", "GND", W)],
               [(str(4 + i), f"P0{i}", B) for i in range(8)] + [(str(13 + i), f"P1{i}", B) for i in range(8)]),
    "SP3485": ([("1", "RO", O), ("2", "~{RE}", I), ("3", "DE", I), ("4", "DI", I)],
               [("8", "VCC", W), ("6", "A", B), ("7", "B", B), ("5", "GND", W)]),
    "USBLC6": ([("1", "IO1", P), ("3", "IO2", P), ("2", "GND", P)], [("6", "IO1", P), ("4", "IO2", P), ("5", "VBUS", P)]),
    "Qwiic": ([], [("1", "GND", P), ("2", "3V3", P), ("3", "SDA", P), ("4", "SCL", P), ("MP", "MP", P)]),
    "TFT": ([], [(str(i + 1), n, P) for i, n in enumerate("VCC GND CS RESET DC MOSI SCK LED MISO T_CLK T_CS T_DIN T_DO T_IRQ".split())]),
    "Buzzer": ([], [("1", "+", P), ("2", "-", P)]),
}
FONT = "(effects (font (size 1.27 1.27))%s)"
defs, pins = {}, {}          # name -> library text; name -> {num: (x, y, outward dx, dy)} in library axes, y up


def props(r):
    s = ""
    for k, v in (("Reference", r), ("Value", ""), ("Footprint", ""), ("Datasheet", ""), ("Description", "")):
        s += f'\t\t(property "{k}" "{v}" (at 0 0 0) {FONT % (" (hide yes)" if k not in ("Reference", "Value") else "")})\n'
    return s


for n, (lib, name) in STD.items():
    t = open(f"{SYMS}/{lib}.kicad_sym").read()
    s = re.search(r'\t\(symbol "%s"\n.*?\n\t\)' % re.escape(name), t, re.S).group(0)
    s = s.replace(f'(symbol "{name}"', f'(symbol "{n}"').replace(f'(symbol "{name}_', f'(symbol "{n}_')
    defs[n] = s
    pins[n] = {}
    for x, y, a, num in re.findall(r'\(pin \S+ \S+\s+\(at (\S+) (\S+) (\S+)\).*?\(number "([^"]*)"', s, re.S):
        d = {0: (-1, 0), 180: (1, 0), 90: (0, -1), 270: (0, 1)}[int(float(a))]
        pins[n][num] = (float(x), float(y), *d)

for n, (left, right) in BOX.items():
    rows = max(len(left), len(right))
    w = 10.16 if n in ("TPS54331", "XL9555", "TFT", "SP3485", "USBLC6", "AMS1117", "Qwiic", "Jack35", "HLK20M12", "Module_M1", "Module_M3", "IRRX", "RelayNO") else 5.08
    top = 2.54 * (rows - 1) / 2
    top = round(top / 1.27) * 1.27
    s = f'\t(symbol "{n}"\n\t\t(pin_names (offset 0.5))\n\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n' + props("U")
    s += (f'\t\t(symbol "{n}_0_1"\n\t\t\t(rectangle (start {-w} {top + 2.54}) (end {w} {top - 2.54 * rows})\n'
          '\t\t\t\t(stroke (width 0.254) (type default)) (fill (type background)))\n\t\t)\n')
    s += f'\t\t(symbol "{n}_1_1"\n'
    pins[n] = {}
    for side, lst in ((-1, left), (1, right)):
        for i, (num, nm, ty) in enumerate(lst):
            y = round(top - 2.54 * i, 2); x = side * (w + 2.54)
            pins[n][num] = (x, y, side, 0)
            s += (f'\t\t\t(pin {ty} line (at {x} {y} {0 if side < 0 else 180}) (length 2.54)\n'
                  f'\t\t\t\t(name "{nm}" {FONT % ""}) (number "{num}" {FONT % ""}))\n')
    defs[n] = s + '\t\t)\n\t\t(embedded_fonts no)\n\t)'

os.makedirs(OUT, exist_ok=True)
HEAD = '\t(version 20241209)\n\t(generator "sff")\n\t(generator_version "9.0")\n'
open(f"{OUT}/sff.kicad_sym", "w").write("(kicad_symbol_lib\n" + HEAD + "\n".join(defs.values()) + "\n)\n")

# ---------- placement: blocks in columns, small parts in a tight grid, big parts first
g = lambda v: round(round(v / 1.27) * 1.27, 2)
body, used = [], set()


def text(x, y, s, size=2.5, bold=True):
    body.append(f'\t(text "{s}" (exclude_from_sim no) (at {x} {y} 0) (effects (font (size {size} {size}){" (bold yes)" if bold else ""}) '
                f'(justify left)) (uuid "{u("t", x, y)}"))')


def symbol(p, name, x, y, rot, hide_ref=False):
    r = p["ref"]; used.add(name)
    # reference and value sit above the part
    h = max((abs(v[1]) for v in pins[name].values()), default=0) if rot == 0 else 0
    dy = {"D_Schottky": 2.6, "LED": 2.6}.get(name, h + 4.2 if name in BOX else 2.6)
    if name == "NMOS": px, ry, vy = x + 5.5, y - 1.2, y + 1.2
    elif name in ("R", "C", "L", "Fuse", "Polyfuse", "C_Polarized", "D_Schottky", "LED", "Varistor", "NTC"): px, ry, vy = x, y - 2.8, y + 2.9
    else: px, ry, vy = x, y - dy - 2.2, y - dy
    just = " (justify left)" if name == "NMOS" else ""
    s = (f'\t(symbol (lib_id "sff:{name}") (at {x} {y} {rot}) (unit 1) (exclude_from_sim no) (in_bom {"no" if hide_ref or name == "PE" else "yes"}) '
         f'(on_board yes) (dnp {"yes" if p.get("dnp") else "no"}) (uuid "{u("s", r)}")\n')
    for k, v, py, vis in (("Reference", r, ry, not hide_ref), ("Value", p["value"], vy, True), ("Footprint", p.get("fp", ""), y, False),
                          ("Datasheet", "", y, False), ("LCSC", p.get("lcsc", ""), y, False), ("MPN", p.get("mpn", ""), y, False)):
        if name in ("GND", "PWR_FLAG") and k in ("LCSC", "MPN"): continue
        if name == "GND" and k == "Value": vis = False
        # text angle is stored relative to the symbol, so 90 keeps it level on a rotated part
        s += (f'\t\t(property "{k}" "{v}" (at {px} {py} {90 if rot == 90 else 0}) (effects (font (size 1.1 1.1))'
              f'{just}{"" if vis else " (hide yes)"}))\n')
    for num in pins[name]: s += f'\t\t(pin "{num}" (uuid "{u("p", r, num)}"))\n'
    s += f'\t\t(instances (project "controller" (path "/{ROOT}" (reference "{r}") (unit 1)))))'
    body.append(s)


_pw = [0]


def gnd(x, y):
    _pw[0] += 1
    symbol(dict(ref=f"#PWR{_pw[0]:03d}", value="GND"), "GND", x, y, 0, True)


def wire(x1, y1, x2, y2):
    body.append(f'\t(wire (pts (xy {x1} {y1}) (xy {x2} {y2})) (stroke (width 0) (type default)) (uuid "{u("w", x1, y1, x2, y2)}"))')


def place(p, x, y):
    name = p["sym"]; x, y = g(x), g(y)
    rot = 90 if name in ("R", "C", "L", "Fuse", "Polyfuse", "C_Polarized", "Varistor", "NTC") else 0
    symbol(p, name, x, y, rot)
    for num, (px, py, dx, dy) in pins[name].items():
        if rot == 90: sx, sy, ox, oy = x - py, y - px, -dy, -dx
        else: sx, sy, ox, oy = x + px, y - py, dx, -dy
        sx, sy = round(sx, 2), round(sy, 2)
        net = p["nets"].get(num, "??")
        assert net != "??", (p["ref"], num)
        if net is None:
            body.append(f'\t(no_connect (at {sx} {sy}) (uuid "{u("nc", p["ref"], num)}"))'); continue
        ex, ey = round(sx + ox * 2.54, 2), round(sy + oy * 2.54, 2)
        wire(sx, sy, ex, ey)
        if net == "GND" and name not in BOX: gnd(ex, ey)
        else:
            a = {(1, 0): 0, (-1, 0): 180, (0, -1): 90, (0, 1): 270}[(int(ox), int(oy))]
            j = "right" if a in (180, 270) else "left"
            body.append(f'\t(label "{net}" (at {ex} {ey} {a}) (effects (font (size 1.27 1.27)) (justify {j} bottom)) '
                        f'(uuid "{u("l", p["ref"], num)}"))')


blocks = {}
for p in parts: blocks.setdefault(p["block"], []).append(p)
order = sorted(blocks, key=lambda s: int(s.split()[0]))
A1W, A1H = 841, 594
col_of = {1: 0, 3: 0, 2: 1, 4: 2, 5: 2, 8: 2, 6: 3, 7: 3}
X0 = [15, 200, 445, 640]; Wd = [175, 230, 180, 185]
Y = [22, 22, 22, 22]
for b in order:
    c = col_of[int(b.split()[0])]; x0, w, y = X0[c], Wd[c], Y[c]
    text(x0, y, b.split("  ")[0] + ".  " + b.split("  ")[1]); y0 = y - 5
    y += 8
    big = [p for p in blocks[b] if p["sym"] in BOX and p["sym"] not in ("Conn_2P", "Conn_3P", "Conn_4P", "PE", "RelayNO")]
    small = [p for p in blocks[b] if p not in big]
    if b.startswith("2"):
        for k in range(1, 8):                     # one row per relay
            row = [p for p in small if p["tag"] in (f"K{k}", f"RT{k}", f"D_K{k}", f"Q_K{k}", f"RG_K{k}", f"RL_K{k}", f"LD_K{k}")]
            pos = {"K": (25, 0), "RT": (62, 0), "D_K": (95, 0), "Q_K": (125, 0), "RG_K": (155, 0), "RL_K": (182, 0), "LD_K": (212, 0)}
            for p in row: dx, dy = pos[p["tag"][:-1]]; place(p, x0 + dx, y + 8 + (k - 1) * 24 + dy)
        y += 7 * 24 + 4
        for i, p in enumerate(p for p in small if p["tag"].startswith("J_")): place(p, x0 + 25 + (i % 5) * 44, y + 8 + (i // 5) * 18)
        y += 40
    else:
        cx = x0
        rowh = 0
        for p in big:
            n = max(len(BOX[p["sym"]][0]), len(BOX[p["sym"]][1])) if p["sym"] in BOX else 6
            h = n * 2.54 + 20
            if cx + 60 > x0 + w: cx = x0; y += rowh; rowh = 0
            place(p, cx + 30, y + h / 2); cx += 62; rowh = max(rowh, h)
        y += rowh + 4
        ncol = int(w // 44)
        for i, p in enumerate(small): place(p, x0 + 22 + (i % ncol) * 44, y + 4 + (i // ncol) * 16)
        y += (-(-len(small) // ncol)) * 16 + 2
    body.append(f'\t(rectangle (start {x0 - 3} {y0}) (end {x0 + w} {round(y, 2)}) (stroke (width 0.2) (type dash)) (fill (type none)) (uuid "{u("r", b)}"))')
    Y[c] = y + 14
assert max(Y) < A1H - 10, Y

# power flags: rails that arrive through a connector, fuse or inductor
fx = X0[2] + 5; fy = g(Y[2] + 8)
text(fx - 3, fy - 10, "Rail markers for the electrical rule check", 1.8)
for i, n in enumerate(["+5V", "IR_VCC"]):
    x = g(fx + 10 + i * 30)
    symbol(dict(ref=f"#FLG{i + 1:02d}", value="PWR_FLAG"), "PWR_FLAG", x, fy, 0, True)
    wire(x, fy, x, g(fy + 5.08))
    if n == "GND": gnd(x, g(fy + 5.08))
    body.append(f'\t(label "{n}" (at {x} {g(fy + 5.08)} 0) (effects (font (size 1.27 1.27)) (justify left bottom)) (uuid "{u("fl", n)}"))')
notes = ["Every net that starts with M_ is at mains voltage. The board rules keep 8 mm between those and everything else.",
         "The pump gate is pulled up, so the pump runs whenever the unit is on, unless the firmware turns it off.",
         "LAMP CUTOUT must be bridged between pins 1 and 2, by a normally closed thermostat or a wire link, or no lamp relay can close.",
         "0V is bonded to protective earth through H1 (M3 screw), so a fault to the low voltage side trips the residual-current device."]
for i, s in enumerate(notes): text(fx - 3, fy + 18 + 5 * i, s, 1.8, False)

embedded = "\n".join(re.sub(r'^\t\(symbol "%s"' % re.escape(n), f'\t(symbol "sff:{n}"', defs[n]) for n in sorted(used))
sch = ("(kicad_sch\n" + HEAD + f'\t(uuid "{ROOT}")\n\t(paper "A1")\n\t(title_block (title "Strawberry grow controller") (date "2026-12-31") (rev "2") '
       '(comment 1 "Generated by controller/src/make_schematic.py from parts.py"))\n'
       "\t(lib_symbols\n" + embedded + "\n\t)\n" + "\n".join(body) + '\n\t(sheet_instances (path "/" (page "1")))\n\t(embedded_fonts no)\n)\n')
open(f"{OUT}/controller.kicad_sch", "w").write(sch)
open(f"{OUT}/sym-lib-table", "w").write('(sym_lib_table\n  (version 7)\n  (lib (name "sff")(type "KiCad")(uri "${KIPRJMOD}/sff.kicad_sym")(options "")(descr ""))\n)\n')
open(f"{OUT}/fp-lib-table", "w").write('(fp_lib_table\n  (version 7)\n  (lib (name "sff")(type "KiCad")(uri "${KIPRJMOD}/sff.pretty")(options "")(descr ""))\n)\n')
