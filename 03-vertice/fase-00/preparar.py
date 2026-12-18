"""Blender 4.3.2 em modo de lote. Cria a cena de preparação em um arquivo novo."""
from pathlib import Path
import bpy as b
from mathutils import Vector
root=Path(__file__).resolve().parent
dest=root/'personagem_v01.blend'
if dest.exists(): raise FileExistsError('A v01 já existe. Crie uma nova versão.')
names=(root/'arkit_52.txt').read_text().splitlines()
assert len(set(names))==len(names)==52
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.name='VERTICE_F00_Preparacao'
s.unit_settings.system='METRIC'
s.unit_settings.scale_length=1.0
s.unit_settings.length_unit='METERS'
s['altura_proposta_m']=1.82
s['fase']='00 | Aguardando aprovação das referências e da altura'
s.render.engine='CYCLES'
s.render.resolution_x=1600
s.render.resolution_y=2000
s.render.resolution_percentage=100
s.render.fps=24
cols={}
for key in ('00_Referencias','01_Guias','02_Blockout','03_Corpo','04_Cabeca','05_Figurino','06_Acessorios','07_Rig','08_Cameras','09_Luzes'):
 col=b.data.collections.new(key)
 s.collection.children.link(col)
 cols[key[:2]]=col
for k in ('00','01'):cols[k].hide_render=True
def obj(k,name,data,xyz):
 o=b.data.objects.new(name,data)
 cols[k].objects.link(o)
 o.location=xyz
 return o
for title,z in [('Piso',0),('Altura_proposta',1.82)]:
 o=obj('01','GUIA_'+title,None,(0,0,z))
 o.empty_display_type='PLAIN_AXES'
 o.empty_display_size=.12
 o.show_name=True
 o.hide_select=True
for title,xyz in [('Frente',(0,-5,.91)),('Perfil',(5,0,.91)),('Costas',(0,5,.91))]:
 n='CAM_'+title
 cam=b.data.cameras.new(n)
 cam.type='ORTHO'
 cam.ortho_scale=2.15
 cam.display_size=.2
 o=obj('08',n,cam,xyz)
 o.rotation_euler=(Vector((0,0,.91))-o.location).to_track_quat('-Z','Y').to_euler()
 if title=='Frente':s.camera=o
t=b.data.texts.new('ARKIT_52.txt')
t.write('\n'.join(names));t.use_fake_user=True
t=b.data.texts.new('LEIA_ME.txt')
t.write('VÉRTICE | Fase 0. Cena sem malha. Piso Z = 0. Frente voltada para -Y. Escala proposta de 1,82 m com botas.\nReferências sintéticas mantidas fora do arquivo. ARKIT_52 é uma lista de nomes para a Fase 5.\nSalvar a próxima versão como personagem_v02.blend.');t.use_fake_user=True
for a in b.context.screen.areas:
 if a.type=='VIEW_3D':
  r=a.spaces.active.region_3d
  r.view_location=(0,0,.91);r.view_distance=3.2
  r.view_rotation=s.camera.rotation_euler.to_quaternion()
  r.view_perspective='ORTHO'
b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
