# Strawberry NFT • Revision 5

A two-level, recirculating strawberry planter for one shelf of an 84 × 39 cm IKEA BROR. The tank and pump sit on the shelf below. Five plants and one optional starter share a covered supply and a reverse-flow root channel. **Digital prototype only.** No printing, water tests or growing trials have been performed.

![Assembled planter, with the shallow starter pair at front left](v5/view.png)

## Start here

- Read [the engineering handoff](HANDOFF.md) for flow, dimensions, assembly, design history and unresolved questions.
- Open [the annotated plan](v5/Layout-v5.pdf) or [top view](v5/plan.png) for planting positions.
- Edit [the SolidCraft model](v5/Strawberry-v5.sc) or rebuild from [the generator](src/design.py). The [STEP assembly](v5/Strawberry-v5.step) is for interchange.
- Slice the four plates **or** the 23 individual STLs in [Print](v5/Print). Units are mm. The assembled export.3mf is the packing input. It has no foam inserts and is unsuitable as a single print.
- See [the BROR enclosure](enclosure/README.md) for the box, tank, lamps and panel files. Its sizes are estimates until measured, so do not cut panels yet.
- See [the grow controller](controller/README.md) for the 12 V control board, its JLCPCB order files and starter firmware. It has not been built yet.
- For agent work read [AGENTS.md](AGENTS.md). [v4](v4) is the unchanged baseline. Its generator is `src/` at commit `62de7bf`. Do not mix v4 and v5 printed parts, except the three shades, which are identical.

## Reproduce the release

Tested with Python 3.12 and SolidCraft 0.65.0. Use a fresh build directory. The first headless launch may need network access to obtain the matching SolidCraft CLI. The archive excludes installed software and caches.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python src/check.py v5
python src/flow.py v5
python src/walls.py v5/export.3mf
mkdir build
cd build
python ../src/design.py && python ../src/pack.py && python ../src/finish.py
python ../src/check.py . && python ../src/flow.py . && python ../src/walls.py export.3mf
```

The three generators write to the current directory. They create the native model, STEP, assembly mesh, two renders, oriented STLs, four plates, layout PDF and a print ZIP. The ZIP is generated on demand to avoid storing duplicates. File metadata can vary between builds. Compare geometry and inspection results. `flow.py` measures slopes, outlet heights, lap gaps and overflow levels on the mesh, and estimates the flow split. `walls.py` lists walls too thin for a 0.6 nozzle. The first two use Python assertions, so run them without optimization.

To review prints without the CAD runtime, install the packages from requirements.txt except solidcraft and run only the three checkers on v5.
