"""Fictional relay control, booth 417. Title environment source.
Build with Blender 5 in background. The glass is an actual rolled surface.
The emissive phosphor in Godot receives live SubViewport data via the same
camera projection. All dimensions in metres. The scene is built from
measurements and basic primitives. No external geometry or imagery.
"""
import os, math, random, bpy, json, numpy as np
from math import sin, cos, pi, exp, radians, sqrt
from mathutils import Matrix, Vector as V, Euler
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view as project
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(os.getenv('CONTROL_ROOM',str(ROOT/'art_src'/'booth')))
OUT.mkdir(exist_ok=True,parents=True)
W=int(os.getenv('NEG_WIDTH',4160))
H=round(W*9/19.5)
NAME=os.getenv('NEG_NAME','control')
SAMPLES=int(os.getenv('NEG_SAMPLES',72))
rng=random.Random(417)
chance=rng.choice
u=rng.uniform
tau=2*pi
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=SAMPLES
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.014
s.cycles.use_denoising=True
s.cycles.max_bounces=5
s.cycles.glossy_bounces=3
s.cycles.diffuse_bounces=2
s.cycles.transmission_bounces=3
s.cycles.transparent_max_bounces=5
s.cycles.sample_clamp_indirect=4
s.render.resolution_x=W;s.render.resolution_y=H
s.render.resolution_percentage=100
s.render.image_settings.file_format="PNG"
s.render.image_settings.color_mode="RGB"
s.render.image_settings.color_depth="8"
s.render.filepath=str(OUT/(NAME+'.png'))
s.view_settings.view_transform="AgX"
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=-.55
s.world=bpy.data.worlds.new('Night')
s.world.color=(.004,.009,.019)
s.render.film_transparent=False
fonts={k:bpy.data.fonts.load(str(ROOT/'assets'/'fonts'/(v+'.ttf'))) for k,v in
    {'cond':'Oswald-Variable','stamp':'SpecialElite-Regular','mono':'IBMPlexMono-SemiBold','head':'Barlow-Bold','serif':'OldStandard-Regular'}.items()}
links=s.collection.objects.link


def mat(n,c,r=.46,metal=0.,emit=0.,grain=0.,scale=(1.,1.,1.),scuff=False):
    m=bpy.data.materials.new(n);m.use_nodes=True
    tree=m.node_tree;mk=tree.nodes.new;link=tree.links.new
    bs=tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*c,1.)
    bs.inputs['Roughness'].default_value=r
    bs.inputs['Metallic'].default_value=metal
    if emit:
        bs.inputs['Emission Color'].default_value=(*c,1.)
        bs.inputs['Emission Strength'].default_value=emit
    if grain:
        tex=mk('ShaderNodeTexCoord')
        axes=mk('ShaderNodeVectorMath');axes.operation='MULTIPLY'
        axes.inputs[1].default_value=scale
        link(tex.outputs['Object'],axes.inputs[0])
        noise=mk('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=grain
        noise.inputs['Detail'].default_value=3.75
        noise.inputs['Roughness'].default_value=.618
        link(axes.outputs[0],noise.inputs[0])
        ramp=mk('ShaderNodeValToRGB')
        a,b=ramp.color_ramp.elements
        a.position=.24;b.position=.77
        a.color=(*(k*.41 for k in c),1.)
        b.color=(*(k*1.48 for k in c),1.)
        link(noise.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],bs.inputs[0])
        bump=mk('ShaderNodeBump');bump.inputs['Distance'].default_value=.00034
        bump.inputs['Strength'].default_value=.24
        link(noise.outputs[0],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
        dirt=mk('ShaderNodeMapRange');dirt.inputs[3].default_value=r*.43;dirt.inputs[4].default_value=min(.96,r*1.74)
        link(noise.outputs[0],dirt.inputs[0]);link(dirt.outputs[0],bs.inputs['Roughness'])
        if scuff:
            geo=mk("ShaderNodeNewGeometry")
            patina=mk("ShaderNodeMath");patina.operation='SUBTRACT';patina.inputs[1].default_value=.51
            link(geo.outputs['Pointiness'], patina.inputs[0])
            fres=mk('ShaderNodeMath');fres.operation="MULTIPLY";fres.use_clamp=True;fres.inputs[1].default_value=3.3
            link(patina.outputs[0],fres.inputs[0])
            wear=mk('ShaderNodeMixRGB')
            link(fres.outputs[0],wear.inputs[0]);link(ramp.outputs[0],wear.inputs[1])
            wear.inputs[2].default_value=(.169,.162,.128,1.)
            link(wear.outputs[0],bs.inputs[0])
    return m


coal=mat("Stove enamel",(.019,.024,.023),.397,.43,grain=323,scuff=True)
black=mat("Dead rubber",(.006,.0075,.007),.69,grain=574)
bakelite=mat("Bakelite",(.021,.025,.019),.253,.057,grain=264)
char=mat("Graphite",(.029,.034,.034),.584,.194,grain=194,scuff=True)
chassis=mat("Grey green",(.116,.144,.137),.519,.58,grain=121,scuff=True)
solder=mat("Aluminium",(.366,.379,.334),.251,.897,grain=124,scale=(.4,2.,11.))
brass=mat("Tobacco brass",(.38,.19,.048),.277,.87,grain=124)
brushed=mat("Grey nickel",(.182,.194,.177),.32,.916,grain=137)
cream=mat("ABS",(.446,.411,.292),.492,.033,grain=365)
label=mat("Masking tape",(.562,.441,.238),.736,grain=89)
paper=mat("Foolscap",(.569,.559,.468),.811,grain=132)
board=mat("Ledger",(.218,.124,.048),.711,grain=61)
umber=mat("Varnished ply",(.076,.032,.016),.364,.09,grain=15,scale=(.44,19.,44.))
mahog=mat("Radio cabinet",(.134,.058,.022),.297,.04,grain=15,scale=(.071,5.,13.))
ink=mat("Dry print",(.027,.022,.017),.742)
red=mat("Sealing wax",(.346,.019,.01),.314,grain=277)
ochre=mat("Repair notice",(.568,.238,.007),.547,grain=99)
teal=mat("Dented tin",(.026,.087,.071),.463,.371,grain=203,scuff=True)
paint=mat("Cellar",(.093,.118,.117),.888,grain=6)
cork=mat("Wallpaper",(.124,.099,.071),.807,grain=101)
pearl=mat("Graticule",(.536,.579,.451),.572,emit=.168)
glass=mat("Panel glass",(.007,.017,.019),.137,.31)
dial=mat("Opal",(.74,.387,.157),.384,emit=1.87)
led=mat("Tally",(.989,.026,.003),.255,emit=6.3)
lamp=mat("Warm ivory",(1.,.465,.186),.362,emit=5.)
green=mat("Standby",(.039,.896,.342),.22,emit=4.3)
slate=mat("Screen",(.012,.023,.026),.162,.231,emit=.363,grain=91)
spot=mat("Dust",(.074,.079,.071),.692)
R=(0,0,0)
UP=(pi/2,0,0)
DEF={}


def obj(n,data=None,p=(0,0,0),rot=R,parent=None):
    o=bpy.data.objects.new(n,data);links(o)
    if parent:o.parent=parent
    o.location=p
    o.rotation_euler=rot
    return o


def mesh(n,verts,faces,m,p=(0,0,0),rot=R,root=None,smooth=False):
    d=bpy.data.meshes.new(n)
    d.from_pydata(verts,[],faces);d.update()
    if smooth:d.polygons.foreach_set("use_smooth",np.ones(len(faces),np.bool_))
    d.materials.append(m)
    return obj(n,d,p,rot,root)


def edge(o,w,k=3):
    if not w:return o
    a=o.modifiers.new("Worked edges","BEVEL")
    a.width=w;a.segments=k;a.harden_normals=True
    a.limit_method="ANGLE";a.angle_limit=.642
    a=o.modifiers.new("Face weight","WEIGHTED_NORMAL");a.keep_sharp=True
    return o


def box(root,p,size,m,bevel=0.,rot=R,n=None):
    x,y,z=[k*.5 for k in size]
    verts=[(i,j,k) for k in (-z,z) for j in (-y,y) for i in (-x,x)]
    faces=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)]
    return edge(mesh(n or m.name,verts,faces,m,p,rot,root),bevel,2 if bevel<.001 else 4)


def cylinder(root,p,r,h,m,rot=UP,count=32,bevel=.00038):
    v=[(r*cos(tau*i/count),r*sin(tau*i/count),z) for z in (-h*.5,h*.5) for i in range(count)]
    f=[(i,(i+1)%count,(i+1)%count+count,i+count) for i in range(count)]
    f.extend([tuple(reversed(range(count))),tuple(range(count,2*count))])
    o=mesh(m.name,v,f,m,p,rot,root)
    for j in range(count):o.data.polygons[j].use_smooth=True
    return edge(o,bevel,2)


def rod(root,p,q,r,m,count=16):
    a,b=V(p),V(q)
    return cylinder(root,(a+b)*.5,r,(b-a).length,m,(b-a).to_track_quat("Z","Y").to_euler(),count,0)


def ring(root,p,r,t,m,rot=UP):
    N,K=72,10
    v=[((r+t*cos(tau*j/K))*sin(tau*i/N),(r+t*cos(tau*j/K))*cos(tau*i/N),t*sin(tau*j/K)) for i in range(N) for j in range(K)]
    f=[(i*K+j,i*K+(j+1)%K,(i+1)%N*K+(j+1)%K,(i+1)%N*K+j) for i in range(N) for j in range(K)]
    return mesh("Ring",v,f,m,p,rot,root,True)


def text(root,p,words,scale,m,face="mono",rot=UP,align="CENTER",stretch=1.,depth=0.):
    d=bpy.data.curves.new(words,type='FONT');d.body=words
    d.align_x=align;d.align_y="CENTER";d.size=scale;d.font=fonts[face];d.space_character=stretch
    d.materials.append(m);d.extrude=depth;d.resolution_u=4
    return obj(words,d,p,rot,root)


def wire(root,coords,r,m,auto=True):
    d=bpy.data.curves.new("Wire","CURVE");d.dimensions="3D";d.resolution_u=8;d.bevel_resolution=2;d.bevel_depth=r
    if auto:
        p=d.splines.new("BEZIER");p.bezier_points.add(len(coords)-1)
        for a,v in zip(p.bezier_points,coords):
            a.co=v;a.handle_left_type=a.handle_right_type="AUTO"
    else:
        p=d.splines.new("POLY");p.points.add(len(coords)-1)
        for a,v in zip(p.points,coords):a.co=(*v,1.)
    d.materials.append(m)
    return obj("Wire",d,parent=root)


def light(n,p,aim,w,color,size,b=0,root=None):
    d=bpy.data.lights.new(n,"AREA")
    d.energy=w;d.color=color;d.shape="RECTANGLE"
    d.size=size;d.size_y=b or size
    return obj(n,d,p,(V(aim)-V(p)).to_track_quat("-Z","Y").to_euler(),root)


def screw(root,x,y,z,r=.004):
    cylinder(root,(x,y,z),r,.0016,brushed,count=14)
    box(root,(x,y-.00084,z),(r*1.78,.00014,r*.257),ink,rot=(0,u(-1.57,1.57),0))


def rack(root,p,width,height,depth,m,enclosure=char):
    g=obj("Rack chassis",p=p,parent=root)
    box(g,(0,depth*.51,0),(width-.007,depth,height-.006),enclosure,.005)
    box(g,(0,0,0),(width,.011,height),m,.003)
    for sign in (-1,1):
        x=sign*(width*.5-.013)
        for z in (-1,1):
            screw(g,x,-.006,z*(height*.5-.012))
    return g



def knob(root,p,r,m=black,t=.028,dot=True):
    x,y,z=p
    cylinder(root,p,r*1.18,.0031,black,count=32)
    cylinder(root,(x,y-t*.51,z),r,t,m,count=40,bevel=.001)
    cylinder(root,(x,y-t,z),r*.86,.0014,brushed if m==black else m,count=40)
    turn=u(-2.178,2.178)
    if r>=.012:
        for i in range(28):
            a=tau*i/28
            box(root,(x+sin(a)*r,y-t*.51,z+cos(a)*r),(.00144,t*.81,.00119),m,rot=(0,a,0))
        for i in range(11):
            a=radians(i*27-135)
            box(root,(x+sin(a)*r*1.37,y-.0018,z+cos(a)*r*1.37),(.0012,.0009,r*.183),pearl,rot=(0,a,0))
    if dot:
        box(root,(x+sin(turn)*r*.6,y-t-.0007,z+cos(turn)*r*.6),(.0018,.00062,r*.55),pearl,rot=(0,turn,0))


def tube(root,w,h,d):
    # A trapezoidal, slightly rounded face. Store the actual projection of
    # the four corners at the tangent plane and the casing separately.
    K=48
    def path(xx,yy,r):
        out=[]
        for j,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
            for i in range(K):
                a=(j+i/(K-1))*pi/2
                out.append((sx*(xx-r)+cos(a)*r,sy*(yy-r)+sin(a)*r))
        return out
    width=w*.5;height=h*.5
    N=4*K
    def z(x,y):
        return d*(.5*(x/width)**2+.5*(y/height)**2)
    points=[(0,0,0)]
    faces=[]
    for k in range(1,33):
        p=len(points)
        for i,(x,y) in enumerate(path(width,height,.034)):
            x*=k/32.;y*=k/32.
            points.append((x,z(x,y),y))
            j=(i+1)%N
            faces.append((p+i,p+j,p+j-N,p+i-N) if k>1 else (0,p+i,p+j))
    mesh("Curved tube",points,faces,slate,root=root,smooth=True)
    lip=[(-.0003,.034,.001),(.001,.034,-.009),(.004,.036,-.012),(.009,.036,-.014),(.011,.036,-.018),
         (.021,.037,-.025),(.027,.035,-.03),(.03,.035,-.031),(.034,.025,-.032),(.046,.009,-.032)]
    points=[];faces=[];idx=[]
    for j,(sz,r,t) in enumerate(lip):
        p=len(points)
        for i,(x,y) in enumerate(path(width+sz,height+sz,r)):
            points.append((x,z(x,y)*max(0.,1.-j/7.)+t,y))
            if j:
                a=p+i;b=p+(i+1)%N
                faces.append((a-N,a,b,b-N));idx.append(0 if j<3 else (1 if j<8 else 2))
    shell=mesh('Pressed inner bezel',points,faces,black,root=root,smooth=True)
    shell.data.materials.append(bakelite);shell.data.materials.append(char)
    for f,i in zip(shell.data.polygons,idx):f.material_index=i
    DEF["face"]=(root,[(-width,0,height),(width,0,height),(-width,0,-height),(width,0,-height)])


def scope():
    c=obj("PVM / West",p=(.03,.008,.451),rot=(0,0,-.135))
    # The tube is taller than a domestic set and bolted through two ears.
    box(c,(0,.243,-.035),(.672,.406,.56),chassis,.012)
    box(c,(0,.084,-.035),(.674,.071,.563),coal,.008)
    for side in (-1,1):
        box(c,(side*.313,-.003,-.032),(.045,.056,.549),char,.003)
        for z in (-.174,.174):
            box(c,(side*.319,-.052,z),(.029,.062,.026),black,.0032)
            screw(c,side*.319,-.084,z,.0048)
        box(c,(side*.319,-.083,0),(.027,.022,.359),bakelite,.009)
        for z in (-.29,.219):
            screw(c,side*.313,-.034,z,.006)
        for i in range(46):
            box(c,(side*.3368,.156+i*.0056,.063),(.0019,.0036,.206),black)
    tube(c,.502,.376,.033)
    for z in (.232,-.234):
        box(c,(0,-.008,z),(.591,.048,.022),char,.0024)
    box(c,(0,-.006,-.269),(.603,.05,.087),char,.0031)
    box(c,(0,-.006,-.307),(.612,.053,.015),black,.0021)
    for side in (-1,1):
        box(c,(side*.227,.195,-.326),(.106,.379,.021),black,.004)
    box(c,(0,-.032,-.231),(.571,.00049,.0016),solder)
    text(c,(-.246,-.03276,-.255),"ORBITAL",.023,pearl,"head",stretch=1.089)
    text(c,(-.232,-.03274,-.271),"PROFESSIONAL COLOUR  /  M27",.0067,cream)
    for j in range(5):
        for i in range(13):
            box(c,(-.162+i*.00527,-.0317,-.271+j*.0051),(.0032,.00169,.00278),black)
    for i,lbl in enumerate(["PHASE","CHROMA","BRIGHT","CONTR","HOLD"]):
        x=-.067+.042*i
        knob(c,(x,-.033,-.272),.0118,black,.016)
        text(c,(x,-.03212,-.247),lbl,.0088,pearl)
    for i,lbl in enumerate(["A","B","VTR","EXT"]):
        x=.139+.022*i
        box(c,(x,-.037,-.272),(.017,.018,.013),cream if i==2 else coal,.001)
        text(c,(x,-.0324,-.25),lbl,.0091,cream)
        box(c,(x,-.032,-.287),(.006,.002,.0026),green if i==2 else black)
    box(c,(.252,-.032,-.268),(.051,.008,.031),black,.002)
    box(c,(.247,-.037,-.269),(.024,.012,.021),chassis,.001)
    cylinder(c,(.269,-.038,-.268),.003,.005,led)
    text(c,(.251,-.032,-.244),"POWER",.008,cream)
    # Cloth gaffer tape at an angle. The handwriting and two marks are
    # an actual cue for the night inventory, never a floating UI hint.
    chip=obj("Desk tape",p=(-.134,-.0348,.225),rot=(0,-.037,0),parent=c)
    box(chip,(0,0,0),(.179,.0012,.029),label)
    text(chip,(.001,-.0009,-.002),"W E S T   /   0 4",.023,ink,"stamp")
    text(c,(.221,-.033,.228),"INPUT    1  /  3",.012,cream)
    for j in range(171):
        x,z=u(-.287,.287),u(-.306,-.227)
        box(c,(x,-.03229,z),(u(.00023,.0044),.000075,u(.00011,.00053)),chance([spot,brushed,ink]),rot=(0,u(-.6,.7),0))
    light("Received picture",(0.,-.046,0.),(0.,-.651,-.216),3.8,(.19,.633,.763),.44,.307,c)
    return c


def deck():
    g=rack(None,(.032,-.032,.069),.674,.129,.441,coal)
    g.rotation_euler.z=-.135
    box(g,(-.114,-.009,.025),(.326,.026,.048),black,.004)
    box(g,(-.114,-.019,.021),(.309,.014,.033),char,.003)
    box(g,(-.114,-.026,.032),(.309,.0017,.0012),brushed)
    text(g,(-.113,-.027,.021),"HI • FI       S - V H S      PAL   /   SECAM",.012,solder,"head")
    text(g,(-.115,-.0068,-.043),"AUTO TRACKING      /      LOCK       DIGITAL NOISE REDUCTION",.0077,cream)
    for i in range(8):
        x=-.243+i*.036
        box(g,(x,-.014,-.022),(.032,.022,.018),chassis if i!=3 else red,.002)
        box(g,(x,-.009,-.007),(.012,.003,.0025),green if i==2 else black)
        text(g,(x,-.026,-.022),["REW","PLAY","F F","REC","PAUSE","STOP","EDIT","DUB"][i],.0087,pearl)
    box(g,(.15,-.012,.021),(.162,.019,.051),black,.003)
    box(g,(.15,-.022,.021),(.148,.003,.039),glass,.003)
    text(g,(.149,-.024,.023),"0 4 : 4 4 : 1 7",.019,green)
    text(g,(.149,-.024,.009),"TBC     •    HOLD         SP   01",.0062,pearl)
    knob(g,(.271,-.009,.003),.031,black,.013)
    for i in range(9):
        x=.061+i*.019
        box(g,(x,-.012,-.032),(.016,.016,.014),black if i>2 else cream,.001)
        box(g,(x,-.0068,-.019),(.006,.002,.0022),led if i==0 else black)
    for i in range(3):
        x=-.299+i*.018
        cylinder(g,(x,-.015,-.021),.007,.018,[red,paper,ochre][i])
        cylinder(g,(x,-.024,-.021),.004,.003,black)


def vu(root,p):
    g=obj('VU',p=p,parent=root)
    box(g,(0,0,0),(.133,.031,.081),black,.004)
    box(g,(0,-.014,.0),(.119,.006,.064),dial,.004)
    a=u(-.56,.346)
    for j in range(31):
        t=(j-15)*.0441
        x,z=.070*sin(t),.070*cos(t)-.048
        box(g,(x,-.0174,z),(.0008,.0006,.006 if j%5==0 else .002),red if j>19 else ink,rot=(0,t,0))
        if j%5==0:text(g,(x*.859,-.018,z-.0064),str([-20,-10,-6,-3,0,2,3][j//5]),.007,ink)
    box(g,(.036*sin(a),-.0187,.036*cos(a)-.042),(.0013,.001,.072),ink,rot=(0,a,0))
    box(g,(0,-.0189,-.037),(.132,.008,.017),char,.003)
    text(g,(0,-.018,-.007),"VU",.014,ink,"head")
    for x in (-.052,.052):screw(g,x,-.018,.022,.0024)


def scope_cart():
    r=obj("Auxiliary bank",p=(.613,.39,-.054),rot=(0,0,-.394))
    box(r,(0,.238,.528),(.53,.41,1.057),char,.004)
    for sign in (-1,1):
        box(r,(.248*sign,.15,.523),(.026,.597,1.04),mahog,.009)
        box(r,(.227*sign,-.087,.527),(.018,.084,1.04),brushed,.001)
    for i,m in enumerate((char,coal,chassis,coal,teal)):
        g=rack(r,(0,-.123,.081+.143*i),.439,.135,.406,m)
        if i==3 or i==1:
            vu(g,(-.112,-.014,.004))
            vu(g,(.032,-.014,.004))
            knob(g,(.155,-.006,.004),.031)
        elif i==4:
            for j in range(8):
                x=-.172+j*.048
                for h in range(9):
                    box(g,(x,-.008,.009+.005*h),(.019,.008,.0026),[green,green,green,green,lamp,lamp,led,led,led][h] if h<(j*3+2)%10 else black)
                knob(g,(x,-.009,-.032),.012,chassis,.017)
        else:
            for j in range(51):
                box(g,(-.181+.0062*j,-.006,.007),(.00341,.00167,.09),black)
            for x in (.143,.173):
                box(g,(x,-.012,.011),(.022,.021,.031),red if i==0 else bakelite,.002)
                cylinder(g,(x,-.012,-.019),.003,.014,led if i==0 else black)
    sign=rack(r,(0,-.101,.816),.43,.154,.192,black)
    box(sign,(0,-.014,0),(.401,.019,.112),red,.003)
    box(sign,(0,-.023,0),(.378,.006,.102),mat('Ruby diffuser',(.473,.003,.002),.433,emit=1.51),.006)
    text(sign,(0,-.029,.001),"ON  AIR",.098,mat('Letter mask',(1.,.245,.104),emit=7.),"head",stretch=1.184)
    light("Air",(-.092,-.04,-.035),(-.17,-.48,-.342),1.48,(1.,.039,.006),.251,.08,sign)
    rack(r,(0,-.068,.958),.441,.117,.283,coal)
    for j in range(4):
        for i in range(15):
            x,z=-.195+i*.027,.926+j*.022
            cylinder(r,(x,-.085,z),.008,.023,solder,count=16)
            cylinder(r,(x,-.096,z),.005,.004,black,count=12)
    for j in range(6):
        x=-.195+.027*(j*2)
        plug=chance([red,black,teal])
        rod(r,(x,-.096,.926),(x,-.184,.926),.007,plug)
        wire(r,[(x,-.184,.926),(x,-.247,.889),(.052+j*.029,-.237,.875),(.23,-.197,.59),(.31,-.062,.044)],.0041,plug)



def reels(root,p,width=.187,height=.102,tag="4 1 7",turn=-.26,dye=label,slip=False):
    g=obj("Cassette",p=p,rot=(0,0,turn),parent=root)
    box(g,(0,0,.012),(width,height,.024),black,.002)
    box(g,(0,.045,.012),(.186,.013,.022),char,.002)
    text(g,(0,.045,.0244),"INSERT THIS SIDE    /     DO NOT ERASE",.0068,pearl,"mono",rot=R)
    for i in (-1,1):
        box(g,(i*.059,-.002,.024),(.047,.053,.001),char,.001)
        cylinder(g,(i*.059,-.002,.0246),.022,.001,ink,R)
        cylinder(g,(i*.059,-.002,.0252),.012,.001,cream,R)
        cylinder(g,(i*.059,-.002,.02575),.005,.001,brushed,R)
        for j in range(3):
            a=j*tau/3
            x=i*.059+.008*sin(a);y=-.002+.008*cos(a)
            cylinder(g,(x,y,.0259),.0012,.0004,ink,R,12,0)
    for i in range(28):
        x=.003*i-.043
        box(g,(x,-.038,.024),(.0012,.01,.0012),char)
    box(g,(0,-.003,.0245),(.068,.053,.0011),dye,.0005)
    text(g,(0,-.005,.0253),tag,.016,ink,"stamp",rot=R)
    box(g,(0,-.051,.012),(.155,.00085,.018),label)
    text(g,(-.026,-.052,.012),tag,.013,ink,"stamp")
    box(g,(.053,-.052,.012),(.032,.00032,.018),red)
    if slip:
        box(g,(0,-.037,.012),(.194,.079,.028),teal,.001)
        box(g,(0,-.037,.0264),(.179,.063,.001),cream)
        box(g,(0,-.037,.027),(.179,.018,.001),red)
    return g


def cases(root,p,count,tilt=.0):
    g=obj("Tape return",p=p,rot=(0,0,tilt),parent=root)
    for i in range(count):
        h=obj("Filed tape",p=(u(-.012,.009),u(-.008,.013),.014+.029*i),rot=(0,0,u(-.082,.061)),parent=g)
        m=chance([char,char,black,teal,board,black])
        box(h,(0,0,0),(.202,.119,.0284),m,.0013)
        for y in (-.05885,.05885):
            box(h,(0,y,0),(.201,.002,.026),m,.0012)
        box(h,(-.009,-.0604,0),(.163,.0004,.022),chance([paper,label,cream,label]),rot=(0,u(-.017,.011),0))
        text(h,(-.05,-.06097,-.002),chance(["NIGHT","EAST","RELAY","NO DUB","VIENNA","PRG","INTAKE","COPY?","PARIS","RM. 04"]),.0152,ink,"stamp")
        box(h,(.024,-.061,.0),(.002,.0005,.021),ink)
        text(h,(.048,-.061,.001),"%03d"%rng.randrange(6,427),.015,red,"mono")
        box(h,(.085,-.0608,.0),(.021,.0006,.0277),chance([cream,teal,red,ochre]))
        box(h,(0,.0,.0143),(.17,.089,.00061),board)
        box(h,(0,.0,.0145),(.165,.084,.00041),paper)
        text(h,(-.05,.016,.0149),"PLAY",.014,ink,"head",rot=R)
        for j in range(4):
            box(h,(.0,-.032+j*.008,.0153),(.146,.0005,.0001),ink)


def note(root,x,y,z,angle,top,code):
    # A bifold sleeve made from actual stock curled up at the corners.
    g=obj("Work order",p=(x,y,z),rot=(0,0,angle),parent=root)
    box(g,(0,0,0),(.206,.286,.00081),label if not top else paper)
    if top:
        box(g,(0,.11,.00053),(.172,.00049,.0001),ink)
        text(g,(-.023,.124,.00051),"SHIFT RECORD",.018,ink,"head",R)
        text(g,(.065,.124,.0006),code,.019,red,"stamp",R)
        for i in range(18):
            y=.093-i*.0116
            box(g,(0,y,.00059),(.167,.00052,.0001),chassis)
            if i%3==0:
                text(g,(-.067,y+.004,.00064),"%02d.00"%(i+3),.007,ink,rot=R)
                text(g,(-.007,y+.004,.00064),chance(["hold copy","see supervisor","relay lost","behind by 4","rewind","carrier low","delay"]),.008,ink,"stamp",R)
        for x in (-.05,.04,.081):
            box(g,(x,-.004,.00061),(.0004,.207,.00012),ink)
        for i in range(3):
            cylinder(g,(-.095,(i-1)*.081,.00071),.0033,.00031,umber,R,12,0)
        box(g,(.043,-.059,.0008),(.065,.031,.00034),red,rot=(0,0,.231))
        text(g,(.043,-.059,.0011),"RECEIVED",.014,paper,"head",(0,0,.231))
    return g


def table():
    g=obj("Logs",p=(-.464,-.17,.002),rot=(0,0,-.327))
    for i in range(4):
        note(g,u(-.009,.016),u(-.018,.022),i*.001,u(-.213,.09),i==3,"04")
    for i in range(3):
        x=.085+.023*i
        box(g,(x,-.077,.012),(.013,.16,.009),chance([black,red,cream]),.003,rot=(0,0,-.147+i*.087))
    # Scissor cable has a memory, coiled and bent after the last shift.
    for j in range(3):
        r=.09+j*.008
        wire(None,[(-.472+r*cos(tau*i/80.),-.378+r*sin(tau*i/80.),.009+.004*(j+sin(.1*i+j))) for i in range(81)],.0041,black,False)
    wire(None,[(-.376,-.376,.011),(-.225,-.252,.005),(.072,-.359,.006),(.411,-.217,.006),(.561,.18,.07)],.00513,black)
    wire(None,[(-.392,-.392,.013),(-.057,-.53,.036),(.61,-.107,.219),(.715,.13,.89)],.0036,red)
    note(None,.095,-.356,.003,.238,True,"09")
    reels(None,(.09,-.249,.008),tag="B  •  417",turn=.077)
    cases(None,(-.418,.054,.0),6,-.365)
    reels(None,(-.423,.043,.175),tag="NACHT",turn=-.249)
    cases(None,(.389,-.201,.0),4,-.181)
    reels(None,(.382,-.214,.116),tag="17.04",turn=-.243)
    # Clogged mechanical counter to the right.
    g=obj("Switch bank",p=(.493,-.426,.063),rot=(.197,0.,-.416))
    box(g,(0,0,0),(.487,.249,.089),chassis,.019)
    box(g,(0,0,.045),(.463,.231,.014),coal,.006)
    for j in range(8):
        x=-.193+.048*j
        for i in range(2):
            cylinder(g,(x,.061+.032*i,.065),.013,.025,cream if i==0 else red if j==2 else black,R,24,.0011)
        box(g,(x,-.015,.053),(.006,.098,.004),black,.002)
        for k in range(11):
            box(g,(x-.013,-.062+k*.0094,.0528),(.011 if k%5==0 else .006,.00083,.001),pearl)
        box(g,(x,u(-.06,.027),.062),(.031,.016,.021),cream if j%3 else red,.003)
        box(g,(x,-.087,.057),(.032,.019,.012),lamp if j==3 or j==4 else black,.0017)
    for j in range(8):
        box(g,(.19,.089-j*.025,.056),(.009,.017,.008),led if j==6 else (green if j>3 else black),.001)
    for i in range(141):
        box(None,(u(-.679,.388),u(-.62,-.101),.00036),(u(.00025,.0032),u(.00058,.0029),.0005),chance([board,black,ink]),rot=(0,0,u(0,6)))
    # Tape boxes tagged in red, index cards and a clock on the unit.
    cases(None,(-.12,.174,.731),2,.192)
    for i in range(6):note(None,-.116+u(-.014,.013),.161,.791+i*.001,u(-.38,.22),i==5,"05")


def clock(root,p):
    c=obj("Wall clock",p=p,parent=root)
    cylinder(c,(0,0,0),.168,.042,black,count=96)
    cylinder(c,(0,-.018,0),.151,.011,cream,count=96)
    ring(c,(0,-.027,0),.157,.0072,brushed)
    text(c,(0,-.0245,-.053),"STUDIO  4",.0143,ink,"cond")
    for i in range(60):
        a=i*pi/30
        box(c,(.138*sin(a),-.024,.138*cos(a)),(.0041 if i%5==0 else .0013,.0013,.018 if i%5==0 else .009),black,rot=(0,a,0))
        if i%5==0:text(c,(.114*sin(a),-.025,.114*cos(a)),str(i//5 or 12),.033,ink,"head")
    for a,r,w in [(4.72*pi/6,.083,.009),(44*pi/30,.124,.006),(16*pi/30,.133,.0019)]:
        box(c,(.426*r*sin(a),-.027,.426*r*cos(a)),(w,.0015,r*1.131),red if w<.003 else ink,rot=(0,a,0))
    cylinder(c,(0,-.03,0),.009,.009,brass)


def back():
    # Faded wall of intake sheets, one missing. Photographs on short wire.
    g=obj("Desk wall",p=(-.492,.945,.641))
    box(g,(0,0,0),(1.239,.044,.917),mahog,.009)
    box(g,(0,-.027,0),(1.182,.029,.861),cork,.004)
    for j in range(13):
        if j in (1,3,7,10):continue
        x=-.506+j%5*.237
        z=.207-j//5*.284
        h=obj('Notice',p=(x,-.046-j*.001,z+u(-.097,.061)),rot=(0,u(-.313,.237),0),parent=g)
        w=u(.174,.253);a=u(.234,.316)
        box(h,(0,0,0),(w,.001,a),chance([cream,paper,board,label]))
        words=chance(["FAULTS","INCOMING","DO NOT ERASE","ALARM","SNN WIRE","TUES.","2nd SHIFT"])
        text(h,(0,-.00068,a*.366),words,.023,ink,"head")
        box(h,(0,-.0007,a*.31),(w*.79,.0002,.004),ink)
        for i in range(15):
            l=u(.319,.77)*w
            box(h,(l*.5-.388*w,-.0008,(.261-i*.046)*a),(l,.0002,.003),ink)
        cylinder(h,(.0,-.007,a*.439),.0082,.016,red)
        if j%4==2:
            box(h,(.038,-.003,.001),(.101,.004,.116),paper)
            box(h,(.038,-.006,.006),(.094,.002,.093),teal)
            text(h,(.036,-.008,-.048),"04 • UNKNOWN",.009,ink,"stamp")
    clock(None,(.297,1.02,.903))
    # Frosted night window with split horizontal blinds.
    p=obj("Window",p=(-1.376,.547,.813))
    box(p,(0,0,0),(.9,.109,1.87),black,.007)
    sky=mat("Outside",(.053,.161,.212),emit=.57)
    box(p,(0,-.059,.0),(.822,.018,1.794),sky)
    for j in range(26):
        z=-.856+.067*j
        box(p,(0,-.182,z),(.909,.098,.007),chassis,.001,rot=(.382+u(-.037,.067),.002,0))
    for x in (-.391,.362):
        rod(p,(x,-.198,-.857),(x,-.198,.941),.0028,cream)
    for i in range(5):
        x=.476+i*.108
        rod(None,(x,.976,.071),(x,.976,1.76),.036,char if i%2 else chassis)
        for z in (.19,.58,1.11):
            cylinder(None,(x,.976,z),.045,.036,char,R)
    # Headphone cable and a tired reading lamp.
    a=obj("Practical",p=(-.629,.112,0))
    cylinder(a,(0,0,.019),.113,.038,black,R,72,.004)
    cylinder(a,(0,0,.039),.097,.009,teal,R,72,.003)
    for side in [-1,1]:
        rod(a,(side*.024,0,.043),(-.094+side*.024,.011,.411),.0071,brushed)
        rod(a,(-.092+side*.024,.011,.399),(.089+side*.015,-.052,.591),.0094,teal)
        rod(a,(-.061+side*.024,.01,.285),(-.126+side*.024,.012,.413),.0033,solder)
    wire(a,[(.014,0,.01),(-.183,.0,.36),(-.126,.018,.422),(.087,-.05,.575)],.0041,black)
    cylinder(a,(-.094,.011,.403),.031,.055,black)
    q=obj("Shade",p=(.089,-.069,.591),rot=(-.573,-.531,.086),parent=a)
    rows=[(.02,.047),(.037,.042),(.044,.033),(.044,-.028),(.06,-.036),(.113,-.054),(.144,-.089),(.149,-.121),(.149,-.129)]
    v=[(r*cos(tau*j/78),r*sin(tau*j/78),z) for r,z in rows for j in range(78)]
    f=[(a+78,a+78+(1 if a%78<77 else -77),a+(1 if a%78<77 else -77),a) for a in range(78*(len(rows)-1))]
    o=mesh("Half shade",v,f,teal,root=q,smooth=True)
    o.data.materials.append(cream)
    sol=o.modifiers.new("Spun shell","SOLIDIFY");sol.thickness=.0035;sol.material_offset=1
    ring(q,(0,0,-.129),.149,.0024,brass,R)
    cylinder(q,(0,0,-.091),.045,.067,lamp,R,48,.021)
    light("Reading bulb",(0,0,-.128),(0,0,-1.),6.05,(1.,.478,.186),.153,.123,q)
    wire(None,[(-.572,.028,.014),(-.523,.345,.081),(-.821,.539,.746),(-.647,.569,1.162),(.024,.711,1.23)],.0074,bakelite)



def callout():
    # Coil and a black Bakelite handset blocking one outgoing line.
    h=obj('Phone',p=(-.471,-.298,.012),rot=(0,0,.469))
    for i in range(2):
        x=(i-.5)*.211
        cylinder(h,(x,0,.02),.048,.04,black,R,48,.009)
        cylinder(h,(x,0,.032),.046,.04,bakelite,R,48,.008)
        cylinder(h,(x,0,.044),.041,.042,bakelite,R,48,.009)
        ring(h,(x,0,.021),.047,.0018,brushed,R)
        cylinder(h,(x,0,.067),.024,.027,bakelite,R,36,.01)
    wire(h,[(-.113,0,.049),(-.089,0,.076),(0,.0,.081),(.087,0,.074),(.107,0,.056)],.019,bakelite)
    box(h,(0,0,.078),(.161,.038,.032),bakelite,.013)
    box(h,(0,0,.096),(.091,.026,.001),ink,.0005)
    text(h,(0,0,.097),"EXCH.   /   IV",.011,brushed,rot=R)
    wire(h,[(-.124,-.026,.033),(-.194,-.041,.008),(-.261,-.021,.003)],.0041,black)
    v=[]
    for i in range(561):
        t=i/560.
        v.append((-.26+.011*sin(t*tau*35.)-.049*t,-.035+.314*t,.004+.012*cos(t*tau*35.)))
    wire(h,v,.0038,bakelite,False)
    # Pin a red thread around the unfiled photograph.
    wire(None,[(-.822,.821,.637),(-.718,.792,.571),(-.577,.796,.57),(-.236,.805,1.017)],.00167,red)
    # A short peak around the desk edge returns light into the deck.
    light("Face bounce",(-.217,-.598,.214),(.047,.026,.26),.697,(.42,.512,.461),.23,.154).visible_glossy = False
    light("Tape side",(.409,.279,.821),(-.17,.036,.599),3.37,(1.,.106,.029),.133,.09)
    # Matte dust on a handled metal lip. Fine scratches in the lamplight.
    wire(None,[(-.462,.134,.04),(-.477,.091,.013),(-.441,.367,.044),(-.638,.668,.33)],.00381,red)


def camera():
    cam=bpy.data.cameras.new("Room 04")
    cam.lens=37.2
    eye=V((-1.128,-2.209,1.018))
    target=V((-.317,.0,.421))
    orientation=(target-eye).to_track_quat("-Z","Y")
    s.camera=obj("Monitor",cam,eye,orientation.to_euler())
    cam.dof.use_dof=True
    cam.dof.focus_distance=2.434
    cam.dof.aperture_fstop=1.54
    cam.dof.aperture_blades=8
    cam.clip_start=.031
    bpy.context.view_layer.update()
    out={}
    for name,(root,pts) in DEF.items():
        a=[]
        for p in pts:
            q=project(s,s.camera,(root.matrix_world@V(p)) if root else V(p))
            a.append((round(q.x,7),round(1.-q.y,7)))
        out[name]=a
    print("LENS",out,flush=True)
    (OUT/(NAME+".json")).write_text(json.dumps(out,indent=1))
    bpy.ops.render.render(write_still=True)


def studio():
    box(None,(0,.0,-.029),(3.8,1.76,.058),umber,.014)
    box(None,(0,1.276,.416),(6.4,.1,4.14),paint)
    box(None,(1.482,.006,.316),(.14,5.,4.74),cork)
    light("Hatch",(-1.63,.316,1.52),(.08,.02,.06),67.,(.175,.411,.534),1.36,.661)
    light("Return",(.446,-1.117,1.726),(0,0,.331),8.21,(.236,.462,.51),1.21,.55)
    light("Slot",(-.701,-.361,.529),(-.43,-.185,.046),1.32,(1.,.45,.165),.187,.074)
    light("Border",(.47,.816,1.467),(.25,.079,.132),21.,(.23,.649,.657),.134,1.119)
    light("Picker",(-.199,-1.421,1.197),(.06,.376,.239),1.46,(.66,.74,1.),.431,.812)


if __name__=="__main__":
    studio()
    scope()
    deck()
    scope_cart()
    table()
    back()
    callout()
    camera()

