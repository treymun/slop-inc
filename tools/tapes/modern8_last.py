"""Sunday breakfast, November. No operator. An answering machine takes
one more message in the empty kitchen, a small bird lifts from an open
sash and the mechanism runs out of tape.
"""
from modern8_bed import *


def prepare(tid,s):
    slate(s,"vhs","Camcorder left running facing the last breakfast. Light reaches the empty chair as a bird lands on the sill. The answer machine fills, the tape tears at 169, field blue at 178, no signal 184.",
       [(1,"electrical hiss from portable television and a slow clock"),
        (13,"distant bird call through open window"),(32,"old refrigerator compressor stops"),
        (44,"telephone ring"),(53,"telephone ring"),(66,"one sparrow lands with two taps"),
        (78,"second pair of rings"),(87,"ring"),(98,"bird sings three notes"),
        (108,"one more ring"),(117,"ring"),(124,"answerphone takes the line, relay"),
        (130,"brief answerphone beep"),(137,"empty line, no caller"),(144,"flutter at the sill"),
        (151,"last recorder key drops"),(158,"dry hiss and birds in street"),
        (169,"video instability, stretched bird call"),(178,"hard stop to blue, mechanical click"),
        (184,"cut completely to silence")])
    s["scan8"].update(wear=1.231,pickup=.967,unravel=169,loss=184)
    s.update(props={},fx={},ambient_scale=.137,light_scale=.413,
       set_opts=dict(sun_e=6.73,sun_from=11,az0=14.,az1=11.,el0=6.,el1=17.,table=(-.643,-.414)))
    mark(s,[(1,(.383,-2.244,1.201),(-.637,.373,1.069)),
         (124,(.383,-2.244,1.201),(-.637,.373,1.069)),
         (169,(.383,-2.244,1.201),(-.635,.367,1.043)),
         (178,(.383,-2.244,1.201),(-.633,.367,1.03))],30,.0,-.911,937)


def end_of_tape(scene):
    # Optical channel lost; the reconstruction stage contributes the
    # tracking tear independently. Blue starts here, on the native plate.
    mat,nt,out=H.node_mat("8 No picture")
    em=nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value=(.0007,.0064,.291,1.)
    nt.links.new(em.outputs[0],out.inputs["Surface"])
    blue=box("8 Blue",(.334,.334,.011),(.0,.0,-.204),mat,0.,parent=scene.camera)
    key(blue,"hide_render",[(1,True),(177,True),(178,False)])


def machine():
    base=empty("8 Answerphone",(-.383,-.679,.762))
    base.rotation_euler.z=.229
    dark=M("8 Resin",(.043,.049,.059),rough=.531)
    black=rubber()
    cream=M("8 ABS",(.587,.571,.486),rough=.451)
    ink=M("8 Print",(.151,.084,.071),rough=.671)
    red=M("8 Pilot",(.431,.016,.007),emit=(1.,.014,.003),emit_strength=.116)
    panel=M("8 Counter",(.297,.011,.008),emit=(1.,.066,.009),emit_strength=2.747)
    box("8 Telephone",(.341,.214,.07),(.0,.0,.038),dark,.023,parent=base)
    box("8 Hatch",(.328,.204,.014),(.0,.0,.074),black,.006,parent=base)
    box("8 Fascia",(.327,.079,.051),(.0,-.084,.061),dark,.009,(49,0,0),base)
    box("8 LED",(.104,.057,.007),(.069,-.104,.089),black,.003,(49,0,0),base)
    for j in range(5):
        box("8 Key",(.027,.041,.021),(-.133+.03*j,-.083,.078),
            cream if j!=1 else ink,.002,(49,0,0),base)
    for j in range(17):
        box("8 Grille",(.003,.127,.006),(.04+j*.006,.035,.083),dark,.001,parent=base)
    for t in ("29","30","FULL"):
        label=print_on("8 Digits",t,(.069,-.118,.083),.042 if t!="FULL" else .027,panel,(49,0,0),base)
        on={"29":1,"30":124,"FULL":151}[t]
        off={"29":124,"30":151,"FULL":212}[t]
        key(label,"hide_render",[(on-1,True),(on,False),(off,True)])
    box("8 Light",(.023,.023,.014),(.141,-.105,.077),red,.004,(49,0,0),base)
    pulses=[(1,.27),(27,1.),(33,.263)]+[(f+e,z)for f in (44,53,78,87,108,117,124,151,163)
         for e,z in ((-1,.146),(0,7.3),(4,4.9),(5,.616))]
    glow(red,pulses)
    light=lamp("8 Pilot","POINT",(.145,-.144,.114),(1.,.031,.019),.067,.021)
    light.parent=base
    light.data.use_shadow=False
    intensity(light,[(f,z*.017)for f,z in pulses])
    rod("8 Base",(-.096,-.031,.119),(-.096,.113,.119),.021,cream,19,parent=base)
    for y in (-.029,.096):
        box("8 Receiver",(.076,.069,.058),(-.096,y,.113),cream,.017,parent=base)
    wire("8 Cord",[(-.096,-.027,.104),(-.191,-.046,.071),(-.214,.066,.009),
             (-.112,.241,.014),(.143,.182,.013),(.191,.079,.027),(.151,.037,.044)],
             .004,black,base)
    wire("8 Lead",[(-.03,.094,.009),(.237,.041,.007),(.316,.017,-.021),
             (.321,-.218,-.746),(.514,-.44,-.751)],.005,black,base)



def visitor():
    # A small thrush outside the window. Rigid toe contact on two hops,
    # articulated primaries with delayed spread on the upstroke.
    brown=W.cloth("8 Umber",(.112,.047,.017),(.193,.124,.067),thread=.003)
    cream=W.cloth("8 Breast",(.513,.379,.217),thread=.0014)
    dark=M("8 Primary",(.036,.024,.017),rough=.694)
    black=M("8 Eye",(.009,.007,.003),rough=.134)
    brass=M("8 Beak",(.564,.247,.047),rough=.581)
    bird=empty("8 Thrush")
    bird.scale=(1.39,1.39,1.39)
    body=empty("8 Chest",(.0,.0,.081))
    body.parent=bird
    sphere("8 Body",(.0,.0,.0),.056,brown,(1.537,.823,.914),body)
    sphere("8 Breast",(.033,.0,-.017),.044,cream,(1.131,.96,.876),body)
    for j in range(3):
        tail=sphere("8 Tail",(-.102,.015*(j-1),-.007),.014,dark,(5.216,.769,.415),body)
        tail.rotation_euler=(.0,-.164,.104*(j-1))
    head=empty("8 Head",(.061,.0,.026))
    head.parent=body
    sphere("8 Cheek",(.0,.0,.01),.038,brown,(1.,.96,1.),head)
    rod("8 Beak",(.031,.0,.009),(.076,.0,.001),.013,brass,12,.001,head)
    jaw=empty("8 Jaw",(.032,.0,.004))
    jaw.parent=head
    rod("8 Jaw",(.0,.0,.0),(.039,.0,-.004),.009,brass,11,.001,jaw)
    key(jaw,"rotation_euler",[(1,(.0,.0,.0))]+[(f+d,(.0,v,.0)) for f in (97,103,108)
          for d,v in ((0,.0),(1,.247),(3,.0))])
    for sign in (-1,1):
        sphere("8 Eye",(.012,.032*sign,.016),.006,black,parent=head)
        rod("8 Leg",(.0,.017*sign,.008),(-.014,.027*sign,.074),.0037,brass,8,parent=bird)
        for i in (-1,0,1):
            wire("8 Foot",[(.0,.017*sign,.014),(.004,.017*sign,.004),
                 (.028,.017*sign+.009*i,.001)],.0021,brass,bird)
        wing=empty("8 Wing",(.009,.029*sign,.023))
        wing.parent=body
        sphere("8 Covert",(-.026,.044*sign,.0),.022,brown,(1.48,2.329,.761),wing)
        for i in range(8):
            p=sphere("8 Flight",(-.071+.009*i,(.066+i*.011)*sign,-.003*i/8),
                              .018,dark if i<6 else brown,(4.131,.716,.341),wing)
            p.rotation_euler.z=(-.217-i*.111)*sign
        frames=[]
        for f in range(53,163):
            folded=H.keyed([(1,.0),(65,.0),(69,.91),(71,1.),(140,1.),(145,.17),(147,.0)],f)
            theta=sign*(1.18*sin(1.041*f)*(1.-folded)-.117*folded)
            frames.append((f,(theta,-.16*folded,sign*1.08*folded)))
        key(wing,"rotation_euler",frames)
    key(body,"rotation_euler",[(f,(.0,r,.0))for f,r in
          ((55,-.139),(63,-.471),(68,.04),(72,-.341),(78,-.219),(84,-.537),
          (89,-.191),(96,-.477),(106,-.529),(112,-.107),(123,-.281),
          (130,.17),(136,-.09),(142,-.729),(150,-.31))])
    key(head,"rotation_euler",[(f,(0.,pitch,yaw))for f,pitch,yaw in
          ((58,-.14,-.037),(67,.161,.1),(73,-.114,-.731),(78,.19,-1.173),
           (84,.036,-1.191),(91,.23,-.096),(102,-.267,-.147),(114,.091,.094),
           (117,.111,-.746),(128,.474,-.963),(132,.117,-.733),(139,-.133,-.074))])
    key(bird,"location",[(1,(-1.333,2.513,1.967)),(52,(-1.211,2.41,1.811)),
          (59,(-.761,2.253,1.367)),(66,(-.463,1.868,1.179)),(77,(-.463,1.868,1.179)),
          (80,(-.411,1.877,1.261)),(83,(-.367,1.87,1.179)),(137,(-.367,1.87,1.179)),
          (141,(-.241,1.913,1.19)),(145,(-.117,2.061,1.319)),
          (151,(.207,2.171,1.661)),(159,(.801,2.41,2.167))])
    key(bird,"rotation_euler",[(1,(.0,.0,-.419)),(68,(.0,.0,-.137)),(83,(.0,.0,-.296)),
          (139,(.0,.0,-.117)),(148,(.0,.0,.28))])



def breakfast():
    hide("ev_cbowl","ev_cmilk","ev_spoon","ev_cereal","ev_milk","ev_keys","ev_glasses",
         "dm_kphone","dm_fruit","fruitbowl","tap","kwin_sill","ev_kglass","dm_mug",
         "chair_","dm_table","dm_banana")
    black=rubber()
    wood=M("8 Birch",(.387,.223,.114),tex="wood_light.png",tile=.19,rough=.423)
    pale=M("8 Chair paint",(.497,.373,.203),rough=.591)
    plate=M("8 Cup",(.371,.031,.023),rough=.19)
    white=M("8 Milk",(.751,.727,.611),rough=.371)
    salt=M("8 Plate",(.417,.51,.513),rough=.167)
    steel_m=steel()
    # A breakfast laid for two. Only one cup has been used.
    for idx,(x,y,yaw) in enumerate(((-.921,-.584,-.3),(-.594,-.184,2.31))):
        p=empty("8 Place",(x,y,.761))
        p.rotation_euler.z=yaw
        dish=rail("8 Bowl",[(0.,0.,z,r,r) for z,r in
          ((.0,.017),(.0,.051),(.003,.056),(.007,.053),(.011,.081),
           (.021,.109),(.032,.12),(.037,.122),(.038,.119),(.031,.107),(.012,.062),(.012,.0))],salt,43)
        dish.parent=p
        cup=rail("8 Mug",[(.122,.146,z,r,r)for z,r in
            ((.0,.001),(.0,.041),(.003,.044),(.108,.048),
             (.111,.044),(.109,.041),(.017,.036),(.016,.001))],plate if idx==0 else white,31)
        cup.parent=p
        ring("8 Rim",(.122,.146,.109),.046,.0028,white,parent=p)
        ring("8 Loop",(.173,.146,.063),.031,.008,plate if idx==0 else white,V((.0,1.,.0)),p)
        if idx==0:
            rod("8 Tea",(.122,.146,.056),(.122,.146,.067),.042,black,29,parent=p)
            sphere("8 Spoon",(.024,.012,.021),.021,steel_m,(.871,1.436,.287),p)
            rod("8 Handle",(.031,.036,.023),(.067,.172,.069),.004,steel_m,13,.009,p)
    clay=M("8 Jug",(.331,.414,.329),rough=.139,spec=.813)
    x,y=-1.014,-.171
    rail("8 Bottle",[(x,y,z+.76,r,r) for z,r in
      ((.0,.003),(.0,.062),(.009,.064),(.198,.061),(.216,.041),
       (.251,.023),(.263,.026),(.271,.026),(.271,.022),(.267,.019),(.237,.021))],clay,29)
    ring("8 Neck",(x,y,1.024),.025,.0041,steel_m)
    rod("8 Cap",(x+.12,y-.093,.763),(x+.12,y-.093,.784),.027,plate)
    # Household keys. The fob is the same faded red as the cup.
    ring("8 Chain",(-.667,-.668,.766),.03,.0031,steel_m)
    for t in (1.117,.746,.327):
        cx=-.651-.061*cos(t)
        cy=-.668+.061*sin(t)
        box("8 Door key",(.017,.092,.006),(cx,cy,.769+t*.004),steel_m,.003,(0.,0.,90.-57*t))
    box("8 Fob",(.041,.066,.009),(-.623,-.716,.768),plate,.004,(.0,.0,28.))
    # Bent wood chairs. Left chair is pulled away from the table and
    # catches the moving edge of light as dawn reaches the kitchen.
    for idx,(x,y,yaw)in enumerate(((-1.033,-1.213,2.671),(-.141,.193,-.917))):
        p=empty("8 Chair",(x,y,.0))
        p.rotation_euler.z=yaw
        h=.45
        for side in (-1,1):
            for j in (-1,1):
                rod("8 Leg",(.197*side,.193*j,.0),(.162*side,.163*j,h),.017,pale,16,.027,p)
            rod("8 Brace",(.18*side,-.184,.187),(.18*side,.189,.187),.016,wood,13,parent=p)
            rod("8 Back",(.171*side,.166,.446),(.211*side,.211,.966),.024,pale,parent=p)
        box("8 Seat",(.441,.423,.044),(.0,.0,h),wood,.021,parent=p)
        box("8 Crest",(.471,.069,.121),(.0,.206,.929),pale,.028,(-7,0,0),p)
        for i in range(5):
            rod("8 Spindle",((i-2)*.053,.146,h),((i-2)*.071,.219,.908),.013,wood,parent=p)
        if idx==0:
            cloth=W.cloth("8 Cardigan",(.063,.123,.126),(.097,.16,.171),thread=.0047)
            def cardigan(u,v):
                return (-.143+.231*u+.016*sin(3*v),.213-.071*cos(pi*v)
                   +.021*sin(21*u+v),.639+.364*(1.-abs(2*v-1)**1.317)+.023*sin(17*u+v*6))
            profile("Cardigan",cloth,cardigan,29,29,p,.009)
            for u in (.036,.108):
                piping("Hem",white,cardigan,[(u,j/29)for j in range(30)],.002,p)
    # Dust and drying dishes in the last light. One tiny drip.
    box("8 Sill",(1.063,.232,.053),(-.283,1.902,1.151),pale,.009)
    wire("8 Tap",[(-.306,1.823,.942),(-.302,1.823,1.098),
          (-.301,1.799,1.145),(-.307,1.694,1.139),(-.307,1.661,1.077)],.014,steel_m)
    drop=sphere("8 Drop",(-.307,1.66,1.077),.006,steel_m,(1.,1.,1.37))
    key(drop,"location",[(1,(-.307,1.661,1.074)),(103,(-.307,1.661,1.071)),
              (108,(-.307,1.661,.931)),(109,(-.307,1.661,.907))])
    curtain=W.cloth("8 Curtain",(.326,.169,.056),(.491,.264,.119),thread=.0037)
    rod("8 Wire",(-.926,1.684,1.994),(.317,1.684,1.994),.009,steel_m)
    for side,x in ((-1.,-.8),(1.,.167)):
        cloth=ruffle("8 Net",x,1.673,1.989,.237,.736,curtain,5,.014,.116)
        key(cloth,"rotation_euler",[(f,(.039+.047*sin(.061*f),.019*side*sin(.039*f),.113*sin(.078*f)))
              for f in range(1,184,4)])
    dust=M("8 Dust",(.61,.47,.21),emit=(1.,.74,.437),emit_strength=.641)
    glow(dust,[(1,.0),(38,.0),(66,.387),(111,.943),(174,1.173)])
    rng=Random(37)
    for i in range(83):
        x=rng.uniform(-1.13,.091)
        y=rng.uniform(-.78,1.41)
        z=rng.uniform(.87,1.619)
        r=rng.uniform(.0007,.0029)
        grain=sphere("8 Dust",(x,y,z),r,dust)
        key(grain,"location",[(f,(x+.091*cos(.036*f+i),y+.062*cos(.031*f+i),z-.0013*f))
                                    for f in range(1,211,21)])


def sunday():
    hide("ev_kview","kwin","kclock")
    # Outside, an upstairs room still has a little light. The sash is
    # up. No glazing or bars between the bird and the room.
    H.sky_world([(.0,(1.,.549,.224)),(.049,(.969,.531,.304)),(.141,(.187,.303,.619)),
                 (.37,(.129,.177,.318)),(.81,(.079,.099,.113))],light=(.24,.29,.39),
          light_strength=.123,ground=(.963,.524,.247),
          keys={"sky":[(1,.311),(41,.517),(102,1.317),(171,2.434)]})
    slate=M("8 Tile",(.036,.029,.038),rough=.736)
    brick=M("8 Stack",(.107,.049,.029),rough=.731)
    warm=M("8 Stairwell",(.634,.446,.321),emit=(1.,.489,.117),emit_strength=1.643)
    for i,x in enumerate((-6.3,-3.41,-.16)):
        z=.936-.186*i
        box("8 Eaves",(3.,4.,4.),(x,11.,z-2.),brick,.0)
        for sign in (-1,1):
            box("8 Roof",(1.694,4.51,.11),(x+sign*.733,11.,z+.204),slate,.0,(0,sign*21,0))
        box("8 Flue",(.317,.481,.67),(x-.881,10.174,z+.593),brick,.0)
        box("8 Pot",(.383,.561,.13),(x-.881,10.174,z+.931),slate,.0)
        if i==1:
            box("8 Light",(.711,.061,.681),(x,8.951,z-.471),warm,.0)
            box("8 Cross",(.063,.061,.718),(x,8.918,z-.471),slate,.0)
    ledge=M("8 Frame",(.487,.391,.262),rough=.31)
    for x in (-.814,.211):
        box("8 Sash",(.051,.131,.849),(x,1.891,1.563),ledge,.004)
    box("8 Sash",(1.112,.11,.064),(-.3,1.891,1.911),ledge,.004)
    # Second hand ticks off 06:48:02, in sync with the source clock.
    red=M("8 Enamel",(.381,.033,.019),rough=.243)
    ink=M("8 Enamel",(.061,.046,.037),rough=.376)
    dial=M("8 Dial",(.683,.603,.431),rough=.651)
    unit=empty("8 Kitchen clock",(-1.849,-.157,1.656))
    unit.rotation_euler.z=pi/2
    rod("8 Enamel",(.0,.011,.0),(.0,-.036,.0),.227,red,68,parent=unit)
    rod("8 Paper",(.0,-.037,.0),(.0,-.041,.0),.206,dial,68,parent=unit)
    for i in range(12):
        a=i*tau/12.
        print_on("8 Time",str(i or 12),(.16*sin(a),-.044,.16*cos(a)),.041,ink,parent=unit)
    for j,t in enumerate((6.801/12.,.8,2./60.)):
        hand=empty("8 Clock hand",(.0,-.051-.004*j,.0))
        hand.parent=unit
        length=.119+.031*j
        box("8 Tick",(.016-j*.006,.006,length),(.0,.0,.43*length),ink if j!=2 else red,.001,parent=hand)
        hand.rotation_euler.y=t*tau
        if j==2:
            key(hand,"rotation_euler",[(30*k+d,(.0,(t+(k+v)/60.)*tau,.0))
                           for k in range(6)for d,v in ((1,.0),(28,.0),(30,1.064))])
    ring("8 Chrome",(.0,-.061,.0),.014,.007,steel(),(.0,1.,.0),unit)


def direct(tid,s,scene,actors,n):
    end_of_tape(scene)
    breakfast()
    machine()
    visitor()
    sunday()
    bounce((-.347,1.321,1.704),(-.327,1.871,1.243),(1.,.693,.387),
           [(1,.36),(50,3.6),(83,14.),(138,29.),(161,34.)],.391)
    bounce((-.077,1.427,1.871),(.371,1.113,.741),(.316,.571,1.),
           [(1,6.7),(32,24.),(79,71.),(122,89.),(171,114.)],.781)
    bounce((-.317,-.714,2.164),(-.761,.446,1.164),(.469,.593,.897),
           [(1,4.3),(37,11.),(66,22.),(117,30.),(157,48.)],1.13)
    bounce((-.51,1.683,1.771),(-.723,-.047,.821),(.437,.557,.773),
         [(1,7.31),(46,11.),(72,16.),(139,19.),(171,22.)],.733,True)
    bounce((-.771,1.364,1.431),(-.537,-1.373,.881),(1.,.539,.213),
         [(1,.0),(52,6.),(104,34.),(162,94.)],.314,True)
    bounce((.341,.919,1.063),(-.187,.229,1.066),(.277,.439,.817),
          [(f,1.631+.716*cos(f*2.13)) for f in range(1,178,3)],.314)
    bounce((.141,-1.468,1.273),(-.367,-.656,.811),(.487,.631,.856),
          [(1,2.37),(74,7.747),(129,11.329),(176,14.617)],.336)
    exposure(scene,[(1,-.64),(37,-.536),(83,-.532),(149,-.347),(174,-.226),(178,-.511)])
    focus(scene,[(1,1.853),(41,1.997),(76,2.846),(117,2.872),(162,1.931),(177,1.819),(178,.204)],6.64)

