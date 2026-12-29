"""Night television. The same carpet, three very different heights of eye."""
from modern8_house import *


def prepare(tid,s):
    s.update(light_scale=.49,ambient_scale=.063,fx={})
    s["set_opts"].update(fill=9.,lamp_e=0.,lamp_flicker=0.,tv_off=True)
    if tid=="sy_anaemia":
        slate(s,"vhs","Beside the television a cup drops out of one hand. The visitor reaches the couch in time to see the handle catch on the breakfast tray.",
            [(1,"TV murmurs behind operator"),(17,"tray creak"),(39,"dry breath"),(54,"hand relaxes"),
             (62,"single clink on wood"),(68,"handle rattles"),(89,"television volume rises"),
             (108,"coat brushes camera"),(143,"a knuckle taps"),(163,"ragged breath")])
        s["scan8"].update(strain=66,pickup=.842,wear=1.042)
        act(s,4,"weak",[(1,.09),(38,.39),(51,.46),(63,.72),(87,.34),(119,.17),(153,.61),(169,.43),(179,.25)],
            [(1,.06,-.84),(26,-.81,-.21),(42,-.86,-.09),(58,-.68,-.33),(83,.32,-.74),
             (106,.22,-.41),(131,.54,-.57),(144,.44,-.67),(166,.39,-.81),(178,.16,-.89)],
             outfit="pullover",dye=0,cut="ponytail01",blink=[19,28,37,47,51,55,61,64,68,85,114,131,152,159,169],
             gripR=[(1,.678),(24,.723),(46,.652),(54,.371),(58,.13),(69,.069),(95,.17),(122,.28),(141,.13),(159,.24)],
             gripL=[(1,.214),(33,.33),(55,.23),(68,.54),(98,.37),(131,.194),(152,.37),(170,.26)])
        pose(s,"Head","x",[(1,-16),(23,-26),(39,-14),(51,-8),(64,2),(75,-4),(83,-21),(117,-24),(147,-16),(174,-6)])
        pose(s,"Head","z",[(1,-16),(31,-31),(48,-21),(79,-8),(111,7),(137,12),(149,9),(170,13)])
        s["pos"][2]=.03
        s["reach"]=[dict(bone="RightForeArm",keys=[
            [1,[-.542,1.362,.748],1.],[19,[-.547,1.367,.757],1.],[39,[-.543,1.362,.744],1.],
            [53,[-.55,1.348,.729],1.],[57,[-.561,1.346,.716],1.],
            [64,[-.618,1.401,.682],1.],[95,[-.596,1.383,.662],1.],[124,[-.588,1.363,.662],1.],
            [148,[-.584,1.351,.661],1.],[167,[-.611,1.393,.659],1.]]),
            dict(bone="LeftForeArm",keys=[
            [1,[-.193,1.396,.656],1.],[28,[-.191,1.4,.656],1.],[56,[-.194,1.385,.666],1.],
            [75,[-.189,1.397,.651],1.],[113,[-.21,1.417,.656],1.],
            [142,[-.196,1.42,.666],1.],[176,[-.192,1.404,.659],1.]])]
        for i,reach in enumerate(s["reach"]):
            for f,p,w in reach["keys"]:
                if i:p[2]+=.045
                elif f>63:p[2]+=.016
        mark(s,[(1,(.123,-.437,1.164),(-.679,1.552,.846)),(27,(.149,-.297,1.116),(-.521,1.538,.942)),
              (44,(.162,-.176,1.013),(-.444,1.497,.921)),(62,(.128,.004,.983),(-.46,1.461,.757)),
              (77,(.14,.147,1.192),(-.406,1.294,.61)),(99,(.197,.232,1.359),(-.398,1.476,.869)),
              (122,(.175,.359,1.251),(-.404,1.565,.941)),(146,(.142,.451,1.216),(-.359,1.532,1.024)),
              (178,(.109,.514,1.171),(-.416,1.547,1.031))],
              [(1,34),(34,39),(55,43),(69,47),(86,48),(119,47),(139,53),(164,57),(179,53)],.0034,.636,311)
    elif tid=="sy_hypersens":
        slate(s,"vhs","A spill of light from the table lamp follows her as she tries to shut it out. A single slow surge makes the lamp fail.",
              [(1,"old filament whine"),(21,"hand catches on hair"),(47,"sleeves rub"),(58,"lamp hum opens up"),
               (77,"strained cry"),(91,"relay ticks"),(103,"bulb blackens"),(117,"one breath"),
               (141,"quiet floor creak"),(167,"gasp")])
        s["scan8"].update(strain=97,pickup=.916,wear=1.116)
        act(s,4,"pain",[(1,.27),(23,.48),(45,.57),(57,.68),(73,.94),(89,.78),(98,.86),(114,.39),(127,.48),(151,.69),(168,.83),(180,.57)],
             [(1,.77,.28),(22,.56,.39),(42,.24,.06),(69,-.71,-.87),(92,-.23,-.72),(109,.75,.13),
              (121,.87,-.24),(156,.37,-.51),(175,-.61,-.22)],cut="bob02",outfit="zipper",dye=0,footfall="body",
             blink=[9,23,36,47,55,64,73,76,79,84,90,97,102,108,128,144,161,164,171],
             gripR=[(1,.16),(29,.23),(47,.17),(74,.39),(93,.32),(112,.09),(157,.19),(171,.35)],
             gripL=[(1,.08),(32,.14),(66,.34),(105,.26),(124,.17),(155,.13),(171,.31)])
        # Lower the wrists for the opening and first expression of relief.
        # The forceful second movement interrupts it before she looks up.
        # Use two takes of the gesture so that the wrists descend with the
        # sigh instead of resetting to the first pose on frame 118.
        s["clips"]=[dict(clip="Head_Hold_in_Pain",speed=.756,blend=k,**{"from":0,"to":88}) for k in (0,17)]
        s["reach"]=[]
        for side,dx in (("Left",.222),("Right",-.211)):
            off=6 if dx<0 else 0
            s["reach"].append(dict(bone=side+"ForeArm",keys=[
                [1,[.64+dx,.238,1.079],1.],[8+off,[.65+dx,.28,1.162],1.],
                [23+off,[.65+dx,.403,1.308],.78],[34+off,[.65+dx,.385,1.379],0.],
                [119,[.66+dx,.294,1.194],0.],[137,[.66+dx,.347,1.251],.47],
                [153+off,[.65+dx,.304,1.131],.83],[167+off,[.61+dx,.389,1.329],.44],
                [179,[.61+dx,.289,1.199],.16]]))
        pose(s,"Head","z",[(1,6),(41,13),(78,-7),(92,-16),(113,6),(141,-9),(154,-19),(179,7)])
        mark(s,[(1,(1.936,-.286,1.509),(.717,.608,1.273)),(23,(1.796,-.389,1.433),(.692,.582,1.344)),
               (51,(1.592,-.518,1.449),(.651,.528,1.346)),(79,(1.32,-.697,1.476),(.496,.427,1.268)),
               (96,(1.068,-.749,1.443),(.583,.388,1.312)),(116,(.797,-.839,1.397),(.621,.518,1.336)),
               (141,(.554,-.953,1.294),(.659,.498,1.246)),(157,(.46,-.919,1.317),(.646,.562,1.207)),
               (178,(.502,-.844,1.356),(.531,.52,1.192))],[(1,38),(24,41),(51,47),(74,43),(94,36),
               (111,29),(131,36),(162,41),(178,45)],.0046,1.173,801)
    else:
        slate(s,"vhs","The recorder has been left on a low stand. She drags herself toward the receiver and catches the envelope under it.",
              [(1,"television fizz"),(24,"click from phone earpiece"),(49,"carpet rub"),(74,"stifled call for help"),
               (99,"bracelet slides against sleeve"),(125,"paper gives under fingers"),(141,"wrist goes limp"),
               (158,"another quiet call"),(174,"television alone")])
        s["scan8"].update(strain=129,pickup=.761,wear=.914)
        act(s,4,"fear",[(1,.29),(21,.34),(46,.43),(64,.47),(89,.66),(108,.91),(127,.83),(149,.45),(167,.24),(178,.2)],
             [(1,.55,-.48),(31,.72,-.31),(57,.43,.11),(81,.79,-.11),(106,.84,-.26),(129,.77,-.54),
              (149,.34,-.47),(164,.09,-.79),(179,.07,-.68)],cut="ponytail01",outfit="pullover",dye=3,footfall="body",
             blink=[17,46,63,84,102,106,128,142,155,166,176],
             gripR=[(1,.151),(31,.19),(83,.251),(107,.451),(143,.21),(171,.3)],
             gripL=[(1,.49),(29,.51),(64,.46),(82,.26),(107,.081),(122,.064),(138,.17),(147,.41),(174,.23)])
        s["acting"].pop("footfall")
        pose(s,"Head","x",[(1,-42),(22,-62),(59,-64),(87,-68),(112,-71),(127,-67),(148,-55),(160,-42),(174,-31)])
        pose(s,"Head","z",[(1,31),(34,41),(61,28),(99,31),(121,29),(137,37),(158,43),(177,42)])
        pose(s,"Spine01","x",[(1,5),(44,3),(88,2),(125,4),(159,6),(178,6)])
        s["reach"]=[dict(bone="LeftForeArm",keys=[[1,[1.16,-.47,.09],.0],[83,[1.15,-.51,.147],.03],
            [103,[1.163,-.55,.201],.67],[115,[1.141,-.638,.153],1.],
            [127,[1.141,-.647,.087],1.],[136,[1.153,-.639,.087],1.],[146,[1.161,-.614,.089],1.],
            [154,[1.158,-.577,.088],1.],[166,[1.154,-.556,.081],1.],[180,[1.16,-.547,.083],1.]]),
            dict(bone="RightForeArm",keys=[[1,[.883,-.756,.051],.77],[62,[.879,-.75,.053],.81],
               [121,[.898,-.768,.057],.81],[148,[.885,-.755,.056],.74],[180,[.886,-.751,.063],.74]])]
        mark(s,[(1,(1.528,-1.644,.339),(1.019,-.453,.151)),
              (87,(1.532,-1.647,.341),(1.013,-.449,.153)),
              (130,(1.532,-1.647,.341),(1.012,-.449,.152)),(180,(1.53,-1.648,.338),(1.011,-.445,.151))],
              39,.00017,-1.86,904)


def suite(seated=False):
    # Three plumped cushions under a Single welt. The entire centre
    # spring is compressed under the sitter. Its corners retain their shape.
    hide("sofa_cushion","sofa_backc","dm_cushion","leaf","painting")
    # The houseplant on the sill. All the leaves now grow from the stem.
    stalk=M("8 Stem",(.067,.128,.051))
    rng=Random(463)
    wire("8 Stem",[(2.-.024*sin(k),1.943+.032*cos(k),.26+k*.155) for k in range(8)],.009,stalk)
    for j in range(16):
        dy=1.888+.09*cos(j*.658)
        angle=.471+2.38*j
        start=V((2.-.024*sin(j*.45),1.943+.032*cos(j*.45),.279+j*.069))
        length=rng.uniform(.17,.356)
        branch=V((length*cos(angle),.113*sin(angle),.157))
        wire("8 Stem",[start,start+branch*.34,start+branch*.51],.0041,stalk)
        def leaf(u,v):
            spread=.098*(2.*v-1.)*sin(pi*u)
            return start+branch*(.46+u*.82)+V((spread*sin(angle),-spread*cos(angle),.075*sin(pi*u)-.142*u*u-.067*abs(spread)))
        profile("Leaf",M("8 Leaves "+str(j%3),(.021,.091+j%3*.034,.046),rough=.421),leaf,15,8,None,.001)
    # Woven coastal print. Hills, alternating paint strokes and the
    # pale circle of the moon recall the original picture's palette.
    base=M("8 Sky",(.198,.264,.318))
    box("8 Print",(.9,.003,.6),(-.4,2.191,1.55),base,0.)
    sphere("8 Moon",(-.157,2.184,1.699),.064,M("8 Pearl",(.81,.693,.392)),(1,.032,1.))
    for k,rgb in enumerate([(.089,.174,.178),(.068,.119,.111),(.141,.178,.174),(.022,.062,.068)]):
        def cut(u,v):
            a=-.853+.906*u
            height=.442-k*.117+.061*sin(4.1*u+.317*k)+.038*cos(13.*u-3.43*k)+.014*sin(36.*u+k)+.007*cos(107*u)
            if k==2:height=.144+.0031*sin(32*u)
            if k==3:height=.041+.093*abs(u-.6)+.016*cos(14.*u)+.0041*sin(98*u)
            return (a,2.182-.002*k,1.248+height*v)
        profile("Hills",M("8 Hills "+str(k),rgb),cut,176,2,None)
    silk=M("8 Water",(.426,.439,.358))
    for k in range(30):
        box("8 Strokes",(rng.uniform(.006,.052),.001,rng.uniform(.0008,.0034)),
            (rng.uniform(-.664,-.126),2.178-.00007*k,rng.uniform(1.338,1.389)),silk,0.)
    jac=W.cloth("8 Jacquard",(.127,.059,.031),(.328,.178,.079),thread=.0087)
    stitch=W.cloth("8 Fringe",(.369,.194,.072),(.532,.331,.126))
    for ob in list(bpy.context.scene.objects):
        if ob.name.startswith(("sofa_base","sofa_arm","sofa_backrest","arm_base","arm_cush","arm_l","arm_r","arm_back")):
            bevel=ob.modifiers.new("Upholstered","BEVEL")
            bevel.width=.036
            bevel.segments=4
            bevel.harden_normals=True
            ob.data.materials[0]=jac
    for j in (-1,0,1):
        x=-.4+.624*j
        seat=empty("8 Cushion",(x,1.633,.417))
        back=empty("8 Back",(x,2.039,.668))
        back.rotation_euler.x=1.437
        for s in [seat,back]:
            dx,dy=(.308,.311 if s==seat else .243)
            box("8 Pad",(dx*2,dy*2,.156),(0,0,-.033),jac,.042,parent=s)
            def surface(u,v):
                a,b=2*u-1,2*v-1
                r=sqrt(a*a+b*b)
                puff=(1.-a**6)*(1.-b**6)
                load=exp(-((a/.584)**2+((b+.263)/.67)**2)) if j==0 and seated and s==seat else 0.
                crease=.003*cos(24*a+4.*b)*abs(b)**5+.004*cos(30*b+4*a)*a**6
                crease+=.0042*cos(atan2(b,a)*19+11*r)*load
                return (a*dx*(1.-.064*b**8),b*dy*(1.-.068*a**8),.033+.064*puff-.065*load+crease)
            cover=profile("Sunken seat",jac,surface,58,58,s,.014)
            cover.data.materials.append(stitch)
            for p in cover.data.polygons:
                i=p.index%58
                if i in (3,5,52,54):p.material_index=1
            for k in (0,1):
                piping("8 Welt",stitch,surface,[(k,h/58.) for h in range(59)],.0036,s)
                piping("8 Welt",stitch,surface,[(h/58.,k) for h in range(59)],.0036,s)
    trim=M("8 Picture rail",(.137,.064,.019),metal=.273)
    for j in (-1,1):
        box("8 Frame",(.03,.042,.634),(-.4+.465*j,2.169,1.55),trim,.004)
        box("8 Frame",(.958,.042,.03),(-.4,2.169,1.55+.315*j),trim,.004)


def lampstand(at,sequence,tall):
    x,y,z=at
    metal=M("8 Brass",(.239,.134,.048),metal=.71,rough=.19)
    shade=M("8 Shade",(.638,.319,.113),emit=(1.,.583,.259),emit_strength=1,rough=.811)
    glow(shade,[(f,w*.068) for f,w in sequence])
    def sheer(u,v):
        a=tau*u
        radius=(.186-.088*v)+.0051*cos(32*a)
        return (x+radius*cos(a),y+radius*sin(a),z+.241*(v-.5))
    profile("Pleated shade",shade,sheer,162,5,None,.002)
    for r,h in ((.186,-.119),(.099,.119)):
        ring("8 Seam",(x,y,z+h),r,.0051,metal,facets=48)
    sphere("8 Cap",(x,y,z+.146),.018,metal)
    rod("8 Stem",(x,y,.005 if tall else .47),(x,y,z+.143),.0134,metal)
    if tall:
        cylinder("8 Base",.146,.026,(x,y,.014),metal,44)
    else:
        ceramic=M("8 Mottle",(.038,.096,.073),rough=.218)
        sphere("8 Vase",(x,y,z-.31),.11,ceramic,(1.,1.,1.372))
    for j in range(17):
        sphere("Pull",(x+.062,y-.043,z-.067-.0081*j),.0043,metal)
    sphere("Knob",(x+.062,y-.043,z-.215),.0121,metal)
    keylight=lamp("8 Lamp","POINT",(x,y,z-.059),(1.,.539,.217),1.,.087,shadow=False)
    intensity(keylight,sequence)


def direct(tid,s,scene,actors,n):
    hide("flamp","dm_tlamp","dm_net")
    suite(tid=="sy_anaemia")
    if tid=="sy_anaemia":
        exposure(scene,[(1,-.697),(52,-.624),(85,-.381),(121,-.498),(176,-.374)])
        lampstand((-1.817,1.86,.949),[(1,61.),(76,59.),(144,61.)],False)
        bounce((-1.128,.831,1.193),(-.39,1.583,.941),(1.,.529,.264),[(1,13.),(52,16.),(96,13.),(173,10.)],.569)
        bounce((.54,1.937,1.319),(-.394,1.582,.841),(.39,.621,1.),18.,.472,True)
        bounce((.13,.691,1.062),(-.393,1.481,.794),(.483,.778,1.),[(1,1.),(46,1.),(78,3.),(121,2.),(178,2.8)],.42)
        focus(scene,[(1,2.123),(44,1.743),(64,1.454),(86,1.291),(104,1.343),(136,1.225),(178,1.129)],3.54)
        tray()
    elif tid=="sy_hypersens":
        hours=[(1,21.),(38,42.),(58,58.),(79,127.),(88,169.),(94,99.),(108,1.2),(119,.231),(178,.321)]
        lampstand((.994,1.568,1.581),hours,True)
        bounce((.97,.03,1.537),(.585,.61,1.351),(1.,.577,.326),[(f,.166*w) for f,w in hours],.581)
        bounce((-.64,-.091,1.266),(.585,.61,1.351),(.391,.641,1.),[(1,12.),(81,10.),(117,24.),(171,33.)],.468)
        bounce((1.922,-.634,1.866),(.685,.511,1.31),(.394,.579,1.),15.,.673,True)
        exposure(scene,[(1,-.339),(58,-.251),(86,.46),(102,-.166),(118,-.328),(143,-.126),(180,.075)])
        focus(scene,[(1,1.6),(31,1.428),(73,1.458),(95,1.451),(119,1.492),(146,1.547),(179,1.33)],3.73)
    else:
        lampstand((-1.817,1.86,.949),[(1,24.),(77,19.),(131,13.),(179,8.)],False)
        bounce((1.592,.479,.834),(.916,-.411,.184),(1.,.533,.281),[(1,29.),(68,23.),(117,16.),(145,6.),(178,4.)],.342,True)
        tv=bounce((.081,-1.321,.425),(.946,-.516,.136),(.443,.702,1.),[(1,17.),(23,13.),(34,17.),
                  (63,14.),(96,19.),(108,24.),(132,17.),(165,9.),(179,12.)],.641)
        tv.data.size_y=.158
        tv.data.use_shadow=True
        bounce((1.713,-.872,.172),(.959,-.47,.189),(.316,.478,.681),4.6,.211)
        focus(scene,[(1,1.274),(64,1.274),(101,1.14),(136,.96),(168,1.193)],4.56)
        receiver()


def tray():
    # A checked rug doubles over both knees under the feet of the tray.
    # The facing edge rolls toward the rug on the floor, avoiding a torn
    # silhouette in the seated pose of the underlying nightdress.
    wool=W.cloth("8 Wool",(.087,.049,.036),(.174,.107,.076),thread=.0047)
    pale=W.cloth("8 Check",(.193,.128,.074),(.238,.166,.102),thread=.0031)
    dark=W.cloth("8 Check shadow",(.031,.023,.017),thread=.0031)
    def rug(u,v):
        q=u*2.-1.
        drape=max(0.,(v-.404)/.596)
        a=pi*.5*min(1.,v/.43)
        edge=abs(q)**6
        t=sin(q*19+.34*cos(26.*v))+.32*sin(q*32.-4*v)
        h=.545-.302*drape-.041*edge-.016*cos(7.5*q)+.0063*t
        return (-.401+q*(.288-.039*drape),1.518-.361*sin(a)+.034*drape+.027*drape*t+
                .021*edge,min(.562+.031*max(0.,1.-10.*v),h+.036*(1.-v)**3-.033*drape*sin(6.*q)))
    shawl=profile("Lap rug",wool,rug,104,88,None,.003)
    shawl.data.materials.append(dark)
    shawl.data.materials.append(pale)
    for p in shawl.data.polygons:
        a,b=p.index%104,p.index//104
        if a%18==4 or b in (14,25,36,48,60,72,81,84):p.material_index=2
        if a%18 in (6,7) or b%12 in (3,4):p.material_index=1
    for i in range(80):
        p=V(rug((i+.5)/80,1.))
        wire("8 Tassel",[p,p+V((.001,.002,-.009)),p+V((.004*cos(i),.001,-.016-.004*sin(i)))],.0018,pale)
    wood=M("8 Maple",tex="wood_light.png",rough=.318,tile=.424)
    # The lightweight folding tray straddles the knees. A loose teaspoon
    # taps against the raised edge when she lets go.
    box("8 Tea tray",(.538,.238,.012),(-.401,1.236,.574),wood,.005)
    for j in (-1,1):
        x=-.401+j*.262
        box("8 Rim",(.014,.237,.037),(x,1.236,.588),wood,.0045)
        box("8 Rim",(.543,.013,.037),(-.401,1.236+.117*j,.588),wood,.0045)
        for y in (1.31,1.44):
            rod("8 Bridge",(x,y,.465),(x,y-.106,.578),.0075,steel())
        rod("8 Crossbar",(x,1.302,.465),(x,1.447,.465),.008,steel())


def receiver():
    hide("dm_handset","dm_phone_coil")
    card=M("8 Envelope",(.663,.502,.331),rough=.91)
    ink=M("8 Postmark",(.184,.029,.022),rough=.924)
    letters=empty("8 Mail",(1.226,-.834,.002))
    letters.rotation_euler.z=-.416
    box("8 Letter",(.231,.128,.002),(0,0,0),card,.0009,parent=letters)
    print_on("8 Post","FIRST    CLASS",(.054,.031,.0012),.012,ink,(0,0,0),letters)
    for k in range(11):
        box("8 Barcode",(.0012,.014,.0003),(-.078+.0026*k,-.031,.0012),ink,0,parent=letters)
    key(letters,"location",[(1,(1.226,-.833,.002)),(125,(1.226,-.833,.002)),(130,(1.218,-.807,.002)),
                            (141,(1.186,-.777,.002)),(156,(1.188,-.768,.002))])
    red=M("8 Oxblood bakelite",(.223,.024,.016),rough=.207,spec=.551)
    phone=empty("8 Receiver",(1.286,-.931,.035))
    phone.rotation_euler.z=-.489
    wire("8 Bridge",[(-.098,0,.001),(-.064,.009,.014),(.069,.014,.014),(.104,0,.001)],.017,red,phone)
    for j in (-1,1):
        x=j*.107
        cylinder("8 Speaker",.032,.055,(x,0,0),red,25).parent=phone
        ring("8 Lip",(x,0,-.027),.031,.0025,rubber(),parent=phone)
        ring("8 Lip",(x,0,.024),.031,.0017,red,parent=phone)
    wire("8 Cord",[(.107+.004*j,.007*cos(1.9*j),.009*sin(1.9*j)-.023) for j in range(160)],.0031,red,phone,False)
    key(phone,"rotation_euler",[(1,(0.,0.,-.489)),(129,(0.,0.,-.489)),(136,(.018,-.013,-.468)),(158,(0.,0.,-.46))])
    letters.delta_location=(-.067,.072,0)
    phone.delta_location=(-.049,.042,0)


def reached(a):
    hand=glove_space(a,"Left")
    aim=empty("8 Hand on letter")
    aim.rotation_mode="QUATERNION"
    ctrl=a["arm"].pose.bones["LeftHand"].constraints.new("COPY_ROTATION")
    ctrl.target=aim
    ctrl.owner_space="WORLD"
    ctrl.target_space="WORLD"
    key(ctrl,"influence",[(1,.0),(72,0.),(99,.76),(115,1.),(179,1.)])
    last=None
    for f,m in enumerate(hand,1):
        t=H.keyed([(1,-.14),(102,-.01),(124,.29),(129,.318),(146,.266),(162,.179)],f)
        twist=H.keyed([(1,-.12),(76,-.1),(101,.13),(127,.04),(146,.131),(162,.219)],f)
        ref=Quaternion(U,twist)@Quaternion((1,0,0),t)@Matrix(((0,-1.,0),(-1.,0.,0.),(0.,0.,-1.))).to_quaternion()
        q=ref@m.to_quaternion().inverted()@a["mats"]["LeftHand"][f-1].to_quaternion()
        if last and last.dot(q)<0:q.negate()
        last=aim.rotation_quaternion=q
        aim.keyframe_insert("rotation_quaternion",frame=f)


def postcast(tid,s,scene,actors,n):
    if tid=="sy_paralysis":
        collar_fit(actors["patient"],.1046)
        reached(actors["patient"])
    if tid=="sy_hypersens":
        a=actors["patient"]
        for ob in scene.objects:
            if ob.parent!=a["arm"] or not ob.name.startswith(("Dressing jacket","Storm flap","Brass zip","Welt","Understitch")):continue
            for v in ob.data.vertices:
                h=v.co.z*a["scale"]
                if h<.972:v.co.z-=(.972-h)*.524/a["scale"]
    if tid!="sy_anaemia":return
    # The handle remains upright through the tremor. Baked at the wrist,
    # with the fingers opening just before the unsupported cup pitches.
    a=actors["patient"]
    china=M("8 Poppy",(.46,.084,.041),rough=.214)
    gold=M("8 Glaze",(.592,.337,.12),metal=.628,rough=.206)
    cup=empty("8 Held cup")
    rail("8 Teacup",[(0,0,z,r,r) for z,r in [(-.04,.0004),(-.04,.027),(-.034,.031),
          (-.012,.036),(.039,.043),(.041,.042),(.041,.039),(-.034,.026),(-.034,.0006)]],china,37).parent=cup
    for z,r in ((.039,.042),(.03,.041),(-.032,.031)):
        ring("8 Gilding",(0,0,z),r,.0011,gold,parent=cup)
    wire("8 Loop",[(-.036,0,.027),(-.065,0,.036),(-.074,0,.007),(-.062,0,-.019),
                  (-.032,0,-.017)],.0067,china,cup)
    hand=glove_space(a)
    ref=empty("8 Thumb")
    ref.rotation_mode="QUATERNION"
    ctrl=a["arm"].pose.bones["RightHand"].constraints.new("COPY_ROTATION")
    ctrl.target=ref
    ctrl.owner_space="WORLD"
    ctrl.target_space="WORLD"
    key(ctrl,"influence",[(1,1.),(59,1.),(77,.526),(96,.241)])
    poses=[]
    last=None
    for f,m in enumerate(hand,1):
        angle=.089*sin(f*.214)+.022*sin(f*.619)
        tilt=Quaternion(U,.187+angle)
        frame=tilt@Matrix(((0.,0.,-1.),(-1.,0.,0.),(0.,1.,0.))).to_quaternion()
        q=frame@m.to_quaternion().inverted()@a["mats"]["RightHand"][f-1].to_quaternion()
        if last and last.dot(q)<0:q.negate()
        last=ref.rotation_quaternion=q
        ref.keyframe_insert("rotation_quaternion",frame=f)
        if f<=57:
            centre=m.translation+frame@V((.077,.004,-.034))+tilt@V((.072,.0,.0))
            poses.append(Matrix.Translation(centre)@tilt.to_matrix().to_4x4())
    for k in range(1,n-56):
        d=max(0,k-4)
        angle=.13+.24*min(1.,k/5.)+.241*(1.-exp(-d*.161))+.21*(1.-exp(-d*.041))
        rock=exp(-d*.173)*sin(d*.916)*.212
        x=centre.x-.034*(1.-exp(-k*.083))
        y=centre.y+.019*(1.-exp(-k*.124))
        z=max(centre.z-.00545*k*k,.621+.013*abs(rock))
        tilt=Quaternion(U,angle)@Quaternion((1,0,0),rock)
        poses.append(Matrix.Translation((x,y,z))@tilt.to_matrix().to_4x4())
    fasten(cup,poses,(0,0,0))

