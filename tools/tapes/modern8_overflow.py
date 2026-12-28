"""A chair in the aisle, one cot beyond another, and a member of staff
carrying the last folded blankets in Corridor C. Two people try to attract
her attention at once, in the unsteady light of the door to the street.
"""
from modern8_bed import *


def prepare(tid,s):
    slate(s,"vhs","The camera pushes past the empty wheelchair. An amber light sweeps in as the orderly with a stack of linen stops beside a raised arm.",
       [(1,"wheel spins on a tile seam"),(4,"thin distant tannoy"),(17,"blanket shifts on nearest cot"),
        (25,"breathing from right seat"),(36,"wheels skid and check"),(48,"a dry man's cough"),
        (54,"door at left bumps stop"),(61,"cot cough interrupts tannoy"),
        (77,"quick footsteps in the aisle"),(85,"someone calls out from a trolley"),
        (102,"wheel crosses hard threshold"),(113,"sheet and a soft moan, approaching footsteps"),
        (127,"nurse takes short breath in"),(135,"two people cough at once"),(142,"shoe squeak"),
        (148,"linen shifts"),(160,"recorder dips and settles, door closing")])
    s["scan8"].update(grab=37,strain=105,pickup=1.043,wear=1.127)
    s.update(props={},fx={},ambient_scale=.163,light_scale=.48,
        set_opts=dict(gurneys=[(-.862,.911,"p"),(.864,2.331,"p"),(-.86,3.741,"sheet"),(.883,5.116,"body"),
                     (-.829,6.617,"sheet"),(.879,7.836,"body"),(-.873,9.123,"sheet")],
        chairs=[(1.001,-.42,270),(-.994,5.271,90),(1.012,6.413,270)],
        ivs=[],night=True,flicker={"1":.13,"2":.014},dead=[3]))
    s["extras"]=[s["extras"][j]for j in (0,1,5)]
    a,b,c=s["extras"]
    for actor in (s,a,b,c):
        for k in ("coat","trousers","reach","coat_amt"):
            actor.pop(k,None)
    s["pos"]=(.037,6.864,.0)
    a["pos"]=(-.863,.93,.86)
    b["pos"]=(.86,2.378,.861)
    c["pos"]=(.621,-.214,-.033)
    act(s,9,"fear",[(1,.174),(32,.203),(61,.189),(87,.373),(116,.214),
        (128,.413),(137,.541),(147,.691),(162,.341)],
        [(1,.241,.0),(37,-.083,.0),(75,.326,-.211),(121,-.16,-.273),
         (137,-.524,-.379),(148,.416,-.271),(159,-.713,-.268)],
        blink=[17,52,68,95,113,129,139,149,152],cut="ponytail01",outfit="zipper",dye=1,
        gripR=[(1,.43),(72,.416),(105,.63),(153,.532)],
        gripL=[(1,.417),(58,.616),(107,.438),(146,.716)])
    pose(s,"Head","x",[(1,-9),(88,-16),(114,-24),(138,-11),(150,-8),(163,-4)])
    pose(s,"Head","y",[(1,-12),(51,22),(96,4),(122,-14),(137,-34),(148,11),(161,-32)])
    for k,g in enumerate((a,b)):
        act(g,3 if k==0 else 8,"pain",[(1,.231),(24,.468),(57,.834),(74,.211),(87,.759),
            (121,.249),(137,.888),(155,.434)],[(1,.086,.144),(33,.11,.514),(109,.412,.477),
             (141,-.381,.243),(162,.341,.294)],outfit="ward",standing=True,tight_collar=True,
            blink=[8,26,42,55,59,82,91,95,103,138,157],cut="bob02" if k==0 else "braid01",
            gripL=[(1,.14),(52,.328),(88,.069),(115,.279),(147,.09),(164,.451)])
    pose(a,"Head","z",[(1,8),(37,17),(64,13),(88,31),(116,22),(131,13),(159,7)])
    act(c,1,"pain",[(1,.153),(21,.174),(41,.423),(48,.936),(62,.561),(87,.331),(154,.372)],
        [(1,-.115,-.573),(28,-.331,-.418),(44,.361,-.311),(56,.014,-.378),(82,.377,-.066)],
        shirt="overtime",cut="short04",lived=True,tuck=True,dart=True,pocket=False,wear=.772,
        blink=[17,21,32,47,49,54,71,80,101,117,153],gripR=[(1,.339),(43,.732),(71,.416)])
    pose(c,"Head","x",[(1,6),(41,17),(48,37),(54,11),(67,8),(79,21)])
    pose(c,"Spine","x",[(1,-8),(38,-3),(49,14),(56,-4),(72,-8)])
    mark(s,[(1,(-.311,-3.186,.699),(-.461,-1.898,.627)),
            (12,(-.242,-3.082,.798),(-.31,-1.374,.723)),
            (24,(-.067,-2.927,1.113),(.183,-.374,1.156)),
            (41,(.171,-2.619,1.377),(.427,.241,1.153)),
            (53,(.266,-2.398,1.384),(.443,.262,1.071)),
            (67,(.168,-2.001,1.403),(.091,1.012,1.269)),
            (82,(.127,-1.739,1.38),(-.191,1.576,1.236)),
            (102,(.137,-1.47,1.367),(-.276,1.748,1.212)),
            (116,(.029,-1.163,1.314),(-.121,2.191,1.197)),
            (136,(-.041,-.969,1.337),(-.077,1.971,1.253)),
            (153,(.022,-.731,1.339),(-.083,1.816,1.237)),
            (165,(.083,-.529,1.227),(-.151,1.183,1.172))],
         [(1,47),(15,36),(24,34),(42,31),(55,28),(71,29),(84,34),(110,39),(138,41),(162,33)],.0057,1.173,971)





def unoccupied():
    dark=rubber()
    pipe=steel()
    blue=W.cloth("8 Seat",(.023,.034,.047),(.048,.081,.092),thread=.0036)
    vinyl=W.cloth("8 Armrest",(.034,.057,.077),thread=.0038)
    worn=M("8 Oxide",(.12,.091,.057),metal=.316,rough=.3)
    frame=empty("8 Empty chair")
    route=[(1,(-.51,-2.153,.0),-.617),(17,(-.553,-2.079,.0),-.641),
           (31,(-.657,-1.941,.0),-.773),(36,(-.698,-1.901,.0),-.809),
           (39,(-.686,-1.906,.0),-.797),(51,(-.688,-1.912,.0),-.801)]
    key(frame,"location",[(f,pos)for f,pos,_ in route])
    key(frame,"rotation_euler",[(f,(.0,.0,r))for f,_,r in route])
    for side in (-1,1):
        x=.269*side
        wheel=empty("8 Wheel",(x,.109,.322))
        wheel.parent=frame
        ring("8 Tyre",(0,0,0),.301,.021,dark,(1,0,0),wheel,48)
        ring("8 Rim",(side*.006,0,0),.289,.013,pipe,(1,0,0),wheel,48)
        ring("8 Push rim",(.047*side,.0,.0),.269,.011,pipe,(1,0,0),wheel,48)
        rod("8 Hub",(-.061,.0,.0),(.061,.0,.0),.026,worn,17,parent=wheel)
        for j in range(24):
            t=j*tau/24
            rod("8 Spoke",(.034*(-1)**j,.0,.0),(.0,.289*cos(t),.289*sin(t)),.0018,pipe,7,parent=wheel)
            if j%6==0:
                rod("8 Stay",(.0,.292*cos(t),.292*sin(t)),(side*.046,.27*cos(t),.27*sin(t)),
                  .005,pipe,9,parent=wheel)
        key(wheel,"rotation_euler",[(f,(-1.0*(p[1]+2.153)/.322,.0,.0))for f,p,_ in route])
        x=.212*side
        wire("8 Chassis",[(x,.348,.944),(x,.223,.917),(x,.208,.819),(x,.193,.238),
              (x,.11,.206),(x,-.217,.199),(x,-.272,.314),(x,-.282,.497),
              (x,-.213,.594),(x,.16,.594)],.014,pipe,frame)
        rod("8 Spindle",(x,-.18,.213),(-x,-.17,.431),.011,pipe,parent=frame)
        ring("8 Wheel",(x,-.299,.081),.063,.018,dark,(1.,.0,.0),frame)
        rod("8 Fork",(x,-.293,.081),(x,-.224,.231),.014,worn,parent=frame)
        rod("8 Handle",(x,.231,.934),(x,.419,.971),.023,dark,parent=frame)
        box("8 Rest",(.046,.352,.039),(x,-.02,.619),vinyl,.017,parent=frame)
        wire("8 Swing",[(x,-.226,.407),(x,-.34,.367),(x,-.423,.151)],.014,pipe,frame)
        box("8 Foot",(.186,.21,.031),(x*.56,-.479,.144),dark,.014,(5,0,0),frame)
        for j in range(8):
            box("8 Rubber tread",(.138,.007,.006),(x*.56,-.542+.019*j,.158+.0017*j),worn,.002,parent=frame)
    profile("Seat",blue,lambda u,v:((u-.5)*.428,-.187+v*.391,
                .424-.031*sin(pi*u)+.006*cos(u*19+v)),36,17,frame,.008)
    profile("Back",blue,lambda u,v:((u-.5)*.412,.207+.036*sin(pi*u)+.007*cos(u*17-4*v),
              .431+.426*v-.017*sin(pi*u)),36,22,frame,.009)
    box("8 Wheels",(.194,.018,.067),(.04,.177,.708),worn,.008,parent=frame)
    print_on("8 Wheels","C / 08",(.04,.166,.709),.037,cotton("Cloth",True),parent=frame)


def overflow():
    hide("ev_gblanket","ev_cup","ev_floor_litter","dm_hsign","dm_cbin")
    unoccupied()
    white=cotton("White")
    red=W.cloth("8 Covers",(.161,.026,.012),(.374,.061,.028),thread=.0063)
    blue=W.cloth("8 Covers",(.071,.123,.194),(.096,.17,.269),thread=.0049)
    paint=M("8 Arrow",(.863,.596,.034),rough=.561)
    dark=M("8 Night sign",(.016,.049,.181),emit=(.013,.031,.117),emit_strength=.616)
    light=M("8 Clear white",(.701,.814,.918),emit=(.731,.926,1.),emit_strength=1.71)
    clamp=steel()
    for k,(x,y) in enumerate(((-.862,.911),(.864,2.331))):
        def wool(u,v):
            ox=2*u-1
            xx=x+.339*ox-.016*ox**7
            yy=y-.973+.954*v
            h=.192-.237*ox**8+.048*sin(3*v+2*u)
            h+=.021*sin(13*u-6*v)+.012*cos(27*u+9*v)*sin(12*u-2*v)
            h+=.111*exp(-((v-.157)/.186)**2)+.043*exp(-((v-.956)/.061)**2)
            return xx,yy,.872+h+.014*cos(47*u+v*3.)
        profile("Ward rug",red if k==0 else blue,wool,61,49,None,.011)
        for j in range(3):
            piping("Binding",white,wool,[(i/58,.936+.022*j)for i in range(59)],.0031,None)
        sphere("8 Rolled pillow",(x,y+.598,.914),.234,white,(1.213,.749,.284))
        for side in (-1,1):
            xx=x+side*.347
            wire("8 Rail",[(xx,y-.912,.724),(xx,y-.746,.916),(xx,y-.673,.928),
              (xx,y+.313,.917),(xx,y+.533,.829)],.014,clamp)
            for j in range(4):
                rod("8 Brace",(xx,y-.574+.233*j,.691),(xx,y-.574+.233*j,.921),.009,clamp)
    box("8 C",(.983,.093,.289),(.0,.731,2.174),dark,.022)
    print_on("8 C","CORRIDOR   C",(.0,.681,2.224),.104,light)
    print_on("8 C","TEMPORARY   WARD",(.0,.681,2.105),.048,light)
    for x in (-.409,.409):
        rod("8 Rod",(x,.724,2.239),(x,.724,2.776),.009,clamp)
    for i in range(21):
        y=-1.582+.217*i
        for j in (-1,1):
            box("8 Line",(.047,.189,.003),(.367*j,y,.003),paint,.001)
    for row in range(11):
        i=row%3
        y=.441+.694*row
        for side in (-1,1):
            box("8 Chevron",(.039,.219,.004),(side*.079,y,.003),paint,.001,(.0,.0,42.*side))
    # A wire flight rack of patient bags, chart envelopes and tape.
    for cx,cy in [(-1.094,-.621),(1.087,1.034)]:
        for i in (-1,1):
            rod("8 Rack",(cx+i*.151,cy,.0),(cx+i*.151,cy,1.658),.012,clamp)
        for i in range(4):
            z=.265+.378*i
            rod("8 Rack",(cx-.182,cy,z),(cx+.182,cy,z),.012,clamp)
            for k in range(2):
                cord=empty("8 Hanger",(cx+.049*k-.039,cy-.018,z))
                cord.rotation_euler.y=.096*sin(i*16+k)
                box("8 File",(.193,.043,.244),(.0,-.041*k,-.146),red if k==0 else blue,.012,parent=cord)
                wire("8 Cord",[(-.051,-.041*k,-.031),(.0,.0,.019),(.051,-.041*k,-.031)],
                    .004,white,cord)
                box("8 Name",(.131,.003,.037),(.0,-.041*k-.023,-.097),white,.001,parent=cord)



def clean_linen(a,n):
    from modern8_contact import plant
    from modern8_watch import align
    linen=empty("8 Last blankets")
    chalk=cotton("Chalk",True)
    pink=W.cloth("8 Coverlet",(.247,.094,.071),(.41,.157,.116),thread=.0048)
    pale=W.cloth("8 Flannel",(.119,.186,.206),(.247,.301,.33),thread=.0031)
    navy=W.cloth("8 Laundry",(.049,.081,.13),thread=.0046)
    for j,mat in enumerate([chalk,pale,pink,chalk]):
        leaf=empty("8 Fold",(.013*sin(j*2.),.013*cos(j*2.1),-.075+.05*j))
        leaf.parent=linen
        leaf.rotation_euler.z=.061*sin(j*3.81)
        def fold(u,v):
            x=2*u-1
            t=tau*v
            y=cos(t)
            z=sin(t)
            return (.216*x+.006*sin(3*t+j),.136*abs(y)**.313*(1 if y>0 else -1)+
              .013*cos(12*u+j)-.016*x**4,.027*abs(z)**.459*(1 if z>0 else -1)+
              .008*sin(13*u+j*.921)+.005*sin(32*u+2*t)+.024*x**4+.011*cos(u*9+t))
        profile("Roll",mat,fold,46,28,leaf,.018)
        box("8 Core",(.409,.239,.051),(.0,.0,.0),mat,.022,parent=leaf)
        for side in (.023,.949):
            piping("Seam",chalk if j!=3 else pale,fold,[(side,k/32)for k in range(33)],.0029,leaf)
        if j==3:
            for vv in (.18,.21,.38):
                piping("Tick",pale,fold,[(k/36,vv)for k in range(37)],.0021,leaf)
        if j==1:
            box("8 Tag",(.084,.009,.036),(-.057,-.151,.0),chalk,.004,parent=leaf)
            print_on("8 Mark","WARD  C",(-.057,-.157,.0),.017,navy,parent=leaf)
    centers=[]
    for i in range(n):
        f=i+1
        centre=(a["bp"]["LeftArm"][i]+a["bp"]["RightArm"][i])*.5
        strain=H.keyed([(1,.0),(131,.0),(142,.77),(148,1.),(154,.31),(165,.467)],f)
        centre+=V((.023*sin(f*.094)-strain*.044,-.298-.034*strain,-.224+.053*strain))
        roll=.046*cos(f*.081)+.121*strain
        tip=.024*sin(f*.094)-.064*strain
        centers.append((centre,Quaternion(U,tip)@Quaternion((.0,1.,.0),roll)))
    key(linen,"location",[(i+1,p) for i,(p,q) in enumerate(centers)])
    key(linen,"rotation_euler",[(i+1,q.to_euler())for i,(p,q)in enumerate(centers)])
    for side,sign in (("Right",-1.),("Left",1.)):
        path=[(i+1,tuple(p+q@V((sign*.211,.079,-.086))),1.)for i,(p,q) in enumerate(centers)]
        guides=[(i+1,tuple(p+q@V((sign*.287,.303,-.058))))for i,(p,q) in enumerate(centers)]
        plant(a,side,path,guides)
        def hold(f):
            q=centers[f-1][1]
            return q@Quaternion(U,-1.57-.24*sign)@Quaternion((1.,.0,.0),1.57+sign*.542)@Quaternion(U,-sign*.17)
        align(a,side,hold)


def direct(tid,s,scene,actors,n):
    overflow()
    bounce((-.25,-2.717,1.138),(-.63,-2.167,.626),(.364,.549,.739),8.174,.581,True)
    bounce((-.836,-1.474,1.633),(.854,-.436,1.134),(.443,.757,.831),27.,.78,True)
    bounce((.721,.292,1.523),(-.761,1.341,1.047),(.518,.611,.767),24.,.677,True)
    bounce((-1.077,-.719,1.217),(.894,-.37,.971),(1.,.339,.097),
          [(1,.0),(35,.06),(47,4.),(54,73.),(61,21.),(65,47.),(72,7.),(81,0.)],.377,True)
    bounce((-1.191,1.614,1.847),(.061,2.869,1.217),(1.,.458,.206),
          [(1,.17),(62,.16),(69,17.),(79,36.),(94,2.),(114,32.),
            (136,18.),(153,37.),(161,.11)],.743,True)
    bounce((-.189,.696,1.773),(.167,2.341,1.378),(.391,.717,.817),22.,.633,True)
    bounce((.917,3.516,1.979),(.0,3.884,1.117),(.343,.78,.672),43.,.714,True)
    bounce((-.143,6.398,1.994),(.043,5.317,1.253),(.243,.43,.717),56.,.844,True)
    focus(scene,[(1,1.046),(13,1.143),(23,1.907),(33,2.369),(45,2.297),
            (61,2.172),(77,3.441),(91,3.117),(108,3.016),(123,4.064),
            (137,3.394),(153,3.071),(165,2.428)],4.133)
    exposure(scene,[(1,.031),(24,-.237),(48,-.316),(55,-.719),(68,-.636),
        (87,-.174),(101,.061),(133,-.12),(151,-.27),(165,-.146)])


def postcast(tid,s,scene,actors,n):
    from modern8_contact import plant
    from modern8_watch import align
    orderly=actors["patient"]
    caller=actors["extra0"]
    second=actors["extra1"]
    collar_fit(orderly,.102)
    collar_fit(caller)
    collar_fit(second)
    collar_fit(actors["extra2"],-.005)
    for m in orderly["meshes"]:
        m.hide_render=True
    slacks=W.cloth("8 Slacks",(.047,.092,.109),(.07,.133,.173))
    border=W.cloth("8 Turn-up",(.036,.051,.092))
    shoes=W.solid("8 Shoe",(.061,.043,.038),.51)
    sole=W.solid("8 Grip",(.013,.017,.019))
    for side in ("Left","Right"):
        W.trousers(orderly,side,slacks,border,shoes,sole)
    for m in scene.objects:
        if m.parent!=orderly["arm"] or not m.name.startswith(("Gusset sleeve","Arm badge","Armhole welt")): continue
        for p in m.data.vertices:
            scale=orderly["scale"]
            w=min(1.,max(0.,(p.co.z*scale-1.214)/.155))
            p.co.z-=.018*w/scale
            p.co.x*=1.-.069*w
        m.data.update()
    seated=actors["extra2"]
    plant(seated,"Left",[(1,(.789,-.719,.601),1.),(25,(.771,-.714,.596),1.),
        (44,(.759,-.718,.577),1.),(48,(.767,-.723,.566),1.),(57,(.777,-.721,.579),1.),
        (73,(.789,-.719,.601),1.)],[(1,(1.022,-.783,.631)),(73,(1.022,-.783,.631))])
    align(seated,"Left",lambda f: Quaternion(U,2.617)@Quaternion((.0,1.,.0),.277)@Quaternion((1.,.0,.0),2.938))
    print_gown(caller,"marsh","dots")
    print_gown(second,"pearl","cross")
    pre=set(scene.objects)
    clean_linen(orderly,n)
    # The fitted ankle boots have a flatter sole than her old footwear.
    # Track both heels and toes, translating the whole blanket carry with
    # the root, including the elbow guides and both constrained wrists.
    soles=[m for m in orderly["arm"].children if m.name.startswith("Rubber sole")]
    height=[]
    for j in range(n):
        scene.frame_set(j+1)
        contacts=[]
        for m in soles:
            bone=orderly["arm"].pose.bones[m.vertex_groups[0].name]
            p=orderly["arm"].matrix_world@bone.matrix@bone.bone.matrix_local.inverted()
            contacts.append(min((p@v.co).z for v in m.data.vertices[:40]))
        height.append(min(contacts))
    ride=empty("8 Soles")
    orderly["root"].parent=ride
    for m in set(scene.objects)-pre:
        if m!=ride and not m.parent:m.parent=ride
    for j,z in enumerate(height):
        smooth=.134*height[max(0,j-1)]+.732*z+.134*height[min(j+1,n-1)]
        ride.location.z=.001-smooth
        ride.keyframe_insert("location",frame=j+1,index=2)
    path=[(1,(-.643,.972,1.124),.2),(57,(-.627,.971,1.071),.416),
       (69,(-.561,1.19,1.087),.83),(77,(-.434,1.356,1.164),1.),
       (86,(-.317,1.46,1.334),1.),(91,(-.349,1.483,1.288),1.),
       (107,(-.486,1.367,1.103),1.),(118,(-.495,1.341,1.093),1.),
       (134,(-.367,1.541,1.226),1.),(141,(-.304,1.527,1.288),1.),
       (146,(-.346,1.535,1.234),1.),(153,(-.407,1.421,1.186),1.),
       (164,(-.547,1.251,1.069),.95)]
    plant(caller,"Left",path,[(1,(-.579,1.098,.992)),(70,(-.509,1.163,.951)),
          (85,(-.471,1.296,1.041)),(109,(-.55,1.116,.974)),(142,(-.548,1.26,.99)),
          (164,(-.581,1.116,.984))])
    def angle(f):
        pitch=H.keyed([(1,.31),(73,.512),(86,.93),(94,.467),(115,.054),(138,.74),(145,.417),(164,.119)],f)
        return Quaternion(U,.37)@Quaternion((0.,1.,0.),-pitch)@Quaternion((1.,.0,.0),.79)
    align(caller,"Left",angle,[(1,.0),(56,.0),(76,1.),(161,1.)])

