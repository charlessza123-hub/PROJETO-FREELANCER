"""Valida a versão reaberta. Limiar de coincidência de 0,1 micrômetro por peça."""
import bpy as b,bmesh,numpy as np
s=b.context.scene
assert s.unit_settings.scale_length==1 and s.unit_settings.system=='METRIC'
assert not b.utils.blend_paths(absolute=True,packed=False),b.utils.blend_paths(absolute=True,packed=False)
assert all(im.packed_file and im.size[0]>0 for im in b.data.images if im.source=='FILE')
dep=b.context.evaluated_depsgraph_get()
print('Texturas',[(im.name,list(im.size)) for im in b.data.images if im.source=='FILE'])
curves=0;ms=0;mn=100;mx=-100;errors=[]
for o in s.objects:
 if o.type=='MESH':
  bm=bmesh.new();bm.from_mesh(o.data)
  ms+=1
  issues=[]
  if not o.matrix_world.is_identity:issues.append('matriz')
  if not all(e.is_manifold and e.is_contiguous for e in bm.edges):issues.append('limites')
  if not all(len(f.verts)==4 and f.calc_area()>1e-14 for f in bm.faces):issues.append('faces')
  if not all(v.link_faces for v in bm.verts):issues.append('soltos')
  if bmesh.ops.find_doubles(bm,verts=list(bm.verts),dist=1e-7)['targetmap']:issues.append('coincidentes')
  if bm.calc_volume(signed=True)<=0:issues.append('volume')
  if issues:errors.append((o.name,issues))
  if o.name.startswith(('Olho','Cabeca')):print(o.name,len(bm.verts),len(bm.faces),'faces',sum(len(f.verts)!=4 for f in bm.faces),'não quad')
  bm.free()
  pts=[v.co.z for v in o.evaluated_get(dep).data.vertices];mx=max(mx,max(pts));mn=min(mn,min(pts))
 elif o.type=='CURVES':
  curves+=len(o.data.curves);a=np.empty((len(o.data.position_data),3),'f')
  o.data.position_data.foreach_get('vector',a.ravel())
  assert np.isfinite(a).all()
  mx=max(mx,a[:,2].max())
print('malhas',ms,'fios',curves,'extremos',mn,mx,'pendências',errors)
assert len(errors)==0 and abs(mx-1.82)<.0005 and abs(mn)<.0001
print('F02 OK')
