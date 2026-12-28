"""The Unsteady Lamp. May. The man, his bedside basin and an image broken
when the cot moves. The second oil lamp plays inside the mirrored depth."""
from period8_tools import *
from period8_station import hurricane
from period8_billet import shirt
import period8_ward as W
import random

Z=.594
C=V((-.253,-.693,.722))
HOOK=V((-.679,-.577,1.31))


def prepare(s):
    W.clear(s,137,.081)
    def take(rate,delay):
        return {"clip":"Cough_While_Sleeping","from":0,"to":40,
                "speed":rate,"hold":delay,"blend":5}
    s.update(pos=[.0,.0,Z+.014],yaw=90.,
             clips=[take(.941,9),take(.92,1),take(.78,6)])
    actor(s,4,"pain",[(1,.11),(26,.721),(34,.604),(48,.364),(57,.541),
          (69,.867),(79,.701),(92,.847),(102,.419),(122,.93),(147,.436),(160,.31)],
          [(1,.0,.0),(32,.23,.169),(48,-.239,.127),(57,.13,.27),(74,-.51,-.413),
           (82,-.67,-.517),(92,-.891,-.547),(112,-.671,-.937),
           (124,-.579,-.44),(131,-.731,-.311),(160,-.514,-.579)],
          [33,48,63,68,70,78,93,109,118,123,132],hat=False,tight_collar=False,
          cut="short04",gripR=[(1,.18),(31,.476),(44,.29),(53,.31),(63,.47),(72,.42),
             (79,.147),(87,.034),(92,.171),(112,.257),(122,.349),(139,.206),(168,.117)],
          gripL=[(1,.23),(21,.36),(48,.26),(71,.47),(86,.331),(122,.43),(147,.04)],
          lids=[(1,.969),(29,.917),(36,.483),(52,.017),(69,.481),
                (86,.134),(120,.76),(128,.379),(146,.571)])
    bend(s,pose("Head","y",(1,-36),(27,-17),(39,-11),(55,-13),(65,-21),(76,-19),
           (93,-49),(113,-54),(124,-29),(144,-51),(166,-47)),
         pose("Head","z",(1,-6),(31,7),(43,3),(68,-11),(103,6),(125,-5),(146,17)),
         pose("Spine","x",(1,.0),(27,3),(45,1),(71,6),(93,-4),(116,4),(123,8),(167,-1)))
    s["reach"]=[
       dict(bone="LeftForeArm",pole=(-.09,.75,.641),pole_angle=-136.,keys=[
          [1,[.037,.175,.854],1.],[27,[.041,.171,.871],1.],[46,[.043,.169,.854],1.],
          [71,[.049,.162,.897],1.],[89,[.043,.169,.862],1.],[119,[.037,.154,.906],1.],
          [139,[.043,.169,.846],1.]]),
       dict(bone="RightForeArm",pole=(-.157,-1.017,.851),pole_angle=-48.,keys=[
          [1,[-.077,-.186,.801],1.],[26,[-.113,-.165,.884],1.],
          [35,[-.128,-.194,.864],1.],[43,[-.163,-.194,.959],1.],
          [49,[-.277,-.213,1.046],1.],[55,dict(bone="Head",off=[.129,-.103,.182]),1.],
          [62,dict(bone="Head",off=[.147,-.103,.221]),1.],
          [73,dict(bone="Head",off=[.144,-.107,.234]),1.],
          [78,dict(bone="Head",off=[.137,-.117,.229]),1.],
          [81,[-.319,-.241,1.012],1.],[86,[-.247,-.347,.963],1.],
          [89,[-.209,-.427,.881],1.],[91,[-.221,-.481,.862],1.],
          [92,[-.227,-.4864,.834],1.],[93,[-.231,-.492,.839],1.],
          [95,[-.238,-.486,.836],1.],[99,[-.241,-.49,.826],1.],
          [101,[-.243,-.49,.825],1.],[104,[-.244,-.4872,.822],1.],
          [106,[-.244,-.491,.829],1.],[108,[-.244,-.493,.83],1.],[112,[-.237,-.498,.834],1.],
          [122,[-.249,-.494,.841],1.],[134,[-.237,-.495,.847],1.],
          [143,[-.231,-.496,.883],1.],[155,[-.221,-.491,.891],1.],
          [170,[-.237,-.468,.883],1.]])]
    directions(s,"Before dawn. A man wakes the lamp in his bedside basin. As the water stills, one finger lets go of two drops.",
        [(1,"pinpoint flame and a creak"),(26,"a first soft cough through the cot"),
         (44,"awake and drawing a long breath"),(69,"a cough into his sleeve"),
         (83,"bed squeaks"),(92,"palm slaps blue enamel and the ring bucks"),
         (97,"a little water spills out"),(104,"ring clinks against basin"),
         (122,"last open gasp"),(144,"drop from his fingers"),(158,"a second"),
         (162,"brief and shallow breath")],cuts=[33,81,108,137],dye="night",wear=.667)


def act(a):
    palm(a,"Left",[(1,1.,(.967,-.244,-.013),(.201,.98,-.117)),
             (170,1.,(.924,-.349,-.116),(.139,.979,-.114))])
    palm(a,"Right",[(1,1.,(.98,.043,-.189),(.143,-.91,.019)),
           (27,.96,(.739,.274,.438),(.051,-.964,.39)),
           (41,.913,(.619,.133,.721),(-.47,-.911,.036)),
           (46,1.,(-.131,.493,.851),(-.946,-.013,-.419)),
           (56,1.,(-.513,.839,.267),(-.819,-.316,.239)),
           (70,1.,(-.612,.844,.23),(-.816,-.314,.249)),
           (76,1.,(-.611,.839,.271),(-.817,-.311,.263)),
           (82,1.,(-.73,-.149,.557),(.015,-.871,-.239)),
           (87,1.,(-.519,-.81,.231),(.854,-.579,.127)),
           (91,1.,(-.216,-.913,-.301),(.983,-.22,.031)),
           (93,1.,(-.184,-.83,-.543),(.983,-.131,.103)),
           (96,1.,(-.18,-.91,-.286),(.981,-.164,.119)),
           (101,1.,(-.18,-.92,-.38),(.991,-.14,.231)),
           (108,1.,(-.131,-.91,-.479),(.987,-.166,.171)),
           (119,1.,(-.251,-.95,.107),(.968,-.229,.111)),
           (125,1.,(-.239,-.94,.082),(.967,-.241,.119)),
           (134,1.,(-.314,-.93,-.182),(.967,-.216,.163)),
           (146,1.,(-.36,-.864,-.179),(.943,-.191,.189)),
           (164,1.,(-.267,-.949,-.187),(.934,-.251,.098))])
    shirt(a,(.363,.33,.214),False,True)
def wash(a,n):
    enamel=W.tint("Cream",(.297,.309,.247),(.812,.756,.63),.003,.226)
    blue=L.mat("Cobalt",(.017,.056,.134),rough=.39,metal=.446)
    brass=W.brass()
    iron=W.rivet()
    # A wall bracket, two short pivot pins and the iron supporting hoop.
    wire=pivot("Cage",C)
    rod("Crook",(-.834,-.413,.486),(-.834,-.413,1.296),.012,iron)
    rope("Crook",[(-.834,-.413,1.287),(-.834,-.413,1.311),
          (-.831,-.426,1.348),(-.796,-.451,1.361),(-.691,-.534,1.361),
          (-.679,-.546,1.349),tuple(HOOK),(-.676,-.601,1.326)],brass,.008)
    for z in (.458,.492,.941):
        L.cyl("Joint",.017,.021,(-.834,-.413,z),brass,22)
    prop(rope("Basin ring",[(.158*cos(t),.158*sin(t),-.023) for t in
             (j*tau/89 for j in range(90))],iron,.0063),wire)
    for d in (-1.,1.):
        x=.127*d
        prop(rod("Underarm",(x,.079,-.037),(x,.268,-.275),.009,iron),wire)
        prop(rod("Underarm",(x,.079,-.027),(x,.268,-.059),.009,iron),wire)
        prop(rod("Pivot",(x,.268,-.04),(x,.268,-.29),.009,iron),wire)
        prop(rod("Fastening",(x,.249,-.237),(x,.311,-.237),.012,brass),wire)
    real=prop(pivot("Enamel",(.0,.0,.0)),wire)
    # From above, look straight through to the inverted practical below.
    # At a glancing angle the outer wall must still be opaque.
    enamel.use_backface_culling=True
    rings("Basin",[(.094,.094,-.116),(.111,.111,-.101),(.142,.142,-.061),
         (.157,.157,-.019),(.167,.167,.017)],enamel,real,89)
    rings("Lining",[(.167,.167,.017),(.161,.161,.012),(.157,.157,-.008)],
         enamel,real,89)
    rings("Blue lip",[(.161,.161,.009),(.171,.171,.014),(.173,.173,.021),
         (.171,.171,.026),(.164,.164,.025),(.162,.162,.019),(.16,.16,.013)],
         blue,real,89)
    rings("Band",[(.153,.153,-.035),(.155,.155,-.031),(.156,.156,-.029)],
           blue,real,89)
    for f in range(1,n+1):
        response=.03*cos(.461*f)+damp(f,26,9.,17.)*.87+6.7*damp(f,91,13.,11.)+1.5*damp(f,121,9.,14.)
        key(real,f,(.0,-.00061*response,-.00136*response),(-response,.3*response,.0))
    water(real,a,n)
    conjugate(n)


def mirror(f):
    return (.93+.11*sin(.37*f)+.083*sin(.131*f)
          +6.3*damp(f,23,10.,13.)+24.*damp(f,91,14.,14.)
          +7.9*damp(f,118,17.,14.)+13.1*damp(f,143,9.,6.)+7.8*damp(f,157,9.,4.))


def conjugate(n):
    hurricane(HOOK,n,3.7,1,91,.833)
    plane=pivot("Under water",(.0,.0,2*C.z))
    plane.scale=(1.,1.,-1.)
    prop(hurricane(HOOK,n,.41,1,91,.833),plane)
    for i in range(3):
        # Reflect the dark rafters without contaminating the view with floorboards.
        matte=L.mat("Sky below",(.012,.027,.039),rough=.897)
        bg=box("Roof below",(1.17,.287,.011),(-.73,-.831+.289*i,.109),matte)
        for f,state in ((1,False),(33,True),(137,False)):
            bg.hide_render=state
            bg.keyframe_insert("hide_render",frame=f)
    # A slight optical displacement across the inverted lamp. Use the same
    # object-space texture on the flame, the two risers and the iron cage.
    texture=bpy.data.textures.new("Slosh","CLOUDS")
    texture.noise_scale=.13
    texture.noise_depth=1
    mapping=pivot("Undertow",C)
    mapping.scale=(1.71,1.144,.611)
    for f in range(1,n+1,2):
        key(mapping,f,(-.031*sin(.257*f),.028*cos(.291*f),.0041*f))
    for ob in list(plane.children_recursive):
        if ob.type=="CURVE":
            copy=bpy.data.objects.new(ob.name+" on water",bpy.data.meshes.new_from_object(ob))
            bpy.context.scene.collection.objects.link(copy)
            copy.parent=ob.parent
            copy.matrix_basis=ob.matrix_basis
            ob.hide_render=True
            ob=copy
        if ob.type in ("MESH","LIGHT"):
            for f,state in ((1,False),(33,True),(137,False)):
                ob.hide_render=state
                ob.keyframe_insert("hide_render",frame=f)
        if ob.type!="MESH":
            continue
        mod=ob.modifiers.new("Refraction","DISPLACE")
        mod.direction="X"
        mod.texture=texture
        mod.texture_coords="OBJECT"
        mod.texture_coords_object=mapping
        mod.space="GLOBAL"
        for f in list(range(1,34,2))+list(range(137,n+1)):
            mod.strength=.031*mirror(f)
            mod.keyframe_insert("strength",frame=f)
    key_power(panel((-.736,-.91,.351),(-.661,-.538,.411),3.1,.211,(.67,.781,.93),False),
              [(1,3.2),(32,3.2),(33,.0),(136,.0),(137,3.2)])
    key_power(panel((-.816,-.441,.337),(-.673,-.519,.471),4.1,.379,(1.,.487,.241),False),
              [(1,4.1),(32,4.1),(33,.0),(136,.0),(137,4.1)])


def water(real,a,n):
    water=L.mat("Water",(.093,.139,.157),rough=.111,metal=.411,alpha=.389)
    pane=water.node_tree.nodes.get("Principled BSDF").inputs["Alpha"]
    for f,d in ((1,.374),(32,.374),(33,.923),(136,.923),(137,.374)):
        pane.default_value=d
        pane.keyframe_insert("default_value",frame=f)
    spec=L.mat("Spatter",(.297,.387,.447),rough=.083,metal=.547)
    def grid(f):
        rows=[]
        for i in range(31):
            r=.0001+.16*i/30.
            row=[]
            for j in range(89):
                t=tau*j/89
                x,y=r*cos(t),r*sin(t)
                noise=.00071*cos(91*x+63*y+f*.4)
                roll=.0161*y*mirror(f)+.00211*x*sin(f*.14)
                for k,x0,y0,force in ((26,.0,.17,.0037),(91,.0,.14,.021),
                         (97,.031,.119,.0061),(122,-.031,.161,.0037),
                         (144,-.034,.051,.011),(158,-.025,.049,.009)):
                    dt=(f-k)/30.
                    if dt<0 or dt>.7:
                        continue
                    dist=((x-x0)**2+(y-y0)**2)**.5
                    noise+=force*exp(-4.7*dt-189.*(dist-.864*dt)**2)*sin(103.*dist-91.*dt)
                edge=max(.0,(r-.15)*81.)
                row.append((x,y,.00371*edge*edge+(roll+noise)*(1.-.717*edge)))
            rows.append(row)
        return rows
    pool=skin("Trembling",grid(-9),water,real,True)
    pool.shape_key_add(name="Flat")
    for f in list(range(1,35,2))+list(range(79,114,2))+list(range(121,n+2,2)):
        wave=pool.shape_key_add(name="Wave",from_mix=False)
        for v,p in zip(wave.data,[p for row in grid(f) for p in row]):
            v.co=p
        for frame,w in ((f-2,.0),(f,1.),(f+2,.0)):
            wave.value=w
            wave.keyframe_insert("value",frame=frame)
    rng=random.Random(4371)
    for j in range(91):
        small=j>61
        k=93+j%5 if not small else 144 if j%2 else 158
        if small:
            p=V((-.034,.051,.0)) if j%2 else V((-.025,.049,.0))
            v=V((rng.uniform(-.176,.176),rng.uniform(-.197,.28),rng.uniform(.174,.716)))
        else:
            p=V((rng.uniform(-.071,.079),rng.uniform(.07,.124),.0171))
            v=V((rng.uniform(-1.272,.947),rng.uniform(-1.947,.031),rng.uniform(.317,1.411)))
        drop=prop(L.ball("Fleck",rng.uniform(.00081,.0027),p,spec,2),real)
        for f in range(k-1,k+16):
            dt=(f-k)/30.
            q=p+v*dt+V((.0,.0,-4.901*dt*dt))
            hide=dt<.0 or (q.xy.length<.15 and q.z<.0) or dt>.41
            key(drop,f,q,scale=.001 if hide else (1.,1.,1.2+abs(dt-.162)*4.7))
    for j,p,z in ((144,(-.034,.051,.0),.062),(158,(-.025,.049,.0),.083)):
        drip=prop(L.ball("Drip",.0036,p,spec,3),real)
        for f in range(j-8,j+2):
            dt=(f-j)/30.+(z/4.901)**.5
            q=V(p)+V((.0,.0,z-4.901*max(.0,dt)**2))
            key(drip,f,q,scale=.001 if f>j or f<j-6 else (1.,1.,1.23+dt*7.))
def direct(s,scene,actors,n):
    a=actors["patient"]
    act(a)
    W.hall(s,n,137,.353,(.477,.63,.919),.0231)
    root=W.cot(.0,.0,Z,"8",hang=False)
    W.cushion(root,n,.109,[(1,.78),(26,.0),(42,.34),(49,.83),
                (71,.0),(83,.33),(94,.89),(105,.71),(123,.0),(149,.53),(163,.79)])
    W.bedroll(root,n,.057,.286,(.211,.224,.163),
                [(1,.31),(27,.93),(49,.14),(71,.87),(92,.074),(103,.091),(121,.96),(152,.17)])
    for y in (1.213,2.39):
        p=W.cot(-.031,y,.569,"10" if y<2. else "12",hang=False)
        W.cushion(p,n,.087)
    wash(a,n)
    panel((-.719,-.537,1.381),(-.197,-.136,.914),7.1,.434,(.461,.73,.997),True,.211)
    panel((-.673,.416,1.641),(-.377,-.163,.764),13.1,.674,(.614,.763,.989))
    panel((.43,-.119,1.734),(-.57,-.039,.781),7.9,.427,(.609,.717,1.))
    panel((.017,-1.117,1.497),(-.273,-.631,.708),8.7,.379,(.667,.751,.918))
    panel((-.139,-.731,1.436),(-.173,-.517,.771),4.1,.173,(1.,.619,.371),False,.063)
    scene.view_settings.exposure=-1.013
    def view(f):
        p=a["bp"]["Head"][f-1]+V((-.053,-.037,.077))
        h=a["bp"]["RightHand"][f-1]
        if f<33 or f>=137:
            eye=C+V(value([(1,(.363,-.134,.311)),(24,(.317,-.086,.277)),
                   (32,(.281,-.089,.251)),(137,(.327,-.119,.294)),(148,(.316,-.091,.271)),
                   (160,(.294,-.071,.254)),(170,(.277,-.067,.236))],f))
            pt=C+V((.0,.009+.013*damp(f,26,16.,9.),.0))
            k=value([(1,.95),(16,.88),(27,.13),(137,.0),(158,.0),(170,.81)],f)
            t=focus(pt,(-.679,-.577,.351),k)
            return eye,pt,49,1.434,t
        if f<81:
            eye=value([(33,(.076,-.866,1.337)),(47,(.017,-.691,1.39)),
                (58,(-.076,-.531,1.457)),(69,(-.137,-.493,1.439)),(80,(-.191,-.577,1.329))],f)
            k=focus(p,h,value([(33,.379),(52,.459),(71,.229),(80,.467)],f))
            return eye,k,47,-4.017,p
        if f<108:
            eye=value([(81,(.446,-.937,1.291)),(91,(.283,-.961,.913)),(99,(.181,-.937,.896)),
                     (107,(.089,-.962,.974))],f)
            k=focus(h,C,value([(81,.23),(91,.479),(100,.539),(107,.37)],f))
            return eye,k,53,4.167+3.*damp(f,92,17.,11.),k
        eye=value([(108,(-.439,-.397,1.284)),(119,(-.479,-.409,1.374)),
             (127,(-.497,-.414,1.414)),(136,(-.533,-.391,1.261))],f)
        return eye,p,56,-1.271,p
    operate(scene,n,view,11.7,.171)


ROLL={"sy_pneumonia":(prepare,direct)}
def comb(a):
    """The temple of this face sits about half a millimetre outside the
    short crop under one oblique angle. Give the hair a close, smooth lift."""
    hair=next((ob for ob in a["arm"].children if ob.name.startswith("Hair")),None)
    if hair is None:
        return
    mesh=hair.data
    channels=[mesh.vertices]
    if mesh.shape_keys:
        channels.extend(block.data for block in mesh.shape_keys.key_blocks)
    for i,vertex in enumerate(mesh.vertices):
        x,y,z=vertex.co*a["scale"]
        d=exp(-((abs(x+.004)-.072)/.029)**2-((y+.077)/.036)**2-((z-1.596)/.031)**2)
        dx=V((.0031 if x>0 else -.0031,-.0007,.0005))*(d/a["scale"])
        for arr in channels:
            arr[i].co+=dx
    mesh.update()

