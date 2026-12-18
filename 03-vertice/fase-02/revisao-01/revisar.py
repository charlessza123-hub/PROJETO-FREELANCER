"""Revisão do Vértice v03 em repouso. Executar pelo Blender 4.3."""
import bpy as b,numpy as np,os,math
from pathlib import Path
s=b.context.scene
assert s.name=='VERTICE_F02_Retrato'
dest=Path(__file__).resolve().parent/os.environ.get('SAIDA','personagem_v03_1.blend')
if dest.exists():raise FileExistsError(dest)
def read(o):return (np.array([v.co[:] for v in o.data.vertices])-[0,-.012,1.82])[:,[0,2,1]]*[1,-1,-1]/.000231+[606,13,0]
def write(o,a):
 o.data.vertices.foreach_set('co',((a-[606,13,0])[:,[0,2,1]]*[1,-1,-1]*.000231+[0,-.012,1.82]).astype('f').ravel());o.data.update()
o=b.data.objects['Cabeca'];me=o.data;orig=read(o)
edges=np.array([e.vertices[:] for e in me.edges])
ij=np.r_[edges,edges[:,::-1]]
def mean(p):
 return np.array([np.bincount(ij[:,0],weights=p[ij[:,1],i])/np.bincount(ij[:,0]) for i in range(3)]).T
x,y,d=orig.T;cl=lambda t:np.clip(t,0,1)
mask=cl((65-abs(y-832))/38)*cl((d-365)/60)*cl((190-abs(x-609))/39)
mask*=np.maximum(cl((abs(x-609)-60)/45),cl((544-d)/24))
eye=cl((63-abs(y-523))/34)*cl((d-340)/63)*cl((104-abs(abs(x-610)-147))/20)
a=orig.copy()
for i in range(6):
 a+=(mean(a)-a)*(.55*mask[:,None]+.35*eye[:,None]*(i<3))
# Abrir espaço sob as pálpebras e reposicionar as esferas dos olhos.
for n,cx,sign in [('Olho.L',749,1),('Olho.R',466,-1)]:
 center=np.array([cx+sign*1.5,529,387.])
 eyeObj=b.data.objects[n]
 eyeball=read(eyeObj)-[cx,525,389]
 r=57.6
 p=eyeball*(r/62)
 rho=np.linalg.norm(p[:,:2],axis=1)
 p[:,:2]*=(1+.106*cl((48-rho)/21)*cl(p[:,2]/15))[:,None]
 p*=r/np.linalg.norm(p,axis=1)[:,None]
 from mathutils import Matrix
 p=p@np.array(Matrix.Rotation(-.044,3,"X") @ Matrix.Rotation(-.028*sign,3,"Y")).T
 write(eyeObj,p+center)
 # Ajuste sutil do canto externo e do arco da pálpebra.
 a[:,1]+=cl((d-395)/40)*np.exp(-((x-cx)/70)**4-((y-525)/33)**2)*(1.8*np.tanh((y-524)/7)-1.5)
 # Diminuir a abertura horizontal e ajustar as comissuras ao globo.
 a[:,0]-=(x-cx)*cl((d-368)/45)*np.exp(-((x-cx)/78)**8-((y-527)/37)**4)*.109
 rel=a-center
 dist=np.linalg.norm(rel,axis=1)
 a+=rel*np.maximum(0,(r+3.6-dist)/np.maximum(dist,1))[:,None]
# Arredondar as orelhas e reduzir a abertura das pontas inferiores
w=cl((abs(x-606)-294)/54)*cl((228-d)/156)*cl((y-455)/86)*cl((835-y)/87)
a[:,0]+=np.sign(x-606)*w*5
a[:,1]+=w*(np.exp(-((y-741)/67)**2)*16-6*np.exp(-((y-536)/44)**2))
a[:,2]+=w*(abs(x-606)-305)*.62
a[:,0]+=w*np.sign(x-606)*cl((d+12)/115)*8
a[:,1]-=w*cl((y-707)/49)*cl((abs(x-606)-339)/17)*9
a[:,2]-=np.exp(-((x-606)/65)**2-((y-695)/71)**2)*cl((d-495)/91)*12
for i in range(3):a+=(mean(a)-a)*w[:,None]*.29
# Orientar a concha da orelha para a frente e arredondar o lóbulo.
u,v,q=a.T.copy()
rad=abs(u-606)
h=cl((rad-285)/61)*cl((v-474)/62)*cl((845-v)/80)*cl((210-q)/83)*cl((q+149)/136)
a[:,0]+=h*np.sign(u-606)*((36-q)*.363-10-cl((v-631)/103)*24)
a[:,2]+=h*((rad-340)*.37-(q-32)*.14)
a[:,1]+=h*(3+4*cl((v-717)/40))
for i in range(2):a+=(mean(a)-a)*h[:,None]*cl((v-696)/40)[:,None]*.38
# Acomodar o pescoço dentro do volume da gola
p=cl((y-960)/207)*cl((374-d)/109)
a[:,0]=606+(a[:,0]-606)*(1-.115*p)
a[:,2]=-50+(a[:,2]+50)*(1-.11*p)
write(o,a)
b.context.view_layer.update()
# Fios de transição enraizados na superfície, incluindo têmporas e nuca.
deps=b.context.evaluated_depsgraph_get();surf=o.evaluated_get(deps).data
surf.calc_loop_triangles()
tri=np.asarray([f.vertices[:] for f in surf.loop_triangles])
P=read(o.evaluated_get(deps))
norm=np.asarray([v.normal[:] for v in surf.vertices])[:,[0,2,1]]*[1,-1,-1]
V=P[tri]
def hairline(x,d):
 return np.interp(d,[-500,-365,-270,-155,-60,50,140,200,257,320,390,425,457,500],[760,676,602,509,475,490,555,483,365,316,260,248,244,255])+6*np.sin(x/25)+3*np.sin(x/10)
def ramp(t):return cl(t)**2*(3-2*cl(t))
def hair(x,y,d):
 return ramp((hairline(x,d)-y+38)/58)*(1-ramp((abs(x-606)-302)/40)*ramp((y-468)/51))
T=V.mean(1)
X,Y,D=T.T
rate=hair(X,Y,D)*(.6+.72*ramp((Y-154)/120))
area=np.linalg.norm(np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]),axis=1)
rng=np.random.default_rng(881)
count=11800
w=rng.dirichlet([1,1,1],count)[:,:,None]
pick=tri[rng.choice(len(tri),count,p=rate*area/np.sum(rate*area))]
root=(P[pick]*w).sum(1);n=(norm[pick]*w).sum(1)
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-9)
n=unit(n)
X,Y,D=root.T
direction=np.array([.09,-1.,-.73])+rng.normal(0,.42,n.shape)
tangent=unit(direction-n*(direction*n).sum(1,keepdims=True))
width=np.cross(n,tangent)
t=np.linspace(0,1,7)[None,:,None]
height=np.interp(Y,[100,180,240,305,404,501,701],[50,49,42,29,19,11,8])[:,None,None]*rng.uniform(.69,1.18,(count,1,1))
angle=t*rng.uniform(2.6,6,(count,1,1))
path=root[:,None]+height*((-.095+.65*t)*n[:,None]+(.98*t+.26*np.sin(angle))*tangent[:,None]+.28*(1-np.cos(angle))*width[:,None])
data=b.data.hair_curves.new('Transicao_temporal')
fios=b.data.objects.new('Acabamento_têmporas',data)
b.data.collections['04_Cabeca'].objects.link(fios)
data.materials.append(b.data.objects['Cachos'].data.materials[0])
data.add_curves([7]*count)
data.position_data.foreach_set('vector',((path-[606,13,0])[:,:,[0,2,1]]*[1,-1,-1]*.000231+[0,-.012,1.82]).astype('f').ravel())
att=data.attributes.new('radius','FLOAT','POINT')
att.data.foreach_set('value',((1-.95*t[0,:,0]**2)*rng.uniform(.57,.98,(count,1))*.000231).astype('f').ravel())
# Suavizar a diferença de tom entre a raiz e as pontas.
attr=me.attributes['Raiz'];x,y,d=a.T
old=np.array([k.value for k in attr.data]);blend=ramp((y-300)/140)*ramp((340-d)/95)
attr.data.foreach_set('value',np.maximum(old*(1-.90*blend),ramp((hairline(x,d)-y+69)/110)*hair(x,y,d)*.99).astype('f'))
# Reancorar os pelos abaixo do queixo após alterações da malha.
from mathutils.bvhtree import BVHTree
tree=BVHTree.FromObject(o,deps)
for h in list(b.data.collections['04_Cabeca'].objects):
 if not h.name.startswith('Barba_'):continue
 curves=h.data
 vs=np.empty(len(curves.position_data)*3,'f');curves.position_data.foreach_get('vector',vs)
 vs=vs.reshape(-1,4,3)
 for line in vs:
  closest,normal,_,dist=tree.find_nearest(line[0])
  if dist>.00057:line[:]+=np.asarray(closest)-line[0]-np.array(normal)*.00014
 curves.position_data.foreach_set('vector',vs.ravel())

for name in ['BLK_Gola','BLK_Puxador']:
 col=b.data.objects[name];u=read(col)
 u[:,1]+=np.maximum(0,1-(u[:,1]-1030)/340)*(28+cl((u[:,2]+90)/265)*65)
 write(col,u)
# Exibir a textura incorporada também no modo Sólido.
mat=o.data.materials[0]
node=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
mat.node_tree.nodes.active=node
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  v=area.spaces.active
  v.shading.type='SOLID';v.shading.color_type='TEXTURE';v.shading.light='STUDIO'
  v.region_3d.view_camera_zoom=0
  v.overlay.show_overlays=False
  v.clip_start=.001
b.context.view_layer.update()
s.name='VERTICE_F02_Revisao'
co=b.data.collections['04_Cabeca']
ctrl=b.data.objects.new('CTRL_Cabeca',None)
co.objects.link(ctrl)
ctrl.location.z=1.56
ctrl.empty_display_type='CIRCLE'
ctrl.empty_display_size=.092
b.context.view_layer.update()
for child in co.objects:
 if child.type in ('MESH','CURVES'):
  child.parent=ctrl
  child.matrix_parent_inverse=ctrl.matrix_world.inverted()
b.ops.object.select_all(action='DESELECT')
ctrl.select_set(True)
b.context.view_layer.objects.active=ctrl
note=b.data.texts['LEIA_ME.txt']
note.from_string(note.as_string().replace('v03 •','v03.1 •')+'\nSelecione CTRL_Cabeca para mover o conjunto rígido, incluindo o pescoço. Para examinar o perfil, orbite a vista com o botão central do mouse. Use F12 para ver os materiais no Cycles.\n')
b.context.view_layer.update()
b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
