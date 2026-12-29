"""Field cameras. Separate scenes within the same surviving roll."""
from period8_tools import *
import period8_tunic as kit
import period8_traverse as front
from period8_traverse import trench,dust,slit,board_sign,conduit


def _prepare_cough(s):
    o=s['set_opts']
    o.update(seed=29,half=1.12,depth=1.81,firestep=False,shells=0,iron=False,sky_light=67,sun=.49,sign=None,
             mist=dict(h=.94,d=.049,c=(.78,.8,.56)))
    s.update(light_scale=.93,ambient_scale=.21)
    s['fx']['droplets'].update(count=22,mist=7,speed=1.6)
    actor(s,13,'gasp',[(1,.11),(15,.67),(30,.18),(41,.73),(61,.97),(72,.64),(92,.26),(114,.86),(146,.48)],
          [(1,.61,.37),(14,.04,-.2),(46,-.32,-.04),(75,-.8,.3),(102,-.42,-.35),(130,.64,.25),(149,-.8,.21)],
          [18,45,59,97,112],hat=True,
          gripL=[(1,.13),(13,.33),(17,.84),(42,.51),(62,.59),(78,.25),(98,.37),(118,.66),(148,.16)],
          gripR=[(1,.14),(42,.69),(65,.35),(111,.55),(150,.16)])
    bend(s,pose("Head","y",(1,24),(13,-8),(48,-7),(79,-11),(112,0),(125,13),(148,-21)),
         pose("Head","x",(1,-3),(12,1),(47,-2),(72,-5),(92,-9),(110,-20),(120,-13),(143,-41)),
         pose("Spine02","x",(1,-2),(14,1),(60,3),(75,-3),(114,3),(132,2),(149,-4)),
         pose("RightArm","y",(1,-5),(65,6),(91,-10),(143,4)))
    # Get the wrist clear of the old sculpted chest rig. Turn into a sleeve.
    s['reach']=[dict(bone="LeftForeArm",keys=[[1,[.34,.67,.88],0],[19,[.176,.52,1.373],.92],
        [56,[.17,.492,1.31],.96],[73,[.182,.488,1.35],.95],[106,[.176,.451,1.273],.94],
        [124,[.16,.479,1.319],.93],[149,[.341,.51,1.149],.86]])]
    directions(s,'The field operator peers through the entrance to a signal bay, backing off when the alarm sounds.',
        [(1,'wind through the signal wires'),(10,'operator boot scuffs wood'),(17,'first sudden intake of breath at the collar'),
         (41,'short cough'),(63,'double catch in throat'),(88,'signal wire pulls tight'),
         (115,'last muffled cough'),(122,'metal alarm rings, one strike'),(144,'breathing under the after-ring')],
        dye='gas',wear=1.13,edge_flare=.78)


def _cough(s,scene,actors,n):
    p=actors['patient']
    kit.dress(p,hat='cap',scarf=True,watch=True)
    half,end,h=trench(s,n,29)
    slit(-.935,-.532,2.038,-12)
    front.S.mist((-1.3,1.08,1.183,5.34,.72,2.27),.084,(.78,.831,.505))
    scene.view_settings.exposure=-.15
    conduit(half,-.14,2.39,1,1.88)
    board_sign("Signal Post","sign_gas.png",(-.817,1.925,1.492),(.413,.218),38)
    # Hanging gong. A field telephone operator strikes the pull-wire out of sight.
    metal=layered("Gong bronze",(.074,.051,.017),(.46,.305,.102),8,.021,.42,.65)
    iron=L.mat("Hanging iron",(.058,.039,.025),rough=.68,metal=.47)
    x=.807
    y=.585
    for d in range(4):
        path=[]
        for j in range(31):
            t=j/30
            path.append((-1.+2*t,.6+d*.162+.21*t,1.937+.084*d+.14*t-(.152+.019*d)*sin(pi*t)))
        rope("Crossing",path,iron,.006)
    box("Signal rack",(.074,.08,2.07),(1.,y+.02,1.035),front.S.M_timber())
    box("Cantilever",(.516,.075,.063),(.893,y,1.975),front.S.M_timber())
    gong=pivot("Gas alarm",(x,y,1.945))
    gong.rotation_euler.z=-.31
    prop(rod("Chain",(0,0,0),(0,0,-.278),.004,iron),gong)
    for r,depth,z,m in [(.159,.017,-.395,metal),(.142,.03,-.395,iron),(.137,.034,-.395,metal)]:
        prop(rolled(L.cyl("Alarm",r,depth,(0,0,z),m,48,(90,0,0)),.004),gong)
    prop(L.ball("Boss",.041,(0,0,-.395),metal,3),gong)
    bracket=pivot("Clapper",(.965,y+.059,1.833))
    prop(rod("Hammer stem",(0,0,0),(-.16,0,-.302),.008,iron),bracket)
    prop(L.ball("Hammer",.024,(-.16,0,-.302),iron,3),bracket)
    for f in range(1,n+1):
        key(gong,f,angles=(1.3*sin(.117*f)+11*damp(f,122,21,24),4*damp(f,122,13,25),-18))
        key(bracket,f,angles=(value([(1,17),(87,17),(91,22),(117,29),(122,-1),(126,14),(145,6)],f),0,0))
    dust(9,(-.3,.26,1.39),(.54,.104,-.22),24,3,1.06,57,29)
    dust(121,(.756,y,1.61),(-.35,.04,-.17),16,7,.41)
    panel((.495,1.78,2.048),(.1,.7,1.3),131,.68,(1,.967,.71),height=1.31)
    panel((-.71,-.405,1.986),(.1,.7,1.345),18,.71,(.81,.88,1),False)
    def eye(f):
        loc=value([(1,(-.596,-1.32,1.23)),(13,(-.39,-1.195,1.272)),(36,(-.338,-1.106,1.315)),
                   (82,(-.196,-.958,1.314)),(116,(-.145,-.912,1.287)),(132,(-.245,-1.166,1.38)),
                   (150,(-.294,-1.237,1.423))],f)
        aim=value([(1,(.15,.75,1.34)),(12,(.13,.75,1.343)),(42,(.081,.75,1.318)),
            (79,(.084,.695,1.381)),(104,(.082,.66,1.298)),(120,(.115,.726,1.297)),
            (133,(.31,.712,1.354)),(150,(.199,.68,1.361))],f)
        tremor=damp(f,122,14,10)
        return loc,V(aim)+V((tremor*.079,0,tremor*.042)),39,-1.5+tremor*2.35,p['bp']['Head'][f-1]
    operate(scene,n,eye,3.6,.83)


def _prepare_hive(s):
    s.update(light_scale=.98,ambient_scale=.33)
    o=s['set_opts']
    o.update(seed=18,half=1.328,depth=1.826,sky_light=118,sun=.93,
             sky_e=1.48,iron=True,shells=0,mist=dict(h=1.28,d=.045,c=(.69,.52,.38)),
             no_clutter=True,sign=None)
    # Survey lines on the revetment provide a fixed reference. They stop
    # looking at different things, tip their heads in unison, then advance.
    for j,c in enumerate([s]+s['extras']):
        side=j-1
        c['pos']=[side*.685,6.125-.15*(j==1)+.16*side,.026]
        c['yaw']=0
        c['path']=[[1,[0,0,0]],[58,[0,0,0]],[200,[0,-4.645,0]]]
        c['pose_add']=[pose("Head","x",(1,21+side*7),(26,18-side*7),(42,28),(49,-7),(57,1),(106,-2),(115,2),(187,-5)),
            pose("Head","y",(1,side*-26),(18,j*9-14),(42,-4*side),(55,14),(111,16),(120,-9),(186,-2)),
            pose("Head","z",(1,-side*6),(42,0),(54,17),(109,17),(118,-15),(174,-17),(187,-3)),
            pose("Spine","z",(1,-5*side),(31,3*side),(43,0),(67,1),(113,-2),(135,0),(193,2*side)),
            pose("Spine01","x",(1,4.5*side),(30,3),(47,-1),(61,0),(162,j*.7))]
        actor(c,[12,4,8][j],"numb",[(1,.16+j*.19),(37,.31),(48,.98),(111,.84),(123,.99),(192,.97)],
            [(1,side*.7,.18),(31,0,-.3),(47,0,.3),(54,.4,0),(113,.29,0),(118,-.2,.03),(188,0,0)],
            [13+j*7],hat=j!=2,cut="short04",
            gripL=[(1,.55*abs(side)),(45,.23),(55,.83),(130,.71),(176,.92)],
            gripR=[(1,.1+j*.17),(48,.62),(191,.94)])
    directions(s,'A locked survey camera watches three men lose their individual rhythms under the measuring wires.',
        [(1,'wind in ranging wire, faint brazier'),(23,'one buckle rattles'),(46,'all three chins rise, straps tighten'),
         (54,'three buckles check together'),(68,'first left heel on hollow treads'),(96,'right heel'),
         (115,'three collars turn together'),(138,'right heel on boards'),(157,'left heel'),
         (178,'broad right impact, dust'),(198,'three steps almost on the stand')],dye='rose',wear=.93,edge_flare=.41)


def _hive(s,scene,actors,n):
    for j,a in enumerate(actors.values()):
        kit.dress(a,hat=('steel','cap',False)[j],scarf=j==1,tilt=-6,watch=j==2)
    half,end,h=trench(s,n,18)
    wood=front.S.M_timber()
    iron=L.mat("Weathered survey pins",(.064,.052,.037),metal=.54,rough=.58)
    for side in (-1,1):
        for i in range(52):
            box("Widened duckwalk",(.65,.166,.041),(.687*side,.134+i*.179,.029),
                wood,rot=(0,-.54*side,1.36*sin(i)),edge=.004)
        x=1.155*side
        y=.77+.53*side
        box("Measuring stake",(.069,.072,1.97),(x,y,.961),wood,rot=(-9,-4*side,0))
        for i in range(5):
            rod("Eyelet",(x,y+.111,1.13-.105*i),(x-.112*side,y+.096,1.13-.105*i),.014,iron)
        for k in range(2):
            p=V((x-.068*side,y+.094,1.085-.14*k))
            q=V((x*1.08,6.9,1.7-.142*k))
            rope("Ranging wire",[p.lerp(q,i/50)-V((0,0,.52*sin(i*pi/50))) for i in range(51)],iron,.007)
        conduit(half,.3,5.651,side,1.65)
    # A tell-tale tag catches the footsteps beating on the duckboards.
    tagroot=pivot("Tally hinge",(1.054,1.391,1.124),-16)
    box("Deck tally",(.139,.011,.19),(0,0,-.095),wood,tagroot)
    for i in range(4):
        box("Chalk",(.007,.004,.093),(-.033+i*.021,-.006,-.084),L.mat("Chalk",(.49,.47,.383)),tagroot)
    box("Chalk",(.119,.004,.007),(0,-.006,-.09),L.mat("Chalk"),tagroot,(0,-22,0))
    for f in range(1,n+1,2):
        key(tagroot,f,angles=(1.62*sin(f*.184)+sum(amp*damp(f,t,16,13) for t,amp in
            [(69,2),(96,2.3),(114,3.5),(138,5),(157,7),(178,10),(197,11)]),0,-16))
    dust(137,(-.505,3.15,.16),(-.19,-.302,.018),14,5,.35)
    dust(177,(.732,2.048,.16),(.17,-.336,.03),18,6,.44)
    panel((-.18,7.231,2.471),(0,4,1.315),437,1.91,(1,.72,.412))
    panel((-.993,1.078,2.628),(0,2.81,1.25),65,1.03,(.93,.889,.92),False)
    panel((.388,-.486,1.318),(0,2.9,1.45),16,.69,(.97,.914,.91),False)
    # One fixed prime. Ring focus is anticipated by hand as the column draws close.
    def stand(f):
        focus_y=value([(1,6.07),(66,6.07),(112,4.154),(147,3.02),(177,1.803),(195,1.648)],f)
        return (.023,-1.762,1.17),(0,3.73,1.083),41,.32,(0,focus_y,1.414)
    operate(scene,n,stand,4.8,.046)


def _prepare_bite(s):
    s.update(light_scale=.97,ambient_scale=.38)
    o=s['set_opts']
    o.update(seed=43,depth=1.71,half=1.19,iron=False,moon=.34,
             sign=None,flare_z=6.81,flare_at=4,flare_e=1160,flare_x=.76,flare_y=3.55,shells=0,
             mist=dict(h=.66,d=.082,c=(.53,.58,.69)))
    actor(s,11,"pain",[(1,.17),(36,.63),(55,1),(89,.42),(133,.82),(169,.97),(208,.78)],
          [(1,-.63,-.55),(43,-.74,-.87),(54,.94,-.22),(91,.41,-.69),(155,-.33,.71),(194,-.84,-.18)],
          [21,53,126,158,177],hat=False,cut='short04',
          gripR=[(1,.16),(23,.34),(44,.55),(50,.82),(65,.25),(120,.44),(167,.49),(210,.31)],
          gripL=[(1,.2),(44,.56),(52,.91),(74,.28),(96,.36),(121,.19),(204,.41)])
    bend(s,pose("Head","y",(1,-13),(38,-25),(51,9),(82,13),(109,19),(132,0),(169,5),(196,-11)),
         pose("Head","x",(1,4),(32,12),(48,9),(73,6),(114,14),(127,-5),(155,-3),(170,1),(192,-9)))
    other=s['extras'][0]
    other['pos']=[.283,5.193,.045]
    other['yaw']=1.5
    actor(other,1,"weak",[(1,.71),(124,.63),(186,.9)],[(1,-.16,-.53),(108,-.44,-.26),(146,-.36,.09)],
          [65,166],hat=True)
    bend(other,pose("Head","x",(1,-5),(85,-18),(138,-28),(190,-31),(209,-38)),
         pose("Head","z",(1,-11),(44,13),(97,-11),(135,-6),(192,-3)),
         pose("Head","y",(1,0),(64,-18),(132,-12),(156,15),(179,-7),(200,-16)))
    # A broken binding at the end of the traverse arrests his right cuff.
    s['reach']=[dict(bone='RightForeArm',keys=[[1,[-.399,.848,.896],.83],[11,[-.418,.848,.911],1.],
        [39,[-.414,.849,.927],1.],[46,[-.407,.858,.93],1.],[52,[-.348,.939,.99],.37],
        [56,[-.207,.967,1.04],0.]])]
    directions(s,'A dispatch cameraman finds a torn cuff snagged in the binding and cuts across the bay as a follower emerges.',
        [(1,'quiet flooded trench, wind in frayed cord'),(12,'scratch at the cuff'),(29,'sleeve and webbing strain'),
         (51,'cord snaps and brass buckle kicks'),(69,'first quick breath'),(93,'quiet rear boot'),
         (122,'break in the negative'),(151,'wrapped footsteps at the corner'),(166,'caught breath, then a stumble'),
         (193,'other man close behind')],cuts=[122],dye='night',splice_strength=1.38,wear=1.12,grab=170)


def _bite(s,scene,actors,n):
    p=actors['patient']
    kit.dress(p,False,True,False)
    kit.dress(actors['extra0'],'steel',False,False,-12)
    half,end,h=trench(s,n,43)
    scene.view_settings.exposure=-.36
    post=slit(-.998,.848,.939,0)
    conduit(half,.82,3.1,-1,1.565)
    slit(.779,3.494,1.764,-1)
    board_sign("Exit","sign_alley.png",(.934,3.417,1.37),(.353,.167),-4)
    wood=front.S.M_timber()
    iron=layered("Knotted wire",(.079,.066,.043),(.33,.241,.151),7,.017,.44,.62)
    for j in range(7):
        x=.326+j*.017
        rod("Split timber",(x,-.017,.88),(x+.02,.002,.941+.054*abs(sin(j*1.32))),
            .013,wood,.0025).parent=post
    for i in range(4):
        rope("End whipping",[(-.711,.784,.861-.015*i),(-.578,.785,.875-.015*i),
             (-.578,.906,.875-.015*i),(-.676,.91,.856-.015*i)],iron,.0054)
    origin=V((-.579,.792,.858))
    strand=rod("Stretching wire",origin,origin+V((0,0,1)),.0055,iron)
    strand.rotation_mode="QUATERNION"
    knot=L.ball("Snag",.009,origin,iron,2)
    # The point is derived from the solved forearm after sitting on the stake.
    for f in range(1,n+1):
        if f<51:
            wrist=p['bp']['RightHand'][f-1]
            toward=(p['bp']['RightForeArm'][f-1]-wrist).normalized()
            endpt=wrist+toward*.048+V((-.04,-.01,0))
        else:
            u=f-51
            t=.4-(1-exp(-u*.57))*1.84+.35*damp(f,51,7,5)
            endpt=origin+.139*V((cos(t),.15*damp(f,51,7,6),sin(t)))
        d=endpt-origin
        strand.location=origin+d*.5
        strand.rotation_quaternion=d.to_track_quat("Z","Y")
        strand.scale.z=d.length
        for attr in ["location","rotation_quaternion","scale"]:
            strand.keyframe_insert(attr,frame=f)
        key(knot,f,endpt)
    dust(50,(-.52,.827,.926),(-.1,-.35,-.33),17,4,.56,19,4)
    panel((-.827,2.02,2.12),(.01,1.22,1.417),151,.522,(.51,.71,1.))
    panel((.81,-.183,1.762),(0,1.25,1.132),17,.798,(.773,.809,1),False)
    panel((.35,4.84,2.173),(.398,3.48,1.22),76,.671,(.621,.791,1))
    panel((-.676,2.246,1.62),(.31,3.,1.648),21,.487,(.71,.84,1.),False)
    panel((-.768,-.034,.894),(-.379,.91,.926),8,.267,(.761,.824,.96),False)
    def follow(f):
        if f<122:
            c=value([(1,(-.431,-.452,.958)),(39,(-.355,-.475,.963)),(64,(-.187,-.661,1.116)),
                    (112,(.163,-.653,1.185))],f)
            aim=value([(1,(-.187,.953,1.015)),(24,(-.182,.949,1.083)),(47,(-.222,.96,1.096)),
                (63,(.082,1.17,1.212)),(92,(.142,1.207,1.26)),(119,(.136,1.251,1.311))],f)
            focuspoint=focus((-.456,.893,.915),p['bp']['Head'][f-1],value([(1,0),(46,0),(64,1)],f))
            return c,aim,42,-1.14+4.7*damp(f,51,27,19),focuspoint
        c=value([(122,(.749,-.856,1.347)),(169,(.706,-.941,1.372)),(207,(.633,-1.12,1.411))],f)
        return c,(.163,1.178,1.287),43,1.86+3.1*damp(f,166,32,16),focus(p['bp']['Head'][f-1],
            actors['extra0']['bp']['Head'][f-1],value([(122,.0),(175,.0),(205,.94)],f))
    operate(scene,n,follow,3.81,1.22)


ROLL={'ab_bite':(_prepare_bite,_bite),'sy_coughing':(_prepare_cough,_cough),'ab_hive':(_prepare_hive,_hive)}


import period8_station
import period8_enamel
import period8_weather
import period8_runner
import period8_breach
import period8_parlour
import period8_relic
import period8_bog
import period8_cooper
import period8_marline
ROLL.update(period8_marline.ROLL)
import period8_mess
ROLL.update(period8_mess.ROLL)
import period8_lastport
ROLL.update(period8_lastport.ROLL)
import period8_watchlight
ROLL.update(period8_watchlight.ROLL)
import period8_lint
ROLL.update(period8_lint.ROLL)
import period8_tumble
ROLL.update(period8_tumble.ROLL)
import period8_stave
ROLL.update(period8_stave.ROLL)
import period8_duck
ROLL.update(period8_duck.ROLL)
import period8_ration
ROLL.update(period8_ration.ROLL)
import period8_flight
ROLL.update(period8_flight.ROLL)
import period8_relay
ROLL.update(period8_relay.ROLL)
import period8_courier
ROLL.update(period8_courier.ROLL)
import period8_reed
ROLL.update(period8_reed.ROLL)
import period8_tread
ROLL.update(period8_tread.ROLL)
import period8_gong
ROLL.update(period8_gong.ROLL)
import period8_postcard
ROLL.update(period8_postcard.ROLL)
import period8_glass
ROLL.update(period8_glass.ROLL)
import period8_roster
ROLL.update(period8_roster.ROLL)
import period8_stove
ROLL.update(period8_stove.ROLL)
import period8_seam
ROLL.update(period8_seam.ROLL)
import period8_damp
ROLL.update(period8_damp.ROLL)
import period8_berth
ROLL.update(period8_berth.ROLL)
import period8_night
ROLL.update(period8_night.ROLL)
import period8_sister
ROLL.update(period8_sister.ROLL)
import period8_boots
ROLL.update(period8_boots.ROLL)
import period8_gutter
ROLL.update(period8_gutter.ROLL)
import period8_pigeon
ROLL.update(period8_pigeon.ROLL)
import period8_signal
ROLL.update(period8_signal.ROLL)
import period8_pulley
ROLL.update(period8_pulley.ROLL)
import period8_slit
ROLL.update(period8_slit.ROLL)
import period8_counterfoil
ROLL.update(period8_counterfoil.ROLL)
import period8_vigil
ROLL.update(period8_vigil.ROLL)
import period8_entry
ROLL.update(period8_entry.ROLL)
import period8_receipt
ROLL.update(period8_receipt.ROLL)
import period8_roll
ROLL.update(period8_roll.ROLL)
import period8_opening
ROLL.update(period8_opening.ROLL)
import period8_borrowed
ROLL.update(period8_borrowed.ROLL)
import period8_chapel
ROLL.update(period8_chapel.ROLL)
import period8_crossing
ROLL.update(period8_crossing.ROLL)
import period8_quay
ROLL.update(period8_quay.ROLL)
import period8_barracks
ROLL.update(period8_barracks.ROLL)
import period8_office
ROLL.update(period8_office.ROLL)
import period8_cemetery
ROLL.update(period8_cemetery.ROLL)
import period8_market
ROLL.update(period8_market.ROLL)
import period8_manifest
import period8_parade
ROLL.update(period8_manifest.ROLL)
ROLL.update(period8_parade.ROLL)
ROLL['hi_wireless']=(period8_parlour.prepare,period8_parlour.direct)
ROLL.update(period8_relic.ROLL)
ROLL.update(period8_bog.ROLL)
ROLL.update(period8_cooper.ROLL)
ROLL.update(period8_breach.ROLL)
ROLL.update(period8_runner.ROLL)
ROLL.update(period8_weather.ROLL)
ROLL.update(period8_station.ROLL)
ROLL["ab_prion"]=(period8_enamel.prepare,period8_enamel.shoot)


def prepare(tid,s):
    ROLL[tid][0](s)


def direct(tid,s,scene,actors,n):
    ROLL[tid][1](s,scene,actors,n)

