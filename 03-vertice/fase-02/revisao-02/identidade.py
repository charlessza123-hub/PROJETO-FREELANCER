"""Cria ou compara a assinatura da malha de repouso e dos mapas da cabeça."""

import os, json, hashlib, bpy as b, numpy as np
from pathlib import Path


def dig(data):
    return hashlib.sha256(data).hexdigest()


scene = b.context.scene
assert len(b.data.scenes) == 1
head = b.data.objects["Cabeca"]
assert head.visible_get() and not head.hide_render and head in list(scene.objects)
m = head.data
assert m.users == 1 and not any("Envelope_craniano" in o.name for o in scene.objects)
p = np.asarray([v.co[:] for v in m.vertices], dtype="<f4")
q = np.asarray([tuple(f.vertices) for f in m.polygons], dtype="<i4")
uv = np.asarray([t.uv[:] for t in m.uv_layers.active.data], dtype="<f4")
# A extrusão pode enumerar faces em ordem diferente a cada sessão do Blender.
# Ordenar os quads e os cantos UV em conjunto, preservando a orientação.
assert q.shape[1] == 4
row = np.arange(len(q))[:, None]
corner = (q.argmin(axis=1)[:, None] + np.arange(4)) % 4
q = q[row, corner]
uv = uv.reshape(-1, 4, 2)[row, corner]
order = np.lexsort(q.T[::-1])
q = q[order]
uv = uv[order]
imgs = [n.image for n in m.materials[0].node_tree.nodes if n.type == "TEX_IMAGE"]
assert imgs and all(im.packed_file for im in imgs)
registro = {
    "objeto": head.name,
    "vertices": len(p),
    "faces": len(q),
    "coordenadas": dig(p.tobytes()),
    "topologia": dig(q.tobytes()),
    "uv": dig(uv.tobytes()),
    "texturas": {im.name: dig(im.packed_file.data) for im in imgs},
}
ref = Path(__file__).resolve().parent / "identidade.json"
if os.getenv("REGISTRAR") == "1":
    with ref.open("x") as f:
        json.dump(registro, f, indent=2, ensure_ascii=False)
        f.write("\n")
else:
    assert (
        json.loads(ref.read_text()) == registro
    ), "Alteração na geometria de repouso, UV ou textura"
print("Identidade da cabeça", registro)
