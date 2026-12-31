"""Stage 1 (run with KiCad's python): build footprint library, place parts, dump geometry for the router."""
import pcbnew as pn, json, sys, os, re, shutil
sys.path.insert(0, os.path.dirname(__file__))
from parts import parts
import layout as L
KDIR, VENDOR, WORK = sys.argv[1:4]
mm = pn.FromMM; V = lambda x, y: pn.VECTOR2I(mm(x), mm(y)); STDL = "/usr/share/kicad/footprints/"
lib = f"{KDIR}/sff.pretty"; shutil.rmtree(lib, ignore_errors=True); os.makedirs(lib)
for new, old in {"KF350-3.5-2P": "CONN-TH_P3.50_KF350-3.5-2P", "ESP32-C6-WROOM-1": "WIRELM-SMD_ESP32-C6-WROOM-1",
                 "IND_7.3x6.6": "IND-SMD_L7.3-W6.6_MHCI06030", "BUZZER_9.6x9.6": "BUZ-SMD_L9.6-W9.6-LS10.0-R"}.items():
    t = open(f"{VENDOR}/{old}.kicad_mod").read().replace(f'(footprint "{old}"', f'(footprint "{new}"', 1)
    t = re.sub(r'\t\(fp_text user "[%$][^"]*".*?\n\t\)\n', "", t, flags=re.S)
    if new.startswith("ESP"): t = re.sub(r'\(pad "(\d+)"', lambda m: f'(pad "{min(int(m[1]), 29)}"', t).replace('(pad ""', '(pad "29"')
    if new.startswith("ESP"): t = re.sub(r'(thru_hole circle\s*\(at [^)]*\)\s*)\(size [^)]*\)', r'\1(size 0.6 0.6)', t)
    if new[:2] in ("KF", "ES"):                   # abutting terminals and the module: outline on the fab layer only
        t = re.sub(r'(\(fp_(?:line|circle|poly|arc)(?:(?!\n\t\)).)*?)"F\.SilkS"', r'\1"F.Fab"', t, flags=re.S)
    if new.startswith("KF"):
        t = re.sub(r'(\(pad .*?)\(size [^)]*\)(\s*)\(drill [^)]*\)', r'\1(size 2.2 2.2)\2(drill 1.2)', t, flags=re.S)
    open(f"{lib}/{new}.kicad_mod", "w").write(t)

b = pn.NewBoard(f"{WORK}/controller.kicad_pcb") if hasattr(pn, "NewBoard") else pn.BOARD()
b.SetCopperLayerCount(4)
nets = {}
for p in parts:
    for n in p["nets"].values():
        if n and n not in nets: nets[n] = pn.NETINFO_ITEM(b, n); b.Add(nets[n])
sch = open(f"{KDIR}/controller.kicad_sch").read()
uu = {}
for m in re.finditer(r'\(dnp \w+\) \(uuid "([^"]+)"\)\n\t\t\(property "Reference" "([^"]+)"', sch): uu[m[2]] = m[1]
geo = dict(pads=[], holes=[])
for p in parts:
    l, n = p["fp"].split(":")
    fp = pn.FootprintLoad(lib if l == "sff" else STDL + l + ".pretty", n)
    fp.SetFPID(pn.LIB_ID(l, n)); fp.SetReference(p["ref"]); fp.SetValue(p["value"])
    b.Add(fp)
    x, y, r = L.at[p["tag"]] if p["tag"] in L.at else (None,) * 3
    assert x is not None, (p["ref"], p["tag"], p["value"])
    fp.SetOrientationDegrees(r); fp.SetPosition(V(0, 0))
    bb = [q.GetPosition() for q in fp.Pads()]
    # place by the middle of the pads for parts whose origin is pin 1
    if l in ("Connector_PinSocket_2.54mm", "Button_Switch_THT", "Rotary_Encoder"):
        if l == "Rotary_Encoder": ox, oy = 7.5, 2.5
        elif l == "Button_Switch_THT": ox, oy = 3.25, 2.25
        else: ox = sum(q.x for q in bb) / len(bb) / 1e6; oy = sum(q.y for q in bb) / len(bb) / 1e6
        fp.SetPosition(V(x - ox, y - oy))
    else: fp.SetPosition(V(x, y))
    fp.SetPath(pn.KIID_PATH("/" + uu[p["ref"]]))
    fp.SetField("LCSC", p["lcsc"]); fp.SetField("MPN", p["mpn"])
    for f in fp.GetFields():
        if f.GetName() not in ("Reference",): f.SetVisible(False)
    if p["dnp"]: fp.SetDNP(True)
    if p["sym"] in ("SolderJumper",): fp.SetExcludedFromBOM(True); fp.SetExcludedFromPosFiles(True)
    for q in fp.Pads():
        num = q.GetNumber()
        if num == "": continue
        net = p["nets"].get(num, "missing")
        assert net != "missing", (p["ref"], num, sorted(p["nets"]))
        if net: q.SetNet(nets[net])
        if num in ("29",) and p["tag"] == "U_MCU": q.SetLocalZoneConnection(pn.ZONE_CONNECTION_FULL)
for i, (x, y) in enumerate(L.HOLES + L.LCD_HOLES, 1):
    fp = pn.FootprintLoad(STDL + "MountingHole.pretty", "MountingHole_3.2mm_M3"); fp.SetReference(f"H{i}"); fp.SetValue("M3")
    fp.SetFPID(pn.LIB_ID("MountingHole", "MountingHole_3.2mm_M3")); b.Add(fp); fp.SetPosition(V(x, y))
    fp.Reference().SetVisible(False); fp.Value().SetVisible(False); fp.SetBoardOnly(True); fp.SetExcludedFromBOM(True); fp.SetExcludedFromPosFiles(True)
s = pn.PCB_SHAPE(b, pn.SHAPE_T_RECT); s.SetStart(V(0, 0)); s.SetEnd(V(L.W, L.H)); s.SetLayer(pn.Edge_Cuts); s.SetWidth(mm(.1)); b.Add(s)

for fp in b.GetFootprints():
    for q in fp.Pads():
        ps = pn.SHAPE_POLY_SET(); q.TransformShapeToPolygon(ps, pn.F_Cu if q.IsOnLayer(pn.F_Cu) else pn.B_Cu, 0, mm(.01), pn.ERROR_OUTSIDE)
        o = ps.Outline(0) if ps.OutlineCount() else None
        d = q.GetDrillSize()
        geo["pads"].append(dict(ref=fp.GetReference(), num=q.GetNumber(), net=q.GetNetname(), x=q.GetPosition().x / 1e6, y=q.GetPosition().y / 1e6,
            layers=[k for k, l in (("F", pn.F_Cu), ("B", pn.B_Cu)) if q.IsOnLayer(l)], drill=max(d.x, d.y) / 1e6,
            poly=[(o.CPoint(i).x / 1e6, o.CPoint(i).y / 1e6) for i in range(o.PointCount())] if o else []))
json.dump(geo, open(f"{WORK}/geo.json", "w"))
b.Save(f"{WORK}/placed.kicad_pcb")
print("placed", len(b.GetFootprints()))
