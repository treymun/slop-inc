"""The thirty-first entry. December 1918.

A photograph from the cot and a fresh entry in the field ledger.
The old film's caption is the last thing the operator sees.
"""
from period8_tools import *
from period8_billet import shirt,desk,stool,writing
from period8_tumble import typeon
from period8_postcard import D,TH,OFFSET,SHAFT
from period8_pulley import seated
from period8_traverse import S,dust
from mathutils import Euler
from math import atan2,acos,degrees
import period8_ward as W
import random

H=.733
LEDGER=V((-.024,.116,H+.009))
G=V((.219,.104,H+.063))
BED=V((-.537,1.731,.411))
PD=V((-.126,-.974,.073)).normalized()
PT=V((-.197,.014,.986)).normalized()
PEG=V((.062,.0,.011))
PALM=PD*.096+PD.cross(PT).normalized()*.043
FACE=[
  (1,(.0,.0,.0,-3.,.0,-11.)),(60,(.0,.0,.0,-3.,.0,-11.)),
  (62,(.0,.0,.001,.0,1.,-11.)),(65,(.001,.02,.061,1.,-14.,-15.)),
  (74,(.037,.038,.219,11.,9.,-19.)),(82,(.025,.096,.341,1.,-6.,-23.)),
  (94,(-.032,.066,.373,4.,-7.,-14.)),(102,(-.032,.117,.369,7.,6.,-39.)),
  (108,(-.071,.086,.374,-4.,7.,-33.)),(113,(-.016,.097,.341,21.,3.,-11.)),
  (120,(.016,.071,.174,24.,-7.,1.)),(125,(.019,.036,.057,12.,-4.,-11.)),
  (128,(.0,.0,.0,-3.,.0,-11.)),(131,(.0,.0,.001,-2.,1.,-10.)),(134,(.0,.0,.0,-3.,.0,-11.))]


def portrait(f):
    vals=value(FACE,f)
    return G+V(vals[:3]),Euler(list(map(radians,vals[3:]))).to_matrix()


def phrase(f):
    # The nib touches at the thirty-first tick, then once more to mark
    # the line for whoever has to read this at daybreak.
    x,y,z=value([(1,(.007,-.013,.039)),(19,(.041,-.031,.027)),(28,(.044,-.059,.051)),
        (34,(.011,-.041,.116)),(46,(-.051,.013,.047)),(59,(-.13,.017,.034)),
        (87,(-.126,.061,.024)),(109,(-.124,.051,.037)),(128,(-.09,.034,.081)),
        (136,(-.014,-.031,.047)),(142,(-.049,-.031,.0)),(148,(-.071,-.046,.0)),
        (151,(-.069,-.039,.011)),(157,(-.043,-.013,.026)),(167,(-.013,.044,.019)),
        (172,(-.011,.057,.0)),(177,(-.059,.057,.0)),(184,(-.154,.057,.0)),
        (186,(-.17,.057,.0)),(189,(-.181,.066,.016)),(193,(-.184,.081,.041)),
        (199,(-.193,.06,.074)),(205,(-.213,.04,.091))],f)
    return LEDGER+V((x,y+.00079*sin(f*.677),z+.00071))


def prepare(s):
    s.pop("ev_coat",None)
    s.pop("pose_add",None)
    s.update(char="soldier",glb="soldier_lib0.glb",set="aidpost",inplace=1.,
           pos=[-.191,.266,.063],yaw=.0,clips=[{"clip":"Chair_Sit_Idle_M","from":1,"to":63,"speed":.157}])
    W.clear(s,214,.041)
    actor(s,14,"dread",[(1,.097),(17,.137),(29,.097),(37,.471),(51,.214),
          (69,.179),(82,.19),(97,.426),(105,.583),(112,.653),(121,.51),
          (136,.347),(154,.413),(164,.631),(193,.317)],
        [(1,-.137,-.691),(16,-.246,-.657),(31,-.793,.279),(39,-.941,.133),
          (53,.557,-.691),(71,.337,-.47),(83,.013,.216),(91,-.114,.123),
          (101,.147,.069),(109,.171,.146),(111,-.761,.139),(122,-.449,-.587),
          (147,-.111,-.761),(158,-.441,-.63),(172,.04,-.793),(186,-.614,-.71),(201,.21,.07)],
        [27,43,74,102,113,126,151,191],hat=False,cut="short04",tight_collar=False,
        lids=[(1,.179),(35,.17),(61,.19),(76,.271),(91,.396),(107,.06),
             (126,.217),(143,.361),(164,.119),(182,.141),(191,.314)],
        gripR=[(1,2./3.),(205,2./3.)],
        gripL=[(1,.129),(27,.161),(42,.193),(53,.111),(58,.246),(62,.717),
          (93,.744),(112,.731),(127,.741),(133,.316),(141,.219),(155,.197),(184,.129)])
    bend(s,pose("Head","x",(1,14),(19,23),(29,21),(37,-9),(44,-14),(58,21),
         (66,16),(81,1),(93,3),(105,-4),(114,1),(128,19),(143,23),(153,19),
         (167,9),(181,14),(204,1)),
       pose("Head","y",(1,-7),(26,-4),(37,-65),(45,-71),(56,21),(65,26),
          (83,34),(94,23),(101,17),(110,21),(115,-21),(124,11),(129,17),
          (137,-6),(149,-11),(163,-3),(182,-13),(202,-21)),
       pose("Head","z",(1,-6),(31,1),(41,-17),(59,6),(86,9),(103,-6),(125,7),(145,-11),(191,1)),
       pose("Spine01","y",(1,-2),(28,-7),(41,-39),(56,11),(73,13),(94,11),
          (113,3),(133,6),(148,-2),(168,-9),(203,4)),
       pose("Spine","x",(1,7),(22,11),(35,-3),(41,-8),(59,9),(65,7),
          (78,1),(91,4),(109,3),(127,13),(146,11),(158,4),(174,13),(190,17),(203,3)),
       pose("Spine02","x",(1,11),(28,9),(42,-1),(59,13),(79,4),(98,6),
          (118,1),(127,19),(146,9),(157,6),(174,11),(186,21),(201,14)))
    left=[[1,[.216,.309,.843],1.],[26,[.218,.317,.849],1.],
            [42,[.311,.414,.891],1.],[51,[.377,.289,.871],1.]]
    for f in range(57,135):
        p,r=portrait(f)
        left.append([f,list(p+r@(PEG-PALM)),1.])
    left.extend([[139,[.349,.267,.864],1.],[146,[.277,.28,.88],1.],
               [156,[.147,.281,.859],1.],[166,[.131,.261,.814],1.],
               [188,[.129,.264,.813],1.],[204,[.121,.267,.817],1.]])
    right=[[f,list(phrase(f)-OFFSET+SHAFT*.0127),1.] for f in range(1,206)]
    s["reach"]=[dict(bone="RightForeArm",pole=(-1.44,.177,.266),pole_angle=-48.,keys=right),
        dict(bone="LeftForeArm",pole=(1.19,.169,.247),pole_angle=-136.,keys=left)]
    c=s["extras"][0]
    c.update(pos=list(BED+V((.0,.0,.017))),yaw=90.,inplace=1.,
      clips=[{"clip":"Cough_While_Sleeping","from":3,"to":32,"speed":.117}])
    actor(c,11,"gasp",[(1,.147),(26,.217),(30,.716),(37,.283),(53,.071),
          (102,.247),(110,.747),(118,.149),(132,.217),(183,.071)],
       [(1,.0,.0),(43,.0,.0),(136,.0,.0)],hat=False,cut="short04",
       lids=[(1,1.),(205,1.)],tight_collar=False,lod="support",
       gripL=[(1,.217),(37,.617),(53,.211),(104,.397),(123,.129)],
       gripR=[(1,.316),(30,.511),(61,.279),(111,.391),(128,.131)])
    bend(c,pose("Head","x",(1,-4),(27,-9),(32,9),(38,-11),(61,-9),(106,-7),(112,6),(123,-8),(201,-7)),
         pose("Head","y",(1,-26),(30,-11),(45,-31),(96,-26),(114,-11),(134,-21),(187,-27)),
         pose("Spine","x",(1,.0),(28,3),(31,13),(36,2),(49,-1),(109,4),(112,9),(118,1),(173,.0)))
    def rest(sign,side):
        p=BED+V((-.017,.266*sign,.136))
        return dict(bone=side+"ForeArm",pole=(BED.x,BED.y+sign,.644),pole_angle=-136. if sign>0 else -48.,
              keys=[[f,list(p+V((.0,.0,d))),1.] for f,d in
                    [(1,.0),(31,.037),(47,.006),(91,.0),(113,.031),(133,.0),(191,.0)]])
    c["reach"]=[rest(1.,"Left"),rest(-1.,"Right")]
    directions(s,"The thirty-first entry in the ward book. A sleeping man's cough, a portrait behind glass. The doctor turns away and underlines the last two words.",
         [(1,"a close tent at night, rain on canvas"),(19,"wood creak"),(30,"a cough on the far cot"),
          (48,"sleeve on oak"),(62,"brass and glass touch"),(91,"a long breath"),
          (110,"the cough again"),(128,"glass back on oak, wire clip shifts"),
          (142,"one short scratch, pen lifted"),(172,"underline through 186"),
          (191,"two low knocks from a loosened guy rope")],cuts=[42,71,119,163],
          wear=1.107,dye="amber",edge_flare=.427)


def dress(a,c,n):
    palm(a,"Right",[(1,1.,D,TH),(205,1.,D,TH)])
    left=[(1,1.,(-.416,-.814,.016),(-.81,.141,.243)),
           (41,1.,(-.371,-.793,-.081),(-.61,.117,.419)),
           (52,1.,(-.359,-.837,-.14),(-.271,.041,.761))]
    for f in range(57,135):
        p,r=portrait(f)
        left.append((f,1.,tuple(r@PD),tuple(r@PT)))
    left.extend([(143,1.,(-.49,-.817,.016),(-.779,.061,.391)),
             (159,1.,(-.393,-.913,-.01),(-.806,.317,.126)),
             (205,1.,(-.43,-.894,.019),(-.817,.237,.136))])
    palm(a,"Left",left)
    shirt(a,(.709,.681,.519),False)
    seated(a,n)
    shirt(c,(.31,.411,.39),False,True)
    for side,sign in (("Left",1),("Right",-1)):
        palm(c,side,[(1,1.,(.931,.031*sign,-.167),(.09,.791*sign,.141)),
                     (205,1.,(.941,.073*sign,-.191),(.07,.843*sign,.211))])


def medallion(n,brass,iron):
    # A little glass portrait in a folding presentation mount. The handle
    # is a length of wire the sitter worked into the edge. A photograph
    # pinned directly to opaque paper wouldn't light from both sides.
    core=pivot("Keepsake",G)
    bronze=layered("Rolled silver",(.311,.277,.217),(.781,.717,.619),11,.003,.241,.819)
    silk=L.mat("Silvered glass",(.839,.684,.426),emit=(1.,.841,.517),emit_strength=.471,
                 metal=.19,rough=.154)
    border=layered("Velvet",(.047,.014,.007),(.269,.083,.037),31,.011,.94,.0,.19)
    sepia=layered("Paper cut",(.011,.006,.003),(.047,.024,.009),17,.011,.559)
    flash=L.mat("Foxing",(.689,.557,.31),emit=(1.,.747,.463),emit_strength=.741,rough=.279)
    box("Cartouche",(.076,.006,.121),(.0,.0,.0),border,core,edge=.003)
    for sign in (1.,-1.):
        box("Spine",(.006,.009,.121),(sign*.037,.0,.0),brass,core)
        box("Lip",(.079,.009,.006),(.0,.0,sign*.059),brass,core)
        box("Stop",(.047,.021,.003),(.0,.0,sign*.061),iron,core)
        p=prop(pivot("Portrait",(.0,-.00302*sign,.002),90.-90.*sign),core)
        def cameo(name,x,h,w,t,y,mat):
            return prop(L.ball(name,.001,(x,-y,h),mat,3,(w*1e3,.39,t*1e3)),p)
        def die(name,poly,y,mat):
            me=bpy.data.meshes.new(name)
            me.from_pydata([(x*.001,-y,h*.001) for x,h in poly],[],[list(range(len(poly)))])
            me.materials.append(mat)
            ob=bpy.data.objects.new(name,me)
            bpy.context.scene.collection.objects.link(ob)
            prop(ob,p)
        cameo("Mount",.0,.0,.031,.046,.0003,silk)
        die("Sunday best",[(-24,-22),(-19,-18),(-8,-14),(-9,-7),(-12,-1),(-11,8),(-10,17),
                  (-3,22),(7,21),(11,15),(11,10),(15,4),(12,3),(12,0),(13,-1),(12,-2),(12,-5),
                  (7,-6),(5,-11),(11,-14),(17,-19),(22,-26),(15,-33),(0,-37),(-13,-34)],.00081,sepia)
        die("Sunday brim",[(-22,16),(-18,17),(-13,19),(-11,27),(-7,29),(-3,29),
               (2,27),(7,29),(11,26),(12,18),(23,14),(21,12),(11,13),(1,14),(-16,15)],.00089,sepia)
        die("Hatband",[(-12,18),(-11,21),(11,20),(12,16),(1,17)],.00113,bronze)
        die("Waistcoat",[(-7,-13),(5,-10),(11,-24),(10,-31),(4,-25)],.00103,silk)
        die("Cravat",[(-2,-13),(6,-12),(8,-15),(6,-16),(8,-21),(4,-18),(3,-15)],.00119,sepia)
        for i in range(3):
            cameo("Button",.001+i*.0007,-.023-i*.004,.00071,.00073,.00108,bronze)
        for j,(r,h,t,mat) in enumerate([(.031,.046,.0017,brass),(.028,.042,.00051,bronze),
               (.034,.049,.00047,bronze)]):
            prop(rope("Oval",[(r*cos(a),-.00103,h*sin(a)) for a in
                 (tau*k/80 for k in range(81))],mat,t),p)
        for signx in (-1.,1.):
            for signz in (-1.,1.):
                x,z=signx*.028,signz*.047-.002
                cameo("Gilt rose",x,z,.0021,.0021,.0006,brass)
                for j in range(7):
                    t=tau*j/7
                    cameo("Petal",x+.0036*cos(t),z+.0036*sin(t),.0011,.0013,.00027,bronze)
        die("Small scuff",[(-19,12),(-8,8),(-23,16)],.00137,flash)
        die("Small scuff",[(-22,19),(-16,16),(-23,21)],.00139,flash)
    # Rounded corners against the hand. The hinge rattles on the desk
    # when he sets it down.
    box("Spindle",(.005,.009,.112),(.038,.0,.001),bronze,core)
    prop(rope("Bail",[(.038,.0,-.047),(.055,.0,-.047),(.061,.0,-.044),(.062,.0,-.037),
               (.062,.0,.049),(.059,.0,.055),(.051,.0,.057),(.039,.0,.057)],brass,.00277),core)
    prop(rod("Rolled handle",(.062,.0,-.039),(.062,.0,.051),.00407,bronze),core)
    for z in (.046,-.036):
        prop(L.ball("Button",.0054,(.062,.0,z),brass,2),core)
    loop=prop(pivot("Catch",(-.032,.0,-.049)),core)
    prop(rope("Hinge",[(.0069*cos(a)-.0069,.0,.0069*sin(a)) for a in
              (tau*k/24 for k in range(25))],bronze,.00111),loop)
    for f in range(1,n+1):
        center,r=portrait(f)
        key(core,f,center,[degrees(v) for v in r.to_euler()])
        sway=69.*damp(f,62,16.,21.)+31.*damp(f,97,14.,13.)-53.*damp(f,125,9.,11.)
        key(loop,f,angles=(.0,-13.+sway,.0))
    return core



def wardbook(n,brass,iron):
    blotter=layered("Calfskin",(.021,.011,.004),(.163,.083,.023),21,.019,.357,.081)
    stock=layered("Laid foolscap",(.379,.241,.141),(.761,.627,.449),13,.011,.931,.0)
    gold=layered("Rolled gold",(.213,.108,.061),(.721,.499,.19),9,.004,.173,.864)
    ink=L.mat("Midnight",(.0081,.0061,.0037),rough=.429)
    steel=L.mat("Records",(.051,.071,.129),rough=.676)
    wash=L.mat("Vermilion",(.243,.047,.014),rough=.76)
    book=pivot("Fourth ward day book",LEDGER)
    box("Boards",(.403,.321,.002),(-.019,-.011,-.008),blotter,book)
    box("Spine",(.009,.321,.005),(.0,-.011,-.0037),blotter,book)
    rng=random.Random(2286)
    for x,w in ((-.108,.21),(.087,.167)):
        for j in range(7):
            box("Signature",(w+rng.uniform(-.002,.002),.311,.00102),
                (x,rng.uniform(-.013,-.009),-.0065+j*.001),stock,book,edge=.00011)
        for j in range(11):
            box("Faint rule",(w-.017,.00034,.00009),(x,-.126+.024*j,.000127),steel,book,edge=.0)
        box("Fold",(.00043,.276,.00014),(x+.5*w-.017,-.006,.00013),wash,book,edge=.0)
    # Left side of the book, already folded back over the board.
    writing(book,["H A N D O V E R"],(.143,-.143,.000239),steel,.013,.018,.0)
    writing(book,["21   W.   Milliner","22   E.   Wire","23   G.   Carpenter","24   H.   Underwood",
          "25   P.   Fish","26   V.   Shaw","27   C.   Hood","28   C.   Carson","29   H.   Palmer",
          "30   D.   Gorse"],(.149,-.111,.000267),ink,.0161,.024,.3)
    writing(book,["WARD   IV         17     DEC.     1918"],(-.027,-.141,.000291),steel,.014,.021,.0)
    writing(book,["31    H.   Pike","Glass returned"],(-.024,-.111,.00029),ink,.0197,.024,.256)
    for i in range(4):
        x=-.051-.0041*i
        prop(rope("Tick",[(x+.001,.0-.047,.00031),(x-.0007,-.029-.001*i,.00031)],ink,.00063),book)
    writing(book,["Two more since dawn."],(-.021,.009,.00029),ink,.0189,.022,.347)
    # A change of hand. The last entry has been made in a rush.
    claim=typeon(book,"NOT INFLUENZA",(-.023,.039,.00037),.026,ink,bold=True)
    claim.data.align_x="LEFT"
    claim.data.shear=.26
    claim.rotation_euler=(.0,.0,pi-.019)
    bpy.context.view_layer.update()
    claim.scale.x=.161/max(.09,claim.dimensions.x)
    for f0,f1 in ((142,148),(172,186)):
        for f in range(f0,f1):
            pts=[phrase(i)-LEDGER for i in (f,f+1)]
            for p in pts:
                p.z=.000339
            o=prop(rope("Fresh ink",pts,ink,rng.uniform(.00096,.00131)),book)
            for at,x in ((f,.0),(f+1,1.)):
                o.data.bevel_factor_end=x
                o.data.keyframe_insert("bevel_factor_end",frame=at)
        pool=prop(L.ball("Blot",.00191,phrase(f1)-LEDGER,ink,2),book)
        key(pool,f1-1,scale=.0)
        key(pool,f1+1,scale=(1.,.96,.271))
        key(pool,f1+19,scale=(1.23,1.197,.211))
    # Nib and paper come together under the same ward clock.
    pen=pivot("Stylo",phrase(1))
    pen.rotation_euler=(.0,acos(SHAFT.z),atan2(SHAFT.y,SHAFT.x))
    for f in range(1,n+1):
        key(pen,f,phrase(f))
    rings("Nib",[(.00039,.00034,.0),(.00077,.00049,.004),(.0034,.0011,.011),
                   (.0037,.0026,.017),(.0037,.0037,.026)],gold,pen,18)
    rings("Barrel",[(.00386,.00386,.021),(.00451,.00451,.027),(.0041,.0041,.031),
          (.0041,.0041,.059),(.0051,.0051,.067),(.0051,.0051,.151),(.0049,.0049,.153),
          (.0,.0,.154)],ink,pen,21)
    for z in (.023,.059,.066,.131,.145):
        r=.0001+( .00451 if z<.066 else .00539)
        prop(L.cyl("Band",r,.0023,(.0,.0,z),gold,24),pen)
    box("Clip",(.0037,.0014,.037),(.0,-.0061,.129),gold,pen)
    # Inkstand, receipts, cord and blotter. Leave the candle its own
    # patch of desktop on the right.
    for i,(x,y,size,angle) in enumerate([(-.441,-.084,.143,17.),(-.571,.174,.104,-11.),
                                       (.563,.071,.149,23.),(-.047,-.166,.141,-9.)]):
        p=pivot("Receipts",(x,y,H),angle)
        for j in range(12):
            box("Card",(size,.156,.00123),(.0,rng.uniform(-.003,.003),.0007+.00121*j),
                 stock,p,(.0,.0,rng.uniform(-.033,.033)),.0001)
        for u in (1.,-1.):
            prop(rope("String",[(u*.0019,-.08,.0),(u*.0019,-.08,.014),(u*.0019,-.077,.016),
                  (u*.0019,.077,.016),(u*.0019,.08,.014),(u*.0019,.08,.001)],blotter,.0011),p)
        writing(p,["R  E  C  D",str(10+i)+"  DEC."],(size*.4,-.053,.01483),wash,.009,.011,.0)
    base=pivot("Inkstand",(-.353,.041,H),12.)
    box("Oak",(.149,.09,.017),(.0,.0,.008),blotter,base)
    rings("Ink",[(.037,.037,.014),(.037,.037,.05),(.024,.024,.056),
              (.019,.019,.061),(.021,.021,.066),(.021,.021,.069),(.019,.019,.071),
              (.015,.015,.069),(.014,.014,.052),(.0,.0,.051)],iron,base,12)
    lid=prop(pivot("Open cap",(-.026,.0,.064)),base)
    lid.rotation_euler.y=-1.97
    prop(L.cyl("Domed lid",.024,.006,(.024,.0,.0),brass,24),lid)
    prop(L.ball("Catch",.0049,(.024,.0,.004),brass,2),lid)
    return book



def canvas(n,iron):
    from period8_billet import taper
    oak,stain,dark=W.wood(),W.brown(),W.rivet()
    cloth=layered("Soaked drill",(.043,.037,.029),(.347,.274,.167),11,.013,.864,.0,.17)
    ropey=layered("Guy rope",(.071,.043,.024),(.393,.329,.19),11,.034,.697)
    shade=L.mat("Sky",(.246,.379,.521),emit=(.433,.536,1.),emit_strength=.431)
    rng=random.Random(3914)
    W.floor(91,oak,stain,iron)
    # Shelter top sags under the rain between the ropes.
    skin("Ridge",[[(-3.+i*.239,y,2.847-.341*abs(y-.36)+.029*sin(i*.73))
          for i in range(31)] for y in (-2.,-.91,.36,1.49,2.61)],cloth)
    for x,y in ((-.41,2.46),(1.371,2.36),(-1.88,1.39),(1.607,1.043)):
        prop(rod("Mast",(x,y,.0),(x+.013,y+.039,2.481),.032,stain))
        prop(rod("Band",(x,y,1.267),(x,y,1.346),.036,iron))
        for k in range(8):
            prop(rope("Tackle",[(x+.041*cos(t),y+.043*sin(t),1.37+.013*k-.031*cos(t)) for t in
                  (tau*j/18 for j in range(20))],ropey,.0079))
        prop(rope("Stay",[(x,y,1.391),(x-.371,y,1.634),(x-.674,y-.31,2.011)],ropey,.0097))
    box("Night sky",(11.,.043,5.),(.0,3.216,2.),shade)
    for k,(start,end,drape) in enumerate(((-4.,-1.43,.0),(-1.117,-.37,-.31),
                   (-.37,.817,.07),(.941,2.31,.17),(2.28,4.,.013))):
        def shape(f):
            rows=[]
            pressure=.017*cos(f*.131+k)+.113*damp(f,31,21.,27.)+.381*damp(f,187,13.,31.)
            for j in range(33):
                u=j/32.
                row=[]
                for i in range(49):
                    x0=start+(end-start)*i/48
                    x=x0+drape*sin(pi*u)+pressure*.19*sin(pi*u)
                    wave=.031*sin(26*x0+u*2.9)+.021*sin(41.*x0-u*9.1)+.041*sin(x0*9.1)
                    y=2.519+.239*u*u+wave*(1.19-u*.397)-pressure*sin(pi*u)
                    row.append((x,y,-.049+2.31*u))
                rows.append(row)
            return rows
        ob=skin("Canvas",shape(1),cloth)
        ob.shape_key_add(name="Slack")
        for f in (21,29,36,42,53,69,91,117,137,169,183,189,191,193,197,201,203):
            gust=ob.shape_key_add(name="Gust")
            for v,p in zip(gust.data,(p for row in shape(f) for p in row)):
                v.co=p
            for t,a in ((max(1,f-8),.0),(f,1.),(f+9,.0)):
                gust.value=a
                gust.keyframe_insert("value",frame=t)
    for side in (-1.,1.):
        skin("Fly",[[(2.793*side+.081*cos(t*19.71+z),t,z) for t in
              (i*.091-2.49 for i in range(61))] for z in (-.3,.18,1.,1.7,2.16,3.1)],cloth)
    # Beyond the slit in the fly, the silhouettes of winter hedges
    # shiver in the gusts. Let rain read only against these.
    thicket=L.mat("Thicket",(.027,.033,.047),emit=(.417,.503,.781),emit_strength=.147)
    for j,x0 in enumerate((-1.79,-1.173,-.179,.61,1.219)):
        ash=pivot("Bare bough",(x0,3.126,.0))
        dx=rng.uniform(-.26,.26)
        prop(rod("Ash",(.0,.0,-.07),(dx,.0,2.43),.041,thicket),ash)
        for k in range(21):
            sign=rng.choice((-1,1))
            z=rng.uniform(.37,2.341)
            s=z/2.43*dx
            start=V((s,.0,z))
            end=start+V((sign*rng.uniform(.09,.47),-.049,rng.uniform(.117,.67)))
            prop(rod("Limb",tuple(start),tuple(end),rng.uniform(.003,.016),thicket),ash)
            for i in range(4):
                p=start.lerp(end,.317+i*.211)
                prop(rod("Twig",p,p+V((rng.uniform(-.114,.116),.0,.113)),.004,thicket),ash)
        for f in range(1,206,4):
            delta=damp(f,37.,11.,17.)+.73*damp(f,109.,21.,11.)+1.13*damp(f,191.,13.,11.)
            ash.rotation_euler.y=.039*sin(f*.19+.317*j)+.067*delta
            ash.keyframe_insert("rotation_euler",frame=f)
    for i in range(63):
        x,y=rng.uniform(-1.721,-.731) if i%2 else rng.uniform(.6,1.127),rng.uniform(2.797,3.11)
        h=rng.uniform(.014,.141)
        rain=rod("Rain",(.0,.0,.0),(.011,.0,h),.00141,shade)
        phase=rng.random()
        for f in range(1,119,2):
            key(rain,f,(x+.081*sin(f*.13),y,2.661*((phase-f*.126)%1.)))
    dust(19,(-.17,.81,1.383),(-.713,.741,-.34),21,21,.137,171)
    for k,(x,y) in enumerate(((-1.76,2.071),(-2.391,1.783),(.767,1.819),(1.149,1.561))):
        crate=pivot("Trunk",(x,y,.0),-14+17*k)
        box("Army chest",(.601,.416,.39),(.0,.0,.196),stain,crate)
        box("Lid",(.627,.441,.071),(.0,.0,.394),oak,crate)
        for sign in (-1.,1.):
            box("Latch",(.063,.051,.081),(.171*sign,-.211,.367),dark,crate)
        if k==3:
            for j in range(4):
                box("Towels",(.407,.359,.04),(.0,.0,.447+j*.037),W.duck(),crate,
                     (.0,.0,.171*sin(j)),.021)
    taper((.429,-.076,H),n,1648,7.617,193)
    taper((-.627,-.016,H),n,437,4.13,33)


def photograph(a,c,scene,n):
    # Aim from the writing hand into the darkness on the left cot,
    # then bring up the other half of the scene by the wick.
    side=panel((.491,-.297,1.223),(.017,.519,1.137),13.61,.591,(1.,.664,.379))
    key_power(side,[(1,11.),(41,14.),(76,16.1),(88,13.61),(96,17.),(102,14.),
                    (118,13.),(183,17.),(194,7.),(201,13.)])
    panel((-.067,1.173,1.861),(.13,.167,1.046),39.,.783,(.449,.571,.91))
    panel((-.827,1.27,1.761),(-.827,1.773,.697),17.,.771,(.741,.769,1.))
    panel((-1.93,1.609,1.163),(-1.067,1.729,.731),8.7,.441,(1.,.703,.471))
    panel((-.671,-.394,1.173),(-.017,.41,.867),5.941,.97,(.843,.791,.71),False)
    panel((-.137,.021,1.41),(-.093,.031,.84),5.81,.731,(1.,.847,.591))
    scene.view_settings.exposure=-.687
    def view(f):
        face=V(a["bp"]["Head"][f-1])+V((.011,-.117,.081))
        cot=V(c["bp"]["Head"][f-1])+V((-.091,-.013,.117))
        photo=portrait(f)[0]
        tip=phrase(f)
        if f<42:
            pos=focus((.549,-1.739,1.273),(.783,-1.521,1.476),(f-1)/40.)
            aim=focus((.011,.563,.993),(-.329,.883,.951),value(
                  [(1,.0),(16,.087),(28,.239),(39,.99),(41,1.)],f))
            sharp=focus(face,cot,value([(1,.071),(19,.0),(32,.973),(41,.91)],f))
            return pos,aim,39,-.537,sharp
        if f<71:
            pos=focus((.433,-.519,.894),(.367,-.413,.973),(f-42)/29.)
            fore=V(a["bp"]["LeftHand"][f-1])+V((-.041,-.063,.003))
            aim=focus(photo,fore,value([(42,.221),(49,.413),(57,.319),(68,.391)],f))
            return pos,aim,61,.973,photo
        if f<119:
            pos=focus((-.289,-.681,1.106),(-.091,-.514,1.261),(f-71)/47.)
            aim=focus(face,photo,value([(71,.371),(81,.529),(100,.473),(111,.387),(118,.231)],f))
            sharp=focus(face,photo,value([(71,.793),(77,.961),(88,1.),(99,.167),
                       (105,.0),(112,.0),(118,.0)],f))
            return pos,aim,62.,-.931,sharp
        if f<163:
            pos=focus((.657,.271,1.071),(.367,.216,1.359),(f-119)/43.)
            aim=focus(photo,tip,value([(119,.139),(128,.217),(133,.459),(142,.764),(153,.874),(162,.871)],f))
            sharp=focus(photo,tip,value([(119,.0),(129,.071),(139,.779),(146,.993),(162,.986)],f))
            return pos,aim,37,-3.,sharp
        # The final dolly is over the writer's shoulder. Centre the words,
        # letting the hand and the tip run off the right of the frame.
        pos=focus((-.111,.271,1.199),(-.119,.247,1.122),(f-163)/42.)
        aim=focus((-.127,.119,.746),(-.131,.149,.744),(f-163)/42.)
        return pos,aim,56.,2.1,aim
    operate(scene,n,view,6.67,.437)


def direct(s,scene,actors,n):
    a,c=actors["patient"],actors["extra0"]
    dress(a,c,n)
    W.wipe()
    desk(.0,.027,H,1.49,.641)
    stool(.019,.613,.554,-13)
    p=W.cot(*BED,"31",support="wood",hang=False)
    W.cushion(p,n,.091,[(1,.67),(31,.26),(39,.74),(109,.611),(113,.211),(118,.661)])
    W.bedroll(p,n,.061,.271,(.167,.119,.091),
           [(1,.29),(22,.627),(30,.916),(37,.161),(67,.311),(102,.36),(110,.937),(116,.171),(137,.713)],bulk=.131)
    brass,iron=W.brass(),W.rivet()
    medallion(n,brass,iron)
    wardbook(n,brass,iron)
    canvas(n,iron)
    photograph(a,c,scene,n)


ROLL={"ev_discovered":(prepare,direct)}

