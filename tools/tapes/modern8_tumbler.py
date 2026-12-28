"""A chipped glass. Continuous move from the notice to a dry retch on the lino."""
from modern8_house import *


def prepare(tid,s):
    s.pop("props",None)
    s.update(light_scale=.367,ambient_scale=.151,pose_add=[],pos=[-.136,1.114,0])
    s["set_opts"].update(light_e=14.,card=[-.518,1.721,1.086,66])
    slate(s,"vhs","The kitchen tap is already running. The camcorder finds the notice too late and follows the glass all the way down to the floor.",
          [(1,"tap stream and a hollow glass"),(18,"tap resonance rises"),(47,"water close to the rim"),
           (56,"metallic knock in pipe"),(64,"one drop"),(86,"rim brushes teeth"),(99,"gulp"),
           (114,"second swallow"),(129,"strained breath"),(139,"glass slips"),(153,"glass breaks on lino"),
           (158,"secondary shards"),(171,"one knee, elbow and a cry"),(188,"wind catches notice")])
    s["scan8"].update(strain=58,grab=154,pickup=1.043,wear=1.18)
    act(s,3,"pain",[(1,.04),(56,.11),(79,.16),(85,.4),(98,.26),(104,.39),(113,.27),(121,.49),
          (132,.78),(151,.881),(166,.52),(177,.926),(199,.71),(210,.413)],
         [(1,-.3,-.78),(49,-.6,-.41),(69,-.24,-.64),(85,.15,-.32),(104,.34,.391),
          (119,.42,.17),(135,.38,-.66),(147,.71,-.33),(157,-.15,-.73),(175,-.13,-.42),
          (192,.48,-.31),(209,.14,-.66)],shirt="blue",long_tail=True,pocket=False,
          blink=[19,33,57,72,89,93,102,109,119,128,133,145,167,173,175,191,205],
          gripR=[(1,.174),(56,.168),(79,.151),(107,.161),(125,.173),(137,.15),(141,.016),
                 (149,.16),(166,.57),(182,.34),(198,.42),(209,.53)],
          gripL=[(1,.17),(43,.27),(71,.13),(94,.23),(112,.15),(139,.52),(155,.74),(180,.48),(206,.4)])
    s["reach"]=[dict(bone="RightForeArm",keys=[[1,[-.181,1.418,1.049],1.],
           [136,[.143,1.206,1.107],1.],[140,[.172,1.187,1.07],1.],[149,[.196,1.141,1.105],.48],
           [157,[.136,1.066,1.146],.0]])]
    pose(s,"Head","x",[(1,9),(35,5),(56,12),(74,5),(85,-4),(97,-21),(107,-17),(116,-23),(125,-3),(137,11),(143,5),(166,-6),(207,-11)])
    pose(s,"Head","z",[(1,12),(37,8),(55,12),(77,1),(93,-4),(117,-4),(128,-16),(141,-8),(152,7),(178,-4),(199,-7)])
    mark(s,[(1,(.309,1.189,1.251),(-.297,1.469,1.072)),(16,(.352,1.248,1.254),(-.381,1.524,1.111)),
          (33,(.496,1.196,1.245),(-.611,1.709,1.078)),(54,(.491,1.216,1.297),(-.39,1.537,1.132)),
          (71,(.686,1.19,1.342),(-.179,1.331,1.305)),(86,(.712,1.296,1.529),(-.116,1.221,1.511)),
          (109,(.644,1.417,1.594),(-.119,1.185,1.57)),(127,(.657,1.303,1.528),(-.094,1.21,1.442)),
          (141,(.828,1.153,1.468),(.031,1.092,1.116)),(150,(.952,1.026,1.254),(.215,.913,.501)),
          (156,(.853,.947,1.145),(.369,.792,.093)),(171,(.962,.674,1.177),(.113,.896,.391)),
          (183,(1.126,.511,1.192),(-.067,.998,.603)),(209,(1.171,.327,1.105),(-.019,.911,.436))],
          [(1,47),(16,48),(30,64),(46,51),(56,44),(72,38),(87,41),(109,51),(126,39),(138,34),
           (151,27),(159,36),(178,28),(198,32),(210,31)],.0034,1.016,583)


def direct(tid,s,scene,actors,n):
    cookery(tid)
    exposure(scene,[(1,-.52),(46,-.41),(84,-.647),(122,-.531),(144,-.19),(162,.21)])
    hide("sink","dm_washup","jug","boil_notice2","dm_rack","dm_plate")
    metal=steel()
    # A spring-backed recipe clip with a wide plate over the counter,
    # standing on two rails on the back left corner of the drainer.
    stand=M("8 Clip",(.027,.051,.059),metal=.481,rough=.417)
    card=bpy.data.objects["boil_card"]
    mount=empty("8 Frame",card.location.copy())
    mount.rotation_euler=card.rotation_euler.copy()
    box("8 Back",(.204,.263,.003),(.0,.0,-.002),stand,.001,parent=mount)
    box("8 Ledge",(.214,.009,.022),(.0,-.131,.002),metal,.002,parent=mount)
    for sign in (-1.,1.):
        x=.089*sign
        wire("8 Spring",[(x,.09,-.006),(x,.129,-.005),(x,.135,-.003),
             (x,.135,.003),(x,.128,.003),(x,.113,.001)],.0021,metal,mount)
        box("8 Keeper",(.014,.017,.004),(x,-.122,.006),stand,.001,parent=mount)
        sphere("8 Rivet",(x,-.124,.009),.0021,metal,parent=mount)
    for x in (-.63,-.482):
        box("8 Foot",(.041,.073,.011),(x,1.818,.932),stand,.003)
        box("8 End",(.019,.023,.013),(x,1.817,.943),metal,.003)
    wire("8 Support",[(-.63,1.829,.946),(-.631,1.681,.946),
         (-.56,1.646,.946),(-.519,1.663,.946),(-.49,1.751,.946),(-.479,1.817,.946)],
         .008,stand)
    wire("8 Brace",[(-.603,1.77,.941),(-.551,1.789,1.034),(-.543,1.752,1.131)],.0041,metal)
    # The sink and work surface must form an actual bowl.
    for name in ["counter","cab_low"]:
        old=bpy.data.objects[name]
        mat=old.active_material
        old.hide_render=True
        x,y,z=old.location
        dx,dy,dz=old.dimensions*.5
        for a,b,c,d in [(x-dx,-.588,y-dy,y+dy),(-.012,x+dx,y-dy,y+dy),
                        (-.588,-.012,y-dy,1.358),(-.588,-.012,1.77,y+dy)]:
            box("8 Counter",(b-a,d-c,2*dz),((a+b)*.5,(c+d)*.5,z),mat,.0013)
    steel_bowl=rail("8 Drainer",[(-.3,1.564,z,u,v,.316) for z,u,v in [(.925,.32,.225),(.936,.314,.223),(.938,.299,.216),
             (.935,.288,.206),(.922,.276,.194),(.836,.258,.176),(.813,.247,.152),(.805,.21,.14),(.792,.044,.031)]],metal,76)
    cylinder("8 Drain",.059,.004,(-.3,1.564,.792),rubber(),26)
    for r in [.056,.035,.017]:
        ring("8 Drain",(-.3,1.564,.796),r,.002,metal)
    for j in range(11):
        box("8 Runoff",(.017,.347,.006),(.066+.031*j,1.577,.93),metal,.0027)
    bounce((.115,1.204,1.402),(-.29,1.477,1.102),(1.,.788,.452),[(1,6.5),(45,5.),(63,2.3),(81,0.)],.383)
    bounce((.563,.416,1.795),(-.144,1.084,1.313),(.811,.901,1.),[(1,10.),(54,12.),(88,14.),(123,12.),(148,16.),(181,23.)],.674)
    bounce((1.552,.89,.237),(.281,.87,.128),(.661,.797,1.),[(1,1.),(131,1.),(151,13.),(183,2.)],.343)
    bounce((.944,-.12,1.227),(-.121,.826,.172),(.871,.739,.562),[(1,.05),(138,.05),(155,31.),(176,39.)],.186,True)
    focus(scene,[(1,.689),(14,.721),(29,1.196),(46,1.173),(56,.894),(71,.83),
          (87,.797),(111,.821),(126,.764),(143,.851),(158,1.141),(166,1.124),(183,1.356),(210,1.436)],4.71)
    source=empty("8 Spigot",(-.3,1.47,1.239))
    fluid=M("8 Aerated",(.615,.585,.471),rough=.081,spec=.75,alpha=.659,metal=.214)
    wire("8 Spout",[(-.0015*cos(j*1.13),.0015*sin(.64*j),-.0058*j) for j in range(22)],.0043,fluid,source)
    key(source,"rotation_euler",[(j,(0,0,j*1.06)) for j in range(1,62)])
    key(source,"scale",[(1,(1,1,1)),(54,(.996,.982,1.)),(57,(.52,.52,.87)),(60,(0,0,0))])
    water=M("8 Wet edge",(.497,.562,.543),metal=.34,rough=.086,alpha=.681)
    r=Random(711)
    for k in range(39):
        sphere("8 Spray",(-.353+r.uniform(-.41,.685),1.415+r.uniform(-.13,.26),.931),
               r.uniform(.0014,.0057),water,(1.,1.091,.514))
    for j,f in enumerate([5,15,26,33,42,47,52,57,64]):
        drop=sphere("8 Splash",(-.3,1.47,1.234),.0029,fluid)
        key(drop,"scale",[(f-1,(0,0,0)),(f,(1,1,2)),(f+5,(1.3,1.3,1.12)),(f+6,(0,0,0))])
        key(drop,"location",[(f+k,(-.3+.00145*k*cos(j),1.47+.00121*k*sin(j),1.235-.00545*k*k)) for k in range(7)])


def tumbler():
    root=empty("8 Held glass")
    clear=M("8 Thin glass",(.413,.534,.59),metal=.292,rough=.036,spec=.849,alpha=.264)
    lip=M("8 Flash of glass",(.614,.715,.781),rough=.071,spec=.884,metal=.314,alpha=.703,emit=(.358,.431,.513),emit_strength=.391)
    rail("8 Shell",[(0,0,z,r,r) for z,r in [(-.059,.0001),(-.059,.026),(-.057,.029),(.057,.032),
            (.058,.0313),(.057,.0301),(-.052,.0272),(-.053,.0002)]],clear,54).parent=root
    for z,r,d in [(-.056,.028,.0019),(-.051,.028,.00087),(.057,.031,.00128)]:
        ring("8 Rim",(0,0,z),r,d,lip,parent=root,facets=52)
    for j in range(12):
        d=phi=tau*j/12.
        wire("8 Flute",[(r*cos(phi),r*sin(phi),z) for r,z in [(.028,-.053),(.029,-.042),(.03,-.009)]],.00084,clear,root)
    milk=M("8 Cloudy sediment",(.232,.168,.069),rough=.192,spec=.659,alpha=.854,metal=.071)
    # The liquid surface pivots against the cup as it tips. Beyond the
    # level of the lower rim the water drains off against the drinker's lip.
    heights=[(1,-.043,.026),(24,-.011,-.006),(53,.03,.01),(68,.029,-.077),(78,.026,.164),
             (84,.026,.393),(93,.023,1.065),(100,.002,1.634),(109,-.004,1.762),
             (117,-.015,1.954),(125,-.031,.37),(132,-.03,-.17),(140,-.031,.14),(146,-.041,1.14),(150,-.051,0.)]
    fluid=rail("8 Waterline",[(0,0,z,r,r) for z,r in [(-.052,.0001),(-.052,.0267),(.001,.0278),(.001,.0002)]],milk,44)
    fluid.parent=root
    fluid.shape_key_add(name="Level")
    for j,(f,h,tilt) in enumerate(heights):
        k=fluid.shape_key_add(name="Drink")
        for i,p in enumerate(k.data):
            if i>=88:p.co.z=max(-.052,min(.056,h-tilt*p.co.y))
        key(k,"value",[(heights[j-1][0] if j else 0,0.),(f,1.),(heights[j+1][0] if j+1<len(heights) else f+3,0.)])
    return root


def shards(p):
    m=bpy.data.materials.get("8 Flash of glass")
    h=Random(492)
    root=empty("8 Hit",p)
    for j in range(37):
        theta=tau*h.random()
        w=h.uniform(.003,.017)
        height=h.uniform(.006,.024)
        v=[(-w,0,-height),(w,.006,-height*.614),(.471*w,.004,height)]
        ob=H.mesh_from("8 Shard",v,[(0,1,2)],m,False)
        edge=ob.modifiers.new("Thin edge","SOLIDIFY")
        edge.thickness=.0013
        ob.parent=root
        ob.rotation_mode="QUATERNION"
        end=h.uniform(.062,.459)
        key(ob,"scale",[(152,(0,0,0)),(153,(1,1,1))])
        bounce=h.uniform(1.,1.67)
        for d in range(33):
            t=1.-exp(-d*.151)
            hop=max(0.,sin(d*pi*.105))*exp(-d*.094)*.062*bounce
            ob.location=(cos(theta)*end*t,sin(theta)*end*t,.004+hop+.012*(1.-t))
            ob.rotation_quaternion=Quaternion(U,theta+.63*t)@Quaternion((1.,0.,0.),1.57+9.*(1.-t))
            ob.keyframe_insert("location",frame=153+d)
            ob.keyframe_insert("rotation_quaternion",frame=153+d)
    wet=M("8 Water on tile",(.067,.065,.054),rough=.056,metal=.43,spec=.81,alpha=.353)
    trace=M("8 Glints",(.54,.675,.74),rough=.021,metal=.46,alpha=.61)
    for j in range(69):
        a=h.uniform(0,tau)
        dist=.132+h.uniform(0,.213)
        amt=.016*h.random()**3+.0012
        ob=sphere("8 Bead",(dist*cos(a),dist*sin(a),.00034),amt,wet,parent=root)
        key(ob,"scale",[(152,(0,0,0)),(156,(.62,.72,.105)),(188,(1.,1.167,.115))])
    for j in range(4):
        cx,cy,r=[(0,0,.123),(.19,-.047,.045),(-.138,.073,.057),(-.122,-.153,.046)][j]
        sheet=empty("8 Spill",(cx,cy,.0007))
        sheet.parent=root
        def edge(u):
            t=tau*u
            d=.94+.153*sin(9*t+j)+.14*cos(6*t+3*j)+.112*sin(17*t)+.103*cos(3*t)
            return V((d*cos(t),d*sin(t),0))
        def shape(u,v):
            q=edge(u)
            return q*r*v+U*.0013*(1-v**17)
        profile("8 Ripple",wet,shape,96,5,sheet)
        for k in range(6):
            t=h.uniform(0,1)
            wire("8 Glint",[shape(t+i*.002,1.) for i in range(h.randint(3,14))],.00054,trace,sheet)
        key(sheet,"scale",[(152,(0,0,0)),(157,(.682,.716,.941)),(173,(1.,.937,1.))])


def postcast(tid,s,scene,actors,n):
    a=actors["patient"]
    collar_fit(a,-.005)
    # Raise the folded liner around the two sides where the neck rotates.
    # Five millimetres is enough to cover the doubled seam in the close-up.
    for piece in scene.objects:
        if piece.name.startswith("8 Stand") and piece.parent==a["arm"] and piece.type=="MESH":
            for vert in piece.data.vertices:
                x,y,z=vert.co*a["scale"]
                vert.co.z+=.005*min(1.,abs(x)/.061)*min(1.,max(0.,(z-1.436)/.043))/a["scale"]
            piece.data.update()
    hand=glove_space(a)
    # Grip is fitted along the sloping track between thumb and finger pads.
    # The right wrist and glass rim are driven by a single set of world marks.
    # In the drinking beat the lower rim stays locked to the moving mouth.
    swivel=V((.469,1.,-.25)).normalized().rotation_difference(V((0,1.,0)))
    axis=Matrix(((0,0,1.),(1.,0,0),(0,1.,0))).to_quaternion()@swivel
    offset=V((.111,.0,-.064))
    wrist=empty("8 Index axis")
    wrist.rotation_mode="QUATERNION"
    reach=bpy.data.objects["reach_0"]
    constraint=a["arm"].pose.bones["RightHand"].constraints.new("COPY_ROTATION")
    constraint.target=wrist
    constraint.owner_space="WORLD"
    constraint.target_space="WORLD"
    key(constraint,"influence",[(1,1.),(140,1.),(147,.423),(153,.0)])
    face=portrait(a)
    point=nose(a)
    lip=min((v.co*a["scale"] for v in face.data.vertices),
            key=lambda q:q.y+.619*abs(q.x-point.x)+2.4*abs(q.z-point.z+.031))
    glass=tumbler()
    matrices=[]
    last=None
    for f,m in enumerate(skin_frames(a,"Head")[:139],1):
        tilt=H.keyed([(1,.01),(18,-.06),(37,.021),(55,.029),(67,-.031),(78,.107),
                     (86,.462),(98,.966),(107,.902),(115,1.056),(123,.356),(132,-.091),(139,.249)],f)
        yaw=H.keyed([(1,.71),(49,.769),(74,.993),(84,1.143),(101,1.264),(118,1.209),(132,.578),(139,.587)],f)
        q=Quaternion((1.,0.,0.),tilt)
        rising=V(H.keyed([(1,(-.299,1.469,1.117)),(21,(-.296,1.468,1.115)),(52,(-.302,1.472,1.109)),
                         (59,(-.292,1.448,1.108)),(67,(-.201,1.328,1.235)),(83,(-.16,1.274,1.487)),
                         (112,(-.139,1.271,1.479)),(124,(-.097,1.275,1.356)),(139,(.119,1.231,1.104))],f))
        centre=rising.lerp(m@lip+q@V((0,.032,-.056)),H.keyed([(70,0.),(85,1.),(118,1.),(132,.0)],f))
        frame=q@Quaternion(U,yaw)@axis
        reach.location=centre-frame@offset
        reach.keyframe_insert("location",frame=f)
        rot=frame@hand[f-1].to_quaternion().inverted()@a["mats"]["RightHand"][f-1].to_quaternion()
        if last and rot.dot(last)<0:rot.negate()
        last=rot
        wrist.rotation_quaternion=rot
        wrist.keyframe_insert("rotation_quaternion",frame=f)
        matrices.append(Matrix.Translation(centre)@q.to_matrix().to_4x4())
    # One release, two knocks. The point of first contact is the leading
    # corner of the thick bottom, where the first chips break away.
    start=matrices[-1].translation
    # The hand opens away from the falling rim. The old IK keys pulled
    # it back through the glass on the very next exposure.
    release=reach.location.copy()
    for f,delta in ((140,(.041,-.033,.016)),(141,(.074,-.071,.031)),
                    (142,(.096,-.116,.051)),(143,(.117,-.167,.064)),
                    (144,(.138,-.187,.089)),(145,(.129,-.192,.106)),
                    (146,(.104,-.183,.139)),(147,(.086,-.129,.139)),
                    (148,(.044,-.083,.091)),(149,(.0,.0,.04))):
        reach.location=release+V(delta)
        reach.keyframe_insert("location",frame=f)
    for k in range(1,15):
        p=start+V((.019*k,-.0244*k,.0015*k-.00545*k*k))
        rot=Quaternion((.89,.35,.25),.249+.203*k)
        matrices.append(Matrix.Translation(p)@rot.to_matrix().to_4x4())
    fasten(glass,matrices,(0,0,0))
    key(glass,"scale",[(152,(1,1,1)),(153,(0,0,0))])
    shards((p.x,p.y,0.))
    # In the old blend both feet rose 22 cm during the wince. Apply a
    # floor constraint only after the tumbler leaves the performer's grip.
    root=a["root"]
    shifts=[(1,(0,0,0)),(138,(0,0,0))]
    arm=a["arm"]
    for f in range(139,n+1):
        scene.frame_set(f)
        z=min((arm.matrix_world@arm.pose.bones[side+"Foot"].head).z for side in ("Left","Right"))
        shifts.append((f,(0,-.269*H.keyed([(138,0.),(148,1.),(180,1.)],f),.119-z)))
    key(root,"delta_location",shifts)
    # Evaluate real surface contact at each step and the knee landing.
    import numpy as np
    corrected=[]
    for f in range(139,n+1):
        scene.frame_set(f)
        deps=bpy.context.evaluated_depsgraph_get()
        low=1.
        for piece in a["meshes"]:
            skin=piece.evaluated_get(deps)
            local=np.empty(len(skin.data.vertices)*3,dtype="f")
            skin.data.vertices.foreach_get("co",local)
            row=skin.matrix_world[2]
            h=np.sum(local.reshape((-1,3))*np.asarray(row[:3]),axis=1)+row[3]
            low=min(low,float(np.min(h)))
        offset=root.delta_location.copy()
        offset.z+=(.001-low)*H.keyed([(139,.0),(145,1.)],f)
        corrected.append((f,offset))
    key(root,"delta_location",corrected)

