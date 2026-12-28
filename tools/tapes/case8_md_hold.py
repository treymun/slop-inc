"""THE SEALED HOLD • Toamasina, Pier 6.
Vola and the contact microphone. Whatever is in the hold keeps time.
"""
from case8_visual import *
from random import Random
from math import exp, atan2

NEAR=(60,77,145,162)
FAR=(128,213)
WALL=.204


def prepare(tid,s):
    who=dict(identity=7,outfit="zipper",cut="ponytail01",dye=0,tight_collar=True,
         expression="dread",beats=[[1,.135],[27,.186],[41,.36],[79,.437],[106,.229],[127,.354],
             [133,.762],[153,.54],[178,.29],[210,.32],[220,.95],[240,.62],[252,.73]],
         blink=[11,37,66,84,111,131,169,191,216,234],
         gaze=[[1,.02,-.17],[13,.35,-.28],[45,.72,-.32],[52,.52,-.67],[83,.28,-.52],
             [91,.26,-.41],[119,.27,-.43],[130,.81,.03],[137,.74,.23],[154,.38,-.49],
             [171,.56,-.28],[199,.41,-.27],[213,.32,-.23],[218,-.67,-.17],[237,-.67,.24],[252,-.21,.18]],
         gripL=[[1,.94],[252,.94]],gripR=[[1,.26],[34,.412],[45,.91],[83,.91],[103,.56],[127,.596],
             [140,.91],[166,.91],[189,.29],[216,.426],[241,.23],[252,.173]])
    cues=[[1,"Pier six at first light, falling rain muffled inside corrugated steel, harbour air outside"],
       [15,"Sidelong breath, tightening grip"],[29,"Microphone touches the wall"],[39,"Rubber sleeve creak"],
       [60,"Knuckle on steel, beat one"],[77,"Knuckle on steel, beat two"],
       [128,"First distant answer from inside, beat five"],[131,"Padlock tail rattles"],
       [145,"Second pattern, beat one"],[162,"Second pattern, beat two"],
       [177,"Vola draws closer, water in the hasp"],[202,"Breath held"],[213,"Second distant answer, beat five"],
       [216,"Wet hasp rings"],[221,"Step back and startled exhalation"],[243,"Rain heard clearly through closed doors"]]
    set_up(s,stage,"home",who,"phone","Pier 6. The first two knocks are Vola's. Two beats of silence. A fifth beat inside the sealed freight.",
           cues,wear=.72,flare=73,handset=124,packet=223,pickup=.971,date=s["case8"]["date"])
    s["vhs"].update(violence=.132)


def quayside(rng):
    # Warm low work lights against first light. No rain on this side.
    asphalt=noise_mat("Dry concrete",(.056,.057,.059),(.325,.311,.246),27,.77,.08,(1.,1.,1.),.003)
    mast=lamp("Dock halogen",(.986,.422,.096),6.9)
    sky=lamp("Indian Ocean dawn",(.17,.274,.409),1.37)
    # A diffuse bank of salt fog offshore, with scattered pier lights below.
    tree=sky.node_tree
    nodes=tree.nodes;link=tree.links.new
    coordinate=nodes.new("ShaderNodeTexCoord")
    xyz=nodes.new("ShaderNodeSeparateXYZ")
    ramp=nodes.new("ShaderNodeValToRGB")
    link(coordinate.outputs["Generated"],xyz.inputs[0])
    link(xyz.outputs["Z"],ramp.inputs[0])
    a,b=ramp.color_ramp.elements
    a.position=.37;a.color=(.607,.401,.236,1.)
    b.position=.485;b.color=(.066,.153,.25,1.)
    ramp.color_ramp.elements.new(.421).color=(.302,.336,.391,1.)
    link(ramp.outputs["Color"],nodes.get("Principled BSDF").inputs["Emission Color"])
    box("Apron",(14.,31.,.17),(-.3,4.,-.085),asphalt)
    box("Dawn",(50.,.32,44.),(0.,17.,6.4),sky)
    for i in range(3):
        x=1.642+i*2.967
        y=9.73
        rod("Bollard tower",(x,y,.0),(x,y,1.927),.036,M.brushed)
        rod("Cross arm",(x-.47,y,1.895),(x+.47,y,1.895),.023,M.brushed)
        for k in range(4):
            box("Flood",(.154,.068,.095),(x+(k-1.5)*.194,y-.059,1.831),mast,.014)
    box("Sea",(49.,4.56,.124),(.0,12.766,-.315),M.powder)
    shape=solid("Against the dawn",(.073,.083,.096),.71,.3)
    for j in range(3):
        x=1.+j*2.32
        y=4.+j*3.521
        for d in (-1.,1.):
            rod("Quayside crane",(x+d*1.027,y,.0),(x+d*.151,y,4.33),.117,shape)
            rod("Uplift",(x+d*.123,y,4.31),(x+1.61,y-.04,5.74),.056,shape)
        for c in range(17):
            xx=x-1.929+c*.313
            z=4.464+c*.041
            rod("Jib",(xx,y,z),(xx+.313,y,z+.041),.087,shape)
            rod("Gantry",(xx,y,z+.433),(xx+.313,y,z+.474),.043,shape)
            rod("Web",(xx,y,z),(xx+.313,y,z+.469),.044,shape)
        box("Cab",(1.182,1.043,.78),(x-.768,y,3.941),M.ochre,.039)
        box("Lantern",(.347,.374,.215),(x+.883,y,4.831),mast,.057)
        for t in (.22,.39):
            rod("Fall",(x+t,y,4.63),(x+t,y,2.076),.018,shape)
        box("Lifting tackle",(.436,.291,.259),(x+.31,y,2.013),M.brass,.027)
    for j in range(8):
        x=-1.362+j*1.424
        y=7.592+.38*sin(j*2.564)
        rod("Fence",(x,y,.016),(x,y,1.126),.031,M.brushed)
        rod("Top rail",(x,y,1.12),(x+1.62,y+.103,1.12),.027,M.brushed)
        if j%2:
            rod("Column",(x,y,.0),(x,y,2.993),.065,M.ochre)
            box("Work light",(.341,.369,.137),(x,y,2.943),mast,.04)
    for j in range(3):
        x=.724+j*1.239
        y=2.373+j*.651
        for z in (.218,.559,.824):
            ring("Hawser",(x,y,z),.343,.087,M.gasket,"XY")
        rod("Mooring",(x,y,0.),(x,y,1.161),.191,M.ochre)
        rod("Cap",(x,y,1.123),(x,y,1.251),.279,M.rusted)


def label(rng):
    # Local print plane XY, normal towards -X; +Y runs up the door.
    g=dress("Phytosanitary certificate",(WALL-.021,.029,1.498),(90,0,-90))
    ink=solid("Marine black",(.008,.02,.026),.77)
    kraft=noise_mat("Freight label",(.432,.326,.122),(.953,.76,.369),89,.579,0.,(1.3,.56,1.),.00027)
    mount(g,box("Paper",(.35,.197,.001),(0,0,0),kraft,.00041))
    for x in (-.166,.166):
        mount(g,box("Margin",(.002,.169,.00023),(x,0,.00064),ink,.0001))
    for y in (-.085,.085,.05,-.037):
        mount(g,box("Rule",(.335,.002,.00026),(0,y,.00065),ink,.00011))
    print_on(g,"TOAMASINA    /    06",0,.068,.00081,.029,ink)
    print_on(g,"FORÊT",-.089,.008,.00081,.046,ink)
    print_on(g,"100 m²",.065,.008,.00081,.054,M.red)
    for i in range(27):
        mount(g,box("Booking code",(rng.choice((.0012,.002,.0035)),.031,.00029),(-.144+.00523*i,-.061,.00079),ink,.00013))
    print_on(g,"M D • 0 6",.087,-.061,.00081,.021,ink)
    for x,y,t in ((-.131,.097,12),(.115,.092,-7),(-.131,-.095,-8),(.117,-.094,3)):
        mount(g,box("Tape",(.092,.026,.0006),(x,y,.001),M.card,.00026,(0,0,t)))


def hasp():
    global LOCK
    # Real crossbars, latch and tag share a pivot over a fixed rod keeper.
    steel=noise_mat("Cold zinc",(.073,.082,.093),(.451,.581,.652),31,.363,.81,(4.,3.,.46),.00053)
    y=-.366
    for d in (-.122,.147):
        yy=y+d
        rod("Locking rod",(.123,yy,.144),(.123,yy,2.514),.025,steel,24)
        for z in (.386,1.123,1.783,2.395):
            rod("Keep",(.123,yy,z-.041),(.123,yy,z+.041),.036,M.rusted,24)
            box("Clamp",(.067,.134,.069),(.168,yy,z),steel,.014)
            for dy in (-.051,.051):
                rod("Fixed bolt",(.123,yy+dy,z),(.149,yy+dy,z),.011,M.brushed,6)
    box("Sealed lever",(.03,.357,.045),(.092,y,1.087),steel,.009)
    box("Tang",(.044,.061,.074),(.063,y,1.088),M.brass,.008)
    rod("Rivet",(.034,y,1.087),(.069,y,1.087),.013,M.brushed)
    lock=dress("Padlock",(.034,y,1.085))
    LOCK=lock
    mount(lock,hose("Shackle",M.chrome,.008,[(-.023,-.021,-.06),(-.023,-.021,.003),(-.016,.0,.024),
        (-.023,.021,.004),(-.023,.021,-.06)]),
        box("Brass padlock",(.043,.084,.074),(-.023,0,-.083),M.brass,.007),
        box("Keeper",(.004,.063,.043),(-.045,0,-.079),M.deep,.002),
        text("06",(-.048,0,-.079),.037,M.cream,(90,0,-90)))
    for i in range(5):
        mount(lock,ring("Suspended chain",(-.021,.042,-.093-i*.019),.014,.0031,steel,"YZ" if i%2 else "XZ"))
    seal=dress("Seal",(-.028,.044,-.205),(81,6,-64))
    mount(lock,seal)
    mount(seal,box("Red seal",(.049,.084,.006),(0,0,0),M.red,.003))
    print_on(seal,"T 6",0,-.003,.0032,.019,M.cream)


def steelwork(rng):
    iron=noise_mat("Indigo paint",(.008,.039,.062),(.074,.216,.222),11,.427,.39,(.83,2.74,.37),.0021)
    rust=noise_mat("Salt rust",(.038,.013,.003),(.529,.162,.056),21,.664,.237,(13.,7.,1.95),.0014)
    shadow=solid("Failed enamel",(.017,.029,.032),.357,.83)
    for s in (-1,1):
        y=-.366+s*.594
        box("Sealed door",(.174,1.164,2.563),(.324,y,1.303),iron,.021)
        box("Edge gasket",(.095,.043,2.536),(.236,-.366+s*.019,1.304),M.gasket,.007)
        for i in range(5):
            # Shallow swages rather than a flat corrugated texture.
            z=.388+i*.451
            box("Door pan",(.102,1.132,.378),(.255,y,z),iron,.031)
            for j in range(11):
                yy=y+rng.uniform(-.535,.531)
                zz=z+.179*rng.choice((-1,1))
                amount=rng.uniform(.004,.056)
                box("Chipped ridge",(.0013,amount,.0037),(.2038,yy,zz),rust,.0005)
                if j%2:rod("Rust run",(.203,yy,zz),(.2029,yy-.0023,zz-amount*1.33),.00067,rust,7)
        for z in (.156,.581,1.013,1.443,1.903,2.359):
            box("Reinforcement",(.054,1.128,.035),(.216,y,z),shadow,.009)
    for z in (.079,2.493):
        box("Container frame",(.181,2.506,.116),(.196,-.366,z),M.rusted,.016)
    for y in (-1.599,.862):
        box("Corner post",(.218,.091,2.532),(.212,y,1.308),iron,.012)
        for z in (.178,2.369):
            box("Corner casting",(.222,.137,.156),(.179,y,z),M.rusted,.014)
            rod("Lock",(.047,y,z),(.085,y,z),.041,M.deep,23)
    # Local flat plinth for the director's label, clear of the moving device.
    box("Label bed",(.071,.386,.221),(.220,.029,1.494),iron,.006)
    label(rng)
    hasp()


def recorder():
    global DEVICE,LEVEL
    g=DEVICE=dress("Rakoto • field recorder")
    LEVEL=[]
    lilac=noise_mat("Worn violet plastic",(.137,.046,.184),(.354,.159,.371),47,.392,.07,(.42,1.,3.),.00011)
    display=lamp("Pale yellow",(.813,.827,.187),1.18)
    meter=lamp("Green display",(.245,.719,.158),1.88)
    # Datum at contact tip, near edge of handle caught in Vola's left palm.
    mount(g,box("Shock case",(.158,.043,.066),(-.104,0.,0),lilac,.012),
        box("Face",(.151,.004,.057),(-.102,-.021,0.),M.black,.002),
        box("Screen",(.075,.003,.044),(-.068,-.024,0),M.deep,.001),
        box("Red LED",(.009,.001,.005),(-.095,-.026,.013),M.pilot,.00047),
        text("REC",(-.081,-.026,.013),.011,M.pale),text("01",(-.051,-.026,.012),.014,display),
        text("L",(-.1,-.026,-.001),.007,M.pale),text("R",(-.1,-.026,-.01),.007,M.pale))
    for row in range(2):
        for j in range(13):
            m=meter if j<8 else M.amber if j<11 else M.pilot
            led=box("Meter",(.0034,.001,.0052),(-.095+j*.00447,-.026,-.001-.009*row),m,.0004)
            mount(g,led)
            LEVEL.append((row,j,led))
    for i in range(8):
        mount(g,box("Grille",(.043,.003,.0018),(-.14,-.023,-.021+i*.004),M.brushed,.0006))
    for i in range(3):
        x=-.054-.022*i
        mount(g,rod("Pushbutton",(x,0.,.027),(x,0.,.036),.0084,M.red if not i else M.brushed))
    mount(g,rod("Collar",(-.036,0.,0.),(-.013,0.,0.),.024,M.brushed,32),
        rod("Pad",(-.012,0.,0.),(.0,0.,0.),.027,M.gasket,32),
        ring("Spring",(-.014,0,0),.018,.005,M.brass,"YZ"),
        ring("Felt rim",(-.004,0,0),.027,.0034,M.black,"YZ"),
        box("Stripe",(.156,.018,.002),(-.104,.006,-.032),M.ochre,.00091))
    # Rubber vertical grip fits the curled hand from below. Keep its
    # swivel clear of the little finger so the loop is free to move.
    mount(g,rod("Grip",(-.134,-.004,-.202),(-.134,-.004,-.021),.014,M.gasket,28),
          rod("Foot",(-.134,-.004,-.203),(-.134,-.004,-.194),.021,M.brass,28),
          rod("Socket",(-.134,-.004,-.049),(-.134,-.004,-.021),.021,M.brushed,28))
    for i in range(23):
        mount(g,ring("Grip rib",(-.134,-.004,-.052-.006*i),.014,.0011,M.black,"XY"))
    # Braided safety loop. Its weight swings on a separate pivot.
    global STRAP
    STRAP=dress("Wrist loop",(-.134,-.004,-.198))
    mount(g,STRAP)
    mount(STRAP,ring("Swivel",(0.,0.,-.013),.009,.0018,M.brass),
          *twist("Cord",lilac,.0021,[(-.001,.0,-.021),(-.018,-.006,-.087),(-.006,-.008,-.125),
                 (.016,.001,-.133),(.024,.002,-.127),(.017,.002,-.078),(.0,.0,-.023)],23))


def stage(options):
    global SWING
    M.metalwork()
    rng=Random(6516)
    T.L.world((.146,.189,.288),.164)
    quayside(rng)
    steelwork(rng)
    recorder()
    source("Sunrise",(-.627,1.121,1.981),(-.111,.099,1.22),53.,(.578,.716,1.),.761,.77)
    source("Container wash",(-.52,-.267,2.366),(.19,.06,1.186),31.,(1.,.549,.21),.569,.47)
    source("Phone",(-.446,-.826,1.008),(-.108,.121,1.258),13.1,(.482,.77,.915),.512,.834,False)
    source("Reflected light",(.141,-.419,1.683),(-.21,.119,1.317),14.,(1.,.722,.483),.264,.338,False)
    SWING=source("Amber rotator",(-1.42,-.834,1.664),(.172,.039,1.333),.51,(1.,.217,.063),.541,.289,False)
    return {}


def body(f):
    x=key(f,(1,-.328),(17,-.307),(29,-.259),(47,-.234),(76,-.214),(111,-.184),(129,-.174),
         (137,-.217),(161,-.198),(183,-.229),(206,-.218),(220,-.307),(252,-.291))
    y=key(f,(1,.092),(33,.079),(78,.096),(109,.114),(139,.084),(204,.112),(246,.079))
    lean=key(f,(1,5),(23,11),(48,17),(84,12),(127,19),(136,7),(161,12),(200,21),(214,22),(222,6),(252,7))
    t=key(f,(1,58),(27,64),(46,61),(59,71),(65,65),(77,71),(90,63),(114,68),(135,64),
          (145,71),(152,65),(162,72),(184,62),(211,59),(224,55),(252,62))
    look=key(f,(1,-13),(16,13),(29,15),(52,8),(84,-3),(113,-22),(129,-23),(138,2),
            (155,9),(172,-2),(184,-39),(209,-24),(225,-67),(244,-49),(252,-31))
    nod=key(f,(1,11),(22,-2),(44,-4),(57,7),(103,1),(126,3),(132,-8),(143,-6),
           (168,0),(191,-5),(203,-11),(222,-2),(233,-5),(250,2))
    roll=key(f,(1,4),(20,-6),(58,2),(117,-13),(136,-5),(155,4),(211,-17),(228,-4),(250,1))
    x-=.043*smooth(4,28,f)*(1.-smooth(205,223,f))
    return bodypose(x,y,.756+.005*sin(.06*f),63.,lean,t-63.,look,nod,roll,3.*sin(.053*f),(-.244,.118))


def meter_pose(f):
    # Contact no longer moves normal to the panel once seated. A pivot about
    # that point carries the unsteady hand, preserving microphone contact.
    press=smooth(1,29,f)
    point=V((WALL-.181*(1-press),.137+.004*(1-press),1.318-.142*(1-press)))
    pitch=key(f,(1,-32),(19,-8),(30,1),(67,.0),(126,-2),(139,1),(174,.0),(210,-1.7),(220,.8),(249,1))
    tilt=key(f,(1,19),(30,4),(101,2),(131,6),(149,4),(206,8),(225,-4),(252,1))
    r=ry(pitch)@rx(tilt+1.17*sin(.151*f))
    return point,r


def tap(f):
    x=key(f,(1,-.187),(24,-.113),(43,-.016),(52,-.04),(89,-.025),(124,-.048),
        (139,-.028),(175,-.041),(194,-.098),(213,-.121),(229,-.184),(252,-.199))
    y=key(f,(1,-.133),(47,-.047),(118,-.028),(142,-.038),(210,-.07),(231,-.14))
    z=key(f,(1,.938),(46,1.143),(59,1.159),(91,1.167),(126,1.129),(140,1.142),
         (166,1.149),(183,1.018),(219,.982),(252,.842))
    w=0.
    for t in NEAR:
        age=f-t
        if -6<=age<0:w=smooth(t-6,t,f)
        if 0<=age<=7:w=1-smooth(t-1,t+7,f)
        if age==0:w=1.
    return V((x*(1-w)+.080*w,y,z+w*.008)),w


def hands(side,f,loc,rot):
    if side=="Left":
        p,r=meter_pose(f)
        return dict(to=p+r@V((-.211,.026,-.111)),direction=r@V((1.,.0,.0)),normal=r@V((0,1,0)),
            pole=(.21,.751,-1.591),lift=(.0,-.049,.019),bend=113.)
    p,w=tap(f)
    return dict(to=p,direction=V((1.,-.041,.178+w*.052)),normal=V((.043,-1,.016)),
             pole=V((-.544,-.678,-1.113)),lift=(.0,-.068,.0),bend=86.)


def direct(tid,s,scene,actors,n):
    scene.view_settings.exposure=-.881
    move(actors["patient"],n,body,hands,"Vola • wait two beats")
    for f in range(1,n+1):
        p,r=meter_pose(f)
        pose(DEVICE,f,p,r)
        hit=0.;swing=0.
        for impact in (*NEAR,*FAR):
            dt=f-impact
            if dt<0:continue
            power=1. if impact in FAR else .71
            hit+=exp(-dt*.21)*power
            swing+=exp(-dt*.105)*sin(dt*.832)*power
        LOCK.rotation_euler.x=.009*sin(f*.122)+.159*swing
        LOCK.keyframe_insert("rotation_euler",frame=f)
        STRAP.rotation_euler.y=.453*sin(f*.153)*exp(-max(f-31,0)*.041)+.14*swing+.042*sin(f*.091)
        STRAP.keyframe_insert("rotation_euler",frame=f)
        for row,j,m in LEVEL:
            lit=3.91+1.23*sin(f*.486+row)+.72*sin(f*1.32)+hit*10.9
            m.scale.y=1. if j<lit else .0001
            m.location.y=-.026 if j<lit else -.014
            m.keyframe_insert("location",frame=f)
            m.keyframe_insert("scale",frame=f)
        SWING.data.energy=.21+59.*max(0.,cos((f-73)*TAU/119))**22
        SWING.data.keyframe_insert("energy",frame=f)
    op_camera(scene,n,[(1,(-1.06,-1.176,1.335),(.006,.031,1.182)),
        (31,(-.779,-1.013,1.321),(-.051,.066,1.231)),
        (55,(-.475,-.826,1.289),(.031,.04,1.227)),
        (88,(-.372,-.73,1.244),(.069,.061,1.216)),
        (114,(-.406,-.679,1.209),(.072,.049,1.178)),
        (131,(-.608,-.902,1.118),(.063,.021,1.148)),
        (143,(-.456,-.692,1.207),(.062,.018,1.196)),
        (165,(-.447,-.654,1.235),(.081,.064,1.217)),
        (185,(-.397,-.645,1.387),(-.083,.099,1.324)),
        (195,(-.401,-.687,1.342),(-.082,.107,1.283)),
        (211,(-.671,-.979,1.32),(-.023,.074,1.184)),
        (219,(-.696,-1.054,1.294),(-.011,.035,1.201)),
        (232,(-.748,-1.091,1.329),(-.077,.025,1.217)),
        (252,(-.716,-1.004,1.394),(-.066,.052,1.224))],
        [(1,35.),(65,38.),(119,38.),(131,35.),(149,37.),(186,43.),(208,34.),(218,33.),(251,36.)],
        distance=[(1,1.209),(29,1.011),(54,1.036),(115,.826),(130,.917),(144,.891),(170,.859),(186,.74),(194,.813),(213,1.117),(226,1.13),(252,1.095)],
        stop=5.6,shake=[(1,.00139),(52,.00087),(129,.00148),(171,.00136),(205,.00061),(220,.00429),(233,.00139)],
        roll=[(1,-3.11),(53,-.43),(93,.71),(134,-2.04),(199,.61),(219,3.18),(231,-1.81),(252,.13)])


def postcast(tid,s,scene,actors,n):
    a=actors["patient"]
    tuck(a)
    # Apply high-visibility tape directly to the tailored panels. A separate
    # tube would clip through the heavy folds above the cuff during a knock.
    tape=noise_mat("Dock reflective tape",(.244,.307,.284),(.792,.961,.886),89,.316,.385)
    orange=cloth("Burnt orange",(.477,.074,.015),(.777,.223,.031))
    for o in scene.objects:
        if o.parent!=a["arm"]:continue
        if o.name.startswith(("Arm badge","Armhole welt")):o.hide_render=True
        if o.name.startswith("Gusset sleeve"):
            o.data.materials.append(tape)
            o.data.materials.append(orange)
            for f in o.data.polygons:
                row=f.index//48
                if row in (4,5,6,14,15,16):f.material_index=2
                if row in (5,15):f.material_index=1

