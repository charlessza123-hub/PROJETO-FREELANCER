import bpy as b, bmesh,numpy as np,os,math,random
from mathutils import Vector
from pathlib import Path
s=b.context.scene
root=Path(__file__).resolve().parent
s.name='VERTICE_F02_Retrato'
for n in ['BLK_Envelope_craniano','BLK_Pescoco']:b.data.objects.remove(b.data.objects[n],do_unlink=True)
co=b.data.collections['04_Cabeca']
def add(name,data):
 o=b.data.objects.new(name,data);co.objects.link(o);return o
def material(name,col,r=.56,spec=.28):
 m=b.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*col,1)
 bs=m.node_tree.nodes.get('Principled BSDF')
 for k,a in [('Base Color',(*col,1)),('Roughness',r),('Specular IOR Level',spec)]:bs.inputs[k].default_value=a
 return m
u=.000231
def world(pts):
 x,y,d=np.array(pts).T
 return np.array([(x-606)*u,-d*u-.012,1.82-(y-13)*u]).T
def mesh(name,p,f,m,sub=1):
 me=b.data.meshes.new(name);me.from_pydata(world(p).tolist(),[],f);me.update()
 o=add(name,me);me.materials.append(m)
 for poly in me.polygons:poly.use_smooth=True
 if sub:
  md=o.modifiers.new('Superficie','SUBSURF');md.levels=sub;md.render_levels=sub
 return o
a=np.load(root/'head.npz')
q=a['q'];F=a['faces']
idx,fi=np.unique(F,return_inverse=True)
skin=material('Pele',(.38,.24,.16))
head=mesh('Cabeca',q[idx],fi.reshape(F.shape).tolist(),skin,2)
# STAGE
def normals(o):
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
 bm.to_mesh(o.data);bm.free()
 for p in o.data.polygons:p.use_smooth=True
normals(head)
white=material('Esclera',(.208,.143,.109),.28,.54)
iris=material('Mel',(.116,.052,.014),.08,.6)
rim=material('Anel',(.024,.012,.004),.18,.66)
pupil=material('Pupila',(.001,.0006,.0004),.07,.64)
for side,xx in [('L',749),('R',466)]:
 face=[];vs=[];ms=[];n=48
 for i,t in enumerate([.055,.11,.183,.201,.22,.34,.41,.433,.46,.47,*np.linspace(.52,math.pi-.061,25)]):
  for k in range(n):
   angle=math.tau*k/n
   vs.append([xx+62*np.sin(t)*np.cos(angle),525+62*np.sin(t)*np.sin(angle),389+62*np.cos(t)])
   if i:
    p,q1=(i-1)*n+k,(i-1)*n+(k+1)%n
    face.append((p,q1,q1+n,p+n));ms.append(3 if i<=3 else 1 if i<=7 else 2 if i<=9 else 0)
 # Fechamento das duas calotas com grade interpolada de quads
 k=n//4
 for off,mindex in [(0,3),(len(vs)-n,0)]:
  grid={}
  for i in range(k):
   for j,pt in enumerate([(i,0),(k,i),(k-i,k),(0,k-i)]):grid[pt]=off+i+j*k
  for j in range(1,k):
   for i in range(1,k):
    t=i/k;h=j/k
    def lerp(a,b,t):return np.array(vs[grid[a]])*(1-t)+np.array(vs[grid[b]])*t
    p=lerp((0,j),(k,j),t)+lerp((i,0),(i,k),h)-lerp((0,0),(k,0),t)*(1-h)-lerp((0,k),(k,k),t)*h
    grid[i,j]=len(vs);vs.append(p)
  for j in range(k):
   for i in range(k):
    face.append((grid[i,j],grid[i+1,j],grid[i+1,j+1],grid[i,j+1]));ms.append(mindex)
 o=mesh('Olho.'+side,vs,face,white,1)
 for m in (iris,rim,pupil):o.data.materials.append(m)
 for p,i in zip(o.data.polygons,ms):p.material_index=i
 normals(o)
cam=add('CAM_Retrato',b.data.cameras.new('Retrato'))
cam.data.type='ORTHO';cam.data.ortho_scale=u*1312
def frame(angle=0):
 at=Vector((-.0014,-.01,1.82-(656-13)*u));cam.location=at+Vector((math.sin(angle),-math.cos(angle),0));cam.rotation_euler=(at-cam.location).to_track_quat('-Z','Y').to_euler()
frame();s.camera=cam
s.render.resolution_x=1199;s.render.resolution_y=1312;s.render.resolution_percentage=int(os.getenv('PCT','70'))
s.render.film_transparent=False;s.world.color=(.59,.60,.63)
s.cycles.samples=int(os.getenv('N','5'));s.cycles.max_bounces=3
# Coordenadas de projeção apenas para transferência de pigmento no Blender.
for obj in b.context.selected_objects:obj.select_set(False)
head.select_set(True);b.context.view_layer.objects.active=head
me=head.data
def smooth(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
x,y,d=q[idx].T;ax=np.abs(x-606)
factor=smooth((d-221)/148)*smooth((y-197)/70)*smooth((1080-y)/70)*smooth((323-ax)/62)
factor*=1-smooth((y-880)/95)*smooth((400-d)/160)
factor*=1-smooth((y-680)/165)*smooth((ax-215)/70)
for xx in (465,750):
 factor*=1-.83*smooth((1.15-np.hypot((x-xx)/65,(y-526)/22))/.35)
# Relevos temporários e atlas de cor. A textura de origem é descartada após o bake.
proj=me.uv_layers.new(name='Frontal')
for l in me.loops:proj.data[l.index].uv=(x[l.vertex_index]/1199,1-y[l.vertex_index]/1312)
w=me.attributes.new('Influencia','FLOAT','POINT')
w.data.foreach_set('value',factor.astype('f'))
uv=me.uv_layers.new(name='Estudo');me.uv_layers.active_index=1;uv.active_render=True
b.ops.object.mode_set(mode='EDIT');b.ops.mesh.select_all(action='SELECT')
b.ops.uv.smart_project(angle_limit=1.22,island_margin=.008)
b.ops.object.mode_set(mode='OBJECT')
nodes=skin.node_tree.nodes;link=skin.node_tree.links.new
def node(t):return nodes.new('ShaderNode'+t)
bs=nodes.get('Principled BSDF');output=nodes.get('Material Output')
imgfile=root/'pigmento.png'
if not imgfile.exists():
 source=b.data.images.load(os.environ['RETRATO'])
 st=node('TexImage');st.image=source;st.extension='EXTEND';coord=node('UVMap');coord.uv_map='Frontal';link(coord.outputs[0],st.inputs[0])
 mask=node('Attribute');mask.attribute_name='Influencia'
 mix=node('MixRGB');mix.inputs[1].default_value=(.293,.119,.065,1)
 link(mask.outputs['Fac'],mix.inputs[0]);link(st.outputs[0],mix.inputs[2])
 emit=node('Emission');link(mix.outputs[0],emit.inputs[0]);link(emit.outputs[0],output.inputs[0])
 target=b.data.images.new('Pigmento',width=1536,height=1536)
 out=node('TexImage');out.image=target;nodes.active=out
 head.modifiers[0].show_render=False
 s.cycles.samples=1;s.render.bake.margin=6;s.render.bake.use_clear=True
 b.ops.object.bake(type='EMIT',uv_layer='Estudo')
 target.filepath_raw=str(imgfile);target.file_format='PNG';target.save()
 for nd in [out,st,coord,mask,mix,emit]:nodes.remove(nd)
 b.data.images.remove(source);b.data.images.remove(target);head.modifiers[0].show_render=True
me.uv_layers.remove(me.uv_layers['Frontal']);me.attributes.remove(me.attributes['Influencia'])
tex=node('TexImage');tex.image=b.data.images.load(str(imgfile));tex.image.pack();tex.image.filepath='//pigmento.png';tex.location=(-850,270)
link(tex.outputs[0],bs.inputs[0]);link(bs.outputs[0],output.inputs[0])
texcoord=node('TexCoord');texcoord.location=(-1200,-200)
noise=node('TexNoise');noise.inputs['Scale'].default_value=390;noise.location=(-830,-170)
link(texcoord.outputs['Generated'],noise.inputs[0])
bump=node('Bump');bump.inputs['Distance'].default_value=.00018;bump.inputs['Strength'].default_value=.25
bump.location=(-490,-130);link(noise.outputs[0],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
# Uniformizar os tons do pescoço e realçar a luz especular dos olhos.
skin.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.16
s.world.color=(.27,.27,.285)
for l in b.data.lights:l.energy*=.54
s.view_settings.view_transform='Standard'
def glint(name,pos,e,size):
 l=b.data.lights.new(name,'AREA')
 l.energy=e;l.size=size
 o=b.data.objects.new(name,l);b.data.collections['09_Luzes'].objects.link(o);o.location=pos
 o.rotation_euler=(Vector((0,-.1,1.7))-o.location).to_track_quat('-Z','Y').to_euler()
glint('LUX_Catch',(-.28,-.91,2.02),1.6,.10)
glint('LUX_Bounce',(.46,-1.1,1.83),.42,.054)
# Fibras radiais da íris em coordenadas do objeto
it=iris.node_tree;addnode=it.nodes.new
vec=addnode('ShaderNodeTexCoord');vec.location=(-950,0)
mp=addnode('ShaderNodeMapping');mp.location=(-740,0);mp.inputs['Scale'].default_value=(1,0,1)
it.links.new(vec.outputs['Generated'],mp.inputs['Vector'])
vor=addnode('ShaderNodeTexNoise');vor.location=(-470,0);vor.inputs['Scale'].default_value=34
it.links.new(mp.outputs[0],vor.inputs[0])
ramp=addnode('ShaderNodeValToRGB');ramp.location=(-230,0)
ramp.color_ramp.elements[0].position=.21;ramp.color_ramp.elements[0].color=(.014,.005,.001,1)
ramp.color_ramp.elements[1].position=.77;ramp.color_ramp.elements[1].color=(.139,.067,.012,1)
it.links.new(vor.outputs[0],ramp.inputs[0]);it.links.new(ramp.outputs[0],it.nodes.get('Principled BSDF').inputs[0])
# Pelos e cabelo por amostragem de área da própria malha subdividida.
rng=np.random.default_rng(824)
def unit(a):return a/np.maximum(1e-9,np.linalg.norm(a,axis=-1,keepdims=True))
def dot(a,z):return np.sum(a*z,axis=-1,keepdims=True)
def plane(a,n):return unit(a-dot(a,n)*n)
def hairline(x,d):
 return np.interp(d,[-500,-365,-270,-155,-60,50,140,200,257,320,390,425,457,500],
 [783,720,606,526,478,505,540,480,361,307,265,245,244,254])+7*np.sin(x/25)+3*np.sin(x/10)
def beard(x,y,d):
 ax=abs(x-606)
 cheek=np.interp(ax,[0,90,155,197,257,290,334],[953,954,857,806,749,665,542])
 jowl=smooth((y-cheek+35)/65)*smooth((1084-y)/70)*smooth((d-115)/178)
 lip=np.interp(ax,[0,48,112,153,180],[776,781,802,833,855])
 stache=smooth((y-lip+39)/27)*smooth((lip-y+17)/22)*smooth((179-ax)/34)*smooth((d-332)/70)
 tuft=smooth((75-ax)/30)*smooth((y-892)/26)*smooth((971-y)/18)*smooth((d-375)/70)
 return np.maximum.reduce([jowl,stache,tuft])
def brow(x,y,d):
 ax=np.abs(x-606)
 line=np.interp(ax,[0,60,116,154,190,233,270],[488,479,462,456,458,478,497])
 width=np.interp(ax,[0,60,110,163,210,255],[4,12,20,20,14,4])
 scar=np.abs(x-773+.83*(y-459))
 return smooth((ax-44)/32)*smooth((262-ax)/35)*smooth((width-abs(y-line)+3)/6)*smooth((scar-5)/6)*smooth((d-300)/55)
def scalp(x,y,d):
 return smooth((hairline(x,d)-y+17)/30)*(1-smooth((abs(x-606)-321)/16)*smooth((y-467)/44))
# Um gradiente de pigmento sob os fios evita raízes claras.
x,y,d=q[idx].T
attr=me.attributes.new('Raiz','FLOAT','POINT')
attr.data.foreach_set('value',np.maximum(.98*smooth((hairline(x,d)-y+24)/40),.12*beard(x,y,d)).astype('f'))
at=node('Attribute');at.attribute_name='Raiz';at.location=(-810,580)
mix=node('MixRGB');mix.location=(-470,360);mix.inputs[2].default_value=(.015,.007,.005,1)
link(at.outputs['Fac'],mix.inputs[0]);link(tex.outputs[0],mix.inputs[1]);link(mix.outputs[0],bs.inputs[0])
b.context.view_layer.update()
dep=b.context.evaluated_depsgraph_get()
ev=head.evaluated_get(dep).data
ev.calc_loop_triangles()
tri=np.array([p.vertices[:] for p in ev.loop_triangles])
allv=np.array([v.co[:] for v in ev.vertices])
allp=(allv-[0,-.012,1.82])[:,[0,2,1]]*[1/u,-1/u,-1/u]+[606,0,13]
alln=np.array([v.normal[:] for v in ev.vertices])[:,[0,2,1]]*[1,-1,-1]
T=allp[tri]
area=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)
def scatter(count,density):
 weights=area*density(*T.mean(1).T)
 pick=tri[rng.choice(len(tri),count,p=weights/weights.sum())]
 w=rng.dirichlet([1,1,1],count)[:, :, None]
 return (allp[pick]*w).sum(1),unit((alln[pick]*w).sum(1))
def strands(name,coords,radii,mat):
 count,steps,_=coords.shape
 data=b.data.hair_curves.new(name)
 obj=add(name,data)
 data.materials.append(mat);data.add_curves([steps]*count)
 data.position_data.foreach_set('vector',world(coords.reshape(-1,3)).astype('f').ravel())
 rad=data.attributes.new('radius','FLOAT','POINT')
 rad.data.foreach_set('value',(np.broadcast_to(radii,(count,steps))*u).astype('f').ravel())
 return obj
bronze=material('Cabelo | castanho profundo',(.014,.008,.006),.45,.16)
ash=material('Pelos | grisalho',(.155,.14,.118),.6,.2)
dark=material('Barba | carvão',(.024,.014,.009),.6,.14)
# Cachos com diâmetro, fase, inclinação e comprimento variáveis
def locks(big,count,followers,steps):
 def weight(x,y,d):
  k=smooth((338-y)/116)
  return scalp(x,y,d)*(k if big else 1-k)
 p,n=scatter(count,weight);x,y,d=p.T
 if big:
  strength=smooth((351-y)/209)*.78+.22
  length=(85+30*rng.random(count))*strength
  radius=(14+20*rng.random(count))*strength
  direction=unit(n+plane(rng.normal(size=p.shape)+[.35,-.25,.2],n)*.86)
  repeats=.72+.99*rng.random(count)
 else:
  length=np.interp(y,[180,270,360,500,700],[42,34,24,15,14])*(.5+.75*rng.random(count))
  radius=length*.15
  direction=unit(n*.65+plane(rng.normal(size=p.shape)*.4+[.1,-1,-.58],n))
  repeats=.32+.33*rng.random(count)
 a=plane(rng.normal(size=n.shape),direction);z=np.cross(direction,a)
 def rep(x):return np.repeat(x,followers,axis=0)
 def vec(x):return rep(x)[:,None,:]
 size=count*followers
 t=np.linspace(0,1,steps)[None,:,None]
 phase=rep(rng.random(count)*6.28)[:,None,None]+rng.normal(0,.09,(size,1,1))
 theta=phase+6.283*t*rep(repeats)[:,None,None]*(1+rng.normal(0,.02,(size,1,1)))
 shift=rep(radius)[:,None,None]*(1+rng.normal(0,.071,(size,1,1)))
 drift=vec(a)*np.cos(theta)+vec(z)*np.sin(theta)
 roots=vec(p)-vec(n)*(4 if big else 2)+rng.normal(0,1.9,(size,1,3))
 pos=roots+vec(direction)*(t*rep(length)[:,None,None]*(1+rng.normal(0,.029,(size,1,1))))+drift*shift*np.sin(t*2.28)
 pos+=rng.normal(0,.36,pos.shape)
 if big:
  # Preservar 1,82 m até o topo do penteado
  a=pos[:,:,1];k=(105-13.03)/(105-a.min())
  pos[:,:,1]=np.where(a<105,105+(a-105)*k,a)
 rad=(1-t[0,:,0]**2*.93)*(1.37 if big else 1.08)*rng.uniform(.67,1.2,(size,1))
 strands('Cachos' if big else 'Degrade',pos,rad,bronze)
locks(True,650,12,18)
locks(False,6650,3,5)
def stubble(title,count,density):
 p,n=scatter(count,density);x,y,d=p.T
 sign=np.sign(x-606)
 if title=='Sobrancelhas':
  a=np.c_[sign,-.65+(abs(x-606)-70)*.006,np.zeros(count)]
  extent=rng.uniform(14,34,(count,1,1));rise=5
 else:
  a=np.c_[sign*np.where(y<850,.52,-.28),np.ones(count),np.full(count,-.46)]
  extent=rng.uniform(5,14,(count,1,1));rise=7
 tangent=plane(a+rng.normal(0,.3,p.shape),n)
 t=np.linspace(0,1,4)[None,:,None]
 pos=p[:,None]-n[:,None]*1.2+tangent[:,None]*extent*t+n[:,None]*rise*(1-(1-t)**2)
 silver=rng.random(count)<(.081 if title=='Barba' else .009)
 for sel,m in [(silver,ash),(~silver,dark)]:
  strands(title+'_'+m.name,pos[sel],rng.uniform(.16,.42,(sel.sum(),1))*[1,1,.68,.1],m)
stubble('Sobrancelhas',1200,brow)
stubble('Barba',6100,beard)
s.cycles.samples=int(os.getenv('N','24'))
# Reflexo especular estreito ligado ao vetor de reflexão da superfície ocular
for m in [iris,pupil,rim]:
 nd=m.node_tree.nodes;lk=m.node_tree.links.new
 geo=nd.new('ShaderNodeNewGeometry');geo.location=(-850,-460)
 reflect=nd.new('ShaderNodeVectorMath');reflect.operation='REFLECT';reflect.location=(-570,-460)
 lk(geo.outputs['Incoming'],reflect.inputs[0]);lk(geo.outputs['Normal'],reflect.inputs[1])
 dotp=nd.new('ShaderNodeVectorMath');dotp.operation='DOT_PRODUCT';dotp.location=(-360,-460)
 dotp.inputs[1].default_value=Vector((.24,1,-.23)).normalized()
 lk(reflect.outputs[0],dotp.inputs[0])
 spot=nd.new('ShaderNodeMapRange');spot.location=(-150,-460)
 spot.inputs[1].default_value=.993;spot.inputs[2].default_value=.999;spot.inputs[4].default_value=1.5
 lk(dotp.outputs[1],spot.inputs[0]);pr=nd.get('Principled BSDF');pr.inputs['Emission Color'].default_value=(1,.99,.96,1)
 lk(spot.outputs[0],pr.inputs['Emission Strength'])
s['fase']='02 | Aprovação da cabeça'
guide=b.data.texts['LEIA_ME.txt']
guide.clear();guide.write('VÉRTICE • v03 • Fase 2 • Retrato\nA câmera ativa enquadra a cabeça. Para voltar ao corpo selecione CAM_Frente, CAM_Perfil ou CAM_Costas e restaure a resolução 640 × 1280.\nMalha de cabeça adaptada de MakeHuman CC0. Pigmentação frontal provisória incorporada, UV de estudo. Cabelo, barba e sobrancelhas são curvas independentes. O penteado e os olhos ainda não seguem um rig. A lista ARKIT_52 é para a Fase 5.')
b.data.orphans_purge(do_recursive=True)
for a in b.context.screen.areas:
 if a.type=='VIEW_3D':
  a.spaces.active.region_3d.view_perspective='CAMERA'
  a.spaces.active.region_3d.view_camera_zoom=14
  a.spaces.active.overlay.show_overlays=False
if os.getenv('EXPORT'):
 assert b.path.basename(b.data.filepath)=='personagem_v02.blend'
 dest=root/os.environ['EXPORT']
 if dest.exists():raise FileExistsError(dest)
 s.cycles.samples=48;s.render.resolution_percentage=100
 s.render.filepath='//renders/'
 b.ops.file.pack_all()
 b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
 s.render.resolution_percentage=int(os.getenv('PCT','70'))
 s.cycles.samples=int(os.getenv('N','20'))
# SAVE
for i,ang in enumerate([0,1.1][:int(os.getenv('VIEWS','1'))]):
 frame(ang);s.render.filepath=str(root/(os.getenv('SHOT','preview')+str(i)+'.png'));b.ops.render.render(write_still=True)
