"""Litany. At the west pier the sound of the nave opens out.
A parish converts its church to a second ward. March, 1919.
"""
from period8_tools import *
from period8_billet import shirt,taper,band,typeon
from period8_station import hurricane
from period8_traverse import S,dust
from period8_action import turn
from period8_tunic import dress
import period8_ward as W
import random

STEP=32./41.33
SPEED=.0361
ROWS=(2.09,3.173,4.277,5.406,6.493,7.576,8.669,9.746)
Z=.538
X=1.693
D=V((-.097,-.972,-.139)).normalized()
TH=V((-.841,.041,.513)).normalized()
H=D*.097+D.cross(TH).normalized()*.043


def prepare(s):
    s.pop("ev_hair",None)
    s.pop("ev_hair_opts",None)
    W.clear(s,539,.067)
    s.update(set="aidpost",pos=[.0,8.691,-.013],path_linear=True,
       path=[[1,[.0,.0,.0]],[150,[.0,-SPEED*149,.0]]],
       clips=[dict(clip="walking_man",src="../meshy/soldier_walking.glb",
                           **{"from":.0,"to":32.},loops=5,speed=STEP)])
    actor(s,6,"dread",[(1,.344),(41,.161),(69,.481),(91,.264),(121,.646),(149,.417)],
          [(1,-.11,-.167),(21,-.731,-.117),(41,.417,-.44),(54,.79,-.391),
           (75,.237,-.219),(90,-.681,-.617),(104,-.713,-.513),(121,.611,.171),
           (132,.59,-.49),(149,-.797,-.627)],[7,18,63,92,135,147],
          hat=False,cut="short04",gripR=[(1,.271),(57,.443),(91,.167),(131,.614)],
          gripL=[(1,.843),(56,.917),(80,.796),(119,.913),(149,.873)])
    bend(s,pose("Head","x",(1,12),(17,14),(28,7),(49,16),(57,21),(75,14),
         (89,13),(102,19),(112,25),(121,2),(136,11),(149,24)),
        pose("Head","y",(1,14),(13,-11),(32,17),(46,22),(63,31),(91,-38),
        (102,-24),(118,-11),(124,27),(136,24),(149,-29)),
        pose("Spine","y",(1,3),(25,-4),(53,11),(78,4),(102,-11),
             (119,-3),(131,9),(147,-4)))
    def carry(f):
        t=tau*(f-1)/41.33
        dy,dz=value([(1,(-.219,1.127)),(14,(-.29,1.19)),(38,(-.297,1.074)),
              (54,(-.304,1.141)),(69,(-.327,1.217)),(91,(-.211,1.014)),
              (105,(-.319,1.194)),(111,(-.319,1.25)),(126,(-.347,1.303)),
              (141,(-.314,1.219)),(149,(-.317,1.096))],f)
        return [.389+.023*sin(t)+.021*sin(f*.117),8.691-(f-1)*SPEED+dy+.048*cos(t),
                dz+.027*sin(2*t)]
    s["reach"]=[dict(bone="LeftForeArm",keys=[[f,carry(f),1.] for f in range(1,151,2)])]
    s["extras"]=[]
    for j,(y,side,identity,at) in enumerate((
            (ROWS[0],1,11,14),(ROWS[0],-1,9,50),(ROWS[1],-1,4,90),
            (ROWS[1],1,13,122),(ROWS[2],1,12,71),(ROWS[2],-1,2,33))):
        a=dict(char="soldier",glb="soldier_lib0.glb",pos=[X*side,y,Z+.017],
           yaw=-90.*side,inplace=1.,clips=[dict(clip="Cough_While_Sleeping",
           **{"from":3,"to":21},hold=177,speed=.041)])
        actor(a,identity,"gasp" if j<4 else "weak",[(1,.117),(at-6,.211),(at,.804),
              (at+9,.491),(at+21,.219)],[(1,.037,-.141),(at,.473,.0),(at+31,-.671,.03)],
              [at-3,at+4,at+13],hat=False,cut="short04",tight_collar=False,lod="support",
              lids=[(1,.941 if j%2 else .516),(at-5,.327),(at,.911),(at+16,.413),(147,.817)],
              gripR=[(1,.244)],gripL=[(1,.217)])
        sign=1 if j%2 else -1
        bend(a,pose("Head","y",(1,-23*sign),(at-6,-31*sign),(at,-38*sign),(at+26,-29*sign)),
               pose("Head","x",(1,-9),(at-7,-7),(at,13),(at+11,-4),(147,-9)),
               pose("Spine","x",(1,1),(at-3,2),(at,8),(at+6,-2),(at+12,1)))
        a["reach"]=[]
        for sgn,limb in ((1.,"Left"),(-1.,"Right")):
            sy=-side*sgn
            rest=[X*side+.013,y+sy*.27,Z+.14]
            if sy<0 and j<=3:
                contact=[[at-14,rest,.963],[at-6,dict(mouth=True,off=(.086*sgn,.044,-.027)),.79],
                         [at,dict(mouth=True,off=(.083*sgn,.056,-.031)),.984],
                         [at+8,dict(mouth=True,off=(.083*sgn,.057,-.031)),.887],
                         [at+17,rest,.97]]
            else:
                contact=[]
            a["reach"].append(dict(bone=limb+"ForeArm",pole=(X*side,y+sy,.611),
                    pole_angle=-136. if sgn>0. else -48.,keys=[[1,rest,1.],*contact,[150,rest,1.]]))
        s["extras"].append(a)
    directions(s,"Litany. The parish has given them the use of the whole nave. A light makes its way down the aisle. A draught turns a page.",
        [(1,"the echo of a large high room, boots on stone"),(10,"shoe"),
          (14,"nearest cough"),(31,"shoe"),(39,"clear the pier"),
          (50,"second cough"),(51,"shoe"),(72,"shoe, a groan from the third cot"),
          (90,"a cry from the left"),(93,"shoe"),(94,"cot creak"),
          (108,"page turns to 122"),(113,"shoe"),(122,"last cough"),
          (134,"shoe"),(143,"lantern creaks")],cuts=[95],wear=.731,dye="amber")


def cast(a,actors,n):
    turn(a,n,[42,84,125],3,4)
    palm(a,"Left",[(1,1.,tuple(D),tuple(TH)),(150,1.,tuple(D),tuple(TH))])
    dress(a,False,False,True,brace=True,collar=.813)
    for j in range(6):
        c=actors["extra"+str(j)]
        tone=[(.487,.431,.371),(.193,.211,.219),(.714,.693,.596)][j%3]
        shirt(c,tone,False,True)
    light=hurricane((.0,.0,.0),n,11.,3,91,1.071)
    for f in range(1,n+1):
        centre=V(a["bp"]["LeftHand"][f-1])+H
        t=tau*(f-6)/41.33
        angles=(8.3*cos(t)+1.3*sin(f*.12)+9.*damp(f,108,29.,19.),
                   4.1*sin(t)+2.*cos(t*.37),7.3*cos(t*.713)-9.)
        key(light,f,centre,angles)


def bays(n):
    oak,dark,iron=W.wood(),W.brown(),W.rivet()
    stone=W.tint("Dry limestone",(.149,.139,.119),(.567,.499,.371),.023,.894)
    shadow=W.tint("Carved limestone",(.039,.027,.014),(.214,.193,.147),.019,.891)
    tile=W.tint("Flag",(.091,.083,.067),(.239,.193,.139),.01,.277)
    slate=W.tint("Blue stone",(.026,.024,.019),(.161,.189,.191),.007,.36)
    box("Base",(8.,14.,.091),(.0,5.,-.053),shadow)
    for j in range(20):
        y=-.621+j*.611
        for i in range(11):
            x=(i-5)*.611
            box("Slab",(.607,.607,.074),(x,y,-.038),slate if (i+j)%2 else tile,edge=.003)
    # The two clipped aisles share the centre of one pointed vault.
    x=2.983
    for side in (-1.,1.):
        box("Aisle",(1.1,13.,4.69),(4.23*side,5.,2.343),shadow)
        box("Vault",(1.43,13.,.179),(3.16*side,5.,4.056),stone,rot=(.0,side*46.,.0))
        box("Clerestory",(4.234,13.,.193),(1.45*side,5.,5.167),shadow,rot=(.0,side*27.,.0))
    for y in (1.049,3.607,6.133,8.69,11.243):
        for side in (-1.,1.):
            p=side*x
            order=pivot("Columns",(p,y,.0))
            rings("Shaft",[(.31,.31,.0),(.31,.31,.17),(.247,.247,.288),(.217,.217,.334),(.2,.2,.397),
                (.203,.203,2.829),(.22,.22,2.87),(.224,.224,2.89),(.27,.27,2.921),(.297,.297,3.069),
                (.334,.334,3.081),(.337,.337,3.147),(.321,.321,3.169)],stone,order,28)
            for axis in (-1.,1.):
                prop(rod("Shaft",(.0,.181*axis,.331),(.0,.181*axis,2.881),.053,stone),order)
            path=[]
            for j in range(29):
                t=j*.047
                px=side*(x-(1.-cos(t))*3.732)
                path.append((px,y,3.139+2.774*sin(t)))
            rope("Rib",path,stone,.133)
            rope("Drip",[(u,v-.107,w-.02) for u,v,w in path],shadow,.041)
            if y>10.:
                continue
            for d in (-1.,1.):
                path=[(p,y+1.274+d*(1.274-(1.-cos(t))*1.691),3.139+1.599*sin(t))
                      for t in (i*.055 for i in range(25))]
                rope("Moulding",path,stone,.17)
            if y<8.:
                support=pivot("Light",(side*3.67,y+1.277,2.491),-90.*side)
                window(support,1.)
    # The west wall is pierced behind a high rose, with a second layer
    # of leaded glass. It glows rather than clipping to the sky.
    box("West wall",(7.617,.34,6.9),(.0,11.711,3.36),shadow)
    wheel=pivot("Rose",(.0,11.514,3.967))
    rose(wheel,1.477)
    for side in (-1.,1.):
        window(pivot("Bay light",(2.261*side,11.479,2.644)),.93)
        for j in range(6):
            length=.76+(.21*j)
            L.cyl("Pipe",.057,length,(side*(1.1+j*.129),10.937,length*.5+.894),
                  W.tin(),21)
        box("Return",(.991,.779,.953),(1.461*side,11.014,.476),dark,edge=.023)
    box("Altar",(1.614,.642,.916),(.0,10.769,.459),oak,edge=.027)
    box("Holland",(1.665,.684,.283),(.0,10.747,.849),W.duck(),edge=.043)
    box("Cross",(.107,.094,1.421),(.0,10.901,1.667),W.brass())
    box("Arms",(.971,.097,.119),(.0,10.901,1.941),W.brass())
    # Near the font the tracking shot travels behind the fluted pier.
    pier=pivot("Pier",(-1.417,.436,.0))
    rings("Font",[(.41,.41,.0),(.41,.41,.21),(.267,.267,.317),(.234,.234,.364),
          (.229,.229,2.917),(.37,.37,3.11)],stone,pier,41)
    for j in range(9):
        x,y=.221*cos(tau*j/9),.221*sin(tau*j/9)
        prop(rod("Reed",(x,y,.293),(x,y,2.87),.053,stone),pier)
    votive=prop(pivot("Holder",(-.041,-.311,.891)),pier)
    box("Holder",(.373,.27,.041),(.0,.0,.0),iron,votive)
    taper((-1.454,.094,.913),n,42,3.941)


def glass():
    def pane(label,rgb,lum):
        return L.mat(label,rgb,rough=.491,emit=rgb,emit_strength=lum)
    return [pane("Early light",(.986,.813,.561),3.91),pane("Madder",(.73,.119,.116),1.41),
            pane("Blue",(.084,.217,.67),2.31),pane("Amber",(.984,.219,.061),2.39)]


def rose(root,r):
    lead=W.rivet()
    panes=glass()
    prop(L.cyl("Glazing",r,.03,(.0,.0,.0),panes[0],57,(90.,.0,.0)),root)
    for j in range(12):
        a=tau*j/12
        points=[]
        for k in range(31):
            t=tau*k/30.
            u=r*(.619+.351*cos(t));v=r*.119*sin(t)
            points.append((u*cos(a)-v*sin(a),-.029,u*sin(a)+v*cos(a)))
        skin("Petal",[[p,(.611*r*cos(a),-.031,.611*r*sin(a))] for p in points],
               panes[1+j%3],root)
        prop(rope("Lead",points,lead,.051),root)
        prop(rod("Spoke",(.0,-.04,.0),(r*cos(a+.263),-.04,r*sin(a+.263)),.037,lead),root)
    for rad in (r*.239,r*.887,r):
        prop(rope("Hoop",[(rad*cos(t),-.067,rad*sin(t)) for t in
                (tau*j/55. for j in range(56))],lead,.047),root)
    prop(L.cyl("Boss",r*.179,.044,(.0,-.071,.0),panes[3],24,(90.,.0,.0)),root)


def window(root,scale):
    root.scale=(scale,)*3
    lead=W.rivet()
    amber,dark,cold,gold=glass()
    def top(u):
        return .484+.734*max(.0,1.-abs(u)**1.137)**.529
    for i in range(5):
        a,b=i*.4-1.,i*.4-.6
        grid=[]
        for t in (a,.5*(a+b),b):
            z=top(t)
            grid.append([(.761*t,.0,-1.34),(.761*t,.0,z)])
        skin("Pane",grid,(dark,cold,amber,cold,dark)[i],root)
        prop(rod("Pier",(.761*a,-.031,-1.411),(.761*a,-.031,top(a)),.034,lead),root)
    for z in (-1.327,-.543,.163):
        box("Bar",(1.631,.117,.053),(.0,-.066,z),lead,root)
    for sign in (-1.,1.):
        prop(rope("Ogee",[(.761*t*sign,-.036,top(t)) for t in
               (i/22. for i in range(23))],lead,.079),root)
    rose(prop(pivot("Quatrefoil",(.0,-.114,.669)),root),.346)


def bedding(actors,n):
    for j,y in enumerate(ROWS):
        for side in (-1.,1.):
            if j>3 and (side==1. and j in (4,6) or side==-1. and j in (5,7)):
                continue
            root=W.cot(side*X,y,Z,str(j*2+1+(side>0)) if side<0 else "",turn=180. if side>0 else .0,
                   hang=j>=3 and j%2==0)
            if j<3:
                index=(0,1,3,2,4,5)[2*j+int(side<0.)]
                at=(14,50,90,122,71,33)[index]
                W.cushion(root,n,.091,[(max(1,at-13),.019),(at,.68),(at+11,.0)])
                W.bedroll(root,n,-.114,.352,((.111,.137,.123),(.193,.147,.091),(.271,.227,.167))[index%3],
                        [(1,.0),(at-9,.337),(at,1.63),(at+6,-.61),(at+19,.117)],bulk=.021)
                if index==2:
                    for f in range(91,118):
                        key(root,f,(side*X,y+.006*damp(f,92,8.,9.),Z+.009*damp(f,92,11.,9.)))
            elif side>0:
                W.cushion(root,n,.073)
    ground_contact([(.0,5.69,.0001,1.071,9.91,.0)]+[(s*X,5.614,.0001,2.543,11.311,.0)
                     for s in (-1.,1.)],.311)

BOOK=V((-.607,1.304,.961))


def litany(n):
    """There is a draught under a door in the nave. After the prayer
    for the absent, a page for the sick is held down by a ribbon."""
    ink=W.rivet()
    dark=W.brown()
    metal=W.brass()
    binding=W.tint("Spanish calf",(.037,.011,.006),(.133,.034,.013),.013,.491)
    paper=W.tint("Bible paper",(.413,.327,.223),(.841,.781,.616),.016,.854)
    aged=W.tint("Gilt",(.327,.161,.033),(.837,.47,.13),.009,.391,.53)
    ribbon=W.tint("Crimson silk",(.09,.011,.007),(.317,.031,.019),.011,.621)
    shaft=pivot("Lectern",BOOK,-11.)
    rings("Pedestal",[(.221,.221,-.959),(.217,.217,-.913),(.089,.089,-.851),
       (.041,.041,-.814),(.04,.04,-.297),(.071,.071,-.25),(.077,.077,-.193),
       (.119,.119,-.131),(.119,.119,-.119)],dark,shaft,36)
    for side in (-1.,1.):
        prop(rod("Brace",(.0,.0,-.293),(.127*side,.0,-.076),.027,metal),shaft)
    top=prop(pivot("Register",(.0,.0,-.059)),shaft)
    top.rotation_euler.x=radians(17.)
    box("Desk",(.587,.393,.047),(.0,.0,-.019),dark,top,edge=.011)
    box("Rest",(.596,.021,.046),(.0,-.186,.003),dark,top,edge=.007)
    box("Binding",(.417,.309,.021),(.0,.0,.017),binding,top,edge=.007)
    for side in (-1.,1.):
        p=prop(pivot("Stack",(.0,.0,.059)),top)
        p.rotation_euler.y=radians(-side*4.3)
        box("Leaves",(.191,.283,.037),(.101*side,.0,-.017),paper,p,edge=.0037)
        for m in range(4):
            box("Gilt",(.184,.002,.001),(.101*side,-.141,-.009*m),aged,p)
        box("Imprint",(.19,.28,.0017),(.101*side,.0,.001),paper,p)
        heading="THE SICK" if side>0 else "THE ABSENT"
        lines=(("Let no man wake alone.","At the hour when the","last lamp burns low,","give us the strength","to sit beside him.") if side>0 else (
               "Think of the ones","who leave a place","at the common table.","May we be there","when they return."))
        for i,line in enumerate([heading,*lines]):
            label=typeon(p,line,(.101*side,[.097,.052,.016,-.009,-.034,-.059][i],.0024),
                    (.031 if side>0 else .024) if i==0 else .0167,ink,i==0)
            label.rotation_euler=(.0,.0,.0)
        for y in (.073,-.094):
            box("Rule",(.131,.0013,.0004),(.101*side,y,.0021),ink,p,edge=0.)
    prop(rope("Ribbon",[(.0,.129,.059),(.013,.0,.062),(.021,-.141,.063),
              (.019,-.152,.033),(.016,-.157,.021),(.013,-.231,-.039)],ribbon,.0041),top)
    # Twist begins at the unweighted lower corner. The top corner of
    # the leaf follows it, and both overshoot just a little on landing.
    def sheet(frame):
        rows=[]
        for j in range(33):
            v=j/32.
            row=[]
            for i in range(24):
                u=i/23.
                q=(frame-105.-2.*v-.87*(1.-u))/15.
                t=max(.0,min(1.,q));t=t*t*(3.-2.*t)
                phase=.087+(pi-.174)*t
                phase+=.49*sin(pi*t)*(u*.91-.53)+.009*cos(7.*v)
                phase-=.131*damp(frame,122,11.,6.)
                r=.192*u+.003
                row.append((r*cos(phase),.279*(v-.5),
                         .064+r*sin(phase)+.0041*sin(v*4+u*2.)*u))
            rows.append(row)
        return rows
    leaf=skin("Page",sheet(1),paper,top)
    leaf.shape_key_add(name="Rest")
    for f in range(105,138,2):
        key0=leaf.shape_key_add(name="Leaf")
        for j,q in enumerate([p for row in sheet(f) for p in row]):
            key0.data[j].co=q
        for k,w in ((f-2,.0),(f,1.),(f+2,.0)):
            if f==137 and w==.0 and k>f:
                break
            key0.value=w
            key0.keyframe_insert("value",frame=k)
    leaf.modifiers.new("Parchment","SOLIDIFY").thickness=.0017
    dust(101,(-.468,1.486,.994),(.437,1.31,.34),9,734,.21,47,21)


def exposure(a,scene,n):
    panel((1.361,-.679,3.417),(.0,4.64,1.216),181.,2.117,(.74,.826,1.),False,1.931)
    panel((-.649,9.873,3.811),(.0,3.0,.0),194.,2.171,(1.,.793,.439),True,1.517)
    panel((-.447,9.747,2.873),(.0,11.17,1.607),127.,1.913,(1.,.739,.341),False)
    for j,y in enumerate((1.713,4.747,7.439)):
        for s in (-1.,1.):
            panel((3.371*s,y+1.327,2.981),(-1.47*s,y,.211),
                  94. if s>0. else 139.,.811,
                  (1.,.674,.37) if s>0. else (.677,.736,1.),s<0.,1.417)
    key_power(panel((-.71,.6,1.47),BOOK,5.4,.61,(1.,.81,.71),False,.271),
                [(1,1.),(94,2.),(95,6.614),(123,7.1),(150,4.491)])
    panel((.743,2.378,2.041),(.0,4.441,1.117),34.7,.861,(1.,.791,.533),False)
    S.mist((-3.51,3.51,1.161,11.49,.103,5.746),.039,(.683,.669,.631))
    scene.view_settings.exposure=-.913
    def camera(f):
        h=V(a["bp"]["Head"][f-1])+V((.0,-.137,.061))
        light=V(a["bp"]["LeftHand"][f-1])+V((-.067,-.031,-.331))
        if f<95:
            eye=value([(1,(-2.141,-1.634,1.173)),(16,(-1.846,-1.619,1.134)),
                (39,(-1.179,-1.343,1.534)),(73,(-.177,-1.017,1.987)),
                (94,(.181,-.713,2.009))],f)
            centre=focus((-1.463,.073,1.061),(.0,6.401,1.281),
                         value([(1,.0),(18,.214),(29,.707),(39,.971),(58,1.)],f))
            sharp=focus((-1.454,.111,1.114),light,value([(1,.0),(21,.041),(32,.61),(43,1.)],f))
            return eye,centre,value([(1,41.),(41,31.),(63,29.),(93,34.)],f),-.21,sharp
        eye=focus((-.829,.479,1.19),(-.583,.719,1.337),(f-95.)/55.)
        aim=focus(BOOK,h,value([(95,.036),(105,.016),(113,.021),(122,.014),(134,.093),(144,.521),(150,.76)],f))
        sharp=focus(BOOK,h,value([(95,.33),(101,.0),(125,.0),(139,.762),(148,1.)],f))
        return eye,aim,value([(95,42.),(114,52.),(123,54.),(137,47.),(149,41.)],f),.617,sharp
    operate(scene,n,camera,5.11,.349)

def direct(s,scene,actors,n):
    a=actors["patient"]
    cast(a,actors,n)
    W.wipe()
    bays(n)
    bedding(actors,n)
    litany(n)
    exposure(a,scene,n)


ROLL={"ev_hospitals":(prepare,direct)}

