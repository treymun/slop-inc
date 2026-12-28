"""The queue. A diner leaves a full mess-tin, takes off over the
flooded boards and puts his shoulder to a stubborn lobby door."""
from period8_tools import *
from period8_traverse import trench,board_sign,conduit,slit,S
from period8_tumble import typeon
from period8_weather import shower,smoke
import period8_tunic as kit
import random


HINGE=V((.375,5.478,.0))


def turn(f):
    return value([(1,-1.),(159,-1.),(161,-2.),(164,-12.),(167,-32.),
                  (171,-66.),(176,-95.),(179,-101.),(181,-99.)],f)


def prepare(s):
    s.update(light_scale=.891,ambient_scale=.214,collar_bone="Spine")
    s["set_opts"].update(seed=437,sign=None,rain=False,firestep=False,shells=0,half=1.323,
        sun=.429,sky_light=69,no_clutter=True,mist=dict(h=1.34,d=.046,c=(.637,.612,.582)))
    s["path"]=[[f,[0,0,d]] for f,d in [(1,-.004),(15,-.004),(36,-.042),(43,-.031),
        (49,-.019),(54,-.004),(58,-.02),(66,-.015),(70,-.005),(74,-.008),(77,-.017),
        (84,-.039),(87,-.037),(91,-.021),(94,-.013),(96,.0),(101,-.009),(109,-.007),
        (116,-.007),(123,-.035),(130,-.025),(135,.002),(143,-.008),(151,-.016),
        (156,-.023),(163,-.028),(171,.004),(179,-.007)]]
    actor(s,7,"weak",[(1,.11),(5,.14),(11,.218),(15,.381),(18,.744),
          (23,.961),(27,.381),(32,.571),(44,.891),(54,.39),(66,.71),(171,.461)],
          [(1,.477,-.32),(6,.762,-.54),(9,.634,.167),(16,-.319,-.154),
           (21,-.633,-.642),(26,-.411,-.21),(32,-.417,-.17),(39,-.114,-.151),
           (53,.271,.047),(66,-.819,-.631),(109,.318,-.417),(146,.039,-.089)],
          [4,12,19,25,39,54,117,149,162],hat=False,cut="short04",
          gripR=[(1,.771),(11,.912),(17,.846),(21,.989),(25,.741),
                 (29,.131),(38,.547),(53,.374),(87,.849),(131,.683),(143,.602),
                 (155,.051),(161,.013),(170,.091),(178,.327)],
          gripL=[(1,.537),(12,.712),(19,.113),(26,.471),(45,.556),(131,.778),(159,.561)],
          lids=[(1,.229),(12,.094),(18,.334),(23,.733),(31,.047),(39,.162),(53,.691)])
    bend(s,pose("Head","y",(1,-36),(7,-31),(14,-11),(19,8),(23,26),(27,22),(32,23),
           (37,7),(42,3),(48,-7),(81,4),(108,11),(151,7),(164,-27),(180,-21)),
         pose("Head","x",(1,11),(8,7),(14,-11),(19,17),(23,16),(28,-11),(36,-12),(42,-9),
           (57,-11),(74,-3),(103,1),(137,-7),(159,13),(171,-11)),
         pose("Spine02","x",(1,1),(8,2),(14,-3),(18,2),(23,11),(30,4),(42,6),(89,4),(160,5)),
         pose("Spine01","y",(1,-4),(9,-11),(17,-4),(31,7),(48,9),(87,5),
              (137,2),(155,9),(159,22),(171,-9),(179,-19)))
    arm=[[1,[.353,-.417,1.136],1.],[15,[.353,-.417,1.136],1.],[26,[.353,-.417,1.136],1.],
         [29,[.329,-.359,1.169],1.],
         [34,[.268,-.264,1.224],.998],[42,[.212,-.157,1.047],.961]]
    for f,x,y,z in [(49,.209,.191,.126),(59,.26,-.068,-.098),(66,.317,-.089,-.141),
            (76,.234,.307,.203),(82,.22,.391,.231),(95,.296,-.171,-.091),(102,.243,-.133,-.126),
            (116,.218,.313,.19),(122,.21,.377,.241),(134,.26,-.103,-.109),(139,.247,-.147,-.081),
            (148,.224,.317,.19),(154,.204,.448,.223)]:
        arm.append([f,dict(bone="Spine02",off=(x,y,z)),.947])
    # Push against the board, tracking the hinge while its weight is
    # still in the palm. Momentum carries the door the rest of the way.
    arm.extend([[156,[.026,5.216,1.169],.981],[158,[-.028,5.357,1.234],.996]])
    for f in range(159,171):
        swing=Matrix.Rotation(radians(turn(f)),3,"Z")
        wrist=HINGE+swing@V((-.431,-.069,1.226-.002*(f-161)))
        arm.append([f,list(wrist),1.])
    arm.extend([[174,[.246,5.806,1.201],.974],[180,[.303,6.059,1.021],.896]])
    s["reach"]=[dict(bone="RightForeArm",keys=arm),
        dict(bone="LeftForeArm",keys=[
         [1,[-.281,-.614,1.018],.574],[8,[-.213,-.461,1.061],.819],
         [14,[-.219,-.428,1.12],.96],[19,[-.143,-.379,1.113],.991],
         [23,[-.163,-.286,1.091],.997],[33,[-.159,-.238,1.064],.973]]+
         [[f,dict(bone="Spine02",off=(x,y,z)),.942] for f,x,y,z in [
           (42,-.141,.287,.027),(57,-.126,.286,-.028),(74,-.097,.26,.042),
           (87,-.156,.271,-.046),(102,-.113,.259,.013),(117,-.114,.28,.043),
           (147,-.102,.284,-.036),(163,-.128,.254,-.017),(180,-.137,.294,.071)]])]
    directions(s,"A man abandons his mess tin. The camera picks him up at boot level and follows his run to the door.",
        [(1,"ladle against mess tin, rain on a tarpaulin"),(12,"a sharp indrawn breath"),
         (20,"a low rumble and a short groan"),(28,"a clank from the rail as he lets go"),
         (39,"he hurries out of the queue"),(54,"first heel, a loose tread tips and water flies"),
         (75,"another board slaps"),(94,"the operator picks him up from behind"),
         (96,"boot"),(116,"wet boot"),(135,"wood knocks"),(153,"quicker steps"),
         (160,"smacking the door flat-handed"),(163,"a stubborn spring creaks"),
         (171,"last boot in the lobby"),(178,"door against a stop")],
         cuts=[43,94],dye="sepia",wear=1.063,edge_flare=.683)


def serving(n):
    tin=layered("Spun metal",(.093,.066,.053),(.47,.361,.21),12,.031,.319,.638)
    black=layered("Stove black",(.006,.004,.003),(.073,.052,.048),8,.027,.431,.529)
    wire=L.mat("Rail",(.162,.133,.086),rough=.221,metal=.74)
    cord=L.mat("Thread",(.211,.153,.071),rough=.794)
    tea=L.mat("Tea",(.061,.019,.003),rough=.151,metal=.317)
    timber=S.M_timber()
    box("Counter",(.663,1.991,.081),(.825,-1.102,.907),timber,edge=.008)
    for x in (.586,1.06):
        for y in (-.193,-1.94):
            box("Bearer",(.123,.121,.941),(x,y,.442),timber,edge=.007)
    rod("Railing",(.438,-2.147,1.093),(.438,-.174,1.093),.0151,wire)
    for y in (-.174,-1.471,-2.147):
        rod("Stanchion",(.438,y,.13),(.438,y,1.093),.024,tin)
        L.ball("Finial",.029,(.438,y,1.093),wire,2)
    for j in range(5):
        x,y=.608+.117*(j%2),-.273-.246*j
        mess=pivot("Mess tin",(x,y,.948))
        rings("Tin",[(.062,.062,.0),(.061,.061,.006),(.074,.074,.101),
             (.073,.073,.109),(.07,.07,.104),(.064,.064,.046)],tin,mess)
        prop(L.cyl("Gravy",.069,.008,(.0,.0,.089),tea,32),mess)
        prop(rope("Folded handle",[(-.065,.0,.031),(-.103,.0,.034),(-.108,.0,.076),
             (-.072,.0,.091)],wire,.006),mess)
        typeon(mess,str(43+j),(.0,.072,.046),.03,black,True)
        for k in range(2):
            smoke("Broth",(.832,.727,.583),(x,y,1.119),(.076,.066,.159),
                 1.747,(-.1,.129,.46),-21+37*k,49,phase=j+.319*k)
    pan=pivot("Copper",(.839,-.613,.949))
    rings("Kettle",[(.106,.106,.0),(.137,.137,.013),(.162,.162,.18),
         (.169,.169,.241),(.159,.159,.251),(.149,.149,.242),(.142,.142,.083)],black,pan)
    prop(L.cyl("Stew",.151,.073,(.0,.0,.166),tea,48),pan)
    rod("Dipstick",(.726,-.587,1.126),(.871,-.614,1.443),.013,tin)
    # Another cook has hung up his dipper. The man catches the strap
    # when he leaves and it swings twice against the rail.
    dip=pivot("Ladle",(.445,-.314,1.103))
    prop(rope("Hook",[(.0,.0,-.239),(.0,.0,.0),(.019,-.021,.016),
          (.027,-.031,-.014),(.03,-.035,-.041)],tin,.006),dip)
    rings("Bowl",[(.008,.008,-.288),(.043,.043,-.278),(.052,.052,-.242),
        (.048,.048,-.242),(.041,.041,-.276),(.005,.005,-.284)],tin,dip)
    for f in range(1,56):
        key(dip,f,angles=(7*sin(.147*f)+32*damp(f,28,21.,23.),-4.+7*damp(f,29,18.,31.),.0))
    # Steam canopy and two sets of lashings at the torn edge.
    canvas=layered("Oilskin",(.072,.046,.031),(.301,.26,.172),8,.081,.796)
    for x in (-.974,.945):
        box("Brace",(.107,.081,2.451),(x,-1.497,1.237),timber,edge=.009)
        rod("Stay",(x,-1.516,2.134),(x,-2.883,.891),.019,timber)
        rope("Lashing",[(x,-1.5,2.317),(.01,-1.476,2.121),(-x,-1.5,2.291)],cord,.008)
    skin("Fly",[[(-1.16+.116*k,-1.24-.224*j,
       2.137+.167*abs((k-10)*.1)+.044*sin(2.78*k+.7*j)-.092*j)
       for k in range(21)] for j in range(12)],canvas)
    skin("April rain",[[(-1.21+.11*k,-2.836+.057*cos(1.117*k+j*.021),.124+.193*j)
       for k in range(23)] for j in range(11)],canvas)
    rod("Service rail",(-1.22,-2.213,1.067),(1.12,-2.213,1.067),.029,wire)


def door():
    iron=L.mat("Broken latch",(.139,.124,.097),rough=.271,metal=.711)
    timber=S.M_timber()
    for x in (-1.291,.431):
        for i in range(5):
            box("Lobby",(.163,.124,2.051),(x+.174*i,5.489,1.002),timber,edge=.007)
        for z in (.743,1.737):
            box("Frame",(.871,.076,.092),(x+.334,5.414,z),timber,edge=.005)
    for x in (-.574,.373):
        box("Jamb",(.072,.159,2.152),(x,5.511,1.046),timber,edge=.005)
    box("Lintel",(2.581,.184,.132),(.0,5.492,2.091),timber,edge=.007)
    notice=pivot("Order",(-.092,5.373,1.914))
    box("Sign",(.921,.042,.323),(.0,.0,.0),timber,notice,edge=.008)
    lime=layered("Whitewash",(.399,.318,.241),(.831,.763,.672),57,.036,.917)
    typeon(notice,"LATRINE",(.0,-.022,.039),.191,lime,True)
    typeon(notice,"KEEP   SHUT",(.0,-.022,-.091),.059,lime)
    for side in (-1,1):
        prop(L.ball("Nail",.013,(side*.418,-.021,.0),iron,2),notice)
    inner=pivot("The way out",HINGE)
    for i in range(6):
        box("Leaf",(.137,.037,1.582),(-.116-.142*i,.0,.882),timber,inner,edge=.0034)
    for z in (.351,1.357):
        box("Bottom rail",(.889,.021,.091),(-.481,-.028,z),timber,inner)
        box("T hinge",(.236,.026,.054),(-.152,-.041,z),iron,inner)
        prop(L.cyl("Hinge",.025,.153,(.0,.0,z),iron,20),inner)
        for x in (-.207,-.113,-.053):
            prop(L.ball("Bolt",.012,(x,-.056,z),iron,2),inner)
    box("Push plate",(.15,.017,.264),(-.441,-.026,1.224),iron,inner,edge=.005)
    for f in range(157,184):
        key(inner,f,angles=(.0,.0,turn(f)))
    slit(-.762,6.914,1.86,-27)
    slit(.211,6.821,1.714,79)
    box("Post",(.084,.164,1.966),(.529,6.466,.927),timber)


def footfall(a,n):
    wet=layered("Puddles",(.029,.024,.017),(.172,.136,.083),7,.062,.127,.418)
    grit=layered("Chips",(.021,.014,.012),(.136,.066,.039),19,.032,.907)
    bright=L.mat("Spindrift",(.197,.184,.149),rough=.181,metal=.521)
    rng=random.Random(46)
    for x in (-.709,.713):
        box("Pools",(.817,6.093,.024),(x,2.554,.026),wet)
        for i in range(87):
            L.ball("Stone",rng.uniform(.009,.053),(x+rng.uniform(-.311,.359),
                rng.uniform(-.376,5.437),.041),grit,1,(1.5,1.,.617))
    boards=[ob for ob in bpy.context.scene.objects if ob.name.startswith("Loose tread")]
    for j,(at,x,y) in enumerate([(54,.103,.167),(75,-.184,1.093),(96,.052,1.923),
                 (116,-.144,2.894),(135,.031,3.877),(153,-.278,4.771),(171,-.074,5.67)]):
        board=min(boards,key=lambda ob: abs(ob.location.y-y))
        for f in range(at-2,at+17):
            k=damp(f,at-2,7.31,6.2)
            key(board,f,angles=(4*k,-2.229*k*(1 if j%2 else -1),.873))
        for i in range(82 if j in (0,1) else 23):
            r=rng.uniform(.0013,.0087)
            ob=L.ball("Drops",r,(0,0,0),bright if rng.random()<.75 else grit,1)
            start=at+rng.randrange(-1,4)
            p=V((x+rng.uniform(-.087,.113),board.location.y+rng.choice((-.087,.087)),.046))
            v=V((rng.uniform(-1.27,1.31),rng.uniform(-1.63,.81),rng.uniform(.332,2.211)))
            for t in range(-1,16):
                k=t/30.
                q=p+v*k+V((.0,.0,-4.905*k*k))
                key(ob,start+t,q,scale=(1.,1.,1.571-k*1.521) if q.z>.047 else 0.)


def direct(s,scene,actors,n):
    a=actors["patient"]
    kit.dress(a,False,False,brace=True,watch=True,collar=.733)
    palms=[(1,1.,(.891,.454,.0),(-.454,.891,.0)),(27,1.,(.891,.454,.0),(-.454,.891,.0)),
           (33,.81,(.738,.222,-.311),(.151,.849,.341)),(42,.16,(.17,.332,-.973),(-.53,.61,.19)),
           (111,.21,(.017,.413,-.292),(-.73,.554,.51)),(143,.19,(.06,.418,.811),(-.912,.426,.34)),
           (155,.957,(-.01,.343,.891),(-.917,.04,.213))]
    for f in range(159,171):
        t=radians(turn(f))
        palms.append((f,1.,(.0,.0,1.),(-cos(t),-sin(t),.0)))
    palms.append((179,.621,(.031,.489,-.593),(-.751,.483,.711)))
    palm(a,"Right",palms)
    palm(a,"Left",[(1,.41,(.419,.049,-.913),(.867,.132,.634)),
          (17,.871,(.963,.034,-.193),(.087,-.228,.981)),
          (28,.938,(.964,-.143,-.21),(.041,.311,.887)),
          (54,.963,(.972,.09,-.187),(.139,.021,.837)),
          (127,.961,(.977,-.065,-.313),(.121,-.133,.942)),
          (178,.783,(.945,-.147,-.263),(.19,-.006,.907))])
    half,end,h=trench(s,n,437)
    conduit(half,-.7,5.131,-1,1.371)
    serving(n)
    door()
    footfall(a,n)
    shower(n,403,(-1.221,1.131,-.926,5.463),-.371,1636)
    panel((-.611,-1.449,2.029),(-.017,-.481,1.361),81,.719,(1.,.619,.341))
    panel((.211,.176,1.341),(.027,-.581,1.33),23,1.163,(.69,.829,1.))
    panel((-.516,.333,.846),(.051,.177,.12),47,.833,(.746,.874,1.))
    panel((-.184,5.081,2.382),(.017,5.291,1.411),67,1.321,(.897,.844,.729))
    panel((-.471,6.514,1.878),(-.214,5.026,1.337),146,1.612,(1.,.679,.387))
    panel((.438,2.012,1.861),(-.031,4.191,1.131),41,1.907,(.813,.862,.996),False)
    panel((-.718,.043,1.849),(.013,-.429,1.383),26,.81,(1.,.897,.761),False)
    scene.view_settings.exposure=-.644
    def race(f):
        if f<43:
            eye=value([(1,(-.047,.841,1.282)),(17,(-.217,.724,1.381)),
                (27,(-.361,.719,1.418)),(43,(-.467,.819,1.376))],f)
            aim=value([(1,(.261,-.517,1.219)),(14,(.141,-.533,1.29)),
                (25,(.09,-.451,1.271)),(41,(-.091,-.317,1.339))],f)
            at=focus((.424,-.482,1.076),a["bp"]["Head"][f-1],
                     value([(1,.04),(8,.14),(14,1.)],f))
            return eye,aim,44,-1.13,at
        if f<94:
            eye=value([(43,(.748,.619,.229)),(59,(.834,.641,.172)),(74,(.923,.918,.264)),
                    (84,(.751,1.031,.293)),(93,(.653,1.117,.33))],f)
            aim=value([(43,(.067,-.193,.308)),(54,(.081,.156,.197)),
                 (67,(.063,.379,.274)),(75,(-.108,1.021,.284)),(83,(-.143,1.174,.381)),
                 (94,(.02,1.783,.481))],f)
            return eye,aim,37,2.193+5.12*damp(f,54,14.,7.1)-4.72*damp(f,74,13.,8.),aim
        eye=value([(94,(-.531,-.517,.637)),(126,(-.287,.992,.941)),
            (149,(.13,1.824,1.146)),(172,(.312,2.543,1.401)),(180,(.317,2.814,1.444))],f)
        aim=value([(94,(.017,1.831,.854)),(122,(.0,2.941,.957)),(143,(-.148,4.549,1.119)),
            (168,(-.151,5.411,1.363)),(180,(-.064,5.397,1.581))],f)
        at=focus(a["bp"]["Spine02"][f-1],(-.086,5.439,1.843),
                value([(94,.003),(134,.047),(148,.516),(159,.717),(180,.969)],f))
        return eye,aim,value([(94,33.),(151,38.),(180,47.)],f),-1.18+1.22*sin(.381*f),at
    operate(scene,n,race,4.411,.968)


ROLL={"sy_diarrhoea":(prepare,direct)}

def overcast(a):
    # Broad reflections from three open panels previously hid the
    # pupils during the sidelong glance to the far end of the trench.
    for obj in a["arm"].children:
        if obj.name.startswith("Eyes"):
            bs=next(node for node in obj.active_material.node_tree.nodes if node.type=="BSDF_PRINCIPLED")
            bs.inputs["Specular IOR Level"].default_value=.142
            bs.inputs["Roughness"].default_value=.239

