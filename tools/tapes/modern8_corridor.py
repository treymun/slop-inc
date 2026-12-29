"""North wing, seen from both ends. Same paint, fixtures and leaking pipes.
Different witnesses find it at very different points in its decline."""
from modern8_practical import *
import wardrobe8


def prepare(tid,s):
    if tid=="ab_hive":
        hive(s)
    elif tid=="sy_paranoia":
        hiding(s)
    elif tid=="sy_seizures":
        collapse(s)
    elif tid=="sy_tumours":
        shoulder(s)
    elif tid=="sy_pulm_fibrosis":
        wheeze(s)
    elif tid=="sy_diarrhoea":
        runner(s)
    elif tid=="ab_bite":
        bite(s)
    elif tid=="ab_horde":
        crowd(s)


def direct(tid,s,scene,actors,n):
    if tid=="ab_hive":
        one_mind(scene,n)
    elif tid=="sy_paranoia":
        latch(scene,n)
    elif tid=="sy_seizures":
        collision(scene,n)
    elif tid=="sy_tumours":
        shoulder_light(scene,n)
    elif tid=="sy_pulm_fibrosis":
        wheels(scene,n)
    elif tid=="sy_diarrhoea":
        dash(scene,actors["patient"],n)
    elif tid=="ab_bite":
        night_desk(scene,n)
    elif tid=="ab_horde":
        rush(scene,n)


def postcast(tid,s,scene,actors,n):
    if tid=="ab_hive":
        from modern8_bed import collar_fit
        for actor in actors.values():
            collar_fit(actor)
            # Sink the sleeve heads into the shoulder rather than leaving
            # three pairs of rigid, separate caps on the front rank.
            for piece in actor["arm"].children:
                if piece.type!="MESH" or not piece.name.startswith("Sleeve"):continue
                for p in piece.data.vertices:
                    scale=actor["scale"]
                    blend=max(0.,min(1.,(p.co.z*scale-1.297)/.132))
                    p.co.x*=1.-.063*blend
                    p.co.z-=.016*blend/scale
                piece.data.update()
        uniforms(actors,["marsh","ice","clay"])
    elif tid=="sy_seizures":
        uniforms(actors,["ice"])
    elif tid=="sy_tumours":
        uniforms(actors,["iron"])
        from modern8_bed import collar_fit
        collar_fit(actors["patient"])
        dressing(actors["patient"])
    elif tid=="sy_pulm_fibrosis":
        uniforms(actors,["pearl"])
        winded(actors["patient"],n)
        shoulder_blend(actors["patient"])
    elif tid=="ab_bite":
        uniforms(actors,[None,"ice"])
        bracelet(actors["patient"])
    elif tid=="ab_horde":
        from modern8_contact import ease_stride
        ease_stride(actors["patient"],scene,[(142,156)])
        uniforms(actors,["iron","clay"])


def hive(s):
    slate(s,"cctv","A wall-mounted camera watching the north wing sees three patients turn together when the call box on the right sounds.",
          [(1,"tenuous fluorescent buzz and a pendulum tap"),(31,"a distant pair of relays opens"),
           (43,"one short ring from the right"),(57,"three sharp inhalations in unison"),
           (71,"collective shoe scuff on linoleum"),(109,"relays snap on the left"),
           (119,"a second shared breath"),(137,"matching shoe scuff"),(163,"lamp ballast burns low"),
           (185,"last receiver click")])
    s["scan8"].update(camera="N9-C",wear=1.13,pickup=.74,strain=112)
    s["set_opts"].update(lit=[1,2,3,4,5,6],flicker={},dead=[])
    s["cam"]=dict(pos=[.286,.546,1.914],target=[.106,4.184,1.069],lens=39,
                  shake=0.,rshake=0.,flinch=0.,roll=0.,seed=75)
    for j,c in enumerate([s,*s["extras"]]):
        c.update(char="gown",glb="gown_lib0.glb")
        c["pos"][1]+=[.213,.423,.146][j]
        c["yaw"]=[0,5,-4][j]
        c["pose_add"]=[]
        c["clips"][0].update(speed=.031)
        # The held lead-in has no stride. Match the planted left shoe
        # instead, blending the second pass through the end of the first.
        walk=c["clips"][1]
        walk.update(loops=1,accumulate=False,keep=False)
        walk_again=dict(walk,blend=7)
        c["clips"].append(walk_again)
        yaw=radians(c["yaw"])
        step=V((.039*cos(yaw)+.557*sin(yaw),.039*sin(yaw)-.557*cos(yaw),0.))
        start=1.+2./.031+68.
        c["path_linear"]=True
        c["path"]=[[f,list(step*max(0.,min(1.,(f-start)/7.)))] for f in range(133,143)]
        pose(c,"Head","x",[(1,[21,14,28][j]),(40,[22,16,27][j]),(47,-5),(54,1),(110,1),(119,-2),(148,1),(199,4)])
        pose(c,"Head","z",[(1,[6,-8,10][j]),(42,0),(52,36),(57,33),(110,33),(118,-37),(124,-34),(171,-34),(191,0)])
        pose(c,"Head","y",[(1,[3,7,-5][j]),(46,0),(55,6),(113,4),(124,-5),(188,1)])
        pose(c,"RightArm","z",[(1,-5-j*4),(45,-7-j*4),(90,-6-j*2),(131,-7+j*3),(163,-3-j)])
        pose(c,"Spine","x",[(1,[1,8,4][j]),(41,[3,6,4][j]),(61,-1),(118,1),(183,1+j*2)])
        act(c,[6,13,5][j],"dread",[(1,.19),(37,.21),(47,.81),(63,.43),(106,.37),(115,.72),(136,.63),(188,.39)],
            [(1,.05,-.51),(38,.01,-.47),(44,.94,.03),(104,.89,.02),(112,-.81,.22),(181,-.89,.17),(191,.14,.03)],
            outfit="ward",standing=True,tight_collar=True,footfall=True,cut=["ponytail01","braid01","bob02"][j],blink=[37,108,182],
            gripR=[(1,.32+j*.1),(44,.76),(63,.46),(110,.24),(119,.83),(144,.31),(192,.26)])
    s["light_scale"]=.72


def uniforms(actors,palette):
    colors={
        "marsh":((.043,.132,.113),(.097,.204,.167),(.016,.041,.038)),
        "ice":((.219,.289,.315),(.452,.518,.537),(.072,.114,.147)),
        "clay":((.216,.137,.086),(.315,.239,.177),(.063,.043,.036)),
        "pearl":((.29,.314,.252),(.415,.419,.36),(.101,.127,.127)),
        "iron":((.041,.056,.074),(.09,.126,.154),(.016,.02,.028)),
        "smoke":((.123,.121,.121),(.211,.196,.171),(.052,.057,.065))}
    for j,(a,tint) in enumerate(zip(actors.values(),palette)):
        if not tint: continue
        primary,faded,low=colors[tint]
        fabrics={
            "Surgical twill":wardrobe8.cloth("8 "+tint+" coat",primary,faded,thread=.006+j*.00038),
            "Teal trim":wardrobe8.cloth("8 "+tint+" hem",low,thread=.0035),
            "Ward slacks":wardrobe8.cloth("8 "+tint+" trousers",low,tuple(x*.73 for x in primary))}
        for ob in list(bpy.context.scene.objects):
            if ob.parent!=a["arm"] or ob.type!="MESH": continue
            if ob.name.startswith("Hair") and tint=="ice":
                ob.data.materials[0]=wardrobe8.cloth("8 Ash blonde",(.161,.106,.074),(.333,.253,.163),thread=.0014)
            for slot in ob.material_slots:
                if slot.material:
                    for name,mat in fabrics.items():
                        if slot.material.name.startswith(name):
                            slot.material=mat


def tube(index,levels,tint):
    light=bpy.data.objects.get("ctube"+str(index))
    panel=bpy.data.objects.get("ctube"+str(index)+"_panel")
    if light:
        light.data.animation_data_clear()
        light.data.color=tint
        intensity(light,levels)
    if panel:
        panel.data.materials[0]=M("8 Tube "+str(index),(.161,.173,.148),emit=tint,emit_strength=1.)
        glow(panel.data.materials[0],[(f,.012+e*.048) for f,e in levels])


def phone(n):
    # Detached receiver, braided lead and a two-part bakelite moulding with
    # a real strain relief at each end. The suspended end traces a damped arc.
    hide("dm_pp_grip","dm_pp_mouth","dm_pp_ear","dm_pp_cord")
    rubber=M("8 Rubber",(.013,.018,.021),rough=.51)
    blue=M("8 Receiver",(.029,.075,.163),rough=.282)
    steel=M("8 Buckle",(.319,.309,.286),metal=.616,rough=.227)
    wire("8 Lead",[(1.195,2.984,1.341),(1.041,2.79,1.144),(1.044,2.751,1.066),(1.042,2.79,1.024)],.005,rubber)
    hook=empty("8 Hook",(1.042,2.789,1.024))
    rod("8 Lead",(0,0,0),(0,0,-.232),.0055,rubber,parent=hook)
    for i in range(24):
        ring("8 Coil",(0,0,-.221+.007*i),.0058,.0013,steel if i%4==0 else rubber,parent=hook,facets=10)
    ear=empty("8 Receiver",(0,0,-.237))
    ear.parent=hook
    wire("8 Handset",[(0,0,0),(-.054,0,-.023),(-.081,0,-.118),(-.051,0,-.217),(0,0,-.246)],.019,blue,ear)
    for z in (0,-.242):
        rod("8 Horn",(-.047,0,z),(.009,0,z),.031,blue,24,.043,ear)
        rod("8 Plate",(.007,0,z),(.015,0,z),.042,rubber,24,.035,ear)
        ring("8 Silver band",(.005,0,z),.043,.0019,steel,(1,0,0),ear)
    for f in range(1,n+1):
        t=(f-1)/30.
        theta=exp(-.257*t)*sin(t*4.23+.41)
        hook.rotation_euler=(theta*.108,.172+.261*theta,.311*t)
        hook.keyframe_insert("rotation_euler",frame=f)
        ear.rotation_euler=(.074*theta,.146*theta,.46*sin(t*2.749))
        ear.keyframe_insert("rotation_euler",frame=f)


def scuffs(seed=9):
    # Tire tracks and final heel crescents left on old polished lino.
    rubber=M("8 Graphite",(.019,.021,.022),rough=.673,alpha=.421)
    water=M("8 Spill",(.12,.159,.144),rough=.106,alpha=.46)
    rng=Random(seed)
    for i in range(2):
        for j in range(16):
            y=.6+j*.406
            pts=[]
            for k in range(5):
                yy=y+.087*k
                pts.append((.741-.59*i+.193*sin(.879*yy),yy,.00091))
            if rng.random()<.43:
                wire("8 Tire tread",pts,.0024,rubber)
    for i in range(13):
        x,y=rng.uniform(-1.,1.),rng.uniform(1.,8.)
        wire("8 Heel",[(x+.037*cos(.51*j),y+.071*sin(.51*j),.0011) for j in range(5)],.0029,rubber)
    for i in range(29):
        p=(-1.027+rng.uniform(-.103,.386),rng.gauss(3.086,.457),.00078)
        sphere("8 Spill",p,rng.uniform(.024,.096),water,(.86,1.45,.011))


def one_mind(scene,n):
    phone(n)
    scuffs()
    # The lamp sequence travels from the exit to the witness, then breaks
    # at the third bay. The emergency side lights take over separately.
    for k in range(7):
        front=70 if k==2 else 43 if k==3 else 17 if k in (1,4) else 26
        t=29+5*(6-k)
        dim=front*.4 if k<3 else 1.
        end=front*.42 if k in (1,2) else .4
        tube(k,[(1,front),(t,front),(t+3,dim),(t+5,dim*1.6),(t+8,dim),
                (109+k,dim),(113+k,front*.92),(124+k,front*.81),(155+2*k,front*.72),(161+2*k,end)],
                (.587,.846,.964) if k in (1,2,5) else (.732,1.,.657))
    beacon=lamp("8 Open door","POINT",(-1.197,5.845,1.641),(1.,.199,.069),3.67,.179)
    intensity(beacon,[(1,2.7),(33,3.1),(47,24.),(109,17.),(123,5.),(158,4.),(169,38.),(200,39.)])
    cold=aim(lamp("8 Monitor","AREA",(.791,1.342,1.846),(.404,.727,1.),9.,1.321),(.03,4.09,1.09))
    cold.data.use_shadow=False
    intensity(cold,[(1,8.),(54,11.),(81,14.),(113,9.),(157,8.),(171,12.)])
    led=M("8 Hook light",(.184,.039,.013),emit=(1.,.036,.01),emit_strength=1.2)
    sphere("8 Ring",(1.084,2.982,1.484),.012,led)
    glow(led,[(1,.45),(41,.45),(43,4.),(49,1.),(115,.4),(119,3.),(124,.6)])
    focus(scene,[(1,3.57)],7.9)
    exposure(scene,[(1,-.256),(52,-.16),(110,-.02),(123,-.26),(168,.07),(195,.23)])



def hiding(s):
    slate(s,"vhs","A night porter aims through a partly open wire-glass door and ducks behind it a moment too late.",
          [(1,"distant extractor and a bass tick from exit sign"),(32,"shoe squeak on polished floor"),
           (59,"door spring creaks"),(97,"heel scuff as he checks the room"),(130,"breathing closer to the microphone"),
           (150,"operator retreats"),(166,"hard latch and tape flutter")])
    s["scan8"].update(strain=147,grab=160,loss=168,wear=1.18)
    s["set_opts"].update(lit=[1,2,3,4,5,6],flicker={})
    act(s,18,"fear",[(1,.26),(20,.44),(39,.81),(59,.48),(97,.33),(116,.57),(147,.94),(172,.67)],
        [(1,-.61,-.24),(30,.86,-.21),(49,.57,.07),(65,-.87,.12),(93,-.41,-.12),(128,.71,-.26),(141,-.69,.04),(153,.07,.11),(167,.13,.11)],
        shirt="midnight",blink=[25,61,88,120,149],gripL=[(1,.21),(39,.81),(78,.37),(114,.56),(146,.35),(159,.82)])
    pose(s,"Head","y",[(1,4),(35,-11),(86,-4),(115,3),(136,11),(144,10),(155,63),(164,61),(172,51)])
    mark(s,[(1,(-.757,.51,1.408),(-.097,6.47,1.23)),
            (41,(-.741,.516,1.424),(-.175,5.749,1.175)),
            (76,(-.676,.622,1.442),(.017,5.089,1.246)),
            (105,(-.624,.733,1.407),(.068,4.392,1.298)),
            (138,(-.562,.758,1.448),(.121,3.894,1.291)),
            (151,(-.526,.703,1.424),(.21,3.672,1.348)),
            (162,(-.681,.333,1.326),(.08,3.439,1.393)),
            (175,(-.966,-.145,1.179),(-.128,3.212,1.252))],
         [(1,54),(61,59),(117,57),(147,68),(159,65),(174,47)],.0042,1.58,25)


def latch(scene,n):
    import modern8_hall as hall
    scuffs(6)
    door=hall.leaf(0,(-1.251,.527,.017),[(1,29),(41,29.8),(59,30.2),(76,28.9),(137,34),
                    (149,33.5),(160,36),(168,58),(175,72)],True)
    for i in range(7):
        level=[.1,3.1,8.4,24.,.22,13.,.9][i]
        tube(i,[(1,level),(56,level*.94),(111,level*.89),(127,level*.61),(142,level),(172,level*.71)],(.536,.713,.969))
    signal=bpy.data.objects.get("exit_glow")
    if signal:
        signal.data.energy=28.
        signal.data.color=(.226,1.,.314)
    fromdoor=aim(lamp("8 Stairwell","AREA",(-1.141,.672,1.694),(1.,.424,.131),8.,.419),(.063,3.541,1.37))
    fromdoor.data.use_shadow=False
    intensity(fromdoor,[(1,9.),(89,11.),(149,19.),(157,24.),(169,4.)])
    amber=lamp("8 Sconce","POINT",(-1.017,-.086,1.639),(1.,.539,.197),5.4,.189)
    amber.data.use_shadow=False
    nearest=aim(lamp("8 Vending","AREA",(.986,2.823,1.842),(.393,.785,.947),4.3,.518),(-.14,4.03,1.193))
    nearest.data.use_shadow=False
    intensity(nearest,[(1,5.),(49,5.),(91,9.),(144,12.),(172,6.)])
    focus(scene,[(1,2.03),(17,5.86),(67,4.33),(108,3.906),(148,3.215),(162,3.31),(173,.865)],5.61)
    exposure(scene,[(1,-.254),(42,-.018),(92,.09),(121,.21),(154,.25),(175,-.07)])


def collapse(s):
    slate(s,"vhs","A visitor backs away as her arm strikes a packet cart, then loses sight of her face for the first beat of the fall.",
          [(1,"metronomic tubing squeak"),(31,"breath strained through teeth"),(74,"close shoes dragging"),
           (104,"arm against the lower rail"),(113,"casters skitter and tin slides"),
           (120,"paired knee impact"),(132,"paper scatter"),(144,"sleeve skids on floor"),
           (151,"heel rattles softly"),(156,"metal lid settles"),(161,"other shoe stops")])
    s["scan8"].update(strain=135,wear=.89,grab=144)
    act(s,3,"pain",[(1,.34),(19,.83),(48,.57),(67,.87),(93,.68),(110,.99),(143,.53),(165,.26)],
        [(1,.39,.13),(22,.67,.69),(46,-.12,.37),(77,-.56,.18),(95,.54,-.25),(114,.22,-.89),(133,-.11,-.3),(156,-.3,.14)],
        outfit="ward",standing=True,tight_collar=True,footfall="body",cut="ponytail01",blink=[12,30,53,84,97,121,143,153],
        gripR=[(1,.34),(20,.79),(48,.16),(78,.8),(101,.41),(120,.11),(162,.16)])
    # Carry the hips and feet through the clipped end of the live action.
    # All offsets ease against the two planted elbows as the legs settle.
    pose(s,"LeftUpLeg","x",[(1,0),(139,0),(148,-3.3),(151,-4.53),(154,-3.72),(159,-3.41),(169,-3.39)])
    # The nearer foot rolls from toe to instep before coming to rest.
    # Let the knee turn with the hip. Keep the sole in contact throughout.
    pose(s,"LeftUpLeg","x",[(1,0),(147,0),(152,.55),(156,-.41),(160,-2.),(164,-2.88),(170,-2.97)])
    for bone,axis,angle in (("LeftUpLeg","y",-57.1),("LeftLeg","x",-9.62),("LeftFoot","x",31.9),
                            ("LeftFoot","y",-12.),("LeftFoot","z",-10.3)):
        pose(s,bone,axis,[(1,0),(145,0),(148,.054*angle),(152,.244*angle),(156,.617*angle),
                          (160,.856*angle),(164,angle),(170,angle)])
    for axis,end in [("x",-8.9),("y",19.85),("z",-20.15)]:
        pose(s,"RightUpLeg",axis,[(1,0),(140,0),(146,.26*end),(155,.91*end),(161,end),(170,.979*end)])
    pose(s,"RightLeg","x",[(1,0),(141,0),(148,-16),(153,-32),(160,-52),(165,-50),(170,-52)])
    pose(s,"RightLeg","z",[(1,0),(141,0),(148,-4),(153,-16),(161,-34.24),(165,-32.1),(169,-34.8)])
    pose(s,"RightFoot","z",[(1,0),(146,0),(155,-12),(161,-25),(166,-23),(169,-26)])
    pose(s,"Spine01","x",[(1,0),(138,0),(144,12),(147,7),(154,17),(158,16.6),(163,16),(169,16.8)])
    pose(s,"LeftArm","y",[(1,0),(139,0),(147,-9),(159,-15),(169,-15)])
    pose(s,"LeftArm","z",[(1,0),(139,0),(144,-11),(148,-10),(155,-18),(161,-18.9),(170,-18.5)])
    pose(s,"LeftForeArm","x",[(1,0),(143,0),(148,-1),(154,-.44),(161,-2.95),(168,-2.43)])
    pose(s,"RightArm","y",[(1,0),(141,0),(147,3),(159,11),(168,9)])
    pose(s,"RightArm","z",[(1,0),(141,0),(147,11),(156,29),(162,31),(168,30)])
    pose(s,"RightArm","y",[(1,0),(144,0),(147,1),(153,-7),(161,-16),(166,-16)])
    pose(s,"RightForeArm","x",[(1,0),(149,0),(156,-1),(161,1.4),(169,2.1)])
    pose(s,"Head","y",[(1,0),(141,0),(146,8),(155,11),(167,8)])
    mark(s,[(1,(-.455,-.863,1.386),(-.211,2.48,1.12)),
           (37,(-.254,-.737,1.46),(.187,2.744,1.286)),
           (66,(-.168,-.698,1.494),(.121,2.659,1.227)),
           (96,(-.082,-.519,1.458),(-.124,2.557,1.095)),
           (113,(.046,-.723,1.461),(-.074,2.365,1.06)),
           (125,(.198,-.914,1.59),(-.059,2.526,1.042)),
           (137,(.366,-1.009,1.41),(-.154,2.32,.863)),
           (145,(.432,-1.067,1.298),(-.49,1.67,.32)),
           (158,(.512,-.859,1.182),(-.46,1.697,.255)),
           (170,(.54,-.635,1.128),(-.501,1.621,.237))],
        [(1,48),(54,43),(92,46),(125,49),(136,47),(147,36),(166,41)],.0091,2.24,27)


def collision(scene,n):
    import modern8_hall as hall
    scuffs(15)
    origin=(-.797,2.41,.002)
    cart,wheels=hall.cart(origin)
    hall.move_cart(cart,wheels,[(1,origin,0),(101,origin,0),(108,(-.848,2.442,.006),-.052),
       (113,(-.901,2.513,.002),-.13),(123,(-.943,2.601,.002),-.159),
       (144,(-.951,2.703,.002),-.174),(167,(-.949,2.724,.002),-.182)])
    # Hinged instrument tin. The lid clears the moving tray after contact.
    tin=M("8 Medical steel",(.361,.378,.361),metal=.658,rough=.347)
    box("8 Case",(.281,.138,.068),(.019,-.177,.765),tin,.023,parent=cart)
    rim=box("8 Edge",(.286,.142,.027),(.019,-.177,.798),hall.steel(),.011,parent=cart)
    lid=box("8 Tin",(.287,.144,.022),(-.742,2.202,.814),tin,.01)
    key(lid,"location",[(1,(-.742,2.202,.817)),(104,(-.742,2.202,.817)),(112,(-.67,2.166,.838)),
        (117,(-.622,2.126,.795)),(123,(-.528,2.084,.622)),(130,(-.438,2.03,.069)),
        (134,(-.405,1.981,.124)),(140,(-.371,1.914,.037)),(149,(-.33,1.874,.029)),(157,(-.322,1.871,.015))])
    key(lid,"rotation_euler",[(1,(0,0,0)),(105,(0,0,0)),(113,(.13,.04,-.18)),(120,(.38,.16,-.32)),
        (130,(.824,.011,-.59)),(133,(-.437,.101,-.78)),(140,(.19,-.028,-.841)),(149,(-.14,0,-.879)),(157,(0.,0.,-.884))])
    paper=M("8 Waiver",(.494,.433,.321))
    for i in range(3):
        x=-.777+.061*i
        angle=.071*(i-1)
        slip=box("8 Slip",(.096,.153,.0015),(x,2.155,.831+.002*i),paper,parent=None)
        key(slip,"location",[(104,(x,2.155,.831+.002*i)),(112,(x+.067,2.072,.941+.019*i)),
             (129,(x+.137,1.883-.063*i,.486-.061*i)),(145,(x+.179,1.721-.095*i,.107+.024*i)),
             (157+i*3,(x+.242,1.628-.149*i,.003+.001*i))])
        key(slip,"rotation_euler",[(1,(0,0,angle)),(103,(0,0,angle)),(118,(-.711+i*.18,.27,.191)),
               (129,(.324,.31+i*.186,.272)),(142,(-.382,-.112,.632-i*.651)),(157+i*3,(0,0,1.047-i*.87))])
    for i in range(7):
        amount=[18,45,65,58,44,15,27][i]
        tube(i,[(1,amount),(167,amount*.962)],(.826,.871,.917))
    landing=aim(lamp("8 Side ward","AREA",(-.958,.864,1.689),(1.,.637,.294),29.,.876),(-.113,2.22,.733))
    landing.data.use_shadow=False
    focus(scene,[(1,3.383),(42,3.614),(102,3.145),(131,3.326),(148,2.63),(170,2.327)],4.616)
    exposure(scene,[(1,-.441),(65,-.369),(111,-.417),(135,-.234),(156,-.17),(170,-.21)])



def shoulder(s):
    slate(s,"vhs","Seated at the other end of the north wing, the witness notices how the cloth lifts and catches beneath her jaw when she tries to steady it.",
        [(1,"air vent over a recently abandoned telephone"),(15,"corded receiver knocks against plastic"),
         (39,"a distant laundry truck"),(74,"breathing through teeth"),
         (104,"thumb brushes the binding"),(137,"thin catching breath"),(171,"chair creaks as witness draws back")])
    s["scan8"].update(wear=.89,strain=76)
    s.update(pos=[.092,3.19,0],yaw=174)
    s["fx"].pop("lumps",None)
    s["skin"].update(pattern="lesion",pattern_edge=[.558,[145,.393]])
    act(s,8,"weak",[(1,.43),(33,.37),(73,.64),(112,.88),(130,.76),(156,.97),(180,.54)],
        [(1,-.24,-.5),(48,.4,-.21),(79,-.54,-.67),(111,.45,-.83),(146,.61,.23),(177,.16,-.38)],
        outfit="ward",standing=True,tight_collar=True,footfall=True,cut="bob02",
        blink=[21,55,82,115,137,159],gripL=[(1,.27),(63,.41),(96,.28),(122,.51),(177,.48)])
    pose(s,"Head","z",[(1,8),(48,15),(76,5),(110,14),(148,19),(178,13)])
    pose(s,"RightArm","z",[(1,3),(42,5),(92,-3),(129,-11),(172,-8)])
    def near(bone,x,y,z):return dict(bone=bone,off=[x,y,z])
    s["reach"]=[dict(bone="LeftForeArm",pole=[-.095,6.,.814],pole_angle=-168,keys=[
        [1,near("Spine02",-.216,.16,-.071),0],[61,near("Spine02",-.216,.158,-.137),.054],
        [72,near("Spine02",-.229,.267,-.033),.41],[83,near("Spine02",-.153,.31,.147),.73],
        [105,near("RightArm",-.115,.174,-.057),1.],
        [119,near("RightArm",-.127,.139,-.051),1.],
        [124,near("RightArm",-.126,.138,-.053),1.],
        [135,near("RightArm",-.113,.159,-.062),1.],
        [143,near("RightArm",-.109,.147,-.077),1.],
        [149,near("RightArm",-.106,.149,-.086),1.],
        [157,near("RightArm",-.105,.158,-.093),1.],
        [179,near("Spine02",-.069,.286,.09),.9]])]
    mark(s,[(1,(.841,5.61,1.163),(.49,3.295,1.269)),(38,(.818,5.528,1.207),(.231,3.481,1.338)),
           (72,(.797,5.529,1.214),(.194,3.657,1.36)),(117,(.733,5.473,1.23),(.211,3.904,1.407)),
           (148,(.786,5.557,1.265),(.25,4.21,1.397)),(179,(.888,5.713,1.298),(.223,4.369,1.432))],
         [(1,38),(38,46),(83,49),(126,57),(154,48),(180,46)],.0049,1.83,35)


def shoulder_light(scene,n):
    hide("dm_wc","wc_")
    phone(n)
    for i in range(7):
        e=[24,57,29,32,44,61,47][i]
        tube(i,[(1,e),(117,e*.92),(175,e*.835)],(.815,.94,.977))
    keylight=aim(lamp("8 Day window","AREA",(1.194,3.82,1.936),(1.,.723,.41),39.,.63,.14),(.17,3.611,1.324))
    keylight.data.use_shadow=False
    intensity(keylight,[(1,26),(47,36),(118,44),(172,24)])
    cool=aim(lamp("8 Gurney glow","AREA",(-1.106,5.26,1.82),(.44,.773,1.),22.,.9),(.065,4.446,1.36))
    cool.data.use_shadow=False
    focus(scene,[(1,2.763),(24,2.286),(77,1.891),(128,1.644),(163,1.328),(180,1.39)],4.9)
    exposure(scene,[(1,-.31),(73,-.45),(112,-.52),(164,-.261),(180,-.16)])


def dressing(a):
    # Pattern displacement on both pieces of the old tunic. The moulded
    # bandage runs around the displaced sleeve, preserving its upper arm cuff.
    cloth=wardrobe8.cloth("8 Gauze",(.224,.194,.149),(.475,.396,.289),thread=.0058)
    mark=wardrobe8.cloth("8 Binding ink",(.084,.031,.022))
    binding=wardrobe8.cloth("8 Washed bandage",(.295,.248,.19),(.506,.427,.369))
    def panel(i,row,t):
        h,w,d,x,y=row
        edge=.0033*cos(7*t+51*h)+.0026*sin(13*t+i)+.003*cos(i*3.)
        return (x+(w+edge)*sin(t),y-(d+edge)*cos(t),h+.024*cos(t+i*.094)-.029*sin(t)+.0031*sin(6*t+h)),.854
    wrap=wardrobe8.loft(a,"8 Binding",cloth,["Spine","RightArm"],
       [(1.266,.076,.075,-.21,.032),(1.291,.081,.09,-.208,.032),(1.312,.086,.101,-.207,.031),
        (1.318,.084,.094,-.209,.029),(1.33,.084,.097,-.207,.029),(1.349,.091,.101,-.197,.027),
        (1.363,.09,.101,-.191,.024),(1.371,.093,.109,-.189,.018),(1.383,.097,.111,-.18,.018),
        (1.396,.108,.116,-.177,.015),(1.399,.105,.111,-.174,.014),(1.409,.108,.114,-.166,.014),
        (1.42,.104,.098,-.161,.009),(1.43,.089,.099,-.154,.009),(1.449,.077,.07,-.147,.003),
        (1.453,.064,.056,-.139,.002),(1.457,.035,.044,-.126,.004)],panel,52,1,True)
    wrap.data.materials.append(mark)
    wrap.data.materials.append(binding)
    for f in wrap.data.polygons:
        i,j=divmod(f.index,52)
        if i in (2,6,13):f.material_index=1
        elif i in (3,4,5,9,10,14):f.material_index=2
    # Paint the stain into the gauze in the undeformed loom coordinates,
    # with the damp edge pulling farther down the warp than the weft.
    wet=wrap.data.attributes.new("Wicking",'FLOAT','POINT')
    rng=Random(513)
    for index,val in enumerate(wet.data):
        i,j=divmod(index,52)
        dx,dy=j-46+.38*sin(i),i-8.6
        radius=(dx/2.83)**2+(dy/3.63)**2
        val.value=exp(-radius*1.52)*rng.uniform(.641,1.195)
    for mat in (cloth,mark,binding):
        nt=mat.node_tree
        bs=next(o for o in nt.nodes if o.type=="BSDF_PRINCIPLED")
        socket=bs.inputs["Base Color"]
        attr=nt.nodes.new("ShaderNodeAttribute")
        attr.attribute_name="Wicking"
        mix=nt.nodes.new("ShaderNodeMixRGB")
        if socket.links: nt.links.new(socket.links[0].from_socket,mix.inputs[1])
        else: mix.inputs[1].default_value=socket.default_value
        mix.inputs[2].default_value=(.116,.011,.008,1.)
        nt.links.new(attr.outputs["Fac"],mix.inputs[0])
        nt.links.new(mix.outputs[0],socket)
    for ob in list(bpy.context.scene.objects):
        if ob.parent==a["arm"] and ob.name.startswith(("Patient band","Ward B")):
            for i in range(0,len(ob.data.vertices),32):
                row=list(ob.data.vertices)[i:i+32]
                center=sum((p.co for p in row),V())/len(row)
                for p in row:p.co=p.co.lerp(center,.108)
            ob.data.update()
        if ob.parent!=a["arm"] or ob.type!="MESH" or not ob.name.startswith((
            "Ward blouse","8 Binding","Sleeve","Binding","Collar","8 Neckband","Narrow piping","Neck","Piping",
            "V ","Bias piping","Placket","Pearl stud")):
            continue
        if ob.name.startswith(("Sleeve","Binding")):
            # Take the bell out of the open sleeve. Set the seam inside
            # the shoulder cap, and ease the cuff over the bending bicep.
            for i in range(0,len(ob.data.vertices),36):
                row=list(ob.data.vertices)[i:i+36]
                c=sum((p.co for p in row),V())/len(row)
                ax="Left" if c.x>0 else "Right"
                b=a["arm"].data.bones[ax+"Arm"]
                d=a["arm"].data.bones[ax+"ForeArm"].head_local-b.head_local
                t=(c-b.head_local).dot(d)/d.length_squared
                s=max(0.,min(1.,(t-.22)/.29))
                line=b.head_local+t*d
                for p in row:
                    p.co=p.co.lerp(c,.195*s)
                    p.co+=(line-c)*(.747*s)
                    p.co.x*=1.-.046*(1.-s)
                    p.co.z-=.014*(1.-s)/a["scale"]
        blocks=[ob.data.vertices] if ob.data.shape_keys is None else [key.data for key in ob.data.shape_keys.key_blocks]
        for block in blocks:
            for v in block:
                x,y,z=v.co*a["scale"]
                weight=exp(-((x+.157)/.112)**2-((y+.012)/.148)**2-((z-1.431)/.126)**2)
                if weight<.001:continue
                amount=.084+sin(37*x+19*z)*.012+.0052*cos(26*y)
                v.co.z+=weight*amount/a["scale"]
                v.co.y+=(y-.015)*.283*weight/a["scale"]
                v.co.x+=(x+.154)*.174*weight/a["scale"]
        ob.data.update()


def wheeze(s):
    slate(s,"vhs","The porter pulls his trolley sideways to let her through and follows the sound of her breathing along the rails.",
         [(1,"trolley rollers on alternate floor slabs"),(18,"small metallic squeal"),(32,"short cough"),(64,"rapid shoe falls"),
          (92,"rubber tyre knocks camera side"),(97,"fingers at collar"),(131,"palm brushes cotton"),(153,"laboured inhale"),(167,"clip against wall")])
    s["scan8"].update(wear=.79,strain=91,grab=165)
    act(s,12,"pain",[(1,.19),(31,.84),(48,.38),(92,.46),(116,.33),(145,.79),(167,.96)],
        [(1,.17,-.27),(22,.19,-.51),(54,-.46,-.22),(87,.31,-.23),(132,-.36,-.64),(160,.07,-.71)],
        outfit="ward",standing=True,tight_collar=True,footfall=True,cut="ponytail01",blink=[31,50,90,114,137,158],
        gripR=[(1,.166),(34,.253),(58,.324),(82,.25),(94,.083),(107,.176),(117,.216),(128,.14),(143,.271),(165,.167)])
    pose(s,"Head","y",[(1,6),(32,-11),(67,-18),(92,-29),(127,-12),(147,-29),(160,-21),(170,-13)])
    pose(s,"Spine","x",[(1,0),(31,6),(53,1),(87,-3),(133,3),(158,7),(170,9)])
    mark(s,[(1,(-.895,3.138,.622),(-.19,5.428,1.045)),
         (19,(-.99,3.017,.784),(.036,5.353,1.125)),(41,(-.926,2.861,1.233),(.071,4.866,1.198)),
         (64,(-.848,2.609,1.371),(.021,3.168,1.282)),(84,(-.991,1.429,1.37),(-.053,1.922,1.27)),
         (98,(-1.096,.427,1.322),(.062,1.059,1.277)),(116,(-1.086,.061,1.278),(.05,.666,1.31)),
         (133,(-1.108,-.136,1.271),(-.052,.529,1.323)),(142,(-1.123,-.162,1.211),(-.107,.41,1.214)),(155,(-1.164,-.211,1.129),(-.09,.311,1.19)),
         (166,(-1.163,-.232,1.164),(-.146,.17,1.184)),(170,(-1.177,-.363,1.144),(-.48,.113,1.17))],
       [(1,28),(27,33),(52,26),(74,23),(100,28),(129,33),(148,34),(170,33)],.0089,2.397,39)


def wheels(scene,n):
    import modern8_hall as hall
    courtyard()
    wheel=empty("8 Large wheel",(-.583,3.741,.326))
    ring("8 Tyre",(0,0,0),.303,.023,hall.rubber(),(1,0,0),wheel,52)
    ring("8 Steel push rim",(-.042,0,0),.272,.008,hall.steel(),(1,0,0),wheel,48)
    rod("8 Hub",(-.048,0,0),(.068,0,0),.031,hall.steel(),24,parent=wheel)
    for i in range(21):
        t=tau*i/21
        rod("8 Spoke",(.012,0,0),(0,.293*cos(t),.293*sin(t)),.0023,hall.steel(),8,parent=wheel)
        if i%3==0:
            rod("8 Bracket",(-.042,.272*cos(t),.272*sin(t)),(0,.297*cos(t),.297*sin(t)),.006,hall.steel(),parent=wheel)
    bracket=empty("8 Wheelchair post")
    rod("8 Wheel brace",(.058,0,0),(.058,-.323,.297),.017,hall.steel(),parent=bracket)
    rod("8 Wheel brace",(.058,0,0),(.058,.321,.297),.017,hall.steel(),parent=bracket)
    box("8 Chrome rail",(.054,.713,.052),(.056,0,.304),hall.steel(),parent=bracket)
    upholstery=wardrobe8.cloth("8 Vinyl",(.026,.058,.084),rough=.483,sheen=.062)
    box("8 Seat",(.432,.514,.052),(.264,.009,.221),upholstery,.021,parent=bracket)
    box("8 Back",(.416,.052,.419),(.26,-.221,.434),upholstery,.022,(-.074,0,0),bracket)
    for x in (.041,.466):
        rod("8 Leg",(x,-.215,.073),(x,-.248,.657),.014,hall.steel(),parent=bracket)
        rod("8 Grip",(x,-.235,.652),(x,-.426,.652),.019,hall.rubber(),parent=bracket)
        rod("8 Arm",(x,-.212,.442),(x,.226,.442),.018,hall.rubber(),parent=bracket)
        rod("8 Rest",(x,.217,.442),(x,.241,-.169),.012,hall.steel(),parent=bracket)
        rod("8 Frame",(x,.204,.054),(x,-.127,.054),.011,hall.steel(),parent=bracket)
        ring("8 Caster",(x,.241,-.257),.061,.011,hall.rubber(),(1,0,0),bracket)
        rod("8 Axle",(x-.019,.241,-.257),(x+.019,.241,-.257),.013,hall.steel(),parent=bracket)
        rod("8 Fork",(x,.241,-.257),(x,.241,-.156),.0081,hall.steel(),parent=bracket)
    ring("8 Distant rim",(.501,0,0),.303,.023,hall.rubber(),(1,0,0),bracket,44)
    box("8 Gusset",(.427,.03,.072),(.256,-.249,.614),hall.steel(),.009,parent=bracket)
    cloth=wardrobe8.cloth("8 Patient blanket",(.217,.191,.124),thread=.008)
    for i in range(3):
        box("8 Fold",(.354,.319,.048),(.258,.061,.274+.044*i),cloth,.023,(0,0,.015*i),bracket)
    travel=[(1,(-.605,3.708,.326)),(15,(-.729,3.822,.326)),(29,(-.916,3.996,.326)),(56,(-.991,4.193,.326)),
            (72,(-.999,4.212,.326)),(136,(-.998,4.226,.326))]
    key(bracket,"location",travel)
    key(wheel,"location",travel)
    key(wheel,"rotation_euler",[(f,((3.708-p[1])/.326,0,0)) for f,p in travel])
    hide("dm_pp_book","dm_pp_chain")
    for i in range(7):
        e=[49,31,27,63,32,16,19][i]
        tube(i,[(1,e),(167,e*.97)],(.948,.916,.813))
    light=aim(lamp("8 Door spill","AREA",(1.155,.961,1.413),(.319,.734,1.),25.,.617),(.093,.652,1.391))
    light.data.use_shadow=False
    exitlamp=lamp("8 Alarm","POINT",(-.935,.99,1.387),(1.,.437,.227),1.,.315)
    intensity(exitlamp,[(1,.2),(83,.75),(106,1.3),(145,3.7),(161,2.1)])
    face=aim(lamp("8 Side fill","AREA",(-.797,-.627,1.512),(1.,.801,.535),33.,1.083),(.02,.28,1.281))
    face.data.use_shadow=False
    intensity(face,[(1,27.),(63,44.),(89,81.),(110,47.),(144,41.),(161,36.)])
    beam=lamp("8 Trolley spot","POINT",(-.611,3.26,1.718),(.737,.826,1.),17.,.468)
    beam.data.use_shadow=False
    key(beam,"location",[(1,(-.63,3.421,1.783)),(45,(-.654,2.674,1.921)),(83,(-.704,1.046,1.757)),
                   (109,(-.72,.132,1.729)),(142,(-.727,-.246,1.522)),(167,(-.589,-.38,1.281))])
    intensity(beam,[(1,39.),(58,21.),(90,14.),(118,17.),(167,26.)])
    focus(scene,[(1,.637),(11,.793),(24,2.36),(43,2.03),(63,1.17),(77,.938),(107,1.087),(147,1.01),(170,.934)],5.41)
    exposure(scene,[(1,-.21),(56,-.22),(106,-.35),(144,-.195),(164,-.047),(170,-.696)])



def courtyard():
    # A view outside through windows on the opposite side of the same wing.
    # Real geometry gives parallax as the operator moves parallel to the sill.
    wall=bpy.data.objects["wall_right"]
    paint=wall.data.materials[0]
    wall.hide_render=True
    for y1,y2,z1,z2 in [(-4,-1.697,.9,2.7),(1.957,14,.9,2.7),(-1.697,1.957,.9,1.032),(-1.697,1.957,2.352,2.7)]:
        L.slab("8 Wall",1.3,1.35,y1,y2,z1,z2,paint)
    cream=M("8 Satin",(.294,.289,.231),rough=.471)
    stain=M("8 Old stain",(.134,.117,.096))
    smudge=M("8 Glass streak",(.294,.379,.387),rough=.228,alpha=.146)
    steel=M("8 Casement",(.068,.081,.087),metal=.714,rough=.32)
    box("8 Sill",(.246,3.711,.062),(1.24,.13,1.043),cream,.008)
    box("8 Soffit",(.183,3.714,.111),(1.266,.13,2.343),cream,.006)
    for i in range(5):
        y=-1.68+.904*i
        box("8 Upright",(.124,.067,1.319),(1.292,y,1.703),cream)
        box("8 Upright",(.123,.009,1.319),(1.301,y+.038,1.703),steel)
        if i==4:continue
        box("8 Glazing",(.006,.865,1.22),(1.336,y+.454,1.681),smudge)
        box("8 Crosspiece",(.092,.892,.056),(1.292,y+.451,1.887),cream)
        for j in range(5):
            box("8 Slat",(.074,.862,.007),(1.202,y+.452,2.252-j*.042),cream,.001,(.018*sin(j*.371+i),.263,0))
        rod("8 Pull",(1.161,y+.118,2.278),(1.161,y+.118,1.734),.0021,stain)
        sphere("8 Cord tip",(1.161,y+.118,1.73),.008,cream,(1,1,2.6))
    sky=M("8 Cloud bank",(.144,.257,.312),emit=(.421,.589,.767),emit_strength=2.16)
    brick=M("8 Old brick",(.113,.084,.062),rough=.818)
    limestone=M("8 Concrete",(.219,.226,.223))
    window=M("8 Night window",(.037,.049,.064),rough=.201)
    glow=M("8 East lamp",(.451,.226,.106),emit=(.858,.443,.211),emit_strength=1.7)
    sunshine=aim(lamp("8 Break in rain","AREA",(3.811,-4.04,10.38),(.768,.843,1.),10211.,12.,6.),(11.6,.45,1.21))
    sunshine.data.use_shadow=False
    box("8 Haze",(.5,180.,56.),(19,.13,2.),sky,0.)
    rng=Random(19)
    for i,(x,y,z,w) in enumerate([(9.,-9.,4.2,5.3),(13.,-1.7,6.4,7.6),(9.,7.,2.8,7.411),(16.,17.,3.,6.)]):
        box("8 Annex",(2.7,w,11.),(x,y,z-5.5),brick if i%2 else limestone,0.)
        box("8 Flashing",(2.977,w+.21,.166),(x,y,z),steel,0.)
        for j in range(4):
            for k in range(int(w/1.25)):
                b=y-.5*w+.756+k*1.22
                box("8 Bay",(.097,.743,1.167),(x-1.377,b,z-.943-j*2.2),glow if rng.random()<.18 else window,0.)
                box("8 Stringcourse",(.18,.856,.063),(x-1.419,b,z-1.538-j*2.2),limestone,0.)
                box("8 Mullion",(.064,.037,1.179),(x-1.442,b,z-.943-j*2.2),limestone,0.)
                box("8 Transom",(.066,.775,.056),(x-1.442,b,z-.692-j*2.2),limestone,0.)
        for j in range(3):
            h=rng.uniform(.429,1.51)
            rod("8 Stack",(x,y+j,z),(x,y+j,z+h),.132,steel)
            cylinder("8 Cap",.213,.083,(x,y+j,z+h),limestone,20)
    for i in range(3):
        wire("8 Power line",[(4.877,-16.,3.91+i*.26),(4.778,-1.,2.386+i*.213),(4.712,21.,4.717+i*.24)],.0091,steel)



def runner(s):
    slate(s,"vhs","A witness breaks into a run, nearly slipping on the wet floor as the man hits a spring door at the far end.",
        [(1,"single rubber sole and far corridor chatter"),(33,"steps accelerate"),(67,"loose bucket handle clanks"),
         (88,"water under shoes"),(121,"operator running short of breath"),(158,"sharp squeak turning"),
         (172,"palm on the door"),(178,"metal closer rattles")])
    s["scan8"].update(wear=.91,grab=172,strain=86)
    s.update(pos=[.15,3.713,0])
    act(s,12,"pain",[(1,.17),(36,.56),(88,.39),(132,.63),(173,.97)],shirt="driver",tuck=True,
        gripR=[(1,.19),(47,.51),(103,.62),(151,.34),(169,.13),(180,.24)])
    pose(s,"Head","y",[(1,-4),(55,5),(117,9),(144,26),(170,-4),(179,1)])
    pose(s,"Spine","x",[(1,0),(66,7),(143,9),(171,2)])
    s["reach"]=[dict(bone="RightForeArm",keys=[[1,[.331,3.561,.912],0.],[142,[.236,8.821,.96],0.],
        [155,[.349,9.702,1.137],.54],[166,[.873,9.921,1.191],.87],
        [173,[1.212,9.914,1.199],1.],[180,[1.602,9.903,1.213],1.]])]
    mark(s,[(1,(-.581,.823,1.371),(.086,3.761,1.188)),(29,(-.467,.956,1.444),(.152,3.961,1.126)),
        (55,(-.224,1.546,1.423),(.174,4.67,1.102)),(83,(.235,2.456,1.264),(.108,5.634,1.016)),
        (107,(.271,3.455,1.579),(.109,6.739,1.261)),(137,(-.176,4.839,1.55),(.093,8.216,1.254)),
        (154,(-.273,5.816,1.376),(.097,9.162,1.103)),(173,(-.393,6.771,1.357),(.676,10.028,1.196)),
        (180,(-.418,7.291,1.501),(1.082,10.009,1.193))],
       [(1,36),(48,37),(84,33),(106,35),(141,39),(167,45),(180,48)],.0142,3.04,43)


def dash(scene,a,n):
    import modern8_hall as hall
    door=hall.leaf(3,(1.261,9.534,.02),[(1,0.),(170,0.),(173,-7.),(177,-26.),(180,-48.)])
    notice=bpy.data.objects.get("door_sign")
    if notice:
        notice.parent=door
        notice.location=(-.033,.466,1.62)
    # A real turn. Redistribute the length of the last three strides over
    # an arc, keeping the forward speed and the original lateral foot sway.
    path=a["bp"]["Hips"]
    root=a["root"]
    origin=root.location.copy()
    r=.907
    corner=9.127
    for frame,hip in enumerate(path,1):
        length=max(0.,hip.y-corner)
        bend=min(pi/2,length/r)
        pivot=V((hip.x+r*(1.-cos(bend))+max(0.,length-r*pi/2),min(hip.y,corner)+r*sin(bend),hip.z))
        twist=Matrix.Rotation(-bend,3,'Z')
        root.rotation_euler.z=pi-bend
        root.location=pivot+twist@(origin-hip)
        root.keyframe_insert("location",frame=frame)
        root.keyframe_insert("rotation_euler",frame=frame)
    room=M("8 White tile",tex="tile_mint.png",rough=.292,tile=.63)
    for name in ("wall_right_low","wall_right","rail_r","dm_bumper.001","dm_skirt.001"):
        old=bpy.data.objects.get(name)
        if old is None:continue
        old.hide_render=True
        x,y,z=old.location
        dx,dy,dz=old.dimensions
        if dy<dx:dx,dy=dy,dx
        material=old.data.materials[0]
        for y0,y1 in [(-4.,9.53),(10.475,14.)]:
            box("8 Continuation",(dx,y1-y0,dz),(x,.5*(y0+y1),z),material,0.)
        if name=="wall_right":
            box("8 Lintel",(.05,.953,.653),(1.325,10.,2.375),material,0.)
    for y in (8.81,11.161):
        box("8 Lobby",(3.2,.06,2.625),(2.862,y,1.313),room,0.)
    box("8 Return",(.05,2.463,2.625),(4.437,10.,1.313),room,0.)
    box("8 Floor",(3.2,2.454,.06),(2.889,10.,-.029),room,0.)
    ivory=M("8 Enamel",(.426,.41,.373),rough=.358)
    navy=M("8 Blue lettering",(.017,.046,.094))
    box("8 Sign",(.052,.435,.166),(1.247,9.739,2.167),navy)
    print_on("8 Sign letters","RESTROOM",(1.218,9.74,2.168),.066,ivory,(90,0,-90))
    box("8 Sign edge",(.592,.053,.201),(.994,9.571,2.171),navy)
    print_on("8 Sign letters","RESTROOM    > ",(.994,9.542,2.171),.067,ivory)
    lamp("8 Lobby lamp","POINT",(2.284,10.429,2.13),(.426,.748,1.),58.,.34)
    # A discarded pail with its zinc handle ringing against the rim.
    yellow=M("8 Mop yellow",(.483,.232,.031),rough=.277)
    pail=empty("8 Pail",(-.687,5.644,.153))
    pail.rotation_euler=(.084,1.472,.362)
    rod("8 Plastic",(.0,0,-.141),(0,0,.142),.109,yellow,32,.152,pail)
    rod("8 Interior",(0,0,.141),(0,0,.144),.143,hall.rubber(),32,parent=pail)
    ring("8 Lip",(0,0,.142),.152,.009,yellow,parent=pail)
    handle=empty("8 Handle",(0,0,.092))
    handle.parent=pail
    wire("8 Handle",[(-.15*cos(pi*k/16.),0.,.172*sin(pi*k/16.)) for k in range(17)],.0035,hall.steel(),handle)
    key(handle,"rotation_euler",[(1,(.6,0,0)),(59,(.6,0,0)),(67,(1.9,0,0)),(70,(1.61,0,0)),(74,(1.87,0,0)),(89,(1.84,0,0))])
    scuffs(48)
    wet=M("8 Fresh spill",(.106,.146,.141),rough=.131,spec=.63,alpha=.597)
    rng=Random(209)
    pts=[(-.269,5.764,.002)]
    faces=[]
    for j in range(128):
        theta=tau*j/128.
        edge=.92+.11*sin(theta*6.)+.17*sin(theta*3.)+.048*cos(17*theta)+.022*sin(41*theta)
        pts.append((-.269+.461*edge*cos(theta),5.764+1.01*edge*sin(theta),.0017))
        faces.append((0,j+1,(j+1)%128+1))
    H.mesh_from("8 Puddle",pts,faces,wet,True)
    for i in range(27):
        x=rng.gauss(-.27,.302)
        y=rng.gauss(5.723,.536)
        sphere("8 Wet patch",(x,y,.00052),rng.uniform(.008,.026),wet,(1.082,1.467,.054))
    for i in range(8):
        x=.051+(.107 if i%2 else -.107)
        pad=sphere("8 Wet heel",(x,5.85+i*.364,.00131),.057,wet,(.081,1.48,.021))
        f=84+i*7
        key(pad,"scale",[(1,(.001,)*3),(f-2,(.001,)*3),(f,(.93,1.92,.029))])
    for i in range(7):
        e=[28,46,49,76,35,41,58][i]
        tube(i,[(1,e),(179,e*.946)],(.841,.93,.734))
    focus(scene,[(1,3.008),(68,3.106),(104,3.741),(130,3.417),(150,3.51),(178,3.481)],6.119)
    exposure(scene,[(1,-.284),(49,-.211),(96,-.37),(121,-.142),(171,-.028),(180,-.336)])



def bite(s):
    slate(s,"vhs","The night porter lets a friend film his bitten wrist, then loses his balance as someone else appears where the phone is still swinging.",
          [(1,"loose lead taps the metal phone shelf"),(19,"gauze pulls tight"),(33,"sudden intake of breath"),
           (49,"sharp step, body lunges away"),(65,"bare palm against bandage"),
           (112,"shoes behind the subject"),(125,"operator backs into rail"),(158,"groan against sleeves"),
           (187,"nearest bulb fails"),(204,"a breath on the microphone")])
    s["scan8"].update(strain=124,grab=128,loss=207,wear=1.07)
    s["set_opts"].update(lit=[0,1,2,3,4,5],dead=[],flicker={})
    act(s,14,"fear",[(1,.24),(31,.57),(48,.91),(82,.87),(114,.64),(126,.94),(164,.79),(199,.94)],
        [(1,-.41,-.79),(32,.04,-.76),(44,.37,.22),(58,-.17,-.67),(98,.43,-.72),(137,.19,.71),(183,.64,.17)],
        shirt="linen",rolled=["Left"],long_tail=True,blink=[9,29,51,74,122,139,153,167,184,201],
        gripR=[(1,.17),(44,.14),(58,.51),(69,.68),(104,.51),(125,.21),(155,.35),(206,.46)],
        gripL=[(1,.18),(37,.26),(53,.61),(75,.68),(104,.43),(121,.28),(185,.43)])
    act(s["extras"][0],3,"anger",[(1,.43),(112,.81),(179,.33)],[(1,.07,-.25),(143,-.26,-.12)],
        outfit="ward",cut="bob02",standing=True,tight_collar=True,footfall=True,lod="support")
    pose(s["extras"][0],"Head","z",[(1,19),(101,-17),(113,-6),(185,-11),(210,17)])
    mark(s,[(1,(.998,.329,1.072),(.384,.731,.904)),
           (27,(.949,.31,1.084),(.392,.764,1.005)),
           (47,(.923,.258,1.141),(.34,.718,1.061)),
           (64,(.961,.056,1.373),(.261,1.061,1.277)),
           (88,(.996,.021,1.514),(.391,1.08,1.311)),
           (115,(.981,-.085,1.432),(.298,1.192,1.298)),
           (129,(.553,-.482,1.591),(.18,1.161,1.368)),
           (154,(-.174,-.921,1.471),(.051,1.21,1.238)),
           (184,(-.66,-1.041,1.392),(.037,1.056,1.319)),
           (209,(-.799,-.966,1.401),(.047,1.119,1.356))],
        [(1,58),(28,61),(47,49),(62,32),(89,36),(118,34),(134,29),(164,41),(185,44),(210,56)],
          .0056,2.52,83)


def night_desk(scene,n):
    import modern8_hall as hall
    phone(n)
    scuffs(38)
    hall.leaf(0,(-1.244,.535,.013),[(1,6),(45,14),(81,25),(122,12),(159,23),(210,26)],True)
    # Emergency linen cart abandoned on its side. The rail lies across the
    # witness's route, entering the bottom of the frame on the retreat.
    chrome=hall.steel()
    wire("8 Crash bar",[(-1.151,-.491,.008),(-1.149,-.492,.72),(-1.146,-.477,.91),
          (-.939,-.439,.918),(-.737,-.381,.899),(-.664,-.334,.724),(-.659,-.336,.01)],.019,chrome)
    for i in (-1,1):
        y=-.413+i*.246
        rod("8 Guard",(-1.179,y,.76),(-.96,y,.76),.013,chrome)
    textile=wardrobe8.cloth("8 Stranded coat",(.137,.126,.084))
    fold=ruffle("8 Abandoned coat",-.892,-.458,.929,.346,.604,textile,5,.017,.072,2)
    fold.rotation_euler.z=.24
    for i in range(7):
        e=[16,24,9,31,12,4,.01][i]
        tube(i,[(1,e),(49,e*.91),(61,e*.47),(77,e*.74),(129,e*.64),(185,e),(189,e*(.08 if i in (1,2) else .5))],
            (.568,.91,.806))
    keylight=aim(lamp("8 Night desk","AREA",(.888,-.072,1.637),(1.,.52,.268),16.,.451),(.114,.922,1.053))
    keylight.data.use_shadow=False
    intensity(keylight,[(1,9.),(31,11.),(58,21.),(118,18.),(154,12.),(193,10.)])
    glow=lamp("8 Phone glow","POINT",(.739,3.326,1.371),(.216,.553,1.),8.1,.314)
    glow.data.use_shadow=False
    intensity(glow,[(1,4.),(96,7.),(134,19.),(205,23.)])
    focus(scene,[(1,.711),(23,.703),(42,.743),(62,1.22),(91,1.29),(124,1.43),
                 (139,1.98),(164,2.35),(183,2.19),(206,2.144)],5.48)
    exposure(scene,[(1,-.354),(37,-.38),(64,-.21),(126,-.23),(152,.01),(194,.14),(210,.32)])


def bracelet(a):
    import cast8 as cast
    import cast_geo8 as geo
    import numpy as np
    cuff=wardrobe8.cloth("8 Field dressing",(.417,.367,.241),(.642,.618,.456),thread=.003)
    trim=wardrobe8.cloth("8 Binding",(.278,.217,.136),thread=.004)
    e=cast.rest(a,"LeftForeArm")
    w=cast.rest(a,"LeftHand")
    basis=geo.basis(w-e,(0,-1,.13))
    def roll(i,row,t):
        d,r=row
        wrinkle=.00077*sin(14*t+325*d)+.0017*cos(6*t+111*d)
        return w+basis@np.array([d+.005*sin(t+18*d),(r+wrinkle)*1.14*cos(t),(r+wrinkle)*sin(t)]),0.
    cloth=wardrobe8.loft(a,"8 Linen strip",cuff,["LeftForeArm"],
          [(-.139,.044),(-.137,.047),(-.131,.046),(-.122,.045),(-.111,.043),(-.104,.046),(-.099,.044),
           (-.088,.044),(-.083,.041),(-.076,.042),(-.073,.043),(-.064,.041),(-.057,.038),
           (-.049,.038),(-.043,.036),(-.039,.038),(-.032,.035),(-.027,.036),
           (-.021,.036),(-.018,.037),(-.011,.035),(-.006,.032),(-.006,.023)],roll,128,1,False)
    cloth.data.materials.append(trim)
    rng=Random(883)
    for poly in cloth.data.polygons:
        i,j=divmod(poly.index,128)
        if i in (1,5,9,15,20): poly.material_index=1
    marks=cloth.data.attributes.new("Welt",'FLOAT','POINT')
    for index,val in enumerate(marks.data):
        i,j=divmod(index,128)
        j*=52/128
        x=min([j-c for c in [2,19,37,54]],key=abs)*.838
        y=(i-7.93)*.937+.27*cos(1.06*j)
        t=np.arctan2(x,y)
        r=sqrt(x*x+y*y)
        tooth=(.48+.51*cos(t*12.+.27*sin(3.*t)))
        target=3.84+.21*sin(3*t)+.26*cos(5*t)
        stain=exp(-((target-r)/1.87)**2)*(.38+tooth*.44)
        stain+=.81*exp(-((target-r)/.943)**2)*tooth
        stain+=.45*exp(-((r-3.8)/.83)**2)*abs(sin(t))**3
        stain+=.18*exp(-((target-r)/3.72)**2)
        val.value=stain*rng.uniform(.71,1.31)
    for mat in (cuff,trim):
        nt=mat.node_tree
        bs=next(o for o in nt.nodes if o.type=="BSDF_PRINCIPLED")
        socket=bs.inputs["Base Color"]
        attr=nt.nodes.new("ShaderNodeAttribute")
        attr.attribute_name="Welt"
        mix=nt.nodes.new("ShaderNodeMixRGB")
        nt.links.new(socket.links[0].from_socket,mix.inputs[1])
        mix.inputs[2].default_value=(.084,.009,.007,1.)
        nt.links.new(attr.outputs["Fac"],mix.inputs[0])
        nt.links.new(mix.outputs[0],socket)
    band=empty("8 Unravelling end")
    fasten(band,skin_frames(a,"LeftForeArm"),w+basis@np.array([-.078,-.009,.042]))
    loose=ruffle("8 Loose strip",0,0,0,.039,.073,cuff,3,.002,.021)
    loose.parent=band
    key(loose,"rotation_euler",[(1,(.18,.03,.41)),(33,(.44,.063,.22)),(53,(.59,-.533,.16)),
             (65,(.07,-.941,.08)),(94,(-.128,-.93,.204)),(119,(-.17,-.914,.328)),
             (134,(-.616,.113,.319)),(181,(-.573,.218,.281)),(210,(-.28,.159,.23))])


def crowd(s):
    slate(s,"vhs","The camera starts low between a runaway cart and the crash rail, then tilts up into the first reaching hand.",
        [(1,"low trolley rumble and distant shouting"),(37,"loose right caster catches"),(58,"shuffling slap against rail"),
         (89,"an answering groan farther away"),(108,"lamp starter gives up"),(142,"the operator steps back"),
         (172,"close wheeze"),(189,"hand on camera housing"),(195,"strap against floor, signal drops")])
    s["scan8"].update(grab=190,loss=195,strain=105,wear=1.13)
    s["set_opts"].update(dead=[],lit=[0,1,2,3,4,5],flicker={})
    for j,c in enumerate([s,*s["extras"]]):
        c.update(char="gown",glb="gown_lib0.glb")
        style=dict(outfit="ward",standing=True,footfall=True) if j<=1 else dict(hands=False)
        if j>=2:style.update(lod="support")
        act(c,[7,4,17,9,13][j],["anger","dread","fear","weak","pain"][j],
            [(1,.45),(37,.65),(82,.43),(123,.66),(167,.88),(186,.94)],
            [(1,.037,-.415),(39,-.347,.361),(85,.251,-.061),(121,-.414,.08),(186,.09,-.118)],
            cut=["bob02","afro01","ponytail01","braid01","bob02"][j],tight_collar=True,
            blink=[28+j,91+j*4,146-j,173+j*2],gripR=[(1,.46),(61,.81),(113,.57),(165,.41),(185,.19),(194,.62)],**style)
        if j:
            c["clips"][0]["hold"]=[0,4,13,8,15][j]
            c["clips"][1]["speed"]=[0,.453,.415,.381,.493][j]
            c["yaw"]=[0,2,-4,1,5][j]
        pose(c,"Head","x",[(1,13-j*2),(42,4+j),(86,-3),(137,9+j),(174,2),(196,-7)])
        pose(c,"Head","z",[(1,11*j-22),(42,16-9*j),(96,-12+j*5),(149,11-j*9),(186,5)])
    s["reach"]=[dict(bone="RightForeArm",keys=[[1,[-.811,.692,1.21],0],[158,[-.771,.694,1.092],0.],
        [171,[-.697,.461,1.102],.62],[182,[-.603,.137,1.147],.93],
        [190,[-.594,-.039,1.244],1.],[194,[-.578,-.118,1.183],1.],[199,[-.543,-.221,1.055],1.]])]
    mark(s,[(1,(.599,.588,.696),(-.015,3.83,1.067)),(32,(.476,.511,.743),(-.104,3.498,1.136)),
           (51,(.191,.491,.821),(-.219,3.082,1.247)),(83,(-.089,.258,.89),(-.09,2.773,1.271)),
           (102,(-.157,.171,.966),(-.064,2.385,1.28)),(131,(-.283,.148,1.073),(-.196,1.952,1.229)),
           (152,(-.481,.046,1.166),(-.371,1.456,1.297)),(175,(-.566,-.078,1.186),(-.456,.762,1.373)),
           (189,(-.594,-.165,1.204),(-.551,.435,1.356)),(194,(-.609,-.18,1.173),(-.562,.313,1.327)),
           (200,(-.918,-.443,.681),(-.46,.36,1.419))],
         [(1,31),(51,28),(107,24),(152,23),(173,22),(192,20),(200,21)],.0067,1.726,85)


def rush(scene,n):
    import modern8_hall as hall
    scene.camera.data.clip_start=.013
    scuffs(11)
    phone(n)
    cart,wh=hall.cart((.858,1.838,0),-.033,2)
    hall.move_cart(cart,wh,[(1,(.898,1.794,.001),-.084),(29,(.931,1.182,.001),-.039),
                      (37,(.916,.884,.013),.032),(42,(.916,.764,.001),.106),
                      (61,(.912,.278,.001),.09),(96,(.905,-.364,.001),-.123),
                      (151,(.926,-.936,.001),-.116),(193,(.915,-1.106,.001),-.106)])
    hall.leaf(0,(-1.253,.532,.023),[(1,11),(47,23),(89,17),(143,14),(184,16),(199,11)],True)
    for k in range(7):
        e=[17,24,29,51,23,10,2][k]
        end=e*(.24 if k<4 else .79)
        tube(k,[(1,e),(31,e*.81),(54,e*.96),(102,e*.77),(109,end),(189,end*.76)],
             (.536,.767,1.) if k%2 else (.74,.972,.868))
    red=lamp("8 Alarm","POINT",(-.948,2.27,1.483),(1.,.096,.045),26.,.306)
    red.data.use_shadow=False
    intensity(red,[(1,7.),(29,19.),(67,9.),(101,5.),(115,21.),(159,19.),(192,7.)])
    light=aim(lamp("8 Rig","AREA",(-.638,-.496,1.452),(1.,.706,.408),12.,.359),(-.321,1.01,1.33))
    light.data.use_shadow=False
    intensity(light,[(1,19.),(68,24.),(109,21.),(162,14.),(178,12.),(189,5.),(197,.06)])
    focus(scene,[(1,1.33),(17,2.787),(54,2.243),(81,1.771),(123,1.414),
                 (152,1.11),(178,.82),(189,.612),(194,.334),(200,.271)],4.93)
    exposure(scene,[(1,-.25),(37,-.41),(94,-.21),(116,.16),(149,.23),(185,-.267),(198,-.64)])


def shoulder_blend(a):
    """Fit the neck and armhole of the short-sleeved running uniform."""
    from modern8_bed import collar_fit
    collar_fit(a)
    stand=next(ob for ob in a["arm"].children if ob.name.startswith("8 Neckband"))
    for p in stand.data.vertices:
        height=p.co.z*a["scale"]
        t=max(0.,min(1.,(height-1.406)/.053))
        p.co.z+=.024*t/a["scale"]
        p.co.x*=1.+.041*t
    stand.data.update()
    for ob in list(a["arm"].children):
        if ob.type!="MESH" or not ob.name.startswith("Forearm"):continue
        side="Right" if ob.name.endswith(".001") else "Left"
        arm=a["arm"].data.bones
        c=arm[side+"Arm"].head_local
        v=arm[side+"ForeArm"].head_local-c
        for p in ob.data.vertices:
            t=(p.co-c).dot(v)/v.length_squared
            fit=max(0.,min(1.,(.71-t)/.199))
            if fit:p.co=p.co.lerp(c+t*v,.221*fit)
        ob.data.update()


def winded(a,n):
    from modern8_contact import plant
    # Keep the rhythm in the stride but reduce the backward swing behind
    # the ribs. After the phone she draws her hand to the collar instead.
    keys=[(1,0.),(79,0.),(86,.26),(91,.741),(97,.998),(105,1.),
          (122,1.),(129,.926),(135,.591),(142,.077),(149,0.)]
    palms=[]
    for side,sign in (("Left",1.),("Right",-1.)):
        wristpath=[]
        elbowpath=[]
        for j in range(n):
            f=j+1
            arm=a["bp"][side+"Arm"][j]
            elbow=a["bp"][side+"ForeArm"][j]
            wrist=a["bp"][side+"Hand"][j]
            swing=max(0.,atan2(elbow.y-arm.y,arm.z-elbow.z)-.19)
            load=H.keyed([(1,.23),(31,.318),(52,.49),(65,.667),(112,.638),(127,.273),(151,0.)],f)
            q=Quaternion(V((1.,0.,0.)),-swing*load)
            elbow=arm+q@(elbow-arm)
            wrist=arm+q@(wrist-arm)
            if side=="Right":
                strength=H.keyed(keys,f)
                neck=a["bp"]["neck"][j]
                across=(a["bp"]["LeftArm"][j]-arm).normalized()
                behind=(neck-a["bp"]["Spine02"][j]).cross(across).normalized()
                up=across.cross(behind)
                turn=Matrix((across,behind,up)).transposed().to_quaternion()
                slope=H.keyed([(1,-.446),(97,-.68),(111,-.796),(129,-.586),(135,-.182),(145,.62)],f)
                palm=turn@Quaternion(V((0.,1.,0.)),slope)@Quaternion(V((1.,0.,0.)),1.57)
                palms.append(palm)
                placement=neck+turn@V((-.034,-.161,-.103+.011*cos(j*.21)))
                target=placement-palm@V((.079,0.,0.))
                wrist=wrist.lerp(target,strength)
                # Withdraw forward before the hand descends. Account for
                # the collar seam and the flare at the waist.
                wrist.y-=H.keyed([(1,0.),(95,0.),(98,.005),(103,.011),
                                   (114,.01),(124,.004),(127,.008),(129,.019),
                                   (131,.043),(133,.03),(135,.009),(138,0.)],f)
                elbow=elbow.lerp(arm+turn@V((-.147,-.051,-.29)),strength)
            wristpath.append((f,tuple(wrist),1.))
            elbowpath.append((f,tuple(elbow)))
        plant(a,side,wristpath,elbowpath)
    target=empty("8 Pressing hand")
    target.rotation_mode="QUATERNION"
    p=a["arm"].pose.bones["RightHand"].constraints.new("COPY_ROTATION")
    p.owner_space=p.target_space="WORLD"
    p.target=target
    key(p,"influence",keys)
    for j,m in enumerate(glove_space(a)):
        q=palms[j]@m.to_quaternion().inverted()@a["mats"]["RightHand"][j].to_quaternion()
        if q.dot(target.rotation_quaternion)<0:q.negate()
        target.rotation_quaternion=q
        target.keyframe_insert("rotation_quaternion",frame=j+1)

