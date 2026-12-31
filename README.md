# Strawberry NFT • Revision 4

A two-level, recirculating strawberry planter for an 840 × 390 × 800 mm cabinet. Five plants and one optional starter share a covered supply and a reverse-flow root channel. **Digital prototype only.** No printing, water tests or growing trials have been performed.

![Assembled planter, with the shallow starter pair at front left](v4/view.png)

## Start here

- Read [the engineering handoff](HANDOFF.md) for flow, dimensions, assembly, design history and unresolved questions.
- Open [the annotated plan](v4/Layout-v4.pdf) or [top view](v4/plan.png) for planting positions.
- Edit [the SolidCraft model](v4/Strawberry-v4.sc) or rebuild from [the generator](src/design.py). The [STEP assembly](v4/Strawberry-v4.step) is for interchange.
- Slice the four plates **or** the 19 individual STLs in [Print](v4/Print). Units are mm. The assembled export.3mf is the packing input. It has no foam inserts and is unsuitable as a single print.
- For agent work read [AGENTS.md](AGENTS.md). Tag `v4` preserves the recovered baseline. No earlier CAD history is included.

## Reproduce the release

Tested with Python 3.12 and SolidCraft 0.65.0. Use a fresh build directory. The first headless launch may need network access to obtain the matching SolidCraft CLI. The archive excludes installed software and caches.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python src/check.py v4
mkdir build
cd build
python ../src/design.py && python ../src/pack.py && python ../src/finish.py
python ../src/check.py .
```

The three generators write to the current directory. They create the native model, STEP, assembly mesh, two renders, oriented STLs, four plates, layout PDF and a print ZIP. The ZIP is generated on demand to avoid storing duplicates. File metadata can vary between builds. Compare geometry and inspection results. The plate checker uses Python assertions, so run without optimization.

To review prints without the CAD runtime, install the packages from requirements.txt except solidcraft and run only the checker on v4.
