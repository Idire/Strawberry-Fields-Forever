"""Stage 1 (run with KiCad's python): build footprint library, place parts, dump geometry for the router."""
import pcbnew as pn, json, sys, os, re, shutil
sys.path.insert(0, os.path.dirname(__file__))
from parts import parts
import layout as L
KDIR, VENDOR, WORK = sys.argv[1:4]
mm = pn.FromMM; V = lambda x, y: pn.VECTOR2I(mm(x), mm(y)); STDL = "/usr/share/kicad/footprints/"
lib = f"{KDIR}/sff.pretty"; shutil.rmtree(lib, ignore_errors=True); os.makedirs(lib)
OWN = {"KF128-7.5-2P": "CONN-TH_P7.50_KF128-7.5-2P", "KF2EDGR-3.5-3P": "CONN-TH_3P-P3.50_KF2EDGR-3.5-3P", "KF2EDGR-3.5-4P": "CONN-TH_4P-P3.50_KF2EDGR-3.5-4P",
       "G5NB-1A-E": "RELAY-TH_G5NB-1A-E-DCXX", "HLK-20M12": "PWRM-TH_HLK-20MXX", "BLX-A": "FUSE-TH_BLX-A-B", "MOV_10D561K": "RES-TH_L13.0-W6.0-P7.50-D0.9-S6.00",
       "NTC_10D-9": "RES-TH_L11.0-W5.5-P7.50-D0.8-S4.70", "IRM-H638T": "SENSOR-SMD_IRM-H638T-TR2-TL",
       "IND_7.3x6.6": "IND-SMD_L7.3-W6.6_MHCI06030", "BUZZER_9.6x9.6": "BUZ-SMD_L9.6-W9.6-LS10.0-R"}
for new, old in OWN.items():
    t = open(f"{VENDOR}/{old}.kicad_mod").read().replace(f'(footprint "{old}"', f'(footprint "{new}"', 1)
    t = re.sub(r'\t\(fp_text user "[%$][^"]*".*?\n\t\)\n', "", t, flags=re.S)
    if new.startswith("KF128"): t = t.replace(" -8.44 ", " -8.30 ").replace("(start -8.44", "(start -8.30").replace("(end -8.44", "(end -8.30")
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
    if l in ("Connector_PinSocket_2.54mm", "Connector_PinHeader_2.54mm") or "S3B-PH" in n:
        ox = sum(q.x for q in bb) / len(bb) / 1e6; oy = sum(q.y for q in bb) / len(bb) / 1e6
        fp.SetPosition(V(x - ox, y - oy))
    else: fp.SetPosition(V(x, y))
    fp.SetPath(pn.KIID_PATH("/" + uu[p["ref"]]))
    fp.SetField("LCSC", p["lcsc"]); fp.SetField("MPN", p["mpn"])
    for f in fp.GetFields():
        if f.GetName() not in ("Reference",): f.SetVisible(False)
    if p["dnp"]: fp.SetDNP(True)
    if p["tag"] == "J_M1W":                       # alternative to J_M1, 2.54 mm away
        for g in list(fp.GraphicalItems()):
            if g.GetLayer() == pn.F_CrtYd: fp.Remove(g)
    if p["sym"] == "PE": fp.SetExcludedFromBOM(True); fp.SetExcludedFromPosFiles(True)
    for q in fp.Pads():
        num = q.GetNumber()
        if num == "": continue
        net = p["nets"].get(num, "missing")
        assert net != "missing", (p["ref"], num, sorted(p["nets"]))
        if net: q.SetNet(nets[net])
for i, (x, y) in enumerate(L.HOLES, 2):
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
