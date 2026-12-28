"""One box of flagged mail and the animals living inside it. Late-night VHS."""
from modern8_bed import *
from modern8_animal import animate,rat


def prepare(tid,s):
    slate(s,"vhs","A scratch under a cable, then a woman unpacking a split mail carton. Something pushes through the cloth, springs against her hand and jumps toward the camera.",
        [(1,"deep pipes with a faint swinging buzz"),(4,"tiny steps near the wire"),
         (16,"ripped cardboard"),(29,"a claw slides against paper"),(41,"rustle and a held breath"),
         (49,"squeal up against the sleeve"),(54,"woman gasps and pulls away"),(62,"card flap folds down"),
         (67,"two heavy stumbling steps"),(79,"small landing thump and loose grains"),
         (88,"scrabbling past the microphone"),(97,"a second animal behind the boxes"),
         (113,"rushing breath"),(129,"shoe scrape against wall"),(143,"sleeve rubbed by fingertips"),
         (156,"squeaking shelf")])
    s.update(props={},light_scale=.448,ambient_scale=.136)
    s["scan8"].update(wear=1.1,pickup=1.17,strain=65,grab=88)
    s["set_opts"].update(bulb=(.033,.224),bulb_e=61.,fill=17.,tube_e=42.,stack=False)
    act(s,6,"fear",[(1,.121),(24,.137),(34,.201),(47,.278),(52,.742),(60,.986),
              (77,.543),(93,.411),(117,.847),(126,.726),(137,.61),(163,.829)],
        [(1,.119,-.631),(23,.266,-.722),(37,.581,-.741),(47,.468,-.673),(53,.213,-.84),
         (65,.451,-.343),(82,-.684,.099),(95,-.319,-.243),(122,.271,-.638),
         (138,.578,-.514),(158,-.217,-.111)],cut="ponytail01",outfit="zipper",dye=5,
         gripL=[(1,.19),(27,.233),(38,.199),(49,.169),(56,.447),(73,.812),(127,.72),(152,.511)],
         gripR=[(1,.386),(43,.261),(51,.176),(65,.378),(97,.189),(118,.351),(141,.483),(163,.531)],
         blink=[16,39,52,55,59,71,95,119,131,137,158])
    pose(s,"Head","x",[(1,1),(34,-3),(49,6),(58,-11),(72,-5),(112,-13),(137,-15),(153,-24),(165,-31)])
    pose(s,"Head","y",[(1,-7),(46,4),(58,9),(77,-14),(117,-6),(134,-14),(146,8),(159,23)])
    pose(s,"Spine","z",[(1,2),(53,-3),(66,-7),(131,-9),(157,-20)])
    mark(s,[(1,(.887,-.901,.209),(.148,-.081,.157)),
       (9,(.948,-.83,.301),(.302,.021,.131)),
       (17,(.998,-.744,.614),(.536,.269,.471)),
       (25,(1.094,-.581,.937),(.504,.573,1.033)),
       (35,(1.171,-.457,1.162),(.625,.499,.951)),
       (46,(1.23,-.309,1.198),(.698,.469,.914)),
       (53,(1.226,-.301,1.207),(.704,.501,.963)),
       (62,(1.194,-.408,1.171),(.63,.484,1.014)),
       (70,(1.109,-.621,1.183),(.568,.236,.793)),
       (76,(.984,-.772,1.05),(.426,.017,.421)),
       (82,(.864,-.91,.784),(.241,-.227,.093)),
       (89,(.653,-.989,.571),(.032,-.398,.104)),
       (97,(.41,-1.051,.527),(-.378,-.349,.122)),
       (106,(.381,-1.033,.721),(-.461,.119,.337)),
       (115,(.566,-.969,1.119),(.136,1.156,1.038)),
       (125,(.897,-.747,1.361),(.129,1.613,1.218)),
       (141,(1.164,-.429,1.442),(.246,1.788,1.302)),
       (156,(1.376,-.208,1.489),(.329,1.814,1.313)),
       (165,(1.453,-.055,1.476),(.323,1.871,1.301))],
         [(1,42),(16,31),(26,35),(38,47),(52,58),(66,39),(79,34),(93,37),(111,28),(126,48),(145,63),(165,75)],
         .0041,1.763,214)


def boxroom():
    hide("stack1","stack2","openbox","box_rags","cbox","gnawed","sack","tin")
    hide("rat0","rat1","rat2")
    # The old store has a new lumber cradle and two battered strapping
    # bands, with cards sagging between. The missing section is not planar.
    timber=M("8 Pine",(.189,.118,.061),rough=.789,tex="planks.png",tile=.43)
    dark=W.cloth("8 Varnish off",(.091,.046,.023),(.187,.109,.052),thread=.0035)
    stone=W.cloth("8 Honey",(.226,.142,.084),(.491,.312,.148),thread=.002)
    cut=W.cloth("8 Rough cut",(.39,.251,.15),(.573,.415,.2),thread=.0023)
    ink=M("8 Offset",(.077,.044,.028),rough=.728)
    trim=M("8 Flat bar",(.112,.108,.091),rough=.424,metal=.673)
    tag=M("8 Air envelope",(.721,.614,.439),rough=.733)
    red=M("8 Fragile",(.36,.051,.029),rough=.647)
    oil=M("8 Oil",(.028,.024,.02),rough=.441)
    backing=W.cloth("8 Felt",(.13,.175,.162),(.268,.31,.271),thread=.0034)
    cable=M("8 Cable",(.023,.019,.017),rough=.412)
    rng=Random(4527)
    for index in range(2):
        chest=empty("8 Crate",(.537+.017*index,.489,.294*index))
        chest.rotation_euler.z=.045-.12*index
        box("8 Staves",(.642,.416,.293),(0.,0.,.147),dark,.004,parent=chest)
        for i in range(6):
            box("8 Pine",(.102,.442,.282),(-.265+.106*i,0.,.145),timber,.004,parent=chest)
        for x in (-.216,.216):
            box("8 Strap",(.031,.453,.292),(x,0.,.149),trim,.002,parent=chest)
            for z in (.021,.268):
                sphere("8 Knocked nail",(x,-.228,z),.0042,trim,(1.,.384,1.),chest)
        for z in (.017,.267):
            box("8 Upper",(.652,.47,.032),(0.,0.,z),timber,.003,parent=chest)
        if index:
            box("8 Cargo label",(.267,.004,.106),(.011,-.224,.139),tag,.001,(0,6,0),chest)
            print_on("8 Parcel","R E T U R N S",(.014,-.2265,.135),.032,ink,(90,6,0),chest)
    # Corrugated board. The top edge shows the compressed corrugation
    # between two facing sheets, opening into a hand-cut aperture.
    box("8 Bottom",(.656,.377,.161),(.565,.498,.663),stone,.005)
    for x in (.237,.89):
        box("8 Carton",(.009,.388,.289),(x,.499,.733),stone,.002)
    box("8 Rear",(.652,.009,.243),(.564,.689,.71),stone,.002)
    def border(x):
        return .862-.074*exp(-((x-.644)/.087)**2)-.039*exp(-((x-.75)/.033)**2)+.004*cos(x*421)+.004*sin(573*x)
    def edge(u,v):
        x=.235+.656*u
        return x,.311-.008*sin(pi*u)*v*v+.002*sin(u*14),.589+(border(x)-.589)*v
    profile("Face",stone,edge,165,8,None,.006)
    wire("8 Raw edge",[V(edge(i/211.,1.))+V((0.,.003,.0)) for i in range(212)],.0024,cut,smooth=False)
    for i in range(37):
        x=rng.uniform(.521,.82)
        z=border(x)
        d=rng.uniform(.005,.022)
        wire("8 Fibres",[(x,.304,z-.014),(x,.302,z),(x+rng.uniform(-.013,.015),.30-d*.45,z+d)],
             rng.uniform(.00043,.0013),cut)
    flap=empty("8 Split lip",(.796,.308,.772))
    box("8 Split",(.167,.007,.081),(0.,-.001,.039),cut,.002,(0,-8,0),flap)
    key(flap,"rotation_euler",[(1,(.463,.048,.109)),(47,(.468,.046,.114)),(53,(.931,.011,.14)),
                              (63,(.514,.026,.113)),(66,(1.391,.05,.07)),(74,(.84,.05,.104)),(89,(1.013,.016,.06))])
    for x in (.281,.358):
        wire("8 Arrow",[(x,.303,.632),(x,.303,.726)],.0043,ink)
        wire("8 Arrow",[(x-.024,.303,.698),(x,.303,.731),(x+.021,.303,.698)],.0042,ink,smooth=False)
    box("8 Red strip",(.336,.005,.072),(.593,.303,.704),red,.002,(0,3,0))
    print_on("8 Mark","D A M A G E D",(.59,.299,.704),.041,tag,(90,3,0))
    def lining(u,v):
        x=.241+.641*u
        y=.319+.351*v
        z=.76+.011*sin(33*u+2*v)*cos(12*v)+.007*sin(23*v+13*u)+.014*sin(pi*u)
        return x,y,z
    profile("Folded felt",backing,lining,81,28,None,.005)
    for j in range(5):
        x=.348+.026*j
        box("8 Faded mail",(.178,.206,.011),(x,.521,.784+.013*j),tag,.005,(0,5,j*3-10))
    # Secondary rat crossing right to left on a dusty wire shelf.
    dye=[timber,dark,stone,cut,backing]
    for z in (.11,.68,1.226):
        x=.38
        for k in range(5):
            w=rng.uniform(.213,.38)
            h=rng.uniform(.146,.427)
            x+=w*.5
            box("8 Stock",(w,.31,h),(x,2.403,z+h*.5),rng.choice(dye),.009,(0,0,rng.uniform(-6,6)))
            if rng.random()>.289:
                box("8 Routing slip",(w*.7,.017,h*.23),(x,2.24,z+.476*h),tag,.004,(0,rng.uniform(-11,11),0))
            x+=w*.5+.041
    # One hanging power cable in soft focus and a flattened coil on the floor.
    wire("8 Power",[(-.663,2.461,2.216),(-.634,1.813,1.876),(-.611,1.362,1.28),
         (-.697,1.144,.178),(-.471,1.073,.014),(-.426,.287,.01),(-.909,-.046,.009),
         (-.632,-.436,.011),(-.494,-.286,.022),(-.76,-.116,.011),
         (-.963,.143,.011),(-1.217,.382,.009)],.009,cable)
    for i in range(3):
        x=-.811+.108*i
        rod("8 Tap",(x,2.48,.0),(x,2.48,2.091),.039,trim,19)
        for z in (.296,1.133,1.667,1.854):
            rod("8 Sleeve",(x,2.48,z-.047),(x,2.48,z),.05,oil)
    ring("8 Valve",(-.702,2.257,1.041),.112,.013,red,V((0.,1.,0.)))
    rod("8 Shaft",(-.702,2.257,1.041),(-.702,2.459,1.041),.018,trim)
    for k in range(4):
        a=k*pi*.5+.76
        rod("8 Spoke",(-.702,2.257,1.041),(-.702+.107*cos(a),2.257,1.041+.107*sin(a)),.006,red)


    # Individual grains skid when struck. A second scatter is airborne.
    wheat=M("8 Feed",(.671,.412,.137),rough=.584)
    for i in range(83):
        x,y=rng.uniform(-.468,.473),rng.uniform(-.328,.11)
        pos=V((x,y,.0025))
        grain=sphere("8 Kernel",pos,.0049,wheat,(.764,1.51,.561))
        grain.rotation_euler.z=rng.uniform(-pi,pi)
        near=(pos-V((.179,-.112,0.))).length
        if near<.219:
            speed=(.223-near)*4.53
            vx,vy,vz=rng.uniform(-1.,.431)*speed,rng.uniform(-1.,.134)*speed,rng.uniform(.161,1.)*speed
            for f in range(79,94):
                t=(f-79)/30.
                p=pos+V((vx*t*(1.-t),vy*t*(1.-t),max(0.,vz*t-4.9*t*t)))
                animate(grain,f,p,(.673*t,6.1*t,vx+5.*vy*t))
    for i in range(22):
        x,y=rng.uniform(.55,.71),rng.uniform(.34,.424)
        pos=V((x,y,.79))
        grain=sphere("8 Scrap",pos,.0057,cut,(.993,1.53,.461))
        vx,vy,vz=rng.uniform(-.653,.41),rng.uniform(-1.48,-.718),rng.uniform(1.17,1.563)
        start=rng.randrange(60,67)
        for f in range(start,start+23):
            t=(f-start)/30.
            p=pos+V((vx*t,vy*t,max(-.787,vz*t-4.9*t*t)))
            animate(grain,f,p,(10.13*t,9.*vx*t,vx+5.*vy*t))


def direct(tid,s,scene,actors,n):
    boxroom()
    # One scurries along the wire in the opening and comes round again
    # in the opposite direction, under the animal falling from the box.
    rat([(1,-.114,-.078,.0,.419,.0,.178,.19),(9,.261,.011,.0,.243,.0,.102,-.217),
         (18,.634,.063,.0,.121,.0,.146,.271),(36,1.649,.082,.0,.014,.0,.027,.117),
         (62,1.762,.05,.0,-2.143,.0,.073,-.089),(74,.981,-.133,.0,-2.92,.0,.096,.222),
         (85,.544,-.173,.0,-3.094,.0,.089,-.268),(94,.192,-.153,.0,-3.1,.0,.01,-.076),
         (103,-.315,-.059,.0,-3.23,.0,.062,.262),(128,-1.025,.248,.0,-3.677,.0,.17,.021)],n,228,.926,True)
    rat([(110,2.04,2.181,1.23,pi,0.,0.,.087),(128,1.893,2.164,1.23,pi,0.,.16,-.168),
         (141,1.241,2.163,1.23,pi,0.,.087,-.279),(153,.708,2.123,1.23,pi,0.,.078,.113),
         (165,.51,2.14,1.23,3.838,-.032,.219,.498)],n,133,.911)
    bounce((1.303,.761,1.323),(.639,.534,.847),(.971,.631,.322),17.,.276,True)
    bounce((-.692,-.143,.947),(.563,.471,.65),(.439,.561,.817),22.,.448)
    bounce((-.674,.893,1.794),(.213,1.621,1.29),(.521,.753,.937),32.,.59,True)
    bounce((-.471,2.026,.781),(.391,1.644,1.251),(1.,.463,.226),12.,.314,True)
    beam=bounce((.274,-.381,.342),(.181,-.068,.031),(1.,.711,.464),2.,.213,True)
    focus(scene,[(1,1.214),(11,1.077),(24,1.407),(35,1.18),(46,1.023),(52,1.017),
        (63,1.16),(72,1.28),(79,1.437),(84,1.153),(93,.839),(102,.941),
        (115,1.622),(127,2.887),(150,2.864),(164,2.84)],4.8)
    exposure(scene,[(1,-.228),(27,-.397),(52,-.653),(83,-.197),(99,-.336),(118,-.244),(147,-.061)])


def postcast(tid,s,scene,actors,n):
    from modern8_contact import plant
    a=actors["patient"]
    collar_fit(a,.104)
    plant(a,"Right",[(1,(.236,.628,.901),.92),(19,(.236,.629,.899),1.),
          (37,(.244,.631,.901),1.),(50,(.247,.659,.895),1.),
          (54,(.253,.699,.923),.518),(59,(.261,.731,.972),0.)],
          [(1,(.239,.896,1.034)),(54,(.26,.929,1.049))])
    # Jump interval measured in real time and clamped to the ground.
    # During contact the bare nose is registered to the moving left hand.
    base=[(1,(.578,.404,.79,.86,-.018,.018,.267)),
        (21,(.602,.399,.782,.921,.0,.093,.149)),(34,(.609,.415,.779,.722,-.082,.165,-.411)),
        (41,(.619,.413,.781,.839,-.162,.19,.094)),(45,(.63,.419,.783,.816,-.229,.177,.062)),
        (48,(.647,.437,.819,.871,-.52,.364,-.044)),(53,(.648,.442,.804,.906,-.533,.285,-.081)),
        (57,(.632,.433,.787,.569,-.113,.087,-.49)),(60,(.617,.409,.784,-1.258,-.11,.168,-.567)),
        (64,(.611,.368,.831,-2.246,-.109,.053,.151))]
    path=[]
    size=1.169
    for f,m in enumerate(glove_space(a,"Left"),1):
        if f>64:break
        x,y,z,yaw,pitch,lift,sniff=H.keyed(base,f)
        p=V((x,y,z))
        grip=H.keyed([(1,0.),(44,0.),(49,1.),(53,1.),(57,0.)],f)
        if grip:
            q=Quaternion(U,yaw)@Quaternion(V((0.,1.,0.)),pitch)
            head=Quaternion(U,sniff)@Quaternion(V((0.,1.,0.)),-lift)
            tip=V((.057,0.,.054))+head@V((.085,0.,.006))
            finger=m@V((.121,.021,.012))
            finger.z-=.007
            p=p.lerp(finger-size*(q@tip),grip)
        path.append((f,*p,yaw,pitch,lift,sniff))
    for f in range(65,80):
        t=(f-64)/30.
        z=.831+.788*t-4.9*t*t
        pitch=-.109+.093*sin(pi*t*2.)+.231*sin(pi*t*2.)**2
        path.append((f,.611-.87*t,.368-.956*t,z,-2.246+.106*sin(pi*t*2.),pitch,.064,-.103))
    path.extend([(81,.105,-.166,.0,-2.461,.012,-.052,.039),
           (86,-.082,-.313,.0,-2.633,.0,.076,-.121),(93,-.358,-.387,.0,-3.027,.0,.138,.066),
           (104,-.802,-.531,.0,-2.937,.0,.041,-.139),(125,-1.978,-.943,.0,-2.92,.0,.098,.161)])
    rat(path,n,36,size,False,True)

