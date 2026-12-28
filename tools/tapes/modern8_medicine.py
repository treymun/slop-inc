"""Last bottle. Start with the letters in sharp relief, catch the capsule
rattle at the basin and pan too slowly to see the beginning of the fit."""
from modern8_practical import *


def prepare(tid,s):
    slate(s,"vhs","A close-focus consumer camcorder tries to read his prescription, follows the failing grip to the wet sink and almost misses the fit.",
        [(1,"tired bathroom fan and compressor"),(13,"thin foil crackles beside the microphone"),
         (39,"two pills against plastic"),(50,"painful gulp"),(67,"rattle in his open hand"),
         (76,"bottle clicks against enamel"),(80,"second cap impact, loose roll"),
         (102,"first cough against shirt cuff"),(136,"worse double cough"),(177,"drain gurgles under a held breath")])
    s["scan8"].update(strain=104,grab=77,wear=.86)
    s["set_opts"].update(bulb_e=58.,bottles=[])
    s.pop("props",None)
    s["fx"].pop("droplets",None)
    s["reach"][0]["keys"]=[[1,[.121,.947,1.381],1.],[22,[.125,.938,1.394],1.],
          [38,[.109,.928,1.44],1.],[46,[.088,.91,1.457],1.],[56,[.091,.907,1.396],1.],
          [68,[.097,.998,1.206],1.],[76,[.103,.974,1.121],1.],[87,[.132,.94,1.075],.82],
          [98,[.179,.89,1.023],0.]]
    s["pose_add"][0]["keys"]=[[1,6],[24,7],[39,-7],[49,-8],[60,3],[88,12],[97,0]]
    act(s,9,"pain",[(1,.2),(38,.52),(53,.48),(70,.81),(83,.96),(97,.33),(138,.71),(179,.94)],
        [(1,.27,-.6),(28,.26,-.26),(54,.08,-.59),(84,.18,-.96),(101,-.5,-.03),(123,-.54,-.37),(176,.2,-.67)],
        blink=[23,57,97,114,139,153,168,193],shirt="terminal",tie_clip=True,pocket=False,
        gripR=[(1,.74),(23,.79),(49,.76),(57,.78),(63,.67),(66,.48),(70,.03),(77,.09),(90,.41),(169,.18)],
        gripL=[(1,.32),(100,.32),(106,.61),(134,.71),(190,.57)])
    mark(s,[(1,(.614,1.225,1.03),(.225,1.295,.947)),(19,(.638,1.218,1.041),(.223,1.291,.949)),
            (39,(.659,1.268,1.448),(.062,.766,1.469)),(56,(.633,1.247,1.5),(.086,.802,1.392)),
            (79,(.667,1.187,1.329),(.121,1.025,.978)),(89,(.689,1.179,1.217),(.118,1.055,.946)),
            (104,(.729,1.146,1.335),(-.019,.659,1.322)),(123,(.776,1.115,1.417),(-.009,.622,1.334)),
            (154,(.808,1.176,1.51),(-.027,.681,1.244)),(198,(.813,1.177,1.471),(-.012,.624,1.27))],
          [(1,53),(20,54),(34,35),(55,34),(72,39),(85,48),(107,32),(157,38),(197,36)],.0039,1.08,71)


def prescription(tag,cap=True):
    o=empty("8 "+tag)
    white=M("8 Cap",(.705,.671,.561),rough=.319)
    amber=M("8 Amber",(.374,.115,.024),rough=.165,spec=.66)
    red=M("8 Safety line",(.384,.021,.014),rough=.39)
    patina=M("8 Marking",(.037,.027,.013),rough=.43)
    tan=M("8 Label",(.532,.502,.416),rough=.83)
    for r,h,z,m in [(.024,.091,-.01,amber),(.0244,.051,-.012,tan),(.0247,.007,.011,red),
                    (.0247,.002,-.033,patina),(.023,.009,.036,amber),(.022,.009,.042,amber)]:
        cylinder("8 Bottle",r,h,(0,0,z),m,32).parent=o
    for i in range(4):
        cylinder("8 Label rule",.0246,.00086,(0,0,-.026+i*.0032),patina,32).parent=o
    ring("8 Seam",(0,0,-.052),.023,.00142,amber,parent=o)
    if cap:
        cylinder("8 Push cap",.026,.0165,(0,0,.046),white,40).parent=o
        ring("8 Seam",(0,0,.052),.025,.0013,white,parent=o,facets=32)
        for k in range(40):
            a=k*tau/40
            box("8 Rim",(.0018,.002,.013),(.026*cos(a),.026*sin(a),.045),white,0.,(0,0,a),o)
        print_on("8 Lift","PRESS",(0,0,.0544),.008,patina,(0,0,0),o)
    return o


def ballistics(a):
    prop=prescription("Last refill")
    hand=glove_space(a)
    grip=Matrix.Translation((.089,.014,-.043))@Matrix.Rotation(-pi/2,4,'X')
    matrices=[m@grip for m in hand[:67]]
    start=matrices[-1]
    x,y,z=start.translation
    q=start.to_quaternion()
    floor=.915
    # Rim and cap have different rolling radii. A hard landing on one end
    # sets the bottle precessing before the second impact.
    for k in range(1,134):
        advance=1.-exp(-.121*k)
        drag=1.-exp(-.055*max(0,k-8))
        x1=x+.035*advance-.085*drag
        y1=y+(.055*advance+.029*drag)
        rot=Quaternion((0.,0.,1.),-.86+.39*drag)@Quaternion((1.,0.,0.),pi/2)
        rot=rot@Quaternion((0.,0.,1.),-2.83*drag-.31+.073*exp(-.17*max(0,k-9))*sin(k*1.7))
        t=min(1.,k/10.)
        rot=q.slerp(rot,t)
        z0=max(floor+.033*abs((rot@U).z),z-.0031*k-.00545*k*k)
        if k>7:
            z0+=.026*max(0.,sin((k-7)*pi/4.1))*exp(-.23*(k-7))
        matrices.append(Matrix.Translation((x1,y1,z0))@rot.to_matrix().to_4x4())
    fasten(prop,matrices,(0,0,0))


def packets():
    hide("rx_carton.","blister","dm_shaver_l")
    for o in bpy.context.scene.objects:
        if o.name=="rx_carton":
            o.hide_render=True
    chrome=M("8 Mixer",(.278,.271,.256),metal=.81,rough=.205)
    milk=M("8 Enamel",(.463,.452,.369),rough=.28)
    foil=M("8 Foil",(.641,.617,.58),rough=.241,metal=.73)
    water=M("8 Scale",(.391,.312,.171),rough=.157,alpha=.391)
    box("8 Counter",(.732,.426,.011),(0,1.186,.881),milk,.003)
    # Slightly used strip, one opened dome, attached foil and bent flap.
    for j in range(2):
        tray=empty("8 Strip",(.212+.078*j,1.118+.013*j,.888))
        tray.rotation_euler.z=.26-.61*j
        box("8 Blister strip",(.069,.124,.002),(0,0,0),foil,.001,parent=tray)
        for i in range(6):
            x=(i%2-.5)*.028
            y=(i//2-1)*.039
            if (i+2*j)%4:
                sphere("8 Dome",(x,y,.002),.0096,foil,(.82,1.32,.79),tray)
            else:
                cylinder("8 Broken seal",.011,.001,(x,y,.0017),chrome,15).parent=tray
                box("8 Peeled strip",(.019,.016,.0007),(x,y+.011,.008),foil,.00032,(1.09,0,.2),tray)
    rng=Random(260)
    ring("8 Water ring",(.304,1.299,.887),.042,.0018,water,parent=None,facets=44)
    for j in range(46):
        x,y=rng.gauss(.29,.029),rng.gauss(1.267,.037)
        sphere("8 Spill",(x,y,.8865),rng.uniform(.001,.0056),water,(1,1.24,.44))
    for i,(x,y) in enumerate([(-.231,1.193),(-.297,1.142),(-.198,1.24)]):
        vial=prescription("Old refill",i!=1)
        vial.location=(x,y,.942)
    # Embossed fold and small print on the old carton.
    box("8 Tuck end",(.052,.189,.002),(.198,1.3,1.001),milk)
    for k in range(19):
        box("8 Barcode",(.034,.001 if k%3 else .002,.00055),(.211,1.215+.003*k,1.0022),chrome,0.)
    print_on("8 Job code","24 - M / 97",(.198,1.324,1.00247),.011,chrome,(0,0,90))
    vial=prescription("Old refill")
    vial.location=(-.291,1.277,.942)


def direct(tid,s,scene,actors,n):
    packets()
    bulb=bpy.data.objects.get("bulb.001")
    if bulb:
        intensity(bulb,[(1,41),(31,42),(49,39),(51,12),(54,26),(60,39),(77,21),(90,28),(127,39),(179,34)])
    fill=aim(lamp("8 Door light","AREA",(.826,-.056,1.741),(.45,.636,.918),21,.621),(.02,.776,1.169))
    fill.data.use_shadow=False
    warm=aim(lamp("8 Medicine strip","AREA",(.165,1.314,1.66),(1.,.662,.33),16.,.416,.044),(.123,.624,1.11))
    intensity(warm,[(1,16.),(42,13.),(53,4.),(74,8.),(78,5.),(91,16.),(185,14.)])
    focus(scene,[(1,.398),(17,.417),(23,.438),(36,.67),(51,.699),(79,.634),
                 (89,.631),(103,.768),(119,.854),(142,.948),(176,.925)],5.67)
    exposure(scene,[(1,-.48),(34,-.16),(55,.09),(78,-.14),(104,.08),(162,-.13),(199,.01)])


def postcast(tid,s,scene,actors,n):
    ballistics(actors["patient"])

