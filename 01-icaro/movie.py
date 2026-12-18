import bpy as b
s=b.context.scene;s.render.resolution_percentage=60;s.cycles.samples=5;s.cycles.max_bounces=2
s.render.use_persistent_data=True
o=next(o for o in s.objects if o.type=='MESH')
o.modifiers[-1].render_levels=1
wide=b.data.objects['04 • Giro']
for i,f in enumerate([*range(1,71,2),*range(1,98,2)]):
 if i>=35:s.camera=wide
 s.frame_set(f);s.render.filepath=f'//frames/{i:03}.png'
 b.ops.render.render(write_still=True)
