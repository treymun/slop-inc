"""A signal reaches the parlour. Tuned valve, hand, receiver and listeners."""
from period8_tools import *
from period8_tailor import fit
from period8_scribe import _skin
from period8_traverse import dust
import bmesh
import random


DIAL=V((-.447,2.866,.958))
TUNE=[(1,-19),(10,-17),(23,12),(31,14),(41,-3),(54,8),(66,6),(80,11),
      (106,11),(112,13),(121,8),(143,9),(153,11),(180,10)]


def wrist(f):
    return list(DIAL+Matrix.Rotation(radians(value(TUNE,f)),3,"Y")@V((.021,-.112,-.061)))


def prepare(s):
    s.update(pos=[-.671,2.636,-.046],yaw=168,light_scale=.94,ambient_scale=.481)
    s["set_opts"].update(lamp=[-.99,3.247],lamp_e=9.,fire_light=13.,fill=11.,ambient=.19,
         chairs=[[.597,3.79,-46]],paper_on_table=False)
    s["outfit"].pop("collar",None)
    listener,woman=s["extras"]
    listener["outfit"].pop("phones",None)
    listener["outfit"].pop("collar",None)
    listener.update(pos=[-.074,3.747,.019],yaw=-13)
    woman.update(pos=[.253,3.727,-.014],yaw=-46)
    actor(s,6,"calm",[(1,.07),(63,.11),(86,.49),(116,.18),(168,.43)],
          [(1,-.03,-.53),(62,.079,-.4),(87,-.71,.37),(108,-.33,-.53),
           (131,.211,.14),(153,-.79,.21)], [7,56,98,134],hands='L',cut="short04",
          gripL=[(1,.13),(29,.07),(69,.13),(112,.19),(153,.093),(178,.18)])
    actor(listener,11,"speak",[(1,.01),(55,.03),(73,.617),(81,.26),(96,.13),(123,.05),
             (127,.32),(132,.13),(138,.54),(145,.09),(152,.18),(167,.02)],
          [(1,-.32,-.21),(41,-.31,-.38),(62,.06,.01),(87,.56,-.212),
           (111,-.16,-.09),(123,.47,-.08),(154,.72,.09),(170,.431,-.14)],
          [19,55,93,136,169],cut="short04",
          gripL=[(1,.27),(48,.43),(72,.26),(117,.19),(147,.21),(166,.093)])
    actor(woman,4,"calm",[(1,.02),(77,.26),(88,.39),(114,.12),(130,.34),(156,.67),(180,.31)],
          [(1,-.07,-.26),(57,-.144,-.19),(81,-.31,.43),(92,-.62,.29),(130,-.39,.374),
           (147,-.033,-.144),(159,-.69,.31),(180,-.362,.23)], [27,67,101,141,170],
          cut="ponytail01",gripL=[(1,.361),(83,.347),(109,.18),(144,.32),(162,.31)])
    bend(s,pose("Spine02","x",(1,1),(31,3),(55,1),(87,-2),(116,1),(149,-3),(176,-2)),
        pose("Head","x",(1,-18),(31,-11),(58,-17),(87,-38),(113,-16),(131,-35),(151,-42),(174,-36)),
        pose("Head","y",(1,-13),(47,-11),(69,-23),(95,-27),(111,-7),(141,-36),(167,-52),(178,-39)))
    s["reach"]=[dict(bone="RightForeArm",keys=[[f,wrist(f),1.] for f in range(1,181)]),
        dict(bone="LeftForeArm",keys=[[1,[-.961,2.727,.824],1.],[65,[-.954,2.716,.813],1.],
            [121,[-.94,2.708,.811],1.],[179,[-.949,2.716,.811],1.]])]
    bend(listener,pose("Head","x",(1,15),(49,16),(65,1),(97,11),(123,8),(141,12),(167,-1),(178,7)),
         pose("Head","y",(1,-4),(44,-9),(74,3),(101,-7),(122,11),(146,38),(178,51)),
         pose("Head","z",(1,3),(44,6),(73,13),(92,9),(112,-7),(153,-3)),
         pose("Spine","x",(1,4),(47,6),(75,-1),(106,1),(133,2),(164,11)))
    listener["reach"]=[dict(bone="LeftForeArm",keys=[[1,[.216,3.619,1.17],.39],
            [24,[.182,3.53,1.331],.617],[49,[.103,3.692,1.491],1.],
            [74,[.092,3.699,1.479],1.],[99,[.105,3.709,1.471],1.],
            [128,[.115,3.698,1.451],.99],[147,[.17,3.473,1.231],.71],[169,[.23,3.463,1.039],.82]])]
    bend(woman,pose("Head","x",(1,3),(79,7),(92,-29),(108,-15),(136,-8),(144,-4),(159,-36),(180,-28)),
        pose("Head","y",(1,-7),(65,4),(92,-19),(123,-12),(149,6),(170,-22)),
        pose("Spine","x",(1,0),(76,1),(112,9),(141,13),(178,8)))
    directions(s,"The family keeps the room quiet for the tuner. The first man to hear the signal forgets to lower his hand.",
        [(1,'coal shifting under a quiet clock'),(10,'bakelite brush turns'),(24,'dry click at end of search'),
         (36,'valve hum and radio static'),(48,'short dial correction'),(55,'faint signal whistles up'),
         (66,'hard cut, headphones recover a repeating broken syllable'),(77,'a small gasp in the headphones'),
         (97,'floorboard settles under the watcher'),(113,'dial scrapes again'),(128,'cut to receiver'),
         (140,'low murmured response, barely audible'),(149,'hand drops from earpiece'),
         (163,'chair creaks, breath comes in')],cuts=[66,128],dye="amber",wear=.849,edge_flare=.39)


def tuning_hand(a,driver):
    for m in a['meshes']:
        groups={g.index for g in m.vertex_groups if 'RightHand' in g.name}
        ids=[v.index for v in m.data.vertices if sum(g.weight for g in v.groups if g.group in groups)>.31]
        if not ids:
            continue
        bm=bmesh.new()
        bm.from_mesh(m.data)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm,geom=[bm.verts[k] for k in ids],context="VERTS")
        bm.to_mesh(m.data)
        bm.free()
    leather=L.mat("Fine hands",(.602,.324,.211),rough=.616,spec=.238)
    nail=L.mat("Half moons",(.704,.431,.32),rough=.544)
    hand=_skin("Resonance",leather,[
        ((21,-119,-61),(31,33,29)),((21,-91,-46),(35,37,31)),
        ((20,-66,-32),(42,29,26)),((-3,-72,-29),(23,24,21))
    ],[
        [(-4,-74,-33,17),(-19,-58,-28,14),(-32,-39,-21,12),(-33,-18,-12,11)],
        [(-6,-59,-26,13),(-10,-48,5,11),(-8,-31,29,11),(-11,-9,34,9)],
        [(14,-59,-22,13),(12,-45,5,11),(12,-29,27,10),(9,-8,34,9)],
        [(33,-61,-21,11),(33,-44,3,10),(31,-29,17,9),(26,-9,25,9)],
        [(49,-68,-27,11),(51,-49,-7,10),(49,-36,4,9),(41,-29,11,8)]
    ])
    hand.parent=driver
    for x,y,z in [(-.011,-.013,.042),(.009,-.012,.042),(.026,-.013,.033),(.041,-.034,.019)]:
        prop(L.ball("Nail",.0068,(x,y,z),nail,3,(.81,1.14,.221)),driver)
    prop(L.ball("Thumb nail",.008,(-.043,-.022,-.013),nail,3,(.23,1.,.72)),driver)


def cabinet(a,n):
    # Free-standing receiver on a footed mahogany case. All coordinates in
    # metres. A rack and tuning scale are geared directly to the hand.
    wood=layered("Polished mahogany",(.041,.017,.009),(.231,.076,.029),3,.007,.398)
    gilt=layered("Dial brass",(.128,.066,.026),(.693,.434,.179),7,.016,.361,.663)
    ebony=L.mat("Bakelite",(.021,.014,.009),rough=.382)
    paper=L.mat("Carved ivory",(.762,.655,.43),rough=.641)
    slate=layered("Cabinet",(.011,.012,.009),(.056,.033,.021),7,.014,.532)
    pin=L.mat("Thin nickel",(.309,.297,.241),rough=.337,metal=.671)
    glass=L.mat("Prototype valve",(.34,.269,.119),rough=.123,alpha=.228)
    filament=L.mat("Coil",(.641,.223,.066),rough=.384,emit=(1,.362,.079),emit_strength=.32)
    for x in (-.838,-.347):
        for y in (2.948,3.178):
            L.cyl("Foot",.027,.026,(x,y,.778),ebony,28)
    box("Mahogany chest",(.623,.316,.298),(-.603,3.086,.943),wood,edge=.011)
    for z in (.791,1.098):
        box("Bead",(.641,.331,.018),(-.603,3.086,z),wood,edge=.006)
        box("Fillet",(.628,.312,.0031),(-.603,3.085,z+.012),gilt,edge=.0012)
    box("Front panel",(.591,.012,.252),(-.599,2.925,.944),slate,edge=.004)
    for z in (.837,1.055):
        for x in (-.879,-.313):
            L.cyl("Screw",.005,.008,(x,2.919,z),gilt,20,(90,0,0))
            box("Slot",(.007,.002,.001),(x,2.915,z),ebony,rot=(0,33,0))
    driver=pivot("Dial linkage",DIAL)
    for j,x in enumerate((-.751,DIAL.x)):
        mount=driver if j else pivot("Rheostat",(x,DIAL.y,DIAL.z),17)
        for r,d,y,m in [(.099,.005,.049,gilt),(.095,.004,.046,ebony),
                   (.079,.003,.044,paper),(.056,.004,.04,ebony),(.052,.003,.037,slate)]:
            rolled(L.cyl("Scale",r,d,(x,2.866+y,.958),m,72,(90,0,0)),.00071)
        for i in range(41):
            t=(i-20)*.124
            r=.069
            box("Graduation",(.0016,.001,.016 if i%5==0 else .009),
                (x+r*sin(t),2.907,.958+r*cos(t)),ebony,rot=(0,t*180/pi,0),edge=0)
        for r,d,y,m in [(.039,.007,.033,gilt),(.036,.008,.027,ebony),(.025,.039,.005,ebony),
            (.022,.004,-.014,gilt),(.018,.006,-.015,ebony),(.004,.008,-.016,pin)]:
            prop(rolled(L.cyl("Axis",r,d,(0,y,0),m,64,(90,0,0)),.0015),mount)
        for i in range(29):
            t=tau*i/29.
            prop(L.cyl("Grip",.0018,.032,(.025*sin(t),.004,.025*cos(t)),slate,12,(90,0,0)),mount)
        box("Cursor",(.004,.004,.052),(0,.021,.049),gilt,mount,edge=.001)
        box("Cursor tip",(.004,.005,.019),(0,.021,.076),ebony,mount)
        box("Mark",(.04,.001,.009),(x,2.917,.842),gilt)
    for row in range(3):
        for d in (-1,1):
            x=-.606+d*.024
            z=.888+row*.055
            for r,y,m in [(.013,2.918,gilt),(.009,2.91,ebony),(.006,2.902,pin)]:
                L.cyl("Socket",r,.014,(x,y,z),m,22,(90,0,0))
    # Valve sockets and bent filaments come up to temperature in succession.
    for j,x in enumerate((-.702,-.57,-.438)):
        y=3.066+.022*cos(j*5)
        root=pivot("Triode",(x,y,1.109))
        for r,z,d,m in [(.034,.008,.016,gilt),(.03,.023,.027,ebony),(.028,.036,.004,pin)]:
            prop(L.cyl("Socket",r,d,(0,0,z),m,36),root)
        rings("Bulb",[(.021,.021,.031),(.024,.024,.046),(.032,.032,.064),(.036,.036,.104),
            (.032,.032,.126),(.024,.024,.138),(.008,.008,.145),(.004,.004,.154),
            (.001,.001,.154)],glass,root)
        for v in (-1,1):
            prop(rod("Feed",(v*.014,0,.031),(v*.014,0,.112),.0016,pin),root)
        for k in range(7):
            prop(rope("Filament",[(.015*cos(t),.014*sin(t),.056+.007*k+.007*t/tau)
                 for t in (i*tau/18 for i in range(19))],filament,.0017),root)
        light=L.light("Valve glow","POINT",(x,y,1.216),(1,.388,.076),.01,size=.039,shadow=False)
        key_power(light,[(1,0.),(22+j*5,.006),(39+j*4,.157),(61,.32),(113,.12),(123,.34),(151,.221)])
    emit=filament.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"]
    for f,e in ((1,.06),(29,.52),(44,2.38),(56,4.91),(84,3.77),(110,1.31),(125,4.81)):
        emit.default_value=e
        emit.keyframe_insert("default_value",frame=f)
    # An open curled horn, with a rolled lip around an elliptical bell.
    foot=pivot("Speaker",(-.857,3.149,1.108))
    for r,z,d,m in [(.052,.006,.012,ebony),(.045,.017,.007,gilt),(.038,.026,.014,slate)]:
        prop(L.cyl("Base",r,d,(0,0,z),m,36),foot)
    line=[(.0,.068-.068*cos(t),.022+.164*sin(t)) for t in (i*pi*.493/16 for i in range(17))]
    line.extend([(.0,.063+.047*sin(t),.164+.068*(1-cos(t)))
                for t in (i*pi/22 for i in range(23))])
    prop(rope("Horn stem",line,ebony,.0235),foot)
    bell=prop(pivot("Bell",(.0,.062,.298)),foot)
    bell.rotation_euler=(radians(76),0,radians(24))
    def radius(u):
        return .022+.156*pow(u,2.48)
    lip=rings("Flare",[(radius(i/23),radius(i/23),i*.011) for i in range(24)],slate,bell,86)
    lip.modifiers.new("Thickness","SOLIDIFY").thickness=.003
    prop(rope("Lip",[(.178*cos(t),.178*sin(t),.253) for t in (i*tau/88 for i in range(89))],gilt,.0032),bell)
    tuning_hand(a,driver)
    for f in range(1,n+1,2):
        key(driver,f,angles=(0,value(TUNE,f),0))


def earphones(b,n):
    rig=b["arm"]
    mount=rig.data.bones['Head'].head_local*rig.matrix_local.to_scale().x
    root=bind(b,"Head","Monitor",mount+V((0,-.039,.073)))
    iron=L.mat("Receiver iron",(.013,.009,.006),rough=.471,metal=.42)
    brass=L.mat("Binding screw",(.391,.227,.114),rough=.367,metal=.63)
    fibre=layered("Cotton cord",(.016,.014,.011),(.088,.057,.036),5,.011,.83)
    leather=L.mat("Cushion",(.086,.049,.022),rough=.577)
    for i in range(2):
        prop(rope("Headband",[(.106*cos(t),.016*i-.007,.008+.151*sin(t))
            for t in (i*pi/50 for i in range(51))],iron,.0037),root)
    for side in (-1,1):
        for r,x,d,m in [(.042,.086,.022,leather),(.045,.1,.013,iron),(.043,.106,.002,brass),
              (.037,.112,.011,iron),(.024,.118,.002,brass)]:
            prop(rolled(L.cyl("Receiver",r,d,(side*x,0,.004),m,48,(0,90,0)),.002),root)
        for k in (-1,1):
            prop(L.cyl("Screw",.003,.006,(side*.12,.011*k,.003),iron,12,(0,90,0)),root)
    # Telephone flex, with a little slack where it joins the moving receiver.
    tip=prop(pivot("Terminal",(-.119,-.006,-.036)),root)
    pts=[(0,0,0)]*29
    cord=rope("Braid",pts,fibre,.00367)
    pp=cord.data.splines[0].points
    seat=V((-.351,3.23,1.12))
    for f in range(1,n+1,5):
        bpy.context.scene.frame_set(f)
        for j,k in enumerate(pp):
            t=j/28
            pt=tip.matrix_world.translation.lerp(seat,t)
            pt.z-=.311*sin(pi*t)
            pt.y-=.046*sin(t*pi)
            pt.x-=.067*sin(t*pi)
            k.co=(*pt,1.)
            k.keyframe_insert("co",frame=f)


def seated(c,scene,n):
    ob=bpy.data.objects.get("armchair")
    if ob:
        rolled(ob,.052)
    rig=c['arm']
    sc=rig.matrix_local.to_scale().x
    origin=rig.data.bones['neck'].head_local*sc
    dark=layered("Plum shawl",(.042,.021,.027),(.236,.099,.118),8,.008,.914,.0,.19)
    lace=L.mat("Lace",(.61,.53,.397),rough=.958)
    neck=bind(c,'neck',"Wool wrap",origin)
    rings("Wrap",[(.179,.141,-.101),(.185,.14,-.078),(.163,.133,-.063),
        (.158,.123,-.039),(.14,.118,-.025),(.114,.103,.003),(.098,.093,.013),
        (.077,.079,.016),(.061,.064,.018),(.054,.052,-.041)],dark,neck,68,
        lambda p,r,i:(p[0],p[1]-.017,p[2]+.013+.036*sin(r)+.011*sin(r*4+.7*i)))
    rings("Turned collar",[(.152,.133,-.083),(.161,.124,-.04),(.143,.118,-.011),(.125,.109,.011),
            (.096,.092,.048),(.075,.076,.054),(.054,.062,.054),(.042,.046,.017),
            (.041,.043,-.056)],dark,neck,56,
            lambda p,r,i:(p[0],p[1]-.016,p[2]+.016*sin(r)+.004*sin(3*r+.8*i)))
    prop(rope("Piped satin",[(.109*cos(t),-.017+.098*sin(t),.033+.016*sin(t)+.003*sin(3*t+2.))
        for t in (j*tau/57 for j in range(58))],lace,.0018),neck)
    prop(L.ball("Pin",.019,(0,-.144,-.068),lace,3,(.81,.41,1.)),neck)
    # A draped skirt anchored at the back of the upholstered seat.
    bpy.context.scene.frame_set(1)
    hips=c["bp"]["Hips"][0]
    forward=V((-sin(radians(46)),-cos(radians(46)),0))
    across=V((cos(radians(46)),-sin(radians(46)),0))
    rows=[]
    for u,v,r in [(0.,.104,.168),(.084,.051,.199),(.211,.025,.214),(.344,.014,.226),
        (.394,-.029,.252),(.425,-.115,.273),(.438,-.248,.246),(.462,-.32,.251),(.477,-.458,.268)]:
        row=[]
        for j in range(45):
            t=(j-22)/22
            wrinkle=.012*sin(11*t+v*8)+.013*sin(19*t-v*6)
            row.append(hips+across*(t*r)+forward*(u*(1-.269*t*t)+wrinkle)+
                     V((0,0,v+wrinkle-.123*t*t*max(0,min(1,1+v*2)))))
        rows.append(row)
    shawl=skin("Pleated skirt",rows,dark)
    shawl.modifiers.new("Hem","SOLIDIFY").thickness=.003
    prop(rope("Binding",rows[-1],lace,.0033))
    iron=L.mat("Carved oak",(.096,.042,.019),rough=.521)
    for x in (.33,.865):
        L.cyl("Foot",.031,.123,(x,3.769,.058),iron,20)
    for p in scene.objects:
        if p.name.startswith("par_rail"):
            rolled(p,.006)


def direct(s,scene,actors,n):
    old=bpy.data.objects.get("wireless")
    old.hide_render=True
    bpy.data.objects["wl_valveglow"].hide_render=True
    a,b,c=(actors[k] for k in ("patient","extra0","extra1"))
    fit(a,.037,0)
    fit(b,.089,2)
    palm(a,'Left',[(1,1.,(.03,.96,-.21),(.97,0,0)),(78,1.,(.106,.98,-.16),(1,0,0)),
            (180,1.,(.07,.95,-.123),(1,0,0))])
    palm(b,'Left',[(9,.0,(-.01,-.071,.6),(.07,.85,0)),(38,.7,(-.1,-.31,.737),(.08,.91,0)),
        (47,1.,(-.034,.057,.836),(0,.81,.05)),(121,1.,(-.079,.091,.916),(.03,1.,.11)),
        (134,.56,(-.15,-.233,.743),(.03,.88,.03)),(156,.0,(-.16,-.533,.43),(.11,.96,.134))])
    cabinet(a,n)
    earphones(b,n)
    seated(c,scene,n)
    wood=layered("Dark mahogany",(.043,.022,.011),(.161,.09,.044),7,.016,.537)
    for j in range(9):
        z=.028*j+.825
        book=pivot("Books in shelf",(-1.693,5.028,z),-5+j*.38)
        box("Book cloth",(.21,.184,.032),(0,0,0),wood,book)
    box("Sideboard",(1.071,.42,.839),(-1.68,5.179,.417),wood)
    for x in (-1.86,-1.501):
        box("Book case",(.326,.036,.653),(x,4.943,.49),wood,edge=.014)
    gilt=L.mat("Frame",(.418,.298,.18),rough=.41,metal=.56)
    for k,(x,z,w,h) in enumerate(((-.294,1.682,.476,.365),(-.74,1.925,.225,.341),(-1.21,1.634,.421,.526))):
        box("Small frame",(w,.04,h),(x,5.338,z),gilt,edge=.006)
        box("Shadowed card",(w-.028,.016,h-.028),(x,5.313,z),wood)
        # Three cut-paper silhouettes under oval mounts.
        cameo=L.mat("Sienna",(.044,.027,.019),rough=.81)
        mat=L.mat("Carte de visite",(.657,.531,.32),rough=.97)
        oval=min(w*.417,h*.367)
        frame=pivot("Oval",(x,5.295,z))
        prop(L.ball("Mount",oval,(0,0,0),mat,3,(.87,.026,1.11)),frame)
        sign=1 if k==2 else -1
        for dx,dz,u,v in [(0,.17,.411,.524),(.259,.02,.153,.291),(.394,.123,.083,.066),
                           (-.027,-.267,.199,.322),(-.013,-.635,.472,.22),
                           (-.313,.314,.196,.253)]:
            prop(L.ball("Black paper",oval,(dx*oval*sign,-.007,dz*oval),cameo,2,(u,.011,v)),frame)
        if k==2:
            prop(L.ball("Chignon",oval,(-.401*oval,-.008,.126*oval),cameo,2,(.207,.011,.344)),frame)
        elif k==1:
            prop(L.ball("Cap",oval,(-.045*oval,-.009,.517*oval),cameo,3,(.539,.011,.091)),frame)
        prop(rope("Chamfer",[(oval*.898*cos(t),-.011,oval*1.14*sin(t))
            for t in (j*tau/63 for j in range(64))],gilt,.0026),frame)
    face=V((1.2,5.147,1.3))
    black=L.mat("Clock iron",(.017,.011,.009),rough=.447)
    rope("Clock case",[face+V((.076*cos(t),0,.076*sin(t))) for t in (j*tau/48 for j in range(49))],gilt,.006)
    for j in range(12):
        t=j*tau/12
        rod("Index",face+V((.054*sin(t),-.002,.054*cos(t))),face+V((.067*sin(t),-.002,.067*cos(t))),.003,black)
    rod("Hour",face,face+V((-.032,0,-.017)),.004,black)
    rod("Minute",face,face+V((.02,0,.053)),.003,black)
    second=pivot("Tick",face)
    prop(rod("Sweep",(0,-.003,-.011),(0,-.003,.062),.0012,black),second)
    for f in range(1,n+1,30):
        key(second,f,angles=(0,176+6*(f//30),0))
        key(second,f+27,angles=(0,176+6*(f//30),0))
    for y in (2.698,3.401):
        for dep in (0,.013):
            box("Runner",(1.,.006,.001),(-.6,y+dep,.767),cameo,edge=0)
    for x in (-.084,-1.118):
        for dep in (0,.013):
            box("Runner",(.006,.676,.001),(x+dep,3.055,.767),cameo,edge=0)
    # Shade fringes and the last minute hand. The wavering light traces the cord out to the edge.
    for j in range(49):
        t=j*tau/49
        x,y=-.99+.161*cos(t),3.247+.161*sin(t)
        rod("Shade tassel",(x,y,1.158),(x,y,1.12+.008*sin(6*t)),L.mat("Lace").diffuse_color[0]*.003,L.mat("Lace"))
    for p in scene.objects:
        if p.name.startswith(("fire_mantel","table_top")):
            rolled(p,.006)
    panel((-1.819,2.831,1.872),(-.376,2.784,1.141),35,.619,(.561,.698,.971))
    panel((.636,2.098,1.663),(-.533,2.853,1.025),9,.512,(1.,.707,.478),False)
    panel((.731,4.632,1.661),(.074,3.658,1.291),27,.743,(1.,.534,.268))
    close=panel((-.424,3.12,1.31),(.033,3.722,1.336),2,.357,(1,.611,.391),False)
    key_power(close,[(1,1.31),(43,1.348),(57,2.68),(87,2.431),(119,1.981),(132,2.844),(159,3.012)])
    dust(41,(-.416,3.04,1.239),(.23,.19,.102),17,2,.14,109,29)
    def receive(f):
        if f<66:
            loc=value([(1,(-.001,2.257,1.174)),(22,(-.034,2.312,1.122)),(61,(-.193,2.401,1.112))],f)
            aim=value([(1,(-.468,2.943,1.058)),(23,(-.479,2.93,1.023)),(48,(-.479,2.939,1.001)),(65,(-.479,2.939,1.063))],f)
            focusat=focus((-.437,2.804,.949),(-.437,3.044,1.186),value([(1,.039),(42,0),(59,.967)],f))
            return loc,aim,46,-.88,focusat
        if f<128:
            loc=value([(66,(1.086,.911,1.371)),(93,(.932,.88,1.435)),(125,(.797,.896,1.408))],f)
            return loc,(-.213,3.182,1.244),39,.76,b["bp"]["Head"][f-1]
        loc=value([(128,(.93,2.061,1.419)),(149,(.61,2.138,1.456)),(178,(.463,2.141,1.381))],f)
        one=b['bp']['Head'][f-1]
        two=c['bp']['Head'][f-1]
        pan=value([(128,.102),(143,.17),(169,.762),(180,.798)],f)
        return loc,focus(one,two,pan),52,-1.13,focus(one,two,value([(128,.0),(141,.08),(157,.93)],f))
    operate(scene,n,receive,4.1,.31)
