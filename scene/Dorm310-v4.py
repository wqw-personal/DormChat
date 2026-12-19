import bpy as b, math, random, os
from math import *
from mathutils import Vector,Matrix
random.seed(310)
R=random.uniform
if not b.app.background and (b.data.filepath or b.data.is_dirty):
 raise RuntimeError("请在新的空白 Blender 会话中运行，避免清除正在编辑的工程。")
dest=os.path.abspath("Dorm310-v4.blend") if b.app.background else os.path.expanduser("~/Desktop/Dorm310-v4.blend")
if not b.app.background and os.path.exists(dest):
 raise FileExistsError(dest)
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
S.render.engine='CYCLES'
S.cycles.max_bounces=12
S.cycles.diffuse_bounces=7
S.cycles.use_denoising=True
S.cycles.sample_clamp_indirect=6
S.render.film_transparent=False
S.render.resolution_percentage=100
S.render.image_settings.file_format='JPEG'
S.render.image_settings.quality=98
S.view_settings.view_transform='AgX'
S.view_settings.look='AgX - Medium High Contrast'
S.world=b.data.worlds.new('天光')
S.world.use_nodes=True
S.world.node_tree.nodes.get('Background').inputs[0].default_value=(.56,.741,1,1)
S.world.node_tree.nodes.get('Background').inputs[1].default_value=3.3
def rgb(c):return tuple((int(c[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def mat(n,c,r=.45,m=0,tex=0,amt=.2,scale=(1,1,1),glow=0):
 a=b.data.materials.new(n);a.use_nodes=True;a.diffuse_color=rgb(c)
 t=a.node_tree;N=t.nodes.new;L=t.links.new;p=t.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=rgb(c);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=m
 if glow:p.inputs['Emission Color'].default_value=rgb(c);p.inputs['Emission Strength'].default_value=glow
 if tex:
  q=N('ShaderNodeTexCoord');v=N('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=scale;L(q.outputs['Object'],v.inputs[0])
  f=N('ShaderNodeTexNoise');L(v.outputs[0],f.inputs[0]);f.inputs['Scale'].default_value=tex;f.inputs['Detail'].default_value=6;f.inputs['Distortion'].default_value=.4
  h=N('ShaderNodeValToRGB');L(f.outputs[0],h.inputs[0])
  for i,e in enumerate(h.color_ramp.elements):e.position=.32+i*.35;e.color=tuple(min(1,x*(1-amt+amt*1.4*i)) for x in rgb(c)[:3])+(1,)
  L(h.outputs[0],p.inputs[0]);d=N('ShaderNodeBump');d.inputs['Strength'].default_value=.24;d.inputs['Distance'].default_value=.00055;L(f.outputs[0],d.inputs['Height']);L(d.outputs[0],p.inputs['Normal'])
  for o,x in zip([q,v,f,h,d],[-1150,-960,-760,-530,-240]):o.location=(x,160 if o!=d else -150)
 return a
def fabric(n,c):
 a=mat(n,c,.83,0,215,.29);a.node_tree.nodes.get('Principled BSDF').inputs['Sheen Weight'].default_value=.24;return a
tile=mat('米黄云石墙砖','ede9df',.32,0,8,.081)
floor=mat('抛光地砖','eee6d7',.199,0,4,.099)
grout=mat('灰缝','a69e8c');w=mat('乳白','f5f4e9');cream=mat('暖白烤漆','eae7d1',.32,.115,42,.094)
oak=mat('浅榉木','d4bc93',.43,0,7,.125,(12,12,.46));edge=mat('封边','97704c');dark=mat('炭黑','25242a')
metal=mat('拉丝铝','bec1be',.26,.76);steel=mat('镀铬','d6dcdf',.15,.92)
red=mat('棕红木门','732f22',.33,0,6,.39,(7,7,.4))
navy=fabric('藏青','172037');grey=fabric('石灰','848989');white=fabric('米白棉','f3f1de')
greens=[fabric('春绿棉布',c) for c in ['b7d77c','c0d883','a9c976','cce493','a7c982','b5d682']]
def finish(a,roughness,variation,scale=60,grain=(1,1,1),bump=.00005):
 t=a.node_tree;N=t.nodes.new;L=t.links.new;p=t.nodes.get('Principled BSDF')
 def node(k,x,y):
  o=N(k);o.location=(x,y);return o
 tc=node('ShaderNodeTexCoord',-1580,-610);ob=node('ShaderNodeObjectInfo',-1580,-960)
 vec=node('ShaderNodeVectorMath',-1300,-610);vec.operation='MULTIPLY';vec.inputs[1].default_value=grain;L(tc.outputs['Object'],vec.inputs[0])
 f=node('ShaderNodeTexNoise',-1010,-590);f.noise_dimensions='4D';L(ob.outputs['Random'],f.inputs['W']);L(vec.outputs[0],f.inputs['Vector'])
 f.inputs['Scale'].default_value=scale;f.inputs['Detail'].default_value=5;f.inputs['Roughness'].default_value=.62
 for k in list(t.nodes):
  if k.type=='TEX_NOISE' and k!=f:
   k.noise_dimensions='4D';L(ob.outputs['Random'],k.inputs['W'])
 mr=node('ShaderNodeMapRange',-656,-620);mr.inputs[1].default_value=.26;mr.inputs[2].default_value=.74
 mr.inputs[3].default_value=roughness-variation;mr.inputs[4].default_value=roughness+variation
 L(f.outputs[0],mr.inputs[0]);L(mr.outputs[0],p.inputs['Roughness'])
 fine=node('ShaderNodeBump',-296,-628);fine.inputs['Strength'].default_value=.39;fine.inputs['Distance'].default_value=bump
 if p.inputs['Normal'].is_linked:L(p.inputs['Normal'].links[0].from_socket,fine.inputs['Normal'])
 L(f.outputs[0],fine.inputs['Height']);L(fine.outputs[0],p.inputs['Normal'])
def vein(a):
 t=a.node_tree;N=t.nodes.new;L=t.links.new;p=t.nodes.get('Principled BSDF')
 v=N('ShaderNodeTexCoord');v.location=(-1850,805)
 n=N('ShaderNodeTexNoise');n.location=(-1560,805);n.noise_dimensions='4D'
 i=N('ShaderNodeObjectInfo');i.location=(-1830,480)
 L(i.outputs['Random'],n.inputs['W']);L(v.outputs['Object'],n.inputs[0])
 n.inputs['Scale'].default_value=2.65;n.inputs['Distortion'].default_value=1.43;n.inputs['Detail'].default_value=7
 r=N('ShaderNodeValToRGB');r.location=(-1240,805)
 ramp=r.color_ramp;ramp.elements[0].position=.44;ramp.elements[0].color=(1,1,1,1);ramp.elements[1].position=.488;ramp.elements[1].color=(1,1,1,1)
 ramp.elements.new(.468).color=(.845,.797,.728,1);ramp.elements.new(.474).color=(.982,.963,.949,1)
 L(n.outputs[0],r.inputs[0]);m=N('ShaderNodeMixRGB');m.location=(-485,570);m.blend_type='MULTIPLY';m.inputs[0].default_value=.67
 L(p.inputs[0].links[0].from_socket,m.inputs[1]);L(r.outputs[0],m.inputs[2]);L(m.outputs[0],p.inputs[0])
for a,r,d,k,g,bm in [(tile,.224,.073,26,(1,1,1),.00006),(floor,.163,.084,15,(1,1,1),.000045),(oak,.386,.085,56,(6,6,.27),.00012),(cream,.344,.075,190,(1,1,1),.000075),(metal,.22,.083,92,(2,2,8),.000017),(steel,.139,.067,77,(1,1,2),.000009),(red,.311,.109,29,(6,6,.8),.000071)]:
 finish(a,r,d,k,g,bm)
vein(floor)
for a in greens+[white,navy,grey]:finish(a,.81,.104,548,(1,1,1.4),.00024)

T=Matrix.Identity(4)
def group(n):
 global C
 C=b.data.collections.new(n);S.collection.children.link(C)
def obj(n,data,pos=(0,0,0),a=None,rot=(0,0,0)):
 o=b.data.objects.new(n,data);C.objects.link(o);o.location=pos;o.rotation_euler=rot
 if a:data.materials.append(a)
 o.matrix_world=T@o.matrix_basis
 return o
def mesh(n,V,F,a,pos=(0,0,0),smooth=False,rot=(0,0,0)):
 d=b.data.meshes.new(n);d.from_pydata(V,[],F);d.update()
 if smooth:d.polygons.foreach_set('use_smooth',[True]*len(F))
 return obj(n,d,pos,a,rot)
def bevel(o,k):
 if k:
  mod=o.modifiers.new('圆角','BEVEL');mod.width=k;mod.segments=3;mod.harden_normals=True
  o.modifiers.new('法线','WEIGHTED_NORMAL')
 return o
def box(n,x,y,z,X,Y,Z,a,k=.002,rot=(0,0,0)):
 V=[(i*X/2,j*Y/2,l*Z/2) for l in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 return bevel(mesh(n,V,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,i+4) for i in range(4)],a,(x,y,z),False,rot),k)
def lathe(n,x,y,z,profile,a,ratio=1,N=40,rot=(0,0,0)):
 V=[(r*cos(i*tau/N),r*ratio*sin(i*tau/N),h) for r,h in profile for i in range(N)]
 F=[(j+i,j+(i+1)%N,j+(i+1)%N+N,j+i+N) for j in range(0,len(V)-N,N) for i in range(N)]
 return mesh(n,V,F,a,(x,y,z),True,rot)
def cyl(n,x,y,z,r,h,a,k=.001,rot=(0,0,0)):
 k=min(k,h*.24,r*.4)
 return lathe(n,x,y,z,[(0,-h/2),(r-k,-h/2),(r,-h/2+k),(r,h/2-k),(r-k,h/2),(0,h/2)],a,1,24,rot)
def line(n,pts,r,a,curve=False):
 d=b.data.curves.new(n,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=3;d.use_fill_caps=True
 p=d.splines.new('BEZIER' if curve else 'POLY')
 if curve:
  p.bezier_points.add(len(pts)-1)
  for v,pt in zip(p.bezier_points,pts):v.co=pt;v.handle_left_type=v.handle_right_type='AUTO'
 else:
  p.points.add(len(pts)-1)
  for v,pt in zip(p.points,pts):v.co=(*pt,1)
 return obj(n,d,a=a)
def surface(n,fn,U,V,a,th=0):
 v=[fn(i/U,j/V) for j in range(V+1) for i in range(U+1)]
 o=mesh(n,v,[(k,k+1,k+U+2,k+U+1) for k in range(len(v)-U-1) if k%(U+1)!=U],a,smooth=True)
 if th:o.modifiers.new('织物厚度','SOLIDIFY').thickness=th
 return o
def label(txt,x,y,z,size,a):
 d=b.data.curves.new(txt,'FONT');d.body=txt;d.align_x=d.align_y='CENTER';d.size=size;d.extrude=.00035
 return obj(txt,d,(x,y,z),a,(pi/2,0,0))
def light(n,at,to,power,size,col=(1,.94,.8),h=None):
 d=b.data.lights.new(n,'AREA');d.energy=power;d.size=size;d.color=col
 if h:d.shape='RECTANGLE';d.size_y=h
 return obj(n,d,at,rot=(Vector(to)-Vector(at)).to_track_quat('-Z','Y').to_euler())
def camera(n,at,to,lens):
 d=b.data.cameras.new(n);d.lens=lens;d.clip_start=.02
 return obj(n,d,at,rot=(Vector(to)-Vector(at)).to_track_quat('-Z','Y').to_euler())
group('01 • 瓷砖与建筑')
for i in range(-3,3):
 for j in range(11):
  if i<-1 and j>=8:continue
  box('地砖',i*.6+.3,j*.6+.3,-.026,.598,.598,.052,floor,.0012)
box('阳台补砖',-.702,5.765,-.026,.203,1.66,.052,floor)
box('收边',-1.215,4.86,-.026,1.23,.12,.052,floor)
box('基层',0,3.3,-.323,3.65,6.6,.09,grout)
box('地砖灰缝',0,2.4,-.051,3.6,4.8,.016,grout)
box('阳台灰缝',.555,5.7,-.051,2.49,1.8,.016,grout)
for s in (-1,1):
 box('墙体',s*1.89,2.44 if s<0 else 3.3,1.59,.16,4.88 if s<0 else 6.6,3.18,grout)
 for j in range(8 if s<0 else 11):
  for k in range(10):box('釉面砖',s*1.806,.3+.6*j,.15+.3*k,.012,.5985,.2985,tile,.0007)
 box('踢脚线',s*1.79,2.4,.05,.022,4.8,.1,dark)
 for z,r in [(3.06,.045),(3.10,.077),(3.14,.135)]:box('石膏线',s*(1.8-r/2),2.4,z,r,4.8,.045,w,.009)
box('顶板',0,3.3,3.24,3.8,6.6,.16,w)
for y,c,H in [(4.86,-.18,2.53),(-.06,0,2.17)]:
 for left,right,low in [(-1.8,c-.48,0),(c+.48,1.8,0),(c-.48,c+.48,H)]:
  box('隔墙',(left+right)/2,y,(3.16+low)/2,right-left,.12,3.16-low,grout)
  for i in range(ceil((right-left)/.6)):
   x=left+i*.6;dx=min(.6,right-x)
   for j in range(ceil((3.16-low)/.3)):
    z=low+j*.3;dz=min(.3,3.16-z)
    box('墙砖',x+dx/2,y-copysign(.066,y),z+dz/2,dx-.0015,.012,dz-.0015,tile,.0006)
 box('过门石',c,y,.008,.96,.16,.016,dark)
group('03 • 阳台与空调')
for x in [-.64,.28]:box('铝框',x,4.85,1.27,.044,.12,2.54,w)
for z in [2.11,2.51]:box('亮窗框',-.18,4.85,z,.92,.12,.05,w)
old=T;T=Matrix.Translation((-.619,4.754,0))@Matrix.Rotation(1.675,4,'Z')
for x in [-.86,0]:box('门扇框',x,0,1.05,.055,.052,2.06,w)
for z in [.06,1.03,2.05]:box('门扇横档',-.43,0,z,.86,.05,.064,w)
for i in range(24):box('压纹板',-.82+i*.034,0,.545,.0336,.024,.91,matpanel if i else (matpanel:=mat('灰白门芯','d6d4c2',.4,0,8,.24,(20,1,1))),.001)
box('执手',-.79,-.045,1.04,.12,.07,.028,w,.009)
glass=mat('门窗玻璃','ffffff',.016)
gp=glass.node_tree.nodes.get('Principled BSDF');gp.inputs['Transmission Weight'].default_value=1;gp.inputs['IOR'].default_value=1.14
pane=box('玻璃',-.43,0,1.54,.807,.004,.965,glass,.0006);pane.visible_shadow=False
T=old
pane=box('亮窗',-.18,4.85,2.306,.877,.004,.35,glass,.0006);pane.visible_shadow=False
box('阳台矮墙',.5,6.56,.17,2.60,.08,.34,tile)
panel=mat('冲孔铝板','acac9b',.44,.48,132,.18)
V=[];F=[]
for i in range(24):
 for j in range(12):
  x=-.76+.076*i;z=.379+.072*j;k=len(V)
  for a in range(32):
   t=tau*a/32;dx=cos(t);dz=sin(t);l=max(abs(dx),abs(dz))
   for rx,ry,y0 in [(.038/l,.036/l,6.54),(.023,.023,6.54),(.022,.022,6.542),(.022,.022,6.555),(.038/l,.036/l,6.555)]:
    V.append((x+dx*rx,y0,z+dz*ry))
   for r in range(4):
    q=k+a*5+r;h=k+((a+1)%32)*5+r;F.append((q,h,h+1,q+1))
mesh('阳台圆孔护板',V,F,panel)
for i in range(3):box('护板边框',-.788+.906*i,6.539,.784,.028,.039,.884,panel)
for j in range(23):box('防护栏',-1.76+.16*j,6.56,2.17,.018,.018,1.94,metal)
for z in [1.22,2.65,3.07]:box('护栏',0,6.56,z,3.6,.044,.046,metal)
box('挂机',-.21,4.65,2.855,1.04,.29,.31,w,.048)
box('风口',-.21,4.502,2.77,.94,.018,.057,dark,.007)
box('导风叶',-.21,4.484,2.76,.93,.06,.013,w,.004,(.29,0,0))
box('盖板',-.21,4.501,2.905,.98,.02,.158,w,.009)
label('G R E E',-.22,4.489,2.875,.022,metal)
line('保温管',[(.25,4.72,2.79),(.58,4.74,2.76),(1.68,4.74,2.6),(1.8,4.74,2.56)],.037,grey,True)
for i in range(35):cyl('缠带',.37+.037*i,4.74,2.79-.0056*i,.038,.005,cream,.001,(0,1.72,0))
for x,y in [(.54,4.779),(-.62,.024)]:box('开关',x,y,1.33,.088,.018,.088,w,.005);box('面板',x,y-.01,1.335,.068,.008,.057,w)

def cushion(x,y,z,X,Y,Z,a,seed,wr=.012):
 def sp(x,p):return copysign(abs(x)**p,x)
 def pt(u,v):
  t=u*tau;h=pi*(v-.5);p=.24
  i=sp(cos(t),p)*cos(h)**p;j=sp(sin(t),p)*cos(h)**p
  q=seed+7*j+4*i;d=wr*(.48*sin(q*2+i*4)+.28*sin(4*q+sin(i*11))+.16*sin(42*i-3*j)+.13*sin(j*64+6*i)+.75*sin(i*3-j*4+seed))
  return x+i*(X/2+d*.42),y+j*(Y/2+d*.38),z+sp(sin(h),.39)*(Z/2+d*.48)+d*.51+.36*wr*sin(11*j+6*i+seed)*sin(9*i+seed)
 surface('棉被与枕芯',pt,120,44,a)
 line('滚边',[pt(i/160,.5) for i in range(161)],.0022,a)
def towel(x,y,z,W,H,a,ang=0):
 def pt(u,v):
  X=W*(u-.5)+.014*sin(v*4+u*3);Y=.026*sin(15*u+v)+.012*sin(31*u-v*2)+.021*v
  if x in [.758,.708,.669]:Y*=.27
  return x+X*cos(ang)-Y*sin(ang),y+Y*cos(ang)+X*sin(ang),z-H*v+.035*v*sin(u*6)+.013*sin(11*u+v)
 surface('垂挂毛巾',pt,48,28,a,.003)
 for v in [.92,.945,.99]:line('织带',[pt(i/60,v) for i in range(61)],.0026,white)
# Continuous S folded duvet with shaped piping
def pillow(s,y,z,a,seed):
 x=s*1.31
 def surf(u,v,side):
  i=2*u-1;j=2*v-1
  f=max(0,(1-i*i)*(1-j*j))**.46
  dx=.333*i*(1+.043*j*j);dy=.193*j*(1+.069*i*i)
  p=(.006*sin(19*i+j*3+seed)+.004*sin(44*i+4*j))*j**6+.004*sin(28*j-4*i)*i**6
  h=.09*f*(1-.23*exp(-((i+.1)**2+j**2)*7))+.004
  return x+dx+.021*j,y+dy-.035*i,z+side*h+.014*sin(6*i+seed)*j*j+.015*i*j+p
 for q in [1,-1]:surface('枕头 · 弧面',lambda u,v:surf(u,v,q),76,54,a,.002)
 for side in [0,1]:
  for flag in [True,False]:
   def edgept(f,d):
    u,v=(side,f) if flag else (f,side);X,Y,Z=surf(u,v,1);return X,Y,Z-.004+d
   surface('枕套接缝',lambda u,v:edgept(u,(v-.5)*.008),70,2,a)
   line('枕套嵌线',[edgept(j/70,0) for j in range(71)],.0021,white)
def slept(x,y,z,sg,g,seed):
 # 被面从床沿向中心延伸的收拢褶纹
 def pt(u,v):
  d=2*u-1;t=2*v-1
  puff=sin(pi*u)**.34*sin(pi*v)**.35
  q=.004*sin(21*u+v*9+2.6*sin(9*v+seed))+.004*sin(38*u-17*v+seed+2.2*cos(7*v+seed))+.0016*sin(98*v+9*u)
  for n in range(6):
   u0=.5+.43*sin(seed+n*2.39);v0=.48+.34*cos(2.347*n-seed)
   dv=v-v0;du=u-u0;ang=seed*.677+n*2.245
   m=du*sin(ang)+dv*cos(ang);k=du*cos(ang)-dv*sin(ang)+.044*sin(7*m)
   q+=(.024*exp(-370*k*k)-.012*exp(-490*(k+.052)**2))*exp(-15*m*m)
  for j in range(5):
   dx=u if j%2==0 else 1-u
   c=v-.075-.18*j-.26*dx*sin(j*4+seed)-.054*sin(dx*9+j)
   q+=(.034*exp(-620*c*c)-.013*exp(-460*(c-.045)**2))*exp(-3.8*dx)
  under=.012+.027*sin(4*d+seed+3*t)+.033*cos(6*v+2*d)
  h=.055+.085*puff+q+under+.064*exp(-((v-.8)*9)**2)
  return x+d*.423+.014*sin(t*6+seed),y+sg*(t*.689+.028*sin(6*d)+.025*d),z+h
 surface('轻皱被面',pt,104,156,g,.004)
 def rear(u,v):
  X,Y,Z=pt(u,v);return X,Y,z+.007+.008*sin(pi*u)*sin(pi*v)
 surface('被里',rear,65,95,g,.003)
 for i in [0,1]:
  for j in [0,1]:
   def rim(u,v):
    uu,vv=(u,i) if j else (i,u)
    X,Y,H=pt(uu,vv);M,L,h=rear(uu,vv)
    pad=.026*(i*2-1)*sin(v*pi)*(sin(pi*u)**.34)
    return X+pad*(1-j),Y+pad*j*sg,h+(H-h)*v
   surface('被子绗缝边',rim,129,16,g,.001)
   line('缝线',[rim(k/129,.47) for k in range(130)],.0021,g)

def fold(x,y,z,sg,g,seed):
 path=[]
 for i in range(65):path.append((-.23+.46*i/64,0.,1,0))
 for i in range(1,27):
  a=pi*i/26;path.append((.23+.059*sin(a),.059*(1-cos(a)),cos(a),sin(a)))
 for i in range(1,65):path.append((.23-.46*i/64,.118,-1,0))
 for i in range(1,27):
  a=pi*i/26;path.append((-.23-.059*sin(a),.177-.059*cos(a),-cos(a),sin(a)))
 for i in range(1,61):path.append((-.23+.41*i/60,.236,1,0))
 n=len(path);V=[];F=[];N=144
 for j,(q,h,dy,dz) in enumerate(path):
  v=j/(n-1);bend=sin(pi*v);e=min(j/8,(n-1-j)/8,1)
  for i in range(N):
   t=tau*i/N;u=copysign(abs(cos(t))**.32,cos(t));f=copysign(abs(sin(t))**.62,sin(t))
   wv=u*8+q*11+seed+h*14
   crease=sin(3*wv+sin(9*u)+2*q)*.003+sin(6*wv+sin(24*u))*.0016+.0032*sin(13*u+4*q+seed)
   squash=.059*(.9+.098*sin(6*u+seed+2*h)+.07*sin(23*v+u))*(.095+.905*sqrt(1-(1-e)**2))
   D=f*(squash+crease*e)+.004*sin(wv)
   X=x+(.387+.018*sin(9*v+seed)+.009*sin(q*19+seed)+.008*sin(wv))*u+.017*sin(seed+v*7)
   Y=y+sg*(q-D*dz+.018*sin(4*u+seed+v*5)+.009*cos(wv*1.5)+.012*u)
   Z=z+.062+h+D*dy+.009*cos(5*u+q*6+seed)+.013*sin(seed+4*u+q*7)*v+.004*sin(12*u-13*q)+.002*sin(wv*3)
   V.append((X,Y,Z))
   if j:
    k=j*N+i;l=j*N+(i+1)%N;F.append((k-N,k,l,l-N) if sg>0 else (l-N,l,k,k-N))
 for i in range(N//2):
  for j in [0,(n-1)*N]:F.append((j+i,j+i+1,j+(N-i-1)%N,j+(N-i)%N))
 mesh('连续翻折棉被',V,F,g,smooth=True)
 for i in [0,N//2]:
  line('被套包边',V[i::N],.0023,g)
 for j in [0,n-1]:
  line('被套封线',V[j*N:j*N+N//2+1],.0019,g)
def drape(s,y,z,W,H,a,seed):
 def uv(u,v):
  t=2*u-1;f=.5+.5*cos(4*t+seed)
  sag=.045*t*t+.032*sin(6*t+seed)
  if v<.28:
   th=pi*v/.28;dx=-.052*cos(th);h=.052*sin(th)
  else:
   m=(v-.28)/.72;dx=.052-.012*sin(3*m)+.035*m*m;h=-H*m*(1-.1*t*t)+sag*m
  dx+=(.017*sin(9*t+seed+v*2)+.011*sin(17*t-3*v)+.005*cos(25*t+v*5))*(.21+v)
  return s*(.793-dx-.046*min(v*3,1)),y+t*W/2+.022*sin(v*5+t)+.027*t*v,z+h+.018*sin(t*3.4+seed)*v
 surface('搭在护栏的毛巾',uv,82,76,a,.003)
 for v in (.913,.927,.98,.995):line('毛巾织带',[uv(i/84,v) for i in range(85)],.0019,white)

wine=fabric('校服外套','691f32')
rust=mat('露底','593a25',.73)
for s in [-1,1]:
 x=s*1.31;f=s*.852
 group('04 • 储物踏步 '+str(s))
 for i in range(5):
  xx=s*(.93+.18*i);z=.316*(i+1)
  box('踏步柜',xx,2.4,z/2,.18,.624,z,oak)
  box('抽屉',xx-s*.091,2.4,z-.158,.012,.61,.286,oak)
  box('踏面',xx,2.4,z,.201,.638,.025,cream,.004)
  box('拉手',xx-s*.105,2.4,z-.055,.036,.09,.025,metal,.006)
  for j in range(23):
   yy=R(-.255,.255);r=R(.002,.012)
   cyl('旧漆',xx-s*(.087+R(-.009,.009)),2.4+yy,z+.01265,r,.0002,rust)
 for idx,y in enumerate([1.068,3.732]):
  bunk=(s<0)==(idx==0)
  group('床架 • '+('左' if s<0 else '右')+('靠门' if idx==0 else '靠阳台'))
  for X in [f,s*1.763]:
   for Y in [y-.99,y+.99]:
    box('方管立柱',X,Y,1.04,.052,.055,2.08,cream,.006)
    box('脚垫',X,Y,.017,.056,.059,.034,dark,.005)
    box('防尘盖',X,Y,2.08,.057,.06,.024,w,.005)
    for h in [1.54,1.62,1.97]:cyl('六角螺栓',X-s*.028,Y,h,.009,.008,metal,.001,(0,pi/2,0))
  for Y in [y-.99,y+.99]:
   for h in [1.84,2.033]:line('床头栏',[(f,Y,h),(s*1.76,Y,h)],.014,cream)
  for h in ([1.64,.345] if bunk else [1.64]):
   g=greens.pop(0)
   for X in [f,s*1.76]:box('承重梁',X,y,h-.054,.047,1.96,.108,cream,.006)
   box('床板',x,y,h-.025,.88,1.96,.048,edge,.003)
   cushion(x,y,h+.054,.9,1.94,.109,g,idx+s,.009)
   sign=1 if idx else -1
   if h<1 or (s<0 and idx==1):
    fold(x,y+sign*.61,h+.109,sign,g,2.17*s+idx+h)
    if h>1:pillow(s,y-sign*.58,h+.194,g,idx+s)
   else:
    pillow(s,y+sign*.691,h+.194,white if idx==0 else g,s+idx)
    slept(x,y-sign*.213,h+.097,sign,g,idx*3.5+s)
  for z,r in [(2.015,.019),(1.905,.011),(1.795,.011)]:
   line('圆管护栏',[(f-s*.058,y+sign*.95,z),(f-s*.058,y-sign*.62,z)],r,cream)
  for t in [-.615,.15,.94]:
   Y=y+sign*t
   line('弯折护栏',[(f,Y,1.55),(f-s*.06,Y,1.731),(f-s*.09,Y,1.89),(f-s*.058,Y,2.015)],.017,cream,True)
  if not bunk:
   box('柜背',s*1.712,y,.819,.035,1.925,1.454,oak)
   for jj in range(4):box('柜内隔断',s*1.305,y-.956+.637*jj,.819,.805,.018,1.454,oak)
   for zz in [.097,.575,1.533]:box('隔板',s*1.301,y,zz,.799,1.925,.019,oak)
   for i in range(6):
    yy=y+(i-2.5)*.319
    for lo,hi in [(.098,.578),(.582,1.532)]:
     box('竖纹柜门',s*.879,yy,(lo+hi)/2,.035,.315,hi-lo,oak,.002)
     hy=yy+(-1 if i%2 else 1)*.118;z=(lo+hi)/2+.048
     line('铝拉手',[(s*.861,hy,z-.066),(s*.83,hy,z-.054),(s*.83,hy,z+.054),(s*.861,hy,z+.066)],.007,metal,True)
     if hi>1 and i%2:cyl('锁芯',s*.858,hy,z-.113,.012,.011,metal,.001,(0,pi/2,0))
     T=old
   for i in range(4):box('柜脚',s*.931,y+(i-1.5)*.6,.049,.06,.034,.098,cream)
  if idx==0 and s<0:drape(-1,1.802,2.013,.334,.682,wine,.54)
  if idx and s>0:drape(1,3.372,2.016,.32,.248,grey,1.84)
  if bunk:
   box('下铺靠板',x,y-sign*.98,.952,.863,.026,1.16,oak,.003)
   for i in range(3):
    box('下铺储物抽屉',s*.889,y+.64*(i-1),.165,.048,.634,.274,oak,.003)
    box('嵌入式扣手',s*.862,y+.64*(i-1),.216,.012,.106,.026,metal,.005)
group('05 • 照明与镜头')
lamp=mat('灯管','fffdf2',glow=14)
for y in [1.23,3.57]:
 for side in [-1,1]:
  box('日光灯端脚',side*.554,y,3.055,.026,.166,.056,w,.004)
  for sgn in [-1,1]:cyl('荧光管金属套',side*.526,y+.05*sgn,3.052,.024,.033,metal,.0015,(0,pi/2,0))
  for j in range(11):box('镇流器散热孔',side*(.391+j*.012),y,3.067,.005,.124,.003,grout,.001)
 box('吸顶灯',0,y,3.11,1.18,.215,.083,w,.018)
 for a in [-.05,.05]:cyl('日光灯',0,y+a,3.052,.023,1.094,lamp,.005,(0,pi/2,0))
 light('日光灯照明',(0,y,3.019),(0,y,0),32 if y<2 else 16,1.086,(.77,.826,1),.108)
light('漫射天光',(0,6.42,1.97),(-.2,3.4,1.26),73,1.65,(.495,.672,1),2.25)
light('门洞天光',(-.2,5.04,1.44),(0,.7,1.06),94,.84,(.61,.763,1),2.1)
light('斜射窗光',(-.82,8.19,3.16),(.31,2.03,.11),1570,.212,(1,.879,.723),.229)
light('洗漱灯',(.89,5.72,2.94),(1.52,5.8,.9),21,.76,(1,.93,.85))
main=camera('01 入口 · 朝阳台',(.066,.699,1.418),(-.087,4.6,1.243),16.85)
rev=camera('02 阳台门 · 朝入口',(-.124,4.328,1.472),(-.045,.2,1.285),16.6)
detail=camera('03 上铺',(-.524,2.07,1.94),(1.19,3.99,1.767),26)

S.view_settings.exposure=-1.79
group('06 • 洗漱台 / 石材与五金')
box('阳台内墙',1.05,4.939,1.56,1.5,.025,3.12,tile)
box('内墙',-1.236,4.933,1.56,1.119,.022,3.12,tile)
T=Matrix.Translation((1.79,5.74,0))@Matrix.Rotation(-pi/2,4,'Z')
stone=mat('人造石','dfcc92',.31,0,25,.16)
china=mat('白瓷','e2e3dc',.23)
mirror=mat('银镜','f6f8fc',.038,1)
box('台底',0,-.31,.649,1.54,.565,.026,stone)
for x in [-.393,.393]:
 def ring(u,v):
  t=u*tau;X=.219*cos(t);Y=.167*sin(t);k=min(.393/max(abs(X),1e-7),(.366 if Y>0 else .244)/max(abs(Y),1e-7))
  return x+X*(1+(k-1)*v),-.366+Y*(1+(k-1)*v),.86
 surface('台面',ring,256,1,stone,0)
 lathe('磨圆孔边',x,-.366,.86,[(.219,0),(.214,-.002),(.211,-.006),(.211,-.033),(.22,-.034)],stone,.167/.219,128)
 lathe('陶瓷盆',x,-.366,.86,[(.233,-.031),(.215,-.035),(.202,-.06),(.17,-.103),(.122,-.138),(.068,-.16),(0,-.161)],china,.77,96)
 cyl('下水盖',x,-.366,.703,.031,.008,steel)
 cyl('排水管',x,-.366,.354,.025,.694,w)
 lathe('龙头',x,-.159,.86,[(.029,0),(.029,.004),(.023,.009),(.02,.155),(.021,.159),(0,.159)],steel)
 cyl('阀盖',x,-.159,1.033,.023,.024,steel)
 box('开关手柄',x,-.198,1.045,.032,.107,.009,steel,.004)
 line('出水弯管',[(x,-.16,.979),(x,-.227,.981),(x,-.285,.973),(x,-.301,.96)],.014,steel,True)
 cyl('起泡器',x,-.302,.954,.013,.012,steel)
box('挡水条',0,-.016,.892,1.569,.031,.068,stone,.005)
box('裙边',0,-.602,.767,1.572,.024,.184,stone,.004)
for x in [-.774,.774]:box('侧边',x,-.3,.767,.024,.60,.184,stone)
box('镜框',-.021,-.025,1.488,.945,.048,.874,metal,.008)
box('镜面',-.021,-.052,1.488,.89,.009,.817,mirror)
cyl('立管',.584,-.085,1.58,.056,3.16,cream)
for z in [.944,.977,1.14,1.16,1.89]:cyl('管箍',.584,-.085,z,.064,.023,cream)
for r,y in [(.048,-.145),(.041,-.167)]:cyl('检查口',.584,y,1.061,r,.03,cream,.003,(pi/2,0,0))
group('07 • 牙具与洗护用品')
mint=mat('薄荷绿','69c69e',.28);aqua=mat('水青','6ccdcc',.25);blue=mat('钴蓝','1853ab',.24);ink=mat('深蓝','13205b',.27);teal=mat('墨蓝','124362',.245);pink=mat('蜜桃','ffae89');grass=mat('翠绿','28b564')
for x,y,r,h,a in [(-.657,-.108,.044,.098,mint),(-.546,-.084,.04,.119,aqua),(-.253,-.192,.051,.107,china)]:
 lathe('漱口杯',x,y,.86,[(0,0),(r*.85,0),(r*.91,.006),(r,h-.002),(r-.001,h),(r-.004,h),(r-.005,h-.004),(r*.84,.009),(0,.009)],a)
 line('杯耳',[(x+r*.94,y,.95),(x+r+.024,y,.944),(x+r+.029,y,.898),(x+r*.9,y,.881)],.006,a,True)
 if a==china:
  for i in range(7):
   t=(i-4)*.177-.4
   for j in range(5):
    if (i+j)%2:box('棋盘格',x+.05*sin(t),y-.05*cos(t),.889+j*.009,.009,.003,.009,dark,.0003,(0,0,t))
for x,y,a,s in [(-.546,-.084,w,-.45),(-.254,-.19,grass,1),(-.648,-.094,w,-.06)]:
 line('牙刷',[(x,y,.875),(x,y,.93),(x+s*.043,y,1.044)],.004,a)
 box('刷头',x+s*.047,y,1.054,.01,.008,.032,a,.003,(0,.35*s,0))
 for j in range(8):box('刷毛',x+s*(.042+.0012*j),y-.007,1.042+j*.0034,.009,.01,.0027,w,.0005)
lathe('牙膏',-.654,-.12,.89,[(.013,0),(.022,.035),(.029,.139),(.03,.143),(0,.143)],w,.41,32,(0,-.425,0))
for j in range(4):box('牙膏印花',-.694-.004*j,-.131,.974+j*.009,.029,.002,.004,pink,.001,(0,-.425,0))
def bottle(x,y,r,h,a,cap,pump=True):
 lathe('洗护瓶',x,y,.86,[(0,0),(.89*r,0),(r,.008),(r,h*.72),(.98*r,h*.8),(.86*r,h*.864),(.44*r,h*.94),(.42*r,h),(0,h)],a,.78)
 cyl('旋盖',x,y,.87+h,.49*r,.024,cap,.003)
 if pump:
  cyl('泵芯',x,y,.894+h,.007,.032,cap)
  box('按压泵',x-.017,y,.909+h,.057,.021,.013,cap,.004)
 for j in range(4):box('背标',x,y-r*.78,.86+h*.53-j*.005,r*(.58 if j%2 else .83),.001,.002,w if a!=w else ink,.0003)
bottle(-.3,-.066,.04,.121,mint,w)
bottle(-.209,-.076,.044,.137,grey,dark)
bottle(-.102,-.068,.057,.219,w,ink)
bottle(.565,-.221,.019,.098,w,dark,False)
lathe('深蓝泵瓶',-.116,-.239,.86,[(0,0),(.035,0),(.036,.006),(.028,.051),(.03,.092),(.04,.132),(.04,.203),(.02,.21),(.02,.231),(.009,.234),(.009,.256),(0,.256)],teal,.83)
box('泵嘴',-.131,-.239,1.118,.063,.022,.014,teal,.004)
for x in [.045,.182]:
 lathe('肥皂盒',x,-.103,.86,[(0,.002),(.064,.002),(.071,.018),(.071,.038),(.067,.038),(.063,.012),(0,.012)],mint,.7)
box('香皂',.18,-.102,.91,.069,.039,.067,pink,.018,(.23,.5,.2))
# detergent
x=.623;y=-.466
lathe('洗衣液',x,y,.86,[(0,0),(.081,0),(.082,.018),(.069,.039),(.068,.152),(.063,.177),(.041,.204),(.025,.212),(0,.212)],blue,.56)
line('瓶把',[(x+.029,y,1.049),(x+.09,y,1.017),(x+.104,y,.964),(x+.095,y,.92),(x+.055,y,.889)],.016,blue,True)
cyl('瓶盖',x,y,1.089,.026,.041,w,.005)
box('商标',x,y-.038,.969,.1,.015,.121,w,.007)
font=b.data.fonts.load('C:/Windows/Fonts/msyhbd.ttc')
label('蓝月亮',x,y-.0465,.987,.031,ink);ob=list(C.objects)[-1];ob.data.font=font
b.context.view_layer.objects.active=ob;ob.select_set(True);b.ops.object.convert(target='MESH');ob.select_set(False);b.data.fonts.remove(font)
label('Bright Care',x,y-.0465,.963,.012,blue)
for i in range(3):box('飘带',x,y-.047,.928+i*.006,.079,.001,.004,[pink,aqua,blue][i],.0003,(0,-.12,0))
group('08 • 毛巾与衣架')
brown=fabric('锈橙','a45629');coffee=fabric('棕色毛圈','907658');moss=fabric('蓝灰毛圈','486468')
line('毛巾杆',[(-.745,-.04,1.86),(-.745,-.54,1.86)],.012,metal)
for i,a in enumerate([coffee,moss,white]):towel(-.696-i*.027,-.144-.142*i,1.85,.233,.644+.04*i,a,pi/2)
line('铁丝衣架',[(.766,-.33,1.772),(.766,-.34,1.805),(.766,-.29,1.804),(.766,-.31,1.729),(.766,-.552,1.62),(.766,-.545,1.59),(.766,-.084,1.59),(.766,-.079,1.621),(.766,-.31,1.729)],.002,metal)
towel(.758,-.337,1.605,.438,.626,grey,pi/2)
towel(.708,-.325,1.603,.361,.36,brown,pi/2)
towel(.669,-.327,1.28,.396,.261,grey,pi/2)
towel(.745,-.556,1.78,.129,.412,coffee,pi/2)
wash=camera('04 双台盆',(-.706,-1.681,1.368),(-.059,-.234,1.026),32.7)
T=old

group('09 • 行李与日用品')
rubber=mat('黑色橡胶','18181a',.59)
group('13 • 右后床 | 黑色斜挎包')
T=Matrix.Translation((.732,2.832,1.052))@Matrix.Rotation(-pi/2+.16,4,'Z')
leather=mat('黑色牛津布','24262a',.48,.09,290,.44)
web=mat('织带','18191c',.62,0,134,.42)
trim=mat('滚边及皮革','121317',.32)
def bulge(u,v):
 x=(u-.5)*.334;z=(v-.5)*.243
 return x,-.066-.032*sin(pi*u)*sin(pi*v)+.006*sin(12*u+4*v)*sin(pi*v)+.004*cos(19*v+8*u),z-.026-.019*sin(u*pi)
box('包身',0,0,0,.351,.139,.299,leather,.032)
surface('弧面副袋',bulge,54,44,leather,.004)
for i in [0,1]:
 line('侧边包条',[bulge(i,j/50) for j in range(51)],.0032,trim)
 line('口袋边线',[bulge(j/50,i) for j in range(51)],.0032,trim)
line('拉链',[(x,y-.002,z) for x,y,z in [bulge(i/70,.953) for i in range(71)]],.0035,trim)
for i in range(66):
 x,y,z=bulge((i+2)/70,.953);box('链齿',x,y-.005,z,.002,.002,.004,leather,.0005)
x,y,z=bulge(.14,.953);box('拉头',x,y-.008,z-.011,.009,.005,.026,metal,.002,(0,.25,0))
line('主袋拉链',[(-.174,0,.075),(-.168,0,.139),(-.135,0,.149),(.136,0,.149),(.168,0,.14),(.174,0,.075)],.0045,trim)
for s in [-1,1]:
 box('背带耳',s*.174,0,.083,.011,.052,.083,web,.003)
 line('日字扣',[(s*.177,y,z) for y,z in [(-.024,.113),(-.024,.157),(.024,.157),(.024,.113),(-.024,.113)]],.003,metal)
# 右侧床头最靠楼梯的立柱
anchor=T.inverted()@Vector((.852,2.742,2.098))
for s in [-1,1]:
 def strip(u,v):
  p=Vector((s*.178,0,.148)).lerp(anchor+Vector((s*.034,0,0)),v)
  p.y-=.039*sin(pi*v);p.x+=.008*sin(4*v)*s
  a=(u-.5)*.041;p.y+=a*cos(1.4*v);p.x+=a*sin(1.4*v)
  return tuple(p)
 surface('斜挎包织带',strip,6,68,web,.003)
 for i in [.08,.92]:line('车缝线',[strip(i,j/64) for j in range(65)],.0007,leather)
def loop(u,v):
 return anchor.x-.034*cos(pi*v)+.04*(u-.5)*cos(pi*v),anchor.y+.006*(u-.5),anchor.z+(.035-.04*(u-.5))*sin(pi*v)
surface('背带挂环',loop,8,38,web,.003)
T=old

for x,y,sg in [(.673,.027,1),(.644,4.768,-1)]:
 box('插座',x,y,.39,.094,.027,.09,w,.005)
 for j in [-1,1]:box('插孔',x+.016*j,y+.014*sg,.41,.005,.002,.016,dark)
 box('充电器',x,y+.044*sg,.374,.049,.068,.039,cream,.006)
 line('充电线',[(x,y+.076*sg,.37),(x-.054,y+.132*sg,.261),(x+.058,y+.148*sg,.103),(x+.113,y+.151*sg,.309),(.809,y+.2*sg,.461)],.0026,rubber,True)
# Slight gathering along the mattress edges
for s,y,h in [(-1,1.068,.345),(1,3.732,.345),(-1,1.068,1.64),(1,3.732,1.64),(-1,3.732,1.64),(1,1.068,1.64)]:
 a=b.data.materials.get('春绿棉布')
 def sheet(u,v):
  q=u*60+sin(25*u)+v*2
  return s*(.856-.017*sin(pi*v)+.006*sin(q)*sin(v*pi)+.006*cos(143*u+v*2)),y-.924+1.848*u,h+.098-.113*v+.021*v*sin(9*u)+.01*v*sin(q*.54)+.003*sin(q)
 surface('床单褶边',sheet,210,15,a,.002)
group('11 • 柜内')
for i,a in enumerate([navy,grey,white,navy]):
 cushion(1.16,1.696,.629+i*.088,.405,.295,.098,a,i,.01)
box('收纳包',1.19,1.69,1.066,.351,.256,.178,grey,.041)
box('收纳包包边',1.19,1.69,1.113,.355,.261,.021,navy,.01)
line('提带',[(1.014,1.622,1.082),(.974,1.654,.982),(.968,1.756,.983),(1.014,1.772,1.081)],.009,rubber,True)
for o in b.data.objects:
 if o.name.startswith('露底'):o.scale.y=R(.46,2.7)
 if o.name.startswith('床单褶边'):o.scale.x=.999

group('12 • 阳台左侧卫生间')
# x faces down the length of the balcony, outward normal toward the washstand
T=Matrix.Translation((-.805,5.575,0))@Matrix.Rotation(pi/2,4,'Z')
enamel=mat('象牙色型材','deded0',.29,.19,63,.09)
gasket=mat('胶条','3d3e3e',.61)
frost=mat('压花磨砂玻璃','a1aeaa',.37,.21,85,.31)
for x0,x1,z0,z1 in [(-.655,-.429,0,3.16),(.429,1.02,0,3.16),(-.429,.429,2.13,3.16)]:
 box('隔墙基底',(x0+x1)/2,.076,(z0+z1)/2,x1-x0,.119,z1-z0,grout)
 for i in range(ceil((x1-x0)/.6)):
  dx=min(.6,x1-x0-i*.6)
  for j in range(ceil((z1-z0)/.3)):
   dz=min(.3,z1-z0-j*.3)
   box('卫生间墙砖',x0+i*.6+dx/2,.009,z0+.3*j+dz/2,dx-.0015,.016,dz-.0017,tile,.001)

for s in [-1,1]:
 box('枣红门套',s*.438,.048,1.088,.071,.162,2.179,red,.005)
 box('压线',s*.466,-.036,1.084,.009,.009,2.168,edge)
box('上框',0,.048,2.144,.935,.162,.068,red,.005)
box('过门石',0,.064,.025,.86,.171,.05,dark)
box('半开推门',-.396,.143,1.076,.396,.03,2.05,cream,.008)
for z in [.27,1.87]:box('推门饰条',-.396,.124,z,.39,.009,.015,red)
line('拉手',[(-.246,.123,.934),(-.246,.077,.956),(-.246,.076,1.097),(-.246,.122,1.126)],.011,metal,True)
group('17 • 卫生间｜2 m 净深')
porc=mat('卫生瓷 · 高温釉','f8f8f4',.157)
joint=mat('勾缝','958e80',.68,0,85,.12)
wetwall=mat('淋浴区 · 珍珠釉砖','e7e2d6',.235,0,13,.13)
wetfloor=mat('防滑砖','cabfaf',.46,0,47,.113)
finish(wetfloor,.44,.083,290,(1,1,1),.00033);finish(wetwall,.265,.07,41,(1,1,1),.000047)
seal=mat('灰白硅胶','cac6bc',.69)
box('卫生间顶板',.15,1.144,3.222,1.68,2.174,.13,w)
box('后墙基层',.15,2.201,1.58,1.674,.085,3.16,joint)
for side in [-1,1]:
 box('侧墙基层',.15+side*.804,1.144,1.58,.078,2.11,3.16,joint)
 for i in range(4):
  for j in range(10):
   box('侧墙面砖',.15+side*.757,.394+i*.5,.158+j*.316,.014,.498,.314,wetwall,.001)
for i in range(3):
 for j in range(10):
  box('后墙釉砖',-.35+i*.5,2.151,.158+.316*j,.498,.014,.314,wetwall,.001)
for x0,x1 in [(-.60,-.429),(.429,.90)]:
 box('门内贴面',(x0+x1)/2,.14,1.58,x1-x0,.008,3.16,wetwall)
box('门楣内侧',0,.14,2.643,.86,.008,1.034,wetwall)
box('门槛下衬',.15,.072,-.025,1.51,.144,.05,wetfloor)
for x0,x1 in [(-.60,-.518),(-.05,.90)]:box('地面垫层',(x0+x1)/2,1.144,-.048,x1-x0,2,.082,joint)
for y0,y1 in [(.144,.837),(1.451,2.144)]:box('地面垫层',-.284,(y0+y1)/2,-.048,.468,y1-y0,.082,joint)
# 半埋式安装。地砖在瓷体边缘断开
for i in range(6):
 for j in range(8):
  xs=[-.60,-.35,-.075,.169,.413,.657,.90];a=xs[i];b1=xs[i+1];c=.144+.25*j;d=c+.25
  cuts=sorted(set([a,b1]+[xx for xx in [-.493,-.075] if a<xx<b1 and c<1.435 and d>.853]))
  for l,r in zip(cuts,cuts[1:]):
   for lo,hi in ([(c,d)] if l<-.493 or r>-.075 or c>=1.435 or d<=.853 else [(c,min(.853,d)),(max(c,1.435),d)]):
    if hi-lo>.003:box('湿区防滑砖',(l+r)/2,(hi+lo)/2,-.018,r-l-.0022,hi-lo-.0022,.036,wetfloor,.0013)
for x in [-.598,.898]:line('墙脚密封',[(x,.144,0),(x,2.144,0)],.004,seal)
line('墙脚密封',[(-.6,2.144,0),(.9,2.144,0)],.004,seal)
group('18 • 蹲便器｜白瓷 590 × 435 mm')
X0=-.284;Y0=1.144
def squircle(a,p):return copysign(abs(a)**p,a)
def contour(rx,ry,z,shift,p,hood=0):
 pts=[]
 for i in range(160):
  a=tau*i/160;xx=squircle(cos(a),p);yy=squircle(sin(a),p)
  pts.append((X0+rx*xx,Y0+shift+ry*yy,z+hood*(max(0,yy)**9)))
 return pts
def stitch(n,rings,a):
 V=[v for row in rings for v in row];F=[]
 for j in range(len(rings)-1):
  for i in range(160):
   k=j*160+i;l=j*160+(i+1)%160;F.append((k,l,l+160,k+160))
 return mesh(n,V,F,a,smooth=True)
rings=[(.218,.295,-.022,0,.125),(.218,.295,.005,0,.125),(.216,.293,.011,0,.125),(.212,.289,.014,0,.125),(.206,.283,.014,0,.125),(.152,.252,.014,0,.30),(.134,.247,.016,0,.47,.012),(.125,.242,.021,0,.60,.053),(.117,.234,.024,0,.68,.073),(.108,.225,.021,0,.69,.074),(.103,.219,.013,0,.70,.067),(.102,.217,-.003,0,.72,.041),(.106,.219,-.013,0,.74,.012),(.107,.215,-.024,0,.74),(.103,.21,-.049,0,.8),(.093,.198,-.073,-.007,.85),(.076,.15,-.105,-.04,.9),(.063,.099,-.125,-.081,.93),(.051,.057,-.137,-.116,1),(.046,.046,-.142,-.12,1),(.043,.043,-.158,-.12,1),(.043,.043,-.22,-.12,1)]
stitch('一体釉面 · 防溅前沿与内膛',[contour(*p) for p in rings],porc)
line('座边嵌缝',contour(.219,.296,.001,0,.125)+[contour(.219,.296,.001,0,.125)[0]],.0023,seal)
cyl('存水弯水面',X0,Y0-.12,-.151,.044,.005,mat('水封','597272',.075,.32))
for s in [-1,1]:
 for i in range(18):
  y=Y0-.207+i*.024
  line('脚踏防滑筋',[(X0+s*(.144+dx),y+.01*dx/.055,.014) for dx in [0,.055]],.0036,porc)
 for j in range(9):
  t=pi*.65*(j/8-.5)
  cyl('冲洗孔',X0+s*.104*abs(cos(t))**.74,Y0+.213*squircle(sin(t),.74),-.014,.003,.004,gasket,.0004,(0,pi/2,0))
# 左侧墙边冲水箱与冲洗管
box('低位冲水箱',-.523,1.461,.824,.143,.353,.346,porc,.031)
box('水箱盖',-.521,1.461,1.004,.154,.365,.031,porc,.012)
cyl('双档按钮',-.514,1.461,1.024,.033,.009,steel)
box('按键分隔',-.514,1.461,1.029,.057,.002,.0015,gasket,.0004)
line('弯管',[(-.516,1.461,.669),(-.516,1.461,.198),(-.511,1.461,.091),(-.451,1.461,.057),(-.312,1.461,.056),(-.284,1.442,.048),(-.284,1.409,.028)],.021,w,True)
for z in [.613,.22]:cyl('冲水管箍',-.516,1.461,z,.024,.034,seal)
cyl('角阀',-.561,1.753,.461,.024,.08,steel,.003,(0,pi/2,0))
line('进水编织管',[(-.526,1.753,.461),(-.47,1.708,.393),(-.477,1.604,.417),(-.509,1.586,.663)],.008,metal,True)
group('19 • 淋浴区｜五金与排水')
box('淋浴地漏',.676,1.929,.001,.131,.131,.004,metal)
for i in range(10):box('滤水格栅',.625+.011*i,1.929,.003,.005,.099,.001,dark,.0005)
for i in range(3):
 for j in range(8*(i+1)):
  a=tau*j/(8*(i+1));r=.014*(i+1)
  cyl('喷嘴',.086+r*cos(a),1.856+r*sin(a)*.507,1.948+r*sin(a)*.862,.0016,.005,cream,.0003,(1.04,0,0))
for z in [1.16,1.54,1.96]:cyl('滑杆扣',.13,2.077,z,.017,.028,metal)
line('花洒卡座',[(.13,2.077,1.828),(.13,2.,1.828),(.069,1.938,1.828)],.017,steel,True)
box('皂架挡边',.13,1.958,1.333,.243,.009,.045,metal)
box('肥皂',.103,2.026,1.342,.104,.061,.046,pink,.017)
box('吸顶灯底',.161,1.19,3.113,.371,.371,.08,enamel,.021)
box('灯罩',.161,1.19,3.067,.343,.343,.024,lamp,.011)
light('卫生间照明',(.161,1.19,3.042),(.09,1.07,.05),50,.338,(1,.956,.885))
for z in [1.86,1.877]:
 line('浴巾架',[(.896,.697,z),(.817,.697,z),(.817,1.363,z),(.896,1.363,z)],.008,metal)
towel(.792,1.044,1.886,.357,.611,moss,pi/2)
for y in [.697,1.363]:cyl('毛巾架固定座',.887,y,1.866,.031,.022,steel,.002,(0,pi/2,0))
inside=camera('09 卫生间 · 进门左侧',(.115,.17,1.236),(.082,1.454,.872),12.75)
pan=camera('10 蹲便器 · 俯视',(.333,.587,1.46),(-.219,1.214,.144),33)


T0=T;T=T@Matrix.Translation((0,1.192,0))
cyl('淋浴杆',.13,.886,1.609,.012,.975,steel)
for z in [1.13,1.99]:cyl('支座',.13,.92,z,.023,.068,metal,.004,(pi/2,0,0))
box('皂架',.13,.844,1.308,.25,.159,.026,metal,.008)
cyl('混水阀',.13,.856,1.008,.027,.235,steel,.005,(0,pi/2,0))
for i in [-1,1]:cyl('进水',.13+i*.08,.903,1.008,.02,.108,steel,.003,(pi/2,0,0))
line('花洒软管',[(.132,.844,.995),(.06,.795,.48),(-.11,.75,.438),(-.159,.728,.954),(.062,.751,1.759)],.008,steel,True)
line('手持花洒',[(.062,.751,1.759),(.075,.745,1.874),(.086,.699,1.949)],.018,metal,True)
cyl('喷头',.086,.687,1.962,.061,.038,steel,.013,(1.04,0,0))
cyl('喷孔板',.086,.668,1.95,.053,.009,dark,.003,(1.04,0,0))
T=T0
group('20 • 阳台｜热水与晾衣')
# grey hot water unit and wall-mounted controller
box('热水器',.746,-.151,1.838,.416,.29,.62,metal,.024)
box('热水器前盖',.746,-.305,1.854,.41,.023,.578,mat('灰白钣金','d2d5d5',.29,.35),.011)
for i in range(6):box('百叶孔',.744,-.319,2.052-i*.014,.24,.003,.004,dark)
box('底盘',.746,-.16,1.538,.411,.284,.046,dark)
for i in range(3):
 x=.62+i*.104
 cyl('接头',x,-.188,1.484,.017,.075,metal)
 line('进水管',[(x,-.188,1.46),(x,-.142,1.404),(x,-.105,.64+i*.093),(.93,-.105,.64+i*.093)],.011,[metal,cream,metal][i],True)
box('计量器',.713,-.166,1.161,.113,.092,.21,cream,.028)
box('液晶',.713,-.216,1.188,.089,.012,.055,mat('液晶屏','90baff',glow=2))
label('42',.713,-.224,1.189,.039,ink)
for i in range(3):cyl('按键',.682+i*.03,-.217,1.122,.009,.009,dark,.001,(pi/2,0,0))
box('灯开关',.527,-.015,1.308,.077,.023,.077,w,.005)
box('翘板',.527,-.029,1.306,.064,.01,.055,w)
line('浴室立管',[(.492,-.069,.04),(.492,-.069,2.398),(-.623,-.069,2.398)],.02,dark)
cyl('晾衣杆',.044,-.38,2.315,.013,1.32,mat('喷塑管','424946',.41,.52),.002,(0,pi/2,0))
for x in [-.585,.673]:line('杆托',[(x,-.38,2.315),(x,-.38,2.422),(x,-.072,2.422),(x,-.072,2.382)],.013,dark)
def hanger(x,y,z,a):
 line('衣架',[(x,y,z+.194),(x+.016,y,z+.217),(x+.039,y,z+.2),(x+.024,y,z+.175),(x,y,z+.138),(x-.077,y,z+.116),(x-.224,y,z+.031),(x-.214,y,z),(x+.223,y,z),(x+.229,y,z+.031),(x+.095,y,z+.11),(x,y,z+.138)],.003,a,True)
hanger(-.301,-.378,2.114,metal);hanger(.071,-.38,2.114,pink);hanger(.368,-.385,2.114,aqua)
def sock(x,y,l,a,i):
 def toe(u,v):
  f=sin(pi*v);t=(u-.5)*.056
  return x+t*(1+.28*f)+.008*sin(5*v+i),y+.018*cos(v*pi)+.005*cos(11*u+v*3)+.008*sin(v*6+i),2.121-l*(1-f)+.008*sin(4*u+v*2)+.017*v
 surface('晾晒棉袜',toe,21,32,a,.003)
 for v in [.94,.967]:line('袜边',[toe(k/18,v) for k in range(19)],.0016,white if i%2 else navy)
for i,a in enumerate([grey,navy,grey,white,grey,white,navy]):sock(.471-.078*i,-.385-(i>=3)*.006,R(.122,.213),a,i)
def polo(u,v):
 a=tau*u;return -.295+.189*cos(a)*(1-.72*exp(-v*21))+.02*v,-.385+(.043+.023*v)*sin(a)+.011*sin(9*a+v*4),2.245-.722*v-.051*abs(cos(a))+.018*sin(6*a+v*4)*v
surface('晾晒藏青短袖',polo,108,49,navy,.003)
for s in [-1,1]:
 def sleeve(u,v):
  a=tau*u;return -.295+s*(.125+.094*v+.063*cos(a)),-.39+.061*sin(a),2.159-.223*v+.028*cos(a)
 surface('短袖袖管',sleeve,48,25,navy,.002)
 for v in [.934,.964]:line('袖口织带',[sleeve(i/48,v) for i in range(49)],.002,w)
line('领口',[polo(i/80,0) for i in range(81)],.011,navy)
for x in [-.34,-.25]:
 mesh('翻领',[(x,-.446,2.23),(x-.048,-.448,2.157),(x+.048,-.451,2.117)],[(0,1,2)],navy)
for j in range(3):cyl('纽扣',-.295,-.445,2.165-.029*j,.005,.006,trim,.001,(pi/2,0,0))
for j in range(2):line('短袖下摆',[polo(k/90,.98-j*.01) for k in range(91)],.001,web)
T=old

box('阳台洗漱区端墙',1.412,6.569,1.58,.785,.072,3.16,tile)
box('地漏',-.321,6.259,.002,.129,.129,.004,metal)
for i in range(9):box('排水槽',-.37+.012*i,6.259,.004,.006,.092,.001,dark)
group('15 • 照片细节')
# 左侧踏步放深色书包
T=Matrix.Translation((-.94,2.39,.325))@Matrix.Rotation(pi/2,4,'Z')
box('黑色书包',0,0,.218,.314,.181,.427,web,.079)
box('前袋',0,-.083,.156,.265,.107,.248,leather,.052)
line('前袋拉链',[(-.111,-.117,.139),(-.101,-.12,.232),(0,-.117,.248),(.107,-.12,.231),(.117,-.12,.142)],.005,trim,True)
line('提带',[(-.057,0,.412),(-.054,0,.46),(.045,0,.462),(.055,0,.409)],.009,web,True)
for i in [-1,1]:
 line('肩带',[(.047*i,.05,.404),(.131*i,.092,.283),(.164*i,.086,.064),(.138*i,.039,.054)],.017,web,True)
T=old
# 洗手台上的牙刷细节、双色标签和洗衣液提手
T=Matrix.Translation((1.79,5.74,0))@Matrix.Rotation(-pi/2,4,'Z')
for i in range(18):
 x=-.114+i*.0021
 box('条形码',x,-.113,.923,.00065+.00038*(i%3),.001,.032,dark,0)
for j in range(3):box('洗发水背贴',-.102,-.113,.961+j*.01,.055,.0016,.006,[pink,blue,grass][j],.0004)
for x,y in [(-.393,-.365),(.393,-.365)]:
 cyl('溢流圈',x,y-.20*.77,.794,.012,.008,steel,.002,(pi/2,0,0))
 cyl('溢流孔',x,y-.197*.77,.794,.008,.009,dark,.001,(pi/2,0,0))
for j in range(3):cyl('管道固定扣',.584,-.085,1.12+j*.49,.058,.009,metal)
for j in range(37):
 t=R(-1.23,1.23);r=R(.0007,.0033)
 cyl('落漆斑',.584+.056*sin(t),-.085-.056*cos(t),R(1.177,1.92),r,r*.4,rust,.0001,(pi/2,0,t))
line('拖把杆',[(-.766,-.585,.026),(-.805,-.549,.97)],.013,edge)
line('挂绳',[(-.805,-.549,.97),(-.818,-.553,1.004),(-.792,-.553,1.006),(-.805,-.549,.97)],.002,dark,True)
T=old
for o in list(b.data.objects):
 if o.name.startswith('墙砖') or o.name.startswith('釉面砖') or o.name.startswith('地砖'):
  o.rotation_euler.y+=R(-.0005,.0005)
 if o.name.startswith('下铺储物抽屉'):o.location.x+=R(-.003,.003)

group('16 • 结构与磨损')
for s in [-1,1]:
 box('顶墙封边',s*1.804,2.4 if s<0 else 3.3,3.079,.018,4.8 if s<0 else 6.6,.162,tile)
 for i in range(5):
  xx=s*(.93+.18*i);z=.316*(i+1)
  for k in range(4):
   px=xx-s*.082;py=2.4+R(-.26,.26);rx=R(.006,.015);ry=R(.017,.063)
   pts=[]
   for j in range(64):
    a=tau*j/64;r=R(.77,1.22)+.126*sin(7*a)
    pts.append((px+rx*cos(a)*r,py+ry*sin(a)*r,z+.01283))
   mesh('脱漆',pts,[tuple(range(64))],rust)
 pass
# 绿床单的收边
for s,y,z in [(-1,1.068,.345),(1,3.732,.345)]:
 for i in range(3):
  xx=s*.853;yy=y-.64+.64*i
  box('抽屉缝',xx,yy,.042,.012,.629,.014,edge,.001)
  for j in [-1,1]:cyl('螺钉',xx,yy+j*.042,.214,.003,.006,steel,.001,(0,pi/2,0))
group('24 • 走廊与入口｜表面')
char=mat('黑金石踢脚','27252a',.235,.09,90,.42)
plaster=mat('墙面乳胶漆','eae9e2',.68,0,3.5,.094)
doorwood=mat('红胡桃门扇','733423',.31,.05,4,.16,(8,4,.67))
casing=mat('门套木蜡油','602619',.285,.035,9,.248,(7,4,.54))
lid=mat('铁灰箱体粉末涂层','afaea9',.345,.31,13,.104)
bak=mat('黑胶木','242223',.37,.12,75,.19)
badge=mat('酒红门牌','601422',.265,.36,51,.13)
gold=mat('旧铜','b89962',.291,.59,88,.226)
ivory=mat('丝印','fffbf1',.34,.12)
pale=mat('值日表','e6dfcb',.64,0,36,.12)
amber=mat('琥珀翻盖','c9923e',.216,.24,7,.29)
halltile=mat('走廊米黄瓷片','ede2c9',.282,0,12.42,.114)
hallfloor=mat('浅色通体砖','ece1cc',.204,0,3.1,.103)
iron=mat('护栏漆','302f2e',.33,.43,170,.22)
burn=mat('边缘磨损','80624b',.55,0,62,.48)
for a,rough,var,sc,vec,k in [(plaster,.695,.112,285,(1,1,1),.00036),(lid,.364,.096,117,(1,1,1),.000101),(char,.221,.09,76,(1,1,1),.000076),(doorwood,.32,.097,40,(13,13,.73),.000093),(casing,.239,.095,41,(8,8,.76),.00009),(hallfloor,.212,.098,17,(1,1,1),.000047),(halltile,.28,.083,29,(1,1,1),.000066)]:finish(a,rough,var,sc,vec,k)
for a in [casing,doorwood,badge,halltile,hallfloor]:
 p=a.node_tree.nodes.get('Principled BSDF');p.inputs['Coat Weight'].default_value=.26;p.inputs['Coat Roughness'].default_value=.19
def ribbon(n,points,y,depth,m,k=0):
 N=len(points)
 V=[(x,y+t*depth/2,z) for t in [-1,1] for x,z in points]
 F=[tuple(range(N)),tuple(reversed(range(N,2*N)))]+[(i,N+i,N+(i+1)%N,(i+1)%N) for i in range(N)]
 return bevel(mesh(n,V,F,m),k)
def screw(x,y,z,r=.004):
 cyl('沉头螺钉',x,y,z,r,.003,steel,.0005,(pi/2,0,0))
 for ang in [pi/4,3*pi/4]:box('螺钉十字槽',x,y-.00152,z,r*1.31,.00024,r*.246,dark,0,(0,ang,0))
serif=b.data.fonts.load('C:/Windows/Fonts/timesbd.ttf')
han=b.data.fonts.load('C:/Windows/Fonts/msyhbd.ttc')
text_objects=[]
def print3(txt,x,y,z,h,a,ft=None,spacing=1):
 o=label(txt,x,y,z,h,a)
 if ft:o.data.font=ft;text_objects.append(o)
 o.data.space_character=spacing
 o.data.extrude=min(.00036,h*.008)
 return o
def number(num):
 # 参考门牌的轮廓和银色回纹
 centerZ=2.307
 poly=[(-.057,-.039),(.057,-.039),(.064,-.035),(.074,-.034),(.087,-.017),(.095,0),(.087,.017),(.074,.034),(.064,.035),(.057,.039),(-.057,.039),(-.064,.035),(-.074,.034),(-.087,.017),(-.095,0),(-.087,-.017),(-.074,-.034),(-.064,-.035)]
 ribbon('门牌底坯',[(x,z+centerZ) for x,z in poly],-.165,.013,badge,.0015)
 for scale in [.91,.865]:
  line('门牌描边',[(x*scale,-.1721,z*scale+centerZ) for x,z in poly+[poly[0]]],.00042,ivory)
 for sign in [-1,1]:
  for d in [-1,1]:
   pts=[(sign*(.056+.017*t+.0038*cos(t*tau*2.5)),-.1724,centerZ+d*(.026-.02*t+.0036*sin(t*tau*2.5))) for t in [i/40 for i in range(41)]]
   line('卷草纹',pts,.00062,ivory)
 print3(str(num),0,-.172,centerZ+.001,.064,ivory,serif,1.17)
def meter(num):
 x=.302
 box('预留嵌槽',x,-.152,2.608,.355,.012,.080,bak,.002)
 box('电表玻璃',x,-.249,2.532,.083,.002,.065,glass,.001).visible_shadow=False
 box('嵌墙电箱',x,-.177,2.425,.367,.084,.422,lid,.004)
 box('电箱阴缝',x,-.220,2.426,.318,.005,.374,bak,.001)
 box('检修门',x,-.225,2.426,.311,.012,.368,lid,.003)
 for sign in [-1,1]:
  for z in [2.316,2.537]:screw(x+.171*sign,-.221,z)
  cyl('表箱合页',x+.155,-.234,2.433+.111*sign,.0055,.048,metal,.001)
 box('电表观察窗',x,-.236,2.531,.101,.015,.082,bak,.005)
 box('表盘',x,-.244,2.532,.079,.002,.062,metal)
 box('液晶底',x,-.246,2.539,.057,.001,.019,matmeter)
 print3(str(10674+num),x,-.247,2.539,.0123,dark)
 cyl('脉冲灯',x-.026,-.246,2.511,.0024,.003,ledred,.0004,(pi/2,0,0))
 box('断路器盖框',x,-.233,2.326,.154,.012,.129,gold,.003)
 box('断路器翻盖',x,-.241,2.326,.143,.009,.116,amber,.002)
 for j in [-1,1]:box('压纹',x,-.246,2.326+.021*j,.143,.002,.0016,gold,.0003)
 box('翻盖小把手',x,-.249,2.271,.063,.008,.005,gold)
 for r,y,a in [(.017,-.234,metal),(.013,-.24,steel),(.006,-.245,dark)]:
  cyl('锁头',x-.113,y,2.435,r,.008,a,.001,(pi/2,0,0))
 box('锁孔',x-.113,-.250,2.435,.002,.001,.009,metal)
 for i in range(13):
  cyl('磨损点',x+R(.113,.17),-.22,2.217+R(0,.013),R(.0006,.0028),.0006,burn,.0001,(pi/2,0,0))
matmeter=mat('表盘液晶','929f91',.237,.17)
ledred=mat('指示红','f04419',glow=2)
def doorway(num):
 global T
 base=T.copy()
 for s in [-1,1]:
  box('门洞包边',s*.465,-.068,1.076,.037,.187,2.152,casing,.003)
  box('门挡条',s*.442,-.076,1.072,.014,.022,2.144,casing,.002)
  # 45 degree mitred casing
  pts=[(.449,0),(.524,0),(.524,2.216),(.449,2.141)]
  ribbon('门套竖边',[(s*x,z) for x,z in (pts if s==1 else pts[::-1])],-.166,.029,casing,.002)
  box('外侧线脚',s*.512,-.182,1.098,.007,.004,2.196,casing,.001)
  if num==310:box('内套',s*.482,.024,1.092,.069,.026,2.184,casing,.004)
 box('门洞上楣',0,-.067,2.154,.931,.178,.035,casing)
 ribbon('门套横档',[(-.449,2.141),(.449,2.141),(.524,2.216),(-.524,2.216)],-.166,.029,casing,.002)
 if num==310:box('屋内门楣',0,.024,2.171,1.03,.026,.063,casing,.003)
 box('门槛',0,-.114,.008,.907,.223,.016,char,.002)
 number(num);meter(num)
 for z in [.235,1.071,1.945]:
  cyl('合页销',-.442,-.017,z,.008,.12,steel)
  box('合页叶片',-.444,-.065,z,.004,.065,.112,gold)
 pivot=obj('310｜绕 Z 轴开关门' if num==310 else '闭门 '+str(num),None,(-.442,-.017,0))
 pivot.empty_display_type='ARROWS';pivot.empty_display_size=.12
 start=len(C.objects)
 T=base@Matrix.Translation((0,-.041,0))
 # 门扇本体采用贯通的观察窗，木纹越过窗台连续
 V=[];F=[]
 for y in [-.0215,.0215]:
  for dx,z1,z2 in [(.44,.021,2.127),(.075,1.476,1.827)]:
   V.extend([(-dx,y,z1),(dx,y,z1),(dx,y,z2),(-dx,y,z2)])
 for i in range(4):
  j=(i+1)%4
  F.extend([(i,j,4+j,4+i),(8+j,8+i,12+i,12+j),(i,i+8,j+8,j),(4+j,12+j,12+i,4+i)])
 bevel(mesh('红棕门扇',V,F,doorwood),.0018)
 for sign in [-1,1]:
  for s in [-1,1]:
   box('观察窗木边',s*.079,sign*.023,1.651,.015,.009,.382,casing,.002)
   box('观察窗压边',s*.069,sign*.011,1.651,.005,.02,.351,gold,.001)
   box('观察窗端边',0,sign*.023,1.651+s*.183,.158,.009,.016,casing,.002)
  box('锁体背板',.356,sign*.026,1.009,.051,.014,.194,metal,.006)
  for z in [.966,1.049]:cyl('执手座',.356,sign*.039,z,.017,.018,steel,.002,(pi/2,0,0))
  box('锁眼',.356,sign*.049,.966,.004,.002,.014,bak)
  line('弯把手',[(.356,sign*.044,1.049),(.356,sign*.082,1.049),(.323,sign*.091,1.049),(.225,sign*.091,1.049)],.011,steel,True)
  for z in [.93,1.09]:screw(.356,sign*.034,z)
 if num==310:
  win=box('窥视玻璃',0,0,1.651,.148,.005,.349,glass,.0004);win.visible_shadow=False
 else:box('闭门雾面玻璃',0,0,1.651,.147,.006,.35,opaque,.001)
 box('门背登记表',0,-.0226,1.364,.223,.0014,.172,pale,.0004)
 print3('宿 舍 值 日 表',0,-.0236,1.424,.016,red,han)
 for j in range(7):box('表格横线',0,-.02361,1.303+j*.017,.194,.0003,.00069,grout,0)
 for j in range(8):box('表格竖线',-.097+j*.027714,-.02361,1.354,.00072,.0003,.102,grout,0)
 for sx in [-1,1]:box('胶带',.093*sx,-.024,1.447,.039,.0004,.015,tape,0,(0,sx*.45,0))
 if num==310:
  box('房门内告示',-.204,.022,1.452,.14,.001,.204,pale,.0004)
  for j in range(12):box('印刷行',-.204,.0228,1.526-j*.011,.105 if j else .061,.0005,.002 if j else .006,red if j==0 else grey,0)
 # assign parent without altering rest transform
 inv=pivot.matrix_world.inverted()
 for child in list(C.objects)[start:]:
  loc=inv@child.matrix_world
  child.parent=pivot;child.matrix_basis=loc
 if num==310:
  pivot.rotation_euler.z=radians(85.5)
  pivot['开门角度']='在物体变换中修改 Z 旋转。0° 关闭，85.5° 打开。'
 T=base
opaque=mat('磨砂观察玻璃','7a8081',.25,.34,39,.13)
tape=mat('旧胶带','d4c29a',.39)
group('25 • 公共走廊｜墙面及地面')
hallL=9.6
center=-1.54
T=old
box('找平层',0,center,-.074,19.26,2.826,.065,grout)
for y in [center+1.316,center-1.316]:box('深色垫层',0,y,-.043,19.2,.21,.014,char,0)
for i in range(32):
 for j in range(4):box('走廊地砖',-9.3+.6*i,center-.9+.6*j,-.0235,.598,.598,.047,hallfloor,.0011)
for y in [center+1.282,center-1.282]:
 for i in range(16):box('黑色波打线',-9+.0+1.2*i,y,-.018,1.198,.163,.036,char,.001)
for s in [1,-1]:
 T=old if s==1 else Matrix.Translation((0,2*center,0))@Matrix.Rotation(pi,4,'Z')
 for bay in range(-2,3):
  xx=bay*3.84
  for left,right,zbase in [(xx-1.92,xx-.48,0),(xx+.48,xx+1.92,0),(xx-.48,xx+.48,2.17)]:
   # 310 使用原房间墙体
   if bay!=0 or s<0:box('墙体',(left+right)/2,-.054,(zbase+3.16)/2,right-left,.158,3.16-zbase,grout,0)
   box('粉刷墙',(left+right)/2,-.141,(3.16+max(zbase,1.892))/2,right-left,.017,3.16-max(zbase,1.892),plaster,0)
   if zbase>0:continue
   for k in range(6):
    for i in range(3):
     width=[.6,.6,.24] if left<xx else [.24,.6,.6]
     dx=width[i]
     box('走廊墙裙',left+sum(width[:i])+dx/2,-.146,.242+.3*k,dx-.00165,.019,.2984,halltile,.0011)
   box('踢脚线',(left+right)/2,-.154,.046,right-left,.04,.092,char,.002)
   box('墙裙上缘',(left+right)/2,-.153,1.894,right-left,.012,.006,seal,.001)
  if bay!=0 or s<0:
   box('闭门暗室',xx,.075,1.205,1.18,.018,2.41,dark,0)
   box('门洞底坎',xx,-.057,-.023,1.012,.25,.05,char)
 for i in range(-2,3):
  col=1.92+3.84*i
  if abs(col)>9.4:continue
  box('构造柱',col,-.212,1.495,.328,.142,2.99,plaster,.002)
  for k in range(6):
   box('柱面砖',col,-.294,.242+.3*k,.339,.023,.298,halltile,.001)
   for u in [-1,1]:box('柱侧贴砖',col+.171*u,-.223,.242+.3*k,.015,.134,.298,halltile,.001)
  box('柱脚石',col,-.231,.048,.366,.19,.096,char,.002)
T=old
for side in [1,-1]:
 for j in range(-2,3):
  num=310+j*2 if side==1 else 309+j*2
  group(('02 • 310｜开门与电表箱' if num==310 else '26 • 邻寝｜'+str(num)+' 闭门'))
  T=Matrix.Translation((j*3.84,0 if side==1 else center*2,0))@Matrix.Rotation(0 if side==1 else pi,4,'Z')
  doorway(num)
T=old
# convert the few printed characters to native mesh data
b.ops.object.select_all(action='DESELECT')
for ob in text_objects:ob.select_set(True)
b.context.view_layer.objects.active=text_objects[0]
b.ops.object.convert(target='MESH')
b.ops.object.select_all(action='DESELECT')
for ft in [han,serif]:
 b.data.fonts.remove(ft,do_unlink=True)
group('27 • 走廊｜吊顶与灯具')
roof=mat('走廊吊顶','dad9d2',.53,0,19,.067)
box('吊顶基层',0,center,3.022,19.29,2.82,.124,bak)
for k in range(128):
 box('条扣板',-9.525+.15*k,center,2.956,.148,2.645,.027,roof,.002)
for side in [-1,1]:
 box('吊顶收口',0,center+side*1.35,2.951,19.21,.082,.101,iron,.004)
for i in range(-2,3):
 x=i*3.84+1.04
 box('灯槽',x,center,2.912,1.246,.319,.067,metal,.009)
 box('漫射罩',x,center,2.868,1.202,.292,.037,lamp,.013)
 for n in [-1,1]:box('端盖',x+n*.603,center,2.883,.025,.318,.059,w)
 light('走廊顶灯',(x,center,2.839),(x,center,.05),[65,167,166,51,122][i+2],1.13,(.735,.825,1) if i%2==0 else (1,.931,.849),.213)
 cyl('感烟探头',x-.87,center,2.927,.064,.034,w)
 cyl('感烟格栅',x-.87,center,2.904,.049,.013,grout)
 cyl('感烟外壳',x-.87,center,2.896,.042,.022,w)
for x in [-7.67,-3.84,0,3.84,7.67]:
 box('顶部边梁',x-1.28,center,2.891,.15,2.812,.18,plaster,.003)
group('28 • 走廊｜端部门禁')
highglow=mat('平台磨砂玻璃','ffcf83',glow=7.6)
signlight=mat('绿光标志','2ea66a',glow=2.2)
for s in [-1,1]:
 T=Matrix.Translation((s*9.45,center,0))@Matrix.Rotation(-pi/2*s,4,'Z')
 box('横梁',0,0,2.789,2.82,.214,.35,plaster,.006)
 for x in [-1.314,1.314]:box('端柱',x,0,1.33,.19,.233,2.67,halltile,.003)
 for x in [-1.213,-.022,.022,1.213]:box('门禁立柱',x,-.02,1.309,.041,.048,2.622,iron,.004)
 for sign in [-1,1]:
  q=sign*.618
  for z in [.061,.179,.938,1.249,2.279,2.532,2.588]:box('铁门横档',q,-.02,z,1.202,.044,.04,iron,.004)
  for j in range(11):cyl('铁栅杆',q+.103*(j-5),-.02,1.236,.011,2.108,iron)
  box('铁门挡板',q,-.016,1.09,1.158,.024,.294,iron)
  for i in range(5):line('圆环花格',[(q+.226*(i-2)+.109*cos(tau*k/48),-.02,2.405+.109*sin(tau*k/48)) for k in range(49)],.009,iron)
  for zz in [.42,1.412,2.041]:cyl('销子',sign*1.21,-.052,zz,.018,.122,iron)
 box('横闩',0,-.059,1.098,.41,.046,.051,bak)
 box('出口灯箱',0,-.134,2.714,.403,.055,.149,bak,.005)
 box('疏散指示',0,-.168,2.714,.372,.015,.12,signlight,.005)
 print3('EXIT',0,-.179,2.716,.077,w)
 # 门禁后走廊尽端高窗和平台
 box('端墙',0,2.014,1.54,3.95,.105,3.08,plaster)
 box('平台墙裙',0,1.949,.557,3.9,.023,1.115,halltile)
 box('平台踢脚',0,1.931,.068,3.9,.029,.136,char)
 for side in [-1,1]:
  q=side*.498
  box('高窗铝框',q,1.887,1.745,.954,.18,1.377,metal,.004)
  box('高窗透光面',q,1.789,1.745,.861,.012,1.295,highglow)
  for zz in [1.192,1.924,2.021]:box('横档',q,1.757,zz,.881,.051,.037,iron)
  box('中挺',q-.192*side,1.757,1.747,.034,.051,1.335,iron)
  light('平台反光',(q,1.715,1.831),(q,-.29,.16),62,.813,(1,.708,.447),1.168)
 box('窗台',0,1.794,1.042,2.092,.37,.048,stone)
 box('平台顶板',0,1.,3.057,3.95,2.34,.122,plaster)
 for j in range(2):
  box('门栓基座',-.1+j*.2,-.065,1.076,.063,.031,.14,iron)
  cyl('门禁锁心',-.1+j*.2,-.086,1.075,.012,.019,steel,.002,(pi/2,0,0))
 box('门外地坪',0,1,-.03,3.95,2.35,.06,hallfloor)
 for x in [-1.78,1.78]:box('内侧段墙',x,1,1.54,.13,2.35,3.08,halltile)
 light('端部反射光',(0,.62,2.89),(0,1.854,1.228),21,1.7,(.711,.871,1))
T=old
group('29 • 走廊镜头')
entrance=camera('08 门头 · 310',(-.11,-1.407,1.72),(.033,-.144,2.277),41)
corridor=camera('12 走廊 · 朝向门禁',(2.59,-2.206,1.51),(-2.04,-.573,1.435),21)
front=camera('13 门外 · 310 入口',(.412,-2.82,1.537),(-.016,.016,1.356),22.3)
returnview=camera('14 走廊 · 反向',(-4.91,-2.16,1.513),(-.38,-1.154,1.388),24)
group('21 • 门口床位｜校服细节')
def sleeve3(u,v):
 a=tau*u
 radius=.086-.037*v+.014*sin(v*pi)+.007*sin(6*a+3*v)+.009*sin(32*v-3*a)*v
 return -.705+.065*v+.023*sin(7*v)+radius*cos(a),1.855+.129*v+radius*sin(a),2.018-.723*v+.045*sin(a)*v+.013*cos(a-v*4)
surface('外套袖子',sleeve3,64,83,navy,.003)
for z in [.939,.971]:
 surface('袖口撞色条纹',lambda u,v:sleeve3(u,z+.013*v),64,3,white,.001)
line('袖口',[sleeve3(i/72,1) for i in range(73)],.003,navy)
line('袖缝',[sleeve3(.66,i/72) for i in range(73)],.0018,wine)
group('22 • 空调及寝室五金')
for j in range(21):
 x=-.642+j*.043
 box('风口导叶',x,4.487,2.774,.002,.043,.033,metal,.0008,(0,0,.25))
for i in range(7):box('回风槽',-.19,4.58+.025*i,3.011,.818,.014,.004,grout,.001)
for i in range(3):cyl('状态灯',.132+.023*i,4.488,2.861,.004,.003,[mint,grout,grout][i],.0004,(pi/2,0,0))
box('机身贴纸',-.59,4.488,2.91,.066,.001,.084,w,.0005)
for i,a in enumerate([grass,mint,aqua,stone,pink]):box('能效标贴',-.601+.0026*i,4.486,2.935-i*.009,.025+i*.005,.001,.006,a,.0002)
for s in [-1,1]:
 for idx,y in enumerate([1.068,3.732]):
  for yy in [y-.935,y+.935]:
   box('床梁连接片',s*.823,yy,1.581,.006,.056,.082,cream,.003)
   for zz in [1.556,1.605]:
    cyl('垫圈',s*.818,yy,zz,.009,.004,metal,.001,(0,pi/2,0))
    cyl('内六角',s*.815,yy,zz,.004,.004,edge,.001,(0,pi/2,0))
  if (s==1 and idx==0) or (s==-1 and idx==1):
   for i in range(3):
    yy=y+.638*(i-1)
    for off in [-.022,.022]:cyl('锁座',s*.858,yy+off,1.017,.008,.006,metal,.001,(0,pi/2,0))
    for j in [-1,1]:
     for z in [.386,1.105]:
      for dz in [-.061,.061]:cyl('拉手底座',s*.859,yy+j*.041,z+dz,.01,.009,metal,.001,(0,pi/2,0))
    box('柜内阴影条',s*.902,yy,1.499,.022,.621,.032,edge)
for x in [-.64,.28]:
 box('门框胶条',x+.021*(1 if x<0 else -1),4.784,1.049,.007,.012,2.065,grout)
for h in [.223,1.079,1.939]:cyl('铝合页',-.618,4.763,h,.012,.092,metal,.003)
for x in [-.54,.188]:box('亮窗扣',x,4.775,2.126,.06,.022,.027,metal,.004)
group('23 • 洗漱区｜台盆与管线')
T=Matrix.Translation((1.79,5.74,0))@Matrix.Rotation(-pi/2,4,'Z')
for x in [-.393,.393]:
 for z in [.636,.581,.397,.095]:cyl('管接头',x,-.366,z,.032,.032,cream,.003)
 cyl('地面管座',x,-.366,.012,.048,.024,cream,.004)
 for i in range(5):cyl('龙头滚花',x,-.302,.951+i*.002,.0137,.001,metal,.0003)
 cyl('混水标识',x,-.18,1.028,.0037,.002,blue,.0003,(pi/2,0,0))
 line('阀门供水软管',[(x,-.162,.635),(x+.06,-.116,.414),(x+.112,-.073,.383),(x+.102,-.042,.451)],.007,metal,True)
 cyl('阀门',x+.102,-.036,.451,.022,.072,steel,.002,(pi/2,0,0))
for x in [-.467,.425]:
 for z in [1.086,1.889]:cyl('镜框螺丝',x,-.059,z,.005,.006,metal,.001,(pi/2,0,0))
for i in range(14):
 a=tau*i/14
 cyl('瓶盖防滑纹',.623+.026*cos(a),-.466+.026*sin(a),1.089,.0009,.032,w,.0004)

# 洗漱台溅水、下水口与龙头饰圈
drop=mat('飞溅水珠','fcfeff',.067)
p=drop.node_tree.nodes.get('Principled BSDF')
p.inputs['Transmission Weight'].default_value=1;p.inputs['IOR'].default_value=1.333
for x in [-.393,.393]:
 for r,z in [(.0298,.8612),(.0231,.8697),(.0188,1.0175)]:
  line('龙头接缝',[(x+r*cos(i*tau/40),-.159+r*sin(i*tau/40),z) for i in range(41)],.00075,gasket)
 for i in range(21):
  a=R(0,tau);r=R(1.018,1.31)
  xx=x+.221*r*cos(a);yy=-.366+.169*r*sin(a)
  if yy>-.242:continue
  sz=R(.00068,.0035)
  droplet=lathe('台面水珠',xx,yy,.8601,[(0,0),(sz,0),(.94*sz,sz*.15),(.52*sz,sz*.29),(0,sz*.35)],drop,R(.71,1.11),16)
  droplet.visible_shadow=False
 cyl('落水外圈',x,-.366,.701,.037,.002,gasket)
 for j in range(6):
  cyl('落水孔',x+.018*cos(j*tau/6),-.366+.018*sin(j*tau/6),.707,.0029,.0008,dark)
for j in range(24):
 xx=R(-.45,.41);zz=R(1.086,1.229)
 r=R(.00054,.00199)
 cast=lathe('镜上水珠',xx,-.05662,zz,[(0,0),(r,0),(.95*r,.23*r),(.6*r,.44*r),(0,.55*r)],drop,R(.89,1.7),12,(pi/2,0,0));cast.visible_shadow=False

line('台面收边',[(-.784,-.613,.856),(.784,-.613,.856)],.0028,stone)
for x in [-.745,.745]:
 line('台下三角支架',[(x,-.558,.634),(x,-.037,.328),(x,-.037,.637),(x,-.558,.637)],.013,metal)
for z in [.12,.55,1.64,2.45]:
 cyl('抱箍',.584,-.085,z,.058,.017,metal)
 box('管卡',.584,-.021,z,.14,.029,.023,metal)
T=old

group('14 • 镜头')
wc=camera('05 左侧卫生间',(1.116,5.908,1.51),(-.805,5.732,1.443),20)
bagcam=camera('06 右后床',(-.526,1.698,1.331),(.989,3.218,1.15),22)
bal=camera('07 阳台门槛',(-.172,4.95,1.475),(.187,6.26,1.32),10)
for ob in list(b.data.objects):
 if ob.type=='LIGHT' and ob.name.startswith(('门洞天光','漫射天光','走道灯')):
  ob.visible_glossy=False;ob.visible_transmission=False;ob.visible_camera=False
 if ob.name=='亮窗':ob.visible_camera=True
 if ob.name.startswith('插座') and ob.location.y>4:ob.location.z+=.01
# 表面精修，坐标以米为单位
def pbr(a):
 return a.node_tree.nodes.get('Principled BSDF')
def nodeset(a):
 tree=a.node_tree
 def new(kind,x,y,caption):
  o=tree.nodes.new('ShaderNode'+kind);o.location=(x,y);o.label=caption
  return o
 return new,tree.links.new,pbr(a)
def factor(a,source,mult,where,name):
 N,L,p=nodeset(a)
 mx=N('MixRGB',*where,name);mx.blend_type='MULTIPLY';mx.inputs[0].default_value=mult
 if p.inputs[0].is_linked:L(p.inputs[0].links[0].from_socket,mx.inputs[1])
 else:mx.inputs[1].default_value=p.inputs[0].default_value
 L(source,mx.inputs[2]);L(mx.outputs[0],p.inputs[0])
def emboss(a,source,strength,depth,where,name):
 N,L,p=nodeset(a)
 d=N('Bump',*where,name);d.inputs['Strength'].default_value=strength;d.inputs['Distance'].default_value=depth
 L(source,d.inputs['Height'])
 if p.inputs['Normal'].is_linked:L(p.inputs['Normal'].links[0].from_socket,d.inputs['Normal'])
 L(d.outputs[0],p.inputs['Normal'])
def patina(a,base,scale,amplitude,high,low,shape,name):
 N,L,p=nodeset(a)
 v=N('TexCoord',-1950,base,name)
 m=N('VectorMath',-1710,base,name);m.operation='MULTIPLY';m.inputs[1].default_value=shape;L(v.outputs['Object'],m.inputs[0])
 n=N('TexNoise',-1470,base,name);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=4.5;n.inputs['Distortion'].default_value=amplitude
 L(m.outputs[0],n.inputs['Vector'])
 ramp=N('ValToRGB',-1150,base,name)
 for e,k,c in zip(ramp.color_ramp.elements,[.33,.669],[low,high]):
  e.position=k;e.color=(*c,1)
 L(n.outputs[0],ramp.inputs[0])
 factor(a,ramp.outputs[0],.8,(-357,base),name)
 return n
def contact(a,scale,amount):
 N,L,p=nodeset(a)
 q=N('AmbientOcclusion',-906,1650,'接缝积尘');q.samples=3;q.inputs['Distance'].default_value=scale
 factor(a,q.outputs['AO'],amount,(-72,1610),'接缝暗部')
def weave(a,pitch,dye):
 N,L,p=nodeset(a)
 tc=N('TexCoord',-1850,-1430,'纱线间距')
 waves=[]
 for i,axis in enumerate(['X','Y','Z']):
  wave=N('TexWave',-1560,-1230-515*i,'经纬线 · '+axis)
  wave.wave_type='BANDS';wave.bands_direction=axis
  wave.inputs['Scale'].default_value=.205/pitch;wave.inputs['Distortion'].default_value=1.36
  wave.inputs['Detail Scale'].default_value=71;wave.inputs['Detail'].default_value=2
  L(tc.outputs['Object'],wave.inputs[0]);waves.append(wave.outputs[0])
 q=N('Math',-1290,-1450,'交织');q.operation='MULTIPLY'
 L(waves[0],q.inputs[0]);L(waves[1],q.inputs[1])
 k=N('Math',-990,-1490,'交织');k.operation='ADD'
 L(q.outputs[0],k.inputs[0]);L(waves[2],k.inputs[1])
 emboss(a,k.outputs[0],.26,pitch*.22,(-258,-1320),'棉线起伏')
 factor(a,k.outputs[0],dye,(-585,-1370),'细纹')
 p.inputs['Sheen Weight'].default_value=.23 if a not in (leather,web) else .078
 p.inputs['Sheen Roughness'].default_value=.55
for a in greens+[grey,white,navy,wine,brown,coffee,moss,web,leather]:
 if a in (leather,web):finish(a,.56,.11,507,(1,1,1),.000086)
 weave(a,.00134 if a in (grey,brown,coffee,moss,web) else .00088,.074)
 patina(a,1150,13,.63,(1.059,1.032,1.02),(.882,.909,.867),(1.8,1,1.3),'洗涤色差')
 contact(a,.065,.222)
for a in (oak,doorwood,casing):
 # 不规则年轮与木孔
 N,L,p=nodeset(a)
 tc=N('TexCoord',-1920,1170,'木材');v=N('VectorMath',-1680,1140,'顺纹');v.operation='MULTIPLY';v.inputs[1].default_value=(1,1,.137)
 L(tc.outputs['Object'],v.inputs[0])
 n=N('TexWave',-1390,1190,'随形木纹')
 n.wave_type='BANDS';n.bands_direction='Y' if a==oak else 'X'
 n.inputs['Scale'].default_value=15 if a==oak else 22
 n.inputs['Distortion'].default_value=16;n.inputs['Detail'].default_value=6;n.inputs['Detail Scale'].default_value=2.1
 L(v.outputs[0],n.inputs[0]);r=N('ValToRGB',-1010,1160,'年轮')
 r.color_ramp.elements[0].color=(.707,.57,.48,1);r.color_ramp.elements[1].color=(1.07,1.043,1.01,1)
 r.color_ramp.elements.new(.164).color=(.944,.891,.81,1);L(n.outputs[0],r.inputs[0])
 factor(a,r.outputs[0],.395 if a==oak else .28,(-631,1140),'年轮色泽')
 emboss(a,n.outputs[0],.23,.000119,(-252,-1220),'漆下的木纹')
 patina(a,-1730,148,.13,(1.051,1.062,1.063),(.862,.808,.75),(4,4,.137),'木孔')
 contact(a,.081,.218)
for a,coat,rough in [(tile,.27,.158),(floor,.31,.116),(halltile,.32,.18),(hallfloor,.41,.113),(cream,.38,.214),(oak,.2,.234),(lid,.21,.28),(porc,.411,.133),(china,.44,.11),(stone,.278,.144),(metal,.165,.175),(wetwall,.266,.183),(trim,.214,.243),(doorwood,.286,.188),(casing,.34,.153),(amber,.56,.088),(badge,.42,.182)]:
 p=pbr(a);p.inputs['Coat Weight'].default_value=coat;p.inputs['Coat Roughness'].default_value=rough
for a in (tile,floor,halltile,hallfloor,wetwall,porc,wetfloor,cream,plaster,grout,stone,china,w,lid,iron):
 contact(a,.056,.28 if a not in (cream,grout,stone) else .366)
for a in [tile,halltile,floor,hallfloor,cream,wetwall,lid]:
 n=patina(a,-1310,77,.44,(1.049,1.046,1.022),(.87,.875,.848),(1.2,1,1),'细颗粒')
 emboss(a,n.outputs[0],.15,.000071,(-144,-1770),'表面细孔')
for a in (mint,aqua,blue,ink,teal,pink,grass,w,enamel,trim,stone,porc,china,mirror,amber):
 finish(a,.302 if a==stone else (.037 if a==mirror else (.167 if a in (porc,china,amber) else .286)),.064 if a!=mirror else .028,34 if a in (mirror,china) else 125,(1,1,1),.000044 if a!=mirror else .000003)
patina(stone,1160,256,.33,(1.114,1.135,1.186),(.72,.63,.58),(1,1,1),'石英砂粒')
vein(stone)
for a in [steel,metal]:
 if 'Anisotropic IOR Level' in pbr(a).inputs:pbr(a).inputs['Anisotropic IOR Level'].default_value=.29
# 表面输出留出连线空间
for a in b.data.materials:
 if a.node_tree and pbr(a):
  pbr(a).location=(248,342)
  a.node_tree.nodes.get('Material Output').location=(615,355)

# 透镜与曝光
for ob in [entrance,detail,bagcam,wash,front,corridor,returnview]:
 dof=ob.data.dof;dof.use_dof=True;dof.aperture_blades=7;dof.aperture_fstop=5.6
 dof.focus_distance={entrance:1.392,detail:2.13,bagcam:1.825,wash:1.509,front:2.831,corridor:3.9,returnview:5.1}[ob]
# 导航视角
for cam in [main,rev,wash,bagcam,wc]:
 cam.data.passepartout_alpha=1
top=camera('11 全室俯视 · 入口在左',(-.517,3.235,8),(-.517,3.235,0),35)
top.rotation_euler=(0,0,pi/2)
top.data.type='ORTHO';top.data.ortho_scale=7.35;top.data.clip_start=5.58
top.data.passepartout_alpha=1
# 用独立集合管理相机，保留单独可编辑的灯具与模型
cams=[main,rev,detail,wash,wc,bagcam,bal,entrance,inside,pan,top,corridor,front,returnview]
group('00 • 相机｜按时间轴第 1–14 帧切换')
for cam in cams:
 for coll in list(cam.users_collection):coll.objects.unlink(cam)
 C.objects.link(cam)
 cam.data.display_size=.18
for ob in b.data.objects:
 if ob.type=='LIGHT':ob.show_in_front=False
S['使用说明']='时间轴第1至14帧切换视角。9 卫生间，10 蹲便器，11 全室俯视，12–14 走廊及门口。'
S['卫生间尺寸']='门内侧到后墙净深 2.00 m，宽约 1.50 m。左侧蹲便器中心距入口 1.00 m。'
S['重建说明']='室内和阳台参照素材重建，未实测。卫生间内部、走廊长度及相邻门号按画面推定。未建阳台外景，不含人物。'
S.render.resolution_x=2560;S.render.resolution_y=1740
S.cycles.samples=320;S.cycles.adaptive_threshold=.009;S.cycles.device='GPU'
S.render.filepath='//310-v4-'
S.camera=main
for i,cam in enumerate(cams):
 marker=S.timeline_markers.new(cam.name,frame=i+1);marker.camera=cam
S.frame_end=14;S.frame_set(1)
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  sp=area.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True;sp.region_3d.view_camera_zoom=6;sp.clip_start=.015;sp.region_3d.view_distance=2.3;sp.region_3d.view_location=(0,2.52,1.37);sp.region_3d.view_rotation=main.rotation_euler.to_quaternion();sp.region_3d.view_perspective='CAMERA'
# 同一模型的昼夜照明，两套场景共用相机和建筑
S.name='310 · 01 日间'
S.world.name='清晨天光'
S['照明']='右上角场景选择器切换日间、夜间。两套灯光共用寝室、走廊及门扇。'
group('30 • 日间｜阳台与室内光源')
sunlit=C
for ob in list(S.objects):
 if ob.type=='LIGHT' and ob.name.startswith(('斜射窗光','漫射天光','门洞天光','洗漱灯','日光灯照明')):
  for coll in list(ob.users_collection):coll.objects.unlink(ob)
  sunlit.objects.link(ob)
evening=S.copy()
evening.use_fake_user=True
evening.name='310 · 02 夜间'
evening.world=S.world.copy()
evening.world.name='夜色'
bg=evening.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.254,.453,.776,1);bg.inputs[1].default_value=.112
evening.collection.children.unlink(sunlit)
local=b.data.collections.new('31 • 夜间｜阳台与室内光源')
evening.collection.children.link(local)
for ob in sunlit.objects:
 if ob.name.startswith('斜射窗光'):continue
 o=ob.copy();o.data=ob.data.copy();local.objects.link(o)
 if ob.name.startswith('漫射天光'):o.data.energy=11
 if ob.name.startswith('门洞天光'):o.data.energy=5
 if ob.name.startswith('洗漱灯'):o.data.energy=46;o.data.color=(.902,.935,1)
 if ob.name.startswith('日光灯照明'):
  o.data.energy=41 if ob.location.y<2 else 62
  o.data.color=(.778,.865,1) if ob.location.y>2 else (.975,.907,.816)
evening.view_settings.exposure=-1.69
evening.render.filepath='//310-night-'
evening.frame_set(1)
assert len(evening.timeline_markers)==14 and '斜射窗光' in S.objects and '斜射窗光' not in evening.objects

b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=dest,compress=True)







