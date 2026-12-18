"""Vértice F01. Executar sobre a cena da F00, sem sobrescrever arquivos."""
import bpy as b, bmesh, math, os
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,copysign
root=Path(__file__).resolve().parent
out=root/os.getenv('VERSAO','personagem_v02.blend')
if out.exists(): raise FileExistsError(out)
s=b.context.scene
assert s.name=='VERTICE_F00_Preparacao' and not b.data.meshes
s.name='VERTICE_F01_Blockout'
s['fase']='01 | Silhueta em A | Aguardando aprovação'
s['altura_m']=1.82
del s['altura_proposta_m']
b.data.objects['GUIA_Altura_proposta'].name='GUIA_Altura_182cm'
b.data.collections['01_Guias'].hide_viewport=True
b.data.collections['08_Cameras'].hide_select=True
base=b.data.collections['02_Blockout']
def group(name):
 global coll
 coll=b.data.collections.new('BLK_'+name);base.children.link(coll)
# Coordenadas de construção em amostras da prancha. X relativo ao centro frontal.
# Profundidade na vista lateral, origem em 768. Altura da sola ao topo = 980 amostras.
unit=1.82/980
def xyz(x,y,d):return Vector((x*unit,(d-768)*unit,(994-y)*unit))
colors={'Argila':'c5bfb1','Malha':'59616a','Faixa':'eb6e28','Fita':'343c43','Colete':'424b50','Junta':'252e36','Calca':'85826b','Reforco':'525555','Fivela':'a8ada6','Luva':'393f46','Bota':'48474a'}
mats={}
for n,c in colors.items():
 m=b.data.materials.new('MAT_BLK_'+n);mats[n]=m
 rgb=[(int(c[i:i+2],16)/255)**2.2 for i in (0,2,4)]
 m.diffuse_color=(*rgb,1);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=(*rgb,1);bs.inputs['Roughness'].default_value=.68
def create(name,v,f,mat,sub=1):
 mesh=b.data.meshes.new('GEO_'+name)
 mesh.from_pydata(v,[],f);mesh.update()
 bm=bmesh.new();bm.from_mesh(mesh)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
 bm.to_mesh(mesh);bm.free()
 o=b.data.objects.new('BLK_'+name,mesh);coll.objects.link(o)
 mesh.materials.append(mats[mat])
 for p in mesh.polygons:p.use_smooth=True
 if sub:
  md=o.modifiers.new('Volume','SUBSURF');md.levels=sub;md.render_levels=sub
 return o
def power(x,r):return copysign(abs(x)**r,x)
def loft(name,rows,mat,expo=.92,n=20,sub=2):
 # Cada linha define nível, centro X, semilargura, profundidade frontal e posterior.
 v=[];f=[]
 for i,(y,x,w,a,z,*extra) in enumerate(rows):
  e=extra[0] if extra else expo
  tilt=extra[1] if len(extra)>1 else 0
  for k in range(n):
   t=k*2*pi/n
   dx=w*power(cos(t),e);d=(a+z+(z-a)*power(sin(t),e))/2
   v.append(xyz(x+dx,y+-tilt*dx,d))
   if i:
    p,q=(i-1)*n+k,(i-1)*n+(k+1)%n
    f.append((p,q,q+n,p+n))
 # Tampa em grade de quads, com interpolação entre bordas opostas
 l=n//4
 for offset in [0,len(v)-n]:
  grid={}
  for i in range(l):
   for j,p in enumerate([(i,0),(l,i),(l-i,l),(0,l-i)]):grid[p]=offset+(j*l+i-l//2)%n
  for j in range(1,l):
   for i in range(1,l):
    x=i/l;y=j/l
    def lerp(a,z,t):return v[grid[a]].lerp(v[grid[z]],t)
    bottom=lerp((0,0),(l,0),x);top=lerp((0,l),(l,l),x)
    pt=lerp((0,j),(l,j),x)+lerp((i,0),(i,l),y)-bottom.lerp(top,y)
    grid[i,j]=len(v);v.append(pt)
  for j in range(l):
   for i in range(l):f.append([grid[i,j],grid[i+1,j],grid[i+1,j+1],grid[i,j+1]])
 return create(name,v,f,mat,sub)
def box(name,x,y,d,w,h,depth,mat,r=3,angle=0):
 # Cubo com arestas suavizadas em geometria de quads
 rows=[]
 for dy,shrink in [(-h/2,r*.58),(-h/2+r*.33,r*.12),(-h/2+r,0),(h/2-r,0),(h/2-r*.33,r*.12),(h/2,r*.58)]:
  rows.append((y+dy,x,w/2-shrink,d-depth/2+shrink,d+depth/2-shrink))
 o=loft(name,rows,mat,.29,16,1)
 if angle:
  from mathutils import Matrix
  c=xyz(x,y,d)
  for p in o.data.vertices:p.co=c+Matrix.Rotation(angle,3,'Y')@(p.co-c)
 return o
group('01_Manequim')
# Cabeça lisa de escala. Nenhum traço facial extraído da prancha de corpo.
loft('Envelope_craniano',[(14,0,10,748,787),(14,0,19,736,800),(20,0,33,722,810),(35,0,44,712,818),(56,0,47,707,819),(79,0,45,708,815),(100,0,43,708,808),(120,0,40,711,795),(139,0,34,716,771,.73),(148,0,24,721,752),(150,0,11,726,746)],'Argila',.88,32)
loft('Pescoco',[(98,0,31,738,799),(138,0,34,738,795),(165,0,37,740,795),(187,0,41,744,799)],'Argila')
loft('Camisa',[(156,0,46,726,808),(169,0,75,718,818),(188,0,111,702,830),(226,0,115,696,837),(285,0,101,707,834),(364,0,83,714,826),(393,0,89,704,833),(404,0,92,706,836),(410,0,89,711,833),(415,0,91,708,837),(425,0,85,718,830),(443,0,79,724,824)],'Malha',.81,32)
loft('Gola',[(140,0,39,724,808),(142,0,42,721,808),(150,0,43,720,808),(163,0,45,717,812),(172,0,48,716,816),(183,0,55,716,820)],'Malha')
box('Puxador',0,179,714,6,24,5,'Faixa',2)
group('02_Carga')
loft('Colete',[(201,0,54,692,844),(207,0,66,687,847),(251,0,77,681,850),(295,0,87,683,851),(330,0,88,688,849),(373,0,87,692,846),(387,0,81,695,842),(389,0,78,700,838)],'Colete',.52,32)
box('Painel_frente',0,267,688,140,114,25,'Fita',8)
box('Painel_costas',0,290,845,148,171,26,'Fita',8)
for i in range(6):box('Faixa_dorsal_%02d'%i,0,224+i*25,858,131,14,8,'Colete',1.5)
for i in range(3):box('Faixa_peito_%02d'%i,0,265+i*20,674,133,12,5,'Colete',1.5)
box('Identificador',0,242,673,55,23,5,'Faixa',2)
for i,y in enumerate([330,360]):loft('Cinta_%d'%i,[(y+j,0,w,683,853) for j,w in [(-10,88),(-9,92),(9,92),(10,88)]],'Fita',.49,32)
for side,t in [(1,'L'),(-1,'R')]:
 # Alças curvas sobre o ombro
 loft('Alca_'+t,[(162,62*side,9,747,794),(163,62*side,14,737,808),(171,61*side,15,710,824),(185,57*side,15,699,836),(209,50*side,14,685,844),(229,47*side,14,683,844)],'Fita',.52)
 box('Ajuste_'+t,55*side,200,694,31,18,12,'Junta',3,-.27*side)
 box('Bolso_'+t,42*side,350,686,59,74,41,'Colete',9)
 box('Bolso_frente_'+t,42*side,353,665,50,53,8,'Fita',4)
 box('Aba_'+t,42*side,330,661,48,17,8,'Colete',3)
 box('Trava_'+t,42*side,340,660,10,28,6,'Junta',2)
 box('Fecho_lateral_'+t,90*side,330,752,11,23,28,'Junta',3)
box('Radio',66,210,683,26,48,21,'Junta',4,.16)
box('Antena',72,176,686,5,46,6,'Fita',2,.10)
box('Radio_painel',66,212,671,19,24,4,'Reforco',1,.16)
group('03_Cintura')
loft('Quadril',[(411,0,77,721,828),(455,0,93,711,841),(490,0,99,710,849),(505,0,99,714,845),(523,0,92,718,830),(535,0,65,724,823),(548,0,40,737,807),(551,0,26,747,795)],'Calca',.81,32)
loft('Cinto',[(416,0,87,710,836),(418,0,91,706,839),(444,0,95,704,842),(448,0,92,708,840)],'Fita',.72,32)
box('Fivela',0,436,704,50,29,12,'Fivela',4)
box('Nucleo',0,436,697,35,20,6,'Junta',2)
for x in [-64,-36,36,64]:
 box('Passante_'+str(x),x,431,706+(abs(x)-30)*.47,11,35,13,'Reforco',2)
 box('Guia_'+str(x),x,431,838-(abs(x)-30)*.47,12,35,13,'Calca',2)
# Mosquetão oval em tubo fechado
v=[];f=[]
for i in range(32):
 a=i*pi/16
 for j in range(8):
  q=j*pi/4
  x=(11+3*cos(q))*cos(a);y=(22+3*cos(q))*sin(a)
  v.append(xyz(78+.95*x+.31*y,473-.31*x+.95*y,714+3*sin(q)))
  m=i*8+j;p=i*8+(j+1)%8
  f.append((m,p,(p+8)%256,(m+8)%256))
create('Mosquetao',v,f,'Faixa')
box('Presilha',70,448,715,11,22,13,'Fita',3)
box('Trava_mosquetao',69,474,713,8,19,8,'Fivela',2,-.32)
for side,t in [(1,'L'),(-1,'R')]:
 group('04_Braco_'+t)
 def limb(name,rows,m,e=.92):
  return loft(name+'_'+t,[(y,side*x,w,a,z,e,side*tilt) for y,x,w,a,z,tilt in rows],m,e)
 limb('Manga',[(184,89,12,735,798,.15),(194,94,25,711,818,.19),(220,97,39,701,835,.23),(248,104,38,707,834,.3),(292,119,33,721,830,.34),(321,130,31,730,824,.43),(339,137,29,734,823,.4),(346,139,34,731,824,.37),(352,141,31,730,825,.38),(356,143,33,727,826,.39),(371,147,32,720,819,.34),(412,164,26,709,789,.37),(446,178,23,703,766,.38),(451,179,26,701,764,.34),(457,181,22,702,756,.34),(475,188,22,695,748,.3),(485,190,19,699,743,.3)],'Malha')
 if side==1:limb('Bracadeira',[(y,113+(y-274)*.34,38-(y-274)*.09,710+(y-274)*.34,835,.34) for y in [268,269,280,281]],'Faixa')
 limb('Punho',[(464,185,22,695,750,.29),(468,186,24,693,752,.29),(483,191,24,686,745,.29),(490,192,22,687,741,.29)],'Malha')
 limb('Pulso',[(478,189,19,689,742,.25),(480,190,23,688,743,.25),(495,194,22,683,740,.22),(498,194,19,686,738,.22)],'Junta')
 limb('Palma',[(484,191,16,688,735,.2),(510,196,19,677,733,.13),(532,197,18,674,731,.12),(542,196,14,679,729,.05)],'Luva',.79)
 for i in range(4):
  d=685+i*12;tip=[578,585,582,569][i]
  limb('Dedo%d'%i,[(524,197,9,d-6,d+6,.1),(542,199,8,d-6,d+6,.12),(tip-17,195,7,d-7,d+6,-.19),(tip-7,189,7,d-7,d+5,-.37),(tip-2,185,6,d-7,d+4,-.55),(tip,184,3,d-5,d+3,-.5)],'Luva')
 limb('Polegar',[(506,189,9,684,705,.32),(519,178,10,677,696,.4),(540,168,8,672,690,.32),(549,166,6,674,684,.12)],'Luva')
 group('05_Calca_'+t)
 limb('Perna',[(455,44,44,716,840,.05),(474,47,49,714,840,.07),(503,46,54,709,850,.05),(539,50,55,704,845,.04),(571,56,53,708,832,.04),(610,59,51,714,820,.04),(643,61,48,720,813,.05),(652,61,50,717,816,.06),(667,63,43,720,807,.07),(700,65,41,716,803,.04),(753,69,41,726,811,.06),(802,73,35,737,811,.07),(846,76,32,739,804,.08),(857,77,36,734,809,.13),(865,77,31,739,802,.05),(873,77,24,746,796,-.14),(889,78,22,749,794,.03)],'Calca')
 box('Cargo_'+t,101*side,590,764,28,99,74,'Calca',9,-.13*side)
 box('Lapela_'+t,111*side,557,762,15,28,79,'Calca',5,-.15*side)
 limb('Joelho',[(651,62,32,722,762,-.07),(657,62,40,715,765,-.07),(683,64,40,709,766,-.02),(710,65,39,711,763,.03),(753,69,34,722,769,.09),(767,70,31,729,762,.09)],'Reforco',.73)
 group('06_Bota_'+t)
 limb('Cano',[(856,78,29,733,803,.03),(860,78,35,729,810,.03),(870,78,35,727,808,.03),(891,78,32,728,805,.04),(920,79,33,721,813,.03),(943,80,36,710,815,.03),(972,81,37,712,815,.01)],'Bota',.76)
 limb('Pe',[(909,79,27,725,798,0),(932,80,34,711,810,0),(945,82,36,687,816,0),(950,85,39,678,817,0),(969,86,41,675,817,0),(985,86,41,676,817,0)],'Bota',.65)
 limb('Solado',[(971,86,41,676,819,0),(975,86,43,673,821,0),(989,86,43,675,820,0),(994,86,41,678,819,0),(994,86,38,680,817,0)],'Junta',.64)
 for i in range(5):
  box('Cordao_%s_%d'%(t,i),79*side,878+11*i,726-[0,0,1,4,9][i],37,4,8,'Reforco',1,.07*(-1)**i)
# Calibração vertical final nas superfícies subdivididas
b.context.view_layer.update()
deps=b.context.evaluated_depsgraph_get()
bounds=[v.co.z for o in base.all_objects for v in o.evaluated_get(deps).data.vertices]
lo,hi=min(bounds),max(bounds)
def profile(z,values):
 for (a,u),(b,h) in zip(values,values[1:]):
  if a<=z<=b:return u+(z-a)/(b-a)*(h-u)
 return 0
for o in base.all_objects:
 nm=o.name
 for v in o.data.vertices:
  x,d,h=v.co/unit
  d+=768
  y=994-h
  if any(t in nm for t in ['Perna','Joelho','Cano','Solado','Cordao','Pe_']):
   side=1 if x>0 else -1
   lift=profile(y,[(445,0),(570,0),(610,2),(650,3),(697,2),(747,5),(790,6),(850,5),(898,4),(941,5),(985,7),(1000,7)])
   narrow=profile(y,[(445,0),(560,0),(609,.025),(645,.075),(675,.07),(710,.115),(746,.09),(802,.00),(845,.00),(872,.12),(937,.125),(978,.1),(1000,.1)])
   center=profile(y,[(435,44),(551,52),(640,61),(710,66),(860,78),(940,80),(1001,86)])
   x+=side*(lift-(abs(x)-center)*narrow)
   d+=profile(y,[(440,0),(520,-2),(608,0),(677,8),(710,12),(763,18),(810,21),(854,22),(897,20),(920,16),(948,9),(968,6),(1000,6)])
   if y>928:d+=(d-763)*min(1,(y-928)/32)*.055
  if any(t in nm for t in ['Bolso','Aba','Trava_','Colete','Faixa_peito','Identificador','Painel_frente','Radio','Antena','Alca','Ajuste','Cinta']) and 'mosquetao' not in nm:
   d+=profile(d,[(600,14),(680,14),(710,10),(767,0),(820,0),(900,0)])
  if any(t in nm for t in ['Palma','Dedo','Polegar','Pulso','Manga','Punho']):
   d+=profile(y,[(340,0),(440,4),(531,-3),(620,-5)])
   x-=copysign(profile(y,[(350,0),(408,1),(460,3),(521,5),(590,4)]),x)
  if 'Bracadeira' in nm:d+=1
  if 'Passante' in nm or 'Guia_' in nm:
   d+=(-4 if d<770 else 5)
  if 'Cargo' in nm or 'Lapela' in nm:x-=copysign(2,x)
  if 'Envelope' in nm:
   d+=(y-70)*.057
  # Curvas de correção de contorno. Mesma projeção para os dois lados.
  if any(k in nm for k in ('Manga','Bracadeira','Palma','Pulso','Punho','Dedo','Polegar')):
   side=1 if x>0 else -1
   ctr=profile(y,[(145,80),(203,97),(274,113),(333,135),(375,149),(450,178),(488,190),(530,194),(615,193)])
   taper=profile(y,[(145,.32),(205,.19),(254,.16),(310,.145),(351,.126),(412,.1),(480,.13),(510,.01),(600,.0)])
   x+=(ctr*side-x)*taper+side*profile(y,[(145,0),(204,-4),(257,-1),(310,0),(385,2),(441,3),(502,2),(530,3),(571,6),(610,5)])
   d+=profile(y,[(145,0),(287,0),(350,3),(413,1),(470,11),(525,26),(595,25)])
   y+=profile(y,[(145,10),(206,9),(250,0),(575,0)])
  if 'Radio' in nm:d+=5
  if 'Antena' in nm:d+=5+max(0,190-y)*.64
  if 'Camisa' in nm:
   x*=profile(y,[(142,.94),(196,.94),(301,.96),(385,.96),(475,.97)])
  if 'Cargo' in nm or 'Lapela' in nm:
   y-=6
  if any(k in nm for k in ('Pe_','Solado','Cano','Cordao')):
   x+=(copysign(84,x)-x)*profile(y,[(850,.0),(886,.108),(937,.11),(960,.06),(977,0)])
  if 'Perna' in nm:
   x+=(x-copysign(78,x))*profile(y,[(724,0),(793,.112),(831,.065),(870,0)])
  front=profile(y,[(151,0),(189,30),(213,23),(255,15),(296,9),(320,6),(365,4),(387,-8),(405,-9),(429,1),(485,1),(551,0),(636,-1),(702,4),(752,3),(804,-5),(845,-6),(872,9),(911,12),(925,7),(950,-6),(990,0)])
  back=profile(y,[(151,0),(183,10),(215,0),(281,0),(329,-9),(362,-12),(400,-3),(483,1),(553,-7),(622,0),(694,6),(820,8),(856,3),(920,-6),(952,0)])
  d+=front*max(0,min(1,(769-d)/55))+back*max(0,min(1,(d-768)/55))
  v.co=xyz(x,y,d)
for o in base.all_objects:
 for v in o.data.vertices:v.co.z=(v.co.z-lo)*1.82/(hi-lo)

def area(n,loc,energy,size):
 data=b.data.lights.new(n,'AREA');data.energy=energy;data.size=size
 o=b.data.objects.new(n,data);b.data.collections['09_Luzes'].objects.link(o)
 o.location=loc;o.rotation_euler=(Vector((0,0,1.05))-o.location).to_track_quat('-Z','Y').to_euler()
area('LUX_Principal',(-2,-2.8,3.4),230,2.4)
area('LUX_Frente',(2,-2,1.7),100,2.5)
area('LUX_Recorte',(1.5,1.6,3.3),295,1.6)
area('LUX_Costas',(-2,2.1,1.3),105,2)
s.world=b.data.worlds.new('Estudio');s.world.color=(.38,.41,.46)
s.render.film_transparent=True
s.cycles.samples=32;s.cycles.max_bounces=3;s.cycles.use_denoising=False
s.render.resolution_x=640;s.render.resolution_y=1280
for c in b.data.cameras:c.ortho_scale=2.0
s.view_settings.view_transform='AgX'
b.data.texts['LEIA_ME.txt'].clear()
b.data.texts['LEIA_ME.txt'].write('VÉRTICE • 02_Blockout • Frente −Y, piso Z=0, topo 1,82 m. Volumes provisórios com sobreposições de construção. Sem rig e sem feições. Vistas com teclado numérico 1, 3 e Ctrl+1. Canais previstos em ARKIT_52.txt.')
for a in b.context.screen.areas:
 if a.type=='VIEW_3D':
  space=a.spaces.active;space.shading.color_type='MATERIAL';space.overlay.show_overlays=False
  space.region_3d.view_distance=2.9
b.data.orphans_purge(do_recursive=True)
b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
