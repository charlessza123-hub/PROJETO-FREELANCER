"""Verifica propriedades da Fase 0 no arquivo reaberto pelo Blender."""
import bpy as b
from pathlib import Path
s=b.context.scene
assert s.unit_settings.system=='METRIC' and s.unit_settings.scale_length==1 and s.unit_settings.length_unit=='METERS'
assert len(s.collection.children)==10 and len(b.data.meshes)==0
assert s.camera.name=='CAM_Frente'
assert len(b.data.cameras)==3 and all(c.type=='ORTHO' for c in b.data.cameras)
assert abs(b.data.objects['GUIA_Altura_proposta'].location.z-1.82)<.00001
assert b.data.objects['GUIA_Piso'].location.z==0
n=b.data.texts['ARKIT_52.txt'].as_string().splitlines()
assert len(set(n))==len(n)==52 and n==Path(__file__).with_name('arkit_52.txt').read_text().splitlines()
assert not list(b.utils.blend_paths(absolute=True))
print('F00 OK | 1 m | 10 coleções | 3 câmeras ortográficas | 2 guias | 52 nomes | 0 dependências externas')
