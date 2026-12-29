"""The borrowed boots. A billet in November, first night of the cold.
The man on the next cot is watching a sergeant put a room in order.
"""
from period8_tools import *
from period8_tunic import dress,_cap
from period8_billet import shirt,writing,taper
from period8_boots import boot
from period8_traverse import S,dust
import period8_ward as W
from mathutils import Euler
from math import degrees
import random

Z=.539
HEM=[(1,(-.241,.144,.797)),(34,(-.241,.144,.797)),(39,(-.246,.143,.817)),
      (46,(-.311,.139,.874)),(51,(-.398,.121,.916)),(58,(-.531,.097,.949)),
      (64,(-.671,.127,.877)),(68,(-.743,.141,.799)),(72,(-.779,.14,.731)),
      (76,(-.781,.14,.694)),(84,(-.781,.14,.679))]
SWEEP=[(1,(-.097,.273,.757)),(34,(-.097,.273,.757)),(43,(-.169,.243,.801)),
       (54,(-.233,.199,.849)),(62,(-.334,.177,.844)),(69,(-.497,.197,.756)),
       (76,(-.519,.219,.737)),(87,(-.527,.229,.733)),(96,(-.531,.237,.731))]
TAKE=[(110,(-.547,.416,1.539)),(118,(-.547,.416,1.539)),(121,(-.559,.389,1.604)),
      (126,(-.581,.343,1.627)),(131,(-.714,.166,1.599)),(136,(-.736,.117,1.437)),
      (142,(-.683,.197,1.236)),(148,(-.684,.326,1.087)),(154,(-.679,.327,1.104)),
      (163,(-.681,.344,1.072)),(174,(-.693,.341,1.061))]
R_D=V((.291,-.871,-.319)).normalized()
R_T=V((.761,-.111,.53)).normalized()
L_D=V((-.31,-.874,-.211)).normalized()
L_T=V((-.753,.183,.169)).normalized()
TOP=R_D*.093-R_D.cross(R_T).normalized()*.046
SIDE=L_D*.119+L_D.cross(L_T).normalized()*.017


def prepare(s):
    for name in ("ev_caps","ev_coat","pose_add","reach"):
        s.pop(name,None)
    W.clear(s,914,.093)
    s.update(char="soldier",set="aidpost",pos=[-.431,.644,-.017],yaw=-9.,
        path=[[1,[.0,.0,.0]],[27,[.0,-.019,.0]],[37,[.013,-.039,-.013]],
              [54,[-.013,-.013,.0]],[70,[-.077,-.063,-.046]],[81,[-.061,-.041,-.019]],
              [99,[.0,.0,.0]],[180,[.0,.0,.0]]],
        inplace=1.,clips=[dict(clip="Mirror_Viewing",**{"from":1,"to":143},speed=.039)])
    actor(s,2,"dread",[(1,.11),(19,.141),(29,.17),(45,.092),(58,.231),(77,.149),
         (85,.416),(98,.277),(115,.167),(129,.19),(142,.336),(157,.461),(179,.397)],
         [(1,-.119,-.419),(9,.737,-.394),(16,.64,-.641),(26,-.711,-.479),
          (36,.617,-.671),(59,-.291,-.713),(66,-.114,-.417),(78,-.661,-.527),
          (91,-.407,-.619),(97,.171,-.14),(108,.177,.21),(121,.511,.171),
          (133,-.571,-.619),(146,-.496,-.691),(172,.091,-.371)],
         [18,31,54,75,92,99,127,149,178],hat=True,cut="short04",tight_collar=False,
         gripR=[(1,.217),(23,.307),(32,.19),(38,.71),(67,.779),(73,.427),(77,.149),
                (97,.276),(108,.169),(114,.703),(135,.717),(149,.673),(179,.717)],
         gripL=[(1,.217),(23,.276),(32,.149),(56,.177),(81,.13),(129,.26),(166,.411)],
         lids=[(1,.19),(29,.277),(52,.217),(79,.273),(91,.417),(108,.16),
               (126,.26),(138,.291),(146,.319),(156,.936),(169,.843),(179,.721)])
    bend(s,pose("Head","x",(1,11),(19,17),(26,24),(39,16),(56,13),(72,21),
              (81,23),(91,26),(99,14),(107,1),(118,1),(133,21),(141,22),(158,23),(175,21)),
           pose("Head","y",(1,11),(9,23),(18,16),(24,-16),(37,13),(59,-7),(72,-29),
               (84,-11),(95,-14),(105,3),(117,3),(133,-21),(154,-19),(178,-9)),
           pose("Head","z",(1,-4),(16,4),(34,11),(69,-6),(83,-11),(108,1),(118,1),(145,-9),(167,-13)),
           pose("Spine","x",(1,1),(19,3),(36,17),(53,16),(71,27),(78,23),(98,-1),
               (117,-3),(133,7),(146,4),(163,6),(179,7)),
           pose("Spine01","x",(1,1),(17,3),(35,21),(52,14),(71,17),(81,14),(98,1),(142,1),(169,7)),
           pose("Spine02","x",(1,-3),(11,1),(31,11),(53,16),(74,11),(89,3),(118,-6),(145,1),(175,4)),
           pose("Spine01","y",(1,7),(18,9),(39,21),(51,11),(66,-21),(72,-23),
                   (81,-24),(95,-11),(106,7),(116,7),(141,3),(171,-3)))
    right=[[1,[-.743,.597,.941],1.],[19,[-.741,.571,.914],1.],[26,[-.574,.421,.991],1.],
           [30,[-.427,.317,.994],1.]]
    left=[[1,[-.124,.571,.971],1.],[19,[-.123,.613,.941],1.],[26,[-.116,.536,.983],1.],
          [31,[-.093,.462,.974],1.]]
    for f in range(34,75):
        right.append([f,list(V(value(HEM,f))-TOP+V((.0,.016,.113+.037*exp(-((f-73.)/7.)**2)))),1.])
    for f in range(34,89):
        left.append([f,list(V(value(SWEEP,f))-SIDE+V((.0,.0,.11))),1.])
    right.extend([[81,[-.842,.478,1.097],1.],[89,[-.791,.419,1.067],1.],
           [98,[-.741,.411,1.134],1.],[103,[-.613,.391,1.427],1.],
           *[[f,list(p),1.] for f,p in TAKE]])
    left.extend([[94,[-.247,.346,.971],1.],[99,[-.144,.473,.923],1.],
          [111,[-.144,.617,.967],1.],[126,[-.147,.607,.937],1.],
          [149,[-.147,.61,.929],1.],[161,[-.141,.581,.949],1.],[174,[-.143,.569,.926],1.]])
    s["reach"]=[dict(bone="RightForeArm",pole=(-1.461,.647,1.017),pole_angle=-48.,keys=right),
                dict(bone="LeftForeArm",pole=(.413,.737,.919),pole_angle=-136.,keys=left)]
    c=dict(char="soldier",glb="soldier_lib0.glb",pos=[.0,.0,Z+.017],yaw=90.,inplace=1.,
           clips=[dict(clip="Cough_While_Sleeping",**{"from":3,"to":21},hold=191,speed=.03)])
    actor(c,12,"dead",[(1,.0)],[(1,.0,.0)],hat=False,cut="short04",tight_collar=False,
          lids=[(1,1.),(180,1.)],gripR=[(1,.311)],gripL=[(1,.244)])
    bend(c,pose("Head","y",(1,-31),(180,-31)),pose("Head","x",(1,-11),(180,-11)))
    c["reach"]=[dict(bone=side+"ForeArm",pole=(.0,sign,.691),pole_angle=ang,
         keys=[[f,[-.009,.247*sign,Z+.11],1.] for f in (1,180)])
         for sign,side,ang in ((1.,"Left",-136.),(-1.,"Right",-48.))]
    s["extras"]=[c]
    directions(s,"The borrowed boots. A man on the far side of the room draws a blanket to the top of the bed. He takes off his cap and stands by the head rail.",
       [(1,"fire in the grate"),(13,"boot buckle settles"),(26,"belt against rail"),
        (36,"fold caught"),(45,"blanket draws up to 72"),(74,"arm rests on wood"),
        (85,"a strained breath"),(110,"fingers on visor"),(118,"cap lifted free"),
        (148,"cap held against his chest"),(164,"fire pops in grate")],
        cuts=[24,81,133],wear=1.137,dye="amber",edge_flare=.541)


def dress_room(a,c,n):
    palm(a,"Right",[(1,1.,(.047,-.317,-.917),(.116,-.761,.237)),(19,1.,(.11,-.47,-.716),(.411,-.611,.131)),
           (34,1.,tuple(R_D),tuple(R_T)),(74,1.,tuple(R_D),tuple(R_T)),
           (83,1.,(-.279,-.581,-.661),(.711,-.49,.13)),(97,1.,(.214,-.713,.543),(.913,.117,.171)),
           (110,1.,(.46,.824,.13),(-.013,-.13,-.961)),(119,1.,(.46,.824,.13),(-.013,-.13,-.961)),
           (129,1.,(.49,.874,.037),(-.073,-.217,-.963)),(148,1.,(.94,.231,.211),(.191,.719,-.441)),
           (180,1.,(.917,.211,.163),(.114,.661,-.417))])
    palm(a,"Left",[(1,1.,(-.031,-.137,-.964),(-.107,-.907,.111)),
           (19,1.,(-.073,-.291,-.714),(-.367,-.871,.091)),
           (34,1.,tuple(L_D),tuple(L_T)),(91,1.,tuple(L_D),tuple(L_T)),
           (106,1.,(-.061,-.191,-.907),(-.113,-.789,.11)),
           (180,1.,(-.061,-.213,-.863),(-.217,-.731,.117))])
    dress(a,False,False,True,brace=True,collar=.517)
    # The right wrist turns almost a right angle with the peak.
    # Shorten the serge, line the opening and roll the lining back.
    lining=W.tint("Cuff cotton",(.123,.087,.061),(.417,.366,.261))
    cuff=next(o for o in a["arm"].children_recursive if
          o.name.startswith("Surgeon cuff") and o.parent.parent.name.startswith("Right"))
    cuff.location.z-=.013
    cuff.parent.scale=(.941,.941,1.)
    rings("Cotton lining",[(.041,.041,-.029),(.044,.042,-.009),
            (.04,.039,-.003),(.026,.027,-.003),(.023,.023,-.023)],lining,cuff.parent,42)
    shirt(c,(.41,.363,.271),False,True)
    # Close the back edge of the stand as the head turns with the cap.
    under=bind(a,"neck","Cotton stand",(-.004,-.02,1.404))
    rings("Stand",[(.07,.071,-.039),(.074,.076,.009),(.073,.08,.021),
         (.069,.078,.023),(.053,.063,.023),(.042,.042,.014)],lining,under,64,
          lambda p,t,i:(p[0],p[1],p[2]+.006*sin(t)))
    wool=layered("Weathered tweed",(.061,.041,.021),(.167,.139,.091),14,.012,.783,.0,.19)
    anchor=bind(a,"Head","Cap pin",(-.004,-.034,1.534))
    cap=pivot("Regimental cap",(.0,.0,.0))
    _cap(cap,2,wool)
    # Pin to head until the fingers close. Transfer the cap’s local
    # transform at the pinch, preserving tension at the visor.
    arm=a["arm"]
    scene=bpy.context.scene
    cap.rotation_mode="QUATERNION"
    for f in range(1,n+1):
        scene.frame_set(f)
        hand=arm.matrix_world@arm.pose.bones["RightHand"].matrix
        if f<=118:
            cap.matrix_world=anchor.matrix_world
            offset=hand.inverted()@anchor.matrix_world
        else:
            cap.matrix_world=hand@offset
        for path in ("location","rotation_quaternion","scale"):
            cap.keyframe_insert(path,frame=f)


def draw_up():
    """Wool dragged diagonally and pulled taut. Slow the edges and the
    underside behind the hands, form a crest and let it settle again.
    Square grid is in material coordinates, left edge at the feet."""
    import numpy as np
    ii,jj=np.meshgrid(np.linspace(0.,1.,104),np.linspace(-1.,1.,85),indexing="ij")
    u,v=1.-ii,jj
    def patch(f):
        hx,hy,hz=value(HEM,f)
        sx,sy,sz=value(SWEEP,f)
        # The edges hang longest below the sides of the mattress. The
        # nearer corner follows his hand a little later across the head.
        q=np.clip((f-34)/40.,.0,1.)
        y=.451*(1.487*v-.487*v**3)+.017*abs(v)**4*np.sin(33*u+5*v)
        wave=np.exp(-((y-hy)/.31)**2)
        lead=.047*(.14-y)+.013*np.cos(y*21)
        pull=np.sin(q*np.pi)
        lax=.247*pull*(1.-wave)+(.021+.012*pull)*np.sin(19.*y-4*q)
        start=hx+lax+lead
        x=start+(.983-start)*u
        x+=u*(1.-u)*(.028*np.sin(13*y+7*u)+.033*np.sin(19*u-4*y))
        x+=.017*abs(v)**4*np.cos(12*u+4*v)
        def blob(px,py,rx,ry):
            return np.exp(-((x-px)/rx)**2-((y-py)/ry)**2)
        # Envelope measured at 5 cm stations along the model’s back.
        top=np.interp(x,[-.78,-.721,-.631,-.51,-.452,-.391,-.311,-.23,-.098,
              .01,.14,.19,.299,.421,.557,.704,.831,.99],
             [.731,.807,.834,.833,.832,.879,.907,.921,.911,.923,.919,.893,
              .834,.777,.714,.709,.671,.643])
        head=1.-np.clip((x+.491)/.136,0.,1.)
        leg=np.clip((x-.193)/.14,0.,1.)
        end=np.clip((x-.671)/.271,0.,1.)
        dome=np.exp(-((y+.047)/.211)**2)
        pair=np.exp(-((abs(y)-(.103+.161*np.clip((x-.261)/.531,0.,1.)))/.166)**2)
        body=np.exp(-((y+.007)/.286)**2)
        hollow=.143*head*(1.-dome)+(.134+.058*np.exp(-((x-.1)/.2)**2))*(1.-body)*(1.-leg)*(1.-head)
        hollow+=leg*(1.-pair)*.081
        waist=body*.027*np.exp(-((x-.19)/.19)**2)
        z=top-hollow+waist
        z+=.019*np.sin(19.*u+16*v-2.+wave*.914)*np.cos(19.*v-11.*u)
        z+=.009*np.sin(29.*v-3.7*y+19*u)+.004*np.sin(48*u+33*v)
        z+=.017*pull*np.sin(y*14+13*u+q*7)*np.exp(-u*3.)
        z-=.434*abs(v)**10+.033*end
        z+=.015*np.exp(-((u-.012)/.017)**2)
        # A diagonally tensioned hem, first with knuckles under the
        # rolled edge, then with one palm flattening the remaining folds.
        loc=blob(hx,hy,.114,.193)
        front=hz+.067+.043*np.exp(-((f-74.)/5.)**2)
        front=(front-.667)*np.clip((81.-f)/6.,.0,1.)+.667
        z+=np.maximum(.0,front-z)*loc
        press=blob(sx-.019,sy-.047,.107,.081)
        z+=((sz+.051)-z)*press
        z+=.016*pull*blob(hx+.057,hy-.013,.096,.207)
        z+=.009*blob(sx-.026,sy-.026,.079,.066)*np.exp(-((f-58.)/7.)**2)
        # Close the fingertips onto the moving ridge and let the wool
        # relax back into shape behind him.
        z+=loc*value([(1,.0),(36,.0),(39,.005),(44,.029),(47,.023),(51,.011),
            (54,.0),(61,.003),(64,.014),(67,.011),(69,.009),(71,.0),(74,-.006),(76,.0)],f)
        z+=press*value([(1,.003),(36,.003),(44,-.001),(55,.004),
                          (63,.008),(69,.009),(75,.014),(90,.011)],f)
        return np.stack((x,y,z),axis=2)
    wool=W.tint("Whitney",(.176,.133,.101),(.433,.391,.324),.009,.87)
    indigo=W.tint("Navy stripe",(.026,.031,.039),(.117,.137,.157),.012,.897)
    sand=W.tint("Selvedge",(.319,.274,.223),(.71,.669,.574),.011,.87)
    cover=skin("First cover",patch(31),wool)
    cover.data.materials.append(indigo)
    cover.data.materials.append(sand)
    for p in cover.data.polygons:
        row,col=divmod(p.index,84)
        if row in (1,3,91,94,95,96,98,99):
            p.material_index=1
        if row in (0,102) or col in (0,83):
            p.material_index=2
    cover.shape_key_add(name="Tucked")
    frames=[32,34,37,39,42,45,48,51,53,55,58,61,63,66,68,71,73,75,77,79,81,84,88,94]
    for k,f in enumerate(frames):
        pose=cover.shape_key_add(name="Pull "+str(f))
        pose.data.foreach_set("co",np.asarray(patch(f).ravel(),np.float32))
        for t,w in [(frames[k-1] if k else 1,.0),(f,1.)]+([(frames[k+1],.0)] if k<len(frames)-1 else []):
            pose.value=w
            pose.keyframe_insert("value",frame=t)
    cover.modifiers.new("Winter weight","SOLIDIFY").thickness=.006
    return cover

def pair(n):
    # Civilian puttees unfastened above well worn service boots. The
    # keeper of a tarnished shoe buckle turns under its own weight.
    linen=W.tint("Puttee",(.059,.046,.031),(.284,.226,.163),.011,.749)
    tape=W.tint("Strap",(.023,.013,.007),(.136,.061,.031),.007,.394)
    brass=W.brass()
    dark=W.rivet()
    spots=[]
    for j,(x,y,r) in enumerate(((-.211,-.616,-13.),(.024,-.619,16.))):
        root=boot(x,y,r,1. if j else -1.)
        spots.append((x,y-.044,.001,.237,.547,r))
        for i in range(3):
            wrap=rings("Puttee",[(.068,.081,.173+i*.024),(.068,.081,.181+i*.024),
                 (.069,.083,.206+i*.024),(.064,.079,.209+i*.024)],linen,root,61,
                 lambda p,t,j:(p[0]+.003*cos(7*t),p[1]+.017,p[2]+.011*cos(t-.13*i)))
        rings("Strap",[(.074,.091,.204),(.074,.089,.224),(.071,.089,.231),
                  (.068,.087,.233)],tape,root,53,lambda p,t,i:(p[0],p[1]+.017,p[2]))
        for k in range(8):
            t=k*.167-.57
            prop(L.cyl("Punch",.0019,.005,(.074*sin(t),.017-.089*cos(t),.216),
               dark,12,(90.,.0,degrees(t))),root)
        frame=prop(pivot("Buckle",(-.016,-.075,.228)),root)
        def pin(name,x1,z1,x2,z2):
            prop(rod(name,(x1,.0,z1),(x2,.0,z2),.0027,brass),frame)
        for i,z in enumerate((.0,-.033)):
            pin("Crossbar",.0,z,.034,z)
            pin("Cheek",.034*i,.0,.034*i,-.033)
        pin("Tongue",.017,.0,.014,-.037)
        if not j:
            for f in range(1,26):
                angle=value([(1,-57.),(6,-52.),(9,-37.),(13,-4.),(19,-2.)],f)
                key(frame,f,angles=(angle-19.*damp(f,13,7.,3.),.0,.0))
    ground_contact(spots,.864)
    key_power(panel((-.671,-.941,.437),(-.124,-.716,.217),3.417,.267,
              (1.,.671,.389),True,.134),[(1,4.37),(13,3.79),(18,4.17),(23,3.74),(24,.0)])

def room(n):
    from period8_tumble import typeon
    rng=random.Random(208)
    stone=W.tint("Flint",(.079,.074,.061),(.357,.341,.301),.049,.914)
    lime=W.whitened()
    oak,dark=W.wood(),W.brown()
    steel=W.rivet()
    W.floor(208,oak,dark,steel)
    for side in (-1.,1.):
        box("Partition",(.14,6.,3.17),(2.36*side,.0,1.59),lime)
        for off in (-1.1,1.1):
            box("Tie",(.217,.194,3.2),(2.25*side,off,1.6),dark,edge=.021)
    box("Rear wall",(5.,.13,3.17),(.0,2.034,1.58),stone)
    for row in range(14):
        x=-2.91+rng.uniform(-.646,.0)
        while x<2.51:
            w=rng.uniform(.33,.73)
            if x<.059 or x+w>.92 or row>4:
                box("Brick",(w,.236,.213),(x+.5*w,1.871+rng.uniform(.0,.023),.109+.221*row),
                    rng.choice((stone,lime,lime)),edge=rng.uniform(.013,.031))
            x+=w+.007
    for x in (-2.1,-1.306,1.347,2.114):
        box("Beam",(.134,.177,3.13),(x,1.704,1.567),dark,edge=.017)
        for j in (.786,1.117,1.489,2.1):
            L.ball("Nail",.016,(x,1.613,j),steel,2)
    for i in range(4):
        box("Beam",(4.714,.087,.089),(.0,1.731,.169+.636*i),dark)
    for side in (-1.,1.):
        for i in range(5):
            box("Stones",(.237,.429,.199),(.58+side*.509,1.531,.1+.204*i),stone,edge=.019)
    black=W.tint("Blackened iron",(.006,.005,.004),(.034,.026,.019))
    box("Chimney",(.857,.037,1.),(.587,1.567,.51),black)
    box("Hearth",(1.381,.641,.056),(.573,1.379,.031),stone,edge=.017)
    box("Mantel",(1.48,.537,.114),(.566,1.519,1.069),oak,edge=.013)
    box("Shelf",(1.471,.589,.043),(.577,1.49,1.139),dark,edge=.007)
    metal=W.brass()
    for x in (.217,.938):
        rod("Fender",(x,1.147,.059),(x,1.147,.517),.023,steel)
        L.ball("Ball",.037,(x,1.147,.509),metal,3)
        rod("Rear support",(x,1.127,.191),(x,1.536,.237),.023,steel)
    for z in (.129,.224,.316,.387):
        rod("Bars",(.217,1.147,z),(.938,1.147,z),.014,steel)
    ember=L.mat("Coal",(.179,.013,.003),rough=.873,emit=(1.,.139,.009),emit_strength=3.17)
    spark=L.mat("Flare",(.819,.071,.003),rough=.731,emit=(1.,.379,.071),emit_strength=5.69)
    for i in range(53):
        p=(rng.uniform(.206,.937),rng.uniform(1.229,1.509),rng.uniform(.081,.321))
        ob=L.ball("Ash",rng.uniform(.041,.117),p,rng.choice((black,ember,black,black)),1)
        ob.rotation_euler=(rng.random(),rng.random(),rng.random())
    for i in range(11):
        p=V((rng.uniform(.249,.919),rng.uniform(1.246,1.437),.171))
        flame=rings("Tongue of flame",[(.047,.044,.0),(.069,.054,.117),
                (.031,.026,.18),(.017,.014,.297),(.001,.001,.413)],
                rng.choice((spark,ember)),None,10,lambda p,t,i:(p[0]+.044*sin(i),p[1],p[2]))
        for f in range(1,n+4,4):
            key(flame,f,p,(.0,rng.uniform(-21.,21.),.0),
                    (1.,1.,rng.uniform(.51,1.71) if f not in (165,169) else 1.889))
    flicker=panel((.526,1.073,.541),(-.431,.3,.813),47.,.561,
                   (1.,.461,.136),True,.309)
    key_power(flicker,[(j,71.+17.*sin(j*1.417)+12.*cos(j*.511)+47.*exp(-((j-165.)/4.)**2))
                        for j in range(1,n+4,3)])
    cross=pivot("Mantel cross",(.167,1.327,1.16))
    box("Stand",(.093,.071,.041),(.0,.0,.021),dark,cross)
    box("Shaft",(.037,.031,.34),(.0,.0,.19),metal,cross)
    box("Arm",(.211,.031,.037),(.0,.0,.247),metal,cross)
    taper((1.041,1.327,1.16),n,97,4.3)
    paper=W.tint("Almanack",(.237,.198,.159),(.81,.757,.564))
    page=pivot("Calendar",(-1.43,1.563,1.391))
    box("Pad",(.371,.029,.421),(.0,.0,.0),paper,page,edge=.009)
    typeon(page,"NOVEMBER",(.0,-.016,.129),.054,black,True)
    for i,s in enumerate(("                    1  2","  3   4   5   6   7   8   9",
                  "10 11 12 13 14 15 16","17 18 19 20 21 22 23","24 25 26 27 28 29 30")):
        typeon(page,s,(.0,-.016,.071-.049*i),.034,black)
    rod("Cord",(-1.563,1.619,1.591),(-1.43,1.717,1.761),.004,dark)
    rod("Cord",(-1.287,1.619,1.591),(-1.43,1.717,1.761),.004,dark)
    block=pivot("Locker",(-1.367,.137,.0))
    box("Deal",(.664,.587,.756),(.0,.0,.379),oak,block,edge=.013)
    box("Top",(.696,.607,.036),(.0,.0,.763),dark,block)
    for j in range(3):
        z=.457-.196*j
        box("Drawer",(.589,.046,.18),(.0,-.283,z+.067),oak,block,edge=.007)
        for side in (-1.,1.):
            prop(L.ball("Knob",.023,(side*.137,-.321,z+.071),metal,2),block)
    taper((-1.289,-.063,.781),n,103,6.1,164)
    ground_contact([(.0,.0,.002,2.51,1.47,.0),(-1.36,.097,.001,1.08,1.01,.0)],.761)
    dust(151,(.577,1.261,.41),(.17,.0,.54),15,906,1.6,19,15)

def camera(scene,a,c,n):
    # The other cot. At first knee-height, then at the level of
    # another man's eyes in the bed, watching what happens next.
    panel((-1.479,-.691,1.679),(-.317,.26,1.003),42.1,.871,(1.,.746,.449),True,.711)
    panel((.541,-.514,2.31),(-.419,.0,.779),49.,.57,(.629,.771,1.),True,1.26)
    panel((1.879,-1.41,1.36),(-.463,.371,1.117),18.,.893,(1.,.781,.541),False,.817)
    panel((-1.434,.931,1.61),(-.531,.311,1.19),14.7,.411,(.641,.779,1.),True,.919)
    key_power(panel((-.337,-.051,1.11),(-.416,.514,1.44),3.7,.26,
            (1.,.711,.447),False,.314),[(1,.0),(80,.0),(81,3.21),(99,4.77),(114,3.61),(134,4.1),(167,5.47),(180,4.36)])
    scene.view_settings.exposure=-.891
    def view(f):
        face=V(a["bp"]["Head"][f-1])+V((-.027,-.067,.047))
        hand=V(a["bp"]["RightHand"][f-1])
        other=V(c["bp"]["Head"][f-1])+V((-.037,-.014,.103))
        if f<24:
            loc=focus((-.611,-1.254,.067),(-.377,-1.141,.213),(f-1)/22.)
            tip=(-.207,-.69,.213)
            aim=focus((-.171,-.779,.114),(-.114,-.621,.211),
                      value([(1,.0),(9,.41),(21,.946),(23,1.)],f))
            return loc,aim,57.,.316,tip
        if f<81:
            loc=focus((-.386,-1.577,1.303),(-.873,-1.464,1.057),(f-24.)/57.)
            aim=focus((-.273,.0,1.031),(-.444,.116,1.043),(f-24.)/57.)
            sharp=focus(other,hand,value([(24,.0),(36,.114),(51,.69),(60,.917),(79,1.)],f))
            return loc,aim,44.,-.837,sharp
        if f<133:
            loc=focus((-.801,-.536,1.126),(-.371,-.426,1.373),(f-81.)/52.)
            central=focus(face,hand,value([(81,.431),(92,.341),(106,.197),(118,.163),(129,.347)],f))
            sharp=focus(face,hand,value([(81,.19),(99,.0),(110,.683),(118,.76),(131,.03)],f))
            return loc,central,52.,1.083,sharp
        loc=focus((.239,-1.21,1.214),(.003,-1.054,1.43),(f-133.)/47.)
        p=focus((-.514,.347,1.193),(-.412,.407,1.257),(f-133.)/47.)
        return loc,p,56.,-.613,face
    operate(scene,n,view,4.97,.416)

def direct(s,scene,actors,n):
    a,c=actors["patient"],actors["extra0"]
    dress_room(a,c,n)
    W.wipe()
    root=W.cot(.0,.0,Z,support="wood")
    W.cushion(root,n,.114)
    draw_up()
    room(n)
    pair(n)
    camera(scene,a,c,n)


ROLL={"ev_first_death":(prepare,direct)}

