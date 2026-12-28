"""Field reportage, Connemara. The pilot and a local return one another's wave."""
from period8_tools import *
from period8_tailor import fit
from period8_tunic import dress
from period8_traverse import dust
import random
import bmesh


def prepare(s):
    # Work to the exposed edge of the cockpit. The leather at the far rim
    # gives him enough purchase to pull himself out of the buried seat.
    s["set_opts"].update(clones=[],ambient=.461,sky_e=.943,ground_c=[.754,.676,.546],
        tufts=183,sun=1.49,sun_rot=[61,0,-39],sun_soft=22,fill=760,
        masts=[[-19.,-9.,-2.],71.,18.],world=[.45,.476,.513],
        mist=dict(d=.0076,h=14.,c=(.872,.836,.732)))
    s.update(light_scale=.932,ambient_scale=.859,pos=[3.291,20.032,-.736],yaw=53)
    s['outfit']=dict(dark=.469)
    s['path']=[[1,[.009,.03,0]],[25,[0,0,.087]],[39,[.033,.017,.22]],[56,[.064,.021,.487]],
        [65,[.048,.014,.454]],[86,[.058,.012,.752]],[103,[.057,.023,.776]],
        [133,[.074,.028,.783]],[147,[.102,.066,.767]],[175,[.104,.071,.753]],[180,[.098,.064,.747]]]
    actor(s,1,"speak",[(1,.03),(31,.167),(55,.348),(63,.523),(84,.127),(111,.423),
        (119,.238),(134,.473),(139,.244),(145,.38),(152,.114),(174,.336)],
        [(1,-.48,-.36),(47,.32,-.43),(61,-.16,-.54),(81,.17,.17),(94,-.212,-.41),
            (119,-.473,-.136),(132,.417,-.183),(154,.071,-.08),(174,-.47,-.19)],
        [22,63,87,123,143,171],hair=False,hat=True,
        gripL=[(1,.33),(19,.16),(29,.41),(71,.49),(94,.23),(159,.22),(176,.37)],
        gripR=[(1,.11),(26,.29),(41,.43),(59,.65),(74,.296),(91,.28),
            (103,.134),(117,.06),(141,.082),(157,.103),(176,.19)])
    bend(s,pose("Head","x",(1,8),(31,21),(42,4),(53,12),(64,24),(85,-14),(96,3),
        (118,-8),(141,-4),(164,2),(180,7)),
        pose("Head","y",(1,-7),(46,17),(61,1),(76,-33),(93,-21),(117,-17),(143,9),(154,-2),(172,-26)),
        pose("Head","z",(1,-4),(42,7),(61,11),(86,-7),(121,-9),(133,9),(143,4),(179,4)),
        pose("Spine","x",(1,8),(19,9),(36,17),(76,3),(96,-6),(113,-9),(138,-7),(159,3),(175,8)),
        pose("Spine01","y",(1,-2),(47,2),(103,-11),(132,4),(166,-7)))
    s["reach"]=[dict(bone="LeftForeArm",keys=[
        [1,[3.592,20.422,.873],.786],[19,[3.583,20.441,.866],1.],
        [71,[3.579,20.463,.868],1.],[104,[3.568,20.457,.867],1.],[160,[3.574,20.431,.861],1.],
        [179,[3.569,20.436,.863],1.]]),
        dict(bone="RightForeArm",keys=[
        [1,[3.276,19.563,.792],.64],[12,[3.219,19.561,.821],1],
        [64,[3.217,19.563,.812],1],[78,[3.232,19.544,.839],1],
        [92,[3.324,19.516,1.073],1],[104,[3.473,19.495,1.52],1],
        [115,[3.472,19.779,1.874],1],[123,[3.57,19.57,1.832],1],
        [133,[3.481,19.766,1.916],1],[144,[3.554,19.509,1.803],1],
        [157,[3.535,19.713,1.842],1],[169,[3.621,19.501,1.461],1],
        [178,[3.561,19.683,1.294],.93]])]
    watcher,road,runner=s['extras']
    watcher.update(pos=[4.541,12.941,.011],yaw=181)
    watcher["reach"]=[dict(bone="RightForeArm",keys=[
        [1,[4.834,13.352,1.06],.42],[17,[4.856,13.291,1.18],.7],[31,[4.781,13.324,1.633],1.],
        [45,[4.606,13.2,1.932],1.],[57,[5.,13.156,1.841],1.],
        [71,[4.604,13.2,1.915],1.],[92,[4.96,13.103,1.821],1.],[120,[4.65,13.051,1.93],1.],
        [139,[5.009,13.105,1.826],.992],[159,[4.865,13.291,1.073],.71]])]
    road.update(pos=[5.838,10.238,-.047],yaw=176,path=[[1,[0,0,0]],[180,[.62,8.271,0]]])
    runner.update(pos=[10.214,21.891,.041],yaw=-73,path=[[1,[0,0,0]],[180,[-4.323,-1.142,0]]])
    for i,q in enumerate((watcher,road,runner)):
        q["outfit"].pop("hat",None)
        q["outfit"].pop("collar",None)
        if i:
            q["clips"]=[dict(clip="walking_man",src="../meshy/office_walking.glb",
                     **{"from":.8,"to":25.6},loops=10,speed=.838 if i==1 else .457)]
        actor(q,(7,10,6)[i],"speak" if i==0 else "calm",[(1,.11),(41,.58),(113,.32),(178,.69)],
            [(1,-.61,.08),(115,.05,.23),(140,.43,.083)], [17+i*11,81+i*17,147+i*14],
            cut="short04",hat=i<2,hair=i==2,lod="support",gripR=[(1,.31),(40,.024),(93,.08),(130,.03),(152,.19)])
        bend(q,pose("Head","y",(1,13-11*i),(35,-11+i*14),(71,-29),(102,3),(151,13),(172,-21)),
             pose("Head","x",(1,-7+i*8),(74,6-4*i),(137,-14+2*i)),
             pose("Spine","x",(1,4),(44,-9+7*i),(72,0),(137,-4),(176,6)))
    directions(s,"In a rush of grass and white mist an onlooker salutes a buried biplane. The last man in the seat finds a grip and waves back.",
        [(1,'a cold bog wind through grass, loose cable singing'),(10,'last shudder of a propeller'),
         (25,'turnbuckle rattles'),(39,'a distant hail'),(50,'cut to the wet engine'),
         (58,'rub of leather on the rim'),(66,'a harsh slip'),(73,'the spar takes his weight'),
         (90,'engine ticks quietly'),(101,'cut in past the brace'),(109,'cuff flaps'),
         (115,'first wave and a breath'),(139,'a rough reply, barely heard in wind'),
         (160,'salute coming down'),(174,'fingers catch the rim')],cuts=[50,101],wear=1.169,
         splice_strength=1.23,edge_flare=1.181)


def cap(a,n):
    hide=layered("Weathered hide",(.022,.011,.009),(.092,.053,.026),5,.006,.524,.029,.113)
    fur=layered("Fleece",(.189,.144,.093),(.649,.548,.388),6,.009,.951,0,.384)
    ring=layered("Frames",(.113,.061,.023),(.56,.371,.16),9,.028,.375,.629)
    lens=L.mat("Green glass",(.039,.061,.063),metal=.54,rough=.16)
    thread=L.mat("Waxed linen",(.231,.153,.083),rough=.813)
    arm=a["arm"]
    head=arm.data.bones["Head"].head_local*arm.matrix_local.to_scale().x
    root=bind(a,"Head","Goggles",head+V((0,-.028,.089)))
    def edge(p,t,i):
        return p[0],p[1],p[2]+max(0.,-sin(t))**2*(.124,.095,.061,.033,.019,.013,.007,.005,.0)[i]
    rings("Flying hood",[(.091,.093,-.079),(.099,.101,-.041),(.098,.106,-.011),(.098,.103,.033),
         (.103,.108,.084),(.093,.097,.111),(.069,.081,.128),(.043,.064,.133),(.0,.0,.142)],hide,root,68,edge)
    for x in (-.051,.051):
        prop(rope("Joined seams",[(x-.2*x*sin(t),.103*cos(t),.025+.081*sin(t))
             for t in (i*pi/24 for i in range(25))],thread,.0027),root)
    rings("Headband",[(.106,.111,.042),(.107,.114,.056),(.107,.113,.078),(.103,.111,.086)],
        hide,root,48,lambda p,t,i:(p[0],p[1],p[2]+.013*sin(t)))
    for d in (-1,1):
        for r,x,w,m in ((.054,.093,.017,fur),(.049,.098,.018,hide),(.021,.108,.008,ring)):
            prop(rolled(L.cyl("Ear cover",r,w,(d*x,.002,-.018),m,36,(0,90,0)),.002),root)
        g=prop(pivot("Pince",(.046*d,-.106,.077),22*d),root)
        g.rotation_euler.x=-.131
        g.scale=(1.,1.,.79)
        for r,y,w,m in ((.046,.002,.023,hide),(.043,-.009,.014,ring),(.039,-.017,.012,hide),
                    (.037,-.019,.009,lens)):
            prop(rolled(L.cyl("Rim",r,w,(0,y,0),m,48,(90,0,0)),.002),g)
        prop(rope("Leather tabs",[(d*.094,.001,-.053),(d*.082,-.029,-.091),(d*.056,-.063,-.115),
                    (d*.041,-.069,-.117)],hide,.008),root)
    prop(rod("Bridge",(-.024,-.127,.081),(.024,-.127,.081),.0045,ring),root)
    prop(rope("Tab",[(-.044,-.066,-.118),(0,-.072,-.121),(.044,-.066,-.118)],hide,.006),root)
    prop(L.cyl("Snap",.007,.006,(.046,-.077,-.116),ring,20,(90,0,0)),root)
    # A loose leather tab, kicked by the wind in the last wave.
    tail=prop(pivot("Buckle",(-.074,-.044,-.096)),root)
    box("Strap",(.021,.004,.118),(-.001,0,-.056),hide,tail)
    for j in range(4):
        prop(L.cyl("Eyelet",.003,.006,(0,0,-.099+.013*j),ring,12,(90,0,0)),tail)
    for f in range(1,n+1,3):
        key(tail,f,angles=(-21+12*sin(f*.21),32+9*cos(f*.26),-16))


def engine(frame,n,sign,iron,wood,gun,paint,brass):
    x=3.3*sign
    gear=prop(pivot("Governor",(x,-.943,2.4)),frame)
    for j in range(27):
        box("Radiator fin",(.011,.017,.941),(x-.335+.026*j,-1.124,2.4),iron,frame)
    for j in range(12):
        box("Honeycomb",(.68,.011,.006),(x,-1.115,1.967+.077*j),gun,frame)
    for r,y,d,m in ((.126,-.056,.039,gun),(.114,.017,.114,iron),(.109,.079,.023,gun),
            (.086,.096,.018,brass),(.057,.114,.026,gun),(.029,.132,.021,iron)):
        prop(rolled(L.cyl("Flange",r,d,(0,y,0),m,40,(90,0,0)),.003),gear)
    for k in range(8):
        t=k*tau/8
        prop(L.cyl("Bolt",.01,.025,(.074*cos(t),.099,.074*sin(t)),iron,6,(90,0,0)),gear)
    for k in range(4):
        short=k==2 and sign==1
        blade=prop(pivot("Root",(0,0,0)),gear)
        blade.rotation_euler.y=-k*pi/2.
        grid=[]
        for i in range(32):
            t=i/31
            r=.066+( .611 if short else 1.46)*t
            shape=r/1.53
            pitch=.968-.86*shape
            w=.071+.091*sin(shape*pi*.937)
            if not short:
                w*=1-.913*max(0.,(shape-.914)/.086)**2
            row=[]
            for j in range(20):
                s=tau*j/20
                y=.032*cos(s)
                z=.036*shape+w*sin(s)
                row.append((r+(.042*sin(s*6+.231) if short and i==31 else 0),
                    y*cos(pitch)-z*sin(pitch),z*cos(pitch)+y*sin(pitch)))
            grid.append(row)
        plate=skin("Bent ash",grid,wood,blade,True)
        if short:
            for j in range(8):
                y=.075-.022*j
                prop(rod("Splinter",(.638,y,-y),(.748+.066*sin(j),y+.012,-y),.009,paint,.0021),blade)
        else:
            skin("Varnished tip",grid[-3:],brass,blade,True).scale=(1.0007,1.011,1.014)
        skin("Fracture" if short else "Tip",[grid[-1],[(r,0,.029)]*20],paint if short else brass,blade,True)
    for f in range(1,n+1):
        s=damp(f,8,13,14) if sign==1 else damp(f,27,19,17)
        key(gear,f,angles=(0,(-14 if sign==1 else 7)+s*18,0))
    for d in (-1,1):
        for j in range(5):
            y=-1.711-.341*j
            p=(x+d*.371,y,2.71)
            q=(x+d*.493,y,2.62)
            prop(rod("Exhaust",p,q,.052,gun),frame)
            prop(rod("Vent",q,(x+d*.493,y-.207,2.61),.055,gun),frame)
        for j in range(3):
            y=-1.599-.703*j
            box("Mount",(.934,.047,.058),(x,y,2.),iron,frame)


def airframe(n):
    p=bpy.data.objects["vimy_root"]
    ob=bpy.data.objects["vimy"]
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    oldprop=[f for f in bm.faces if ob.data.materials[f.material_index].name.startswith("h19_prop")]
    top=[]
    for f in bm.faces:
        x,y,z=f.calc_center_median()
        if abs(x)<.535 and -2.04<y<-1. and 1.91<z<2.052:
            top.append(f)
    bmesh.ops.delete(bm,geom=oldprop+top,context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    iron=layered("Steel",(.117,.112,.09),(.287,.26,.22),9,.008,.38,.641)
    gun=layered("Black iron",(.021,.014,.009),(.081,.079,.063),7,.019,.43,.64)
    ash=layered("Ash",(.069,.037,.014),(.286,.121,.046),3,.007,.39)
    paint=layered("Dope",(.24,.202,.138),(.511,.436,.31),6,.005,.811)
    brass=layered("Lead",(.226,.118,.041),(.773,.498,.174),8,.015,.337,.7)
    leather=layered("Padded rim",(.033,.019,.014),(.162,.064,.023),7,.013,.573)
    # The original cockpit was a grey rectangle. Cut the fabric away so
    # we can look down inside the machine as he starts to stand up.
    lining=layered("Slats",(.036,.025,.016),(.146,.092,.046),7,.012,.66)
    box("Well",(.979,.96,.039),(0,-1.53,1.172),gun,p)
    box("Windshield base",(1.231,.493,.051),(0,-.848,1.951),paint,p)
    box("Deck",(1.226,1.041,.039),(0,-2.524,1.964),paint,p,rot=(-1,0,0))
    box("Seat",(.709,.103,.887),(0,-1.944,1.693),leather,p,rot=(-6,0,0),edge=.049)
    box("Pilot cushion",(.378,.135,.211),(0,-1.945,2.083),leather,p,edge=.046)
    box("Instruments",(.941,.069,.477),(0,-1.104,1.719),lining,p)
    for j in range(-3,4):
        x=.116*j
        for r,y,w,m in ((.047,-1.138,.019,brass),(.04,-1.151,.008,gun)):
            prop(L.cyl("Gauge",r,w,(x,y,1.879),m,24,(90,0,0)),p)
    for d in (-1,1):
        box("Lining",(.034,.925,.793),(.486*d,-1.527,1.563),lining,p)
        box("Lip",(.141,.921,.052),(.55*d,-1.541,1.961),ash,p)
        for j in range(5):
            box("Brace",(.053,.026,.771),(.476*d,-1.177-j*.174,1.564),iron,p)
        box("Drip channel",(.048,2.879,.045),(.608*d,-1.811,1.927),ash,p)
        for j in range(8):
            prop(L.cyl("Fuel cap",.021,.034,(d*.608,-1.244-.147*j,1.893),gun,20,(0,90,0)),p)
        engine(p,n,d,iron,ash,gun,paint,brass)
        # The joints are picked out individually at each end of a strut.
        for x in (1.,3.3,6.4,9.3):
            for y in (-2.6,-4.6):
                for z in (1.082,3.819):
                    for u in (-1,1):
                        prop(L.cyl("Ferrule",.063,.034,(x*d,y,z+u*.051),gun,12),p)
                    prop(rod("Bolt",(x*d,y-.073,z),(x*d,y+.062,z),.017,iron),p)
            prop(rod("Bay diagonal",(x*d,-2.61,1.108),(x*d,-4.59,3.813),.007,gun),p)
        for j in range(24):
            x=(j+.5)*.423*d
            box("Tape",(.036,3.166,.006),(x,-3.45,3.883),paint,p,edge=.001)
            box("Tape",(.036,.021,.162),(x,-1.786,3.949),paint,p)
        # Extra turnbuckles at the cables that terminate near the
        # fuselage and fabric strips tied down at the aft edge.
        for j in range(13):
            t=j/12
            y=-3.268-8.716*t
            x=(.627-.431*t)*d
            z=2.009-.146*t
            box("Fuselage lacing",(.024,.04,.149),(x,y,z-.074),ash,p)
            prop(rod("Cross thread",(x,y,z),(-x,y,z),.008,gun),p)
        for y in (-1.853,-5.027):
            prop(rod("Stitched seam",(0,y,3.886),(10.31*d,y,3.886),.009,ash),p)
        # An upholstered rim to brace the hands. Small copper tacks on
        # the outside sit below the crease in the leather.
        prop(rod("Padding",(.527*d,-1.981,2.004),(.527*d,-1.071,2.004),.052,leather),p)
        for j in range(12):
            y=-1.938+.073*j
            prop(L.cyl("Copper",.008,.025,(.575*d,y,2.018),brass,10,(0,90,0)),p)
        for k in range(6):
            r=-1.596-.072*k
            prop(rod("Vent",(.628*d,r,1.687),(.628*d,r-.016,1.857),.014,gun),p)
    prop(rod("Front roll",(-.529,-1.071,2.098),(.529,-1.071,2.098),.043,leather),p)
    prop(rod("Rear roll",(-.529,-2.,2.032),(.529,-2.,2.032),.043,leather),p)
    # A loose guy shakes its sleeve in the wind beyond the smashed airscrew.
    loose=rope("Loose stay",[(0,0,0)]*13,gun,.009)
    loose.parent=p
    cap=prop(pivot("Turnbuckle",(0,0,0)),p)
    prop(L.cyl("Eye",.031,.176,(0,0,0),iron,16),cap)
    prop(L.cyl("Seat",.035,.051,(0,0,.004),brass,12),cap)
    for f in range(1,n+1,3):
        amp=.172*sin(f*.291)+.131*sin(f*.083)+.433*damp(f,19,16,15)
        for j,q in enumerate(loose.data.splines[0].points):
            t=j/12
            x=6.4+1.021*t+.196*t*sin(t*2.1+f*.073)+amp*t
            z=3.851-t*1.536+.117*amp
            y=-2.602+.071*t-amp*t*t
            q.co=(x,y,z,1.)
            q.keyframe_insert("co",frame=f)
        key(cap,f,(x,y,z),(-4+amp*17,-23-22*amp,0))
    # Several short flaps of failed aircraft dope along the damaged side.
    for j in range(5):
        tab=prop(pivot("Loose end",(4.819+.349*j,-1.771,3.894)),p)
        width=.078+.034*sin(j)
        grid=[[(width*u,.067*t,-t*(.211+.119*sin(u*5+.21*j))) for u in (-.61,-.176,.19,.431,.533)]
            for t in (.0,.4,.81,1.)]
        skin("Canvas",grid,paint,tab)
        for f in range(1,n+1,3):
            key(tab,f,angles=(126+36*sin(f*.171+j*1.17),15*sin(f*.47+j),17*cos(f*.23+j)))


def churn():
    """Rift through cohesive peat. Thin, torn turf over streaks of wet clay."""
    rng=random.Random(4331)
    peat=layered("Peat",(.029,.018,.011),(.154,.082,.049),17,.009,.691,.024)
    wet=layered("Silt",(.044,.026,.012),(.126,.089,.031),38,.012,.496,.082)
    hay=layered("Torn turf",(.091,.071,.031),(.291,.233,.117),16,.009,.918)
    for center,rx,ry,h,mat in ((V((4.949,19.916,-.043)),1.907,1.729,.434,peat),
            (V((3.641,17.965,-.031)),1.437,.474,.241,wet),
            (V((3.873,16.996,-.044)),.591,1.219,.193,peat)):
        grid=[];scatter=[]
        for i in range(-28,29):
            row=[]
            for j in range(-25,26):
                u,v=i/28,j/25
                x,y=rx*u,ry*v
                d=u*u+v*v
                contour=.79+.293*sin(x*9+y*.4)*sin(y*4.13-x*2)
                top=h*(1.-d)*contour+.037*sin(17*x+9*y)+rng.uniform(-.024,.041)
                p=center+V((x,y,top))
                row.append(p)
                if top>.047 and rng.random()<.065:
                    scatter.append((p,rng.random()))
            grid.append(row)
        mound=skin("Clod",grid,mat)
        mound.data.flip_normals()
        pieces=[]
        for p,t in scatter:
            for k in range(3):
                a=rng.random()*tau
                v=V((cos(a)*.014,sin(a)*.009,0))
                point=p+V((.031*cos(a),.037*sin(a),.023+.084*t))
                pieces.extend([p-v,p+v,point])
        mesh=bpy.data.meshes.new("Torn grass")
        mesh.from_pydata(pieces,[],[(i,i+1,i+2) for i in range(0,len(pieces),3)])
        mesh.materials.append(hay)
        ob=bpy.data.objects.new("Grass at the lip",mesh)
        bpy.context.scene.collection.objects.link(ob)
    for i in range(37):
        x=rng.uniform(4.127,6.714)
        y=rng.uniform(16.21,20.43)
        ob=L.ball("Torn peat",rng.uniform(.037,.143),(x,y,-.036),peat if i%3 else wet,
                  2,(1.43,rng.uniform(.619,1.617),.793))
        for v in ob.data.vertices:
            v.co*=rng.uniform(.813,1.191)
        ob.rotation_euler.z=rng.uniform(-1.7,1.7)

def heather(n):
    rng=random.Random(603)
    turn=[layered("Grass straw",(.119,.091,.034),(.519,.41,.171),8,.012,.88),
          L.mat("Olive",(.167,.16,.068),rough=.831),
          L.mat("Reed",(.211,.148,.063),rough=.89)]
    def level(x,y):
        # Close over the original undulating turf and reduce the slope
        # over the path the two marsh hands use in the foreground.
        low=.14*sin(x*.31+1.2)*sin((y-30.)*.27)+.052*sin(x*.9+(y-30)*.6)-.048
        curb=max(0.,min(1.,(4.4-abs(x-5.5))*.48))
        return low*(1-curb)-curb*.036
    ground=bpy.data.objects["bog_ground"].data
    for v in ground.vertices:
        x,y=v.co.x,v.co.y+30
        if abs(x-5.5)<4.4:
            v.co.z=level(x,y)
    ground.update()
    near_grass(level)
    # Clumps share a bend field, not a rubbery wave from base to tips.
    pts=[];faces=[];indices=[]
    for i in range(1147):
        x=rng.uniform(-5.9,10.2)
        y=rng.uniform(8.4,22.1)
        if i<67:
            x=2.934+rng.uniform(-.476,.431)
            y=rng.uniform(8.869,9.707)
        if 1.219<x<4.682 and 16.062<y<20.71:
            continue
        seed=V((x,y,level(x,y)-.039))
        size=rng.uniform(.126,.376)
        for j in range(11):
            t=rng.random()*tau
            h=size*rng.uniform(.7,1.3)
            floor=seed+V((rng.uniform(-.148,.147),rng.uniform(-.135,.159),0))
            w=V((-.007*sin(t),.007*cos(t),0))
            arc=V((.195*cos(t)+.061,.134*sin(t),0))
            l=len(pts)
            mid=floor+h*V((0,0,.714))+arc*.33
            pts.extend([floor+w,floor-w,mid-.73*w,mid+.73*w,floor+arc+V((0,0,h))])
            faces.extend([(l,l+1,l+2,l+3),(l+3,l+2,l+4)])
            indices.extend([rng.randrange(3)]*2)
    me=bpy.data.meshes.new("Reeds")
    me.from_pydata(pts,[],faces)
    for mat in turn:
        me.materials.append(mat)
    me.polygons.foreach_set("material_index",indices)
    me.update()
    grass=bpy.data.objects.new("Reeds",me)
    bpy.context.scene.collection.objects.link(grass)
    grass.shape_key_add(name="Root",from_mix=False)
    for j in (0,1):
        target=grass.shape_key_add(name="Gust",from_mix=False)
        for i in range(0,len(pts),5):
            x,y,z=pts[i]
            d=.061*cos(x*.843+y*1.181+j*pi*.5)
            for k in (2,3,4):
                target.data[i+k].co.x+=d*(1 if k==4 else .29)
                target.data[i+k].co.y-=d*.34*(1 if k==4 else .29)
        target.slider_min=-1
        for f in range(1,n+1,4):
            target.value=.734*sin(f*.128+j*pi*.5)+.257*sin(f*.33+2.31*j)
            target.keyframe_insert("value",frame=f)


def near_grass(level):
    # A separate foreground plate within the same camera. Avoid
    # disturbing the colour or ground below the cockpit after the cut.
    source=bpy.data.objects["bog_ground"]
    bed=source.copy()
    bed.data=source.data.copy()
    bpy.context.scene.collection.objects.link(bed)
    bed.name="Tiled turf"
    # Grid creation leaves a second, unit-square unwrap set for render.
    # Use the original metre-scale unwrap so each tuft of peat is a few
    # millimetres across in the wet ground instead of almost a metre.
    uv=bed.data.uv_layers[-1]
    uv.active_render=True
    uv.active=True
    earth=bed.data.materials[0]=source.data.materials[0].copy()
    tree=earth.node_tree
    tex=next(node for node in tree.nodes if node.type=="TEX_IMAGE")
    tex.interpolation="Linear"
    ground=tree.nodes.get("Principled BSDF")
    ground.inputs["Roughness"].default_value=.773
    grain=tree.nodes.new("ShaderNodeBump")
    grain.inputs["Distance"].default_value=.0097
    grain.inputs["Strength"].default_value=.387
    tree.links.new(tex.outputs["Color"],grain.inputs["Height"])
    tree.links.new(grain.outputs["Normal"],ground.inputs["Normal"])
    def gate(obj,first):
        for frame in (1,50):
            obj.hide_render=(frame==1)!=first
            obj.keyframe_insert("hide_render",frame=frame)
    gate(bed,True)
    gate(source,False)
    # A carpet of low sedges gives way to the path trodden by the men.
    # Blade tips and fruiting heads share an easterly gust.
    rng=random.Random(739)
    pts=[];faces=[];indices=[];bends=[]
    palette=[(.133,.097,.041),(.273,.207,.091),(.137,.141,.04),(.079,.067,.023),(.444,.327,.174)]
    for i in range(1697):
        x=rng.uniform(-1.4,6.1)
        y=rng.uniform(9.4,16.2)
        if i<317:
            x=2.49+rng.uniform(-1.1,.953)
            y=rng.uniform(9.661,11.951)
        mat=rng.randrange(4)
        tall=(i%29==7 and 10.1<y<14.4)
        for j in range(8):
            xx=x+rng.uniform(-.071,.071)
            yy=y+rng.uniform(-.103,.103)
            p=V((xx,yy,level(xx,yy)-.012))
            angle=rng.uniform(.0,tau)
            w=.009+rng.uniform(-.003,.004)
            h=rng.uniform(.093,.313)*(1.44 if tall else 1.)
            if 4.63<x<5.61:
                h*=.447
            width=V((w*sin(angle),-w*cos(angle),.0))
            sag=V((.023+.094*cos(angle),.081*sin(angle),.0))
            start=len(pts)
            for k,q in enumerate((.0,.56,1.)):
                m=p+V((.0,.0,q*h))+sag*q*q
                if k==2:
                    pts.append(m)
                    bends.append(1.)
                else:
                    pts.extend((m+width,m-width))
                    width*=.63
                    bends.extend((q*q,q*q))
            faces.extend(((start,start+1,start+3,start+2),(start+2,start+3,start+4)))
            indices.extend((mat,mat if rng.random()<.619 else rng.randrange(5)))
            if tall and j==1:
                axis=V((.0,.0,.041))+sag*.281
                begin=len(pts)
                width=width.normalized()*.0097
                pts.extend((m-width,m+width,m+axis+width*.731,m+axis-width*.731,m+axis*1.27))
                bends.extend((1.,1.,1.,1.,1.))
                faces.extend(((begin,begin+1,begin+2,begin+3),(begin+2,begin+3,begin+4)))
                indices.extend((4,4))
    mesh=bpy.data.meshes.new("Sedge")
    mesh.from_pydata(pts,[],faces)
    for j,col in enumerate(palette):
        mesh.materials.append(L.mat("Sedge "+str(j),col,rough=.873))
    mesh.polygons.foreach_set("material_index",indices)
    mesh.update()
    sedge=bpy.data.objects.new("Sedge",mesh)
    bpy.context.scene.collection.objects.link(sedge)
    sedge.shape_key_add(name="Rest")
    for j in range(2):
        shift=sedge.shape_key_add(name="Wind",from_mix=False)
        for i,(x,y,z) in enumerate(pts):
            offset=.054*bends[i]*sin(x*.843+y*1.181+j*1.571+.813)
            shift.data[i].co.x+=offset
            shift.data[i].co.y-=offset*.34
        shift.slider_min=-1.
        for f in range(1,53,4):
            shift.value=.713*sin(f*.128+j*1.57)+.216*sin(f*.33+2.31*j)
            shift.keyframe_insert("value",frame=f)
    gate(sedge,True)


def shoot(s,scene,actors,n):
    a=actors["patient"]
    dress(a,False,True,True,brace=True)
    cap(a,n)
    for j in range(3):
        grip=actors["extra"+str(j)]
        fit(grip,.109,j)
        if j in (0,1):
            rig=grip["arm"]
            basis=rig.data.bones["Head"].head_local*rig.matrix_local.to_scale().x
            peak=bind(grip,"Head","Flat cap",basis+V((0,-.027,.068)))
            from period8_tunic import _cap
            wool=layered("Tweed"+str(j),(.046,.031,.021),(.186,.167,.109),8,.008,.936)
            _cap(peak,7 if j==0 else 10,wool)
    palm(a,"Right",[(19,1.,(.173,-.954,-.091),(.962,.05,0)),(73,1.,(.178,-.92,-.066),(.92,.16,0)),
         (92,.16,(.431,-.113,.938),(.812,.05,.09)),(108,1.,(-.137,.169,.931),(.269,.911,-.08)),
         (121,1.,(.091,-.42,.878),(.41,.978,.31)),(133,1.,(-.103,.172,.917),(.338,.887,-.083)),
         (144,1.,(.256,-.36,.872),(.311,.961,.13)),(157,1.,(-.089,.227,.821),(.452,.961,-.21)),
         (177,.35,(.41,-.671,.24),(.433,.691,.27))])
    palm(a,"Left",[(1,1.,(.27,1.,-.163),(.961,-.14,.031)),(158,1.,(.41,.877,-.282),(.931,-.369,.046)),
        (180,1.,(.337,.874,-.093),(.88,-.243,.1))])
    airframe(n)
    heather(n)
    sky=bpy.data.objects["sky"]
    sky.scale.x*=1.287
    sky.scale.y*=1.11
    sky.rotation_euler.z=.389
    sky.location.x=-38
    for ob in scene.objects:
        if ob.name.startswith(("nose_mound","mud_clod","le_mud")):
            ob.hide_render=True
    churn()
    panel((6.091,18.029,3.466),(3.281,20.041,1.354),153,1.859,(1.,.826,.531))
    panel((2.209,21.377,2.69),(3.294,20.027,1.417),78,.733,(.764,.834,1.))
    panel((5.414,14.141,3.092),(2.83,16.597,1.316),181,1.714,(1.,.796,.611))
    scene.view_settings.exposure=.118
    def report(f):
        if f<50:
            loc=value([(1,(3.031,8.703,.247)),(13,(2.986,8.817,.503)),(32,(2.737,9.063,1.122)),
                (48,(2.651,9.213,1.428))],f)
            aim=value([(1,(1.981,15.912,.721)),(12,(1.94,15.728,1.132)),(36,(2.103,17.916,1.672)),
                (49,(2.714,18.67,1.553))],f)
            return loc,aim,28,-1.663,focus((2.928,9.873,.137),(2.761,16.319,1.073),
                value([(1,.051),(7,.174),(21,.539),(39,.927)],f))
        if f<101:
            loc=value([(50,(7.327,14.693,1.947)),(78,(6.862,15.237,1.692)),(98,(6.47,15.541,1.651))],f)
            return loc,(3.071,18.911,1.327),42,1.191,focus((2.747,16.69,1.119),a['bp']['Head'][f-1],
                value([(50,.18),(67,.63),(88,.937)],f))
        loc=value([(101,(4.379,18.134,1.142)),(121,(4.503,18.185,1.26)),
            (152,(4.831,18.353,1.317)),(179,(5.121,18.663,1.316))],f)
        aim=value([(101,(3.388,19.932,1.319)),(117,(3.467,19.891,1.568)),(138,(3.436,19.938,1.612)),
            (155,(3.469,19.96,1.601)),(176,(3.364,20.087,1.391))],f)
        return loc,aim,48,.813,a['bp']['Head'][f-1]
    operate(scene,n,report,6.184,.891)


ROLL={"hi_transatlantic":(prepare,shoot)}
