"""The mug and the giving hand. The cup rests in the fingers until the grip goes."""
from period8_tools import *
import period8_tunic as kit
from period8_traverse import trench,dust,slit,board_sign,conduit,S
from period8_scribe import _skin
import random


def prepare(s):
    s.update(light_scale=.955,ambient_scale=.341,collar_bone="Spine")
    s['props'].pop("held")
    s["set_opts"].update(half=1.184,depth=1.817,seed=66,firestep=False,no_clutter=True,
          sky_light=131,sun=.66,sign=None,shells=0,mist=dict(h=1.747,d=.043,c=(.699,.742,.757)))
    actor(s,6,"dread",[(1,.08),(26,.41),(46,.84),(65,.67),(88,.95),(106,.53),(132,.91),(164,.84)],
          [(1,.1,-.69),(44,.31,-.82),(66,-.38,-.61),(84,-.17,-.91),(109,-.28,-.88),
           (125,.79,-.011),(169,-.64,.19)],[26,61,85,129],hands="L",hat=False,cut="short04",
          gripL=[(1,.07),(33,.51),(69,.44),(101,.1),(127,.25),(145,.35),(166,.72)])
    bend(s,pose("Head","x",(1,8),(24,26),(43,11),(65,7),(89,19),(112,25),(120,1),(164,-4)),
        pose("Head","y",(1,-13),(29,-7),(72,-11),(87,-2),(122,15),(148,17),(171,4)),
        pose('Head','x',(1,0),(105,0),(124,-32),(137,-42),(152,-47),(171,-31)),
        pose("neck","x",(1,0),(104,0),(124,22),(138,27),(151,24),(171,22)),
        pose("Spine","x",(1,1),(26,2),(65,3),(92,4),(139,1)))
    # Trim the original jitter to keep it in period with a nervous wrist.
    s["reach"][0]["jitter"]=.009
    s['reach'][0]['keys']=[[1,[-.154,1.054,1.21],1],[24,[-.139,1.067,1.246],1],
        [44,[-.106,1.156,1.331],1],[62,[-.116,1.142,1.37],1],
        [77,[-.106,1.137,1.346],1],[86,[-.152,1.124,1.235],1],[103,[-.193,1.166,.951],0]]
    # The left sleeve hits the bottom of the mess tin after the first stagger.
    s["reach"].append(dict(bone="LeftForeArm",keys=[[100,[.3,1.335,.937],0],
        [120,[.417,.988,1.144],.61],[127,[.562,.886,1.432],1],
        [135,[.485,.737,1.22],.4],[141,[.35,.656,1.11],0.]]))
    directions(s,'The ration camera follows the cup as the bearer loses his grip. A cut finds his sleeve in the washing.',
        [(1,'canvas drying in wind'),(28,'soft shake of enamel and tea'),(46,'tin clicks against ring'),
         (63,'sloshing tea'),(86,'fingers release the mug'),(101,'enamel lands on wet boards'),
         (106,'second knock and roll'),(116,'hard splice, step forward'),(127,'arm knocks mess tin on washing line'),
         (139,'tin rattles against pin'),(163,'operator backs into support')],cuts=[116],wear=.98,dye="sepia")


def grip(a,n):
    # A separate right hand for this prop. A single watertight sculpt plus
    # two grasp shape keys. Reference dimensions in millimetres.
    import bmesh
    for ob in a['meshes']:
        g=ob.vertex_groups.get("RightHand")
        if g is None:
            continue
        old=bmesh.new()
        old.from_mesh(ob.data)
        old.verts.ensure_lookup_table()
        ids=[v.index for v in ob.data.vertices if any(w.group==g.index and w.weight>.37 for w in v.groups)]
        bmesh.ops.delete(old,geom=[old.verts[i] for i in ids],context="VERTS")
        old.to_mesh(ob.data)
        old.free()
    m=L.mat("Weathered hand",(.536,.268,.172),rough=.641)
    hand=_skin("Give way",m,[
        ((0,6,0),(31,34,28)),((-4,-23,0),(31,41,36)),((-6,-54,0),(27,33,43)),((6,-43,13),(21,36,25))
    ],[
        [(0,-22,13,16),(26,-26,21,14),(49,-26,24,12),(73,-28,22,10)],
        [(-11,-59,27,13),(-6,-91,32,10),(11,-117,32,9.4),(33,-123,33,8)],
        [(-17,-60,8,13),(-7,-99,8,10.7),(15,-122,8,10),(36,-126,8,9)],
        [(-14,-61,-12,12),(-5,-98,-15,9.6),(14,-122,-15,9.2),(33,-123,-14,8.7)],
        [(-13,-60,-32,11),(-4,-91,-37,8.7),(9,-109,-37,8.1),(25,-117,-37,7.6)]
    ])
    hand.shape_key_add(name="Holding")
    shape=hand.shape_key_add(name="Release")
    for v in shape.data:
        x,y,z=v.co
        from math import atan2,hypot
        # Unroll the grip in cylindrical space. Translating x at the
        # fingertip alone would flatten the pads when they straighten.
        amount=max(0.,min(1.,(-y-.059)/.03))
        thumb=max(0.,min(1.,(x-.018)/.036))*max(0.,min(1.,(y+.068)/.031))
        if amount:
            angle=atan2(-.069-y,.045-x)
            arc=.055*angle
            spread=max(0.,min(1.,(arc-.013)/.054))
            x0=.045-hypot(.045-x,y+.069)
            strand=.4 if z>.021 else -.4 if z<-.027 else .07 if z>.0 else -.19
            v.co.x+=(x0-x+.009*sin(z*49)*spread)*amount
            v.co.y+=(-.069-arc-y)*amount
            v.co.z+=strand*.047*spread*amount
        v.co.y+=.034*thumb
        v.co.z+=z*.27*thumb
    for f,w in [(1,.0),(81,.02),(85,.63),(87,1.),(115,.61),(127,.82),(136,.99),(142,.86),(154,.74),(166,.877),(176,.66)]:
        shape.value=w
        shape.keyframe_insert('value',frame=f)
    def orientation(f):
        angles=value([(1,(1,1,4)),(26,(-4,-5,5)),(52,(-13,-4,0)),(63,(-20,8,1)),
           (85,(-5,19,4)),(101,(65,-3,-37)),(118,(22,-18,-25)),(139,(-4,-16,-54)),(169,(54,5,-33))],f)
        return V((angles[0]+2.37*sin(f*1.129),angles[1]+3.03*sin(f*1.043),angles[2]))
    bp=a['bp']
    from mathutils import Euler
    hand.rotation_mode="QUATERNION"
    last=None
    for f in range(1,n+1):
        old=Euler(tuple(map(radians,orientation(f)))).to_quaternion()
        wrist=bp["RightHand"][f-1]
        if f>=90:
            # The hand is free. Follow the actual forearm instead of
            # staying level with a cup that has fallen out of the frame.
            y=(bp["RightForeArm"][f-1]-wrist).normalized()
            thumb=V((.431,-.687,.448+.24*sin(f*.107)))
            z=thumb.cross(y).normalized()
            basis=Matrix((y.cross(z),y,z)).transposed()
            old=old.slerp(basis.to_quaternion(),min(.981,(f-90)/17.))
        if last and last.dot(old)<0:
            old.negate()
        key(hand,f,wrist)
        hand.rotation_quaternion=old
        hand.keyframe_insert("rotation_quaternion",frame=f)
        last=old
    return hand,orientation


def enamel():
    m=L.mat("Milk enamel",(.672,.668,.614),rough=.43)
    blue=L.mat("Cobalt",(.029,.057,.123),rough=.347)
    tin=L.mat("Scratch",(.107,.11,.112),metal=.56,rough=.377)
    mug=pivot("Enamel cup",(0,0,0))
    rings("Enamel",[(.001,.001,-.05),(.04,.04,-.05),(.043,.043,-.047),
          (.044,.044,.047),(.042,.042,.049),(.04,.04,-.046),(.001,.001,-.046)],m,mug)
    rings("Blue lip",[(.043,.043,.0455),(.046,.046,.047),(.046,.046,.05),(.044,.044,.052),
          (.041,.041,.051),(.041,.041,.046)],blue,mug)
    prop(L.cyl("Base",.042,.003,(0,0,-.048),blue,36),mug)
    prop(rope("Handle",[(.04,0,.032),(.059,0,.032),(.07,0,.026),(.074,0,.013),
          (.074,0,-.011),(.068,0,-.023),(.057,0,-.029),(.042,0,-.029)],m,.005),mug)
    for i in range(5):
        prop(L.ball("Chip",.0027,(.013+.001*i,-.042,.041+.003*sin(i)),tin,2),mug)
    return mug


def clatter(a,n,orientation):
    liquid=L.mat("Tea",(.135,.049,.017),rough=.237)
    mug=enamel()
    tea=prop(L.cyl("Tea",.04,.006,(0,0,.006),liquid,32),mug)
    for f in range(1,87):
        angles=orientation(f)
        matrix=Matrix.Rotation(radians(angles[2]),3,"Z") @ Matrix.Rotation(radians(angles[1]),3,"Y") @ Matrix.Rotation(radians(angles[0]),3,"X")
        xyz=a["bp"]["RightHand"][f-1]+matrix @ V((.05,-.075,0))
        key(mug,f,xyz,angles)
        key(tea,f,angles=(-.92*angles[0]+4.7*sin(.9*f),-angles[1]+7*sin(f*1.17),0))
    tea.hide_render=False
    tea.keyframe_insert("hide_render",frame=94)
    tea.hide_render=True
    tea.keyframe_insert("hide_render",frame=95)
    # The mug clears his boot. A fast first bounce loses most of its energy.
    for f in range(87,n+1):
        dt=(f-86)/30
        fall=xyz+V((-.241*dt,-.324*dt,-4.905*dt*dt))
        if f<101:
            fall.z=max(.112,fall.z)
        else:
            fall.z=.101+abs(.069*damp(f,101,10.6,4.8))
            fall.y=xyz.y-.162-.116*(1-exp((101-f)*.151))
            fall.x=xyz.x-.12-.017*sin((f-101)*.084)
        tilt=value([(86,angles[0]),(101,73),(106,107),(116,87),(133,90)],f)
        key(mug,f,fall,(tilt,angles[1]*max(0,1-2*dt),4+45*min(.765,dt)))
    rng=random.Random(29)
    for i in range(34):
        p=xyz+V((.021,-.031,.033))
        v=V((rng.uniform(-.643,.466),rng.uniform(-.46,-.1),rng.uniform(-.46,.552)))
        drop=L.ball("Spill",rng.uniform(.0019,.0058),p,liquid,2)
        f0=rng.randint(89,94)
        for f in range(f0-1,114):
            t=(f-f0)/30
            mark=p+v*t+V((0,0,-4.905*(t+(f0-86)/30)**2))
            key(drop,f,mark,scale=(1,1,1+3*abs(t)) if t>=0 and mark.z>.048 else .0001)


def taper(a):
    """Carry the last half-inch of the nape into the fitted collar."""
    import numpy as np
    face=next((o for o in a["arm"].children if o.name.startswith("Portrait")),None)
    if not face:
        return
    k=a["scale"]
    h=a["arm"].data.bones["Head"].head_local*k
    points=np.array([v.co for v in face.data.vertices])*k
    cut=(points[:,2]<h.z-.033)
    heel=np.clip((h.z-.033-points[:,2])/.047,.0,1.)
    delta=np.zeros_like(points)
    delta[cut,0]=(h.x-points[cut,0])*.191*heel[cut]
    delta[cut,1]=(h.y-.024-points[cut,1])*.269*heel[cut]
    delta[cut,2]=-.011*heel[cut]
    for block in face.data.shape_keys.key_blocks:
        co=np.empty(len(points)*3,dtype=np.float32)
        block.data.foreach_get("co",co)
        co+=(delta/k).ravel()
        block.data.foreach_set("co",co)
    face.data.vertices.foreach_set("co",((points+delta)/k).astype(np.float32).ravel())
    face.data.update()

def shoot(s,scene,actors,n):
    a=actors["patient"]
    for f,exposure in ((1,-.401),(115,-.371),(116,-.752),(174,-.761)):
        scene.view_settings.exposure=exposure
        scene.view_settings.keyframe_insert("exposure",frame=f)
    kit.dress(a,False,False,True,brace=True,collar=.79)
    _,orient=grip(a,n)
    clatter(a,n,orient)
    half,end,h=trench(s,n,66)
    iron=L.mat("Enamel dish",(.286,.285,.221),rough=.318,metal=.531)
    twine=L.mat("Caught line",(.26,.18,.082))
    for y in (.779,3.337):
        rod("Clothes post",(.902,y,0),(.902,y,2.146),.032,S.M_timber())
    rope("Hemp",[(.902,.779,2.05),(.596,.866,1.722),(.714,1.628,1.745),(.902,3.337,2.05)],twine,.007)
    tin=pivot("Dixie",(.596,.866,1.722))
    prop(rope("Loop",[(x,0,-.272+.272*sin(i*pi/26)) for i,x in enumerate([.07*cos(j*pi/26) for j in range(27)])],iron,.0036),tin)
    rings("Ration tin",[(.001,.001,-.351),(.071,.071,-.35),(.076,.076,-.343),(.076,.076,-.254),
          (.072,.072,-.25),(.071,.071,-.344)],iron,tin)
    for f in range(1,n+1,2):
        key(tin,f,angles=(2.3*sin(f*.166)-27*damp(f,127,31.,28),-18+24*damp(f,127,26,22),5))
    linen=layered("Drying linen",(.226,.174,.109),(.569,.526,.404),5,.018,.91)
    for y,l in [(1.542,.441),(2.327,.633)]:
        root=pivot("Laundry",(.706+(y-1.54)*.118,y,1.743+(y-1.54)*.136))
        skin("Drying socks",[[(.022*cos(j*1.137)+.008*k*cos(.6*j+k*.33),.032*j,-k*l/10+.017*sin(j*.52))
                            for j in range(11)] for k in range(11)],linen,root)
        for f in range(1,n+1,4):
            key(root,f,angles=(1.32*sin(.163*f),4.89*sin(f*.234+y)+12*damp(f,128,26,17),0))
    panel((-.852,1.951,2.36),(0,1.28,1.32),121,.674)
    panel((.39,-.048,1.4),(0,1.12,1.419),16,.721,(.831,.92,1.),False)
    def cam(f):
        if f<116:
            c=value([(1,(-.529,-.091,1.325)),(56,(-.33,-.051,1.438)),(86,(-.316,-.051,1.439)),
                       (103,(-.428,-.051,.799))],f)
            aim=value([(1,(0,1.21,1.287)),(52,(-.012,1.21,1.398)),(86,(-.066,1.17,1.362)),
                    (101,(-.122,1.01,.314)),(112,(-.131,.987,.211))],f)
            return c,aim,45,1.86*damp(f,99,21,14)
        c=value([(116,(.37,-.963,1.372)),(154,(.28,-1.096,1.305)),(176,(.36,-1.321,1.446))],f)
        return c,(.137,.918,1.363),38,1.35+4*damp(f,162,14,8)
    operate(scene,n,cam,3.7,.73)

