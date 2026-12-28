"""After four. A six-second close view of a man unable to sleep."""
from period8_tools import *
from period8_berth import bunk
from period8_billet import boxroom,underground,shirt,stool,taper,typeon
from period8_traverse import dust


AXIS=(.437,.451,1.496)
LENGTH=.417
DIRECTION=(-.143,-.876,.436)
THUMB=(-.969,.104,.211)
WRIST=(.459,.617,.99436)


def prepare(s):
    underground(s,992,.039)
    s["set_opts"].update(day_e=.0,fill=.0,door_flash=[],door_flash_e=.0)
    s["set_opts"].pop("groundsheet",None)
    s.pop("pose_add",None)
    s.update(pos=[-.033,.589,.0],yaw=0.)
    high,ground=s["extras"]
    high.update(char="soldier",glb="soldier_lib0.glb",pos=[.421,1.319,1.307])
    ground.update(char="soldier",glb="soldier_lib0.glb",pos=[-.834,-.147,.132])
    for i,other in enumerate(s["extras"]):
        actor(other,[11,7][i],"still",[(1,.41),(42,.49),(63,.57),(91,.361),(141,.51)],
            [(1,.0,.0)],[],cut="short04",hat=False,tight_collar=False,
            lids=[(1,1.),(64,.961),(76,1.),(136,.957),(149,1.)],lod="support")
        turn=(-1.+2.*i)
        delay=41*i
        bend(other,pose("Head","y",(1,-9.*turn),(46+delay,-11.*turn),
             (64+delay,-31.*turn),(78+delay,-27.*turn),(127+delay,-25.*turn)),
             pose("Head","x",(1,-6.),(63+delay,-11.),(88+delay,-.3),(113+delay,-3.)))
    actor(s,13,"weak",[(1,.239),(18,.157),(32,.224),(41,.551),(47,.329),(57,.216),
          (74,.237),(88,.461),(123,.231),(131,.513),(154,.491),(167,.317),(178,.541)],
        [(1,.47,-.319),(9,.214,-.217),(22,.379,-.471),(34,.067,.437),
         (41,-.819,.581),(59,-.619,.113),(68,.396,-.311),(81,.417,-.337),
         (96,.511,-.413),(108,.373,-.347),(119,.41,-.517),(126,-.371,.317),
         (132,-.737,.659),(143,-.671,.211),(149,.476,-.114),(159,.231,-.169),
         (166,.563,-.331),(173,.291,-.219),(177,-.91,.43)],
        [],cut="short01",hat=False,tight_collar=False,
        lids=[(1,.551),(12,.797),(19,.931),(27,.994),(32,.866),(37,.14),(42,.071),
          (53,.361),(64,.469),(77,.223),(91,.37),(102,.551),(113,.717),
          (119,.91),(124,.631),(129,.011),(142,.243),(154,.511),(163,.683),(171,.921),
          (175,.97),(178,.014),(180,.17)],
        gripR=[(1,.41),(18,.257),(42,.771),(63,.434),(131,.719),(148,.247)],
        gripL=[(1,.281),(26,.169),(43,.417),(72,.213),(83,.011),(91,.011),
            (104,.011),(112,.117),(119,.349),(128,.117),(137,.561),(169,.241)])
    bend(s,pose("Head","x",(1,-9),(24,6),(33,5),(41,-24),(53,-9),(67,-11),
           (79,-3),(104,-9),(113,-1),(121,3),(130,-24),(139,-11),(162,-7),
           (173,-2),(179,-14)),
        pose("Head","y",(1,17),(18,19),(29,21),(37,-11),(43,-29),(54,-27),
           (68,19),(81,17),(117,16),(129,-24),(133,-27),(142,-19),
           (153,21),(166,13),(171,17),(176,17),(180,-8)),
        pose("Spine02","x",(1,-3),(21,2),(30,9),(41,-6),(57,-1),(72,4),
           (101,6),(118,3),(128,-3),(148,1),(175,6),(180,-1)))
    s["reach"]=[dict(bone="LeftForeArm",pole=(1.731,.816,.183),pole_angle=-136.,keys=[
         [1,[.398,.578,.605],1.],[37,[.398,.578,.608],1.],[44,[.393,.573,.625],1.],
         [62,[.389,.574,.604],1.],[69,[.418,.542,.67],1.],
         [74,[.474,.563,.773],.991],[81,[.457,.579,.923],1.],
         [86,[WRIST[0]+.006,WRIST[1]+.011,WRIST[2]-.009],1.],
         [88,list(WRIST),1.],[107,list(WRIST),1.],[109,[WRIST[0],WRIST[1],WRIST[2]+.003],1.],
         [114,[.464,.619,.943],1.],[121,[.473,.631,.879],1.],
         [127,[.489,.585,.836],1.],[133,[.521,.566,.804],.917],
         [141,[.514,.581,.717],1.],[164,[.397,.579,.641],1.]]),
          dict(bone="RightForeArm",pole=(-1.12,.864,.157),pole_angle=-48.,keys=[
              [1,[-.027,.55,.593],1.],[38,[-.027,.55,.604],1.],
              [43,[-.031,.557,.615],1.],[59,[-.034,.561,.604],1.],
              [135,[-.036,.563,.607],1.],[173,[-.017,.559,.587],1.]])]
    directions(s,"04.17. He waits for the ticking to stop. Still half asleep he tries to steady the watch. The next shell sets the chain in motion again.",
        [(1,"near movement of a watch, five beats to the second"),(9,"a sleeper breathes"),
          (32,"thin whistle overhead"),(40,"boards move under the distant concussion"),
          (46,"watch chain rattles"),(63,"a sleeper stirs on straw"),(76,"cloth on wool"),
          (88,"fingertip against a pocket watch; chain steadies, ticking continues"),
          (111,"his finger slips away"),(119,"second high whistle"),
          (128,"boards and dust under a distant pressure wave"),(142,"watch chain again"),
          (161,"a low snore"),(176,"last sharp tick")],
          cuts=[36,73,115],dye="night",wear=.891,edge_flare=.521)


def arc(f):
    x=.029*damp(f,0,39,51)+.183*damp(f,40,39,36)
    u=value([(1,1.),(78,1.),(84,.717),(87,.08),(88,.0)],f)
    x=x*u+.116*damp(f,128,39,54)+.033*damp(f,111,39,19)
    y=.037*damp(f,40,39,51)*u+.073*damp(f,128,38,39)
    return x,y


def center(f):
    x,y=arc(f)
    return V(AXIS)+LENGTH*V((sin(x),sin(y)*cos(x),-cos(y)*cos(x)))

def watch(n,oak,iron):
    cell=layered("Enamel",(.516,.414,.296),(.94,.846,.711),.31,.009,.411)
    metal=layered("Silver plate",(.163,.149,.121),(.546,.49,.411),19,.014,.259,.837)
    brass=layered("Grime",(.091,.047,.013),(.446,.243,.096),21,.008,.43,.67)
    blue=layered("Blued hands",(.003,.006,.013),(.017,.031,.056),13,.008,.297,.41)
    ink=L.mat("Arabic",(.016,.013,.007),rough=.73)
    crystal=L.mat("Crystal",(.917,.941,.973),rough=.081,alpha=.09)
    x,y,z=AXIS
    # The little pocket watch hangs by its Albert from a projecting peg.
    box("Standard",(.061,.069,1.937),(.697,.594,.964),oak,edge=.009)
    box("Hooking peg",(.369,.037,.061),(.546,.493,1.521),oak,edge=.004)
    box("Cleat",(.051,.131,.093),(.687,.55,1.504),oak,edge=.006)
    rod("Spike",(x,y-.013,z+.017),(x,.536,z+.017),.003,iron)
    L.cyl("Head",.006,.004,(x,y-.011,z+.017),iron,21,(90.,.0,.0))
    rope("Spring",[(x+.008*cos(t),y,z+.009+.011*sin(t)) for t in
          (i*tau/27. for i in range(28))],brass,.0011)
    line=V(AXIS)
    anchor=pivot("Pendant",line)
    anchor.rotation_mode="QUATERNION"
    length=LENGTH-.049
    for j in range(37):
        h=-(j+.57)*length/37.
        path=[]
        phase=.417+j*pi*.5
        for i in range(19):
            u=i*tau/18.
            path.append((.0039*cos(phase)*cos(u),.0039*sin(phase)*cos(u),h+.0069*sin(u)))
        prop(rope("Cable link",path,brass if not j%5 else metal,.00113),anchor)
    body=prop(pivot("Albert",(.0,.0,-LENGTH)),anchor)
    # In local case space z is the normal of the print.
    base=prop(pivot("Half hunter",(.0,.0,.0)),body)
    base.rotation_euler.x=pi*.5
    rings("Case",[(.001,.001,-.009),(.026,.026,-.007),(.03,.03,-.005),
        (.033,.033,-.001),(.033,.033,.0027),(.031,.031,.0057),
        (.027,.027,.0067),(.026,.026,.006),(.026,.026,.003)],metal,base,84)
    for i in (-1.,1.):
        prop(rope("Bead",[(.032*cos(t),.032*sin(t),i*.0035) for t in
              (tau*k/73. for k in range(74))],brass,.00083),base)
    prop(L.cyl("Dial",.0267,.001,(.0,.0,.0039),cell,72),base)
    for i in range(60):
        phi=tau*i/60.
        big=i%5==0
        point=(.0241*sin(phi),.0241*cos(phi),.0045)
        box("Train",(.00043 if big else .00021,.0021 if big else .00079,.00012),point,
               ink,base,(.0,.0,-6.*i),edge=.0)
        if big:
            face=typeon(base,str(i//5 if i else 12),(.0197*sin(phi),.0197*cos(phi),.00456),.0061,ink,True)
            face.rotation_euler.x=.0
    # The lower, running subdial remains audible under his finger.
    sub=prop(pivot("Detent",(.0,-.0107,.00457)),base)
    for j in range(30):
        phi=tau*j/30
        box("Division",(.00013,.00071 if j%5 else .0013,.00014),
             (.00571*sin(phi),.00571*cos(phi),.0),blue,sub,(.0,.0,-12*j),edge=.0)
    hand=prop(pivot("Seconds",(.0,.0,.00017)),sub)
    prop(rod("Sweep",(.0,-.0021,.0),(.0,.0051,.0),.00019,blue,.000079),hand)
    prop(L.cyl("Pivot",.00034,.00041,(.0,.0,.0),brass,17),hand)
    for length,angle,h in ((.013,128.5,.00521),(.0217,102.,.00567)):
        root=prop(pivot("Spindle",(.0,.0,h),-angle),base)
        prop(rod("Tip",(.0,-.0031,.0),(.0,length,.0),.00059,blue,.00019),root)
        prop(rope("Poire",[(.00123*cos(u),.711*length+.00216*sin(u),.0)
            for u in (j*tau/20 for j in range(21))],blue,.00033),root)
    prop(L.cyl("Pin",.0011,.00091,(.0,.0,.0058),brass,21),base)
    rings("Dome",[(.026,.026,.0064),(.021,.021,.0076),(.011,.011,.0084),
            (.0001,.0001,.0087)],crystal,base,72)
    prop(rod("Stem",(.0,.031,.0),(.0,.038,.0),.0019,brass),base)
    for i in range(5):
        yy=.035+i*.0007
        prop(rod("Crown",(.0,yy,.0),(.0,yy+.00054,.0),.00417,metal),base)
    prop(rope("Bow",[(.007*cos(u),.042+.007*sin(u),.0) for u in
            (j*tau/33 for j in range(34))],brass,.0011),base)
    for f in range(1,n+1):
        anchor.rotation_quaternion=V((.0,.0,-1.)).rotation_difference((center(f)-line).normalized())
        anchor.keyframe_insert("rotation_quaternion",frame=f)
        twist=value([(1,11.),(27,14.),(47,-14.),(68,23.),(84,16.),(88,12.),
             (109,12.),(129,13.),(146,-7.),(162,17.),(180,7.)],f)
        key(body,f,angles=(.0,.0,twist))
        ticks=(f-1)//6
        key(hand,f,angles=(.0,.0,-286.-1.2*ticks))
    return body


def direct(s,scene,actors,n):
    p=actors["patient"]
    high=actors["extra0"]
    ground=actors["extra1"]
    palm(p,"Right",[(1,1.,(.064,-.877,-.076),(.831,.041,.167)),
         (180,1.,(.074,-.87,-.061),(.813,.044,.178))])
    palm(p,"Left",[(1,1.,(-.047,-.957,-.081),(-.806,.071,.133)),
         (65,1.,(-.07,-.931,-.076),(-.814,.064,.127)),
         (77,.916,(-.061,-.737,.571),THUMB),(83,1.,DIRECTION,THUMB),
         (112,1.,DIRECTION,THUMB),(122,.919,(-.126,-.811,.19),THUMB),
         (135,.719,(-.116,-.711,-.417),THUMB),(164,1.,(-.07,-.931,-.076),(-.814,.064,.127))])
    shirt(p,(.267,.26,.216),False)
    shirt(high,(.346,.291,.206),False)
    shirt(ground,(.361,.313,.196),False)
    wood,iron,web=boxroom(s,n,774,stairs=False)
    stool(.157,.837,.441)
    bunk(high,n,.437,1.339,1.307,-1,0,61,(.271,.213,.153))
    bunk(ground,n,-.831,-.147,.132,1,0,104,(.147,.139,.106),False)
    for x in (-.611,1.436):
        box("End post",(.057,.057,1.953),(x,1.784,.969),wood,edge=.011)
        rod("Rivet",(x,.943,.787),(x,1.793,1.17),.014,iron)
    # A folding box at the foot of the bed supports a dying taper.
    box("Rations",(.416,.497,.491),(1.321,.241,.241),wood,edge=.007)
    box("Lid",(.437,.517,.027),(1.321,.241,.497),wood,edge=.004)
    taper((1.31,.157,.511),n,163,7.1,128)
    ground_contact([(.143,.829,.004,.387,.419,.0),(-.831,-.147,.003,1.16,.487,.0),
              (.431,1.33,.004,1.041,.413,.0),(1.307,.21,.003,.37,.36,.0)],.74)
    watch(n,wood,iron)
    for beat,y,z,speed in [(40,.391,1.799,.77),(128,.783,1.813,.969),(132,.346,1.697,1.147)]:
        dust(beat,(.291,y,z),(.077,.037,-speed),31,beat+13,.211,53,21)
    panel((-.769,1.009,1.57),(.271,.316,1.039),26.,.391,(.677,.791,1.))
    panel((.731,.217,1.37),(.113,.771,1.119),9.,.317,(1.,.747,.461))
    panel((-.031,-.819,1.337),(.31,.57,1.149),6.1,.791,(.619,.714,.917),False)
    panel((-1.017,-1.249,.616),(-.861,-.117,.267),13.,.716,(.716,.841,.94))
    blast=panel((-1.431,.076,1.56),(.151,1.329,1.237),1.,.397,(.801,.849,.97))
    key_power(blast,[(1,.0),(37,.0),(40,57.),(42,31.),(45,.0),
                 (125,.0),(128,68.),(131,37.),(136,.0)])
    expose(p,n,scene)


def expose(p,n,scene):
    scene.view_settings.exposure=-.733
    def counter(f):
        eye=p["bp"]["Head"][f-1]+V((.029,-.103,.091))
        tick=center(f)
        if f<36:
            at=value([(1,(.589,-.009,1.104)),(16,(.581,.041,1.169)),
                      (35,(.519,.113,1.198))],f)
            return at,focus(eye,tick,.419),51,-1.31,focus(tick,eye,
                value([(1,.031),(8,.097),(18,.911),(26,.977),(35,.741)],f))
        if f<73:
            at=value([(36,(1.171,-1.697,1.221)),(42,(1.239,-1.784,1.146)),
                  (64,(1.347,-1.806,.927)),(72,(1.391,-1.746,.891))],f)
            return at,(.063,.521,.913),33,2.31*damp(f,40,9.,11.),eye
        if f<115:
            at=value([(73,(.644,.039,1.211)),(88,(.556,.121,1.081)),
                  (111,(.521,.143,1.017))],f)
            return at,focus(tick,(.437,.49,1.021),.409),71,.971,tick
        at=value([(115,(.396,.267,1.269)),(127,(.443,.196,1.217)),
            (138,(.399,.223,1.18)),(158,(.47,.281,1.173)),(180,(.493,.313,1.187))],f)
        return at,focus(eye+V((-.031,.0,-.021)),tick,.057),57,-1.91+2.63*damp(f,128,7.,11.),eye
    operate(scene,n,counter,4.319,.413)


ROLL={"sy_insomnia":(prepare,direct)}

