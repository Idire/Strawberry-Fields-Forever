"""Stage 3 (KiCad's python): add the routed copper, planes and silkscreen, fill zones, save the board."""
import pcbnew as pn, json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import layout as L
from parts import BY
KDIR, WORK = sys.argv[1:3]
mm = pn.FromMM; V = lambda x, y: pn.VECTOR2I(mm(x), mm(y))
b = pn.LoadBoard(f"{WORK}/placed.kicad_pcb"); R = json.load(open(f"{WORK}/routes.json"))
code = {str(k): v for k, v in b.GetNetsByName().items()}
LAY = {"F": pn.F_Cu, "B": pn.B_Cu}


def track(n, l, w, pts):
    for p, q in zip(pts, pts[1:]):
        t = pn.PCB_TRACK(b); t.SetStart(V(*p)); t.SetEnd(V(*q)); t.SetWidth(mm(w)); t.SetLayer(LAY[l]); t.SetNet(code[n]); b.Add(t)


def via(n, x, y):
    v = pn.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetWidth(mm(.6)); v.SetDrill(mm(.3)); v.SetNet(code[n]); b.Add(v)


WIDEVIA = []
for n, l, w, p in L.TRK: track(n, l, w, p)
for n, l, w, p in R["tracks"]: track(n, l, w, p)
for v in L.VIA + [tuple(v) for v in R["vias"]]: via(*v)


def zone(net, layer, pts, prio, clr=.2, solid=False, name=""):
    z = pn.ZONE(b); z.SetLayer(layer); z.SetNet(code[net]); z.SetAssignedPriority(prio); z.SetLocalClearance(mm(clr)); z.SetMinThickness(mm(.2))
    o = z.Outline(); o.NewOutline()
    for p in pts: o.Append(V(*p))
    z.SetPadConnection(pn.ZONE_CONNECTION_FULL if solid else pn.ZONE_CONNECTION_THT_THERMAL if layer in (pn.In1_Cu, pn.In2_Cu) else pn.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(mm(.25)); z.SetThermalReliefSpokeWidth(mm(.6 if layer == pn.In2_Cu else .4)); z.SetIslandRemovalMode(pn.ISLAND_REMOVAL_MODE_ALWAYS)
    z.SetZoneName(name or net); b.Add(z)


for l in (pn.F_Cu, pn.In1_Cu, pn.B_Cu): zone("GND", l, L.LV, 0)
zone("+3V3", pn.In2_Cu, L.V33, 0)
for i, (n, p) in enumerate(L.IN2): zone(n, pn.In2_Cu, p, 1 + i, .25)
for i, (n, p) in enumerate(L.FPOLY): zone(n, pn.F_Cu, p, 10 + i, .2, True, f"{n} top {i}")
k = pn.ZONE(b); k.SetIsRuleArea(True); k.SetLayerSet(pn.LSET.AllCuMask(4)); o = k.Outline(); o.NewOutline()
for p in L.KEEPOUT: o.Append(V(*p))
k.SetDoNotAllowCopperPour(True); k.SetDoNotAllowTracks(True); k.SetDoNotAllowVias(True); k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False); k.SetZoneName("antenna"); b.Add(k)

for fp in b.GetFootprints():
    fp.Reference().SetVisible(False)
    for g in list(fp.GraphicalItems()):
        if g.GetLayer() == pn.F_SilkS and fp.GetFPIDAsString().split(":")[0] in ("Resistor_SMD", "Capacitor_SMD", "Diode_SMD", "Connector_JST") and fp.GetReference() != "C1":
            if not (fp.GetReference().startswith("D")): g.SetLayer(pn.F_Fab)


def text(s, x, y, h=.9, layer=pn.F_SilkS, rot=0, just=0, w=None):
    t = pn.PCB_TEXT(b); t.SetText(s); t.SetPosition(V(x, y)); t.SetLayer(layer); t.SetTextSize(V(h, h)); t.SetTextThickness(mm(w or h * .15))
    t.SetTextAngleDegrees(rot); t.SetHorizJustify({0: pn.GR_TEXT_H_ALIGN_CENTER, -1: pn.GR_TEXT_H_ALIGN_LEFT, 1: pn.GR_TEXT_H_ALIGN_RIGHT}[just])
    if layer == pn.B_SilkS: t.SetMirrored(True)
    b.Add(t)


def line(pts, layer=pn.F_SilkS, w=.25):
    for p, q in zip(pts, pts[1:]):
        g = pn.PCB_SHAPE(b, pn.SHAPE_T_SEGMENT); g.SetStart(V(*p)); g.SetEnd(V(*q)); g.SetLayer(layer); g.SetWidth(mm(w)); b.Add(g)


MB = [(.5, 40), (117, 40), (117, 76), (L.W - .5, 76)]            # line between the two halves
for l in (pn.F_SilkS, pn.B_SilkS): line(MB, l, .4)
for t, (a, c, s) in {"J_L12": ("LAMP1", "LAMP2", ""), "J_L34": ("LAMP3", "LAMP4", ""), "J_LN": ("N", "N", ""), "J_PU": ("L", "N", "PUMP"),
                     "J_HU": ("L", "N", "HUMIDIFIER"), "J_SP": ("L", "N", "SPARE"), "J_IN": ("L", "N", "MAINS IN")}.items():
    x = L.XT[t]
    text(a, x - 3.75, 12.6, 1.1); text(c, x + 3.75, 12.6, 1.1)
    if s: text(s, x, 14.4, 1.1)
text("LAMPS", 49, 14.4, 1.1)
text("T4A 250V  MAIN FUSE", 124, 23.6, 1.2, w=.2); text("T2A 250V  SUPPLY FUSE", 124, 33.6, 1.1)
text("DANGER: 230 V AC. UNPLUG BEFORE OPENING.", 58, 42, 1.7, w=.3); text("DANGER: 230 V AC. UNPLUG BEFORE OPENING.", 58, 30, 2.2, pn.B_SilkS, w=.35)
for i, n in enumerate(("LAMP1", "LAMP2", "LAMP3", "LAMP4", "PUMP", "HUMID", "SPARE")): text(n, L.XR[i], 57.4, 1)
text("SAFETY-ISOLATED 12 V SIDE", 58, 46, 2, pn.B_SilkS)
PIN = {"J_IR": ("5V", "IR-", "5V", "IR-"), "J_I2C": ("3V3", "G", "SDA", "SCL"), "J_RS1": ("12V", "G", "A", "B"), "J_OW": ("3V3", "DQ", "G", "G"), "J_LVL": ("LVL", "G", "LEAK", "G"),
       "J_CUT": ("OUT", "BACK", "G", "G"), "J_AUX": ("12V", "1-", "12V", "2-"), "J_FAN": ("12V", "LAMP-", "AIR-", "MIX-")}
NAME = {"J_IR": "IR EMITTER", "J_I2C": "I2C", "J_RS1": "RS485", "J_OW": "TEMP 1-WIRE", "J_LVL": "TANK    FLOOR", "J_CUT": "LAMP CUTOUT", "J_AUX": "DOSING", "J_FAN": "FANS"}
for t, ps in PIN.items():
    x = L.at[t][0]
    for k, q in enumerate(ps):
        px = x + 3.5 * (k - (len(ps) - 1) / 2)
        text(q, px, 116.1, .8); text(q, px, 114.6, .9, pn.B_SilkS, 90, 1)
    text(NAME[t], x, 122.2, 1.1); text(NAME[t], x, 122.2, 1.1, pn.B_SilkS)
for t, s, h in (("J_PH", "PH", 1.2), ("J_EC", "EC", 1.2)):
    x = L.at[t][0]; text(s, x, 116.6, 1); text("G 5V S", x, 122.6, .8); text(s, x, 116.2, 1.2, pn.B_SilkS)
text("0V-EARTH", 151, 93.3, 1); text("ON", 84, 108.4, .9); text("IR RX", 107, 95.4, .9)
text("USB THIS END  >", 60, 74.4, 1.1); text("ESP32-S3-DevKitC-1", 49, 77, 1.4); text("ANTENNA", 24.5, 74.5, 1)
text("lower row: use the one that fits", 44, 88.2, 1)
text("SCREEN (MSP2807): first 14 holes only", 38, 98.9, 1.1); text("VCC", 18, 93.6, .8); text("IRQ", 51, 93.6, .8); line([(52.3, 94.4), (52.3, 97.6)]); text("not used", 62, 98.9, .9)
text("Strawberry grow controller  rev 3", 50, 102.3, 1.5); text("JLCJLCJLCJLC", 30, 105.5, 1)
text("Strawberry grow controller  rev 3", 60, 72, 2.2, pn.B_SilkS)
text("LAMP CUTOUT: normally closed thermostat between OUT and BACK, or a wire link.", 60, 92, 1.3, pn.B_SilkS)
text("12 V outputs: load between 12V and the named pin. 1.6 A in total for the whole unit.", 60, 95, 1.3, pn.B_SilkS)

# name nets exactly as the schematic does
import re
NL = open(f"{WORK}/net.net").read(); want = {}
for m in re.finditer(r'\(net\s+\(code "[^"]*"\)\s+\(name "([^"]*)"\)(.*?)(?=\(net\s+\(code|\Z)', NL, re.S):
    for r, p in re.findall(r'\(ref "([^"]*)"\)\s+\(pin "([^"]*)"\)', m[2]): want[r, p] = m[1]
ren = {}
for fp in b.GetFootprints():
    for q in fp.Pads():
        w = want.get((fp.GetReference(), q.GetNumber()))
        if not w: continue
        if q.GetNetname(): assert ren.setdefault(q.GetNetname(), w) == w, (fp.GetReference(), q.GetNumber(), w)
        else:
            if w not in code: code[w] = pn.NETINFO_ITEM(b, w); b.Add(code[w])
            q.SetNet(code[w])
for o, w in ren.items(): code[o].SetNetname(w)
b.BuildListOfNets(); b.BuildConnectivity()
pn.ZONE_FILLER(b).Fill(b.Zones())
b.Save(f"{KDIR}/controller.kicad_pcb")

# drop links to 3D models that only existed on the build machine
import re
from pathlib import Path
for f in [Path(KDIR) / "controller.kicad_pcb", *Path(KDIR).glob("sff.pretty/*.kicad_mod")]:
    f.write_text(re.sub(r'\n[ \t]*\(model "/(?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)', "", f.read_text()))
