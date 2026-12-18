"""Renderiza a cena salva, em vista frontal e em três quartos, sem gravar alterações."""
from pathlib import Path
import bpy as b, math
from mathutils import Vector
s=b.context.scene
s.cycles.samples=48
s.render.resolution_percentage=76
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=96
at=Vector((-.0014,-.01,1.82-(656-13)*.000231))
for title,angle in [('Frente',0),('Tres_quartos',.88)]:
 s.camera.location=at+Vector((math.sin(angle),-math.cos(angle),0))
 s.camera.rotation_euler=(at-s.camera.location).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=str(Path(__file__).resolve().parent/(title+'.jpg'))
 b.ops.render.render(write_still=True)
