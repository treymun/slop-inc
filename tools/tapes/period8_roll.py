"""The half-filled roll. A council school, August 1919.
A volunteer holds the pencil on its string. His old teacher still
knows which shoulder he would flinch from.
"""
from period8_tools import *
from period8_billet import desk,stool,shirt,writing
from period8_postcard import D,TH,OFFSET,SHAFT
from period8_tumble import typeon
from period8_serge import walking
from period8_pulley import seated
from period8_bridgecoat import pea
from period8_traverse import dust,S
from period8_ward import clear,wipe,tin,brass,wood,brown,duck,rivet
import random

H=.757
B=V((-.041,.106,H+.014))
TAKE=[(1,(.016,.031,.143)),(19,(.008,.011,.159)),(32,(-.011,.029,.096)),
      (51,(-.013,.026,.107)),(67,(.004,.041,.114)),(78,(-.031,-.031,.096)),
      (84,(-.026,-.021,.053)),(91,(-.017,-.011,.007)),(94,(-.019,-.01,.0002)),
      (96,(-.02,-.009,.007)),(100,(-.021,-.009,.008)),
      (104,(-.018,-.01,.0)),(107,(-.029,-.002,.0)),(111,(-.046,.013,.0)),(113,(-.051,.017,.0)),
      (115,(-.049,.016,.007)),(117,(-.049,-.003,.003)),
      (118,(-.051,-.011,.0)),(121,(-.043,-.003,.0)),(124,(-.031,.003,.0)),
      (129,(-.016,.017,.0)),(132,(-.014,.019,.013)),(137,(-.054,.039,.026)),
      (146,(-.127,.056,.049)),(153,(-.214,.061,.036)),(164,(-.209,.047,.016))]

def lead(f):
    p=V(value(TAKE,f))
    return B+p+V((.00073*sin(f*.97),.00063*sin(f*2.41),.00067))

def prepare(s):
    clear(s,319,.163)
    for name in ("ev_caps","ev_coat","pose_add"):
        s.pop(name,None)
    s.update(char="soldier",glb="soldier_lib0.glb",set="aidpost",inplace=1.,
             pos=[-.19,.276,.071],yaw=.0,clips=[dict(clip="Chair_Sit_Idle_M",
                   **{"from":4,"to":163},speed=.229)])
    actor(s,9,"weak",[(1,.119),(21,.16),(31,.17),(46,.397),(61,.483),
            (73,.313),(91,.414),(98,.673),(113,.373),(129,.331),(151,.136),(164,.191)],
          [(1,-.279,-.314),(23,-.416,-.14),(32,.379,.073),(46,.853,.659),
           (63,.89,.731),(68,.367,-.083),(81,.391,-.741),(112,-.214,-.537),
           (129,-.73,-.417),(141,-.613,-.337),(153,.679,.331),(161,.716,.337)],
          [11,28,51,66,74,97,117,133,146,157],hat=False,cut="short01",tight_collar=False,
          gripR=[(1,2./3.),(165,2./3.)],gripL=[(1,.611),(26,.523),(46,.291),(59,.171),
                   (73,.231),(96,.13),(115,.153),(137,.193),(151,.347),(165,.114)])
    bend(s,pose("Head","x",(1,14),(21,7),(44,-11),(63,-9),(69,-2),(76,19),
                 (84,26),(94,23),(101,29),(119,24),(131,17),(147,9),(158,-8),(164,-14)),
           pose("Head","y",(1,-11),(27,-17),(43,36),(59,39),(69,27),(81,11),
                (112,-7),(127,-13),(135,-21),(144,-14),(157,19),(164,24)),
           pose("neck","y",(1,0),(28,3),(42,7),(53,11),(64,10),(73,3),(81,0)),
           pose("neck","x",(1,0),(28,1),(41,-3),(55,-4),(67,-3),(81,0)),
           pose("Head","z",(1,-4),(28,-11),(54,11),(78,7),(142,11),(153,-3)),
           pose("Spine","x",(1,3),(14,6),(43,-3),(57,-9),(76,7),(97,11),
                  (116,16),(143,6),(153,-11),(164,-3)),
           pose("Spine01","z",(1,11),(19,6),(37,1),(49,-6),(63,-9),(79,6),
                  (98,3),(137,-4),(148,-11),(163,-7)),
           pose("Spine02","x",(1,1),(33,7),(49,-4),(74,3),(86,11),
                   (101,7),(112,16),(129,17),(148,6),(162,-6)))
    s["reach"]=[dict(bone="RightForeArm",pole=(-1.321,.397,.401),pole_angle=-48.,
                keys=[[f,list(lead(f)-OFFSET+SHAFT*.0167),1.] for f in range(1,166)]),
          dict(bone="LeftForeArm",pole=(1.31,.463,.541),pole_angle=-136.,keys=[
                 [1,[.203,.287,.839],1.],[26,[.207,.286,.823],1.],[46,[.201,.261,.817],1.],
                 [63,[.211,.287,.823],1.],[69,[.19,.266,.861],1.],[76,[.181,.246,.883],1.],
                 [82,[.137,.219,.883],1.],[92,[.121,.217,.879],1.],
                 [113,[.126,.211,.879],1.],[129,[.127,.212,.878],1.],
                 [137,[.13,.211,.881],1.],[154,[.237,.239,.876],1.],[165,[.211,.273,.831],1.]])]
    t=dict(char="gown",glb="soldier_lib0.glb",pos=[.617,.561,.017],yaw=-61.,
        inplace=1.,clips=[dict(clip="Mirror_Viewing",**{"from":1,"to":146},speed=.117)])
    actor(t,4,"weak",[(1,.114),(27,.181),(51,.319),(73,.19),(87,.131),(152,.061)],
         [(1,.216,-.517),(22,-.611,-.761),(33,-.163,-.779),(51,.11,-.83),
          (59,-.047,-.391),(73,.093,-.637),(92,.317,-.741),(121,.431,-.747),
          (142,.837,.039),(159,.391,.139)],[8,36,65,76,113,132,148],
          hat=True,hair=False,tight_collar=False,gripR=[(1,.311),(31,.154),(54,.129),
          (71,.119),(89,.241),(107,.277),(133,.231),(151,.11),(165,.216)],
         gripL=[(1,.477),(49,.277),(96,.257),(129,.169),(147,.097),(159,.147)])
    bend(t,pose("Head","x",(1,7),(18,11),(29,6),(44,17),(57,19),(66,23),(72,13),
             (78,27),(113,29),(131,14),(146,1),(163,6)),
           pose("Head","y",(1,-13),(19,-3),(35,-13),(56,-17),(71,-11),(87,11),
             (123,6),(144,18),(155,22),(164,13)),
           pose("Head","z",(1,-7),(33,-16),(59,-11),(99,-7),(133,3),(157,-11)),
           pose("Spine","x",(1,1),(17,11),(36,7),(47,9),(69,11),(89,1),(153,-3)))
    t["reach"]=[dict(bone="RightForeArm",pole=(.507,1.414,.871),pole_angle=-48.,keys=[
            [1,[.561,.857,.957],1.],[17,[.514,.887,.988],1.],
            [27,[.383,.737,1.131],1.],[37,[.288,.619,1.189],1.],
            [44,[.291,.622,1.121],1.],[61,[.291,.631,1.109],1.],
            [69,[.284,.626,1.124],1.],[78,[.341,.684,1.243],1.],
            [88,[.467,.741,1.163],1.],[101,[.517,.791,1.061],1.],
            [123,[.517,.771,1.043],1.],[136,[.511,.814,1.047],1.],
            [148,[.694,1.013,1.247],1.],[163,[.604,.981,1.299],1.]]),
        dict(bone="LeftForeArm",pole=(.671,-1.311,.93),pole_angle=-136.,keys=[
            [1,[.469,.284,.977],1.],[33,[.467,.271,.991],1.],
            [67,[.413,.247,.997],1.],[116,[.479,.252,.984],1.],
            [151,[.441,.146,.957],1.],[165,[.467,.173,.964],1.]])]
    s["extras"]=[t]
    for j,(x,y,ident) in enumerate(((1.046,1.424,3),(1.444,2.113,15),(.673,2.461,6))):
        q=dict(char="soldier",glb="soldier_lib0.glb",pos=[x,y,.014],yaw=-17-11*j,
           inplace=1.,clips=[dict(clip="Mirror_Viewing",**{"from":j*12,"to":148},speed=.074)])
        actor(q,ident,"dread",[(1,.197),(52,.29),(127,.31),(154,.247)],
              [(1,-.367,-.457),(21,.41,-.477),(72,-.671,-.447),
               (125,.611,-.541),(154,-.747,-.437)],[11+j*9,71+j*7,123+j*14],
              hat=j==0,cut="short04",tight_collar=False,lod="support")
        bend(q,pose("Head","x",(1,9*j),(37,9),(91,17),(133,7),(164,11)),
             pose("Head","y",(1,-19*j+9),(37,-17),(71,9*j),(123,-29+j*6),(147,7),(164,-21)),
             pose("Spine","x",(1,3),(36,7),(101,1),(144,3),(162,11)))
        for k,side in enumerate(("Left","Right")):
            sign=1.-2.*k
            q.setdefault("reach",[]).append(dict(bone=side+"ForeArm",pole=(x+sign*1.1,y,.361),
              pole_angle=-136. if k==0 else -48.,keys=[
                [f,[x+sign*.217+shift,y-.163+.013*j,z],1.] for f,shift,z in
                 [(1,-.177,.866),(26,-.131,.881),(77,-.137,.859),
                  (136,-.13,.861),(161,-.167,.897)]]))
        q["path"]=[[1,[.0,.0,.0]],[137+j*6,[.0,.0,.0]],
                   [152+j*3,[-.027,-.071,.009]],[165,[-.041,-.111,.0]]]
        s["extras"].append(q)
    directions(s,"The half-filled roll. In the schoolroom a volunteer holds the pencil on its string. An old teacher's hand on his shoulder and he signs with his mark.",
       [(1,"dry wall clock, people waiting"),(27,"a step, wool on string"),(47,"a hand settles on serge"),
        (67,"a breath"),(77,"the hand comes off"),(84,"pencil string moves"),(94,"a false start"),
        (98,"exhale"),(104,"pencil to 113"),(118,"other stroke to 129"),
        (134,"chair shifts"),(146,"a little loose string"),(151,"another chair"),
        (155,"queue advances")],cuts=[39,81,138],dye="amber",wear=.83,edge_flare=.791)


def schoolmistress(t,n):
    # The teacher leans well across the desk. A flexible cotton blouse,
    # brooch and narrow turned band give her room to lift her arm
    # without the coat lapels opening up at the shoulder.
    from period8_serge import sew
    t["tippet"]=True
    old=set(bpy.context.scene.objects)
    walking(t,n,7,(.141,.073,.061),"boater",False,.113)
    for ob in set(bpy.context.scene.objects)-old:
        name=ob.name.partition(".")[0]
        if name in ("Jacket","Belt","Piping","Notch","Lapel","Welt","Stand","Lace",
                    "French seam","Horn","Rolled cuff","Gathered sleeve"):
            ob.hide_render=True
        elif name=="Brim":
            ob.location.y+=.033
            ob.rotation_euler.x=-.209
    old=set(bpy.context.scene.objects)
    cloth,face=shirt(t,(.197,.104,.076),False)
    ivory=layered("Old lawn",(.371,.31,.207),(.843,.691,.517),11,.011,.811,.0,.21)
    # Narrow turnbacks and a small slip of lawn inside the reach.
    # It remains visible as the wrist flexes against the shoulder.
    for cuff in t["arm"].children_recursive:
        if cuff.name.startswith("Cuff around wrist"):
            for lip in cuff.children:
                if not lip.name.startswith("Turnback"):
                    continue
                for v in lip.data.vertices:
                    us=max(.0,min(1.,(v.co.z+.043)/.044))
                    width=1.047-.187*us
                    v.co.x*=width
                    v.co.y*=width
            rings("Lawn slip",[(.039,.04,-.024),(.041,.041,.001),
                  (.037,.037,.007),(.021,.021,.008),(.017,.017,-.017)],ivory,cuff,36)
    bronze=brass()
    jet=rivet()
    facing=layered("Silk facing",(.047,.017,.014),(.131,.079,.039),16,.011,.617,.0,.131)
    for ob in set(bpy.context.scene.objects)-old:
        name=ob.name.partition(".")[0]
        if name in ("Neckband","Turnback"):
            ob.data.materials[0]=ivory
        if name=="Waist":
            ob.hide_render=True
        if name=="Trouser band":
            ob.data.materials[0]=facing
    w=[("Hips",.941),("Spine02",1.047),("Spine01",1.184),("Spine",1.307),("neck",1.398)]
    # A turned cotton collar gathers down to a cameo. Both wings start
    # on the same seam and follow the turn of the wearer's chest.
    for sign in (-1.,1.):
        wing=[]
        for z,rx,ry,k0,k1 in [(1.316,.201,.144,.249,.257),
                (1.339,.211,.143,.161,.391),(1.367,.189,.133,.077,.681),
                (1.389,.162,.127,.019,.912),(1.404,.119,.111,.0,1.261),
                (1.419,.097,.094,.0,1.61)]:
            wing.append([(-.004+sign*rx*sin(a),-.017-ry*cos(a),z+.009*sin(a))
                   for a in (k0+(k1-k0)*m/17. for m in range(18))])
        sew(t,"Hems",wing,ivory,False,w,.0047)
        bow=[]
        for k in range(7):
            u=k/6.
            bow.append([(-.004+sign*.054*u,-.173+.021*u-.011*cos(a),
                    1.359+.021*u+(.011+.017*u)*sin(a)) for a in (tau*i/18 for i in range(18))])
        sew(t,"Bow",bow,facing,True,w,.002)
    for x,r,mat in ((.0,.018,bronze),(-.005,.014,jet),(-.01,.006,ivory)):
        rows=[[(-.004+rad*cos(a),-.187+x-.003*i+.006*sin(a),1.359+rad*sin(a))
               for a in (tau*k/42. for k in range(42))]
              for i,rad in enumerate((r,r,.789*r,.0))]
        sew(t,"Enamel",rows,mat,True,w,.001)


def dress(a,t,actors,n):
    palm(a,"Right",[(1,1.,D,TH),(165,1.,D,TH)])
    palm(a,"Left",[(1,1.,(.219,-.961,.036),(-.417,-.057,.931)),
              (37,1.,(.01,-.951,.217),(-.713,-.146,.691)),
              (61,1.,(-.216,-.911,.113),(-.719,.16,.573)),
              (79,1.,(-.417,-.826,-.26),(-.741,.199,.191)),
              (138,1.,(-.447,-.867,-.257),(-.819,.121,.161)),
              (151,1.,(-.063,-.776,-.227),(-.864,.199,.31)),
              (165,1.,(.119,-.941,.041),(-.299,-.037,.949))])
    palm(t,"Right",[(1,1.,(-.219,-.271,-.937),(.253,-.89,.197)),
              (23,1.,(-.47,-.37,-.771),(.497,-.76,.168)),
              (37,1.,(-.667,-.61,-.17),(.691,-.716,.016)),
              (69,1.,(-.661,-.69,-.199),(.667,-.731,.021)),
              (83,1.,(-.37,-.394,-.711),(.661,-.734,.127)),
              (133,1.,(.169,-.131,-.771),(.414,-.691,.214)),
              (142,1.,(.419,.117,-.531),(-.141,-.771,.711)),
              (151,1.,(.339,.836,.461),(-.94,.179,.116)),
              (164,1.,(.037,.797,.061),(-.813,-.141,.711))])
    shirt(a,(.131,.139,.167),False)
    from period8_counterfoil import shoulder
    shoulder(a,True)
    for ob in a["root"].children:
        if ob.name.startswith("Neckband"):
            for v in ob.data.vertices:
                h=max(.0,min(1.,(v.co.z-1.366)/.057))
                v.co.z+=h*.0147
    seated(a,n)
    schoolmistress(t,n)
    for i in range(3):
        q=actors[f"extra{i+1}"]
        if i==2:
            shirt(q,(.341,.311,.217),True)
        else:
            pea(q,((.147,.13,.093),(.049,.071,.117))[i],i==0,i==0)


SHAFT_LEN=.151
PIN=V((-.391,-.081,H+.041))


def sign(n,brass0,oak,ink):
    paper=layered("Blotter",(.376,.241,.111),(.813,.714,.496),16,.009,.931)
    linen=layered("Foolscap",(.491,.391,.179),(.879,.784,.591),19,.011,.81)
    graphite=layered("Graphite",(.011,.008,.006),(.091,.076,.063),29,.006,.47,.191)
    red=L.mat("Surveyor's red",(.391,.017,.006),rough=.44)
    blue=L.mat("School blue",(.027,.099,.141),rough=.81)
    rubber=L.mat("Old india rubber",(.177,.07,.031),rough=.681)
    page=pivot("Names",B)
    box("Board",(.293,.282,.006),(.0,.0,-.011),oak,page)
    for i in range(8):
        box("Collecting sheet",(.283,.271,.001),(.0006*i-.003,.00067*sin(i),-.00747+i*.001),
            linen if i==7 else paper,page,edge=.00016)
    box("Clip",(.106,.019,.004),(.0,-.132,.002),brass0,page)
    for x in (.039,-.039):
        prop(L.cyl("Rivet",.0031,.002,(x,-.131,.0041),ink,17),page)
    writing(page,["VOLUNTEERS"],(.091,-.097,.00027),ink,.024,.029,.0)
    writing(page,["AUGUST     1919"],(-.063,-.097,.00027),ink,.0097,.0,.0)
    for i in range(5):
        box("Line",(.251,.00053,.0001),(.0,-.074+.047*i,.00018),blue,page,edge=.0)
    for x in (.091,.016,-.087):
        box("Rule",(.00049,.19,.0001),(x,.021,.00019),blue,page,edge=.0)
    for x,text0 in ((.117,"NO."),(.083,"NAME"),(-.011,"MARK"),(-.093,"TIME")):
        writing(page,[text0],(x,-.064,.000271),ink,.0093,.013,.0)
    for i in range(3):
        writing(page,[str(36+i)],(.123,-.043+.046*i,.00038),blue,.017,.0,.19)
    writing(page,["Hardy","Willis"],(.083,-.039,.0003),graphite,.019,.046,.31)
    writing(page,["A. Hardy"],(-.004,-.039,.00031),graphite,.0197,.029,.331)
    writing(page,["11.04"],(-.093,-.041,.00037),ink,.0111,.0,.19)
    for start,stop in ((104,113),(118,129)):
        for f in range(start,stop):
            ps=[lead(j)-B for j in (f,f+1)]
            for p in ps:
                p.z=.000331
            ln=prop(rope("Pencil",ps,graphite,.00121+.000191*sin(f*.914)),page)
            ln.scale.z=.26
            ln.location.z=.00021
            for j,t in ((f,.0),(f+1,1.)):
                ln.data.bevel_factor_end=t
                ln.data.keyframe_insert("bevel_factor_end",frame=j)
    speck=prop(L.ball("Hesitation",.00091,lead(94)-B,graphite,2),page)
    key(speck,93,scale=.0)
    key(speck,94,scale=(.87,1.11,.31))
    for x,y in ((.106,.094),(-.093,.076)):
        prop(L.ball("Mark",.00053,(x,y,.000411),graphite,1),page)
    pen=pivot("Tethered pencil",lead(1))
    pen.rotation_euler=SHAFT.to_track_quat("Z","Y").to_euler()
    rings("Black lead",[(.0006,.0006,.0),(.00121,.00121,.0041)],graphite,pen,12)
    rings("Shaved yellow pine",[(.0012,.0012,.004),(.0049,.0049,.017)],paper,pen,12)
    rings("Cedar",[(.00493,.00493,.016),(.00491,.00491,.147)],red,pen,6)
    prop(L.cyl("Ferrule",.0051,.0117,(.0,.0,.143),brass0,21),pen)
    prop(L.cyl("Eraser",.0046,.007,(.0,.0,.151),rubber,17),pen)
    fix=.136
    for i in range(3):
        prop(L.cyl("Binding",.0057,.0017,(.0,.0,fix-.00174*i),linen,19),pen)
    yarn=prop(rope("String",[PIN]*57,linen,.00111))
    rod("Bolt",PIN-V((.0,.0,.043)),PIN,.0047,brass0)
    prop(L.ball("Pin",.007,PIN,brass0,3))
    # A measured length, even when part of the string goes slack on
    # the desk. Ease the surplus around the left of the inkwell.
    for f in range(1,n+1):
        tip=lead(f)
        key(pen,f,tip)
        end=tip+SHAFT*fix
        wave=.73*damp(f,47,21.,29.)+.49*damp(f,112,31.,47.)+.27*sin(f*.14)
        def arc(t,bend):
            p=PIN.lerp(end,t)
            p.x-=bend*(.519+wave*.23)*sin(pi*t)
            p.y+=bend*wave*.091*sin(t*tau)
            fall=p.z-bend*4.*t*(1.-t)
            p.z=max(H+.0017,fall)
            if p.z<H+.0079:
                p.x-=.11*bend*sin(t*3*pi)
            return p
        lo,hi=.0,.46
        for i in range(9):
            q=.5*(lo+hi)
            prev=PIN
            length=.0
            for j in range(1,27):
                u=arc(j/26.,q)
                length+=(prev-u).length
                prev=u
            if length<.539:
                lo=q
            else:
                hi=q
        for i,p in enumerate(yarn.data.splines[0].points):
            p.co=(*arc(i/56.,q),1.)
            p.keyframe_insert("co",frame=f)



def schoolroom(n,oak,walnut,brass0,ink):
    import period8_ward as W
    stone=layered("Slate",(.009,.014,.011),(.074,.111,.093),8,.013,.819)
    plaster=layered("Distemper",(.147,.139,.073),(.637,.463,.227),6.,.021,.871)
    enamel=layered("Enamel",(.26,.27,.249),(.761,.741,.669),19,.009,.391)
    chalk=L.mat("Chalk",(.793,.771,.641),rough=.977)
    cloud=L.mat("Outside",(.743,.767,.819),emit=(.943,.91,.791),emit_strength=2.3)
    iron=rivet()
    W.floor(91,oak,walnut,iron)
    # Mismatched woodwork. High windows opposite the old wainscot,
    # with scorch marks and pin holes where the benches used to stand.
    box("Ceiling",(6.,7.1,.13),(.0,.0,3.276),plaster)
    box("Wall",(.11,7.1,3.381),(2.471,.0,1.621),plaster)
    for x in (-2.343,2.367):
        box("Dado",(.163,6.473,.957),(x,.0,.493),oak)
        box("Rail",(.191,6.47,.043),(x,.0,.984),walnut)
    for y in (-3.1,3.19):
        box("Wall",(5.819,.11,3.617),(.0,y,1.611),plaster)
        for j in range(24):
            x=.197*(j-11.5)
            box("Board",(.194,.091,.984),(x,y*.971,.5),oak)
            box("Inset",(.141,.107,.777),(x,y*.971,.47),walnut)
        box("Rail",(4.811,.149,.07),(.0,y*.966,.954),walnut)
        box("Rail",(4.811,.147,.091),(.0,y*.963,.071),walnut)
    for i in range(4):
        y=(i-1.5)*1.591
        box("Cross beam",(4.93,.174,.143),(.0,y,3.151),oak)
        box("Post",(.123,.263,3.227),(-2.314,y,1.617),oak)
        if i<3:
            box("Sill",(.197,1.447,.059),(-2.341,y+.797,1.103),oak)
            box("Reveal",(.189,1.447,.231),(-2.341,y+.797,2.971),oak)
            box("Sky",(.016,2.001,2.221),(-2.761,y+.797,1.959),cloud)
            for k in range(5):
                box("Mullion",(.076,.039,1.847),(-2.323,y+.151+.317*k,1.987),walnut)
            for k in range(4):
                box("Sash",(.091,1.461,.039),(-2.316,y+.79,1.103+k*.433),walnut)
        lamp=pivot("Lamp",(.0,y,2.814))
        prop(rod("Cotton lead",(.0,.0,.0),(.0,.0,.437),.0061,ink),lamp)
        prop(L.cyl("Socket",.036,.074,(.0,.0,-.031),brass0,21),lamp)
        rings("Shade",[(.137,.137,-.134),(.147,.147,-.119),(.081,.081,-.074),
               (.059,.059,-.029),(.026,.026,-.031)],enamel,lamp)
        prop(L.ball("Bulb",.057,(.0,.0,-.127),chalk,2),lamp)
    # Individual pegs at the coat rail, the classroom alphabet and
    # the brass pointer used to follow unfamiliar letters.
    for y in (-1.618,.0,1.618):
        p=pivot("Hatstand",(2.341,y,1.479),-90.)
        box("Strip",(1.617,.061,.143),(.0,.0,.0),walnut,p)
        for i in range(7):
            u=(i-3)*.218
            prop(rod("Peg",(u,-.031,.0),(u,-.123,.049),.013,oak),p)
            prop(L.ball("Button",.019,(u,-.123,.049),oak,2),p)
            if i in (1,4):
                prop(L.ball("Hat",.113,(u,-.111,-.041),walnut if i==1 else ink,3,(1.,.74,1.)),p)
                prop(L.cyl("Brim",.157,.011,(u,-.079,-.049),ink,36,rot=(79.,.0,.0)),p)
        box("Alphabet",(1.207,.021,.417),(.0,.0,.641),duck(),p)
        for i,row in enumerate(("A B C D E F G H I","J K L M N O P Q R","S T U V W X Y Z")):
            typeon(p,row,(.0,-.016,.781-.139*i),.117,ink)
    board=pivot("School notice",(-.657,3.011,1.936))
    box("Slate",(2.476,.071,1.419),(.0,.0,.0),stone,board)
    for sign0 in (-1.,1.):
        box("Frame",(2.561,.111,.047),(.0,.0,.711*sign0),oak,board)
        box("Frame",(.047,.111,1.434),(1.249*sign0,.0,.0),oak,board)
    box("Sill",(2.46,.167,.041),(.0,-.071,-.709),walnut,board)
    prop(rod("Chalk",(-.193,-.11,-.679),(-.107,-.11,-.679),.011,chalk),board)
    box("Duster",(.261,.066,.091),(-.73,-.089,-.651),walnut,board)
    typeon(board,"VOLUNTEERS",(.0,-.039,.389),.249,chalk,True)
    sub=typeon(board,"Please sign below.",(.0,-.039,.117),.141,chalk)
    sub.data.shear=.239
    prop(rope("Rule",[(-.914+.041*i,-.041,.251+.006*sin(i*.47))
                 for i in range(46)],chalk,.0061),board)
    for i in range(36):
        j=i%5
        x=-.951+(i//5)%4*.536
        h=-.227-(i//20)*.256
        line=[(x-.039,h),(x+.374,h+.174)] if j==4 else [
            (x+.101*j,h+.203+.013*cos(i)),(x+.097*j-.016,h-.006*sin(i))]
        prop(rope("Tally",[(u,-.041,v) for u,v in line],chalk,.0093),board)
    clock=pivot("School clock",(1.237,2.961,2.587))
    prop(L.cyl("Mahogany",.391,.131,(.0,.0,.0),walnut,64,rot=(90,0,0)),clock)
    prop(L.cyl("Bezel",.334,.069,(.0,-.049,.0),brass0,64,rot=(90,0,0)),clock)
    prop(L.cyl("Face",.317,.071,(.0,-.051,.0),chalk,64,rot=(90,0,0)),clock)
    for j in range(60):
        t=tau*j/60
        prop(rod("Minute",(.309*sin(t),-.089,.309*cos(t)),(.291*sin(t),-.089,.291*cos(t)),.0019,ink),clock)
        if j%5==0:
            typeon(clock,str(j//5 or 12),(.249*sin(t),-.091,.249*cos(t)),.078,ink,True)
    for r,t,w in ((.187,11.09,.016),(.247,1.,.009)):
        a=t*tau/12.
        prop(rod("Hand",(-.011*sin(a),-.094,-.011*cos(a)),(r*sin(a),-.094,r*cos(a)),w,ink),clock)
    hand=prop(pivot("Second",(.0,-.114,.0)),clock)
    prop(rod("Needle",(.0,.0,-.047),(.0,.0,.283),.0031,ink),hand)
    prop(L.ball("Hub",.017,(.0,.0,.0),brass0,2),hand)
    for f in range(1,n+1):
        key(hand,f,angles=(.0,144.+6.*((f+12)//30),.0))
    for i,(x,y,w) in enumerate(((-1.469,1.993,1.19),(-1.637,.636,1.01),(-1.476,-.497,1.264),
                  (1.41,-.71,.973),(1.351,-1.957,1.237))):
        desk(x,y,.717,w,.531,11. if i%2 else -7.)
        stool(x-.113,y+.507,.497,11.)
        for j in range(4):
            box("Exercise book",(.161,.216,.014),(x-.231+.009*j,y,.724+.014*j),walnut if j%2 else oak,
                    rot=(.0,.0,21.-9*j))
    # Two unclaimed chairs shifting in the queue, one supporting
    # a box of names. The nearer one scrapes the floor.
    for i,(x,y) in enumerate(((1.487,.351),(.839,-.413))):
        root=pivot("School chair",(x,y,.0),-71.+i*37)
        box("Seat",(.43,.367,.041),(.0,.0,.487),oak,root,edge=.013)
        box("Back",(.467,.043,.147),(.0,.164,.896),oak,root,edge=.013)
        for side in (-1.,1.):
            box("Stile",(.043,.037,.991),(.19*side,.167,.499),walnut,root)
            box("Leg",(.041,.043,.47),(.19*side,-.149,.237),walnut,root)
        if i:
            box("Box",(.367,.281,.269),(.0,.0,.641),walnut,root)
            for j in range(3):
                box("Packet",(.217,.227,.049),(.0,.0,.799+.053*j),duck(),root)
        else:
            for f,offset in ((1,.0),(149,.0),(152,.046),(157,.057),(163,.051)):
                key(root,f,(x+offset,y-offset,.0),(.0,.0,-71.-137.*offset))
    for j in range(17):
        x=-.411+.047*j
        if x>-.214 and x<.113:
            continue
        pts=[(x+.017*sin(t),.173+.027*t,H+.00007) for t in (.0,.264,.711,1.11)]
        rope("Gouge",pts,walnut,.00063)
    for i in range(2):
        x=.344+i*.091
        rings("Inkwell",[(.037,.037,H),(.036,.036,H+.027),(.026,.026,H+.056),
                (.019,.019,H+.069),(.013,.013,H+.071)],ink,pivot("Well",(x,-.163,.0)),31)
    S.mist((-2.31,2.19,-2.73,2.91,.067,3.013),.017,(.911,.797,.581))
    for f in (-47,21,71,116):
        dust(f,(-.419,1.371,1.319),(.747,.131,-.217),9,931+f,.314,84,24)



def lens(a,t,n,scene):
    letters=V((-.661,2.97,2.146))
    panel((-2.147,-1.263,2.919),(.416,.711,.951),249.,1.679,(1.,.841,.617))
    panel((-1.947,2.071,2.26),(.061,.0,1.113),119.,1.87,(.741,.911,1.))
    panel((1.681,-.493,2.419),(.039,.593,1.194),43.,1.176,(.911,.87,.743),False)
    panel((.491,2.087,2.61),(.613,.674,1.163),62.,.639,(1.,.813,.571))
    panel((-.541,.741,2.319),letters,113.,1.347,(.847,.887,1.))
    key_power(panel((.047,-.343,1.494),(-.069,.161,.871),7.17,.71,(1.,.917,.849)),
            [(1,3.),(55,2.71),(87,4.7),(129,5.1),(141,2.7)])
    panel((.637,-.317,1.536),(.537,.617,1.497),14.,.431,(1.,.841,.731),False)
    scene.view_settings.exposure=-.73
    def view(f):
        student=V(a["bp"]["Head"][f-1])+V((.041,-.103,.073))
        teacher=V(t["bp"]["Head"][f-1])+V((-.117,-.051,.061))
        arm=V(t["bp"]["RightHand"][f-1])+V((-.071,-.057,-.037))
        if f<39:
            eye=focus((-.941,-.791,1.783),(-.471,-1.391,1.514),f/38.)
            aim=focus(letters,(.231,.617,1.091),value([(1,.0),(9,.071),(23,.779),(38,1.)],f))
            sharp=focus(letters,student,value([(1,.0),(13,.041),(27,.931),(36,1.)],f))
            return eye,aim,42.,.847,sharp
        if f<81:
            eye=value([(39,(.347,-.383,1.263)),(54,(.339,-.296,1.311)),
                 (65,(.249,-.244,1.353)),(80,(.167,-.236,1.357))],f)
            aim=focus(student,arm,value([(39,.417),(47,.381),(61,.216),(73,.139),(80,.041)],f))
            at=focus(student,arm,value([(39,.847),(45,.947),(58,.046),(81,.0)],f))
            return eye,aim,58.,-2.31,at
        if f<138:
            eye=focus((-.067,.223,1.217),(-.104,.191,1.117),(f-81)/57.)
            pt=lead(f)
            mid=focus(B,pt,value([(81,.317),(89,.56),(123,.691),(137,.431)],f))
            return eye,mid,53.,-3.174,pt
        eye=focus((-.349,-1.547,1.31),(.314,-1.146,1.307),(f-138)/28.)
        aim=focus(student,(.617,.913,1.331),value([(138,.171),(148,.417),(165,.916)],f))
        return eye,aim,41.,1.61,focus(student,teacher,.73)
    operate(scene,n,view,6.91,.317)


def direct(s,scene,actors,n):
    a,t=actors["patient"],actors["extra0"]
    wipe()
    dress(a,t,actors,n)
    desk(.0,.0,H,1.017,.637)
    stool(.011,.616,.561,-7.)
    oak,walnut,brass0=wood(),brown(),brass()
    ink=L.mat("Ink",(.007,.009,.014),rough=.69)
    schoolroom(n,oak,walnut,brass0,ink)
    sign(n,brass0,walnut,ink)
    lens(a,t,n,scene)


ROLL={"ev_cure_half":(prepare,direct)}

