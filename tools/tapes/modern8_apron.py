"""Apron at night. The cabin, undercarriage, navigation lamps and both
wings move together, behind the rubber weather seals of the terminal."""
from modern8_bed import *


def regional(markings="NORTHWAY",colour=(.048,.109,.222),trim=(.834,.27,.043)):
    jet=empty("8 Short haul")
    pearl=M("8 Enamel",(.636,.668,.681),rough=.327,metal=.113)
    metal=M("8 Weathered alloy",(.231,.27,.308),rough=.311,metal=.671)
    livery=M("8 Livery",colour,rough=.379,metal=.112)
    stripe=M("8 Cheatline",trim,rough=.33,metal=.071)
    black=M("8 Windscreen",(.008,.013,.023),rough=.153,spec=.741,metal=.316)
    dark=M("8 Intake",(.012,.017,.022),rough=.62)
    rubber=M("8 Tyres",(.011,.011,.013),rough=.731)
    window=M("8 Cabin light",(.906,.756,.453),emit=(.973,.762,.456),emit_strength=1.281)
    white=M("8 Landing lamps",(.739,.792,.819),emit=(.876,.928,1.),emit_strength=7.1)
    red=M("8 Wing red",(.396,.017,.007),emit=(1.,.011,.002),emit_strength=5.)
    green=M("8 Wing green",(.007,.331,.023),emit=(.021,1.,.048),emit_strength=4.)
    blink=M("8 Anti collision",(.531,.036,.015),emit=(1.,.023,.002),emit_strength=2.3)

    # Cross-sections of the hull lofted from the tailcone to the radome.
    sections=[(-15.35,.68,.029,.052),(-14.75,.71,.229,.261),(-13.11,.65,.513,.543),
              (-11.06,.44,.989,.984),(-9.15,.186,1.261,1.323),(-7.64,.011,1.452,1.461),
              (9.731,.009,1.459,1.464),(10.87,.006,1.414,1.442),
              (11.73,-.067,1.291,1.311),(12.376,-.19,1.083,1.119),
              (13.06,-.363,.832,.791),(13.67,-.437,.421,.434),
              (13.868,-.479,.141,.261),(13.967,-.47,.003,.003)]
    def section(name,rows,material):
        h=rail(name,[(-z,0,x,d,w) for x,z,w,d in rows],material,44)
        h.rotation_euler.y=pi*.5
        h.parent=jet
        return h
    section("8 Fuselage",sections,pearl)
    for side in (-1,1):
        for i in range(2):
            def band(u,v):
                row=min(int(u*(len(sections)-1)),len(sections)-2)
                a,b=sections[row:row+2]
                k=u*(len(sections)-1)-row
                x,z,w,d=[a[r]+k*(b[r]-a[r]) for r in range(4)]
                ang=(-.617+.416*v if not i else -.176+.059*v)+.145*max(0.,(-x-3.8)/5.)
                return x,(w+.013)*cos(ang)*side,z+(d+.01)*sin(ang)
            profile("Coach stripe",livery if not i else stripe,band,78,5,jet)
        for j in range(25):
            x=-6.951+j*.547
            if j in (11,12):continue
            box("8 Rubber seal",(.294,.069,.436),(x,1.418*side,.316),black,.023,parent=jet)
            box("8 Cabin window",(.219,.03,.367),(x,1.453*side,.312),black if j in (0,3,6,21) else window,.014,parent=jet)
        for x in (-7.57,-.672,9.831):
            y=side*1.464
            wire("8 Emergency door",[(x+dx,y,z) for dx,z in ((-.358,-.626),(-.406,.431),(-.262,.719),
                       (.247,.719),(.43,.38),(.43,-.579),(.271,-.816),(-.266,-.816))],.016,metal,jet,True,True)
            box("8 Port",(.26,.021,.292),(x,y,.349),black,.009,parent=jet)
            box("8 Handle",(.183,.033,.047),(x-.23,y,-.133),metal,.012,parent=jet)
        for k in range(3):
            def shield(u,v):
                t=k+u*.938
                x=11.037+.672*t
                z=.321+.422*v-.121*t
                return (x,side*(1.411-.081*t-.061*t*t-.103*v),z)
            profile("Shield",black,shield,6,4,jet,.028)
        # Swept wings, trailing flaps and skin details.
        def wing(u,v,tail=False):
            if tail:
                return (-11.281-2.38*u+(v-.5)*(3.27-2.06*u),side*(.316+4.781*u),.971+.663*u+.04*cos(pi*v))
            return (-1.23-3.83*u+(v-.5)*(5.57-4.38*u),side*(.719+11.951*u),
                    -.511+.796*u+.213*u*u+.093*sin(pi*v))
        profile("Wing",metal,wing,32,16,jet,.121)
        profile("Tailplane",pearl,lambda u,v:wing(u,v,True),18,8,jet,.096)
        for i in range(1,4):
            u=.19*i
            p=wing(u,.117)
            sphere("8 Flap fairing",V(p)-U*.169,.143,metal,(4.19,.872,.967),jet)
        for k in range(2):
            piping("Slat",pearl,wing,[(i/21.,.121+.76*k) for i in range(1,22)],.02,jet)
        sx,sy,sz=wing(1.,.836)
        sphere("8 Wing tip",(sx,sy,sz),.109,green if side<0 else red,(1.7,1.,1.),jet)
        # Both nacelles include an intake ring, fan disc and a pylon.
        y=4.139*side
        box("8 Pylon",(2.311,.336,.88),(1.481,y,-.516),metal,.111,parent=jet)
        rod("8 Cowl",(.643,y,-1.074),(3.37,y,-1.074),.611,livery,34,.893,jet)
        rod("8 Intake",(3.371,y,-1.074),(3.417,y,-1.074),.814,dark,32,parent=jet)
        rod("8 Exhaust",(-.581,y,-1.074),(.671,y,-1.074),.39,metal,30,.568,jet)
        ring("8 Nacelle",(3.411,y,-1.074),.845,.062,metal,V((1.,0.,0.)),jet,38)
        sphere("8 Spinner",(3.448,y,-1.074),.166,metal,(1.67,1.,1.),jet)
        for i in range(17):
            angle=i*tau/17
            wire("8 Fan",[(3.434,y+r*cos(angle+r*.474),-1.074+r*sin(angle+r*.474))for r in (.152,.373,.615,.811)],
                  .034,metal,jet)
        for x,y in ((-2.121,side*2.273),(10.933,side*.157)):
            rod("8 Landing gear",(x,y,-.781),(x-.151,y,-2.671),.086,metal,14,parent=jet)
            rod("8 Strut",(x+.676,y,-1.186),(x-.141,y,-2.216),.052,pearl,parent=jet)
            for offset in (-.203,.203):
                ring("8 Tyre",(x-.151,y+offset,-2.673),.322,.158,rubber,V((0.,1.,0.)),jet,24)
                rod("8 Hub",(x-.151,y+offset-.141,-2.673),(x-.151,y+offset+.141,-2.673),.183,metal,16,parent=jet)
        sphere("8 Approach beam",(10.981,side*.173,-1.614),.13,white,parent=jet)
    # A fictional livery, repeated on the baggage waiting at the gate.
    print_on("8 Flight",markings,(7.916,-1.479,.311),.452,livery,parent=jet)
    def tail(u,v):
        return -10.954-3.373*v+(u-.5)*(6.176-4.643*v),-.116,1.044+v*4.142
    profile("Fin",livery,tail,13,12,jet,.226)
    profile("Band",stripe,lambda u,v:V(tail(u,.16+.565*u+.147*v))+V((0,-.041,0)),8,3,jet,.024)
    sphere("8 Beacon",(1.67,0.,1.54),.113,blink,parent=jet)
    glow(blink,[(1,.01),(34,.03),(38,5.),(41,.1),(76,.017),(78,5.),(81,.08),(117,.01),(120,5.),(123,.084)])
    return jet


def runway(scene):
    hide("plane","apron")
    jet=regional()
    jet.rotation_euler.z=.082
    key(jet,"location",[(f,(-21.91+.319*f,20.26+.0071*f,.718)) for f in range(1,151)])
    pavement=M("8 Rainy apron",(.014,.021,.032),rough=.261,metal=.384)
    box("8 Pavement",(121.,121.,.072),(0.,39.,-2.489),pavement,0.)
    blue=M("8 Taxi light",(.037,.124,.277),emit=(.091,.437,1.),emit_strength=4.31)
    amber=M("8 Beacon orange",(.427,.207,.024),emit=(1.,.497,.138),emit_strength=3.7)
    frost=M("8 Floodlit",(.67,.725,.739),emit=(.479,.738,1.),emit_strength=2.71)
    steel=M("8 Tower",(.054,.072,.081),rough=.561,metal=.322)
    rng=Random(463)
    for i in range(4):
        for j in range(24):
            x=-37.3+j*3.41+i*.729
            sphere("8 Marker",(x,12.71+i*8.73,-2.236),.091,blue if i%2==0 else amber)
    for i in range(6):
        x=-42.+i*17.4
        h=rng.uniform(3.4,5.9)
        box("8 Hangar",(14.36,4.86,h),(x,53.,-2.414+h*.5),steel,.064)
        box("8 Roof",(14.781,5.21,.091),(x,53.,-2.417+h),steel,.033)
        for j in range(15):
            loc=x+j*.906-6.413
            box("8 Windows",(.728,.064,.494),(loc,50.539,-3.831+h),rng.choice([frost,amber,steel]),.018)
        rod("8 Flood pole",(x,31.,-2.48),(x,31.,7.),.111,steel)
        box("8 Flood",(1.446,.291,.473),(x,30.918,6.937),frost,.068)
    bounce((-.71,9.681,4.126),(0.,18.827,.415),(.49,.728,1.),3641.,6.471,True)
    bounce((10.194,15.321,2.14),(8.822,21.843,.911),(1.,.473,.236),2164.,4.129,True)
    bounce((-8.347,16.211,4.316),(-5.787,19.72,.713),(.549,.773,1.),2893.,5.68)
    # A reflected light comb crosses the faces just after the nose passes.
    wash=lamp("8 Sweep","AREA",(-2.,2.764,1.233),(.657,.768,.881),0.,size=.7)
    intensity(wash,[(1,0.),(21,.01),(34,47.),(46,19.),(56,26.),(67,.329),(128,.276)])
    for f,x in ((1,-3.121),(22,-2.791),(41,-.61),(57,1.03),(73,3.216)):
        wash.location.x=x
        aim(wash,(.331,.781,1.434))
        wash.keyframe_insert("location",frame=f)
        wash.keyframe_insert("rotation_euler",frame=f)


def prepare(tid,s):
    slate(s,"vhs","The last short-haul rolls across the apron. At gate B16 his hand opens on the trolley and the operator follows the bag instead of his face.",
        [(1,"night terminal ventilation"),(7,"gate chime and indistinct PA"),
         (16,"thin whistle of a jet starting to pass"),(28,"first dry cough"),
         (39,"engine fan wash"),(54,"second cough"),(63,"worse cough"),
         (75,"close breath in"),(89,"last cough starts"),(96,"hard cough and fingers catch rubber"),
         (101,"wheel on tile strip"),(117,"case strikes carpet"),(120,"tag snaps down"),
         (128,"lighter rebound and wheel fizz"),(142,"thin breath over a fading turbine")])
    s["scan8"].update(strain=118,grab=96,pickup=.941,wear=.818)
    s.update(fx={},light_scale=.547,ambient_scale=.21,set_opts={"tube_e":36.,"dead":[2,4]})
    s["clips"][0].update(speed=.934)
    act(s,8,"gasp",[(1,.094),(13,.229),(26,.517),(32,.396),(47,.299),(56,.744),(63,.883),
            (71,.396),(83,.286),(95,.896),(103,.784),(116,.357),(132,.473),(147,.29)],
         [(1,.516,.502),(23,.194,.471),(37,-.359,.068),(46,.187,.416),(68,-.149,-.673),
          (82,.251,.213),(96,-.389,-.412),(106,-.553,-.598),(126,-.667,-.711),(141,-.092,-.564)],
         shirt="linen",tie=False,lived=True,wear=.55,short=True,rolled=["Left","Right"],cut="short02",dart=True,
         gripR=[(1,.794),(28,.813),(52,.791),(74,.786),(89,.832),(95,.627),(99,.103),(107,.16),(136,.327)],
         gripL=[(1,.134),(24,.163),(38,.294),(63,.373),(87,.216),(101,.377),(122,.297),(148,.194)],
         blink=[12,27,38,53,61,69,89,94,101,118,134,146])
    pose(s,"Head","y",[(1,-29),(17,-9),(29,21),(41,14),(63,3),(78,-18),(91,-4),(106,-31),(129,-21),(151,-7)])
    pose(s,"Head","x",[(1,-6),(22,1),(33,12),(48,-6),(56,9),(68,1),(78,-4),
          (86,5),(98,17),(122,9),(138,7),(150,3)])
    pose(s,"Spine","z",[(1,-2),(57,3),(96,-3),(117,1),(145,4)])
    mark(s,[(1,(.074,-1.455,1.217),(-.759,1.996,1.593)),
         (15,(-.106,-1.35,1.228),(-.216,1.276,1.451)),
         (32,(-.287,-1.194,1.286),(.112,.923,1.376)),
         (51,(-.47,-1.144,1.322),(.274,.719,1.307)),
         (65,(-.563,-1.016,1.289),(.289,.72,1.289)),
         (86,(-.647,-.926,1.263),(.282,.71,1.224)),
         (98,(-.704,-.898,1.217),(.247,.721,1.134)),
         (105,(-.732,-.882,1.075),(.142,.51,.907)),
         (114,(-.747,-.917,.873),(.039,.43,.513)),
         (119,(-.742,-.916,.797),(-.043,.163,.344)),
         (126,(-.718,-.928,.726),(-.109,.137,.232)),
         (134,(-.702,-.982,.924),(.139,.472,.713)),
         (145,(-.637,-.964,1.171),(.267,.708,1.277)),
         (150,(-.623,-.927,1.27),(.268,.744,1.293))],
        [(1,35),(18,34),(42,30),(65,37),(85,34),(97,31),(111,25),(127,31),(137,29),(150,38)],
        .0047,1.327,699)


PIVOT=V((-.041,.634,.052))
BAR=V((.0,.213,.836))
ROLL=[(1,.004),(31,.006),(46,.009),(56,.037),(77,.022),(84,.014),(91,.047),
      (96,.128),(100,.191),(104,.319),(108,.536),(112,.901),(115,1.284),
      (117,1.61),(121,1.459),(123,1.441),(128,1.602),(131,1.556),(135,1.601),(143,1.583)]


def luggage(a):
    from modern8_contact import plant
    navy=W.cloth("8 Bag",(.019,.042,.06),(.046,.079,.111),thread=.003)
    trim=W.cloth("8 Webbing",(.103,.061,.03),(.214,.124,.066),thread=.003)
    steel=M("8 Rod",(.247,.249,.251),rough=.273,metal=.891)
    grip=M("8 Handle",(.013,.017,.018),rough=.843)
    label=M("8 Destination",(.694,.573,.379),rough=.641)
    orange=M("8 Strap",(.673,.083,.016),rough=.716)
    bag=empty("8 Trolley",PIVOT)
    box("8 Case",(.264,.433,.536),(0,.203,.297),navy,.039,parent=bag)
    box("8 Outside pocket",(.076,.34,.361),(-.126,.203,.265),navy,.033,parent=bag)
    box("8 ID",(.009,.104,.067),(-.161,.145,.281),label,.004,parent=bag)
    print_on("8 Name","R  K",(-.166,.144,.277),.027,grip,(90,0,-90),bag)
    for y in (.087,.325):
        box("8 Band",(.333,.036,.53),(-.024,y,.279),trim,.011,parent=bag)
        box("8 Clip",(.043,.055,.051),(-.169,y,.446),steel,.008,parent=bag)
    for x in (-.107,.107):
        for y in (0.,.403):
            roller=empty("8 Caster",(x,y,0))
            roller.parent=bag
            rod("8 Wheel",(-.02,0.,0),(.02,0.,0),.051,grip,22,parent=roller)
            rod("8 Nut",(-.021,0.,0),(.021,0.,0),.027,steel,parent=roller)
            box("8 Reflector",(.043,.033,.006),(0.,0.,.013),orange,.001,parent=roller)
            key(roller,"rotation_euler",[(1,(0.,0.,0.)),(86,(0.,.176,0.)),(99,(0.,.761,0.)),
               (117,(0.,3.57,0.)),(131,(0.,4.423,0.)),(150,(0.,4.91,0.))])
    for y in (.117,.309):
        rod("8 Rod",(0.,y,.541),(0.,y,.841),.009,steel,parent=bag)
        rod("8 Slide",(0.,y,.547),(0.,y,.682),.013,grip,parent=bag)
        rod("8 Clip",(0.,y,.677),(0.,y,.693),.014,steel,parent=bag)
    rod("8 Handle",(0.,.108,.836),(0.,.316,.836),.019,grip,18,parent=bag)
    tag=empty("8 Baggage tag",(-.081,-.027,.448))
    tag.parent=bag
    box("8 Check",(.082,.004,.211),(0.,-.003,-.099),label,.002,parent=tag)
    box("8 Short haul",(.084,.006,.024),(0.,-.004,-.019),orange,.002,parent=tag)
    print_on("8 Destination","B16",(0.,-.006,-.081),.042,grip,parent=tag)
    rng=Random(285)
    for i in range(17):
        box("8 Bar",(.0016+rng.random()*.0014,.002,.033),(-.031+i*.0039,-.006,-.156),grip,0.,parent=tag)
    key(tag,"rotation_euler",[(1,(-.036,-.142,-.036)),(53,(-.042,-.17,-.086)),
            (94,(-.018,.184,-.067)),(109,(-.113,-.16,-.099)),(117,(.027,-.178,.052)),
            (121,(-.081,-.16,.05)),(128,(.026,-.188,.012)),(142,(-.012,-.144,.021))])
    # Right hand, fingers around the telescopic handle. A small castor
    # roll loads the wrist just before he steps clear.
    axis=Quaternion(V((0.,1.,0.)),pi*.5)@Quaternion(V((1.,0.,0.)),pi)
    path=[]
    guide=[]
    rotations=[]
    for j in range(150):
        f=j+1
        spin=H.keyed(ROLL,f)
        q=Quaternion(V((1.,0.,0.)),spin)
        bag.rotation_euler.x=spin
        bag.keyframe_insert("rotation_euler",frame=f)
        turn=q@axis
        p=PIVOT+q@BAR-turn@V((.093,.003,-.036))
        strength=H.keyed([(1,1.),(96,1.),(99,.92),(106,.397),(113,0.)],f)
        path.append((f,tuple(p),strength))
        guide.append((f,(.023,1.227,1.181)))
        rotations.append(turn)
    plant(a,"Right",path,guide)
    target=empty("8 Grip axis")
    target.rotation_mode="QUATERNION"
    c=a["arm"].pose.bones["RightHand"].constraints.new("COPY_ROTATION")
    c.owner_space=c.target_space="WORLD"
    c.target=target
    key(c,"influence",[(1,1.),(97,1.),(102,.476),(111,0.)])
    for j,m in enumerate(glove_space(a)):
        q=rotations[j]@m.to_quaternion().inverted()@a["mats"]["RightHand"][j].to_quaternion()
        if q.dot(target.rotation_quaternion)<0.:q.negate()
        target.rotation_quaternion=q
        target.keyframe_insert("rotation_quaternion",frame=j+1)


def direct(tid,s,scene,actors,n):
    runway(scene)
    hide("gate_sign","bag","dep1","dep2","case","seat_arm","seat_pan","seat_back")
    plate=M("8 Enamel navy",(.014,.039,.07),rough=.418)
    trim=M("8 Black rubber",(.006,.009,.01),rough=.697)
    gold=M("8 Lit characters",(.761,.478,.053),emit=(1.,.589,.082),emit_strength=1.49)
    ink=M("8 Backlit",(.423,.647,.831),emit=(.596,.767,1.),emit_strength=1.48)
    pearl=M("8 Brushed steel",(.34,.39,.41),metal=.712,rough=.366)
    # Replace the old raster departure notices.
    sign=empty("8 B16",(-1.217,2.516,1.946))
    box("8 Sign",(.796,.159,.579),(0.,0.,0.),plate,.031,parent=sign)
    for x in (-.27,.27):
        rod("8 Support",(x,0.,.232),(x,0.,1.13),.022,pearl,parent=sign)
    print_on("8 Gate","B16",(-.137,-.086,.083),.224,gold,parent=sign)
    print_on("8 Gate","FLIGHT\n  742",(.194,-.086,.083),.073,ink,parent=sign)
    print_on("8 Gate","LAST   CALL",(-.002,-.086,-.124),.079,ink,parent=sign)
    box("8 Rule",(.706,.0041,.009),(0.,-.084,-.198),gold,.002,parent=sign)
    for j in range(6):
        x=-3.4+j*1.36
        for y in (-1.,1.):
            box("8 Seal",(.016,.014,2.04),(x+y*.043,2.972,1.49),trim,.002)
        for k in range(10):
            rod("8 Rivet",(x,2.966,.634+.192*k),(x,2.975,.634+.192*k),.011,pearl,10)
    blue=W.cloth("8 Vinyl",(.027,.049,.107),(.078,.141,.213),thread=.004)
    for i in (-4,-3,-2,-1,1,2,3,4):
        x=(.572*abs(i)+.191)*(1 if i>0 else -1)
        box("8 Seat",(.513,.473,.113),(x,1.704,.387),blue,.047,(3,0,0))
        box("8 Back",(.516,.12,.52),(x,1.932,.664),blue,.051,(-11,0,0))
        box("8 Back pad",(.424,.021,.32),(x,1.856,.673),blue,.009,(-11,0,0))
        box("8 Headrest",(.496,.13,.153),(x,1.976,.909),blue,.038,(-11,0,0))
        for side in (-1.,1.):
            px=x+.261*side
            wire("8 Arm",[(px,1.607,.34),(px,1.535,.524),(px,1.657,.571),
                   (px,1.837,.578),(px,1.884,.328)],.014,pearl)
            box("8 Grip",(.041,.264,.035),(px,1.678,.589),trim,.014)
        if i<0:
            box("8 Reserved",(.329,.039,.078),(x,1.881,.814),plate,.011)
            print_on("8 Reserved","RESERVED",(x,1.858,.814),.041,ink)
    # Light streaks from runway lamps and a pool of terminal sodium.
    bounce((-.376,.931,2.181),(.343,.821,1.427),(1.,.761,.551),19.,.713)
    bounce((.914,.101,1.46),(.297,.836,1.117),(.46,.713,.959),13.,.461,True)
    bounce((-.776,-.173,1.527),(.013,.568,.823),(.609,.833,1.),19.,.276,True)
    bounce((-.547,-.716,1.781),(.376,.893,1.354),(.913,.871,.793),17.,.571)
    bounce((-.839,-.277,.647),(-.021,.261,.294),(.956,.724,.416),7.,.387)
    focus(scene,[(1,3.842),(18,2.316),(37,2.136),(62,2.031),
            (92,1.873),(104,1.713),(117,1.221),(127,1.388),(142,1.883),(150,1.876)],5.168)
    exposure(scene,[(1,-.246),(18,-.37),(37,-.774),(58,-.513),(82,-.235),
             (103,-.314),(127,-.082),(141,-.271),(149,-.413)])


def postcast(tid,s,scene,actors,n):
    from modern8_office import cough
    from modern8_clinic import exposed_wrist
    a=actors["patient"]
    collar_fit(a,-.005)
    exposed_wrist(a,"Left")
    exposed_wrist(a,"Right")
    # The actor twists while bending over the case. Blend each dart across
    # a longer run of cloth to avoid a hard horizontal crease at the chest.
    import numpy as np
    for piece in scene.objects:
        if piece.parent!=a["arm"] or piece.type!="MESH":continue
        if piece.name.startswith("8 Rolled arm"):
            # Keep the raised shoulder inside the short sleeve even in
            # the most extreme foreshortening of the second cough.
            side="Left" if "Left" in piece.vertex_groups[0].name else "Right"
            root=a["arm"].data.bones[side+"Arm"].head_local
            fore=a["arm"].data.bones[side+"ForeArm"].head_local
            axis=(fore-root).normalized()
            for v in piece.data.vertices:
                u=(v.co-root).dot(axis)/(fore-root).length
                t=max(.0,min(1.,(.292-u)/.133))
                v.co=v.co.lerp(root.lerp(fore,u),.483*t*t*(3.-2.*t))
            piece.data.update()
            continue
        if [g.name for g in piece.vertex_groups]!=["Hips","Spine02","Spine01","Spine"]:continue
        for v in piece.data.vertices:
            z=v.co.z*a["scale"]
            if z<1.017:continue
            mode=np.interp(z,[1.013,1.114,1.227,1.359],[0.,1.,2.,3.])
            weights=[exp(-((i-mode)/.927)**2) for i in range(4)]
            for i,g in enumerate(piece.vertex_groups):
                g.add([v.index],weights[i]/sum(weights),"REPLACE")
    luggage(a)
    cough(a,[(26,.574),(54,.921),(62,.679),(94,.937)],density=84,seed=491)

