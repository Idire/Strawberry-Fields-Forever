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


full = L.box(.4, .4, 99.6, 99.6)
for l in (pn.F_Cu, pn.In1_Cu, pn.B_Cu): zone("GND", l, full, 0)
zone("+3V3", pn.In2_Cu, L.box(.4, .4, 99.6, 61.2), 0)
for i, (n, p) in enumerate(L.IN2): zone(n, pn.In2_Cu, p, 1 + i, .25, n != "+12V" and False)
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


TOP = [("-", "+IR"), ("G", "1W"), ("G", "5V"), ("G", "DI1"), ("G", "DI2"), ("G", "DI3"), ("G", "LEAK"), ("G", "AI1"), ("G", "AI2"), ("G", "12V"), ("B", "A"), ("CUT", "OUT")]
for x, s, (a, c) in zip(L.CX, L.LABEL_OUT, TOP):
    text(f"+{s}-", x, 91.6, .85)
    text(a, x - 1.75, 8.6, .9); text(c, x + 1.6, 8.6, .9)
    text("+12V", x - 1.75, 94.3, .9, pn.B_SilkS, 90, 1); text(s, x + 1.75, 94.3, .9, pn.B_SilkS, 90, 1)
    text({"-": "IR-", "G": "GND"}.get(a, a), x - 1.75, 5.7, .9, pn.B_SilkS, 90, -1); text({"+IR": "IR+"}.get(c, c), x + 1.75, 5.7, .9, pn.B_SilkS, 90, -1)
text("12 V IN", 96, 62.1, .9); text("GND", 96, 63.6, .9); text("+12V", 95.2, 72.4, .9)
text("LIGHTS", 36, 64.7, 1); text("BACK", 74, 64.7, 1)
text("I2C", 96.5, 81.8, .9); text("USB", 3.6, 60, 1); text("ON", 5, 64.3, .9)
text("DISPLAY: MSP2806 / MSP2807", 45, 21.5, 1.2)
text("12 V DC ONLY - NO MAINS ON THIS BOARD", 48, 24.2, 1.2)
text("Strawberry grow controller  rev 1", 47, 27, 1.2)
text("JLCJLCJLCJLC", 47, 30, 1)
text("Strawberry grow controller  rev 1", 50, 30, 2, pn.B_SilkS); text("12 V DC only. No mains on this board.", 50, 34, 1.6, pn.B_SilkS)
text("Outputs: 2 A each, 5 A total. Load goes between +12V and the named pin.", 50, 37.5, 1.1, pn.B_SilkS)
text("CUTOUT: normally closed thermostat, or a wire link.", 50, 40, 1.1, pn.B_SilkS)
for (x, y), s in (((3.4, 79), "12V"), ((3.4, 81.54), "3V3"), ((3.4, 84.08), "SDA"), ((3.4, 86.62), "X0")): text(s, x, y - 1.25, .6, pn.B_SilkS)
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
