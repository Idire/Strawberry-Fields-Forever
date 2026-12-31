"""Write the JLCPCB bill of materials and placement file.

JLCPCB measures rotation and centre against its own footprint for each part. This fits our placed pads to that
footprint, so the angle is computed rather than guessed, and a wrong footprint shows up as a large residual.
usage: python export_jlc.py <work dir with geo.json and ee2/> <output dir>
"""
import csv, glob, json, math, os, re, sys
from collections import OrderedDict
import numpy as np
from parts import parts
WORK, OUT = sys.argv[1:3]
geo = {}
for q in json.load(open(f"{WORK}/geo.json"))["pads"]: geo.setdefault(q["ref"], {}).setdefault(q["num"], []).append((q["x"], q["y"]))
SWAP = {"LED": {"1": "2", "2": "1"}, "Jack35": {"S": "1", "R2": "2", "R1": "3", "T": "4"}}
worst, cpl, bom = [], [], OrderedDict()
for p in parts:
    if not p["lcsc"] or p["dnp"]: continue
    t = open(glob.glob(f"{WORK}/ee2/{p['lcsc']}/l.pretty/*")[0]).read(); v = {}
    for n, x, y in re.findall(r'\(pad\s+"?([^"\s]*)"?\s+\w+\s+\w+\s+\(at (\S+) (\S+)[^)]*\)', t): v.setdefault(n, []).append((float(x), float(y.rstrip(")"))))
    m = SWAP.get(p["sym"], {}); A, B = [], []
    for n, pts in geo[p["ref"]].items():
        k = m.get(n, n)
        if p["sym"] == "AMS1117" and n == "2": continue               # pin 2 and tab share a number here
        if len(pts) == 1 and len(v.get(k, [])) == 1: A.append(v[k][0]); B.append(pts[0])
    A, B = np.array(A), np.array(B); assert len(A) >= 2, p["ref"]
    a0, b0 = A.mean(0), B.mean(0); a, b = A - a0, B - b0
    th = math.atan2((a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum(), (a * b).sum())
    rot = round(math.degrees(th) / 90) * 90; c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    M = np.array([[c, -s], [s, c]]); mid = b0 - M @ a0
    res = np.abs((M @ a.T).T - b).max(); worst.append((round(float(res), 2), p["ref"], p["value"]))
    cpl.append((p["ref"], f"{mid[0]:.3f}mm", f"{-mid[1]:.3f}mm", "Top", int(-rot % 360)))   # y down on the board, y up for JLCPCB
    bom.setdefault(p["lcsc"], [p, []])[1].append(p["ref"])
# Two sets: everything soldered by JLCPCB, or the easy through-hole parts left for hand soldering.
HAND = {"TBM", "E4", "SKT", "FH", "NTC", "MOV", "IRR"}; HAND = {__import__("parts").FP[k] for k in HAND}
def by_hand(p): return p["fp"] in HAND or p["fp"].split(":")[0] in ("Connector_JST", "Buzzer_Beeper", "Capacitor_THT")
REF = {p["ref"]: p for p in parts}
for name, keep in (("all-soldered", lambda p: True), ("hand-solder", lambda p: not by_hand(p))):
    os.makedirs(f"{OUT}/{name}", exist_ok=True)
    with open(f"{OUT}/{name}/bom.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["Comment", "Designator", "Footprint", "JLCPCB Part #", "MPN"])
        for c, (p, r) in bom.items():
            if keep(p): w.writerow([p["value"], ",".join(r), p["fp"].split(":")[1], c, p["mpn"]])
    with open(f"{OUT}/{name}/placement.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"]); w.writerows(q for q in cpl if keep(REF[q[0]]))
    print(name, sum(keep(REF[q[0]]) for q in cpl), "parts,", sum(keep(p) for p, _ in bom.values()), "part numbers")
print(len(cpl), "placements,", len(bom), "part numbers"); print("largest pad differences (mm):", sorted(worst, reverse=True)[:14])
