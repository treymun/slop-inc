"""Transfusion. The punched ticket. August 1919. The stand at cot six
has arrived with the wrong number. The time it takes her to notice."""
from period8_tools import *
from period8_billet import shirt
from period8_tumble import typeon
import period8_ward as W

Z=.592
P=V((-.173,.221,1.247))
FOB=V((-.131,.0,.0))
LEVER=[(1,-39.),(69,-39.),(72,-39.),(76,-34.),(81,-6.),
          (84,7.),(88,31.),(91,39.),(94,36.),(97,38.)]
D=V((.087,-.854,-.497)).normalized()
T0=V((.0,-.48,.923)).normalized()
GRIP=.095*D-.039*D.cross(T0).normalized()
GRIP0=V((-.05,-.074,.006))


def bolt(f):
    t=radians(value(LEVER,f))
    return P+FOB+V((.0,-.076*cos(t),-.076*sin(t)))


def prepare(s):
    W.clear(s,832,.119)
    s.update(pos=[.0,.0,Z+.019],yaw=90.)
    actor(s,10,"weak",[(1,.079),(34,.111),(47,.167),(69,.239),
        (87,.411),(103,.239),(112,.47),(119,.791),(127,.427),(140,.536),(156,.361)],
        [(1,.0,.0),(47,-.107,.279),(91,.0,.041),(103,.711,.41),(114,.651,.314),
           (121,-.61,-.437),(132,-.529,.039),(138,.131,.137),(151,.687,.427),(158,.341,.171)],
        [45,96,123,134,141],hat=False,cut="short01",tight_collar=False,
        lids=[(1,1.),(33,.99),(43,.897),(48,1.),(84,.987),(112,.137),(123,.217),
                (129,.39),(151,.087)],gripL=[(1,.239),(122,.627),(157,.11)],
        gripR=[(1,.283),(60,.297),(91,.388),(113,.317),(121,.669),(138,.427),(156,.14)])
    bend(s,pose("Head","y",(1,-23),(32,-21),(49,-14),(77,-21),(94,-13),
           (103,14),(116,21),(121,-14),(130,-32),(141,-14),(151,17),(158,23)),
         pose("Head","x",(1,-4),(87,-7),(116,9),(124,11),(142,6),(159,7)),
         pose("Spine","x",(1,1),(21,-1),(48,1),(71,-1),(92,2),(109,4),(118,9),(124,4),(149,1)))
    s["reach"]=[
       dict(bone="LeftForeArm",pole=(-.131,.939,.436),pole_angle=-136.,keys=[
          [1,[-.031,.28,.723],1.],[51,[-.034,.273,.726],1.],
          [98,[-.033,.276,.731],1.],[124,[-.022,.276,.78],1.],[137,[-.021,.269,.749],1.],
          [156,[-.017,.267,.727],1.]]),
       dict(bone="RightForeArm",pole=(-.16,-1.07,.741),pole_angle=-48.,keys=[
          [1,[-.016,-.261,.727],1.],[38,[-.03,-.264,.729],1.],
          [91,[-.037,-.26,.733],1.],[107,[-.061,-.229,.796],1.],
          [117,[-.094,-.219,.843],1.],[124,[-.19,-.187,.91],1.],
          [134,[-.214,-.164,.963],1.],[145,[-.171,-.209,.846],1.],[156,[-.167,-.236,.834],1.]])]
    c=dict(char="gown",glb="soldier_lib0.glb",pos=[-.107,.842,.013],
        yaw=-18.,inplace=1.,clips=[{"clip":"Mirror_Viewing","from":13,"to":196,"speed":.331}])
    s["extras"]=[c]
    actor(c,3,"dread",[(1,.139),(24,.217),(44,.27),(51,.627),(59,.746),
       (71,.423),(84,.311),(92,.551),(113,.273),(130,.517),(153,.127)],
       [(1,-.41,.113),(22,.073,.079),(32,-.69,-.577),(44,-.627,-.653),
        (49,.39,.071),(52,.113,.37),(58,-.47,-.911),(62,.014,-.031),
        (71,.123,-.441),(87,.037,-.231),(94,-.517,-.611),(123,-.71,-.911),(143,.41,.127)],
        [11,28,42,59,83,92,119,135,151],hat=False,hair=False,tight_collar=False,
        gripL=[(1,.21),(26,.57),(43,.491),(69,.581),(89,.577),(118,.317),(144,.117)],
        gripR=[(1,.27),(49,.149),(59,.11),(69,.17),(73,.716),(80,.699),
               (87,.693),(91,.414),(95,.11),(109,.141),(135,.316)])
    bend(c,pose("Head","x",(1,1),(18,7),(37,29),(44,24),(52,-16),
         (58,16),(62,-9),(79,11),(91,19),(111,13),(142,7),(154,13)),
         pose("Head","y",(1,13),(24,31),(37,-14),(51,31),(61,26),(82,31),(96,-12),(127,-23),(156,11)),
         pose("Spine","x",(1,2),(25,7),(43,16),(55,4),(69,11),(85,16),(104,4),(122,12),(154,8)),
         pose("Spine01","x",(1,7),(32,3),(46,11),(52,5),(74,9),(86,11),(103,1),(116,6),(148,7)))
    wrist=P+V((.166,.067,-.167))-GRIP0
    right=[[1,[-.461,.451,.938],1.],[28,[-.413,.387,1.031],1.],
           [47,[-.439,.357,1.031],1.],[53,[-.418,.316,1.139],1.],
           [61,[-.431,.249,1.331],1.],[67,[-.395,.241,1.383],1.]]
    for f in range(69,94):
        right.append([f,list(bolt(f)-GRIP),1.])
    right.extend([[98,[-.432,.257,1.213],1.],[108,[-.491,.291,1.076],1.],
                 [124,[-.449,.336,1.021],1.],[153,[-.402,.366,.914],1.]])
    c["reach"]=[dict(bone="RightForeArm",pole=(-1.37,.291,.641),pole_angle=-48.,keys=right),
       dict(bone="LeftForeArm",pole=(1.09,.393,.731),pole_angle=-136.,keys=[
           [1,[.267,.441,.894],1.],[18,[.143,.389,.941],1.],[31,list(wrist),1.],
           [54,list(wrist+V((.0,.0,.047))),1.],[69,list(wrist+V((.0,.0,.039))),1.],
           [95,list(wrist+V((.0,.0,.037))),1.],[114,list(wrist),1.],
           [137,[.093,.417,.941],1.],[157,[.137,.461,.971],1.]])]
    directions(s,"The new ticket has been left on the wrong stand. Her eye travels from the head of the cot to the punched number above it. She turns the plate over.",
       [(1,"quiet late-summer ward, rattle of a bottle in its cage"),(16,"a drop hits wood"),
        (38,"light creak under the sheet"),(47,"a patient's short breath"),
        (51,"sister's quick intake of breath"),(69,"fingers on brass"),
        (79,"spring takes the weight"),(90,"the plate hits its stop"),(94,"a bounce"),(101,"it settles"),
        (120,"quiet groan nearby"),(141,"a loose curtain in the wind"),(151,"last drop")],
       cuts=[38,69,114],dye="rose",wear=.918,edge_flare=.73)


def costume(a,c,n):
    palm(a,"Right",[(1,1.,(.934,-.014,-.186),(-.079,-.861,.031)),
         (87,1.,(.939,.013,-.139),(-.12,-.919,.014)),
         (113,1.,(.647,.39,.651),(-.411,-.743,.237)),
         (127,1.,(.213,.267,.921),(-.791,-.449,.217)),
         (136,1.,(-.083,.129,.917),(-.717,-.613,-.061)),(156,.821,(.619,.117,.763),(-.613,-.639,.337))])
    palm(a,"Left",[(1,1.,(.971,-.131,-.16),(.121,.96,-.041)),
             (160,1.,(.917,-.119,-.154),(.144,.995,-.073))])
    palm(c,"Right",[(1,.641,(-.117,-.273,-.901),(.714,-.316,.039)),
             (47,.887,(-.313,-.719,-.479),(.971,-.411,-.136)),
             (57,.947,(-.191,-.773,.471),(.91,-.31,.27)),
             (64,1.,(.089,-.963,-.211),(.313,-.181,.936)),
             (69,1.,tuple(D),tuple(T0)),(93,1.,tuple(D),tuple(T0)),
             (98,1.,(.047,-.691,-.541),(.77,-.411,.613)),
             (121,1.,(-.417,-.33,-.821),(.913,.049,-.271)),
             (156,1.,(-.349,-.331,-.861),(.764,-.763,.171))])
    palm(c,"Left",[(1,1.,(.07,-.499,-.846),(-.639,.039,.13)),
             (20,1.,(-.391,-.847,-.216),(-.237,-.191,.87)),
             (30,1.,(-.19,-.963,.076),(.119,.049,.927)),
             (116,1.,(-.19,-.979,.069),(.127,.063,.919)),
             (140,.79,(.117,-.641,-.817),(-.716,-.196,.421)),
             (160,1.,(.163,-.331,-.917),(-.577,-.736,.041))])
    shirt(a,(.347,.396,.28),False,True)
    W.sister(c,n,(.247,.271,.177))
    for v in bpy.data.objects["Veil"].data.vertices:
        v.co.z+=.014*max(.0,min(1.,(v.co.z-.097)/.051))


def indicator(n):
    """A tipped enamelled blade retained by a pawl. Flip it over with
    the short handle. There is a pause, then a sharp run to the stop."""
    armature=pivot("Switch",P)
    black=W.rivet()
    brass=W.brass()
    lead=W.tin()
    glaze=W.glazed()
    red=W.tint("Oxblood",(.046,.006,.009),(.271,.063,.033),.006,.29)
    # Two sides of a single punched ticket, captive in a metal cradle.
    ticket=prop(pivot("Order",(.0,.0,.0)),armature)
    box("Welt",(.181,.011,.104),(.0,.0,.0),brass,ticket,edge=.004)
    box("Card",(.171,.003,.096),(.0,-.006,.0),glaze,ticket,edge=.0013)
    box("Card",(.171,.003,.096),(.0,.006,.0),red,ticket,edge=.0013)
    typeon(ticket,"COT  9",(.0,-.0079,-.004),.047,black,True)
    typeon(ticket,"N O      4  7",(.0,-.0079,.031),.011,black)
    for x in (-.039,.039):
        box("Rule",(.041,.0004,.00097),(x,-.008,.019),black,ticket,edge=.0)
    other=typeon(ticket,"HOLD",(.0,.0079,.004),.051,glaze,True)
    other.rotation_euler.x=-pi/2.
    for sign in (-1.,1.):
        x=.094*sign
        prop(rod("Pin hinge",(x,.0,.0),(x+.013*sign,.0,.0),.007,brass),armature)
        box("Jamb",(.011,.016,.121),(.103*sign,.0,.0),lead,armature,edge=.003)
        for k in (-1.,1.):
            prop(L.cyl("Rivet",.0047,.013,(.076*sign,.0,.037*k),black,18,(90.,.0,.0)),ticket)
        prop(rod("Bar",(x,.0,.054),(x,.0,.176),.0071,lead),armature)
    prop(rod("Arm",(-.123,.0,.133),(.161,.07,.121),.0097,black),armature)
    prop(rod("Brace",(.104,.0,-.034),(.166,.067,-.041),.0073,black),armature)
    prop(rod("Spindle",(-.111,.0,.0),(-.139,.0,.0),.0097,brass),armature)
    lever=prop(pivot("Latch",FOB),armature)
    prop(rod("Lever",(.0,.0,.0),(.0,-.076,.0),.0067,lead),lever)
    prop(L.ball("Button",.0145,(.0,-.076,.0),brass,3),lever)
    prop(L.cyl("Spool",.022,.016,(.0,.0,.0),lead,31,(.0,90.,.0)),lever)
    prop(L.cyl("Arbor",.008,.016,(-.009,.0,.0),brass,31,(.0,90.,.0)),lever)
    for f in range(1,n+1):
        key(lever,f,angles=(value(LEVER,f),.0,.0))
        angle=value([(1,.0),(73,.0),(76,4.),(79,11.),(83,43.),(86,119.),(90,181.),
              (94,169.),(97,180.),(100,177.),(101,180.)],f)
        key(ticket,f,angles=(angle,.0,.0))
    staff=P+V((.166,.067,.0))
    post=pivot("Staff",(staff.x,staff.y,.0))
    prop(L.cyl("Rod",.0106,1.326,(.0,.0,1.111),lead,32),post)
    for z0 in (.571,.891,1.219,1.374,1.571,1.769):
        prop(L.cyl("Ferrule",.017,.023,(.0,.0,z0),brass,31),post)
    prop(rod("Brace",(.0,.0,.313),(.0,.133,.313),.017,black),post)
    prop(rod("Brace",(.0,.133,.313),(.0,.0,.624),.017,black),post)
    prop(rod("Stay",(.0,.133,.313),(.0,.133,.471),.017,black),post)
    prop(rod("Arm",(.0,.0,1.761),(-.261,-.067,1.761),.011,lead),post)
    bottle(armature,n,black,lead,red,brass)


def bottle(root,n,black,lead,red,brass):
    """Glare travels through the old uneven glass. The colour remains
    very dark against the window so that the cage can come up in outline."""
    cage=prop(pivot("Spring",(.0,.0,.506)),root)
    glass=L.mat("Old glass",(.169,.341,.279),alpha=.14,rough=.213,metal=.19)
    wine=layered("Wine",(.029,.001,.003),(.173,.006,.009),13,.001,.237,0.)
    stone=layered("Stoneware",(.281,.23,.139),(.749,.596,.311),11,.004,.307)
    for sign in (-1.,1.):
        prop(rod("Wire",(.061*sign,.0,-.287),(.061*sign,.0,-.073),.0034,lead),cage)
        prop(rope("Handle",[(.061*sign,.0,-.089),(.066*sign,.0,-.051),(.049*sign,.0,-.013),(.0,.0,.011)],
                 brass,.003),cage)
    for z in (-.287,-.257,-.089):
        prop(rope("Lashing",[(.061*cos(t),.061*sin(t),z) for t in
             (j*tau/39 for j in range(40))],brass,.0021),cage)
    profile=[(.001,.001,-.281),(.043,.043,-.281),(.051,.051,-.277),
        (.056,.056,-.261),(.056,.056,-.109),(.054,.054,-.097),(.049,.049,-.087),
        (.024,.024,-.073),(.023,.023,-.043),(.026,.026,-.039),(.026,.026,-.033),
        (.018,.018,-.032),(.016,.016,-.039)]
    def rough(p,r,i):
        return p[0]+.00091*sin(7*r+.17*i),p[1]+.00073*sin(11*r+.13*i),p[2]
    rings("Blown glass",profile,glass,cage,68,rough)
    rings("Dark",[(.001,.001,-.273),(.043,.043,-.273),(.051,.051,-.264),(.052,.052,-.169),
            (.053,.053,-.158),(.049,.049,-.161),(.004,.004,-.161)],
            wine,cage,68,rough)
    prop(L.cyl("Top",.017,.031,(.0,.0,-.033),stone,36),cage)
    prop(L.cyl("Seal",.024,.011,(.0,.0,-.026),red,36),cage)
    prop(rope("Wire",[(.0,.0,-.027),(.019,-.016,-.031),(.029,.0,-.057),(.041,.0,-.079),
        (.0,-.057,-.101),(-.044,-.057,-.086)],lead,.0013),cage)
    for f in range(1,n+1):
        key(cage,f,angles=(.41*cos(.179*f),.71*cos(.276*f)+1.89*damp(f,78,17.,34.),.31*sin(.15*f)))
    # The water is coming from the roof. Two drops appear on the far rim.
    water=L.mat("Condensate",(.641,.687,.614),rough=.071,metal=.676)
    for f0 in (16,151):
        ob=prop(L.ball("Leak",.004,(.047,.0,-.29),water,3),cage)
        for f in range(f0-15,f0+4):
            t=max(.0,(f-(f0-11))/30.)
            q=V((.053,.031,-.286-4.901*t*t))
            k=value([(f0-15,.0),(f0-12,.94),(f0-6,.87),(f0,.0)],f)
            key(ob,f,q,scale=(k,k,(1.3+1.4*t)*k))

def divide(n):
    # A half-drawn linen screen cuts across the low sun at the far end.
    dark=W.rivet()
    linen=W.glazed()
    length=1.196
    x=-1.294
    prop(rod("Curtain rod",(x,-.721,2.263),(x,1.693,2.263),.017,dark))
    rows=[]
    for j in range(21):
        v=j/20.
        row=[]
        for k in range(81):
            u=k/80.
            y=1.141-u*length
            r=.034*sin(51*u-1.3*v)+.014*cos(73*u+3*v)
            row.append((x+r+.021*v*cos(33*u),y+.011*r,2.213-v*(1.735+.041*sin(17*u))))
        rows.append(row)
    for j in range(9):
        p=V(rows[0][j*10])
        rope("Tie",[p+V((.0,-.017,.0)),(x-.031,p.y,2.243),(x,p.y,2.309),
                       (x+.03,p.y,2.284),p+V((.0,.019,.0))],dark,.0041)
    drape=skin("Screen",rows,linen)
    drape.shape_key_add(name="Still")
    flap=drape.shape_key_add(name="Door latch")
    flap.slider_min=-1.
    for i,q in enumerate(flap.data):
        j,k=divmod(i,81)
        u=k/80.
        v=j/20.
        q.co+=V(( .381*v+.041*sin(9*u),-.917*v,-.011*v+v**3*.391))*(.27+.73*u*u)
    for f in range(1,n+1):
        k=value([(1,.077),(24,.131),(38,.049),(73,.144),(89,.037),(106,.014),
                  (128,.063),(139,.331),(144,.936),(153,.77),(159,.471)],f)
        flap.value=k+.081*damp(f,137,11.,17.)
        flap.keyframe_insert("value",frame=f)


def beam(a,c,n,scene):
    key_power(panel((.411,.827,1.671),(-.127,.387,1.301),18.,.307,(1.,.57,.173),True,.631),
              [(1,6.),(11,37.),(27,17.),(41,6.),(68,6.),(89,29.),(111,9.),(148,7.)])
    key_power(panel((-1.631,-.29,1.379),(-.427,.133,1.036),21.,.283,(1.,.76,.461),True,.991),
              [(1,13.),(47,16.),(131,17.),(142,31.),(145,11.)])
    panel((-.223,-1.151,1.636),(-.213,.114,1.181),13.4,.596,(.936,.827,.64),True,.331)
    panel((.413,.193,1.877),(-.083,.291,1.267),9.1,.269,(.843,.813,.973),False)
    panel((-.446,-.487,.607),(-.341,.074,.821),2.1,.196,(.636,.77,.96),False)
    scene.view_settings.exposure=-.713
    def view(f):
        m=a["bp"]["Head"][f-1]+V((-.073,-.061,.066))
        h=a["bp"]["RightHand"][f-1]+V((.013,.027,.063))
        q=c["bp"]["Head"][f-1]+V((-.024,-.119,.067))
        if f<38:
            eye=value([(1,(-.237,-.311,1.339)),(16,(-.289,-.247,1.406)),
                 (26,(-.266,-.193,1.393)),(37,(-.216,-.124,1.331))],f)
            pt=value([(1,(-.173,.216,1.607)),(14,(-.173,.216,1.531)),
                  (31,(-.171,.201,1.263)),(37,(-.171,.201,1.247))],f)
            return eye,pt,61,-1.17,pt
        if f<69:
            eye=value([(38,(-.917,-1.081,.894)),(47,(-1.016,-.961,1.024)),
                 (58,(-1.197,-.511,1.49)),(67,(-1.073,-.441,1.447))],f)
            p=focus((-.863,-.443,.726),m,value([(38,.092),(44,.194),(48,.537)],f))
            return eye,focus(p,q,value([(38,.0),(45,.0),(52,.831),(56,.91),(68,.944)],f)),49,1.84,focus(
                     (-.863,-.443,.726),q,value([(38,.0),(45,.091),(51,.94)],f))
        if f<114:
            eye=value([(69,(-.451,-.104,1.358)),(82,(-.414,-.081,1.291)),
                     (92,(-.381,-.146,1.227)),(108,(-.216,-.131,1.199))],f)
            t=value([(69,.781),(78,.741),(85,.417),(94,.193),(107,.046)],f)
            aim=focus(P,bolt(f),t)
            return eye,aim,53,1.31+1.3*damp(f,90,11.,19.),aim
        eye=value([(114,(-.853,-.643,1.214)),(126,(-.783,-.646,1.164)),
            (142,(-.961,-.714,.993)),(159,(-1.021,-.847,.941))],f)
        k=focus(m,h,value([(114,.223),(125,.537),(138,.61),(149,.36),(159,.221)],f))
        t=value([(114,.0),(139,.0),(149,.079),(157,.141)],f)
        return eye,focus(k,q,t),43,-3.17,focus(m,q,t*2.44)
    operate(scene,n,view,5.41,.213)

def direct(s,scene,actors,n):
    a,c=actors["patient"],actors["extra0"]
    costume(a,c,n)
    W.hall(s,n,832,.537,(.849,.667,.476),.029)
    indicator(n)
    divide(n)
    root=W.cot(.0,.0,Z,"6",hang=False)
    plaque=next(o for o in root.children if o.name.startswith("Number"))
    plaque.location=V((-.863,-.443,.134))
    W.cushion(root,n,.091,[(1,.674),(71,.627),(89,.579),(111,.227),(123,.031),(144,.526)])
    W.bedroll(root,n,.063,.26,(.261,.189,.171),
         [(1,.39),(21,.11),(48,.94),(71,.17),(89,.93),(108,.18),(123,.83),(142,.14)],bulk=.133)
    for y in (1.438,2.541):
        p=W.cot(.017,y,.513,"8" if y<2. else "10",hang=False)
        W.cushion(p,n,.091)
    beam(a,c,n,scene)


ROLL={"tx_blood":(prepare,direct)}

