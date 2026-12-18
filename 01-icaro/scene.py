import bpy as b, math, pickle, os
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
P,F,mi,W,bones,j,shapes=pickle.load(open('model.dat','rb'))
sc=b.context.scene
def add(name,data):
 o=b.data.objects.new(name,data);sc.collection.objects.link(o);return o
me=b.data.meshes.new('Piloto');ob=add('01 • Ícaro | 52 canais',me)
me.from_pydata(P.tolist(),[],F);me.update()
for name,col,rough,metal in [('Pele',(.245,.088,.047),.43,.02),('Laranja',(.92,.098,.012),.36,.24),('Grafite',(.013,.025,.043),.37,.24),('Marfim',(.78,.81,.75),.32,.34),('Íris',(.13,.052,.012),.22,0),('Ônix',(.006,.003,.003),.52,0),('Porcelana',(.59,.51,.41),.21,0),('Lábios',(.19,.041,.032),.46,0)]:
 m=b.data.materials.new(name);m.diffuse_color=(*col,1);me.materials.append(m);m.use_nodes=True
 n=m.node_tree;bs=n.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 if name in ['Pele','Grafite','Laranja']:
  noise=n.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1150
  bump=n.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.15;bump.inputs['Distance'].default_value=.004
  n.links.new(noise.outputs[0],bump.inputs['Height']);n.links.new(bump.outputs[0],bs.inputs['Normal'])
for p,i in zip(me.polygons,mi):p.material_index=i;p.use_smooth=True
b.context.view_layer.objects.active=ob;ob.select_set(True)
b.ops.object.mode_set(mode='EDIT');b.ops.mesh.select_all(action='SELECT');b.ops.mesh.normals_make_consistent(inside=False);b.ops.object.mode_set(mode='OBJECT')
ob.shape_key_add(name='Basis')
for k,a in shapes.items():
 key=ob.shape_key_add(name=k,from_mix=False)
 key.data.foreach_set('co',(P+a).astype('f').ravel())
 if k in ['eyeBlinkLeft','eyeBlinkRight','mouthSmileLeft','mouthSmileRight','jawOpen','browInnerUp']:
  for fr,val in ([(1,0),(12,0),(15,.9),(18,0),(76,0)] if 'Blink' in k else [(1,0),(20,0),(37,.08 if 'jaw' in k else .47),(51,.1),(70,0)]):
   key.value=val;key.keyframe_insert('value',frame=fr)
arm=b.data.armatures.new('MakeHuman');rig=add('02 • Rig FK',arm)
b.context.view_layer.objects.active=rig;rig.select_set(True);ob.select_set(False)
b.ops.object.mode_set(mode='EDIT')
for k,a in bones.items():
 bone=arm.edit_bones.new(k);bone.head=j[a['head']];bone.tail=j[a['tail']]
for k,a in bones.items():
 if a['parent']:arm.edit_bones[k].parent=arm.edit_bones[a['parent']]
b.ops.object.mode_set(mode='OBJECT')
for k,ww in W.items():
 if ww:
  group=ob.vertex_groups.new(name=k)
  for i,value in ww:group.add([i],value,'REPLACE')
mod=ob.modifiers.new('Deform','ARMATURE');mod.object=rig
sub=ob.modifiers.new('Superfície','SUBSURF');sub.levels=1;sub.render_levels=2
arm.display_type='STICK'
for k in ['head','lowerarm01.L']:
 po=rig.pose.bones[k];po.rotation_mode='XYZ'
 for f,a in [(1,0),(38,.21),(70,0)]:
  po.rotation_euler[1 if k=='head' else 0]=a;po.keyframe_insert('rotation_euler',frame=f)
sc.world=b.data.worlds.new('Estúdio');sc.world.color=(.021,.039,.068)
def aim(o,at):o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,pos,energy,size,c,at=(0,0,8.5)):
 l=b.data.lights.new(n,'AREA');o=add(n,l);o.location=pos;aim(o,at);l.energy=energy;l.shape='DISK';l.size=size;l.color=c
area('Key',(-4,-5,12),580,4,(1,.85,.71));area('Rim',(3,2,10),780,3,(.39,.76,1));area('Fill',(3,-5,8),155,4,(.63,.75,1));area('Edge',(-3,1,9),320,2,(1,.32,.1));area('Base',(-4,-7,2),1100,6,(.76,.84,1),(0,0,0))
cam=add('03 • Retrato',b.data.cameras.new('90mm'));cam.data.lens=90;sc.camera=cam
cam.location=(3.7,-10,8.54);aim(cam,(0,-.47,8.17))
wide=add('04 • Giro',b.data.cameras.new('Corpo'));wide.data.lens=64
for fr in range(1,98,4):
 a=math.tau*(fr-1)/96;wide.location=(38*math.sin(a),-38*math.cos(a),1.1);aim(wide,(0,0,.95));wide.keyframe_insert('location',frame=fr);wide.rotation_mode='XYZ';wide.rotation_euler.z=a;wide.keyframe_insert('rotation_euler',frame=fr)
sc.render.engine='CYCLES';sc.cycles.samples=64;sc.cycles.use_denoising=False;sc.render.resolution_x=800;sc.render.resolution_y=960;sc.render.resolution_percentage=100;sc.frame_end=96;sc.frame_set(1)
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active;space.region_3d.view_perspective='CAMERA';space.overlay.show_overlays=False;space.shading.color_type='MATERIAL'
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Icaro.blend'),compress=True)
for name,c,f in [('Retrato',cam,1),('Giro',wide,1),('Sorriso',cam,37)]:
 sc.camera=c;sc.frame_set(f);sc.render.filepath=os.path.abspath(name+'.png');sc.render.resolution_percentage=int(os.getenv('PCT',100));b.ops.render.render(write_still=True)
