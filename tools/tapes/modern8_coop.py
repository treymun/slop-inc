"""A farm visit at first light.
The nearer bird has her own escape route and moving remiges. Filmed
through the latch from the aisle, then over a bale of dark straw.
"""
from modern8_bed import *
from modern8_animal import animate


def prepare(tid,s):
    s.update(fx={},props={},light_scale=.531,ambient_scale=.216)
    s["set_opts"].update(poster=False,door_e=43.,door_emit=.942,lamp_e=18.,sun_e=291.,cage_light=43.)
    s["clips"][0].update(speed=.731)
    slate(s,"vhs","A hen pecks at a loose wire door. The worker starts to sneeze. She knocks the latch down and flies out into the corridor.",
        [(1,"straw and a light cough"),(8,"beak on mesh"),(16,"steel pail creaks"),
         (24,"he breathes in"),(32,"sharp sneeze and wingbeats from the back"),
         (44,"first hinge rattle"),(50,"second sneeze"),(53,"catch falls against wire"),
         (60,"wings beat at the bars"),(67,"hinge stop knocks"),(76,"straw kicks up"),
         (87,"feet scratch and hen scolds"),(99,"fast downstroke"),
         (110,"soft landing and microphone swish"),(122,"sandals shuffle"),(134,"muffled apology")])
    s["scan8"].update(grab=105,pickup=1.086,strain=52,wear=1.12)
    act(s,7,"gasp",[(1,.088),(17,.121),(24,.37),(32,.827),(39,.388),(44,.294),(51,.97),(55,.621),
           (61,.507),(74,.231),(80,.359),(97,.303),(111,.661),(131,.345),(137,.173)],
        [(1,-.562,-.211),(16,-.37,-.524),(28,.14,-.17),(44,-.118,-.41),(52,-.38,-.632),
         (58,-.814,-.37),(74,-.716,-.687),(91,-.718,-.716),(110,.317,-.794),(129,.716,-.581),(138,.417,-.637)],
         cut="short02",shirt="canvas",lived=True,wear=.91,tuck=True,
         gripR=[(1,.416),(16,.413),(24,.192),(35,.312),(47,.353),(56,.21),(82,.312),(99,.134),(127,.316)],
         gripL=[(1,.815),(43,.866),(57,.831),(83,.787),(97,.769),(119,.861),(139,.771)],
         blink=[11,24,31,34,37,43,48,51,54,69,77,101,124,131])
    pose(s,"Head","y",[(1,-29),(17,-12),(29,1),(44,6),(52,-3),(63,-21),(71,-25),
        (83,-31),(102,-11),(121,21),(135,18)])
    pose(s,"Head","x",[(1,6),(20,-11),(26,-18),(33,-3),(42,-14),(51,-4),(68,-12),(87,3),(108,16),(124,14),(137,-9)])
    pose(s,"Spine","y",[(1,-8),(26,1),(47,-2),(66,-7),(94,-4),(116,5),(139,13)])
    mark(s,[(1,(-1.618,-.823,1.464),(-2.291,-.091,1.422)),
      (9,(-1.381,-.969,1.451),(-2.212,-.077,1.383)),
      (17,(-.961,-1.198,1.474),(-1.387,.21,1.419)),
      (24,(-.572,-1.291,1.44),(-.86,.195,1.366)),
      (34,(-.226,-1.303,1.379),(-.81,.129,1.291)),
      (47,(.078,-1.27,1.314),(-.954,.211,1.261)),
      (55,(.269,-1.276,1.237),(-1.168,.028,1.27)),
      (64,(.394,-1.277,1.159),(-1.482,-.011,1.297)),
      (71,(.407,-1.288,1.108),(-1.474,-.164,1.049)),
      (78,(.327,-1.318,.974),(-1.285,-.331,.782)),
      (91,(.326,-1.522,.84),(-1.237,-.469,.747)),
      (101,(.392,-1.773,.86),(-.946,-.855,.771)),
      (108,(.43,-1.994,.869),(-.653,-1.213,.392)),
      (115,(.399,-2.129,.725),(-.394,-1.52,.201)),
      (121,(.356,-2.188,.696),(-.182,-1.78,.187)),
      (128,(.329,-2.319,.846),(-.296,-.629,.487)),
      (136,(.231,-2.384,1.171),(-.753,.151,1.271)),
      (140,(.213,-2.398,1.261),(-.794,.181,1.29))],
         [(1,59),(14,36),(27,46),(34,43),(53,33),(69,32),(79,43),
          (91,58),(106,38),(118,31),(126,25),(139,44)],.0043,1.173,947)


def bird(path,*args,**kwargs):
    return hen(lambda f:H.keyed(path,f),*args,**kwargs)


def hen(pos,n,seed,colour=0,lead=False):
    rng=Random(seed)
    base,end=[((.486,.281,.135),(.723,.512,.267)),
              ((.377,.292,.213),(.814,.627,.39)),
              ((.138,.051,.032),(.433,.168,.073)),
              ((.139,.117,.103),(.297,.242,.211))][colour]
    feathers=W.cloth("8 Fowl",base,end,thread=.0017)
    chest=W.cloth("8 Down",end,tuple(c*.56 for c in end),thread=.0021)
    dark=M("8 Feather tips",(.089,.051,.023),rough=.739)
    bill=M("8 Horn",(.634,.346,.066),rough=.394)
    eye=M("8 Eye",(.006,.002,.001),rough=.193,spec=.613)
    red=M("8 Comb",(.52,.024,.011),rough=.57)
    black=M("8 Flight",(.057,.041,.031),rough=.571)
    base=empty("8 Hen")
    body=empty("8 Shoulders")
    body.parent=base
    sections=[(.083,-.011,.019,.023),(.094,-.013,.062,.045),
       (.117,-.014,.097,.069),(.131,-.008,.118,.081),(.157,-.006,.142,.088),(.184,-.003,.153,.093),
       (.217,-.009,.161,.095),(.249,-.009,.148,.081),(.278,-.018,.121,.056),(.294,-.03,.021,.006)]
    shell=rail("8 Body",[(x,0.,z-.203,w,d)for z,x,w,d in sections],feathers,28)
    shell.parent=body
    shell.modifiers.new("8 Smoothed","SUBSURF").render_levels=1
    # Back feathers and tail fan. Individual planes have an arc across
    # the vane and a fine taper towards the end.
    def quill(anchor,mat,l,w,pitch,turn,root):
        def vane(t,v):
            x=-l*t
            y=(v-.5)*w*(.112+.882*sin(pi*t)**.56)
            z=.013*t*sin(pi*t)-.038*t*t+.0037*sin(pi*v)
            return (x,y,z)
        ob=profile("Remex",mat,vane,9,3,root)
        ob.location=anchor
        ob.rotation_euler=(0.,pitch,turn)
        return ob
    for i in range(10 if lead else 6):
        y=rng.uniform(-.043,.043)
        quill((-.087,y,.018),black if i%3<2 else dark,
              rng.uniform(.119,.181),.064,rng.uniform(.49,1.063),-y*5.7,body)
    def feathering(rows,parent,count,bearing):
        # Comb overlapping vanes towards the rear flank. A notch and a
        # small central ridge break up the texture even across the chest.
        vertices=[]
        indices=[]
        for i in range(count):
            j=rng.randrange(1,len(rows)-1)
            v=rng.random()
            z,x,w,d=[a+v*(b-a)for a,b in zip(rows[j],rows[j+1])]
            angle=rng.uniform(-pi,pi)
            nx,ny=cos(angle),sin(angle)
            start=V((x+nx*w,ny*d,z))
            normal=V((nx,ny,0.))
            drift=-V((1.,0.,0.))*bearing
            travel=(drift-normal*normal.dot(drift)-U).normalized()
            side=normal.cross(travel)
            length=rng.uniform(.017,.036) if bearing else rng.uniform(.014,.029)
            width=rng.uniform(.0039,.0089)
            k=len(vertices)
            for q in range(6):
                t=q/5
                bend=.0054*sin(pi*.73*t)-.003
                if bearing:
                    bend+=max(0.,z-.049)*t*.126
                p=start+travel*(length*t)+normal*bend
                for a in (-1,0,1):
                    wv=width*(.072+.927*sin(t*pi)**.471)
                    if q==4 and a==1:wv*=.668
                    vertices.append(p+a*side*wv+normal*(.00138 if a==0 else 0.))
                if q:
                    for a in range(2):
                        m=k+3*(q-1)+a
                        indices.append((m,m+1,m+4,m+3))
        ob=H.mesh_from("8 Vane field",vertices,indices,feathers,True)
        ob.parent=parent
        ob.data.materials.append(chest)
        ob.data.materials.append(dark)
        for i,face in enumerate(ob.data.polygons):
            k=i//10
            face.material_index=2 if not bearing and k%4==1 else 1 if k%6==0 else 0
    if lead:
        feathering([(z-.203,x,w,d)for z,x,w,d in sections],body,548,.771)
    neck=empty("8 Neck",(.064,0.,.022))
    neck.parent=body
    cape=[(-.067,.002,.036,.039),(-.034,.009,.073,.067),(.016,.021,.061,.055),
        (.051,.043,.043,.04),(.091,.059,.033,.032),(.112,.061,.027,.027)]
    ruff=rail("8 Hackle",[(x,0.,z,w,d)for z,x,w,d in cape],chest,22)
    ruff.parent=neck
    if lead:feathering(cape,neck,273,0.)
    face=empty("8 Beak",(.066,0.,.111))
    face.parent=neck
    sphere("8 Crown",(0.,0.,.0),.039,chest,(1.273,.862,.975),face)
    sphere("8 Mask",(.022,0.,-.002),.0246,red,(1.186,1.29,.771),face)
    sphere("8 Comb",(.005,0.,.036),.022,red,(1.853,.296,.646),face)
    for j in range(5):
        x=(j-2)*.013
        p=sphere("8 Crest",(x,0.,.045-.004*abs(j-2)),.008,red,(.82,.621,2.046),face)
        p.rotation_euler.y=-.519
    rod("8 Beak",(.033,0.,.0),(.077,0.,-.008),.0154,bill,9,.0024,face)
    jaw=empty("8 Jaw",(.032,0.,-.013))
    jaw.parent=face
    rod("8 Lower beak",(0.,0.,0.),(.041,0.,-.0),.0113,bill,9,.0015,jaw)
    wings=[]
    feet=[]
    for side in (-1.,1.):
        p=sphere("8 Wattle",(.032,.007*side,-.024),.0096,red,(1.186,.438,2.31),face)
        p.rotation_euler.y=.327
        sphere("8 Cheek",(.017,.029*side,-.003),.014,red,(1.276,.328,1.02),face)
        sphere("8 Iris",(.021,.031*side,.006),.0079,bill,(.979,.817,.91),face)
        sphere("8 Pupil",(.023,.036*side,.006),.0049,eye,parent=face)
        wing=empty("8 Wing",(.071,.059*side,.031))
        wing.parent=body
        sphere("8 Coverts",(-.073,.021*side,-.009),.064,feathers,(1.637,.459,.921),wing)
        if lead:
            for j in range(29):
                y=.043*side+.007*sin(j*.77)
                z=-.052+.0031*j
                quill((-.021,y,z),chest if j%5==0 else feathers,.122+.012*cos(j*.79),.028,
                    -.227+.0142*j,-side*.087,wing)
        for i in range(10 if lead else 5):
            t=i/(9 if lead else 4)
            quill((-.067,.029*side,-.023+t*.058),
                  black if i%5==0 else dark if i%3 else chest,
                  .159-.041*t,.06,.057+.251*t,-side*(.064+.413*t),wing)
        wings.append((side,wing))
        leg=empty("8 Clawed foot")
        leg.parent=body
        rod("8 Shank",(.0,0.,.012),(.0,0.,-.123),.0071,bill,8,.0056,leg)
        sphere("8 Thigh",(.003,0.,.005),.037,feathers,(1.11,.781,1.47),leg)
        for k in (-1,0,1):
            wire("8 Claw",[(0.,0.,-.119),(.031,.013*k,-.124),(.055,.024*k,-.126)],.0031,bill,leg)
        feet.append((side,leg))
    for f in range(1,n+1):
        x,y,z,yaw,lean,spread,step=pos(f)
        phase=f*.988+seed
        crouch=.021*max(0.,sin(phase+.7))*step
        animate(base,f,(x,y,z),(0.,0.,yaw))
        animate(body,f,(0.,0.,.207-crouch),(0.,.039*cos(phase)*step+.09*spread,0.))
        peck=max(0.,sin(.178*f+seed))**7
        tilt=lean+.186*peck*(1.-spread)
        animate(neck,f,rotation=(.014,.035*sin(.631*f)+tilt,.19*cos(.214*f+seed)))
        animate(face,f,rotation=(.044*sin(.412*f+seed),-.49*tilt+.14*cos(.763*f+seed),
                 .316*sin(.261*f+seed)+.101*cos(.682*f)))
        animate(jaw,f,rotation=(.0,.036+(.09+.161*spread)*max(0.,cos(.79*f+seed)),0.))
        for side,wing in wings:
            animate(wing,f,rotation=(side*.2*spread,-.23+spread*1.034*sin(1.096*f),
                      -side*(.01+spread*(1.131+.184*cos(1.096*f)))))
        for side,leg in feet:
            stride=side*.449*step*sin(phase)
            lift=max(0.,side*cos(phase))*step*.017
            flight=spread*.891
            animate(leg,f,(-.019,.043*side,-.078),(0.,stride+flight,0.),
                    (1.,1.,(1.-(crouch+lift)/.124)/cos(stride)))


def loft(n):
    hide("cage_front","cage_post","cage_legs","trough","bucket","barn_lamp","cage_tube_panel","cage_tube_rim")
    wirecoat=M("8 Annealed wire",(.177,.137,.108),rough=.567,metal=.617)
    rust=M("8 Oxide",(.233,.057,.019),rough=.628)
    wood=M("8 Posts",(.18,.084,.026),rough=.81,tex="planks.png",tile=.72)
    dark=M("8 Shadow wood",(.124,.072,.039),rough=.746,tex="planks_grey.png",tile=.82)
    stems=M("8 Packed straw",(.513,.312,.082),rough=.947,tex="hay.png",tile=.73)
    feather=M("8 Straw",(.608,.367,.101),rough=.832)
    rope=M("8 Twine",(.391,.267,.159),rough=.92)
    orange=W.cloth("8 Oiled cotton",(.248,.114,.039),(.566,.289,.084),thread=.004)
    ground=M("8 Apron",(.133,.079,.04),rough=.791,tex="hay.png",tile=.416)
    for y in (-.98,.43,1.57):
        for x in (-1.979,-1.824):
            rod("8 Tie wire",(x,y,2.197),(x,y,2.97),.007,wirecoat)
    shade=M("8 Caged lamp",(.538,.477,.378),emit=(.961,.753,.573),emit_strength=1.013)
    box("8 Strip",(.221,3.174,.063),(-1.91,.4,2.198),dark,.016)
    box("8 Bulb",(.161,3.126,.021),(-1.91,.4,2.158),shade,.009)
    for j in range(24):
        y=-1.141+j*.134
        wire("8 Guard",[(-2.006,y,2.196),(-2.001,y,2.133),(-1.825,y,2.133),(-1.811,y,2.196)],.0044,wirecoat,smooth=False)
    box("8 Mat",(2.368,1.087,.012),(-1.37,.273,.004),ground,.005,(0,0,5))
    # Gate with a loose catch. Openings between the individual bars
    # preserve parallax and the bird's eye, even in the first close-up.
    for i in range(5):
        y=-1.596+i*.997
        box("8 Jumper",(.123,.063,1.871),(-2.192,y,.935),dark,.009)
        for z in (.412,.971,1.151,1.631):
            sphere("8 Nail",(-2.128,y,z),.009,wirecoat,(.646,1.,1.))
    for i in range(2):
        z=.45+.65*i
        for j in range(4):
            y=-.606+j
            leaf=empty("8 Door",(-2.151,y,z+.294))
            for k in (0.,-.966):
                box("8 Lath",(.034,.036,.607),(0.,k,0.),wood,.007,parent=leaf)
            for k in (-.28,.28):
                box("8 Lath",(.034,.935,.041),(0.,-.484,k),wood,.007,parent=leaf)
            for k in range(16):
                v=-.044-k*.058
                rod("8 Wire",(-.009,v,-.28),(-.009,v,.282),.0023,wirecoat,6,parent=leaf)
            for k in range(8):
                v=-.23+.064*k
                rod("8 Wire",(-.013,-.972,v),(-.013,.0,v),.0028,wirecoat,6,parent=leaf)
            if i==1 and j==1:
                key(leaf,"rotation_euler",[(1,(0.,0.,.173)),(8,(0.,0.,.118)),(13,(0.,0.,.207)),
                    (31,(0.,0.,.186)),(45,(0.,0.,.296)),(51,(0.,0.,.419)),
                    (57,(0.,0.,1.217)),(65,(0.,0.,1.867)),(72,(0.,0.,1.687)),(91,(0.,0.,1.814))])
                latch=empty("8 Catch",(.022,-.841,.061))
                latch.parent=leaf
                box("8 Hasp",(.018,.193,.023),(.0,-.074,0.),rust,.007,parent=latch)
                sphere("8 Knob",(.017,-.124,0.),.017,wirecoat,parent=latch)
                key(latch,"rotation_euler",[(1,(-.244,0.,0.)),(16,(-.112,0.,0.)),(44,(-.48,0.,.0)),
                    (49,(.045,0.,0.)),(53,(1.94,0.,0.)),(59,(1.197,0.,0.)),(72,(1.666,0.,0.)),(94,(1.561,0.,0.))])
    # Right doorway appears beyond the man. Working coat, hinge, and
    # a timber shutter broken by bright openings onto the yard.
    for x in (-.374,.977):
        box("8 Jamb",(.137,.191,2.37),(x,2.876,1.18),wood,.009)
    box("8 Lintel",(1.544,.184,.196),(.301,2.889,2.251),dark,.008)
    for i in range(5):
        box("8 Slat",(.61,.058,.108),(.676,2.724,1.071+i*.229),wood,.006,(0,-4,0))
    for i in range(8):
        box("8 Rafter",(6.,.118,.133),(0.,2.713-i*.841,2.841),wood,.008)
    for i in range(4):
        y=2.668-i*1.564
        box("8 Tie",(.178,5.715,.183),(-2.046+i*1.491,.0,2.972),dark,.006)
    wire("8 Hook",[(-.454,2.862,1.963),(-.454,2.712,1.963),(-.454,2.692,2.034)],.009,wirecoat)
    hook=empty("8 Hanging coat",(-.451,2.679,1.992))
    def coat(u,v):
        r=.106+.167*min(1.,v/.093)-.061*exp(-((v-.501)/.294)**2)
        a=.09+.032*cos(15*u)+.016*sin(27*u+1.193*v)
        return (u-.5)*r*1.97,a*(1.-.317*v),-.851*v-.036*abs(2.*u-1.)
    profile("Mac",orange,coat,28,14,hook,.009)
    for side in (-1,1):
        piece=ruffle("8 Coat sleeve",side*.222,.046,-.097,.174,.591,orange,3,.014,.07,side)
        piece.parent=hook
        piece.rotation_euler.y=side*.142
    key(hook,"rotation_euler",[(1,(.021,.016,.065)),(73,(-.097,.035,.09)),(120,(-.028,.094,-.111)),(140,(-.009,.024,-.074))])
    # Low bale, loose straws extending from every seam.
    bale=empty("8 Bale",(-1.342,-.43,.282))
    bale.rotation_euler.z=-.213
    box("8 Hay",(.681,.511,.548),(0.,0.,0.),stems,.043,parent=bale)
    for x in (-.193,.193):
        wire("8 Twine",[(x,y,z) for y,z in ((-.25,-.242),(-.267,.246),(-.223,.28),
            (.221,.28),(.265,.236),(.262,-.226),(.226,-.28),(-.216,-.28))],.006,rope,bale,False,True)
    rng=Random(213)
    # Stems share one mesh. The flight throws several out of the bundle.
    verts=[]
    faces=[]
    for i in range(1827):
        a=rng.uniform(0.,pi)
        dx,dy=cos(a),sin(a)
        x,y=rng.uniform(-2.11,.86),rng.uniform(-2.17,1.18)
        z=rng.uniform(.002,.014)
        if i<936:
            x,y=-1.342+rng.uniform(-.338,.338),-.43+rng.uniform(-.259,.259)
            z=rng.uniform(.544,.562)
        width=rng.uniform(.0008,.0026)
        length=rng.uniform(.019,.114)
        k=len(verts)
        for v in (-1.,1.):
            for u in (-1.,1.):
                verts.append((x+v*length*dx-u*width*dy,y+v*length*dy+u*width*dx,z+.0012*v))
        faces.append((k,k+1,k+3,k+2))
    H.mesh_from("8 Scatter",verts,faces,feather)
    for i in range(36):
        x,y=-1.39+rng.uniform(-.124,.14),-.471+rng.uniform(-.13,.138)
        blade=rod("8 Stem",(-.041,0.,0.),(.048,0.,0.),.00191,feather,5,.0004)
        vx,vy,vz=rng.uniform(-.882,1.274),rng.uniform(-1.379,.279),rng.uniform(.431,2.03)
        start=rng.randint(74,79)
        for f in range(start,start+22):
            t=(f-start)/30.
            z=.563+vz*t-4.9*t*t
            p=V((x+t*vx,y+t*vy,max(.009,z)))
            if abs(p.x+1.342)<.379 and abs(p.y+.43)<.302:p.z=max(.561,z)
            animate(blade,f,p,(.0,.163*sin(17.*t),i+11.8*t))
    return hook


def escape(n):
    # Flight paths use two free arcs with wing braking into each landing.
    path=[(1,(-2.428,-.119,1.105,-.44,.139,0.,0.)),
          (8,(-2.394,-.093,1.105,-.237,.531,.0,.214)),
          (17,(-2.373,-.063,1.105,-.381,.007,.0,.1)),
          (41,(-2.331,-.102,1.105,-.287,-.121,.0,.167)),
          (52,(-2.301,-.116,1.105,-.163,.504,.092,.463)),
          (58,(-2.232,-.143,1.105,-.336,.166,.284,.538))]
    for f in range(59,77):
        t=(f-58)/30.
        path.append((f,(-2.232+1.39*t,-.143-.465*t,1.105+2.038*t-4.9*t*t,
                -.336-.124*t,-.108+.349*t,sin(pi*t/.718)**.661,.481)))
    path.extend([(78,(-1.363,-.441,.56,-.588,.874,.198,.671)),
        (82,(-1.287,-.468,.56,-1.207,.129,.011,.661)),
        (92,(-1.218,-.527,.56,-1.316,.079,.0,.343)),
        (95,(-1.187,-.544,.56,-.771,.576,.236,.409))])
    for f in range(96,111):
        t=(f-95)/30.
        path.append((f,(-1.187+1.535*t,-.544-1.869*t,.56+1.33*t-4.9*t*t,
                  -.771+.06*sin(11.*t),.246+.179*t,.977*sin(pi*t/.601)**.673,.245)))
    path.extend([(113,(-.304,-1.598,.01,-.906,.464,.127,.834)),
         (119,(-.067,-1.793,.01,-.153,.011,.0,.953)),(126,(.258,-1.834,.01,.231,.176,.0,.919)),
         (140,(1.031,-1.671,.01,.256,-.081,.0,.968))])
    bird(path,n,417,1,True)
    for i in range(2):
        for j in range(4):
            if i==1 and j==1:continue
            y,z=-1.079+j,.453+.648*i
            t=39+3*j-5*i
            bird([(1,(-2.49,y,z,.249-.174*j,.167,.0,.025)),(t,(-2.55,y+.117,z,.331,.114,.0,.112)),
              (t+11,(-2.428,y+.07,z,-.871,.068,.487,.871)),
              (t+19,(-2.536,y-.176,z,-1.465,.119,.089,.916)),
              (104,(-2.601,y-.156,z,-.566,.56,.048,.363)),(140,(-2.519,y,z,.422,.07,.0,.261))],
              n,326+j+12*i,(i*2+j)%4)


def drifting(n):
    rng=Random(375)
    ivory=M("8 Stray down",(.582,.459,.241),emit=(.749,.517,.256),emit_strength=.127,rough=.743)
    mote=M("8 Grain dust",(.572,.337,.194),emit=(.971,.743,.414),emit_strength=.436)
    for i in range(19):
        def vane(u,v):
            return (.063*u,.012*(2.*v-1.)*sin(pi*u)**.475,.018*sin(pi*u)*u)
        debris=profile("Down",ivory,vane,12,3,None)
        side=-1 if rng.random()<.54 else 1
        start=rng.randint(55,69)
        key(debris,"scale",[(start-1,(0.,0.,0.)),(start,(1.,1.,1.))])
        origin=V((-2.206,rng.uniform(-.346,.048),rng.uniform(1.253,1.462)))
        velocity=V((rng.uniform(.319,1.119),rng.uniform(-.726,.021),rng.uniform(.333,.873)))
        for f in range(start,n+2,3):
            t=(f-start)/30.
            p=origin+velocity*t
            p.z+=.08*sin(9.*t+i)-.579*t*t
            p.y+=.067*sin(5.*t+i)
            p.z=max(.013,p.z)
            animate(debris,f,p,(4.166*t+side*i,6.73*t,side*3.42*t))
    for i in range(108):
        p=V((rng.uniform(-2.041,.496),rng.uniform(-.83,1.991),rng.uniform(.441,2.153)))
        speck=L.ball("8 Straw dust",rng.uniform(.0006,.0021),p,mote,1)
        key(speck,"location",[(1,p),(49,p+V((.029,.012,-.079))),
             (79,p+V((.143,.039,.014))),(n,p+V((.282,-.127,-.111)))])
    H.volume_range(7.,.09,"8",34)
    haze,nt,out=H.node_mat("8 Window dust")
    pv=nt.nodes.new("ShaderNodeVolumeScatter")
    pv.inputs["Color"].default_value=(.951,.79,.557,1.)
    pv.inputs["Density"].default_value=.034
    pv.inputs["Anisotropy"].default_value=.338
    nt.links.new(pv.outputs[0],out.inputs["Volume"])
    box("8 Dust",(5.717,5.718,3.1),(0.,0.,1.551),haze,0.)


def direct(tid,s,scene,actors,n):
    loft(n)
    escape(n)
    drifting(n)
    # Door light shafts cut across the passage in front of the handler.
    bounce((-.014,1.173,2.352),(-1.438,-.276,.714),(1.,.693,.348),124.,.718,True)
    bounce((-.822,-1.238,1.894),(-.754,.291,1.362),(.551,.691,.817),44.,.771)
    bounce((-1.771,-.971,1.61),(-2.286,-.083,1.393),(.973,.772,.557),14.,.319)
    bounce((.873,-.893,.891),(-.311,-1.319,.257),(.561,.728,.97),39.,.751)
    bounce((-.887,-.499,1.153),(-.751,.226,1.409),(.946,.743,.568),19.,.516)
    bounce((-.849,-1.493,1.56),(-1.412,-.422,.723),(.553,.696,.861),22.,.457)
    bounce((.691,-2.573,.819),(-.103,-1.488,.261),(1.,.673,.414),26.,.581)
    aim(lamp("8 Sun through gap","SPOT",(.451,2.706,2.046),(1.,.722,.396),631.,.094,spot=21),
        (-1.694,-1.037,.17))
    focus(scene,[(1,.916),(8,1.202),(17,1.68),(24,1.541),(36,1.71),
           (56,2.036),(65,2.524),(75,2.141),(94,1.768),(107,1.417),
           (115,1.048),(122,.65),(131,1.771),(138,2.811)],5.479)
    exposure(scene,[(1,-.206),(11,-.288),(27,-.441),(63,-.47),(86,-.375),
            (114,-.227),(128,-.551),(140,-.647)])


def postcast(tid,s,scene,actors,n):
    from modern8_contact import plant
    from modern8_office import cough
    a=actors["patient"]
    collar_fit(a,-.005)
    # Cover the sneeze, with the inside of the right palm under the nose.
    nose_tip=nose(a)
    wrist=[]
    rotation=[]
    grip=[(1,0.),(14,0.),(23,.479),(28,1.),(61,1.),(73,.937),(88,.597),(94,0.)]
    for j,m in enumerate(skin_frames(a,"Head")):
        f=j+1
        power=H.keyed(grip,f)
        local=Matrix(((1.,0.,0.),(0.,0.,-1.),(0.,1.,0.))).to_quaternion()
        q=m.to_quaternion()@Quaternion(V((0.,1.,0.)),-.507)@local
        rotation.append(q)
        p=m@(nose_tip+V((-.023,-.029,-.046)))-q@V((.084,.0,.0))
        wrist.append((f,tuple(p),power))
    plant(a,"Right",wrist,[(1,(-1.122,-.052,1.139)),(68,(-1.101,-.116,1.126))])
    guide=empty("8 Covering mouth")
    guide.rotation_mode="QUATERNION"
    c=a["arm"].pose.bones["RightHand"].constraints.new("COPY_ROTATION")
    c.owner_space=c.target_space="WORLD"
    c.target=guide
    key(c,"influence",grip)
    for j,m in enumerate(glove_space(a)):
        q=rotation[j]@m.to_quaternion().inverted()@a["mats"]["RightHand"][j].to_quaternion()
        if q.dot(guide.rotation_quaternion)<0.:q.negate()
        guide.rotation_quaternion=q
        guide.keyframe_insert("rotation_quaternion",frame=j+1)
    cough(a,[(31,.84),(49,.984)],(.946,.861,.62),94,.423,371)
    # The enamel pail is hung by its curved wire handle. Its slow swing
    # carries on independently after the two sharp movements of the arm.
    enamel=M("8 Pail",(.123,.131,.116),rough=.357,metal=.583)
    brim=M("8 Rolled edge",(.319,.287,.246),rough=.278,metal=.751)
    red=M("8 Painted stripe",(.309,.049,.018),rough=.567)
    grip=empty("8 Bucket")
    shell=rail("8 Pail",[(0.,0.,z,r,r) for z,r in
           [(-.432,.014),(-.432,.109),(-.423,.113),(-.401,.107),
            (-.219,.142),(-.187,.146),(-.181,.149),(-.176,.143),
            (-.217,.137),(-.409,.101),(-.417,.002)]],enamel,29)
    shell.parent=grip
    for z,r in [(-.414,.109),(-.201,.141),(-.181,.148)]:
        ring("8 Seam",(0.,0.,z),r,.005,brim,parent=grip)
    ring("8 Stripe",(0.,0.,-.224),.14,.006,red,parent=grip)
    rod("8 Handle",(0.,-.063,0.),(0.,.063,0.),.009,red,parent=grip)
    wire("8 Bail",[(0.,-.146,-.21),(0.,-.149,-.127),(0.,-.113,-.024),
         (0.,-.051,0.),(0.,.048,0.),(0.,.112,-.021),(0.,.149,-.123),(0.,.146,-.209)],
         .004,brim,grip)
    for j,m in enumerate(glove_space(a,"Left")):
        f=j+1
        p=m@V((.086,.0,.029))
        swing=H.keyed([(1,.057),(26,.067),(36,.23),(52,-.172),(63,.413),(81,-.271),
                      (94,.171),(118,-.121),(139,.082)],f)
        animate(grip,f,p,(swing,-.296+.087*sin(f*.163),.171*sin(f*.097)))

