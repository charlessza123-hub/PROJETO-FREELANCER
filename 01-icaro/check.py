import bpy as b,numpy as np
s=b.context.scene
o=next(o for o in s.objects if o.type=='MESH')
r=next(o for o in s.objects if o.type=='ARMATURE')
keys=o.data.shape_keys.key_blocks
assert len(keys)==53 and len(r.data.bones)==163
def arr(k):
 a=np.empty(len(k.data)*3,'f');k.data.foreach_get('co',a);return a
base=arr(keys[0]);d=np.array([arr(k)-base for k in list(keys)[1:]])
assert np.isfinite(d).all() and (np.abs(d).max(1)>0.001).all()
print('52 deformações com deslocamento, 163 ossos',len(o.data.vertices),'vértices',sum(not v.groups for v in o.data.vertices),'sem grupo')
for f in (1,15,37,70,96):
 s.frame_set(f)
 mesh=o.evaluated_get(b.context.evaluated_depsgraph_get()).data
 assert len(mesh.vertices)>0
 print(f,keys['jawOpen'].value,keys['eyeBlinkLeft'].value)
