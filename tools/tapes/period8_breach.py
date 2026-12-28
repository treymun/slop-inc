"""The winter pull-back. Two separate camera teams lost at the last line."""
from period8_tools import *
import period8_tunic as kit
from period8_traverse import trench,conduit,slit,S,dust,bag_mesh
from period8_weather import hazy_sky,smoke
from period8_station import hurricane
import random


def _prepare_horde(s):
    s.update(pos=[-.451,5.6,.009],light_scale=.91,ambient_scale=.287)
    s["set_opts"].update(half=1.319,depth=1.772,length=10.571,sign=None,seed=198,
        mist=dict(h=1.111,d=.048,c=(.709,.573,.451)),no_clutter=True,
        iron=True,sun=.63,sky_light=97,shells=0)
    actor(s,14,"anger",[(1,.38),(23,.68),(47,.44),(76,.82),(108,.713),(146,.53),(171,.84),(199,.94)],
        [(1,-.61,.115),(42,-.27,.05),(68,.77,.13),(89,.079,.713),(126,.58,.08),
        (151,-.53,-.13),(173,-.51,-.38),(189,.061,.19)], [32,78,158],hat=False,cut="short04",
        gripL=[(1,.74),(22,.54),(65,.48),(88,.71),(121,.27),(147,.55),(197,.14)],
        gripR=[(1,.31),(22,.51),(98,.32),(138,.71),(181,.11),(186,.41),(193,.11)])
    bend(s,pose("Head","x",(1,-5),(21,6),(61,-42),(74,-32),(95,-24),(121,4),
         (156,-21),(169,-36),(181,-39),(193,-55),(200,-43)),
         pose("Head","y",(1,-21),(18,23),(54,11),(75,26),(106,21),(133,-11),(164,-9),(184,23),(199,17)),
         pose("Spine","y",(1,-6),(47,13),(101,-7),(117,7),(156,-5),(187,11)),
         pose("RightArm","z",(1,-11),(28,4),(46,-8),(97,14),(137,4),(155,-1)),
         pose("LeftArm","x",(1,4),(42,21),(67,29),(97,16),(121,7),(173,-24),(197,-35)))
    s["reach"]=[dict(bone="RightForeArm",keys=[
        [142,[-.631,2.65,1.117],0],[166,[-.704,1.77,1.337],.41],[175,[-.613,1.415,1.222],.914],
        [182,[-.537,1.261,1.128],1],[186,[-.582,1.198,1.111],1],
        [193,[-.526,1.108,1.006],.938],[199,[-.518,1.086,.987],.46]])]
    # The three men in pursuit originally stood stock still for almost
    # four seconds. Give them different lengths of stride and separate starts.
    for j,c in enumerate(s['extras']):
        c['pos']=[[.481,6.57,-.021],[.027,7.247,.009],[-.791,8.428,-.019]][j]
        c["sway"]=.009
        if j in (0,2):
            hold=7 if not j else 23
            c["clips"]=[dict(clip="walking_man",src="../meshy/soldier_walking.glb",
                **{"from":.8,"to":25.6},loops=6,hold=hold,speed=.452+.017*j)]
            c["path"]=[[1,[0,0,0]],[hold,[0,0,0]],[200,[.084,-4.567-.054*j,0]]]
            c['path_linear']=True
        else:
            c["clips"]=[dict(clip="Stumble_Walk",src="gown_lib0.glb",loops=2,speed=.531,
                hold=21,accumulate=True,keep=True,**{"from":0,"to":61})]
        who=[1,4,11][j]
        actor(c,who,["dread","weak","numb"][j],[(1,.77),(52+j*11,.45),(119,.885),(169,.741)],
            [(1,-.22*j,-.13),(87,.11*j,.16),(156,-.1,.11)],[],hat=True,hair=False,
            gripR=[(1,.27),(76,.52),(145,.767),(189,.14)],gripL=[(1,.59),(106,.31),(199,.717)])
        bend(c,pose("Head","z",(1,-17+j*13),(60+j*11,21-19*j),(128,-22+j*8),(174,-3),(200,-14+j*16)),
            pose("Head","y",(1,-18+19*j),(31+11*j,18),(91,-17-j*4),(153,12),(196,-11+j*6)),
            pose("Head","x",(1,18 if j!=1 else 5),(48,12-j*4),(76,-27 if j==1 else 2),(131,3),(185,11)),
            pose("Spine","x",(1,8+j*2),(68,1),(93,7),(151,11),(199,6)),
            pose("RightArm","z",(1,-11+5*j),(48,-19),(103,9),(144+9*j,-14),(185,-10)),
            pose("LeftArm","x",(1,13+j*9),(63,29),(100,9),(127,13),(176,19+j*8),(198,26)))
    directions(s,"First a view over the split gate, then the ground among the boots. The operator ducks under a ladder to see what hits the latch.",
        [(1,'high wind in broken boards'),(14,'single heavy heel'),(31,'three sets of boots answer'),
         (57,'single strained voice'),(84,'splice to the ground'),(96,'timber cracks and buckle shakes'),
         (112,'cut to ladder'),(129,'operator ducks, ladder creaks'),
         (151,'metal bolt begins to slip'),(181,'hand strikes rail'),
         (186,'latch gives'),(193,'gate drops against ladder, wood splinters'),(198,'running breath')],
         dye='rose',cuts=[84,112],wear=1.047,grab=193,splice_strength=1.03)


def ladder(x,y,top,yaw):
    timber=layered("Seasoned oak",(.046,.029,.012),(.208,.158,.078),7,.024,.849)
    rust=L.mat("Rivet",(.104,.078,.054),rough=.42,metal=.641)
    root=pivot("Broken ladder",(x,y,top),yaw)
    for d in (-1,1):
        box("Ladder rail",(.074,3.54,.089),(.231*d,0,0),timber,root,edge=.009)
    for j in range(11):
        v=-1.582+j*.321
        if j==4:
            prop(rod("Broken rung",(-.218,v,-.01),(-.104,v-.052,-.054),.02,timber,.013),root)
            prop(rod("Broken rung",(.218,v,-.011),(.043,v+.022,-.023),.02,timber,.016),root)
        else:
            prop(rod("Rung",(-.241,v,0),(.241,v,0),.021,timber),root)
        for d in (-1,1):
            prop(L.cyl("Peg",.008,.012,(.27*d,v,0),rust,12,(0,90,0)),root)
    return root


def _horde(s,scene,actors,n):
    a=actors['patient']
    kit.dress(a,False,True,True,brace=True)
    for j in range(3):
        kit.dress(actors['extra'+str(j)],["steel","cap","steel"][j],True,
                  False,[-5,-2,6][j],brace=(j==1))
    palm(a,'Right',[(164,0,(.148,-.85,-.33),(1,0,0)),(175,.52,(.16,-1.,-.165),(1,0,0)),
        (181,1.,(.09,-1.,-.139),(1,0,0)),(186,1.,(.17,-1.,-.069),(1,0,0)),
        (195,.43,(.219,-1.,-.38),(1,0,0)),(200,0,(.27,-1.,-.41),(1,0,0))])
    half,end,h=trench(s,n,198)
    hazy_sky((.619,.502,.354))
    conduit(half,1.88,6.11,-1,1.634)
    for ob in scene.objects:
        if ob.name.startswith("puddle"):
            ob.hide_render=True
    wood=S.M_timber()
    iron=layered("Catch iron",(.026,.019,.014),(.163,.105,.06),8,.012,.581,.697)
    box("Head post",(.128,.128,1.714),(-.994,1.179,.857),wood)
    box("Broken post",(.136,.126,.763),(-.191,1.119,.381),wood,rot=(-8,0,0))
    bar=pivot("Splinter gate",(-.946,1.171,.123))
    for i in range(5):
        high=1.01-.016*i
        box("Picket",(.141,.079,high),(.068+i*.151,0,high*.49),wood,bar,edge=.004)
    for z in (.192,.817):
        box("Holdfast",(.796,.047,.094),(.366,-.067,z),wood,bar)
        box("Bolt",(.144,.023,.047),(.039,-.095,z),iron,bar)
    for i in range(6):
        x=.598+.019*i
        prop(rod("Tooth",(x,0,.912),(x+.003,0,1.002+.062*sin(i*7.82)),.011,wood,.0012),bar)
    bolt=prop(pivot("Bolt",(.644,-.079,.602)),bar)
    box("Bolt plate",(.118,.027,.083),(0,0,0),iron,bolt)
    prop(rod("Sliding hasp",(-.039,-.031,0),(.117,-.031,0),.014,iron),bolt)
    for x in (-.02,.05):
        prop(L.cyl("Catch",.017,.047,(x,-.021,0),iron,20,(90,0,0)),bolt)
    roof=ladder(.017,.881,1.943,68)
    for x in (-.608,-.151,.029):
        prop(rod('Frayed cord',(x*.34,-.235,0),(x*.38,-.271,-.246+.131*x),.007,iron),roof)
    for f in range(1,n+1):
        release=value([(1,0),(180,0),(184,6),(188,14),(193,27),(196,23),(200,24)],f)
        key(bar,f,angles=(release,0,1.14*sin(.211*f)))
        key(bolt,f,angles=(0,.084*f+value([(1,0),(151,0),(181,6),(186,59),(200,77)],f),0))
        key(roof,f,angles=(5+2.017*damp(f,128,16,14)+4.6*damp(f,193,12,14),0,68))
    # An insert with a canister thrown by the boards shifting underfoot.
    tin=layered("Crushed tin",(.063,.044,.025),(.28,.229,.155),5,.015,.339,.653)
    cap=pivot("Spent case",(-.71,3.69,.13))
    rings("Case",[(.005,.005,-.121),(.071,.071,-.12),(.073,.073,-.117),(.072,.072,-.101),
          (.073,.073,-.088),(.073,.073,.099),(.075,.075,.114),(.069,.069,.118),(.067,.067,.082)],tin,cap)
    for f in range(1,n+1,2):
        r=value([(1,0),(94,0),(114,1)],f)
        key(cap,f,(-.662-.16*r,3.646-.158*r,.122+.073*abs(damp(f,95,18,7))),
            (83+2.94*damp(f,95,18,8),270*r,29+39*r))
    dust(95,(-.536,3.582,.119),(-.217,-.239,-.013),26,13,.39,24,4)
    dust(185,(-.48,1.119,1.039),(.032,-.428,-.249),47,9,.14,20,5)
    panel((.147,8.466,2.517),(.031,4.668,1.094),424,1.04,(1,.581,.298))
    panel((-.987,3.086,2.341),(-.221,4.318,1.196),61,.679,(1,.698,.383))
    panel((.976,2.145,1.916),(-.19,1.732,1.442),59,.739,(1,.738,.473))
    panel((.293,.146,1.987),(-.302,1.43,1.488),18,.719,(.761,.793,.832),False)
    scene.view_settings.exposure=-.16
    def retreat(f):
        if f<84:
            loc=value([(1,(.947,1.736,2.377)),(39,(.826,1.451,2.221)),(81,(.473,1.309,2.07))],f)
            return loc,(-.058,5.088-.0091*f,1.161),46,-1.813,a["bp"]["Head"][f-1]
        if f<112:
            return (-.52,2.826,.165),(-.388,3.695,.223),32,2.6+6.44*damp(f,95,16,11),(-.527,3.563,.157)
        loc=value([(112,(-.027,.558,1.373)),(128,(-.283,.129,.928)),(147,(-.213,-.071,1.038)),
             (172,(-.134,-.178,1.177)),(186,(-.227,-.215,1.194)),(198,(-.361,-.546,.914))],f)
        aim=value([(112,(-.246,3.36,1.341)),(129,(-.145,2.48,1.428)),
              (154,(-.075,2.113,1.249)),(185,(-.244,1.515,1.246)),(200,(-.126,1.417,1.346))],f)
        return loc,aim,32,-1.+2.71*damp(f,128,16,15)-5.6*damp(f,193,13,7),a["bp"]["Head"][f-1]
    operate(scene,n,retreat,4.82,.84)


def _prepare_rise(s):
    # Keep the climb up the cut steps in place. The pit and step profiles
    # carry the change in height until the hand takes the upper rail.
    s.update(pos=[.013,.618,.017],inplace=1.,light_scale=.934,ambient_scale=.271)
    s["clips"][0].pop("accumulate",None)
    s['set_opts'].update(half=1.021,length=7.81,depth=1.921,seed=97,
        mist=dict(h=1.109,d=.062,c=(.642,.52,.387)),iron=False,shells=0,
        sky_light=49,sun=.37,no_clutter=True,sign=None)
    s["path"]=[[1,[.041,.226,-1.093]],[14,[.018,.063,-.951]],[28,[.009,-.218,-.631]],
        [43,[.024,-.179,-.638]],[62,[.017,-.128,-.51]],[84,[.064,-.148,-.322]],
        [109,[.006,-.127,-.115]],[122,[.011,-.026,.008]],[140,[.016,-.039,.022]],
        [160,[.011,-.036,.123]],[181,[.024,-.059,.146]],[200,[.018,-.075,.012]]]
    actor(s,12,"gasp",[(1,.06),(52,.28),(79,.34),(121,.26),(133,.64),(156,.74),(191,.53)],
          [(1,.3,-.4),(66,.42,-.26),(83,.41,.28),(105,-.42,.21),(129,.06,.23),
           (154,.02,.57),(177,-.22,.53),(193,.37,.34)],
          [61,116],hat=False,cut="receding",
          lids=[(1,1.),(66,.927),(82,.312),(92,.12),(123,.018)],
          gripL=[(1,.47),(61,.86),(87,.132),(112,.36),(143,.11),(184,.614)],
          gripR=[(1,.33),(25,.14),(38,.08),(49,.52),(62,.31),(89,.47),
                 (114,.62),(133,.17),(166,.03),(178,.096),(184,.74),(192,.68)])
    bend(s,pose("Head","x",(1,21),(57,2),(72,16),(86,-22),(104,-29),(124,-14),(141,-12),
              (158,-21),(172,-26),(192,-21)),
         pose("Head","z",(1,0),(67,11),(86,19),(113,17),(127,-4),(175,-3),(196,6)),
         pose("Head","y",(1,0),(52,16),(74,41),(97,18),(113,1),(143,-17),(166,-31),(184,-19)),
         pose("Spine01","x",(1,8),(30,16),(49,1),(88,9),(126,0),(160,-16),(198,-6)))
    s["reach"]=[dict(bone='RightForeArm',keys=[
        [1,[-.232,.59,.37],.61],[14,[-.2,.414,.743],.9],[26,[-.191,.177,1.053],1],
        [33,[-.187,.073,1.123],1],[44,[-.19,.056,1.071],1],[61,[-.197,.062,1.078],1],
        [77,[-.213,.073,1.073],1],[104,[-.193,.073,1.084],.97],[116,[-.273,.16,1.132],.61],
        [121,[-.263,.241,1.023],.14],[129,[-.268,.227,1.074],.95],[149,[-.211,.117,1.169],.79],
        [165,[-.138,-.073,1.141],1.],[176,[-.121,-.149,1.183],1.],
        [182,[-.12,-.137,1.168],1.],[190,[-.163,-.029,1.278],.92],[200,[-.19,.231,1.272],.84]]),
        dict(bone="LeftForeArm",keys=[[1,[.281,.414,.63],.57],[48,[.318,.382,.851],.89],
        [62,[.301,.189,1.011],1.],[81,[.314,.104,1.053],1.],
        [108,[.304,.114,1.047],1.],[122,[.403,.219,1.019],.46],
        [132,[.387,.281,1.246],.37],[143,[.388,.254,1.234],.91],[164,[.364,.184,1.05],.91],
        [182,[.354,.121,1.064],1.],[200,[.412,.18,1.05],.71]])]
    directions(s,"The watch left its box on a ledge at the top of the cut steps. Listen for the leather before anything can be seen over the bags.",
        [(1,'slow drip in a cut in the earth'),(14,'something shifting on the steps'),
         (32,'leather scrapes loose grit'),(43,'rough glove presses sacking'),(55,'a few grains fall'),
         (66,'second hand finds a stitch'),(88,'load comes up onto a top step'),
         (109,'quiet creak of leather'),(123,'a splice closer to the lip'),
         (131,'ragged cry'),(154,'stumble in cloth'),(176,'leather strikes camera box'),
         (181,'operator loses the handle'),(192,'knuckle of the tripod clinks')],cuts=[123],dye="rose",
         grab=177,burn=196,wear=1.21,splice_strength=1.23)


def gauntlet(a,n):
    """Hide the hand colour under worn leather while keeping the separate
    live fingers, bend creases and whole course of the grasp."""
    obj=next((o for o in a['arm'].children if o.name.startswith("Fingers") and "Right" in o.name),None)
    if not obj:
        return
    m=layered("Soiled glove",(.016,.009,.007),(.133,.091,.05),9,.011,.616,.097,.12)
    obj.data.materials[0]=m


def _rise(s,scene,actors,n):
    a=actors['patient']
    kit.dress(a,False,True,False,brace=True)
    palm(a,'Right',[(9,0,(0,-1,.2),(1,0,0)),(22,.75,(.011,-.9,.62),(1,0,0)),
        (33,.99,(.033,-.711,.78),(1,0,0)),(41,1.,(-.07,-1,.074),(1,0,0)),(46,1.,(-.073,-1,.118),(1,0,0)),(82,1,(.147,-1,.1),(1,0,0)),
        (99,1.,(.081,-1,.091),(1,0,0)),(122,0.,(.11,-1,.13),(1,0,0)),
        (144,.31,(.12,-1,.14),(1,0,0)),(161,.91,(.21,-1,.31),(1,0,.1)),
        (174,1,(.147,-.91,.19),(.9,.096,.03)),(183,1,(.004,-1,.1),(1,.11,.02)),(200,.2,(.21,-.91,.27),(1,.07,.291))])
    palm(a,'Left',[(39,0,(0,-1,.21),(-1,0,0)),(62,.65,(0,-.96,.49),(-1,0,0)),
        (75,1.,(.041,-1,.137),(-1,0,0)),(105,1.,(.13,-1,.113),(-1,0,0)),
        (126,.31,(.02,-1.,.29),(-1.,0,0)),(147,.68,(-.29,-1.,.091),(-1,0,0)),
        (167,1.,(.04,-1.,.113),(-1,0,0)),(200,.74,(.05,-1.,.126),(-1.,0,0))])
    half,end,h=trench(s,n,97,boards=False)
    hazy_sky((.717,.528,.376),scale=6.981)
    sky=bpy.data.objects.get('sky')
    if sky:
        sky.scale.x*=2.081
    timber=S.M_timber()
    for ob in scene.objects:
        if ob.name.partition('.')[0] in ("mud","duckboard","puddle"):
            ob.hide_render=True
    for j in range(6):
        y=1.677-.24*j
        z=-1.274+.226*j
        box("Climb",(.923,.242,.084),(0,y,z),timber,edge=.009)
        box("Riser",(.913,.067,.23),(0,y-.103,z+.136),timber)
    box("Floor",(2.07,6.019,.08),(0,4.875,-.03),timber)
    rng=random.Random(794)
    cover=layered("Damp sacking",(.084,.051,.03),(.394,.304,.196),5,.009,.88,0,.169)
    hemp=layered('Jute twine',(.102,.071,.044),(.337,.267,.151),9,.01,.951)
    # A retaining wall of bags. One bag compresses under the right hand.
    for j in range(6):
        for i in range(-2,3):
            bag=bag_mesh("Rampart",cover,rng)
            bag.location=(i*.481+.214*(j%2)+.009*rng.random(),-.031+.021*rng.random(),.084+j*.172)
            bag.rotation_euler.y=rng.uniform(-.04,.04)
            bag.rotation_euler.z=rng.uniform(-.137,.137)
            if j in (4,5):
                # Stitch each sack along a low, arcing, reinforced seam.
                # Follow the same fill profile as the jute. The thread
                # comes down with the fabric under the weight of the glove.
                def point(t):
                    q=max(.02,1-t**4)
                    height=.008*t*t+.009*cos(7*t+i)+.006
                    return V((.274*t,-.161*(.72+.28*q)-.002*cos(3*t),height))
                prop(rope("Turned edge",[point((k-32)/33) for k in range(65)],hemp,.0036),bag)
                for stitch in range(-14,15):
                    p=point(stitch/15.)
                    prop(rope("Saddle stitch",[p+V((-.004,.006,.012)),p+V((-.0001,-.005,.001)),
                        p+V((.004,.007,-.009))],hemp,.0012),bag)
                for side in (-1,1):
                    prop(rope("Binding",[(.256*side,.126*cos(t),.012+.056*sin(t))
                        for t in (k*tau/24 for k in range(25))],hemp,.004),bag)
            if j==5 and i==-1:
                for f in range(1,n+1,2):
                    d=value([(1,1.08),(38,1.08),(46,.956),(78,.851),(113,.891),(121,1.04),(161,1.036)],f)
                    key(bag,f,scale=(1.+.031*(1.-d),1.,d))
    for j in range(3):
        dust(34+10*j,(-.213,-.107,1.057),(-.047,-.223,-.65),13,j,.17,19)
    dust(175,(-.126,-.133,1.046),(.251,-.218,-.131),21,1,.21,21)
    slit(-.978,2.453,1.68,-19)
    conduit(half,.391,4.919,1,1.432)
    panel((-.769,.961,1.921),(-.021,.153,1.214),97,.416,(.984,.647,.354))
    panel((.751,1.716,1.894),(.017,.292,1.069),37,.713,(.937,.817,.658))
    panel((.462,-.61,1.344),(.004,.329,1.144),9.5,.482,(.731,.854,.914),False)
    scene.view_settings.exposure=-.286
    scene.camera.data.clip_start=.015
    def watch(f):
        if f<123:
            loc=value([(1,(-.351,-1.334,1.112)),(58,(-.347,-1.331,1.114)),
                  (109,(-.257,-1.219,1.107))],f)
            aim=value([(1,(-.134,.13,1.185)),(46,(-.134,.13,1.185)),(82,(0,.186,1.221)),(115,(.017,.221,1.298))],f)
            return loc,aim,49,-1.12,focus((-.167,.036,1.054),a['bp']['Head'][f-1],value([(1,0.),(72,.03),(106,.871)],f))
        p=value([(123,(.194,-.823,1.362)),(150,(.014,-.739,1.362)),
            (173,(-.112,-.396,1.199)),(179,(-.127,-.402,1.193)),
            (187,(-.207,-.617,1.12)),(200,(-.273,-.678,1.065))],f)
        target=value([(123,(.031,.381,1.367)),(139,(-.011,.211,1.317)),(163,(.034,.142,1.154)),
              (177,(-.065,.18,1.112)),(187,(.014,.167,1.517)),(198,(.013,.653,1.726))],f)
        shift=damp(f,176,9,9)
        roll=value([(123,1.13),(155,-2.136),(174,.691),(185,29),(197,21.94)],f)
        return p,V(target)+V((.126*shift,.0,.159*shift)),33,roll+5*shift,focus(a['bp']['Head'][f-1],
            a['bp']['RightHand'][f-1],value([(123,0),(162,.01),(176,.67),(182,.41),(193,0)],f))
    operate(scene,n,watch,4.351,.207)


ROLL={'ab_risen':(_prepare_rise,_rise),'ab_horde':(_prepare_horde,_horde)}
