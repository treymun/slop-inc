"""The quarters. A sprung cot, the same men at either end of a night."""
from period8_tools import *
from period8_billet import boxroom,underground,shirt,stool
from period8_traverse import S
import random


def bunk(a,n,x,y,z,flip=1,spasm=0,tick=0,shade=(.219,.157,.084),legs=True,turned=False):
    """The sleeper faces the ceiling. Work in metres from the centre
    of the berth, positive u down the bed and positive v towards the wall.
    """
    rng=random.Random(174+tick)
    root=pivot("Palliasse",(x,y,z))
    root.scale.x=flip
    slat=S.M_timber()
    oak=layered("Stained box",(.021,.011,.007),(.197,.086,.031),7,.021,.734)
    wool=layered("Wool",tuple(.33*m for m in shade),shade,21,.027,.941,.0,.127)
    edging=layered("Selvedge",(.217,.143,.061),(.441,.346,.221),16,.018,.761)
    cotton=layered("Calico",(.263,.201,.134),(.653,.519,.361),23,.019,.847)
    nails=layered("Oxidised iron",(.031,.021,.017),(.206,.134,.113),19,.006,.377,.71)
    if legs:
        for i in (-1.,1.):
            for j in (-1.,1.):
                box("Trestle",(.057,.067,z+.161),(.962*i+.067,.399*j,-z*.5+.071),
                    oak,root,edge=.009)
                box("Latch",(.047,.011,.121),(.962*i+.067,.436*j,-.134),nails,root,edge=.003)
                for h in (-.167,-.101):
                    prop(L.cyl("Nail",.007,.014,(.962*i+.067,.441*j,h),nails,16,(90.,.0,.0)),root)
            box("Stretcher",(1.968,.041,.114),(.071,.397*i,-.127),slat,root,edge=.009)
            box("Footboard",(.037,.739,.167),(.963*i+.067,.0,-.081),slat,root,edge=.008)
        for i in range(11):
            box("Slat",(.109,.763,.033),(-.781+.167*i,.0,-.106),slat,root)
    box("Tick",(1.849,.741,.123),(.064,.0,-.04),cotton,root,edge=.061)
    for j in (-1.,1.):
        for h in (-.019,-.077):
            prop(rope("Piping",[(u,.363*j,h+.004*sin(u*23)) for u in
                    (-.857+.032*i for i in range(58))],edging,.0026),root)
        for u in (-.719,-.431,-.106,.217,.547,.831):
            prop(L.ball("Button",.009,(u,.371*j,-.049),edging,2,(1.,.371,1.)),root)
    # Each man sleeps in his boots. A rudimentary pillow flattens at its centre.
    rows=[]
    for j in range(26):
        v=(j-12.5)/12.5
        row=[]
        for k in range(27):
            u=(k-13)/13.
            base=.025+(.055 if spasm else .04)*(1-u*u)*(1-v*v)
            edge=.027*(abs(v)**4+abs(u)**4)
            d=exp(-6.3*(u*u+v*v))
            row.append((-.593+u*.217,.284*v,
                base+edge+.009*cos(21*u-7*v)*abs(v)**3+.003*cos(34*v)-.027*d))
        rows.append(row)
    p=skin("Pillow",rows,cotton,root)
    p.modifiers.new("Down","SOLIDIFY").thickness=.047
    prop(rope("Seam",rows[0],edging,.003),root)
    # Wool rolls over both sides. The near edge follows the sleeper's
    # lifted chest without hiding his face. A returned corner moves later.
    def grid():
        data=[]; drives=[]
        for k in range(55):
            u=k/54.
            row=[]
            for i in range(57):
                v=(i-28)/28.
                t=abs(v)
                xx=-.291+u*1.278+.027*cos(6*v+tick*.31)+.013*sin(v*16+9*u)
                if turned:
                    xx+=(.391+.036*v)*(1.-u)
                yy=.435*(1.41*v-.411*v**3)+.014*cos(49*u-3*v)*t**4
                ww=(1.-t**4)
                toe=exp(-((u-.924)/.081)**2)
                knee=exp(-((u-.604)/.146)**2)
                chest=exp(-((u-.079)/.287)**2)
                top=.316+.106*chest-.059*exp(-((u-.007)/.074)**2)+.067*toe+.009*knee
                top-=.069*exp(-18*v*v)*(1.-chest)
                top+=.019*sin(26*u-5*v)*(.7+t)+.012*cos(24*v+29*u)+.007*sin(33*v-38*u)
                top+=.031*exp(-((u-.021)/.024)**2)
                if turned:
                    top-=.078*(1.-u)**3
                # Surface falls away quickly at the mattress edge.
                zz=top*ww-.142*t**8-.153*(u**34)+.016*t**4*sin(24*u+tick)
                row.append((xx,yy,zz))
                drives.append((u,v,t,chest,knee,ww))
            data.append(row)
        return data,drives
    rows,drives=grid()
    b=skin("Bedroll",rows,wool,root)
    b.data.materials.append(edging)
    for f in b.data.polygons:
        j=f.index//56
        if j in (0,2,3,45,47,48):
            f.material_index=1
    b.modifiers.new("Hem","SOLIDIFY").thickness=.004
    b.shape_key_add(name="Rest")
    lift=b.shape_key_add(name="Inhale",from_mix=False)
    lift.slider_min=-1.
    turn=b.shape_key_add(name="Stir",from_mix=False)
    turn.slider_min=-1.
    for i,(u,v,t,chest,knee,ww) in enumerate(drives):
        mark=lift.data[i].co
        mark.z+=.021*chest*ww
        mark.x-=.018*chest*ww
        mark=turn.data[i].co
        mark.y-=.021*knee*ww
        mark.z+=.027*knee*ww*sin(3*v)
    for f in range(1,n+1,2):
        breath=.617*sin(.079*f+.4*tick)+.181*sin(.116*f+.13*tick)
        if spasm:
            breath+=2.719*damp(f,spasm,23.,27.)+1.311*damp(f,spasm+16,13.,13.)
            lift.slider_max=4.
            lift.slider_min=-2.
        lift.value=breath
        lift.keyframe_insert("value",frame=f)
        turn.value=.039*cos(.106*f+tick*.7)+.972*damp(f,tick,61.,41.)
        turn.keyframe_insert("value",frame=f)
    return root

def draught(s):
    underground(s,271,.044)
    s["set_opts"].update(fill=.0,day_e=.0)
    s["fx"].clear()
    s.update(pos=[.573,.211,.0],yaw=-16.)
    watch,lying,reader=s["extras"]
    for man in s["extras"]:
        man.update(char="soldier",glb="soldier_lib0.glb",collar_bone="Spine")
    watch.update(pos=[-.634,.611,.0],yaw=27.)
    watch["clips"][0].update(hold=65)
    lying.update(pos=[.691,1.36,.487])
    lying["clips"][0].update(hold=101,loops=1)
    reader.update(pos=[-1.217,-.779,.0],yaw=22.)
    reader["clips"]=[{"clip":"Dozing_Elderly","src":"gown_lib0.glb","from":0,"to":110,"speed":.687}]
    actor(s,9,"gasp",[(1,.13),(12,.36),(17,.87),(27,.33),(36,.211),(42,.743),
            (53,.391),(61,.837),(82,.17),(104,.311),(115,.709),(134,.251),(148,.617)],
        [(1,.413,.319),(9,-.714,.037),(17,-.317,-.414),(29,-.417,.731),
             (42,-.417,-.317),(67,.117,-.416),(97,-.617,.213),(119,-.741,.119),(141,.339,.147)],
        [4,16,42,60,74,110,114,133,144],cut="short04",hat=False,tight_collar=False,
        gripL=[(1,.31),(11,.46),(17,.714),(29,.37),(47,.717),(73,.471),(114,.74),(149,.293)],
        gripR=[(1,.27),(11,.31),(18,.67),(45,.619),(91,.417),(129,.217),(149,.357)])
    bend(s,pose("Head","y",(1,-14),(14,-7),(17,9),(32,19),(42,11),
             (55,6),(62,3),(79,-11),(113,-21),(139,-18),(148,7)),
         pose("Head","x",(1,-1),(13,-13),(22,-3),(32,-17),(42,-6),(72,-13),(116,-17),
             (138,-19),(149,-26)))
    s["reach"]=[dict(bone="LeftForeArm",pole=(1.63,.616,.311),pole_angle=-136.,keys=[
         [1,[.884,.063,.894],.373],[11,[.74,-.013,1.247],.97],
         [17,[.641,.104,1.384],1.],[22,[.647,.107,1.378],1.],[27,[.647,.057,1.341],1.],
         [41,[.651,.093,1.319],1.],[58,[.613,.021,1.329],.941],
         [113,[.636,.049,1.317],.977],[137,[.733,-.047,1.211],.74],
         [149,[.859,-.067,1.041],.731]])]
    actor(watch,2,"gasp",[(1,.084),(16,.31),(34,.41),(57,.146),(69,.311),
             (82,.913),(91,.23),(106,.671),(121,.391),(128,.653),(144,.257)],
        [(1,-.61,.16),(14,.719,-.217),(33,.751,.134),(48,-.191,-.471),(73,.617,.19),
             (86,-.131,-.447),(105,.741,-.147),(116,.391,-.716),(133,.719,-.191),(148,-.77,.737)],
        [12,21,39,54,76,83,101,110,128,141],hat=True,tight_collar=False,
        gripR=[(1,.156),(19,.371),(57,.347),(79,.734),(101,.664),(122,.471),(147,.617)],
        gripL=[(1,.37),(27,.511),(61,.297),(88,.379),(102,.119),(132,.619),(147,.41)])
    bend(watch,pose("Head","y",(1,-7),(13,11),(23,29),(43,19),(55,-24),
           (69,-8),(82,-27),(92,-31),(108,7),(139,27),(150,13)),
         pose("Head","x",(1,1),(11,9),(29,-3),(62,12),(77,-16),(84,-1),(97,-7),
           (108,-6),(127,-19),(139,-21),(148,-11)),
         pose("Spine02","x",(1,-6),(11,-2),(24,3),(52,4),(67,-3),(83,9),(103,-4),
           (129,3),(148,-4)))
    watch["reach"]=[dict(bone="RightForeArm",pole=(-1.941,-.43,.126),pole_angle=-48.,keys=[
        [1,[-.887,.439,.927],.24],[21,[-.831,.321,1.036],.57],
        [57,[-.813,.291,.97],.39],[69,[-.721,.284,1.226],.89],
        [79,[-.689,.351,1.397],1.],[82,[-.686,.364,1.397],1.],[87,[-.689,.404,1.329],.97],
        [93,[-.679,.351,1.386],.991],[107,[-.651,.414,1.31],.967],
        [136,[-.591,.411,1.299],.987],[149,[-.733,.311,1.16],.647]]),
        dict(bone="LeftForeArm",pole=(.271,.714,.17),pole_angle=-136.,keys=[
          [1,[-.337,.59,1.031],.376],[33,[-.191,.477,1.107],.78],
          [72,[-.267,.573,1.114],.66],[83,[-.231,.563,.976],.97],
          [107,[-.289,.481,.989],1.],[133,[-.309,.521,.889],1.]])]
    actor(reader,12,"weak",[(1,.37),(16,.216),(31,.336),(45,.561),(49,.771),
         (57,.64),(62,.861),(73,.319),(93,.471),(143,.31)],
        [(1,.27,-.531),(14,-.197,-.414),(22,.749,.713),(39,.644,.517),
           (53,.391,-.491),(74,.131,-.417),(91,.617,.161),(123,.643,.661),(142,-.117,.517)],
        [11,19,47,51,64,89,124,144],cut="short02",hat=False,tight_collar=False,
        gripR=[(1,.27),(16,.371),(33,.417),(42,.671),(55,.671),(73,.41),(97,.237)],
        gripL=[(1,.317),(21,.411),(41,.274),(62,.773),(87,.461),(139,.361)],
        lids=[(1,.61),(13,.391),(26,.119),(43,.147),(54,.473),(81,.611),(103,.371),(129,.151)])
    bend(reader,pose("Head","y",(1,-9),(14,-7),(23,17),(32,29),(43,16),(49,-17),
             (58,-21),(64,-27),(88,-6),(118,31),(138,19),(149,17)),
         pose("Head","x",(1,9),(16,6),(27,-14),(41,-13),(49,14),
             (54,-7),(61,11),(87,-13),(108,-37),(132,-11),(144,-9)),
         pose("Spine02","x",(1,-4),(21,-9),(43,-6),(49,16),(56,1),(62,14),
             (73,-3),(87,4),(98,-6),(142,-4)))
    reader["reach"]=[dict(bone="RightForeArm",pole=(-1.814,-1.1,.071),pole_angle=-48.,keys=[
        [1,[-1.084,-.737,.56],.27],[26,[-1.063,-.739,.581],.36],
        [34,[-1.091,-.739,.674],.61],[41,dict(bone="Head",off=(-.103,-.256,-.094)),1.],
        [46,dict(bone="Head",off=(-.071,-.271,-.044)),1.],[49,dict(bone="Head",off=(-.092,-.289,-.079)),1.],
        [54,dict(bone="Head",off=(-.083,-.246,-.061)),1.],
        [62,dict(bone="Head",off=(-.095,-.269,-.086)),1.],
        [74,dict(bone="Head",off=(-.103,-.211,-.184)),.92],
        [96,[-1.077,-.677,.683],.211],[143,[-1.079,-.81,.61],.137]])]
    actor(lying,14,"gasp",[(1,.117),(41,.147),(104,.291),(112,.66),
         (116,.891),(123,.217),(133,.86),(143,.17)],
        [(1,.0,.0),(92,.09,.19),(109,.41,.47),(125,.67,.417),(143,.13,-.471)],
        [112,133],cut="short01",hat=False,tight_collar=False,
        lids=[(1,1.),(97,1.),(103,.783),(109,.136),(118,.714),(124,.291),(137,.671),(149,.311)])
    bend(lying,pose("Head","y",(1,-9),(31,-14),(81,-17),(104,-31),(112,-24),
          (119,-16),(128,-37),(135,-31),(148,-4)))
    directions(s,"Below the line, a draught moves a lamp. Four men in different corners of the room catch their breath in turn. On the fourth, the flame goes out.",
        [(1,"a draught rises from a low hiss"),(9,"bail of a lamp rattles in its hook"),
         (16,"a sharp catch in a man's throat, right"),(31,"lamp creaks as it begins to swing back"),
         (41,"short second cough beyond"),(49,"second man coughs into a loose fist, close"),
         (62,"second muffled cough"),(76,"boots scuff a stair"),(82,"third man coughs into a hand"),
         (96,"lamp and chain ring over his head"),(106,"short echo of the third cough"),
         (112,"a mattress creaks"),(116,"a man in the bed wakes coughing"),(133,"last sharp catch in bed"),
         (138,"wind through the lamp glass"),(143,"wick gives out")],
         cuts=[39,73,106,137],dye="amber",wear=1.041,edge_flare=.581)

X,Y,Z=-.173,-.363,1.891


def lamp_pose(f):
    return (4.7*damp(f,11,51,117)+3.1*damp(f,94,49,61),
            -23.1*damp(f,7,44,71)-17.1*damp(f,88,44,64)-6.7*damp(f,132,41,78),
            -7+11.*sin(f*.073))


def lamp_at(f):
    a,b,c=[radians(v) for v in lamp_pose(f)]
    m=Matrix.Rotation(c,3,"Z")@Matrix.Rotation(b,3,"Y")@Matrix.Rotation(a,3,"X")
    return V((X,Y,Z))+m@V((.0,.0,-.469))


def lamp(n,metal):
    from period8_station import hurricane
    from period8_weather import smoke
    from period8_traverse import dust
    # The bracket bears the weight. One set of coordinates drives the
    # pendant, wick, projection and the small spiral of smoke at the end.
    box("Beam",(.11,1.237,.117),(X,Y,Z+.053),S.M_timber(),edge=.009)
    rod("Eye",(X,Y,Z+.076),(X,Y,Z-.009),.017,metal)
    pivot0=pivot("Gravity",(X,Y,Z))
    for j in range(9):
        x=.005*sin(j*.73)
        path=[]
        for i in range(23):
            v=i*tau/22
            dx=.009*cos(v)
            path.append((x if j%2 else dx,dx if j%2 else .0,-.013-j*.027+.018*sin(v)))
        prop(rope("Swivel",path,metal,.0024),pivot0)
    lantern=prop(hurricane((0,0,-.243),n,e=8.,phase=2.,scale=.817),pivot0)
    lantern.animation_data_clear()
    lantern.rotation_euler.z=.397
    body=next(o for o in lantern.children if o.name.startswith("Fenestration"))
    root=next(o for o in body.children if o.name.startswith("Burner"))
    illum=next(o for o in body.children if o.name.startswith("Oil light"))
    illum.data.animation_data_clear()
    shade=prop(panel((.0,.061,-.453),(.0,.697,-.531),21.,.079,(1.,.479,.19),
            True,.174,"Shadow lamp"),pivot0)
    leak=panel((.61,-.911,1.27),(.19,.441,1.41),11.,.631,(1.,.657,.39),False)
    for f in range(1,n+1):
        key(pivot0,f,angles=lamp_pose(f))
        energy=(.861+.127*sin(.24*f)+.084*cos(.613*f)+.133*damp(f,8,6.1,23.))
        energy*=value([(1,.71),(17,.471),(29,1.11),(91,.611),
             (104,1.29),(131,.94),(138,.317),(140,.96),(143,.0)],f)
        for ob,p in [(illum,8.),(shade,27.),(leak,9.1)]:
            ob.data.energy=energy*p
            ob.data.keyframe_insert("energy",frame=f)
        if f>134:
            key(root,f,angles=(11.*sin(.41*f),-37*damp(f,134,9.1,12.),f*7.),
                scale=(.73+energy*.29,.76+energy*.26,max(.0001,energy)))
    for child in root.children:
        child.hide_render=False
        child.keyframe_insert("hide_render",frame=141)
        child.hide_render=True
        child.keyframe_insert("hide_render",frame=143)
    p=lamp_at(143)
    smoke("Wick",(.609,.613,.651),p+V((.0,.0,.071)),(.141,.061,.277),2.7,(.137,.017,.14),143,31,.41)
    # Lint moves left to right, then recoils at half the original speed.
    for beat,y,z in [(5,.031,1.469),(42,.177,.771),(83,.311,1.444),(129,.169,1.239)]:
        dust(beat,(-.881,y,z),(1.79,.137,.179),29,beat+71,.101,46,16)
    return lantern


def wind(s,scene,actors,n):
    from period8_tunic import dress
    patient,watch,lying,reader=(actors[k] for k in ("patient","extra0","extra1","extra2"))
    dress(patient,False,False,True,webbing=True,brace=True,collar=.697)
    dress(watch,"cap",False,True,tilt=-8,webbing=True,collar=.671)
    shirt(lying,(.461,.416,.296),False)
    shirt(reader,(.317,.374,.417),False)
    palm(patient,"Left",[(1,.41,(-.171,-.461,-.783),(-.771,-.247,.147)),
          (13,1.,(-.671,.041,.741),(-.431,-.317,-.781)),
          (24,.91,(-.731,.047,.441),(-.417,-.061,-.91)),
          (58,.941,(-.671,.023,.761),(-.711,.031,-.741)),
          (123,.941,(-.671,.023,.761),(-.711,.031,-.741)),
          (137,.571,(-.671,-.417,.061),(-.711,-.031,-.741))])
    palm(reader,"Right",[(21,.31,(.14,-.77,-.41),(.71,.317,.021)),
          (41,.947,(.843,.017,.331),(.047,.041,1.)),
          (52,.99,(.99,-.056,.217),(-.147,.171,.98)),
          (64,.99,(.941,-.036,.241),(-.171,.23,.919)),
          (87,.51,(.791,-.691,-.417),(.021,.117,.817))])
    palm(watch,"Right",[(37,.117,(.519,-.719,-.116),(.417,.561,.317)),
          (71,.737,(.773,.109,.631),(-.471,.111,.716)),
          (82,.977,(.919,.297,.414),(-.391,-.271,.91)),
          (97,.971,(.861,.34,.415),(-.337,-.316,.91)),
          (117,1.,(.771,.141,.53),(-.41,-.153,.761)),
          (137,.911,(.817,.247,.713),(-.317,-.193,.761)),
          (148,.467,(.817,-.317,.071),(-.117,-.171,.816))])
    oak,iron,web=boxroom(s,n,441,stairs=False)
    stool(-1.143,-.466,.441,22)
    bunk(lying,n,.703,1.36,.487,1,111,116,turned=True)
    for i in range(4):
        x=-1.403+i*.084
        y=1.491+i*.017
        path=[(x,y,.0),(x-.147,y+.217,1.341)]
        rod("Passing pole",path[0],path[-1],.016,oak)
        rod("Ferrule",(x,y,.0),(x-.016,y+.021,.131),.019,iron)
    box("Stores",(.637,.551,.419),(-1.461,.974,.209),oak,edge=.017)
    box("Cover",(.671,.574,.031),(-1.461,.974,.433),oak,edge=.006)
    for x in (-1.647,-1.3):
        box("Band",(.031,.586,.051),(x,.973,.429),iron,edge=.004)
    ground_contact([(.591,.187,.006,.381,.229,16),(-.651,.591,.006,.437,.219,-31),
            (-1.117,-.421,.004,.347,.381,14),(.697,1.33,.006,1.21,.74,.0)],.71)
    panel((1.607,.693,1.69),(.317,.141,1.071),58.,.461,(.493,.674,1.))
    panel((-1.619,-.307,1.673),(-.317,.627,1.341),27.,.711,(.581,.719,1.))
    panel((-.671,1.361,1.071),(.361,1.377,.619),3.9,.491,(.94,.781,.601))
    key_power(panel((.439,.933,.687),(.24,1.341,.729),.0,.381,(.471,.677,.919),False),
         [(1,.0),(101,.0),(106,1.37),(121,.97),(137,.0)])
    panel((-.447,-1.41,1.313),(-1.117,-.417,.99),11.,.416,(.931,.716,.49))
    panel((-1.664,-1.27,1.354),(-1.109,-.481,.99),3.3,.271,(.617,.839,1.))
    lamp(n,iron)
    scene.view_settings.exposure=-.633
    def camera(f):
        head=lambda a:a["bp"]["Head"][f-1]
        wick=lamp_at(f)
        if f<39:
            loc=value([(1,(-.421,-1.063,1.531)),(11,(-.347,-1.361,1.413)),
                 (18,(-.221,-1.914,1.066)),(37,(.229,-2.147,1.119))],f)
            sight=focus(wick,head(patient)+V((-.181,-.071,-.271)),
                    value([(1,.011),(9,.157),(14,.817),(19,.927),(31,.14),(38,.0)],f))
            return loc,sight,31,2.81*damp(f,14,23.,27.),focus(wick,head(patient),
                    value([(1,.0),(7,.119),(16,.997),(37,.51)],f))
        if f<73:
            loc=value([(39,(-.681,-1.381,1.259)),(52,(-.757,-1.316,.861)),
                (71,(-.913,-1.337,.917))],f)
            sight=head(reader)+V((.026,-.084,.021))
            return loc,sight,51,-2.017+1.771*damp(f,49,11.,13.),sight
        if f<106:
            loc=value([(73,(-.974,-.233,1.213)),(84,(-.841,-.147,1.151)),
                (104,(-.611,-.116,1.349))],f)
            sight=head(watch)+V((.039,-.119,.011))
            return loc,sight,48,2.716-.941*sin(.211*f),sight
        if f<137:
            loc=value([(106,(.413,.677,1.106)),(118,(.614,.68,1.137)),(136,(.746,.734,1.141))],f)
            sight=head(lying)+V((.019,-.051,.091))
            return loc,sight,41,1.737*damp(f,116,11.,11.),sight
        return (-.419,-.918,1.449),focus(wick,(-.173,-.363,1.471),.456),52,-2.113,wick
    operate(scene,n,camera,3.714,.513)


ROLL={"tx_air":(draught,wind)}
def reclined(a):
    """The jaw hinges back on the pillow. Keep the throat diffuse and
    the volume even through the junction of the collar and the chin."""
    portrait=next(o for o in a["arm"].children if o.name.startswith("Portrait"))
    group=portrait.vertex_groups.new(name="Throat")
    for v in portrait.data.vertices:
        x,y,z=v.co*a["scale"]
        t=max(.0,min(1.,(1.496-z)/.026,(y+.163)/.061))
        if t>.0:
            group.add([v.index],t,"REPLACE")
    relax=portrait.modifiers.new("Collar","SMOOTH")
    relax.vertex_group=group.name
    relax.factor=.684
    relax.iterations=8
    for node in portrait.active_material.node_tree.nodes:
        if node.type=="MIX_RGB" and node.blend_type=="MULTIPLY" and node.inputs[0].links and \
           node.inputs[0].links[0].from_node.type=="ATTRIBUTE" and \
           node.inputs[0].links[0].from_node.attribute_name=="Chin":
            node.inputs[2].default_value=(.714,.647,.627,1.)

