"""Cut the watering test piece from the released model: socket 6, its supply groove, shade and basket.

Usage: python src/testpiece.py v5
Socket 6 has nearly the smallest fall from the outlet to the landing, so it is a hard case.
"""
from pathlib import Path
import sys
import numpy as np
import solidcraft as sc
import trimesh

root = Path(sys.argv[1] if len(sys.argv) > 1 else 'v5').resolve()
out = root/'Test'; out.mkdir(exist_ok=True)
X0, X1 = 55, 205  # final cabinet X. Water enters at X1 and leaves over the open edge at X0.
raw = out/'raw.3mf'
with sc.headless(design=str(next(root.glob('Strawberry-*.sc')))) as d:
    parts = ['Drop deck', 'Drop shade', 'Basket 6']
    for x, w in [(-10, X0+10), (X1, 700)]:
        d.call('solid.box', corner=[x, 0, 50], length=w, width=400, height=100, operation='cut', targets=parts[:2])
    d.call('solid.box', corner=[X1-2.4, 125, 100], length=2.4, width=18, height=14.2, operation='join', targets=['Drop deck'])
    d.cmd.file.export(path=str(raw), format='3mf', bodies=parts, chord=.05, curved_faces='chord')
G = trimesh.load(raw, force='scene').geometry; raw.unlink()
plate = trimesh.Scene(); x = 0
for n, m in G.items():
    m.apply_translation(-m.bounds[0]); m.vertices = np.round(m.vertices, 6)
    assert m.is_volume and m.body_count == 1, n
    m.export(out/(f'Test-{n}'.replace(' 6', '').replace(' ', '-').lower()+'.stl'))
    c = m.copy(); c.apply_translation((x, 0, 0)); x += m.extents[0]+10
    plate.add_geometry(c, node_name=n, geom_name=n); print(n, m.extents.round(1))
plate.export(out/'Test-plate.3mf')
