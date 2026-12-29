"""Days without word. October. A post in a converted billet. The lone
watchman has been counting the evenings. Nothing comes along the wire."""
from math import acos,atan2,degrees
from period8_tools import *
from period8_billet import shirt,writing,desk,stool
from period8_tumble import typeon
from period8_pulley import seated
from period8_postcard import D,TH,OFFSET,SHAFT
import period8_ward as W
import random

DESK=.721
TOP=DESK+.014
LIGHT=V((-.517,-.106,DESK))
BELL=V((.416,-.079,DESK))
SLATE=V((-.123,.069,TOP))
HOLD=[(1,2./3.),(40,2./3.),(44,.036),(57,.121),(79,.214),(102,.61),(113,.566),
         (127,.683),(152,.513),(181,.236)]


def stroke(f):
    t=max(.0,min(1.,(f-16.)/19.))
    t=t*t*(3.-2.*t)
    p=V((-.084*t+.038,.031-.068*t+.002*cos(1.3*f),.0019))
    p+=V(value([(1,(.069,.019,.031)),(5,(.047,.031,.027)),(10,(.024,.021,.017)),
            (16,(.0,.0,.0)),(35,(.0,.0,.0)),(39,(.0,-.004,.009)),
            (43,(.004,-.011,.019))],f))
    return p+SLATE


def prepare(s):
    W.clear(s,193,.056)
    s.update(pos=[-.19,.266,.063],yaw=.0,clips=[{"clip":"Chair_Sit_Idle_M","from":0,"to":73,"speed":.181}])
    actor(s,1,"anger",[(1,.116),(11,.137),(31,.507),(41,.281),(49,.197),
         (57,.181),(68,.219),(83,.133),(88,.407),(101,.911),(107,.961),
         (113,.513),(137,.711),(144,.885),(154,.419),(161,.229),(174,.081),(185,.141)],
         [(1,-.217,-.691),(14,-.069,-.761),(36,-.37,-.679),(43,.791,.164),
          (54,.741,.219),(66,.436,.069),(69,.491,.11),(89,.584,.183),
          (97,.347,-.613),(102,.291,-.619),(122,.197,-.631),(131,.431,.104),
          (137,.317,-.317),(145,.14,-.691),(164,.381,.237),(175,.413,.039),(184,.861,.13)],
         [8,37,51,96,102,110,131,144,153,167,178],hat=False,cut="short04",tight_collar=False,
         lids=[(1,.29),(31,.19),(53,.114),(78,.037),(93,.171),(105,.39),
                  (121,.27),(136,.19),(149,.31),(153,.631),(161,.431),(183,.139)],
         gripR=HOLD,gripL=[(1,.094),(27,.077),(47,.134),(72,.319),(84,.691),(96,.911),
                            (106,.973),(131,.943),(143,.84),(159,.416),(182,.297)])
    bend(s,pose("Head","x",(1,31),(21,24),(34,27),(41,31),(47,17),(57,3),(72,4),
            (87,11),(95,26),(99,21),(106,14),(110,28),(126,37),(133,27),(145,29),
            (151,31),(164,21),(174,18),(185,19)),
        pose("Head","y",(1,-11),(19,-6),(35,-18),(43,-13),(49,21),(55,32),(78,29),
             (91,16),(99,9),(113,21),(127,14),(136,43),(151,26),(173,7),(183,26)),
        pose("Head","z",(1,-3),(27,4),(64,-6),(79,7),(98,-13),(107,7),(128,11),(144,9),(171,-12),(184,-7)),
        pose("Spine","x",(1,4),(19,7),(36,11),(53,-4),(65,-7),(81,-5),(91,3),
             (101,-6),(107,11),(113,13),(122,9),(147,11),(159,-7),(172,-6),(185,-4)),
        pose("Spine01","x",(1,4),(31,9),(51,3),(83,-4),(99,-9),(104,6),
             (112,11),(126,6),(149,11),(166,-7),(182,-5)),
        pose("Spine02","x",(1,6),(26,14),(38,11),(61,-3),(84,-4),(96,1),
             (103,7),(112,13),(142,9),(152,4),(166,-13),(184,-9)))
    right=[[f,list(stroke(f)-OFFSET),1.] for f in range(1,44)]
    right.extend([[47,[-.327,.257,.917],1.],[54,[-.317,.314,.94],1.],
          [68,[-.341,.263,.826],1.],[78,[-.337,.214,.823],1.],
          [89,[-.331,.199,.813],1.],[104,[-.314,.18,.815],1.],[121,[-.303,.179,.815],1.],
          [143,[-.31,.171,.813],1.],[151,[-.326,.21,.83],1.],
          [157,[-.33,.29,.86],1.],[167,[-.292,.281,.827],1.],[185,[-.259,.297,.823],1.]])
    s["reach"]=[dict(bone="RightForeArm",pole=(-1.194,.097,.314),pole_angle=-48.,keys=right),
        dict(bone="LeftForeArm",pole=(1.198,.219,.311),pole_angle=-136.,keys=[
          [1,[.276,.149,.784],1.],[25,[.28,.144,.783],1.],
          [44,[.287,.153,.789],1.],[54,[.283,.172,.787],1.],
          [72,[.277,.196,.799],1.],[83,[.254,.184,.843],1.],
          [93,[.241,.146,1.083],1.],[98,[.211,.104,1.237],1.],
          [101,[.201,.07,1.196],1.],[103,[.189,.052,1.037],1.],
          [105,[.173,.037,.841],1.],[106,[.167,.067,.762],1.],
          [108,[.168,.066,.783],1.],[111,[.167,.069,.767],1.],
          [126,[.164,.067,.765],1.],[139,[.163,.066,.762],1.],
          [145,[.17,.047,.8],1.],[156,[.221,.16,.874],1.],
          [173,[.317,.296,.802],1.],[184,[.317,.32,.817],1.]])]
    directions(s,"Five evenings at the field station. Chalk slips as he thinks he has heard the switchboard. Not a word. When he strikes the desk the bell gives a single perfunctory note.",
       [(1,"night watches, wire singing in the wind"),(10,"nervous breath"),
        (16,"one long scrape of chalk to 35"),(44,"chalk comes free"),(48,"chalk on slate, a short roll"),
        (64,"nothing on the wire"),(83,"shirt tightens"),(106,"left fist strikes oak"),
        (108,"armature bounces, brass bell sounds once"),(112,"lamp rattles"),
        (119,"a routing slip catches the drawer"),(133,"comes free"),
        (140,"a small groan of despair"),(166,"the seat creaks as he leans away")],
        cuts=[54,99,116,144],dye="amber",wear=1.069,edge_flare=.51)


def dress(a,n):
    palm(a,"Right",[(1,1.,D,TH),(43,1.,D,TH),
         (49,1.,(.411,-.917,-.17),(.691,.413,.51)),
         (58,1.,(.563,-.713,-.279),(.617,.217,.39)),
         (73,1.,(.03,-.919,.033),(.696,.131,.663)),
         (103,1.,(.09,-.964,.019),(.479,.131,.911)),
         (141,1.,(.091,-.967,.041),(.367,.231,.911)),
         (154,1.,(-.047,-.96,.021),(.811,.1,.36)),
         (177,1.,(.631,-.79,-.081),(.693,.339,.461)),(185,1.,(.53,-.659,-.093),(.61,.329,.491))])
    palm(a,"Left",[(1,1.,(-.21,-.941,.017),(-.911,.113,.067)),
          (52,1.,(-.241,-.961,.017),(-.931,.217,.07)),
          (71,1.,(-.217,-.917,.071),(-.631,.03,.699)),
          (84,1.,(-.149,-.917,.191),(-.137,.174,.967)),
          (99,1.,(-.089,-.796,.509),(-.091,.213,.831)),
          (106,1.,(-.114,-.946,.046),(-.046,.031,.946)),
          (141,1.,(-.139,-.966,.046),(-.033,.071,.957)),
          (151,1.,(-.173,-.907,.096),(-.146,-.09,.936)),
          (172,1.,(.091,-.941,-.071),(-.934,.11,.136)),(185,1.,(.21,-.691,-.123),(-.94,.079,.013))])
    shirt(a,(.367,.291,.187),False)
    from period8_counterfoil import shoulder
    shoulder(a,True)
    seated(a,n)


def close_hand(a,side,bones,curve):
    """Custom pose of the three knuckles of each finger, in millimetres
    in glove space. Let skin weights carry the motion into the palm."""
    import cast8 as C
    import cast_geo8 as G
    import numpy as np
    ob=next(o for o in a["arm"].children if "Fingers" in o.name and side in o.name)
    identity=a["spec"]["acting"]["identity"]
    v=G.xyz(G.shape(identity,False)[0])
    suffix="."+side[0]
    joint=lambda i,j:G.point(v,f"finger{i}-{j}"+suffix)-G.point(v,"wrist"+suffix)
    frame=G.basis(joint(3,1),joint(2,1)-joint(5,1))
    local=(v-G.point(v,"wrist"+suffix))@frame
    mask=np.zeros(len(v),dtype=bool)
    mask[G.GROUP["body"]]=True
    mask&=(local[:,0]>-.069)&(local[:,0]<.24)&(np.linalg.norm(local[:,1:],axis=1)<.115)
    ids,_,_=G.subset(mask)
    press=np.zeros_like(v)
    for digit,vectors in enumerate(bones):
        for j,delta in enumerate(vectors):
            for i,w in G.WEIGHTS[f"finger{digit+1}-{j+1}"+suffix]:
                press[i]+=w*.001*np.array(delta)
    wrist=C.rest(a,side+"Hand")
    basis=G.basis(wrist-C.rest(a,side+"ForeArm"),np.array((0.,-1.,.13)))
    base,_,_,_=G.glove(identity,False,side)
    C.keys(ob,base@basis.T+wrist,press[ids]@basis.T,a["scale"],"Tension",curve)


def squeeze(a):
    close_hand(a,"Right",[
        [(1,0,0),(4,0,0),(9,4,1)],
        [(0,-1,0),(0,-3,-1),(0,-7,-2)],
        [(0,1,0),(1,3,-1),(2,7,-2)],
        [(-1,2,-1),(-3,5,-2),(-5,8,-2)],
        [(-1,4,-1),(-3,9,-3),(-5,14,-6)]],
        [(1,1.),(39,1.),(42,.71),(45,.0)])
    close_hand(a,"Left",[
        [(0,1,0),(3,3,1),(7,6,4)],
        [(0,-1,1),(-2,-3,1),(-14,-8,-7)],
        [(0,1,1),(-2,3,1),(-14,8,-7)],
        [(0,3,1),(-3,7,1),(-14,15,-6)],
        [(0,1,1),(-3,7,1),(-11,16,-4)]],
        [(1,.0),(71,.0),(91,.693),(97,.913),(106,1.),(135,.91),(145,.701),(160,.0)])



def direct(s,scene,actors,n):
    a=actors["patient"]
    dress(a,n)
    W.hall(s,n,193,.23,(.493,.694,1.),.031)
    desk(.0,.026,DESK,1.316,.641)
    stool(.031,.631,.554,-37)
    slate(n)
    bell(n)
    lamp(n)
    route(n)
    gallery(n)
    shoot(a,n,scene)


ROLL={"ab_lab":(prepare,direct)}

def slate(n):
    stone=layered("Grey slate",(.011,.017,.021),(.054,.067,.073),14,.009,.817)
    frame=W.brown()
    chalk=layered("Chalk",(.437,.396,.316),(.901,.859,.784),13,.013,.96)
    residue=L.mat("Remnant",(.083,.096,.104),rough=.91)
    paper=W.duck()
    block=pivot("Scratch",SLATE)
    box("Blackboard",(.361,.234,.014),(.0,.0,-.007),stone,block,edge=.004)
    for sign in (-1,1):
        box("Blunt edge",(.357,.013,.016),(.0,.114*sign,-.006),frame,block)
        box("Rail",(.014,.239,.016),(.1735*sign,.0,-.006),frame,block)
    # The lead letter of the form has survived cleaning, as have small
    # fragments of the preceding week. All scratches are actual curves.
    rng=random.Random(181)
    for i in range(91):
        x=rng.uniform(-.146,.147)
        y=rng.uniform(-.083,.104)
        prop(rope("Ghost",[(x,y,.00007),(x+rng.uniform(-.017,.017),y-.019,.00008)],
            residue,.00037+rng.random()*.00027),block).scale.z=.19
    for i in range(4):
        x=.026-.019*i
        line=[(x+.0017*cos(t+3.4*i)+.0037*sin(t*.43+i),.046-.009*t+.0037*sin(i*7),.00021) for t in range(11)]
        score=prop(rope("Four",line,chalk,.00207+rng.random()*.001),block)
        score.scale.z=.052
        score.location.z=.00013
        for v in score.data.splines[0].points:
            v.radius=rng.uniform(.779,1.147)
        for j in range(42):
            a,b=rng.uniform(.1,9.9),rng.gauss(.0,.003)
            p=V(line[int(a)]).lerp(V(line[int(a)+1]),a-int(a))
            prop(L.ball("Fleck",.00053,p+V((b,0,0)),chalk,1,(1.,1.73,.199)),block)
    for f in range(16,35):
        z=.00127
        p=stroke(f)-SLATE
        q=stroke(f+1)-SLATE
        p.z=q.z=z
        mark=prop(rope("Across",[p,q],chalk,.0026+.00033*cos(f)),block)
        mark.scale.z=.063
        mark.location.z=.00017
        mark.data.bevel_factor_end=.0
        mark.data.keyframe_insert("bevel_factor_end",frame=f)
        mark.data.bevel_factor_end=1.
        mark.data.keyframe_insert("bevel_factor_end",frame=f+1)
    for i in range(146):
        t=rng.uniform(16.,35.)
        p=stroke(t)-SLATE
        p.x+=rng.gauss(.0,.006)
        p.y+=rng.gauss(.0,.007)
        p.z=.00053
        chip=prop(L.ball("Dust",.00081,p,chalk,1,(1.,.696,.744)),block)
        key(chip,int(t)-1,scale=.0)
        key(chip,int(t)+1,scale=rng.uniform(.39,1.49))
    piece=pivot("Short chalk",stroke(1))
    rings("Stub",[(.00001,.00001,.0),(.0029,.0031,.0),
          (.0057,.0059,.0046),(.0061,.0061,.011),(.0062,.0061,.095),
          (.0051,.0054,.097),(.0001,.0001,.096)],chalk,piece,17,
          lambda p,t,i:(p[0],p[1],p[2]+(.00031+.0003*i)*sin(3*t+1.7*i)))
    line=degrees(atan2(SHAFT.y,SHAFT.x))
    tilt=degrees(acos(SHAFT.z))
    for f in range(1,n+1):
        p=stroke(f)
        if f>43:
            t=(f-43)/5.
            x,y,z=value([(43,(.0,.0,.0)),(48,(.017,-.016,-.0118)),
                    (51,(.029,-.027,-.0097)),(54,(.036,-.031,-.0138)),
                    (59,(.047,-.038,-.0138))],f)
            p+=V((x,y,z))
            if f<=48:
                p.z+=.0061*t*(1.-t)
        turn,tr,curl=value([(1,(tilt,line,.0)),(43,(tilt,line,.0)),
               (48,(88.,line+21.,111.)),(51,(84.,line+27.,186.)),
               (54,(90.,line+31.,263.)),(59,(90.,line+32.,352.))],f)
        piece.rotation_mode='QUATERNION'
        piece.rotation_quaternion=(Quaternion((0,0,1),radians(tr)) @ Quaternion((0,1,0),radians(turn))
                                  @ Quaternion((0,0,1),radians(curl)))
        piece.keyframe_insert("rotation_quaternion",frame=f)
        key(piece,f,p)

def bell(n):
    root=pivot("No current",BELL,-9.)
    wood=W.brown()
    brass=W.brass()
    ivory=W.duck()
    metal=W.tin()
    black=layered("Bakelite",(.006,.004,.002),(.046,.031,.024),12,.006,.369)
    box("Switchbox",(.247,.181,.289),(.0,.0,.1445),wood,root,edge=.014)
    box("Face",(.213,.016,.257),(.0,-.089,.14),black,root,edge=.009)
    for s in (-1.,1.):
        box("Rebate",(.251,.184,.021),(.0,.0,.143+s*.131),wood,root,edge=.006)
        h=pivot("Gong",(s*.054,-.101,.189))
        h.parent=root
        h.rotation_euler=(pi/2.,.0,.0)
        rings("Bell metal",[(.046,.046,.0),(.047,.047,.003),
               (.046,.046,.016),(.043,.043,.024),(.036,.036,.033),
               (.014,.014,.037),(.0001,.0001,.037)],brass,h)
        prop(L.cyl("Nut",.006,.009,(.0,.0,.04),metal,8),h)
        box("Flange",(.014,.077,.013),(.043*s,-.047,.304),brass,root)
        for j in range(4):
            x=s*(.017+.019*j)
            prop(L.cyl("Jack",.0073,.016,(x,-.101,.113),brass,14,rot=(90,0,0)),root)
            prop(L.cyl("Ring",.0049,.018,(x,-.102,.113),black,14,rot=(90,0,0)),root)
    box("Enamel",(.163,.012,.041),(.0,-.099,.063),ivory,root)
    typeon(root,"LINE   2",(.0,-.106,.063),.029,black,True)
    hammer=pivot("Striker",(.0,-.111,.117))
    hammer.parent=root
    prop(rod("Wire",(.0,.0,.0),(.0,-.007,.073),.0023,metal),hammer)
    prop(L.ball("Armature",.0056,(.0,-.009,.071),brass,2,(1.,1.731,1.79)),hammer)
    for f in range(104,min(n,147)+1):
        # One blow, checked by the bed of felt on the return.
        angle=value([(104,.0),(106,.1),(108,1.094),(109,.41)],f)
        key(hammer,f,angles=(.0,angle-.601*damp(f,109,5.4,6.),.0))
    # The receiver, silent, held in its own two-prong cradle.
    ear=pivot("Receiver",(.0,-.039,.348))
    ear.parent=root
    prop(rod("Hard rubber",(-.093,.0,.0),(.093,.0,.0),.019,black),ear)
    for s in (-1.,1.):
        for forward in (-1.,1.):
            prop(rod("Fork",(.043*s,.0,-.05),(.043*s,.021*forward,.003),.0041,brass),ear)
        end=pivot("Earpiece",(.091*s,.0,.0))
        end.parent=ear
        end.rotation_euler=(pi,-.271*s,.0)
        rings("Bakelite",[(.0001,.0001,-.023),(.027,.027,-.017),
              (.031,.031,.003),(.036,.036,.033),(.041,.041,.036),
              (.042,.042,.049),(.036,.036,.053),(.031,.031,.051),(.031,.031,.043),
              (.0001,.0001,.041)],black,end)
        prop(L.cyl("Brass ring",.041,.0031,(.0,.0,.04),brass,28),end)
    prop(rope("Flex",[(.111,.0,.352),(.157,.0,.343),(.184,.06,.203),
              (.167,.066,.069),(.141,.037,.059),(.126,.04,.09)],black,.0049),root)
    for sign in (-1.,1.):
        prop(rope("Cotton-covered lead",[(.061*sign,.089,.181),(.076*sign,.214,.133),
              (.141*sign,.25,.054),(.089*sign,.277,.007),(.146*sign,.417,-.007),
              (.183,.447,-.14),(.31,.587,-.173),(.61,.673,.046)],black,.0037),root)


def slip(f):
    # Rotation about the desk edge until the paper settles on the lip
    # of a shallow drawer. Then rotate about that lip until it slips.
    lip=V((.231,-.399,.631))
    theta,off=value([(1,(.0,.057)),(106,(.0,.057)),(108,(1.5,.076)),
               (111,(6.,.113)),(115,(24.3,.134)),(119,(40.9,.14)),(121,(39.4,.142)),
               (124,(41.,.143)),(126,(41.2,.143)),(130,(52.,.143)),
               (133,(76.,.143)),(136,(101.,.143)),(143,(175.,.143)),(151,(216.,.143))],f)
    side=V((.0,cos(radians(theta)),sin(radians(theta))))
    if f<124:
        p=V((.231,-.2945,DESK+.00121))+side*(.087-off)
    else:
        p=lip+side*.087
        if f>127:
            # As the top pivots clear it slides OUT towards the lens.
            p+=V((-.001*(f-127),-.0009*(f-127),-.00017*(f-127)**2))
    if f>133:
        t=f-133
        p+=V((-.0019*t,-.006*t,-.00545*t*t))
    return p,(theta,.0,.0)


def route(n):
    brass=W.brass()
    wood=W.wood()
    paper=layered("Telephone chit",(.391,.316,.169),(.803,.641,.341),19,.014,.924)
    ink=L.mat("Black violet",(.079,.021,.031),rough=.716)
    box("Drawer fascia",(.464,.021,.094),(.121,-.389,.583),wood)
    box("Drawer bottom",(.451,.439,.019),(.121,-.157,.546),wood)
    for s in (-1,1):
        box("Dovetail",(.016,.427,.076),(.121+s*.216,-.167,.584),wood)
    prop(rod("Pull",(.121,-.398,.58),(.121,-.427,.58),.014,brass))
    L.ball("Pull",.023,(.121,-.436,.58),brass,3,(1.,.611,1.))
    p=pivot("Outgoing",(.0,.0,.0))
    box("Form",(.137,.174,.0016),(.0,.0,.0),paper,p,edge=.00047)
    for i in range(7):
        box("To",(.113,.00051,.00011),(.0,-.069+i*.016,.00089),ink,p,edge=.0)
    lid=typeon(p,"FIELD  STATION",(.0,.067,.00097),.0141,ink,True)
    lid.rotation_euler=(.0,.0,.0)
    for body,y,size in (("REPLY",.051,.0097),("NO  ANSWER",-.019,.0187),("No. 31",-.074,.0081)):
        mark=typeon(p,body,(.0,y,.00098),size,ink)
        mark.rotation_euler=(.0,.0,.07 if y<.0 else .0)
        if y<.0:
            mark.data.shear=.21
    for f in range(1,n+1):
        key(p,f,*slip(min(f,144)))

def lamp(n):
    brass=W.brass()
    black=W.rivet()
    glass=layered("Cased glass",(.006,.021,.013),(.031,.141,.074),13,.0017,.214,.37)
    inside=L.mat("Opal",(.619,.514,.417),emit=(.983,.517,.193),emit_strength=.396,rough=.319)
    white=L.mat("Clear bulb",(.967,.714,.37),emit=(1.,.73,.39),emit_strength=3.6,rough=.314)
    base=pivot("Banker's lamp",LIGHT,-79.)
    rings("Cast foot",[(.091,.091,.0),(.096,.096,.007),(.096,.096,.011),
          (.093,.093,.016),(.082,.082,.018),(.081,.081,.027),(.061,.061,.029),
          (.044,.044,.034),(.016,.016,.054),(.017,.017,.067),
          (.011,.011,.068),(.011,.011,.207)],brass,base)
    for z in (.041,.074,.136,.189):
        prop(L.cyl("Ferrule",.026 if z<.051 else .014,.009,(.0,.0,z),brass,24),base)
    for s in (-1.,1.):
        prop(rope("Crank",[(.0,.0,.206),(.041*s,.0,.201),(.099*s,.0,.214),
                   (.131*s,.0,.26),(.133*s,.0,.291),(.133*s,.0,.307)],brass,.0061),base)
        prop(L.cyl("Nut",.016,.036,(.131*s,.0,.307),brass,14,rot=(.0,90.,.0)),base)
    cradle=prop(pivot("Loose socket",(.0,.0,.307)),base)
    def shell(u,t):
        r=.079-.011*u**6
        return (.119*u,r*sin(t),r*cos(t))
    mat=skin("Half-shade",[[shell(x/20.,t*.069) for x in range(-20,21)]
                                  for t in range(-29,30)],glass,cradle)
    mat.data.materials.append(inside)
    edge=mat.modifiers.new("Opal","SOLIDIFY")
    edge.thickness=.0061
    edge.material_offset=1
    for s in (-1.,1.):
        prop(rod("Rim",shell(-1,s*2.),shell(1,s*2.),.0041,brass),cradle)
        box("Cap",(.007,.126,.031),(.117*s,.0,-.003),glass,cradle)
        prop(L.ball("Cast end",.073,(.113*s,.0,.0),glass,3,(.146,1.,.786)),cradle)
    prop(L.cyl("Bulb holder",.019,.06,(.083,.0,.0),black,24,rot=(0,90,0)),cradle)
    prop(L.ball("Wire drawn",.031,(.0,.0,.0),white,3,(2.031,1.,1.)),cradle)
    cord=prop(pivot("Chain",(.081,.0,-.017)),cradle)
    for i in range(22):
        prop(L.ball("Chain link",.0026,(.0,.0,-.005*i),brass,1,(1.,1.,1.21)),cord)
    prop(L.ball("Pull",.007,(.0,.0,-.12),black,3,(1.,1.,1.631)),cord)
    for f in range(1,n+1):
        shake=9.7*damp(f,106,17.,21.)
        key(cradle,f,angles=(-17.+shake,.0,.0))
        key(cord,f,angles=(17.-shake+.317*sin(.127*f)+24.*damp(f,111,29.,39.),.0,.0))


def gallery(n):
    # Polished Bakelite and the mug hold the only reflections of the
    # hanging light. Bundles against the wall are weeks of duplicate slips.
    dark=W.brown()
    metal=W.tin()
    paper=W.duck()
    white=W.whitened()
    brass=W.brass()
    for x in (-1.39,1.477):
        box("Pigeonholes",(.957,.49,1.771),(x,2.423,.899),dark,edge=.013)
        for i in range(4):
            for j in range(6):
                p=(x+(i-1.5)*.223,2.161,.267+.23*j)
                box("Leaf",(.219,.044,.224),p,white if (i+j*2)%7==1 else W.wood() if i==1 else dark,edge=.007)
                box("Slot",(.104,.006,.056),(p[0],p[1]-.024,p[2]+.031),brass)
                box("Dispatch",(.091,.006,.041),(p[0],p[1]-.027,p[2]+.031),paper)
                prop(L.cyl("Knob",.023,.036,(p[0],p[1]-.044,p[2]-.043),metal,16,rot=(90,0,0)))
        for i in range(5):
            x0=x+(i-2)*.151
            p=V((x0,2.391,1.873+.031*cos(i*2.14)))
            box("Shelf copy",(.139,.316,.163+.063*cos(i*2.14)),p,paper,rot=(.0,.0,11.*cos(i)))
            box("Raffia",(.014,.336,.176+.063*cos(i*2.14)),p,dark,rot=(.0,.0,11.*cos(i)))
    pen=pivot("Pencil pot",(.547,.207,DESK))
    rings("Pewter",[(.046,.046,.0),(.046,.046,.101),(.044,.044,.107),
            (.041,.041,.107),(.042,.042,.097),(.041,.041,.003)],metal,pen)
    for j in range(6):
        prop(rod("Dip pen",(.0,.0,.009),(.061*sin(j*2),.047*cos(j*4),.169+.036*sin(j)),.0041,dark),pen)
    for i in range(9):
        h=DESK+.0031*i+.00131
        root=pivot("Day book",(-.527,.191,h),2.*i-11.)
        box("Ledger",(.167,.239,.003),(.0,.0,.0),paper if i%4 else dark,root,edge=.0006)
        if i==8:
            writing(root,["WIRE  LOG","Field Office   #2","Index copy"],(.061,-.079,.00161),dark,.019,.024,.0)


def shoot(a,n,scene):
    scene.view_settings.exposure=-.847
    glare=panel((-.417,-.09,1.019),(.037,.04,.796),11.3,.197,(1.,.531,.179),True,.093)
    key_power(glare,[(1,10.3),(41,11.3),(94,11.7),(108,11.1),(111,16.7),(114,7.41),
          (118,11.6),(123,9.4),(132,11.6),(141,10.4)])
    panel((-.339,-.413,1.241),(.03,.541,1.167),9.1,.503,(1.,.681,.369),False,.153)
    panel((.574,.109,1.461),(-.046,.42,1.091),7.3,.23,(.714,.811,1.),True,.631)
    panel((-.493,1.413,1.986),(.0,.346,.941),26.,.393,(.741,.813,1.),True)
    panel((.116,-.69,.59),(.171,-.371,.711),2.13,.169,(.764,.811,.91),False)
    panel((.177,-.516,.271),(.216,-.517,.0),.517,.261,(1.,.839,.567),False)
    panel((-.173,.77,1.29),(-.191,.0,.809),4.9,.47,(.917,.827,.639),False,.117)
    def view(f):
        face=a["bp"]["Head"][f-1]+V((.023,-.123,.076))
        gong=BELL+V((.0,-.117,.183))
        fist=a["bp"]["LeftHand"][f-1]+V((-.031,-.089,-.031))
        if f<54:
            eye=value([(1,(.127,.281,1.194)),(21,(.091,.213,1.121)),(36,(.019,.19,1.087)),
                (47,(.017,.161,1.071)),(53,(-.021,.147,1.111))],f)
            aim=focus(SLATE,stroke(f),value([(1,.431),(19,.491),(34,.271),(48,.759)],f))
            return eye,aim,61,-2.11,stroke(f)+V((.0,.0,.005))
        if f<99:
            eye=value([(54,(.617,-.843,1.103)),(73,(.554,-.739,1.091)),
                        (84,(.411,-.65,1.117)),(98,(.314,-.611,1.173))],f)
            k=value([(54,.427),(63,.693),(76,.886),(93,.94)],f)
            focus0=value([(54,.0),(59,.01),(68,1.)],f)
            return eye,focus(gong,face,k),49,-.791,focus(gong,face,focus0)
        if f<116:
            eye=value([(99,(-.364,-.769,.957)),(106,(-.311,-.721,.901)),
                 (111,(-.347,-.704,.89)),(115,(-.393,-.677,.906))],f)
            pt=focus(fist,gong,value([(99,.173),(105,.141),(110,.361),(115,.367)],f))
            return eye,pt,53,3.1+2.117*damp(f,106,6.,7.),focus(fist,gong,.296)
        if f<144:
            eye=value([(116,(-.123,-.821,.91)),(128,(.139,-.797,.84)),
                  (134,(.217,-.781,.784)),(143,(.431,-.933,.484))],f)
            at=slip(f)[0]
            aim=focus((.224,-.389,.646),at,.799 if f<135 else .891)
            return eye,aim,61,-2.19,aim
        eye=value([(144,(-.267,-.169,1.146)),(153,(-.331,-.291,1.211)),
               (167,(-.287,-.544,1.289)),(185,(-.311,-.924,1.237))],f)
        k=value([(144,.027),(155,.021),(169,.279),(185,.517)],f)
        target=focus(LIGHT+V((.0,.0,.31)),gong,.55)
        return eye,focus(face,target,k),51,1.69,focus(face,gong,value([(144,.0),(175,.0),(184,.949)],f))
    operate(scene,n,view,6.461,.299)

