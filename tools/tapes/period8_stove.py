"""Cold stove, September. An empty mug gives him away."""
from period8_tools import *
from period8_billet import underground,boxroom,shirt,stool
import random


def prepare(s):
    underground(s,841,.073)
    s.update(pos=[.65,.85,.102],yaw=-20.,shiver=.0017)
    s["fx"].clear()
    actor(s,4,"weak",[(1,.594),(14,.237),(24,.693),(37,.471),(54,.174),
          (66,.267),(74,.449),(83,.764),(91,.511),(97,.627),(107,.243),
          (121,.373),(133,.674),(139,.784),(148,.523)],
         [(1,-.471,-.471),(17,.039,-.681),(28,.357,-.437),(43,.619,-.417),
          (52,-.119,-.231),(73,-.437,.196),(84,-.317,-.541),
          (91,.074,-.329),(116,-.541,.367),(122,-.641,.631),(138,.047,-.311),(147,.109,-.531)],
         [8,22,38,43,64,77,83,95,107,122,126,135,144],
         hat=False,cut="short01",tight_collar=False,
         gripL=[(1,.611),(21,.754),(36,.717),(54,.79),(81,.651),(91,.619),(108,.811),(125,.753),(149,.73)],
         gripR=[(1,.667),(17,.717),(33,.789),(42,.691),(57,.771),(69,.819),
          (79,.661),(86,.741),(97,.81),(109,.716),(123,.683),(131,.769),(146,.797)],
         lids=[(1,.31),(24,.521),(54,.727),(76,.593),(85,.297),(106,.527),
             (119,.071),(136,.111),(146,.387)])
    bend(s,pose("LeftLeg","x",(1,0),(18,0),(21,0),(26,-12),(30,-8),(41,0),
              (71,0),(76,-1),(81,1),(94,0),(131,0)),
         pose("LeftFoot","x",(1,0),(12,-2),(21,-4),(26,11),(33,4),(49,-1),
            (77,-6),(81,.0),(91,-1),(118,1),(141,1)),
         pose("Head","x",(1,-11),(9,-16),(17,-33),(34,-23),(49,-39),
            (63,-29),(87,-17),(103,-23),(115,-13),(123,-7),(131,-23),(145,-21)),
         pose("Head","y",(1,-17),(19,-33),(29,-19),(44,-7),(52,21),(64,27),
           (79,-4),(91,-31),(118,-9),(136,17),(146,21)),
         pose("Spine","x",(1,7),(31,3),(61,1),(78,-4),(89,3),(104,7),(122,-6),(131,3),(150,7)))
    s["reach"]=[dict(bone="RightForeArm",pole=(-.783,.683,.213),pole_angle=-48,keys=[
          [1,[.518,.721,.456],.997],[22,[.543,.669,.491],1.],
          [31,[.559,.646,.467],1.],[43,[.556,.663,.486],1.],
          [61,[.581,.657,.513],1.],[78,[.574,.693,.466],1.],
          [84,[.519,.674,.459],1.],[93,[.557,.688,.483],1.],
          [103,[.544,.681,.494],1.],[114,[.601,.763,.52],1.],
          [123,[.617,.787,.553],1.],[131,[.571,.749,.517],1.],
          [137,[.597,.784,.504],1.],[149,[.574,.77,.487],1.]]),
       dict(bone="LeftForeArm",pole=(1.783,.541,.227),pole_angle=-136,keys=[
          [1,[.831,.709,.368],1.],[23,[.813,.684,.39],1.],
          [41,[.838,.677,.396],1.],[57,[.817,.656,.383],1.],
          [72,[.791,.683,.357],1.],[81,[.841,.671,.391],1.],
          [93,[.838,.696,.367],1.],[113,[.791,.733,.406],1.],
          [127,[.774,.744,.41],1.],[137,[.787,.733,.386],1.],
          [148,[.801,.732,.37],1.]])]
    directions(s,"The stove has gone out. A boot jars an empty tea mug, which rolls until it fetches up against a crate. Two shaking hands pull a blanket around him.",
      [(2,"a man shivers in the dark"),(14,"wind in a stove pipe"),(26,"boot against empty tea mug"),
       (38,"enamel rim rolls on boards"),(51,"mug hits wooden crate"),(61,"last click"),
       (80,"a deeper shiver, boot knocking wood"),(92,"iron grate rattles"),
       (114,"wool drawn tight"),(133,"shudder"),(147,"last catch of breath")],
       dye="amber",cuts=[55,104],wear=.747,edge_flare=.437)


def direct(s,scene,actors,n):
    a=actors["patient"]
    shirt(a,(.407,.393,.319),False)
    boxroom(s,n,841)
    palm(a,"Right",[(1,1.,(.961,-.17,.17),(.0,.0,1.)),(72,1.,(.961,-.17,.17),(.0,.0,1.)),
            (119,1.,(.964,.1,.173),(.0,.17,.91)),(150,1.,(.941,.021,.141),(.0,.147,.89))])
    palm(a,"Left",[(1,1.,(-.943,-.173,.041),(.0,.06,1.)),(88,1.,(-.936,-.179,.071),(.0,.0,1.)),
            (128,1.,(-.96,.031,.137),(.04,.1,1.)),(150,1.,(-.97,.0,.118),(.0,.09,.97))])


    blanket(a,n)
    oak=layered("Wood",(.041,.033,.023),(.197,.121,.07),11,.016,.861)
    iron=layered("Blacklead",(.011,.014,.016),(.067,.05,.031),11,.017,.486,.746)
    mug=cup(n,oak,iron)
    heater(n,iron,oak)
    arrange(n,oak,iron)
    camera(a,scene,n,mug)


ROLL={"sy_fever":(prepare,direct)}
def blanket(a,n):
    """Gather the two ends round the hands. Lining the triangles under
    each hand keeps the warm side out at first, then turns a dark edge
    towards us as the elbows come in."""
    check=layered("Army blanket",(.046,.027,.012),(.267,.192,.13),9,.007,.911,.0,.299)
    selvage=layered("Border",(.121,.087,.039),(.487,.413,.311),17,.01,.891,.0,.184)
    dark=layered("Piping",(.029,.013,.007),(.089,.053,.027),14,.011,.817,.0,.207)
    bp=a["bp"]

    def spline(data,t):
        u=max(.0,min(1.,t))*(len(data)-1)
        i=min(len(data)-2,int(u))
        u-=i
        p,q,r,s=[V(data[min(len(data)-1,max(0,j))]) for j in range(i-1,i+3)]
        return q+u*.5*((r-p)+u*(2*p-5*q+4*r-s+u*(-p+3*q-3*r+s)))

    def cables(f):
        # Read the arm movement from the same IK track as the wool grip.
        def pt(b,dx=.0,dy=.0,dz=.0):
            return bp[b][f-1]+V((dx,dy,dz))
        u=value([(1,.0),(72,.0),(117,1.),(138,.87)],f)
        r=pt("RightHand",.096,.026+.027*u,.013)
        l=pt("LeftHand",-.096,.031+.017*u,.011)
        rt=pt("RightArm",-.031,-.026,.089)
        lt=pt("LeftArm",.021,-.026,.093)
        mid=(rt+lt)*.5
        re=pt("RightForeArm",-.074,.061,.04)
        le=pt("LeftForeArm",.075,.06,.043)
        lower=pt("Hips",.0,.184,-.193)
        # One continuous drape, well behind both fists and wrists.
        top=[r+V((.037,.019,.021)),r,
             pt("RightHand",.041,.103,.067),
             pt("RightArm",.013,-.133,.05),rt,mid+V((.0,.107,.026)),
             lt,pt("LeftArm",-.039,-.114,.052),
             pt("LeftHand",-.049,.111,.089),l,l+V((-.041,.007,.033))]
        edge=[r+V((.062,.023,-.031)),r+V((.006,.026,-.071)),
              pt("RightHand",-.031,.081,-.056),
              pt("RightForeArm",-.016,.073,.068),re,mid+V((.0,.21,-.151)),
              le,pt("LeftForeArm",.033,.039,.076),
              pt("LeftHand",.046,.094,-.044),l+V((.004,.026,-.069)),l+V((-.04,.037,-.061))]
        hem=[(.593,.617,.073),(.556,.716,.049),(.364,.684,.057),(.317,.769,.093),
             (.343,1.038,.039),lower,(.978,1.123,.063),(1.076,.907,.049),
             (.942,.731,.023),(.779,.694,.099),(.708,.671,.207)]
        return top,edge,hem

    def surface(f):
        guides=cables(f)
        xs=[]
        for j in range(65):
            t=j/64.
            x,y,z=[spline(path,t) for path in guides]
            radial=V((-.844*sin(t*tau),-cos(t*tau),.064))
            offset=sin(41*t+.231)+.621*cos(89*t-.74)
            row=[]
            for i in range(31):
                u=i/30.
                if u<.417:
                    p=x.lerp(y,u/.417)
                    p.z+=.017*sin(u*pi/.417)
                else:
                    p=y.lerp(z,(u-.417)/.583)
                pleat=sin(t*59+u*6.1-.39*sin(u*pi))+.613*cos(t*124-u*4.41)
                p+=radial*(.013*offset+.0091*pleat)*(.29+u*.4+.6*sin(2*pi*t)**2)
                p.z+=.009*cos(61.*t-u*5.12)+.012*sin(13.*t+3.0*u)*sin(pi*u)
                row.append(p)
            xs.append(row)
        return xs
    rug=skin("Drawn in",surface(1),check)
    rug.data.materials.append(selvage)
    rug.data.materials.append(dark)
    for face in rug.data.polygons:
        i=face.index%30
        j=face.index//30
        face.material_index=2 if i in (0,29) or j in (0,63) else 1 if i in (2,5,25) or j in (3,60) else 0
    rug.shape_key_add(name="Out")
    marks=sorted(set([1,n]+list(range(4,n,3))))
    for i,f in enumerate(marks[1:],1):
        key=rug.shape_key_add(name="Tremor",from_mix=False)
        for p,q in zip(key.data,[co for row in surface(f) for co in row]):
            p.co=q
        for j in range(i-1,min(i+2,len(marks))):
            key.value=1. if i==j else .0
            key.keyframe_insert('value',frame=marks[j])
    rug.modifiers.new("Wool","SUBSURF").render_levels=1
    thickness=rug.modifiers.new("Turn-down","SOLIDIFY")
    thickness.thickness=.004
def cup(n,wood,metal):
    oak=layered("Crate",(.081,.061,.037),(.267,.236,.117),7,.009,.71)
    glaze=layered("Flecked enamel",(.551,.571,.548),(.757,.711,.623),9,.017,.367,.017)
    rim=layered("Blue rim",(.013,.017,.037),(.067,.077,.114),11,.009,.271,.163)
    # A strip of dunnage under the boot and mug, ending at a low crate.
    for j in range(8):
        y=.272-.127*j
        box("Shutter",(.457,.126,.039),(.596,y,.019),wood,edge=.0027)
        for x in (.401,.791):
            L.cyl("Tack",.006,.004,(x,y,.038),metal,12)
    box("Box",(.737,.391,.283),(.417,-.838,.141),oak,edge=.006)
    for x in (.103,.731):
        box("Batten",(.063,.027,.286),(x,-.629,.143),wood,edge=.004)
        for z in (.041,.237):
            L.cyl("Nail",.006,.014,(x,-.612,z),metal,10,(90,0,0))
    box("Lip",(.754,.413,.017),(.417,-.838,.29),wood,edge=.003)
    mug=pivot("Tea",(.0,.0,.0))
    rings("Enamel",[(.001,.001,-.054),(.051,.051,-.056),(.058,.058,-.055),
       (.06,.06,-.049),(.059,.059,.056),(.061,.061,.059),(.057,.057,.06),
       (.057,.057,-.048),(.055,.055,-.052),(.002,.002,-.052)],glaze,mug,72)
    for h,thick in ((.057,.0024),(.047,.0011),(-.053,.0017)):
        prop(rope("Pipe",[(.059*cos(t),.059*sin(t),h) for t in (j*tau/72 for j in range(73))],
             rim,thick),mug)
    turns=[(-.059,.0,.039),(-.086,.0,.04),(-.096,.0,.029),(-.099,.0,.007),
          (-.097,.0,-.013),(-.087,.0,-.029),(-.059,.0,-.033)]
    prop(rope("Handle",turns,glaze,.006),mug)
    for z in (.039,-.033):
        prop(L.ball("Rivet",.008,(-.059,.0,z),rim,2,(.4,1.,.9)),mug)
    rng=random.Random(819)
    for j in range(9):
        angle=1.131+rng.uniform(-.141,.183)
        prop(L.ball("Chip",.0019,(.059*cos(angle),.059*sin(angle),rng.uniform(.032,.056)),metal,1),mug)
    m=Matrix.Rotation(pi/2,3,"Y")
    mug.rotation_mode="QUATERNION"
    for f in range(1,n+1):
        # Skid at contact, roll once over the handle then clout the box.
        t=min(1.,max(.0,(f-25.6)/25.4))
        travel=.5234*t*(1.44-.44*t)+value([(1,0.),(51,0.),(55,-.023),(59,-.013),(61,-.016)],f)
        phase=-travel/.066+.739
        orient=Matrix.Rotation(phase,3,"X")@m
        height=max(.061,max(-(orient@V(p)).z for p in turns)+.006)
        height+=.014*abs(damp(f,27.8,6.,6.)) if f>=27 else .0
        mug.rotation_quaternion=orient.to_quaternion()
        mug.keyframe_insert('rotation_quaternion',frame=f)
        key(mug,f,(.6+.013*t,-.0566-travel,.039+height))
    return mug
def heater(n,iron,wood):
    from period8_weather import smoke
    soot=layered("Baked ash",(.013,.009,.006),(.046,.029,.02),9,.011,.932)
    trim=layered("Fire brick",(.107,.04,.016),(.39,.237,.171),6,.017,.761)
    brass=layered("Brass",(.112,.059,.031),(.491,.31,.13),13,.019,.421,.71)
    # The small boiler is turned so the loose latch swings downstage.
    stove=pivot("Cold fire",(-.26,.32,.0),31)
    box("Tile",(.713,.737,.021),(.0,.0,.011),trim,stove,edge=.009)
    for x in (-.164,.164):
        for y in (-.183,.167):
            prop(rod("Foot",(x,y,.026),(x*.784,y*.784,.169),.037,iron,.028),stove)
            box("Toe",(.089,.094,.019),(x,y,.034),iron,stove,edge=.007)
    for x in (-.201,.201):
        box("Firebox",(.017,.436,.477),(x,.0,.391),iron,stove,edge=.005)
    for z in (.149,.645):
        box("Firebox",(.44,.461,.033),(.0,.0,z),iron,stove,edge=.006)
        box("Moulding",(.461,.487,.013),(.0,.0,z+.014),iron,stove,edge=.004)
    for h,z in ((.089,.207),(.143,.566)):
        box("Firebox",(.404,.024,h),(.0,-.207,z),iron,stove,edge=.004)
    box("Lining",(.387,.083,.429),(.0,.157,.387),soot,stove)
    for i in range(5):
        x=-.166+.083*i
        prop(rod("Grate",(x,-.196,.247),(x,.144,.247),.006,iron),stove)
    # No bright fuel. Charcoal is grey, with a single coal still warm.
    matte=L.mat("Ash",(.019,.012,.009),rough=.903)
    amber=L.mat("Coal",(.527,.062,.013),rough=.991)
    shader=amber.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Emission Color"].default_value=(.713,.121,.035,1.)
    shader.inputs["Emission Strength"].default_value=2.1
    rng=random.Random(44)
    for i in range(23):
        x=rng.uniform(-.167,.155)
        y=rng.uniform(-.171,.081)
        c=prop(L.ball("Ash",rng.uniform(.021,.037),(x,y,.266),amber if i==9 else matte,1),stove)
        c.scale.y=1.337
        c.rotation_euler.z=rng.uniform(.0,pi)
    door=prop(pivot("Door",(-.201,-.223,.374)),stove)
    for z in (-.103,.103):
        box("Apron",(.403,.023,.067),(.201,.0,z),iron,door,edge=.004)
    for x in (.052,.348):
        box("Frame",(.097,.023,.166),(x,.0,.0),iron,door,edge=.003)
    for j in range(7):
        box("Grid",(.017,.019,.151),(.113+j*.029,.0,.0),iron,door,edge=.003)
    for z in (-.092,.092):
        prop(rod("Hinge",(-.004,-.017,z-.039),(-.004,-.017,z+.039),.014,iron),door)
    prop(rod("Key",(.357,.0,.011),(.357,-.071,.011),.011,brass),door)
    prop(rod("Catch",(.357,-.071,.011),(.434,-.071,.011),.014,iron),door)
    prop(L.ball("Finial",.023,(.434,-.071,.011),brass,2),door)
    prop(L.cyl("Bleed",.051,.014,(.0,-.222,.579),brass,32,(90,0,0)),stove)
    for j in range(6):
        t=tau*j/6
        prop(L.cyl("Vent",.011,.018,(.029*cos(t),-.223,.579+.029*sin(t)),soot,14,(90,0,0)),stove)
    for k in range(3):
        z=.667+.437*k
        prop(L.cyl("Flue",.077,.453,(.0,.116,z+.216),iron,32),stove)
        prop(L.cyl("Band",.081,.038,(.0,.116,z+.023),brass,32),stove)
    for f in range(1,n+1):
        a=value([(1,-.91),(81,-1.147),(87,-19.),(92,-.0),(94,-4.7),
             (96,-.17),(101,-1.1),(114,-.667)],f)
        key(door,f,angles=(.0,.0,a))
    fire=L.light("Ember","POINT",(-.189,.194,.281),(1.,.197,.036),4.,size=.083)
    key_power(fire,[(1,3.),(39,2.4),(66,3.1),(83,4.6),(86,11.),
              (91,8.),(96,2.1),(113,1.7),(147,1.4)])
    smoke("Soot",(.417,.393,.313),(-.141,.097,.392),(.293,.321,.797),1.61,(.14,-.13,.416),84,48,.21)
    for i in range(5):
        x=-.769-.067*i
        y=.593+.047*i
        box("Offcut",(.416,.084,.051),(x,y,.051+i*.033),wood,
              rot=(i*1.4,i*3.1,33-19*i),edge=.013)
    return door
def arrange(n,wood,metal):
    cloth=layered("Greatcoat",(.081,.059,.039),(.181,.147,.117),13,.041,.866,.0,.27)
    L.ball("Bolster",.334,(.651,.936,.056),cloth,3,(.911,.861,.257))
    for k in range(2):
        ob=L.ball("Sleeve",.299,(.561+k*.09,.981+k*.019,.044),cloth,2,(.901,.847,.317))
        ob.rotation_euler.z=.64*k
    ground_contact([(.697,.871,.003,.611,.421,1.),(.359,.536,.004,.311,.166,.0),
           (.661,.483,.004,.239,.154,.0),(.583,.166,.04,.127,.271,13),
           (-.211,.301,.022,.57,.417,31)],.674)
    # Collapsed, wet wool hanging by the flue.
    rope("Line",[(-.857,1.109,1.989),(-.671,1.219,1.407),
        (.311,1.263,1.298),(1.41,1.414,1.47),(1.57,1.317,1.894)],metal,.004)
    for k in range(4):
        x=(-.51,-.13,.239,1.157)[k]
        z=(1.377,1.329,1.299,1.429)[k]
        y=(1.222,1.239,1.267,1.391)[k]
        hanger=pivot("Drying",(x,y,z))
        path=[]
        for j in range(26):
            v=j/25
            row=[]
            for i in range(27):
                u=i/26.
                row.append((.301*(u-.5),-.093*sin(2*pi*v)+.027*cos(27*u+11*v),
                  .031-(.471+.127*k)*sin(pi*v)**1.4-.031*abs(cos(2*pi*u+.91*v))))
            path.append(row)
        skin("Hanging rag",path,cloth,hanger)
        for i in (-.093,.079):
            box("Pin",(.017,.034,.09),(i,-.004,.021),wood,hanger,edge=.002)
        for f in range(1,n+1,3):
            angle=4.1*sin(.097*f+3.1*k)+9.1*damp(f,86+3*k,11.,17.)
            key(hanger,f,angles=(angle,.67*sin(f*.041),6.7))
    panel((1.394,1.329,1.517),(.719,.654,.476),68.,.529,(.597,.746,1.))
    panel((-.169,.079,1.259),(.73,.859,.554),12.,.43,(1.,.71,.479))
    panel((.391,-1.474,.849),(.671,.073,.241),7.,.761,(.776,.799,.939),False)
    panel((-1.497,.667,1.019),(-.201,.316,.561),43.,.811,(.89,.719,.53))
    key_power(panel((.183,-.116,.386),(.691,.84,.671),4.,.271,(1.,.456,.119),False),
        [(1,.6),(76,1.1),(82,1.47),(87,7.7),(92,1.1),(101,.47),(151,.11)])


def camera(a,scene,n,cup):
    scene.view_settings.exposure=-.741
    def watch(f):
        hp=a["bp"]["Head"][f-1]
        eye=hp+V((-.019,-.087,.096))
        if f<55:
            angle=value([(1,(1.426,.073,.327)),(17,(1.369,.021,.213)),(24,(1.319,-.103,.19)),
                   (36,(1.261,-.573,.151)),(54,(1.163,-.617,.151))],f)
            aim=value([(1,(.597,.112,.244)),(22,(.597,.04,.19)),
                   (26,(.6,.017,.21)),(36,(.613,-.251,.133)),
                   (51,(.616,-.486,.139))],f)
            return angle,aim,47,-2.317+2.39*damp(f,51,11.,9.),aim
        if f<104:
            c=value([(55,(1.16,-1.441,.647)),(79,(1.419,-1.337,.479)),
               (92,(1.461,-1.273,.417)),(103,(1.367,-1.107,.491))],f)
            aim=value([(55,(.601,.291,.37)),(69,(.371,.582,.506)),
                (84,(.131,.397,.503)),(93,(.27,.483,.571)),(103,(.409,.577,.61))],f)
            return c,aim,39,1.191-.731*sin(f*.072),focus(eye,(-.147,.171,.416),
                value([(55,.0),(74,.0),(86,.89),(92,.7),(101,.0)],f))
        loc=value([(104,(.429,-.036,.641)),(122,(.569,.013,.581)),
             (136,(.639,.019,.667)),(150,(.713,.071,.653))],f)
        return loc,focus(eye,(.644,.73,.384),value([(104,.581),(112,.347),
             (127,.124),(139,.289),(150,.187)],f)),58,1.38+1.473*damp(f,133,9.,13.),eye
    operate(scene,n,watch,3.41,.473)
