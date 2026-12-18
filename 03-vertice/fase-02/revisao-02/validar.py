"""Valida a versão reaberta. Limiar de coincidência de 0,1 micrômetro por peça."""

import bpy as b, bmesh, numpy as np

s = b.context.scene
assert s.unit_settings.scale_length == 1 and s.unit_settings.system == "METRIC"
assert not b.utils.blend_paths(absolute=True, packed=False), b.utils.blend_paths(
    absolute=True, packed=False
)
assert all(im.packed_file and im.size[0] > 0 for im in b.data.images if im.source == "FILE")
dep = b.context.evaluated_depsgraph_get()
print("Texturas", [(im.name, list(im.size)) for im in b.data.images if im.source == "FILE"])
curves = 0
ms = 0
mn = 100
mx = -100
errors = []
for o in s.objects:
    if o.type == "MESH":
        bm = bmesh.new()
        bm.from_mesh(o.data)
        ms += 1
        issues = []
        if not o.matrix_world.is_identity:
            issues.append("matriz")
        if not all(e.is_manifold and e.is_contiguous for e in bm.edges):
            issues.append("limites")
        if not all(len(f.verts) == 4 and f.calc_area() > 1e-14 for f in bm.faces):
            issues.append("faces")
        if not all(v.link_faces for v in bm.verts):
            issues.append("soltos")
        if bmesh.ops.find_doubles(bm, verts=list(bm.verts), dist=1e-7)["targetmap"]:
            issues.append("coincidentes")
        if bm.calc_volume(signed=True) <= 0:
            issues.append("volume")
        if issues:
            errors.append((o.name, issues))
        if o.name.startswith(("Olho", "Cabeca")):
            print(
                o.name,
                len(bm.verts),
                len(bm.faces),
                "faces",
                sum(len(f.verts) != 4 for f in bm.faces),
                "não quad",
            )
        bm.free()
        pts = [v.co.z for v in o.evaluated_get(dep).data.vertices]
        mx = max(mx, max(pts))
        mn = min(mn, min(pts))
    elif o.type == "CURVES":
        curves += len(o.data.curves)
        a = np.empty((len(o.data.position_data), 3), "f")
        o.data.position_data.foreach_get("vector", a.ravel())
        assert np.isfinite(a).all()
        mx = max(mx, a[:, 2].max())
print("malhas", ms, "fios", curves, "extremos", mn, mx, "pendências", errors)
assert len(errors) == 0 and abs(mx - 1.82) < 0.0005 and abs(mn) < 0.0001
from mathutils.bvhtree import BVHTree

fail = []
for evaluated in [False, True]:
    mode = "subdividida" if evaluated else "base"
    for name in ["Cabeca", "Olho.L", "Olho.R", "Cornea.L", "Cornea.R"]:
        obj = b.data.objects[name]
        me = obj.evaluated_get(dep).data if evaluated else obj.data
        verts = [v.co[:] for v in me.vertices]
        faces = [f.vertices[:] for f in me.polygons]
        tree = BVHTree.FromPolygons(verts, faces)
        crossing = [
            (i, j) for i, j in tree.overlap(tree) if i < j and not set(faces[i]) & set(faces[j])
        ]
        print(mode, name, "autointerseções", len(crossing))
        if crossing:
            fail.append((mode, name, "própria"))
        if name == "Cabeca":
            head = tree
        else:
            collisions = tree.overlap(head)
            print(mode, name, "com cabeça", len(collisions))
            if collisions:
                fail.append((mode, name, "cabeça"))
assert not fail, fail
ctrl = b.data.objects["CTRL_Cabeca"]
children = [o for o in b.data.collections["04_Cabeca"].objects if o.type in ("MESH", "CURVES")]
assert all(o.parent == ctrl for o in children) and not s.camera.parent
ctrl.rotation_euler.z = 0.22
b.context.view_layer.update()
assert all(o.matrix_world == children[0].matrix_world for o in children)
assert not children[0].matrix_world.is_identity
ctrl.rotation_euler.z = 0
b.context.view_layer.update()
assert all(o.matrix_world.is_identity for o in children)
print("Controle de grupo OK", len(children))
print("F02 revisão • verificações em repouso OK")
# Integridade do retrato e da configuração dos materiais
assert s.render.engine == "CYCLES" and s.view_settings.view_transform == "AgX"
cam = s.camera.data
assert cam.type == "PERSP" and cam.lens == 95 and cam.dof.use_dof and cam.dof.aperture_fstop == 4
assert cam.dof.focus_object.name == "Foco • olhos"
assert any(n.type == "TEX_ENVIRONMENT" and n.image.packed_file for n in s.world.node_tree.nodes)


def sh(m, typ):
    return next(n for n in m.node_tree.nodes if n.type == typ)


skin = b.data.materials["Pele"]
bs = sh(skin, "BSDF_PRINCIPLED")
assert bs.subsurface_method == "RANDOM_WALK_SKIN"
assert all(
    bs.inputs[k].is_linked for k in ("Subsurface Weight", "Roughness", "Normal", "Base Color")
)
assert (
    sh(skin, "OUTPUT_MATERIAL").inputs["Displacement"].is_linked
    and skin.displacement_method == "BOTH"
)
head = b.data.objects["Cabeca"]
assert head.cycles.use_adaptive_subdivision and s.cycles.feature_set == "EXPERIMENTAL"
assert len([o for o in s.objects if o.type == "LIGHT" and o.data.type == "AREA"]) == 3


def tree(name):
    return BVHTree.FromObject(b.data.objects[name], dep)


for side in ("L", "R"):
    gloss = sh(b.data.objects["Cornea." + side].data.materials[0], "BSDF_PRINCIPLED")
    assert abs(gloss.inputs["IOR"].default_value - 1.376) < 1e-5
    assert (
        gloss.inputs["Roughness"].default_value < 0.025
        and gloss.inputs["Transmission Weight"].default_value == 1
    )
    assert not tree("Cornea." + side).overlap(tree("Olho." + side))
    assert b.data.objects["Linha_dagua." + side]
haircount = 0
for o in children:
    if o.type != "CURVES" or o.name.startswith("Linha_dagua."):
        continue
    haircount += len(o.data.curves)
    assert sh(o.data.materials[0], "BSDF_HAIR_PRINCIPLED")
    if o.name.startswith("Sobrancelhas"):
        assert sh(o.data.materials[0], "BSDF_TRANSPARENT")
print("Curvas de cabelo, sobrancelhas, barba e cílios", haircount)
assert not tree("Cabeca").overlap(tree("BLK_Gola"))
shirt = tree("Cabeca").overlap(tree("BLK_Camisa"))
print("Contato interno com camisa provisória", len(shirt), "pares de faces")
if shirt:
    z = [head.evaluated_get(dep).data.polygons[i].center.z for i, j in shirt]
    print("Centros em Z", min(z), max(z))
print("Câmera, materiais, córneas e gola OK")
# A carúncula é uma peça embutida na pálpebra e não deve atingir a córnea.
linkset = b.data.objects["Reflexo • difusor"].light_linking.receiver_collection
assert set(linkset.objects.keys()) == {"Cornea.L", "Cornea.R"}
for side in ("L", "R"):
    duct = tree("Caruncula." + side)
    assert not duct.overlap(tree("Olho." + side))
    assert not duct.overlap(tree("Cornea." + side))
    print("Ancoragem da carúncula", side, len(duct.overlap(tree("Cabeca"))), "pares")
