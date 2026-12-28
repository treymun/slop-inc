"""The blue case. Claim ticket B16, an airport trolley and three different
travellers. Belt slats bend the feed curtains, the paper tumbles after the
passenger coughs and a second man walks through the shot. One video take.
"""
from modern8_bed import *


def prepare(tid,s):
    slate(s,"vhs","The blue case from Northway. His matching ticket goes down in the aisle. The woman across the belt looks back and a traveller walks in front of the camera.",
        [(1,"rubber conveyor grind and low airport hubbub"),(4,"rubber tongues scuff the bag"),
         (13,"baggage chime on the PA"),(20,"first distant cough"),(27,"camera bumps trolley handle"),
         (40,"metal case buckle clinks and someone draws breath"),(51,"second sharp cough"),
         (54,"thin paper escapes fingers"),(64,"crinkling ticket turns in the air"),
         (73,"briefcase swishes against passerby"),(78,"muffled cough and paper brushes tile"),
         (92,"footsteps pass close on right"),(105,"breath catches"),(114,"louder cough"),
         (127,"short cough"),(142,"last breath and baggage dolly clink")])
    s.update(fx={},props={},pos=(-.548,1.049,.0),yaw=83,ambient_scale=.329,light_scale=.58)
    s["set_opts"].update(cases=[],belt_speed=.774,day_e=173.,tube_e=39.)
    s.pop("pose_add",None)
    s["scan8"].update(grab=29,pickup=.958,wear=1.07)
    act(s,2,"pain",[(1,.09),(13,.183),(21,.723),(32,.28),(41,.12),(51,.671),
            (57,.617),(65,.392),(75,.698),(82,.446),(104,.431),(114,.891),
            (122,.477),(127,.863),(138,.371),(149,.313)],
        [(1,.397,.1),(22,.029,.021),(37,-.336,-.179),(46,.375,.083),(56,.37,-.763),
         (76,.028,-.46),(95,.144,.223),(109,.622,-.269),(123,.334,-.819),(146,.392,-.561)],
        shirt="oxford",tie=False,pocket=True,cut="short02",lived=True,tuck=True,wear=.813,
        gripR=[(1,.628),(39,.514),(51,.558),(55,.098),(69,.146),(96,.291),(122,.443),(146,.253)],
        gripL=[(1,.201),(16,.243),(36,.393),(52,.401),(94,.203),(126,.291),(149,.32)],
        blink=[9,19,21,34,51,53,62,78,88,102,114,117,128,133,147])
    pose(s,"Head","y",[(1,31),(12,28),(27,8),(35,-11),(47,4),(57,-4),
         (74,-13),(85,-17),(101,-5),(111,-28),(127,-16),(139,-26),(149,-19)])
    pose(s,"Spine","z",[(1,3),(25,2),(40,-6),(72,-9),(104,-13),(145,-9)])
    rear,cross=s["extras"]
    for actor in s["extras"]:
        actor.pop("coat",None)
        actor.pop("case",None)
    rear["pos"]=(2.734,3.522,0.)
    act(rear,7,"dread",[(1,.069),(49,.081),(68,.524),(108,.394),(121,.681),(147,.599)],
        [(1,.171,-.313),(36,.068,.32),(56,-.572,-.096),(114,-.381,.029),(140,-.714,.019)],
        blink=[11,33,51,62,107,122,144],outfit="zipper",dye=1,lod="support")
    pose(rear,"Head","y",[(1,4),(47,0),(59,22),(81,6),(111,26),(131,37),(146,22)])
    cross["pos"]=(-2.913,-.113,.0)
    act(cross,5,"fear",[(1,.064),(31,.187),(53,.293),(72,.561),(81,.727),
        (108,.533),(127,.294),(147,.313)],[(1,.349,.053),(27,.156,.211),(51,-.23,.28),
        (76,-.637,.19),(93,-.471,.081),(124,.082,-.023),(146,.191,.243)],
        blink=[11,31,53,67,85,108,143],shirt="driver",pocket=False,cut="short01",
        lived=True,tuck=True,wear=.841,gripR=[(1,.78),(47,.806),(71,.791),(93,.891),(132,.854),(150,.761)])
    mark(s,[(1,(1.699,1.189,.837),(2.981,2.143,.924)),
          (10,(1.513,1.064,.782),(2.791,2.073,.862)),
          (18,(1.36,.847,.797),(2.646,2.021,.771)),
          (26,(1.147,.392,.917),(1.825,2.037,.793)),
          (31,(1.081,.101,1.021),(.781,2.227,.978)),
          (39,(.881,-.407,1.095),(-.512,1.079,1.219)),
          (52,(.661,-.93,1.132),(-.418,1.036,1.221)),
          (63,(.448,-1.118,1.17),(-.342,.897,.983)),
          (71,(.417,-1.227,1.232),(-.324,.983,1.093)),
          (84,(.372,-1.341,1.31),(-.388,.814,1.279)),
          (96,(.327,-1.417,1.207),(-.369,.817,1.219)),
          (106,(.183,-1.368,1.163),(-.366,.931,1.257)),
          (116,(.06,-1.208,1.186),(-.336,1.149,1.314)),
          (137,(-.003,-1.06,1.181),(-.317,1.334,1.249)),
          (150,(-.077,-.927,1.147),(-.406,1.316,1.142))],
         [(1,39),(13,46),(24,43),(35,32),(49,43),(59,38),(67,32),
          (92,38),(106,43),(119,51),(139,58),(150,53)],.0053,1.47,908)


def hardcase(base,tint,binding,number,shell=True):
    ink=M("8 Chrome lock",(.073,.077,.082),rough=.394,metal=.629)
    lining=M("8 Vinyl",(.021,.017,.018),rough=.681)
    trim=W.cloth("8 Tape",binding,thread=.0034)
    amber=M("8 Handle",(.081,.047,.031),rough=.516)
    case=W.cloth("8 Samson",tint,rough=.486,thread=.0014)
    alloy=steel()
    # Upper and lower cases, hinge, catch and trolley guards.
    box("8 Lower body",(.703,.491,.191),(.0,.0,.101),case,.062,parent=base)
    box("8 Lid",(.703,.493,.159),(.0,.0,.203),case,.052,parent=base)
    box("8 Zip",(.718,.508,.022),(.0,.0,.145),lining,.01,parent=base)
    for i in (-1,1):
        for side in (-1,1):
            box("8 Foot",(.049,.037,.014),(.257*i,.162*side,.008),lining,.007,parent=base)
            box("8 Bumper",(.079,.062,.16),(.308*i,.217*side,.106),ink,.027,parent=base)
        box("8 Catch",(.059,.025,.059),(.211*i,-.249,.142),alloy,.011,parent=base)
        box("8 Clip",(.024,.01,.029),(.211*i,-.263,.143),ink,.003,parent=base)
        rod("8 Stud",(-.336,.196*i,.056),(-.332,.196*i,.251),.017,alloy,parent=base)
        rod("8 Roller",(.311,.159*i,.062),(.311,.195*i,.062),.056,lining,parent=base)
        ring("8 Bearing",(.311,.171*i,.062),.035,.01,alloy,(0.,1.,0.),base)
    wire("8 Web grip",[(-.099,-.243,.141),(-.093,-.314,.142),
             (.0,-.322,.142),(.093,-.314,.142),(.102,-.242,.142)],.015,amber,base)
    for i in range(5):
        if shell:
            box("8 Ridge",(.487,.016,.024),(.021,-.133+i*.067,.281),case,.009,parent=base)
        else:
            box("8 Pocket",(.483,.326,.037),(.0,.0,.282),case,.014,parent=base)
            break
    def belt(u,v):
        y,z=[(-.261,.133),(-.251,.245),(-.224,.278),
             (-.19,.292),(-.09,.3),(.0,.303),(.1,.299),
             (.211,.293),(.246,.256),(.259,.198),(.262,.147)][int(round(v*10.))]
        return .116+u*.069,y,z
    profile("Webbing",trim,belt,2,10,base,.006)
    box("8 Buckle",(.087,.033,.069),(.15,-.257,.144),ink,.012,parent=base)
    # Dog-eared printed tag at the front.
    paper=W.cloth("8 Claim",(.692,.723,.667),thread=.0028)
    orange=M("8 Handled",(.863,.226,.049),rough=.743)
    lead=M("8 Address",(.012,.016,.024),rough=.785)
    tag=empty("8 Tag",(-.157,-.076,.294 if shell else .302))
    tag.parent=base
    tag.rotation_euler.z=.094
    box("8 Ticket",(.204,.111,.002),(.0,.0,.0),paper,.0003,parent=tag)
    box("8 Stripe",(.037,.109,.002),(-.081,.0,.001),orange,.0002,parent=tag)
    print_on("8 Code",number,(-.017,.002,.0021),.051,lead,(0,0,-90),tag)
    rng=Random(71)
    for i in range(17):
        box("8 Barcode",(.041,.003*rng.uniform(.773,1.431),.001),(.058,-.041+.005*i,.0012),lead,0.,parent=tag)
    wire("8 Loop",[(-.078,-.046,.141),(-.116,-.278,.151),(-.169,-.249,.263),
           (-.206,-.189,.311),(-.215,-.113,.307)],.003,lining,base)



def reclaim():
    hide("ev_flap","ev_belt3","ev_reclaim_sign")
    blue=(.058,.119,.237)
    brown=(.279,.126,.064)
    ash=(.161,.163,.169)
    fawn=(.707,.433,.151)
    red=(.271,.018,.014)
    black=M("8 Heavy mat",(.017,.021,.023),rough=.561)
    grey=M("8 Scuffed",(.112,.116,.136),rough=.477,metal=.311)
    yellow=M("8 Code",(.814,.44,.012),emit=(1.,.691,.114),emit_strength=.72)
    white=M("8 Type",(.679,.733,.819),emit=(.681,.747,.901),emit_strength=1.083)
    sky=M("8 Carrier",(.011,.036,.105),emit=(.004,.041,.146),emit_strength=.677)
    amber=M("8 Flash",(.921,.362,.029),emit=(1.,.36,.03),emit_strength=1.496)
    tints=[(blue,fawn),(red,ash),(ash,blue),(brown,red),(red,fawn)]
    for i,(color,belt) in enumerate(tints):
        pack=empty("8 Luggage")
        x0=[3.191,2.059,1.186,.168,-.743][i]
        for f in range(1,152,3):
            x=x0-.774*f/30
            pack.location=(x,2.113+.043*sin(i*2),.406+.0021*sin(27.*x))
            pack.rotation_euler=(.007*cos(28*x),.006*sin(34*x),.119*sin(i)+.008*sin(2.8*x))
            pack.keyframe_insert("location",frame=f)
            pack.keyframe_insert("rotation_euler",frame=f)
        hardcase(pack,color,belt,("B16","S30","H32","M47","T61")[i],i%2==0)
    # Feed flaps bow, fold and then bounce free of the trailing edge.
    for i in range(8):
        y=1.749+.1*i
        fin=empty("8 Flap",(2.981,y,1.))
        box("8 Flap",(.013,.096,.588),(.0,.0,-.294),black,.004,parent=fin)
        if i in (1,2,3,4,5,6):
            # The free edge rides the *top* of the case until its tail
            # clears. Advancing purely by angle would let the first two
            # tongues pass through the blue case at the beginning.
            a=1.068 if i not in (1,6) else 1.024
            keys=[]
            for f in range(-6,45):
                run=max(.0,2.981-(3.191-.774*f/30-.367))
                t=min(a,atan2(run,.279))+.005*sin(.418*f+i)
                keys.append((f,(.0,t,.0)))
            for f,t in ((46,.611),(48,.152),(49,.011),(51,.167),(54,.0),(57,.036),(62,.0)):
                keys.append((f+abs(i-4)//2,(.0,t,.0)))
            key(fin,"rotation_euler",keys)
        for z in (.021,.183,.229,.347):
            box("8 Abrasion",(.002,.058,.004),(-.007,.0,-z),grey,.001,parent=fin)
        box("8 Anchor",(.026,.076,.095),(2.958,y,1.022),grey,.004)
        rod("8 Rivet",(2.939,y,1.034),(2.949,y,1.034),.009,steel(),9)
    for y in (1.642,2.562):
        box("8 Edge post",(.123,.091,.729),(2.969,y,.762),grey,.013)
        for i in range(8):
            box("8 Hazard",(.009,.091,.034),(2.904,y,.486+.078*i),yellow,.0,(24,0,0))
    # Northway. The gate number and claim tag travel between recordings.
    for side in (-1,1):
        box("8 Warning lens",(.055,.116,.081),(2.928,2.1+.534*side,1.181),amber,.016)
    glow(amber,[(1,2.),(6,6.),(16,1.1),(22,6.),(31,1.1),(39,5.),(47,1.1)])
    box("8 Header",(.09,1.119,.251),(2.932,2.1,1.219),sky,.031)
    print_on("8 Company","NORTHWAY     16",(2.886,2.079,1.255),.106,white,(90,0,-90))
    print_on("8 Line","RECLAIM     B",(2.886,2.086,1.158),.069,yellow,(90,0,-90))
    box("8 Hall sign",(3.992,.113,.47),(.21,4.381,2.12),black,.023)
    print_on("8 Hall sign","BAGGAGE   RECLAIM    B",(.21,4.321,2.12),.222,yellow)
    for x in (-1.598,2.01):
        rod("8 Hanger",(x,4.38,2.129),(x,4.38,3.871),.016,grey)
    # A section of the operator's aluminium trolley rolls out of frame.
    trolley=empty("8 Handle frame")
    trolley.parent=bpy.context.scene.camera
    key(trolley,"location",[(1,(.06,-.247,-.871)),(14,(.036,-.209,-.825)),
            (22,(.118,-.163,-.791)),(26,(.182,-.093,-.771)),(31,(.436,-.181,-.696)),
            (38,(1.23,-.329,-.638)),(47,(1.292,-.513,-.651))])
    trolley.rotation_euler.z=radians(-3)
    wire("8 Tubing",[(-.34,-.771,.0),(-.34,-.151,.0),(-.305,-.019,.0),
          (-.256,.0,.0),(.247,.0,.0),(.311,-.019,.0),(.34,-.108,.0),(.34,-.776,.0)],.017,steel(),trolley)
    rod("8 Handle",(-.249,.0,.0),(.252,.0,.0),.023,black,24,parent=trolley)
    for i in (-1,1):
        rod("8 Clamp",(.249*i,.0,.0),(.268*i,.0,.0),.026,yellow,parent=trolley)
        for j in range(6):
            rod("8 Grip",((.171+.009*j)*i,.0,.0),((.174+.009*j)*i,.0,.0),
                .0245,grey,20,parent=trolley)
    print_on("8 Baggage cart","TERMINAL   B",(.0,.0,.025),.024,yellow,(0,0,0),trolley)


def direct(tid,s,scene,actors,n):
    reclaim()
    bounce((1.881,1.861,1.416),(2.794,2.129,.651),(1.,.716,.434),43.,.779,True)
    bounce((-2.242,2.956,1.897),(-.477,1.086,1.319),(.614,.834,1.),197.,.471,True)
    bounce((1.231,.141,1.991),(-.546,1.043,1.331),(1.,.718,.424),99.,.797,True)
    bounce((-.83,-1.54,1.661),(-.471,-.121,1.197),(.779,.871,1.),38.,1.131,True)
    bounce((.177,.279,1.717),(-.615,1.103,1.383),(.941,.749,.589),27.,.847,True)
    sun=lamp("8 Slant","SUN",(-4.97,3.31,3.15),(1.,.724,.406),3.47,.4)
    aim(sun,(-.811,.0,.812))
    sun.data.angle=.067
    focus(scene,[(1,1.554),(13,1.589),(26,.974),(33,1.381),(41,2.018),(66,2.268),
        (84,2.401),(91,1.221),(96,1.391),(104,2.414),(120,2.36),(144,2.241)],4.713)
    exposure(scene,[(1,-.683),(19,-.45),(27,-.711),(35,-1.211),(47,-.806),
                   (58,-.914),(74,-.617),(94,-.473),(104,-.561),(119,-.811),(141,-.761)])



def turn_wrist(actor,orientations):
    target=empty("8 Crook")
    target.rotation_mode="QUATERNION"
    c=actor["arm"].pose.bones["RightHand"].constraints.new("COPY_ROTATION")
    c.owner_space=c.target_space="WORLD"
    c.target=target
    out=[]
    for j,frame in enumerate(glove_space(actor)):
        f=j+1
        r=orientations(f)
        q=r@frame.to_quaternion().inverted()@actor["mats"]["RightHand"][j].to_quaternion()
        if target.rotation_quaternion.dot(q)<0.:q.negate()
        target.rotation_quaternion=q
        target.keyframe_insert("rotation_quaternion",frame=f)
        out.append(Matrix.Translation(frame.translation)@r.to_matrix().to_4x4())
    return out


def claim(a,n):
    from modern8_contact import plant
    wrist=[(1,(-.342,.792,1.053),1.),(17,(-.213,.747,1.027),1.),
           (37,(-.279,.617,1.119),1.),(46,(-.297,.623,1.199),1.),
           (54,(-.246,.614,1.109),1.),(61,(-.221,.638,1.063),1.),
           (77,(-.331,.721,.971),1.),(112,(-.616,.731,.916),.716),
           (131,(-.477,.729,.931),.913),(150,(-.374,.821,.909),.731)]
    plant(a,"Right",wrist,[(1,(-.621,.717,1.011)),(50,(-.565,.572,1.021)),
         (72,(-.608,.619,.97)),(114,(-.747,.666,1.097)),(132,(-.671,.68,1.113))])
    def hold(f):
        pitch=H.keyed([(1,.417),(31,.237),(42,-.179),(54,.636),(69,.984),
                       (86,1.326),(126,1.391),(145,1.14)],f)
        # Fingers lead the turning hand, thumb on the top edge.
        return Quaternion(U,-.539)@Quaternion((0.,1.,0.),pitch)@Quaternion((1.,0.,0.),1.649)
    frames=turn_wrist(a,hold)
    stub=empty("8 B16")
    fasten(stub,frames[:54],(.17,.026,-.032),Matrix.Rotation(.096,4,'Z'))
    paper=W.cloth("8 Carbon copy",(.691,.657,.467),(.796,.729,.513),thread=.0012)
    indigo=M("8 Pen",(.017,.043,.086),rough=.86)
    strip=M("8 Punch",(.834,.227,.021),rough=.73)
    def leaf(u,v):
        return -.087+.174*u,-.047+.094*v,.004*sin(7*u)+.003*cos(5*v)+.008*v*u
    profile("Paper",paper,leaf,16,9,stub,.001)
    profile("Orange",strip,lambda u,v:V(leaf(.756+.083*u,v))+U*.0014,3,9,stub,.003)
    for k in (-1,1):
        print_on("8 Number","B16",(-.016,.0,.013*k),.037,indigo,(0,0 if k==1 else 180,0),stub)
    start=stub.location.copy()
    r=stub.rotation_quaternion.copy()
    for f in range(55,83):
        t=(f-54)/30.
        z=max(.011,start.z-t*.379-3.948*t*t+max(0.,t-.192)**2*2.2)
        offset=V((.164*t+.038*sin(t*10),-.148*t+.052*sin(t*14),z-start.z))
        grip=Quaternion(U,5.188*t)@Quaternion((1.,0.,0.),t*9.118)@r
        quat=grip.slerp(Quaternion(U,-2.394),min(1.,max(.0,(.228-z)/.217)))
        if stub.rotation_quaternion.dot(quat)<0.:quat.negate()
        stub.location=start+offset
        stub.rotation_quaternion=quat
        stub.keyframe_insert("location",frame=f)
        stub.keyframe_insert("rotation_quaternion",frame=f)
        if z<=.013:break


def attache(a):
    base=empty("8 Attache")
    handle=turn_wrist(a,lambda f:Quaternion(U,.014*sin(f*.237))@
           Quaternion((0.,1.,0.),1.517+.172*cos(f*.216))@Quaternion((1.,0.,0.),1.571))
    leather=W.cloth("8 Case leather",(.076,.037,.022),(.124,.051,.022),thread=.0021,rough=.479)
    brass=M("8 Brass",(.396,.217,.086),rough=.417,metal=.677)
    dark=M("8 Handle",(.021,.011,.009),rough=.52)
    for j,m in enumerate(handle):
        f=j+1
        base.location=m@V((.081,.0,-.029))
        base.keyframe_insert("location",frame=f)
        base.rotation_euler=(.087+.067*sin(f*.223),.119*sin(f*.267),.083*cos(f*.094))
        base.keyframe_insert("rotation_euler",frame=f)
    box("8 Attache",(.487,.133,.353),(.0,.0,-.261),leather,.023,parent=base)
    box("8 Welt",(.488,.018,.356),(.0,.031,-.261),dark,.008,parent=base)
    wire("8 Handle",[(-.105,.0,-.097),(-.096,.0,-.011),(-.071,.0,.0),
            (.071,.0,.0),(.096,.0,-.011),(.105,.0,-.097)],.013,dark,base)
    for i in (-1,1):
        box("8 Buckle",(.049,.062,.017),(.177*i,.032,-.084),brass,.006,parent=base)
        ring("8 Cleat",(.098*i,.0,-.073),.019,.006,brass,(.0,1.,.0),base)


def postcast(tid,s,scene,actors,n):
    from modern8_office import cough
    a=actors["patient"]
    collar_fit(a,-.005)
    collar_fit(actors["extra1"],-.005)
    collar_fit(actors["extra0"],.102)
    claim(a,n)
    attache(actors["extra1"])
    cough(a,[(21,.762),(50,.633),(78,.766),(114,.892),(127,.511)],density=77,seed=333)

