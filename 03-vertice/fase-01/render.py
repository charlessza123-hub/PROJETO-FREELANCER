import bpy as b,os
from pathlib import Path
s=b.context.scene
s.render.resolution_percentage=int(os.getenv('PCT','100'))
s.cycles.samples=int(os.getenv('AMOSTRAS','64'))
for n in ['Frente','Perfil','Costas']:
 s.camera=b.data.objects['CAM_'+n]
 b.context.view_layer.update()
 s.render.filepath=str(Path(__file__).resolve().parent/(n+'.png'))
 b.ops.render.render(write_still=True)
