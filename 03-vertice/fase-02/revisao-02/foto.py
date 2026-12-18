import bpy as b, os, math
from mathutils import Vector
from pathlib import Path

s = b.context.scene
cam = s.camera
if os.getenv("CORPO") == "1":
    s.render.resolution_x = 768
    s.render.resolution_y = 1536
    cam.location = (0, -5.31, 1.715)
    cam.rotation_euler = (Vector((0, 0, 0.935)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    assert cam.data.dof.focus_object.name == "Foco • olhos" and cam.data.lens == 95
    print("Câmera de corpo inteiro", cam.name, cam.data.lens, cam.data.dof.aperture_fstop)
s.cycles.samples = int(os.getenv("N", "5"))
s.render.resolution_percentage = int(os.getenv("PCT", "34"))
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_depth = "16"
ang = float(os.getenv("ANG", 0))
if ang:
    at = Vector((0, -0.065, 1.647))
    cam.location = at + Vector((math.sin(ang) * 0.956, -math.cos(ang) * 0.956, 0.068))
    cam.rotation_euler = (at - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.dof.focus_object.location.x = math.copysign(0.033, ang)
s.render.filepath = str(Path(__file__).resolve().parent / (os.getenv("NOME", "prev") + ".png"))
b.ops.render.render(write_still=True)
