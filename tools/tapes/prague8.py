"""The tenth name. The fixed camera on the Prague night registry.

A mechanical time recorder holds nine numbered copies. The night clerk
silences a vibrating pager and turns to the unsecured inner door.
"""
import math, random
from math import pi, sin, cos, atan, exp, radians
import bpy
from mathutils import Vector as V, Matrix, Quaternion
import tape_scene as T
import mortuary8 as M
from working8 import set_up, move, op_camera, key, path, smooth, animate
from mortuary8 import box, rod, hose, text, parent, ring, anchor, noise_mat, source
from wardrobe8 import cloth

MACHINE=.41
TOP=.88
PAGER=V((-.318,.111,TOP+.0175))


def prepare(tid,spec):
    operator=dict(identity=9,outfit="zipper",dye=4,expression="dread",cut="ponytail01",
        beats=[[1,.09],[38,.13],[56,.38],[74,.27],[106,.72],[124,.43],[164,.49],[193,.83],[216,.94]],
        blink=[15,52,101,172],
        gaze=[[1,-.2,-.79],[34,-.17,-.79],[37,-.62,-.52],[54,-.13,-.79],[104,-.17,-.83],
              [107,.8,.21],[138,.67,.06],[167,.8,-.22],[185,-.18,-.21],[216,.35,-.65]],
        gripR=[[1,.28],[29,.24],[44,.23],[57,.14],[65,.16],[77,.09],[87,.14],
               [96,.21],[122,.39],[164,.31],[209,.24]],
        gripL=[[1,.249],[37,.39],[66,.45],[70,.43],[99,.28],[126,.51],[141,.66],[196,.19]])
    cues=[[1,"paper drying cabinet fan"],[12,"right thumbnail runs over counter edge"],
          [27,"pager crawls on laminate"],[49,"double buzz"],[68,"rubber stop switch depresses"],
          [79,"buzzer cuts under hand"],[91,"knocking from stairwell"],[100,"short reply behind panel"],
          [116,"sole turns on linoleum"],[126,"cord swings against loose latch"],[139,"carry pawl lifts"],
          [151,"first feed slips"],[161,"stamp"],[166,"new card rustles out"],[178,"fresh name hits the rack"],
          [188,"transmitter comes back, faint hum"],[194,"clerk recoils"],[202,"line opens"],[214,"hard stop"]]
    set_up(spec,stage,"home",operator,"cctv","Prague, night registry. The only good angle on the empty slot is a service camera above the counter.",
           cues,camera="PRAHA   /   04",packet=102,wear=.93)
    spec["vhs"]["clock"]=True


def walls():
    M.metalwork()
    global brown,oak,pulp,ink,brass,tar,brick,glass,blue,ivory,lime,orange,green,graphite
    oak=noise_mat("Clock-case veneer",(.049,.024,.012),(.226,.108,.037),12,.43,.12,(.64,6,11.),.00023)
    brown=noise_mat("Old scale",(.185,.103,.029),(.536,.333,.143),5,.29,.7,(1,1,3),.00018)
    pulp=noise_mat("Soiled card",(.281,.253,.152),(.627,.55,.371),31,.81,0.,(1.1,1,1),.00007)
    ink=M.black
    brass=M.brass
    tar=noise_mat("Brown bakelite",(.043,.016,.008),(.114,.046,.028),41,.32,.03)
    brick=noise_mat("Prague plaster",(.179,.196,.151),(.341,.347,.316),3,.66,0.,(1.,1.,.7),.0018)
    glass=M.glass
    blue=noise_mat("Enamel • petrol",(.014,.055,.074),(.059,.154,.153),17,.24,.46,(1,2,8),.00016)
    ivory=noise_mat("Enamel • counter",(.151,.179,.162),(.352,.371,.326),57,.42,.15,(1,1,1),.00028)
    graphite=noise_mat("Painted steel",(.026,.034,.046),(.076,.089,.078),18,.43,.35)
    lime=T.L.mat("Phosphor",(.211,.326,.117),emit=(.455,.69,.153),emit_strength=1.4)
    orange=T.L.mat("Heated wire",(.71,.144,.034),emit=(1.,.27,.06),emit_strength=2.)
    green=T.L.mat("Ready",(.17,.27,.12),emit=(.29,.72,.38),emit_strength=2.)
    T.L.world((.14,.187,.206),.129)
    box("Wall",(4.58,.145,3.1),(0,2.063,1.54),brick)
    box("Doorframe",(.16,4.46,3.),(-1.963,.236,1.5),oak)
    box("Floor",(4.2,5.,.08),(0,0,-.04),graphite)
    for i in range(-6,7):
        for j in range(-3,7):
            box("Linoleum",(.31,.31,.009),(i*.312,j*.312,.002),blue if (i+j)%2==0 else ivory)
    for i in range(18):
        box("Wainscot",(.213,.052,.98),(i*.218-1.851,1.98,.49),oak,.004)
    box("Rail",(4.,.087,.071),(0,1.967,1.014),brown,.008)
    # Enameled steel filing drawers extend off the left. Numbered by wing.
    for i in range(4):
        x=-1.72+i*.43
        box("Carcass",(.417,.55,1.64),(x,1.563,.82),graphite,.017)
        for j in range(6):
            z=.174+j*.257
            y=1.279-.173*int(i==2 and j==3)
            box("Drawer",(.383,.362,.245),(x,y+.171,z),blue if i%3 else M.powder,.008)
            box("Index",(.14,.008,.063),(x,y-.014,z+.053),brown)
            box("Index card",(.123,.009,.051),(x,y-.015,z+.053),pulp)
            text("P   %02d"%(i*6+j+1),(x,y-.021,z+.05),.039,ink)
            for sign in (-1,1):
                rod("Shoe",(x+sign*.061,y-.011,z-.042),(x+sign*.061,y-.054,z-.042),.009,brown)
            rod("Pull",(x-.061,y-.052,z-.042),(x+.061,y-.052,z-.042),.012,brown)
    # Inner glazed door, warm corridor beyond. A shaft of light describes
    # the opening at the bottom of frame as it creeps toward the counter.
    x=.979
    box("Dark jamb",(.997,.063,2.228),(x,1.87,1.116),graphite)
    for sign in [-1,1]:
        box("Return",(.079,.093,2.29),(x+sign*.51,1.853,1.14),oak)
    door=anchor("Caller",(x-.46,1.763,.009))
    pieces=[box("Lower panel",(.932,.063,.913),(.464,0,.463),oak),
            box("Rebate",(.724,.045,.69),(.461,-.024,.413),brown),
            box("Rebate",(.679,.045,.655),(.461,-.032,.413),tar),
            box("Push plate",(.135,.034,.424),(.099,-.032,1.),brass),
            rod("Latch",(.062,-.061,1.),(.185,-.061,1.),.013,brass)]
    for i in range(6):
        pieces.append(box("Frosted panes",(.121,.045,1.18),(.15+i*.124,0,1.486),M.paper,.007))
    for u in [.047,.883]:
        pieces.append(box("Stile",(.094,.062,1.31),(u,0,1.51),oak))
    for z in [.87,1.157,1.777,2.089]:
        pieces.append(box("Rail",(.922,.065,.066),(.46,-.005,z),oak))
    parent(door,pieces)
    for bit in pieces:
        bit.location.x-=.929
    door.location.x+=.929
    hall=T.L.mat("Lit corridor",(.394,.131,.037),emit=(1.,.351,.087),emit_strength=1.61)
    box("Light at door",(.873,.023,2.177),(.966,1.827,1.113),hall)
    for k in range(15):
        x=.55+k*.06
        box("Safety lattice",(.003,.004,2.118),(x,1.81,1.069),brown,.001)
    for z in (.36,.56,.982,1.013,1.343,1.673):
        box("Light divider",(.921,.006,.019),(.971,1.817,z),M.deep)
    # The half of a silhouette moving along the inner landing. Only the
    # narrow gap and a narrow strip of spill reach the camera.
    visitor=anchor("Unknown visitor",(1.41,1.813,.009))
    parent(visitor,[box("Coat",(.513,.007,1.388),(0,0,.743),M.gasket,.003),
                    T.L.ball("Visitor",.227,(0,0,1.574),M.gasket,subdiv=3,scale=(.73,.018,1.17))])
    animate(visitor,"location",[(f,(u,1.812,.009)) for f,u in [(1,1.086),(105,1.141),(119,.981),(129,.96),(144,.73),(155,.828),(177,1.111),(200,1.282)]])
    animate(door,"rotation_euler",[(f,(0,0,radians(-a))) for f,a in [(1,0),(91,0),(106,-3),(126,-31),(157,-33),(194,-7),(216,-7)]])


def desk():
    laminate=noise_mat("Worn olive linoleum",(.052,.086,.076),(.177,.201,.149),21,.51,.05,(1.,1.6,1.),.00027)
    box("Cash desk",(2.641,1.03,.837),(0,-.185,.415),oak,.022)
    box("Chamfer",(2.719,1.129,.047),(0,-.197,.844),oak,.013)
    box("Laminate",(2.708,1.077,.023),(0,-.195,.8685),laminate,.011)
    rod("Lip",(-1.35,.345,.865),(1.35,.345,.865),.011,brown)
    # Burnished ring from a missing mug. Pencils and carbon copies
    # are confined to one side so the swinging hand can clear the counter.
    for i in range(3):
        ring("Old coffee",(-.394,-.084,.88),.044+.001*i,.00081,oak,"XY")
    gen=random.Random(16)
    for i in range(20):
        box("Unclaimed carbon",(.191,.27,.0018),(-.666,-.059,TOP+.00192*i),
            M.paper if i%4==0 else pulp,.0007,rot=(0,0,gen.uniform(-11,-6)))
    for i in range(10):
        box("Carbon dots",(.12,.002,.00048),(-.654,.014-i*.015,TOP+.038),graphite,.0,rot=(0,0,-8.7))
    for i in range(2):
        start=V((-.607,-.19+i*.11,.929))
        end=start+V((.095+.051*i,.142,.002))
        rod("Pencil",start,end,.0067,M.ochre,6)
        rod("Ferrule",start,start.lerp(end,.118),.007,M.brushed)
        rod("Lead",end,end.lerp(start,1.074),.0019,ink)
    # Thumbprint on a violet rubber stamp, round pad, a hairline crack
    # and the scored groove from moving the time clock half an inch.
    case=anchor("Rubber stamp",(-.617,-.294,.883))
    case.rotation_euler.z=.153
    parent(case,[box("Ink",(.074,.041,.011),(0,0,.006),M.gasket,.002),
                 box("Press",(.094,.052,.021),(0,0,.018),oak,.005),
                 rod("Handle",(0,0,.025),(0,0,.103),.014,tar,32),
                 T.L.ball("Grip",.03,(0.,0.,.097),tar,subdiv=3,scale=(1.,1.,1.35)),
                 text("NOČNÍ",(0.,-.027,.018),.016,pulp,font="Barlow-Bold")])
    rod("Stamp pad",(-.745,-.285,.881),(-.745,-.285,.896),.055,tar,44)
    rod("Pad",(-.745,-.285,.896),(-.745,-.285,.897),.046,M.red,44)
    for j in range(3):
        hose("Dragged heel",brown,.00031,[(-.201+j*.015,.273,.8802),(-.238,.292,.8801),
                   (-.333,.304-j*.015,.8802),(-.409,.29,.8801)])
    # Desk lamp. Window bars cut a colder swath across the time machine.
    x,y=-.643,.225
    rod("Foot",(x,y,.886),(x,y,.917),.102,tar,40)
    rod("Copper",(x,y,.912),(x,y,1.237),.019,brass)
    rod("Knuckle",(x-.044,y,1.24),(x+.044,y,1.24),.029,tar)
    box("Bakelite shade",(.292,.126,.087),(x,y,1.262),blue,.032,rot=(31,0,-21))
    box("Enameled lip",(.283,.117,.02),(x-.011,y+.022,1.221),M.cream,.008,rot=(31,0,-21))
    source("Table lamp",(x,y+.002,1.186),(-.345,-.13,.889),3.4,(1.,.579,.201),.245,.078,False)


def pager():
    group=anchor("Silence",PAGER)
    parts=[box("Casing",(.143,.094,.033),(0,0,0),ink,.014),
           box("Receiver",(.137,.091,.024),(0,0,.008),tar,.011),
           box("Tired ABS",(.129,.079,.011),(0,0,.016),graphite,.007),
           box("Display mask",(.104,.037,.003),(-.004,.009,.022),M.gasket,.0015),
           box("Display",(.096,.03,.0016),(-.004,.009,.024),lime,.0007),
           text("04  417",(-.004,.009,.025),.019,ink,rot=(0,0,0)),
           box("Acknowledge",(.038,.017,.007),(.029,-.022,.024),M.red,.003),
           rod("Antenna",(-.069,.024,.003),(-.097,.024,.003),.008,ink)]
    for j in range(3):
        parts.append(box("Slot",(.012,.008,.001),(-.043+.017*j,-.021,.022),M.deep,.0007))
    parent(group,parts)
    ack=parts[6]
    animate(ack,"location",[(f,(.029,-.022,z)) for f,z in [(1,.024),(68,.024),(69,.023),(72,.022),(76,.021),(79,.024)]])
    for f in range(1,217):
        buzz=smooth(24,27,f)*(1-smooth(36,39,f))+smooth(47,50,f)*(1-smooth(74,79,f))
        group.location=PAGER+V((-.0011*sin(f*2.31)*buzz+.006*smooth(26,66,f),
                              .0014*cos(f*2.66)*buzz-.007*smooth(26,63,f),
                              .00083*buzz*abs(cos(f*1.68))))
        group.rotation_euler=(.01*sin(f*2.6)*buzz,.013*cos(f*3.4)*buzz,
                              -.315+.088*smooth(25,79,f)+.009*buzz*sin(f*1.99))
        group.keyframe_insert("location",frame=f)
        group.keyframe_insert("rotation_euler",frame=f)



def print_card(x,y,base,number,name,final=False):
    card=anchor("Card in transit" if final else "Earlier night", (x,y,base))
    items=[box("Manila",(.078,.16,.0018),(0,.018,.0),M.paper if final else pulp,.00055),
           box("Shift band",(.077,.018,.0004),(0,.018,.0011),M.red if final else blue,0),
           text("0%d"%number if number<10 else "10",(-.026,.018,.0016),.018,M.cream,rot=(0,0,0),font="Barlow-Bold"),
           text(name,(.009,.018,.0017),.012,M.cream,rot=(0,0,0),font="Barlow-Bold"),
           text("417",(0,-.014,.0012),.031,M.red if final else ink,rot=(0,0,0),font="Barlow-Bold"),
           text("05 . 59",(0,-.038,.0012),.011,ink,rot=(0,0,0))]
    for i in [0,1,3,5,6,8]:
        items.append(box("Punch",(.004,.011,.0006),(-.029+i*.007,.041,.0011),M.deep,0))
    for j in range(4):
        items.append(box("Ruling",(.069,.00062,.0002),(0,.054+j*.012,.00117),M.powder,0))
    if number==4:
        items.append(text("ODCHOD",(0,.063,.00162),.016,M.red,rot=(0,0,-12),font="Barlow-Bold"))
        for t in [-1,1]:
            items.append(box("Cancel",(.066,.001,.00027),(.003*t,.063+.011*t,.00152),M.red,0,rot=(0,0,-12)))
    parent(card,items)
    return card


def register():
    # The clerks pull paid cards towards them and use the clips near the
    # lens as a stop. The tenth clip has a live mechanical feed at the rear.
    rack=anchor("Time gate",(.025,-.252,TOP+.049))
    rack.rotation_euler.x=.413
    box("Tilt stand",(.926,.121,.066),(.025,-.186,TOP+.033),tar,.011)
    # Drawer for the carbon sheet. It is offset towards the worker, under the feeder.
    box("Receipt tray",(.721,.135,.071),(.054,-.092,TOP+.035),oak,.011)
    parts=[box("Clock-in index",(.956,.302,.03),(0,.029,0),oak,.01),
           box("Blackened steel",(.928,.262,.009),(0,.029,.016),graphite),
           box("Lip",(.936,.014,.033),(0,-.071,.025),M.brushed),
           box("Bottom label",(.681,.032,.004),(0,-.092,.022),pulp,.001),
           text("NOČNÍ   SMĚNA          •          PRAHA          •          KNIHA   IV",(0,-.092,.0242),.016,ink,rot=(0,0,0))]
    for i in range(11):
        x=(i-5)*.091
        parts.append(box("Gutter",(.006,.224,.017),(x,.039,.024),brown,.0019))
        parts.append(rod("Coach screw",(x,-.055,.017),(x,-.055,.031),.004,M.chrome))
    parent(rack,parts)
    names=["KŘÍŽ","BÍLÁ","ZIMA","ŠÍMA","JELEN","KOHN","PETR","MODRÁ","HAVEL","WEISS"]
    rng=random.Random(144)
    for i,name in enumerate(names):
        x=(i-4.5)*.091
        card=print_card(x,rng.uniform(-.003,.004),.0228,i+1,name,i==9)
        card.parent=rack
        card.rotation_euler.z=rng.uniform(-.027,.027)
        foot=anchor("Retainer",(x,-.05,.024))
        foot.parent=rack
        parent(foot,[box("Guide",(.034,.019,.009),(0,0,.004),M.brass),
            rod("Spring",(-.02,.009,.009),(.02,.009,.009),.0035,M.chrome)])
        if i<9:continue
        for f in range(1,217):
            feed=key(f,(1,.221),(136,.221),(143,.184),(148,.178),(151,.195),
                     (155,.18),(159,.14),(163,.14),(168,.115),(173,.044),(178,0),(181,.004),(187,0))
            card.location=(x+.0014*sin(f*1.23)*smooth(138,164,f)*(1-smooth(169,179,f)),feed,.0229)
            card.keyframe_insert("location",frame=f)
            foot.rotation_euler.x=key(f,(1,0),(172,0),(177,-.23),(179,.041),(183,0))
            foot.keyframe_insert("rotation_euler",frame=f)
    # A crease in the card catches the first attempt. It releases on the
    # second pawl stroke, then strikes the stop instead of gliding to rest.
    # The upper shroud contains the tenth record. Extend it far enough
    # past the output slit so that even the high camera can't see around it.
    dispenser=anchor("TR 59",(.437,.003,.913))
    parent(dispenser,[box("Base",(.268,.323,.112),(0,.071,.029),tar,.012),
        box("Time recorder",(.257,.335,.222),(0,.076,.158),blue,.023),
        box("Rolled lid",(.253,.284,.074),(0,.079,.25),M.powder,.019),
        box("Aperture",(.123,.023,.057),(0,-.092,.082),M.black,.006),
        box("Shadow",(.125,.043,.014),(0,-.115,.115),M.brushed),
        box("Consumer wheel",(.138,.038,.054),(0,-.093,.155),M.gasket,.004),
        box("Chrome border",(.117,.006,.045),(0,-.113,.158),M.brushed),
        box("Window",(.11,.004,.041),(0,-.117,.158),ink),
        box("Clock face",(.199,.028,.065),(0,-.088,.218),ink,.006),
        text("K A R T A",(.003,-.105,.221),.032,M.cream,font="Barlow-Bold"),
        box("Plate",(.149,.065,.005),(0,.031,.289),brown),
        text("TR • 59",(0,.035,.293),.031,ink,rot=(0,0,0),font="Barlow-Bold")])
    for i in range(9):
        vent=box("Vent",(.008,.078,.004),(-.07+.017*i,.14,.289),M.gasket)
        vent.parent=dispenser
    for sign in (-1,1):
        rod("Running light",(.094*sign,-.088,.151),(.094*sign,-.114,.151),.011,
            M.pilot if sign<0 else green).parent=dispenser
    for message,f,g in [("05:58",1,161),("05:59",161,217)]:
        time=text(message,(0,-.121,.159),.03,orange)
        time.parent=dispenser
        for mark,hidden in [(0,True),(f,False),(g,True)]:
            time.hide_render=hidden
            time.keyframe_insert("hide_render",frame=mark)
    for j in range(2):
        r=rod("Roller",(-.053,-.101,.061+.022*j),(.053,-.101,.061+.022*j),.0095,M.brushed,20)
        r.parent=dispenser
    for i in range(3):
        hose("Mains" if i==0 else "Bell wire",M.gasket,.0046,
            [(.548,.093+i*.034,.927),(.608,.127+i*.045,.902),(.695,.003+i*.032,.889),
             (.751,.143+i*.074,.889),(.792,.352,.854),(.789,.403,.703),(.801,.371,.214)])
    # Machine receipt to read once the courier has gone.
    slip=box("Pink carbon",(.204,.123,.002),(.689,-.215,.883),pulp,.0007,rot=(0,0,9))
    text("KNIHA  IV",(.682,-.193,.885),.021,ink,rot=(0,0,9))
    text("14.03.2055",(.692,-.241,.885),.024,M.red,rot=(0,0,9),font="Barlow-Bold")


def stage(options):
    walls()
    desk()
    pager()
    register()
    source("Fluorescent",(-.144,.298,2.558),(.093,-.114,.824),25.,(.64,.891,1.),1.28,.198)
    source("Late shift",(.35,-.86,1.606),(0.,.346,1.33),7.9,(.45,.67,1.),.41,.51,False)
    source("Glass",(-1.2,.789,2.212),(-.22,1.72,1.31),29.,(.37,.67,.81),.51,.23)
    warm=source("Unlocked",(.548,1.586,1.267),(-.084,.31,1.33),1.,(1.,.268,.07),.16,.7)
    animate(warm.data,"energy",[(1,.21),(93,.21),(112,4.),(124,26.),(139,7.),(148,3.),(163,16.),(171,21.),(195,3.),(216,5.)])
    rim=source("Message",(-.315,.121,.974),(-.251,.14,.891),.07,(.56,.94,.16),.073,.024,False)
    animate(rim.data,"energy",[(1,.005),(27,.184),(46,.098),(57,.29),(77,.121),(80,.002),(186,.002),(189,.37)])
    return {}



def body(f):
    turn=key(f,(1,-4),(34,-4),(58,-9),(92,-6),(103,7),(131,25),(160,32),(178,36),(209,1),(216,-5))
    pitch=key(f,(1,9),(22,10),(59,16),(71,17),(94,13),(134,2),(175,3),(196,11),(216,19))
    breath=.49*sin(f*.181)+.123*sin(f*.527)
    return dict(seat=path(f,(1,(-.136,.528,.834)),(37,(-.142,.523,.828)),(68,(-.159,.506,.817)),(90,(-.166,.504,.817)),
        (130,(-.11,.554,.844)),(157,(-.092,.578,.849)),(181,(-.104,.573,.839)),(207,(-.085,.519,.821)),(216,(-.074,.503,.82))),
        hips=(turn,4.,0.),shoulders=(key(f,(1,3),(57,2),(96,-5),(109,17),(136,39),(161,36),(188,37),(205,9),(216,13)),
        pitch+breath,key(f,(1,-4),(59,-6),(74,-2),(101,2),(143,7),(152,3),(212,6))),
        look=(key(f,(1,-6),(23,-4),(38,-24),(73,-15),(98,-11),(112,53),(123,62),(144,56),(156,45),(180,55),(198,14),(216,6)),
              key(f,(1,21),(29,19),(34,32),(58,29),(90,24),(116,1),(141,-3),(171,2),(210,33)),
              key(f,(1,-5),(48,6),(75,-9),(112,-7),(132,5),(176,4),(198,-4),(216,4))),
        feet={"Right":((-.29,.551,.118),-7.,0.),
              "Left":(path(f,(1,(-.018,.456,.117)),(110,(-.018,.456,.117)),(118,(.039,.537,.134)),
                           (123,(.041,.606,.119)),(187,(.041,.606,.119)),(198,(.04,.542,.134)),(207,(.072,.438,.119))),
                      key(f,(1,14),(110,14),(123,56),(187,56),(207,21)),0.)})


def hands(side,f,loc,rot):
    if side=="Right":
        p=path(f,(1,(-.398,.298,.937)),(9,(-.386,.292,.947)),(21,(-.369,.29,.94)),(34,(-.357,.281,.942)),
                 (48,(-.321,.253,.98)),(58,(-.291,.212,.972)),(66,(-.29,.2,.958)),
                 (69,(-.29,.196,.949)),(76,(-.289,.194,.949)),(84,(-.299,.203,.966)),(108,(-.26,.196,1.009)),
                 (135,(-.112,.298,1.013)),(151,(-.078,.319,.963)),(178,(-.114,.302,.959)),
                 (192,(-.18,.283,1.027)),(207,(-.278,.227,1.018)),(216,(-.307,.215,.966)))
        d=path(f,(1,(.09,-1.,-.091)),(29,(.23,-1.,-.109)),(59,(.06,-1.,-.09)),(69,(-.042,-.98,-.14)),
                   (82,(.03,-.99,-.062)),(109,(.18,-.99,-.11)),(140,(.83,-.58,-.13)),(184,(.83,-.58,-.15)),(216,(.34,-1.,-.041)))
        lift=path(f,(1,(0,-.044,.0)),(34,(0,-.041,.0)),(67,(0,-.078,-.013)),(93,(0,-.044,.01)),(188,(0,-.031,0)),(216,(0,-.046,.009)))
        # The thumb, rather than the palm, depresses the rubber stop.
        p+=path(f,(1,(-.016,.035,.025)),(14,(-.014,.039,.028)),(28,(-.016,.036,.023)),
            (48,(-.038,.008,.046)),(58,(-.047,-.026,.056)),
            (66,(-.048,-.04,.059)),(69,(-.048,-.041,.055)),(72,(-.05,-.043,.051)),
            (76,(-.053,-.044,.046)),(78,(-.056,-.043,.048)),(84,(-.048,-.027,.062)),
            (97,(-.021,.004,.037)),(118,(0,0,0)),(155,(0,0,.009)),(178,(0,0,.009)),
            (187,(0,0,.003)),(210,(0,0,.03)),(216,(0,0,.044)))
        return dict(to=p,direction=d,normal=(.014,.027,1.),pole=(-.81,.75,-.47),lift=lift,bend=85.)
    p=path(f,(1,(.104,.264,.936)),(33,(.099,.268,.941)),(94,(.082,.276,.938)),(111,(.129,.32,.975)),
           (123,(.17,.548,1.062)),(132,(.153,.728,1.073)),(163,(.11,.799,1.089)),(181,(.15,.811,1.061)),
           (188,(.211,.721,1.07)),(201,(.16,.403,1.044)),(216,(.136,.241,.963)))
    d=path(f,(1,(.07,-1,-.069)),(102,(.07,-1,-.078)),(121,(.92,-.21,-.27)),(143,(.82,.72,-.61)),
           (187,(.87,.69,-.54)),(202,(1.,-.44,-.24)),(216,(.25,-.97,-.094)))
    normal=path(f,(1,(0.,0.,1.)),(101,(0.,0.,1.)),(129,(.63,-.32,.57)),(177,(.89,.4,.44)),(203,(.13,.07,.9)))
    p.z+=key(f,(1,.022),(33,.024),(62,.025),(94,.024),(111,0),(216,.01))
    return dict(to=p,direction=d,normal=normal,pole=(.47,.64,-.91),bend=81.)


def direct(tid,spec,scene,actors,n):
    move(actors["patient"],n,body,hands,"Shift change • nobody to sign")
    op_camera(scene,n,[(1,(.083,-1.201,2.066),(-.006,.064,1.109))],30.8,1.61,7.2,roll=-1.17)
    scene.view_settings.exposure=.41

