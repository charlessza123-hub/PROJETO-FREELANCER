"""Auditoria da geometria de construção, inclusive das superfícies avaliadas."""
import bpy as b,bmesh
from mathutils import kdtree
s=b.context.scene
assert s.unit_settings.system=='METRIC' and s.unit_settings.scale_length==1 and s.unit_settings.length_unit=='METERS'
assert len(b.data.cameras)==3 and not list(b.utils.blend_paths(absolute=True))
objects=list(b.data.collections['02_Blockout'].all_objects)
assert objects and len(objects)==len(b.data.meshes)
deps=b.context.evaluated_depsgraph_get()
pts=[];quads=0;errs=[]
for o in objects:
 assert o.matrix_world.is_identity
 bm=bmesh.new();bm.from_mesh(o.data)
 quads+=len(bm.faces)
 if not all(len(f.verts)==4 and f.calc_area()>1e-12 for f in bm.faces):errs.append((o.name,'faces'))
 if not all(e.is_manifold and e.is_contiguous for e in bm.edges):errs.append((o.name,'abertura ou orientação'))
 if bm.calc_volume(signed=True)<=0:errs.append((o.name,'volume'))
 if not all(v.link_faces for v in bm.verts):errs.append((o.name,'solto'))
 if bmesh.ops.find_doubles(bm,verts=list(bm.verts),dist=1e-7)['targetmap']:errs.append((o.name,'duplicado'))
 bm.free()
 for v in o.evaluated_get(deps).data.vertices:pts.append(v.co[:])
x,y,z=zip(*pts)
print('Malhas',len(objects),'Quads',quads,'Dimensões avaliadas XYZ (m)',max(x)-min(x),max(y)-min(y),max(z)-min(z),'Piso',min(z))
print('Erros',errs)
assert not errs and abs(min(z))<.0001 and abs(max(z)-1.82)<.0001
print('VALIDAÇÃO OK')
