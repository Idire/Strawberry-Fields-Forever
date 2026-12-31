"""Check released plate contents against the source mesh and individual STLs."""
from pathlib import Path
import sys
import numpy as np
import trimesh

root = Path(sys.argv[1] if len(sys.argv)>1 else 'v4')
parts = root / 'Print'
source = trimesh.load(root/'export.3mf', force='scene').geometry
count = 23 if 'Drain guard' in source else 19  # v5 onward, or v4
assert len(source) == count
assert len(list(parts.glob('*.stl'))) == count
seen = []
for i in range(1,5):
    scene = trimesh.load(parts/f'Plate-{i}.3mf', force='scene')
    boxes = []
    for node in scene.graph.nodes_geometry:
        transform, name = scene.graph[node]
        mesh = scene.geometry[name].copy().apply_transform(transform)
        stl = trimesh.load(parts/(name.replace(' ','-')+'.stl'))
        for m in (mesh, stl, source[name]):
            assert m.is_volume, name
            assert np.isclose(m.volume, mesh.volume, rtol=1e-4), name
        assert np.allclose(mesh.extents, stl.extents, atol=.001), name
        lo, hi = mesh.bounds
        assert min(lo[:2])>=14.99 and max(hi[:2])<=485.01 and abs(lo[2])<.001, name
        for a,b in boxes:
            assert np.any((hi[:2]<=a[:2]) | (lo[:2]>=b[:2])), name
        boxes.append((lo,hi))
        seen.append(name)
    print(f'Plate {i}  {len(boxes)} parts  {scene.bounds[1,2]:.2f} mm high')
assert sorted(seen) == sorted(source)
print(f'All {count} parts accounted for once. Mesh volume, dimensions and plate bounds passed.')
