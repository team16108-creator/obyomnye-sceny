# B5 «Зачем силовики приходят толпой?» — объёмная сцена.
# Копия ../scene.py: та же комната, свет, стол, лампа, жалюзи, часы, кружка, ручка.
# Герой куска — настольные латунные весы с двумя чашами на цепочках.
# Образец ../scene.py НЕ меняется, весь новый код здесь.
import bpy,math,random,sys,os,time
from mathutils import Vector,Matrix,Euler
R=random.Random(7);rad=math.radians;pi=math.pi
BASE='.'
for _ in range(4):
    if os.path.isdir(os.path.join(BASE,'tex')):break
    BASE=os.path.join(BASE,'..')
def TX(p):return os.path.join(BASE,'tex',p)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=S.collection
def cl(x,a=0.,b=1.):return max(a,min(b,x))
def ss(a,b,t):x=cl((t-a)/(b-a));return x*x*(3-2*x)
def eo(a,b,t):x=cl((t-a)/(b-a));return 1-(1-x)**3
def ei(a,b,t):x=cl((t-a)/(b-a));return x*x
def mix(a,b,k):return a+(b-a)*k
def mat(n,col,rough=.6,metal=0,noise=0,nscale=20,bump=0,em=None,es=0,coat=0,trans=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=[x for x in N if x.type=='BSDF_PRINCIPLED'][0]
    b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Coat Weight'].default_value=coat
    if em:b.inputs['Emission Color'].default_value=(*em,1);b.inputs['Emission Strength'].default_value=es
    if trans:b.inputs['Transmission Weight'].default_value=trans
    if noise or bump:
        tc=N.new('ShaderNodeTexCoord');t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=nscale;t.inputs['Detail'].default_value=2;L.new(tc.outputs['Object'],t.inputs['Vector'])
        r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.3;r.color_ramp.elements[1].position=.72
        r.color_ramp.elements[0].color=(*[c*(1-noise) for c in col],1);r.color_ramp.elements[1].color=(*[min(1,c*(1+noise)) for c in col],1)
        L.new(t.outputs['Fac'],r.inputs['Fac']);L.new(r.outputs['Color'],b.inputs['Base Color'])
        if bump:
            u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.02;L.new(t.outputs['Fac'],u.inputs['Height']);L.new(u.outputs['Normal'],b.inputs['Normal'])
    return m
def imgmat(n,path,rough=.8,alpha=False):
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=[x for x in N if x.type=='BSDF_PRINCIPLED'][0];i=N.new('ShaderNodeTexImage');i.image=bpy.data.images.load(os.path.abspath(path))
    L.new(i.outputs['Color'],b.inputs['Base Color']);b.inputs['Roughness'].default_value=rough
    if alpha:L.new(i.outputs['Alpha'],b.inputs['Alpha'])
    return m
def wood():
    m=mat('wood',(.075,.029,.013),.70,coat=0);N=m.node_tree.nodes;L=m.node_tree.links;b=[x for x in N if x.type=='BSDF_PRINCIPLED'][0]
    tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.35,3.2,1);t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=2.2;t.inputs['Detail'].default_value=5;t.inputs['Distortion'].default_value=1.1
    r=N.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.33;e[0].color=(.020,.008,.004,1);e[1].position=.7;e[1].color=(.105,.044,.019,1)
    L.new(tc.outputs['Object'],mp.inputs['Vector']);L.new(mp.outputs['Vector'],t.inputs['Vector']);L.new(t.outputs['Fac'],r.inputs['Fac']);L.new(r.outputs['Color'],b.inputs['Base Color'])
    u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=.25;u.inputs['Distance'].default_value=.02;L.new(t.outputs['Fac'],u.inputs['Height']);L.new(u.outputs['Normal'],b.inputs['Normal']);return m
def obj(name,me,m=None,par=None,loc=(0,0,0),rot=(0,0,0),sm=True,bev=0):
    o=bpy.data.objects.new(name,me);C.objects.link(o);o.location=loc;o.rotation_euler=rot
    if par:o.parent=par
    if m and not me.materials:me.materials.append(m)
    if sm:
        for p in me.polygons:p.use_smooth=True
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=3;b.limit_method='ANGLE'
    return o
def E(name,par=None,loc=(0,0,0),rot=(0,0,0)):
    o=bpy.data.objects.new(name,None);C.objects.link(o);o.location=loc;o.rotation_euler=rot;o.parent=par;return o
def prim(fn,**k):
    fn(**k);o=bpy.context.object;me=o.data;bpy.data.objects.remove(o);return me
O=bpy.ops.mesh
def box(n,s,m,par=None,loc=(0,0,0),rot=(0,0,0),bev=.02):
    me=prim(O.primitive_cube_add,size=1);me.transform(Matrix.Diagonal((*s,1)));o=obj(n,me,m,par,loc,rot,True,bev);return o
def cyl(n,r,h,m,par=None,loc=(0,0,0),rot=(0,0,0),r2=None,bev=.01,v=48):
    me=prim(O.primitive_cone_add,vertices=v,radius1=r,radius2=r if r2 is None else r2,depth=h);return obj(n,me,m,par,loc,rot,True,bev)
def sph(n,r,m,par=None,loc=(0,0,0),sc=(1,1,1),rot=(0,0,0)):
    me=prim(O.primitive_uv_sphere_add,segments=40,ring_count=24,radius=r);me.transform(Matrix.Diagonal((*sc,1)));return obj(n,me,m,par,loc,rot)
def tor(n,a,b,m,par=None,loc=(0,0,0),rot=(0,0,0),ms=56,ns=16):
    me=prim(O.primitive_torus_add,major_radius=a,minor_radius=b,major_segments=ms,minor_segments=ns);return obj(n,me,m,par,loc,rot)
def tube(n,pts,r,m,par=None,cyc=False):
    cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=1;cu.bevel_resolution=6;cu.resolution_u=8;cu.use_fill_caps=True;s=cu.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
    for i,p in enumerate(pts):
        q=s.bezier_points[i];q.co=p;q.radius=r[i] if isinstance(r,(list,tuple)) else r;q.handle_left_type=q.handle_right_type='AUTO'
    s.use_cyclic_u=cyc;o=bpy.data.objects.new(n,cu);C.objects.link(o);cu.materials.append(m);o.parent=par;return o
M=dict(card1=mat('c1',(.17,.022,.035),.75,noise=.28,nscale=14,bump=.25),card2=mat('c2',(.50,.34,.15),.8,noise=.16,nscale=25,bump=.25),
 brass=mat('br',(.66,.42,.14),.30,1),black=mat('bk',(.015,.014,.014),.35,coat=.4),
 steel=mat('st',(.5,.5,.5),.25,1),red=mat('re',(.42,.02,.03),.3,coat=.8),cream=mat('cr',(.75,.68,.55),.45),
 handle=mat('ha',(.28,.10,.035),.35,noise=.3,nscale=12,coat=.5),wall=mat('wa',(.048,.028,.020),.92,noise=.2,nscale=1.5),
 bulb=mat('bu',(1,.8,.5),.4,em=(1,.66,.32),es=5),mug=mat('mu',(.10,.13,.14),.3,coat=.6),coffee=mat('co',(.02,.008,.004),.15),
 # --- материалы весов. Круг 2: латунь светлее и глаже, иначе в тёмной комнате не читается
 br2=mat('br2',(.42,.25,.08),.34,1),            # тёмная латунь: станина, ограничители
 coin=mat('cn',(.80,.78,.72),.34,1),            # монеты: светлые, иначе на латуни читаются как дырки
 pan=mat('pn',(.68,.44,.16),.40,1),             # чаша: не зеркало, иначе чернеет
 matt=mat('mt',(.016,.015,.017),.93,0,coat=0),  # матовая чёрная гиря: бликов нет совсем
 edge=mat('ed',(.075,.068,.060),.20,0,coat=1))  # кайма по верхнему ребру гири: ловит контровой
PM=[imgmat(f'pp{i}',TX(f'p{i}.png')) for i in range(4)]
# ---------- комната: та же, что в C2, но фон уведён из-за героя ----------
desk=box('desk',(18,16,.3),wood(),loc=(0,-3.7,-.15),bev=.05)
box('wall',(40,.2,24),M['wall'],loc=(0,9,4),bev=0)
# окно с жалюзи: ушло далеко влево и почти погашено (круг 2, находка 3)
night=mat('ni',(0,0,0),1,em=(.10,.19,.42),es=.22);box('win',(5.4,.05,6),night,loc=(-10.0,8.85,5.2),bev=0)
for i in range(15):box('bl',(5.6,.34,.03),M['black'],loc=(-10.0,8.6,2.4+i*.42),rot=(rad(28),0,0),bev=0)
# пробковая доска: ушла далеко вправо и потемнела (круг 2, находка 3)
cork=mat('ck',(.13,.065,.028),.95,noise=.35,nscale=9);box('cork',(4.2,.1,3.4),cork,loc=(16.8,8.8,4.6),bev=.03)
for i in range(7):box('n',(.62,.03,.8),PM[i%4] if i%3 else M['cream'],loc=(15.3+(i%4)*.95,8.7,5.4-(i//4)*1.35),rot=(0,rad(R.uniform(-9,9)),0),bev=0)
# лампа справа: поднята, её лампочка работает тёплым пятном боке за героем
LP=E('lamp',loc=(4.40,2.60,0),rot=(0,0,rad(30)))
cyl('lb',.62,.12,M['black'],LP,(0,0,.06),bev=.03);tube('la',[(0,0,.1),(.12,0,1.4),(.02,0,2.6),(-.55,-.1,3.25),(-.95,-.2,3.2)],.045,M['brass'],LP)
SH=E('shd',LP,(-1.1,-.23,3.05),(rad(8),rad(22),0))
me=prim(O.primitive_cone_add,vertices=64,radius1=.72,radius2=.2,depth=.75,end_fill_type='NOTHING');sh=obj('sh',me,M['black'],SH);so=sh.modifiers.new('s','SOLIDIFY');so.thickness=.03
bulb=sph('bulb',.17,M['bulb'],SH,(0,0,-.12))
LP.scale=(1.30,1.30,1.30)
def light(kind,n,e,col,loc,rot=(0,0,0),par=None,cam=True,gloss=True,**k):
    l=bpy.data.lights.new(n,kind);l.energy=e;l.color=col;o=bpy.data.objects.new(n,l);C.objects.link(o);o.location=loc;o.rotation_euler=rot;o.parent=par
    for a,b in k.items():setattr(l,a,b)
    o.visible_camera=cam;o.visible_glossy=gloss
    return o
def aim(o,to):o.rotation_euler=(Vector(to)-Vector(o.location)).to_track_quat('-Z','Y').to_euler()
# один свет на весь кусок. Светится герой, комната уходит в темноту (круг 2, находки 2 и 7)
lamp=light('SPOT','LS',1500,(1,.68,.38),(3.30,1.70,4.30),spot_size=rad(120),spot_blend=.55,shadow_soft_size=.28);aim(lamp,(.45,.15,2.00))
key=light('AREA','LK',170,(1,.64,.38),(-3.2,-3.4,5.6),size=3.4,cam=False,gloss=False);aim(key,(0,0,0))
glow=light('AREA','LG',950,(1,.70,.42),(3.90,-2.20,4.60),size=5.5,cam=False);aim(glow,(.20,.15,2.20))   # широкий тёплый отблеск на латуни
glow2=light('AREA','LG2',240,(1,.66,.38),(-3.20,-3.20,2.30),size=2.6,cam=False);aim(glow2,(-.60,.15,1.10))
pool=light('SPOT','LPO',420,(1,.66,.36),(2.60,-1.10,3.20),spot_size=rad(26),spot_blend=.70,shadow_soft_size=.12,cam=False);aim(pool,(1.10,-.25,.02))  # светлое пятно стола под тяжёлой чашей
kick=light('AREA','LKI',300,(1,.74,.46),(2.10,2.60,4.40),size=1.1,cam=False);aim(kick,(1.00,.20,1.00))   # тёплый контровой по верхнему ребру чёрной гири
rim=light('AREA','LR',80,(.42,.58,1),(-2.60,5.40,4.80),size=2.2,cam=False);aim(rim,(0,.15,3.20))
sun=light('SUN','SU',0,(1,.86,.66),(0,0,9),angle=rad(1))
# часы: за кадром слева, дают тёплое пятно в расфокусе
CK=E('clock',loc=(-7.80,5.60,0),rot=(0,0,rad(21)))
cr=.72;cc=(0,0,.95)
cyl('ck',cr,.34,M['red'],CK,cc,(rad(90),0,0),bev=.05,v=80);cyl('cf',cr*.88,.02,M['cream'],CK,(0,-.175,.95),(rad(90),0,0),v=80);tor('cr',cr*.92,.05,M['brass'],CK,(0,-.17,.95),(rad(90),0,0))
for i in range(12):
    a=i*pi/6;l=.13 if i%3==0 else .07;box('tk',(.035 if i%3==0 else .02,.012,l),M['black'],CK,(math.sin(a)*(.55),-.19,.95+math.cos(a)*.55),(0,a,0),bev=0)
for x in(-1,1):
    cyl('lg',.05,.42,M['brass'],CK,(x*.42,0,.2),(0,rad(-x*22),0));sph('be',.26,M['brass'],CK,(x*.4,0,1.72),(1,1,.75),(0,rad(x*28),0))
tube('hn',[(-.32,0,1.9),(0,0,2.12),(.32,0,1.9)],.03,M['brass'],CK)
def hand(n,l,w,y):
    e=E(n,CK,(0,y,.95));box(n+'b',(w,.014,l),M['black'],e,(0,0,l*.42),bev=.004);return e
HM=hand('hm',.52,.035,-.212);HH=hand('hh',.36,.055,-.2);cyl('pin',.045,.03,M['brass'],CK,(0,-.215,.95),(rad(90),0,0))
# кружка и ручка: по краям, фоном
MG=E('mug',loc=(-6.40,3.40,0));me=prim(O.primitive_cylinder_add,vertices=64,radius=.42,depth=.95,end_fill_type='NOTHING');mg=obj('mgb',me,M['mug'],MG,(0,0,.5));q=mg.modifiers.new('s','SOLIDIFY');q.thickness=.05
cyl('mgc',.39,.02,M['coffee'],MG,(0,0,.78));cyl('mgd',.4,.03,M['mug'],MG,(0,0,.03));tor('mgh',.25,.05,M['mug'],MG,(.5,0,.5),(rad(90),0,0))
PN=E('pen',loc=(-5.60,-4.80,.05),rot=(0,0,rad(12)));cyl('pb',.045,1.25,M['black'],PN,rot=(0,rad(90),0));cyl('pt',.045,.16,M['brass'],PN,(.7,0,0),(0,rad(90),0),r2=.008)
# папки: закрытые, по краям стола, фоном
FW,FD=1.95,2.65
def sheetmesh(k,seed):
    r=random.Random(seed);nx,ny=10,14;W,D=FW-.12,FD-.14;v=[];f=[];a,b,c=r.uniform(-.02,.02),r.uniform(0,6),r.uniform(.0,.05)
    for j in range(ny+1):
        for i in range(nx+1):
            u,w=i/nx,j/ny;v.append((u*W,(w-.5)*D,a*math.sin(u*4+b)*math.sin(w*3+b)+c*max(0,u-.82)**1.4*2*(1 if w<.3 else .3)))
    for j in range(ny):
        for i in range(nx):n=j*(nx+1)+i;f.append((n,n+1,n+nx+2,n+nx+1))
    me=bpy.data.meshes.new('sm');me.from_pydata(v,[],f);uv=me.uv_layers.new()
    for l in me.loops:p=v[l.vertex_index];uv.data[l.index].uv=(p[0]/W,p[1]/D+.5)
    me.materials.append(PM[k]);[setattr(p,'use_smooth',True) for p in me.polygons];return me
SM=[sheetmesh(i%4,i) for i in range(6)]
class Folder:
    def __init__(s,n,loc,rot,m,cnt,dz):
        s.root=E(n,loc=loc,rot=(0,0,rot));s.dz=dz;s.cnt=cnt
        box(n+'bk',(FW,FD,.035),m,s.root,(FW/2,0,.018),bev=.012)
        s.sp=box(n+'sp',(.035,FD,1),m,s.root,(0,0,.5),bev=.0)
        s.cov=E(n+'cv',s.root);box(n+'c',(FW+.03,FD+.02,.035),m,s.cov,(FW/2+.01,0,.018),bev=.012)
        box(n+'lb',(.95,.62,.006),M['cream'],s.cov,(FW/2,.35,.039),bev=.0)
        for q in range(3):box(n+'ln',(.6-.12*q,.03,.004),M['black'],s.cov,(FW/2-.05*q,.48-.13*q,.044),bev=0)
        tube(n+'tie',[(FW,-.05,.03),(FW+.18,-.2,-.02),(FW+.22,-.55,-.04)],.014,M['cream'],s.cov)
        s.sh=[]
        for i in range(cnt):
            o=bpy.data.objects.new(n+f's{i}',SM[R.randrange(6)]);C.objects.link(o);o.parent=s.root;s.sh.append(o)
            o.location=(.05+R.uniform(-.02,.03),R.uniform(-.03,.03),.045+i*dz);o.rotation_euler=(0,0,rad(R.gauss(0,1.6)))
    def shut(s,hh):
        s.sp.scale=(1,1,hh);s.sp.location=(0,0,hh/2);s.cov.location=(0,0,hh);s.cov.rotation_euler=(0,0,0)
F1=Folder('A',(-6.55,.95,0),rad(7),M['card1'],14,.0165);F1.shut(.045+14*.0165)
F2=Folder('B',(5.60,.50,0),rad(-11),M['card2'],5,.012);F2.shut(.045+5*.012)

# <<<ЧИСЛА — этот блок читает проверялка кадровки, bpy тут нет
SX,SY=.0,.15          # где стоят весы на столе
ARM=1.58              # половина коромысла
PR=.54                # радиус чаши (круг 2: меньше, иначе герой не влезает крупно)
ZP=3.60               # ось коромысла
H0=.95                # высота чаши в покое, когда весы ровно
PRST=.085             # высота лежащей на столе чаши
CHN=ZP-H0             # длина подвеса от оси до чаши
TH0=math.asin((H0-PRST)/ARM)        # 38,8° — правая чаша легла на стол
TH1=TH0+rad(1.1)                    # 13,32 «…»
TH2=TH0+rad(2.1)                    # 28,27 чёрная гиря села
THX=TH0+rad(3.2)                    # 30,92 коромысло в ограничителе
STOPX=.66
PZ=ZP-STOPX*math.tan(THX)-.055/math.cos(THX)   # верх ограничителя
FBZ=2.00              # поперечина рамы: выше лежащей чаши и ниже цепей
HKZ=-.22              # кольцо крюка ниже конца коромысла
CRAD=.475             # где цепи цепляются за обод
CL=math.sqrt(CRAD**2+(CHN+HKZ)**2)             # натянутая длина одной цепи
CHP=9                 # точек в цепи
GIRA_H=.355           # верх колечка гири: на него ложится чёрная
WANG=(45,135,225,315);WR=.33
WDROP=(9.80,10.22,10.64,11.06)
CNL_P=[(.32*math.cos(rad(a)),.32*math.sin(rad(a))) for a in (40,130,220,310)]
CNR_P=[(.345*math.cos(rad(a)),.345*math.sin(rad(a))) for a in (330,15,60,105,150,195,240,285)]
CNL_D=[(-1.14,-.56),(-1.72,-.80),(-1.34,-.90)]
CNR_D=[(1.58,-.86),(1.18,-.52),(1.86,-.46),(1.40,-.92),(2.02,-.72),(1.02,-.80),(1.70,-.22),(1.26,-.30)]
CNL_T=(5.96,6.28,6.64)
CNR_T=(2.27,5.92,6.12,6.40,6.70,7.02,7.30,7.62)   # 0-я срывается на 2,27 и стучит в 2,57
def theta(t):
    """угол коромысла: >0 — правое плечо вниз"""
    if t<9.60:
        # 2,57 монета сорвалась — качание усилилось; 4,40 «…» — ещё сильнее
        A=rad(1.0)+rad(2.5)*ss(2.57,2.84,t)+rad(3.6)*ss(4.22,4.74,t)+rad(1.8)*(ss(5.85,6.10,t)-ss(7.30,8.80,t))
        return A*(math.sin(t*5.9)*.62+math.sin(t*9.7+1.1)*.38)
    th=rad(.9)*math.sin(t*5.9)*.5*(1-ss(9.60,9.90,t))
    for td in WDROP:th+=TH0*.085*ss(td,td+.17,t)
    th=mix(th,TH0,eo(12.30,12.54,t))
    if t>12.54:th-=rad(.6)*math.exp(-6.5*(t-12.54))*math.sin((t-12.54)*22)
    th=mix(th,TH1,eo(13.30,13.66,t))
    if 13.6<t<20.4:th+=rad(.21)*math.sin(t*12.6)*(1-ss(18.90,19.18,t))
    th=mix(th,TH2,ss(28.22,28.78,t))
    th=mix(th,THX,ss(30.78,31.12,t))
    return th
def rock(t):
    """чаша качается на цепях; пик наклона к (+x,-y) приходится на 23,36"""
    A=rad(.85)+rad(3.6)*(ss(5.85,6.05,t)-ss(7.20,8.60,t))+rad(2.2)*(ss(21.30,22.30,t)-ss(24.60,25.30,t))
    A*=1-.96*ss(18.90,19.18,t)*(1-ss(21.30,21.80,t))
    A*=1-.95*ss(28.90,29.50,t)
    return A*math.sin(2*pi*(t-22.71)/2.6)
def panz(th,sg):
    """высота чаши: sg=+1 правая, -1 левая"""
    hz=ZP-sg*ARM*math.sin(th);return max(PRST,hz-CHN)
def hero_pts(t):
    """мировые точки героя — ими меряют полосу y 500..1240"""
    th=theta(t);c,s=math.cos(th),math.sin(th);d={}
    for tag,sg in(('L',-1),('R',1)):
        hx=SX+sg*ARM*c;hz=ZP-sg*ARM*s;pz=panz(th,sg)
        d['узел-'+tag]=(hx,SY,hz+.065);d['чаша-'+tag]=(hx,SY,pz)
        d['низ-'+tag]=(hx,SY,pz-PRST);d['край-'+tag]=(hx+sg*PR,SY,pz)
    d['верх']=(SX,SY,ZP+.12);d['ноги']=(SX,SY,.0)
    return d
# камера по окнам: (секунда, точка камеры, точка взгляда, фокусное, диафрагма*10)
KAM=[
 (9.60,[(0.00,(-3.60,-11.30,8.60),(-.05,.15,2.51),74,5.0),       # кран от общего плана стола
        (1.30,(-3.00,-11.26,6.70),(-.05,.15,1.99),74,5.0),
        (2.57,(-2.40,-11.23,5.20),(-.05,.15,1.58),74,5.0),
        (5.92,(-1.95,-11.21,4.55),(-.05,.15,1.38),74,5.0),
        (9.00,(-1.80,-11.20,4.40),(-.05,.15,1.34),74,5.0)]),
 (16.10,[(9.60,(-3.59,-12.20,5.37),(-.05,.15,1.11),95,7.0),       # толпа гирь валится в правую чашу
         (12.40,(-3.48,-11.53,5.37),(-.05,.15,1.10),95,7.0),
         (13.50,(-2.92,-9.85,5.38),(-.05,.15,1.08),95,7.0),
         (15.40,(-2.81,-9.65,5.33),(-.05,.15,1.07),95,7.0)]),
 (20.40,[(16.40,(-5.70,-5.30,2.35),(-.05,.15,.64),85,12.),       # проезд снизу вверх вдоль разрыва
         (18.00,(-5.80,-5.40,2.72),(-.05,.15,.92),85,12.),
         (19.90,(-5.84,-5.44,2.85),(-.05,.15,.98),85,12.)]),
 (26.90,[(21.40,(0.60,-4.60,4.10),(-1.00,.12,1.72),95,28.),      # крупно лёгкая чаша
         (23.45,(0.56,-4.56,4.06),(-1.00,.12,1.74),95,28.),
         (24.60,(1.11,-7.19,3.87),(.30,.10,.90),85,20.),
         (26.40,(1.98,-7.47,3.02),(1.00,.10,.42),90,20.)]),
 (99.0,[(27.40,(1.20,-5.40,3.30),(.95,.12,.62),95,14.),          # чёрная гиря опускается
        (29.20,(-0.06,-10.99,5.95),(.35,.15,.74),90,9.0),
        (30.80,(-1.78,-11.80,6.10),(-.02,.15,.90),85,7.0),
        (35.20,(-2.21,-12.11,6.20),(-.05,.15,1.00),85,7.0)]),
]
# ЧИСЛА>>>

# ---------- ВЕСЫ: герой куска ----------
SC=E('scales',loc=(SX,SY,0))
for x in(-1,1):
    for y in(-1,1):cyl('ft',.12,.09,M['br2'],SC,(x*.52,y*.28,.045))
box('pl',(1.48,.86,.28),M['black'],SC,(0,0,.23),bev=.04)
box('pt',(1.28,.74,.045),M['br2'],SC,(0,0,.3925),bev=.012)
cyl('cfb',.36,.24,M['br2'],SC,(0,0,.535),r2=.20,bev=.02)
tor('ccb',.175,.040,M['brass'],SC,(0,0,.74))
cyl('col',.175,ZP-.655,M['brass'],SC,(0,0,.655+(ZP-.655)/2),r2=.115,bev=.02)
# ограничители: поперечина ниже цепей и два штифта под коромысло
box('fb',(1.40,.12,.09),M['br2'],SC,(0,0,FBZ),bev=.02)
for x in(-1,1):cyl('fp',.05,PZ-(FBZ+.05),M['br2'],SC,(x*STOPX,0,(FBZ+.05+PZ)/2),bev=.008)
for y in(-1,1):box('pv',(.24,.085,.40),M['br2'],SC,(0,y*.175,ZP-.02),bev=.02)
cyl('px',.038,.50,M['brass'],SC,(0,0,ZP),(rad(90),0,0))
BM=E('beam',SC,(0,0,ZP))
box('bar',(2*ARM+.30,.115,.09),M['brass'],BM,(0,0,0),bev=.02)
box('bos',(.34,.19,.24),M['brass'],BM,(0,0,.02),bev=.03)
cyl('ndl',.04,.50,M['brass'],BM,(0,0,-.27),(pi,0,0),r2=.010,bev=.006)
for x in(-1,1):sph('knb',.065,M['brass'],BM,(x*ARM,0,0))
def gira(n,m,rr=.17,hh=.26):
    g=E(n)
    cyl(n+'b',rr,hh,m,g,(0,0,hh/2),r2=rr*.86,bev=.02)
    cyl(n+'n',.062,.06,m,g,(0,0,hh+.03))
    tor(n+'r',.058,.020,m,g,(0,0,hh+.075),ms=26,ns=10)
    return g
def chain(n):
    cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=1;cu.bevel_resolution=3;cu.resolution_u=5;cu.use_fill_caps=True
    s=cu.splines.new('BEZIER');s.bezier_points.add(CHP-1)
    for i,q in enumerate(s.bezier_points):q.handle_left_type=q.handle_right_type='AUTO';q.radius=.026 if i%2==0 else .014
    o=bpy.data.objects.new(n,cu);C.objects.link(o);cu.materials.append(M['brass']);return o
def hanger(tag):
    HK=E('hk'+tag)
    tor('hke',.060,.022,M['brass'],HK,(0,0,.02),(rad(90),0,0),ms=26,ns=10)
    cyl('hks',.044,.20,M['brass'],HK,(0,0,-.10))
    tor('hkr',.072,.023,M['brass'],HK,(0,0,HKZ),ms=26,ns=10)
    PA=E('pan'+tag)
    cyl('pd',PR,.045,M['pan'],PA,(0,0,-.0225),bev=.008,v=72)
    tor('prr',PR,.024,M['pan'],PA,(0,0,-.012),ms=72,ns=10)
    cyl('pbs',.13,.032,M['br2'],PA,(0,0,-.055),v=32)
    ch=[chain('ch'+tag+str(i)) for i in range(3)]
    return HK,PA,ch
HKL,PAL,CHL=hanger('L');HKR,PAR,CHR=hanger('R')
def setchain(o,a,b,slack,out):
    a=Vector(a);b=Vector(b);L=max((b-a).length,.01);bw=.60*math.sqrt(max(slack,0.)*L)
    d=(Vector(out).normalized()*.42+Vector((0,0,-1.))).normalized()
    for i,q in enumerate(o.data.splines[0].bezier_points):
        k=i/(CHP-1);q.co=a.lerp(b,k)+d*(bw*math.sin(pi*k))
GL=gira('gl',M['brass'])
GR=[gira('gr0',M['brass'])]+[gira(f'gr{i+1}',M['brass'],.14,.21) for i in range(4)]
# большая матовая чёрная гиря: тёплая кайма по верхнему ребру (круг 2, находка 7)
BW=E('bw')
cyl('bwb',.44,.60,M['matt'],BW,(0,0,.30),r2=.37,bev=.02)
tor('bwe',.435,.028,M['edge'],BW,(0,0,.585),ms=48,ns=10)
cyl('bwn',.066,.09,M['matt'],BW,(0,0,.645))
tor('bwr',.125,.040,M['edge'],BW,(0,0,.695),ms=36,ns=12)
def coin(n):return cyl(n,.115,.028,M['coin'],None,bev=.004,v=28)
CNL=[coin(f'cnl{i}') for i in range(4)]
CNR=[coin(f'cnr{i}') for i in range(8)]
SPIN=[R.uniform(-1,1) for _ in range(16)]
# ---------- камера ----------
cam=bpy.data.cameras.new('cam');CO=bpy.data.objects.new('cam',cam);C.objects.link(CO);S.camera=CO;cam.sensor_fit='HORIZONTAL';cam.dof.use_dof=True
def look(p,to,lens,foc,fs=2.2,shake=0,t=0):
    p=Vector(p)+Vector((math.sin(t*61),math.cos(t*53),math.sin(t*71)))*shake;to=Vector(to);CO.location=p;CO.rotation_euler=(to-p).to_track_quat('-Z','Y').to_euler();cam.lens=lens;cam.dof.focus_distance=(Vector(foc)-p).length;cam.dof.aperture_fstop=fs*.1
def v3(a,b,k):return tuple(mix(x,y,k) for x,y in zip(a,b))
def ckey(t,ks):
    a=ks[0]
    if t<=a[0]:return a[1],a[2],a[3],a[4]
    for b in ks[1:]:
        if t<=b[0]:
            k=ss(a[0],b[0],t);return v3(a[1],b[1],k),v3(a[2],b[2],k),mix(a[3],b[3],k),mix(a[4],b[4],k)
        a=b
    return a[1],a[2],a[3],a[4]
# ---------- движение ----------
def drop(a,b,t0,t1,t,bnc=0.,bt=.24):
    a=Vector(a);b=Vector(b)
    if t<=t0:return a.copy()
    if t<t1:
        u=(t-t0)/(t1-t0);p=a.lerp(b,u);p.z=mix(a.z,b.z,u*u);return p
    if bnc<=0:return b.copy()
    u=(t-t1)/bt
    if u>=2.2:return b.copy()
    return Vector((b.x,b.y,b.z+bnc*math.exp(-1.9*u)*abs(math.sin(pi*u))))
def arc(a,b,t0,t1,t,h):
    a=Vector(a);b=Vector(b)
    if t<=t0:return a.copy()
    u=cl((t-t0)/(t1-t0));p=a.lerp(b,u);p.z=mix(a.z,b.z,u)+4*h*u*(1-u);return p
FAR=Vector((0,0,-90))
def pose(t):
    th=theta(t);rk=rock(t)
    BM.rotation_euler=(0,th,0)
    HM.rotation_euler=(0,.45+t*.05,0);HH.rotation_euler=(0,rad(300),0)
    S.world.color=(0,0,0)
    out={}
    for s,sg in (('L',-1),('R',1)):
        hk=Vector((SX+sg*ARM*math.cos(th),SY,ZP-sg*ARM*math.sin(th)))
        taut=hk.z-CHN
        rest=taut<=PRST
        pz=max(PRST,taut)
        pr_=0. if rest else rk
        out[s]=(hk,Vector((hk.x,SY,pz)),pr_,rest)
    for s,(hk,pc,pr_,rest) in out.items():
        HK=HKL if s=='L' else HKR;PA=PAL if s=='L' else PAR;ch=CHL if s=='L' else CHR
        HK.location=hk;PA.location=pc;PA.rotation_euler=(.8*pr_,pr_,0)
        Rm=Matrix.Rotation(pr_,3,'Y')@Matrix.Rotation(.8*pr_,3,'X')
        top=hk+Vector((0,0,HKZ))
        for i,o in enumerate(ch):
            a=i*2*pi/3+rad(20)
            b=pc+Rm@Vector((CRAD*math.cos(a),CRAD*math.sin(a),0))
            setchain(o,top,b,CL-(b-top).length,(b-top).xy.to_3d())
    def P(s,lx,ly,lz=0.):
        hk,pc,pr_,rest=out[s];Rm=Matrix.Rotation(pr_,3,'Y')@Matrix.Rotation(.8*pr_,3,'X')
        return pc+Rm@Vector((lx,ly,lz))
    def PR_(s):
        hk,pc,pr_,rest=out[s];return (.8*pr_,pr_,0.)
    # --- левая чаша: одна гиря, её сбрасывает на 13,32 ---
    if t<13.32:
        GL.location=P('L',0,0);GL.rotation_euler=PR_('L')
    else:
        a=P('L',0,0);GL.location=arc(a,(-2.02,-1.30,.155),13.32,13.94,t,.56)
        if t>13.94:
            u=cl((t-13.94)/.30);GL.location=Vector((mix(-2.02,-2.16,u),mix(-1.30,-1.36,u),.155))
        k=cl((t-13.32)/.62);GL.rotation_euler=(rad(90)*k*k,0,rad(-28)*k)
    # --- правая чаша: гиря в центре + четыре падают ---
    GR[0].location=P('R',0,0);GR[0].rotation_euler=PR_('R')
    for i in range(4):
        g=GR[i+1];a=rad(WANG[i]);tgt=P('R',WR*math.cos(a),WR*math.sin(a))
        td=WDROP[i];st0=Vector((tgt.x+.10*math.cos(a),tgt.y+.10*math.sin(a),5.6))
        g.location=drop(st0,tgt,td-.34,td,t,.07,.17) if t>=td-.34 else FAR+Vector((i,0,0))
        g.rotation_euler=PR_('R') if t>=td else (rad(9)*math.sin(t*6+i),rad(7)*math.cos(t*5+i),0)
    # --- монеты левой чаши ---
    for i,o in enumerate(CNL):
        lx,ly=CNL_P[i]
        if i<3:
            td=CNL_T[i];a=P('L',lx,ly,.014)
            if t<td:o.location=a;o.rotation_euler=PR_('L')
            else:
                d=CNL_D[i];o.location=drop(a,(d[0],d[1],.011),td,td+.30,t,.05,.15)
                k=cl((t-td)/.34);o.rotation_euler=(SPIN[i]*2.6*k,SPIN[i+1]*2.2*k,SPIN[i]*3.1*k)
        elif i==3 and t>=23.20:
            # «…»: монета сползает по наклону и уезжает на тяжёлую чашу
            a=P('L',lx,ly,.014);b=P('L',.26,-.34,.014)
            sl=ss(23.20,23.36,t);p=a.lerp(b,sl)
            if t<23.36:o.location=p;o.rotation_euler=PR_('L')
            else:
                land=Vector((p.x+.14,SY-.80,.050))
                o.location=drop(p,land,23.36,23.54,t,.06,.13)
                if t>23.62:
                    rl=cl((t-23.62)/1.66);w=P('R',.03,-.34,.014)
                    o.location=Vector((mix(land.x,w.x,rl),mix(land.y,w.y,rl),mix(.050,.011,ei(0,.35,rl))+.05*(1-rl)*abs(math.sin(rl*11)))) if rl<1 else w
                    if rl>=1:o.location=w;o.rotation_euler=PR_('R')
                    else:o.rotation_euler=(rad(84)*(1-ss(.80,.97,rl)),0,-(t-23.62)*7.8)
                else:o.rotation_euler=(rad(84),0,0)
        else:
            o.location=P('L',lx,ly,.014);o.rotation_euler=PR_('L')
    # --- монеты правой чаши. Нулевая срывается на 2,27 и стучит по столу в 2,57 ---
    for i,o in enumerate(CNR):
        lx,ly=CNR_P[i];td=CNR_T[i]
        if i==0:
            e=(lx*1.42,ly*1.42)                     # сползла к самому ободу
            k=ss(2.05,2.27,t);a=P('R',mix(lx,e[0],k),mix(ly,e[1],k),.014)
            if t<td:o.location=a;o.rotation_euler=PR_('R')
            else:
                d=CNR_D[i];o.location=drop(a,(d[0],d[1],.011),td,td+.30,t,.06,.16)
                kk=cl((t-td)/.34);o.rotation_euler=(SPIN[0]*2.8*kk,SPIN[1]*2.4*kk,SPIN[2]*3.2*kk)
            continue
        a=P('R',lx,ly,.014)
        if t<td:o.location=a;o.rotation_euler=PR_('R')
        else:
            d=CNR_D[i];o.location=drop(a,(d[0],d[1],.011),td,td+.30,t,.05,.15)
            k=cl((t-td)/.34);o.rotation_euler=(SPIN[i+5]*2.4*k,SPIN[(i+9)%16]*2.3*k,SPIN[i+5]*3.0*k)
    # --- большая чёрная гиря: опускается ровно, ложится на горку гирь ---
    if t<27.40:BW.location=FAR
    else:
        tgt=P('R',0,0,GIRA_H);BW.location=Vector((tgt.x,tgt.y,mix(tgt.z+2.30,tgt.z,ss(27.40,28.27,t))))
        BW.rotation_euler=PR_('R')
    # --- камера ---
    for tend,ks in KAM:
        if t<tend:
            p,to,f,fs=ckey(t,ks);break
    lp=out['L'][1];rp=out['R'][1]
    if t<9.60:      fo=(SX,SY,.95)                                   # резкость на чашах
    elif t<16.10:   fo=(rp.x,SY,rp.z+.15) if t<13.20 else (lp.x,SY,lp.z)
    elif t<20.40:   fo=(mix(rp.x,lp.x,ss(16.40,18.60,t)),SY,mix(rp.z,lp.z,ss(16.40,18.60,t)))
    elif t<26.90:   fo=(lp.x,SY,lp.z) if t<23.55 else (mix(lp.x,rp.x,ss(23.55,24.90,t)),SY,mix(lp.z,rp.z,ss(23.55,24.90,t)))
    else:           fo=(rp.x,SY,rp.z+.55) if t<29.60 else (SX,SY,.90)
    look(p,to,f,fo,fs,0,t)
S.world=bpy.data.worlds.new('w');S.world.use_nodes=True
for n in S.world.node_tree.nodes:
    if n.type=='BACKGROUND':n.inputs[0].default_value=(.02,.018,.022,1);n.inputs[1].default_value=.18
S.render.engine='CYCLES';cy=S.cycles;cy.device='CPU';cy.use_adaptive_sampling=True;cy.adaptive_threshold=.06;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=2;cy.diffuse_bounces=2;cy.glossy_bounces=2;cy.transmission_bounces=2;cy.caustics_reflective=cy.caustics_refractive=False;cy.sample_clamp_indirect=3
S.render.use_persistent_data=True;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.30
S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=96;S.render.fps=25
def setup(W,H,sp):S.render.resolution_x=W;S.render.resolution_y=H;S.render.resolution_percentage=100;cy.samples=sp
def shot(t,out):
    pose(t);S.render.filepath=os.path.abspath(out);z=time.time();bpy.ops.render.render(write_still=True);return time.time()-z
AL=[o for o in bpy.data.objects if o.type!='LIGHT']
def snap():return {o.name:(tuple(o.location),tuple(o.rotation_euler),tuple(o.scale)) for o in AL}
S.render.motion_blur_shutter=.5
S.render.use_motion_blur=True
def key2(o,a,b,f):
    for i,n in enumerate(('location','rotation_euler','scale')):
        if a[i]!=b[i]:
            setattr(o,n,a[i]);o.keyframe_insert(n,frame=f-.25);setattr(o,n,b[i]);o.keyframe_insert(n,frame=f+.25)
def shotb(fr,out):
    t=fr/25;d=.01
    t0,t1=t-d,t+d
    for o in AL:o.animation_data_clear()
    pose(t0);A=snap();pose(t1);B=snap();pose(t);m=snap()
    big=0
    for o in AL:
        a,b=A[o.name],B[o.name]
        if a!=b:
            if (Vector(a[0])-Vector(b[0])).length>1.2:continue
            key2(o,a,b,fr);big+=1
    S.frame_set(fr);z=time.time();S.render.filepath=os.path.abspath(out);bpy.ops.render.render(write_still=True);return time.time()-z,big
# ---------- проверка полосы y 500..1240 без рендера ----------
def band(t,extra=()):
    """куда в кадре 1080x1920 попадают точки героя на секунде t и сколько он занял полосы"""
    from bpy_extras.object_utils import world_to_camera_view
    W,H=1080,1920
    ox,oy,op=S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage
    S.render.resolution_x=W;S.render.resolution_y=H;S.render.resolution_percentage=100
    for o in AL:o.animation_data_clear()
    pose(t);bpy.context.view_layer.update()
    pts=dict(hero_pts(t))
    pts['стол у весов']=(SX,SY-.9,.02)
    if t>=27.4:pts['чёрная гиря']=tuple(Vector(BW.location)+Vector((0,0,.70)))
    for i in extra:pts[f'монета{i}']=tuple((CNL+CNR)[i].location)
    r={}
    for k,p in pts.items():
        c=world_to_camera_view(S,CO,Vector(p));r[k]=(round(c.x*W),round((1-c.y)*H))
    S.render.resolution_x=ox;S.render.resolution_y=oy;S.render.resolution_percentage=op
    ys=[r[k][1] for k in ('верх','низ-L','низ-R')];xs=[r[k][0] for k in ('край-L','край-R')]
    r['_полоса']=round((max(ys)-min(ys))/7.40,1)      # % от 740 px полосы
    r['_герой']=(min(ys),max(ys));r['_ширина']=(min(xs),max(xs))
    return r
def polosa(*ts):
    """печатает отчёт по полосе на перечисленных секундах"""
    for t in ts:
        r=band(t)
        print(f'{t:6.2f}  герой {r["_герой"][0]:5d}..{r["_герой"][1]:5d}  полоса {r["_полоса"]:5.1f}%  '
              f'ширина {r["_ширина"][0]:5d}..{r["_ширина"][1]:5d}  чашаL {r["чаша-L"]} чашаR {r["чаша-R"]} ноги {r["ноги"][1]}',flush=True)
