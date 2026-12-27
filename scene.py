import bpy,math,random,sys,os,time
from mathutils import Vector,Matrix,Euler
R=random.Random(7);rad=math.radians;pi=math.pi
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
    m=mat('wood',(.09,.035,.016),.38,coat=.25);N=m.node_tree.nodes;L=m.node_tree.links;b=[x for x in N if x.type=='BSDF_PRINCIPLED'][0]
    tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.35,3.2,1);t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=2.2;t.inputs['Detail'].default_value=5;t.inputs['Distortion'].default_value=1.1
    r=N.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.33;e[0].color=(.028,.010,.005,1);e[1].position=.7;e[1].color=(.16,.066,.028,1)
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
def tor(n,a,b,m,par=None,loc=(0,0,0),rot=(0,0,0)):
    me=prim(O.primitive_torus_add,major_radius=a,minor_radius=b,major_segments=56,minor_segments=16);return obj(n,me,m,par,loc,rot)
def tube(n,pts,r,m,par=None,cyc=False):
    cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=1;cu.bevel_resolution=6;cu.resolution_u=8;cu.use_fill_caps=True;s=cu.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
    for i,p in enumerate(pts):
        q=s.bezier_points[i];q.co=p;q.radius=r[i] if isinstance(r,(list,tuple)) else r;q.handle_left_type=q.handle_right_type='AUTO'
    s.use_cyclic_u=cyc;o=bpy.data.objects.new(n,cu);C.objects.link(o);cu.materials.append(m);o.parent=par;return o
M=dict(card1=mat('c1',(.17,.022,.035),.75,noise=.28,nscale=14,bump=.25),card2=mat('c2',(.50,.34,.15),.8,noise=.16,nscale=25,bump=.25),brass=mat('br',(.55,.33,.1),.28,1),black=mat('bk',(.015,.014,.014),.35,coat=.4),
 steel=mat('st',(.5,.5,.5),.25,1),rub=mat('ru',(.012,.012,.013),.7),red=mat('re',(.42,.02,.03),.3,coat=.8),cream=mat('cr',(.75,.68,.55),.45),jean=mat('je',(.03,.055,.13),.85,noise=.3,nscale=60,bump=.2),hood=mat('ho',(.62,.42,.08),.85,noise=.15,nscale=70,bump=.3),
 skin=mat('sk',(.62,.33,.21),.5),shoe=mat('sh',(.8,.78,.74),.5),handle=mat('ha',(.28,.10,.035),.35,noise=.3,nscale=12,coat=.5),wall=mat('wa',(.075,.045,.032),.9,noise=.2,nscale=1.5),glass=mat('gl',(.02,.02,.025),.08,coat=1),
 bulb=mat('bu',(1,.8,.5),.4,em=(1,.66,.32),es=18),head=mat('hd',(1,.9,.7),.2,em=(1,.85,.6),es=14),mug=mat('mu',(.10,.13,.14),.3,coat=.6),coffee=mat('co',(.02,.008,.004),.15),tail=mat('tl',(.5,.02,.02),.3,em=(1,.05,.03),es=3))
PM=[imgmat(f'pp{i}',f'tex/p{i}.png') for i in range(4)]
# комната
desk=box('desk',(18,16,.3),wood(),loc=(0,-3.7,-.15),bev=.05)
box('wall',(40,.2,24),M['wall'],loc=(0,9,4),bev=0)
night=mat('ni',(0,0,0),1,em=(.10,.19,.42),es=.9);box('win',(5.4,.05,6),night,loc=(-3.6,8.85,5.2),bev=0)
for i in range(15):box('bl',(5.6,.34,.03),M['black'],loc=(-3.6,8.6,2.4+i*.42),rot=(rad(28),0,0),bev=0)
cork=mat('ck',(.24,.12,.05),.95,noise=.35,nscale=9);box('cork',(4.2,.1,3.4),cork,loc=(3.2,8.8,4.6),bev=.03)
for i in range(7):box('n',(.62,.03,.8),PM[i%4] if i%3 else M['cream'],loc=(1.7+(i%4)*.95,8.7,5.4-(i//4)*1.35),rot=(0,rad(R.uniform(-9,9)),0),bev=0)
# лампа
LP=E('lamp',loc=(2.55,2.35,0),rot=(0,0,rad(18)))
cyl('lb',.62,.12,M['black'],LP,(0,0,.06),bev=.03);tube('la',[(0,0,.1),(.12,0,1.4),(.02,0,2.6),(-.55,-.1,3.25),(-.95,-.2,3.2)],.045,M['brass'],LP)
SH=E('shd',LP,(-1.1,-.23,3.05),(rad(8),rad(22),0))
me=prim(O.primitive_cone_add,vertices=64,radius1=.72,radius2=.2,depth=.75,end_fill_type='NOTHING');sh=obj('sh',me,M['black'],SH);so=sh.modifiers.new('s','SOLIDIFY');so.thickness=.03
bulb=sph('bulb',.17,M['bulb'],SH,(0,0,-.12))
def light(kind,n,e,col,loc,rot=(0,0,0),par=None,**k):
    l=bpy.data.lights.new(n,kind);l.energy=e;l.color=col;o=bpy.data.objects.new(n,l);C.objects.link(o);o.location=loc;o.rotation_euler=rot;o.parent=par
    for a,b in k.items():setattr(l,a,b)
    return o
def aim(o,to):o.rotation_euler=(Vector(to)-Vector(o.location)).to_track_quat('-Z','Y').to_euler()
lamp=light('SPOT','LS',1500,(1,.68,.38),(1.25,2.0,3.0),spot_size=rad(135),spot_blend=.6,shadow_soft_size=.18);aim(lamp,(0,.1,0))
key=light('AREA','LK',330,(1,.62,.36),(-3.5,-3,6.5),size=3);aim(key,(0,0,0))
key.visible_glossy=False
rim=light('AREA','LR',260,(.38,.55,1),(-4.5,5.5,4.2),size=2.5);aim(rim,(0,0,.4))
sun=light('SUN','SU',0,(1,.86,.66),(0,0,9),angle=rad(1))
# жалюзи для «дней»
BL=E('gobo',loc=(-6.5,6.2,0))
# часы
CK=E('clock',loc=(.18,2.05,0),rot=(0,0,rad(4)))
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
# кружка, ручка
MG=E('mug',loc=(-2.55,1.95,0));me=prim(O.primitive_cylinder_add,vertices=64,radius=.42,depth=.95,end_fill_type='NOTHING');mg=obj('mgb',me,M['mug'],MG,(0,0,.5));q=mg.modifiers.new('s','SOLIDIFY');q.thickness=.05;cyl('mgc',.39,.02,M['coffee'],MG,(0,0,.78));cyl('mgd',.4,.03,M['mug'],MG,(0,0,.03));tor('mgh',.25,.05,M['mug'],MG,(-.5,0,.5),(rad(90),0,0))
PN=E('pen',loc=(-1.75,-1.95,.05),rot=(0,0,rad(12)));cyl('pb',.045,1.25,M['black'],PN,rot=(0,rad(90),0));cyl('pt',.045,.16,M['brass'],PN,(.7,0,0),(0,rad(90),0),r2=.008)
# листы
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
SM=[sheetmesh(i%4,i) for i in range(12)]
class Folder:
    def __init__(s,n,loc,rot,m,cnt,dz):
        s.root=E(n,loc=loc,rot=(0,0,rot));s.base=loc;s.dz=dz;s.cnt=cnt
        box(n+'bk',(FW,FD,.035),m,s.root,(FW/2,0,.018),bev=.012)
        s.sp=box(n+'sp',(.035,FD,1),m,s.root,(0,0,.5),bev=.0)
        s.cov=E(n+'cv',s.root);box(n+'c',(FW+.03,FD+.02,.035),m,s.cov,(FW/2+.01,0,.018),bev=.012)
        # ярлык и тесёмки
        box(n+'lb',(.95,.62,.006),M['cream'],s.cov,(FW/2,.35,.039),bev=.0)
        for q in range(3):box(n+'ln',(.6-.12*q,.03,.004),M['black'],s.cov,(FW/2-.05*q,.48-.13*q,.044),bev=0)
        tube(n+'tie',[(FW,-.05,.03),(FW+.18,-.2,-.02),(FW+.22,-.55,-.04)],.014,M['cream'],s.cov)
        s.sh=[]
        for i in range(cnt):
            o=bpy.data.objects.new(n+f's{i}',SM[R.randrange(12)]);C.objects.link(o);o.parent=s.root;s.sh.append((o,R.uniform(-.05,.1),R.uniform(-.09,.09),rad(R.gauss(0,2.6)),R.uniform(-1,1),R.uniform(-1,1)))
    def pose(s,ang,hh,press=0,pa=0,land=None,t=0):
        """ang: 0 закрыта, 180 открыта; press 0..1 сжатие веером до угла pa"""
        s.sp.scale=(1,1,max(hh,.03));s.sp.location=(0,0,max(hh,.03)/2)
        s.cov.location=(0,0,hh);s.cov.rotation_euler=(0,-rad(ang),0)
        for i,(o,dx,dy,rz,r1,r2) in enumerate(s.sh):
            z=.045+i*s.dz;m=1 if i>12 else .35;k=i/max(1,s.cnt-1)
            zz=mix(z,.045+i*s.dz*.33,press);an=pa*k*press
            p=Vector((.05+dx*m,dy*m,zz));e=[0,-rad(an),rz*m]
            if land:
                u=(t-land[i])/.42
                if u<-1 :p=Vector((0,0,-60))
                elif u<0:
                    q=-u;p+=Vector((r1*2.2*q,(r2*1.2-1.2)*q,4.6*q));e=[r1*1.1*q,e[1]+r2*1.0*q,e[2]+r1*1.4*q]
            o.location=p;o.rotation_euler=e
F1=Folder('A',(-2.28,.1,0),rad(5),M['card1'],84,.0165)
F2=Folder('B',(.42,-.1,0),rad(-6),M['card2'],4,.012)
N0=20
LAND=[-9]*N0+sorted(10.75+(13.35-10.75)*((i+.5)/64)**.85 for i in range(64))
# снимок и печать
PO=E('pol');box('pf',(.92,1.08,.02),M['cream'],PO,(0,0,.01),bev=.006)
pp='tex/mop.png' if os.path.exists('tex/mop.png') else 'tex/p0.png'
me=prim(O.primitive_plane_add,size=1);me.transform(Matrix.Diagonal((.78,.78,1,1)));obj('pi',me,imgmat('pim',pp,.25),PO,(0,.08,.0225))
ST=E('stamp');cyl('s1',.36,.16,M['black'],ST,(0,0,.08),bev=.02);cyl('s2',.3,.12,M['brass'],ST,(0,0,.22));cyl('s3',.12,.55,M['handle'],ST,(0,0,.52),r2=.09);sph('s4',.23,M['handle'],ST,(0,0,.95),(1,1,.95))
me=prim(O.primitive_plane_add,size=.78);MK=obj('mark',me,imgmat('mk','tex/st.png',.6,True))
# мопед
MP=E('moped');BD=E('mb',MP)
WH=[]
for x in(-.62,.62):
    w=E('w',MP,(x,0,.27));WH.append(w);tor('ty',.2,.068,M['rub'],w,rot=(rad(90),0,0));cyl('ri',.15,.05,M['steel'],w,rot=(rad(90),0,0));cyl('hb',.05,.13,M['black'],w,rot=(rad(90),0,0))
    for i in range(5):box('spk',(.03,.07,.26),M['black'],w,rot=(0,i*pi/5,0),bev=.004)
tube('fr',[(.5,0,.82),(.4,0,.5),(.12,0,.36),(-.25,0,.4),(-.5,0,.62)],[.06,.07,.1,.11,.08],M['red'],BD)
tube('ff',[(.47,0,.98),(.56,0,.6),(.62,0,.27)],.032,M['steel'],BD)
sph('ld',.2,M['red'],BD,(.53,0,.72),(.45,1.05,1.25),(0,rad(-14),0));sph('md',.24,M['red'],BD,(.63,0,.43),(1.05,.42,.42));sph('mdr',.27,M['red'],BD,(-.55,0,.5),(1.15,.62,.55))
box('eng',(.3,.2,.2),M['steel'],BD,(-.14,0,.28),bev=.04)
for i in range(4):box('fin',(.32,.22,.015),M['black'],BD,(-.14,0,.22+i*.045),bev=.004)
sph('seat',.3,M['black'],BD,(-.32,0,.7),(1.25,.52,.28));box('rk',(.3,.2,.02),M['steel'],BD,(-.82,0,.66),bev=.005);sph('tl',.05,M['tail'],BD,(-.88,0,.58),(.6,1.3,1))
tube('ex',[(-.1,-.13,.2),(-.45,-.16,.2),(-.85,-.17,.27)],[.03,.045,.055],M['steel'],BD)
tube('hb',[(.36,-.36,1.06),(.42,-.18,1.03),(.46,0,1.0),(.42,.18,1.03),(.36,.36,1.06)],.024,M['steel'],BD)
for y in(-1,1):
    tube('gr',[(.36,y*.36,1.06),(.33,y*.46,1.06)],.034,M['rub'],BD);tube('mr',[(.42,y*.22,1.03),(.44,y*.3,1.26)],.01,M['steel'],BD);sph('mi',.075,M['steel'],BD,(.44,y*.31,1.3),(.3,1.2,.8))
sph('hl',.105,M['steel'],BD,(.58,0,.92));sph('hle',.09,M['head'],BD,(.625,0,.92),(.7,1,1))
hl=light('SPOT','HL',60,(1,.85,.6),(.72,0,.92),(0,rad(-80),0),BD,spot_size=rad(55),spot_blend=.8,shadow_soft_size=.05)
KD=E('kid',BD)
tube('to',[(-.33,0,.76),(-.3,0,1.0),(-.2,0,1.3)],[.17,.19,.13],M['hood'],KD);tube('nk',[(-.2,0,1.3),(-.18,0,1.42)],.075,M['skin'],KD);tor('hd',.12,.055,M['hood'],KD,(-.21,0,1.36),(0,rad(14),0))
box('bp',(.2,.32,.46),M['mug'],KD,(-.52,0,1.07),(0,rad(12),0),bev=.07);box('bp2',(.09,.24,.2),M['black'],KD,(-.64,0,1.0),(0,rad(12),0),bev=.035)
for y in(-1,1):
    tube('ar',[(-.2,y*.16,1.24),(-.02,y*.29,1.05),(.2,y*.33,1.05),(.32,y*.38,1.07)],[.085,.075,.062,.05],M['hood'],KD);sph('hn',.06,M['skin'],KD,(.35,y*.39,1.08))
    tube('lgg',[(-.3,y*.1,.78),(.0,y*.2,.78),(.13,y*.19,.62),(.1,y*.17,.36)],[.1,.09,.078,.062],M['jean'],KD);sph('sho',.09,M['shoe'],KD,(.17,y*.17,.29),(1.55,.78,.68))
hx,hz=-.13,1.6
sph('face',.2,M['skin'],KD,(hx,0,hz));
me=prim(O.primitive_uv_sphere_add,segments=48,ring_count=32,radius=.275);import bmesh
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-.17 or (v.co.x>.1 and abs(v.co.y)<.24 and -.19<v.co.z<.09)],context='VERTS');bm.to_mesh(me);bm.free()
he=obj('helm',me,M['cream'],KD,(hx,0,hz+.02));q=he.modifiers.new('s','SOLIDIFY');q.thickness=.035;q=he.modifiers.new('u','SUBSURF');q.levels=q.render_levels=1
box('vz',(.16,.36,.02),M['red'],KD,(hx+.31,0,hz+.115),(0,rad(12),0),bev=.008)
for y in(-1,1):sph('ey',.03,M['black'],KD,(hx+.187,y*.075,hz+.015),(.6,1,1.25));sph('eg',.009,M['shoe'],KD,(hx+.207,y*.075+.01,hz+.03))
sph('nos',.03,M['skin'],KD,(hx+.205,0,hz-.03));tube('mth',[(hx+.18,-.05,hz-.085),(hx+.19,0,hz-.1),(hx+.18,.05,hz-.085)],.008,M['black'],KD)
for o in MP.children_recursive:
    if o.type=='CURVE':pass
# камера
cam=bpy.data.cameras.new('cam');CO=bpy.data.objects.new('cam',cam);C.objects.link(CO);S.camera=CO;cam.sensor_fit='HORIZONTAL';cam.dof.use_dof=True
def look(p,to,lens,foc,fs=2.2,shake=0,t=0):
    p=Vector(p)+Vector((math.sin(t*61),math.cos(t*53),math.sin(t*71)))*shake;to=Vector(to);CO.location=p;CO.rotation_euler=(to-p).to_track_quat('-Z','Y').to_euler();cam.lens=lens;cam.dof.focus_distance=(Vector(foc)-p).length;cam.dof.aperture_fstop=fs*.1
def v3(a,b,k):return tuple(mix(x,y,k) for x,y in zip(a,b))
WC,WT=(0,-7.4,6.9),(.0,.0,-.25)
def pose(t):
    far=(0,0,-80);PO.location=ST.location=MK.location=MP.location=far
    S.world.color=(0,0,0)
    on=1.
    s_e=0
    # папки по умолчанию
    HM.rotation_euler=(0,t*.1,0);HH.rotation_euler=(0,rad(300),0)
    if t<16.04:
        d1=8.68;d2=9.02
        on=0 if t<8.32 else (.55 if t<8.38 else(.2 if t<8.44 else 1))
        def drop(d):
            u=t-(d-.2)
            return 5.5*(1-cl(u/.2)**2)+(.10*math.sin(pi*cl((t-d)/.13)) if t>d else 0)
        F1.root.location=(-2.28,.1,drop(d1));F2.root.location=(.42,-.1,drop(d2))
        sh=.05*math.exp(-9*(t-d1))*(t>=d1)+.025*math.exp(-9*(t-d2))*(t>=d2)
        op=ss(9.95,10.6,t)*172
        h0=.045+N0*.0165
        hh=mix(h0,.04,ss(9.95,10.6,t));ang=op;press=0;pa=0
        # попытки закрыть
        def attempt(a,b,c,d):
            return ss(a,b,t)*(1-eo(c,d,t))
        k1=attempt(13.55,14.12,14.55,14.8);k2=attempt(14.82,15.12,15.48,15.75)
        k=max(k1,k2);tr=math.sin(t*75)*.6*(k>.97)
        if k>0:
            ang=mix(172,34+tr,k);hh=mix(.04,.42,k);press=ss(.62,1,k);pa=31+tr
        F1.pose(ang,hh,press,pa,LAND,t)
        # верхние листы вылетают при пружине
        for j,i in enumerate(range(72,84)):
            o=F1.sh[i][0];a=15.5
            if t>a:
                u=t-a;r1,r2=F1.sh[i][4],F1.sh[i][5];vx,vy,vz=1.5+r1*2.6,-.2+r2*1.6,2.5+1.0*abs(r2)
                p0=Vector((.1,0,1.0+j*.016));z=p0.z+vz*u-5.5*u*u
                o.location=(p0.x+vx*u,p0.y+vy*u,max(z,.05+j*.012));q=min(u,.62);o.rotation_euler=(r1*2.6*q*(z>.1 or 0),r2*2.4*q*(z>.1 or 0),r1*2*q)
        F2.pose(0,.095)
        # дни
        w=ss(10.6,10.95,t)*(1-ss(13.1,13.45,t));ph=((t-10.6)*2.15)%1.
        s_e=w*max(0,math.sin(pi*ph))**.8*7.5;sun.rotation_euler=Euler((rad(-52),rad(mix(62,-62,ph)),0));spin=(cl(t,10.6,13.4)-10.6)
        HM.rotation_euler=(0,spin*17,0);HH.rotation_euler=(0,rad(300)+spin*5,0)
        on*=mix(1,.35,w*max(0,math.sin(pi*ph)))
        a=ss(9.45,10.7,t);b=ss(10.5,13.6,t);z=ss(13.4,15.0,t)
        p=v3(WC,(-1.0,-5.6,4.5),a);p=v3(p,(-.2,-5.7,3.9),b);p=v3(p,(.1,-5.2,3.2),z)
        to=v3(WT,(-1.35,.1,-.25),a);to=v3(to,(-1.25,.1,.15),b)
        look(p,to,mix(mix(63,58,a),53,b),(mix(0,-1.3,a),-.6,.5),2.6,sh+.012*(k>.97),t)
    elif t<18.02:
        F1.root.location=(-2.28,.1,0);F2.root.location=(.42,-.1,0)
        F1.pose(172,.04,0,0)
        o2=eo(16.06,16.4,t)*176;F2.pose(o2,.05)
        u=t-16.22;k=eo(0,1.05,u)
        if u>0:
            # дуга из папки к камере
            P0,P1,P2=Vector((1.55,.75,.1)),Vector((1.25,-1.25,.02)),Vector((-.05,-1.78,0));pos=P0*(1-k)**2+P1*2*k*(1-k)+P2*k*k;dr=(P1-P0)*2*(1-k)+(P2-P1)*2*k
            hop=.55*math.sin(pi*cl(u/.42));zz=max(0,.09*(1-ss(.35,.5,k)))+hop
            stop=max(0,u-.85);yaw=math.atan2(dr.y,dr.x)+.35*ss(.55,1.,u)
            sc=eo(-.05,.22,u);MP.scale=(sc,)*3;MP.location=(pos.x,pos.y,zz);MP.rotation_euler=(rad(-13)*math.sin(pi*cl((u-.15)/.95)),0,yaw)
            BD.rotation_euler=(0,-.3*math.sin(pi*cl(u/.42))+.13*math.exp(-6*stop)*math.sin(stop*17)*(stop>0),0);BD.location=(0,0,.012*math.sin(t*95))
            KD.rotation_euler=(0,.10*math.sin(cl(u/.9)*pi*2),0)
            for w in WH:w.rotation_euler=(0,k*16,0)
        a=ss(16.04,17.5,t);look(v3((1.9,-6.2,2.7),(-.75,-6.0,1.75),a),v3((1.1,.2,.45),(.0,-1.6,.42),a),mix(54,62,a),((MP.location.x+.05,MP.location.y-.12,.8) if u>0 else (1.4,.2,.4)),6.5)
    else:
        F1.root.location=(-2.28,.1,0);F2.root.location=(.42,-.1,0)
        F1.pose(172,.04,0,0)
        cl2=ss(23.0,23.26,t);cl2=cl2*cl2
        F2.pose(176*(1-cl2),mix(.05,.095,cl2)+(.03*math.exp(-14*(t-23.26))*math.sin((t-23.26)*60) if t>23.26 else 0))
        HM.rotation_euler=(0,ss(20.2,21.15,t)*2*pi,0);HH.rotation_euler=(0,rad(300)+ss(20.2,21.15,t)*rad(30),0)
        rz=rad(-6);B=Matrix.Translation((.42,-.1,0))@Matrix.Rotation(rz,4,'Z')
        def put(o,x,y,z,r=0):o.matrix_world=B@Matrix.Translation((x,y,z))@Matrix.Rotation(r,4,'Z')
        d=21.3;u=cl((t-(d-.22))/.22)
        if t>d-.24 and t<23.2:
            put(PO,.62,.55,.098+3.5*(1-u*u),rad(8)+(1-u)*.8)
        dd=22.27;up=eo(22.42,22.75,t);dn=cl((t-(dd-.3))/.3)**2
        if dd-.32<t<23.0:put(ST,1.32+up*1.8,-.62-up*.6,.1+3.2*(1-dn)+up*2.6,0)
        if dd<=t<23.2:put(MK,1.32,-.62,.104,0)
        sh=.03*math.exp(-10*(t-dd))*(t>=dd)+.03*math.exp(-10*(t-23.26))*(t>=23.26)+.012*math.exp(-10*(t-d))*(t>=d)
        a=ss(20.1,21.6,t);b=ss(23.3,24.5,t)
        p=v3((1.0,-5.2,2.7),(1.2,-5.2,4.7),a);to=v3((.55,1.3,.45),(1.25,.0,-.2),a);p=v3(p,(0,-7.6,6.2),b);to=v3(to,(-.05,.1,-.05),b)
        look(p,to,mix(mix(62,72,a),60,b),v3(v3((.18,1.85,.95),(1.3,-.2,.1),a),(0,-.3,.3),b),2.4,sh,t)
    lamp.data.energy=1500*on;M['bulb'].node_tree.nodes[0].inputs  # noqa
    for n in M['bulb'].node_tree.nodes:
        if n.type=='BSDF_PRINCIPLED':n.inputs['Emission Strength'].default_value=18*on
    key.data.energy=(900 if 16.04<=t<18.02 else 360)*(.12+.88*on);rim.data.energy=260+130*s_e;dd_=min(1,s_e/6)
    for n in night.node_tree.nodes:
        if n.type=='BSDF_PRINCIPLED':n.inputs['Emission Color'].default_value=(mix(.10,1,dd_),mix(.19,.86,dd_),mix(.42,.62,dd_),1);n.inputs['Emission Strength'].default_value=mix(.9,2.6,dd_)
    sun.data.energy=s_e
S.world=bpy.data.worlds.new('w');S.world.use_nodes=True
for n in S.world.node_tree.nodes:
    if n.type=='BACKGROUND':n.inputs[0].default_value=(.02,.018,.022,1);n.inputs[1].default_value=.6
S.render.engine='CYCLES';cy=S.cycles;cy.device='CPU';cy.use_adaptive_sampling=True;cy.adaptive_threshold=.06;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=2;cy.diffuse_bounces=2;cy.glossy_bounces=1;cy.transmission_bounces=2;cy.caustics_reflective=cy.caustics_refractive=False;cy.sample_clamp_indirect=3
S.render.use_persistent_data=True;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.35
S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=96;S.render.fps=25
def setup(W,H,sp):S.render.resolution_x=W;S.render.resolution_y=H;S.render.resolution_percentage=100;cy.samples=sp
def shot(t,out):
    pose(t);S.render.filepath=os.path.abspath(out);z=time.time();bpy.ops.render.render(write_still=True);return time.time()-z

AL=[o for o in bpy.data.objects if o.type!='LIGHT' or o.name=='HL']
def snap():return {o.name:(tuple(o.location),tuple(o.rotation_euler),tuple(o.scale)) for o in AL}
S.render.motion_blur_shutter=.5
S.render.use_motion_blur=True
def key2(o,a,b,f):
    for i,n in enumerate(('location','rotation_euler','scale')):
        if a[i]!=b[i]:
            setattr(o,n,a[i]);o.keyframe_insert(n,frame=f-.25);setattr(o,n,b[i]);o.keyframe_insert(n,frame=f+.25)
CUTS=(16.04,)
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
