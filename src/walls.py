"""List walls and gaps between opposite faces thinner than a limit, measured by rays through each part.

Usage: python src/walls.py FILE.3mf [limit_mm]
Exits with an error when a wall is under the limit. The default, 1.2, is two lines of a 0.6 nozzle.
"""
import sys
import numpy as np
import trimesh

limit = float(sys.argv[2]) if len(sys.argv) > 2 else 1.2
bad = 0
for name, m in trimesh.load(sys.argv[1], force='scene').geometry.items():
    # Even samples, plus every face centre so that small faces are not missed.
    pts, face = trimesh.sample.sample_surface(m, 15000, seed=1)
    pts = np.vstack([pts, m.triangles_center]); face = np.r_[face, np.arange(len(m.faces))]
    n = m.face_normals[face]
    hit, ray, tri = m.ray.intersects_location(pts-n*1e-3, -n, multiple_hits=False)
    t = np.linalg.norm(hit-pts[ray], axis=1)
    # Opposite faces only: a sharp edge between slanted faces is not a wall.
    thin = (t < limit-.01) & (t > .02) & (np.einsum('ij,ij->i', n[ray], m.face_normals[tri]) < -.95)
    if thin.any():
        bad += 1
        p = pts[ray][thin]; T = t[thin]
        cells = {}
        for q, v in zip(p, T): cells.setdefault(tuple(np.round(q/12).astype(int)), []).append((v, q))
        print(f'{name}: {len(T)} samples')
        for c in sorted(cells.values(), key=lambda c: min(v for v, _ in c))[:8]:
            v, q = min(c, key=lambda e: e[0]); print(f'   {v:.2f} mm near {np.round(q, 1)}')
print('Thin walls found' if bad else f'No wall under {limit} mm')
sys.exit(bool(bad))
