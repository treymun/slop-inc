"""Bell Street. The camera is on Kit's side of the post room.

The slot is an actual opening in a solid wall. Inside, a second letter
box has been mounted facing the first. A return spring, the air it moves,
the changing view through the slot and a single key carry the action.
All measurements in metres. Frames are numbered from one on a 30 Hz clock.
"""
from pathlib import Path
from math import radians as rad
from modern8_practical import *
from functools import lru_cache

RNG=Random(614)
FONTS=Path(T.ROOT)/'assets/fonts'


def prepare(tid,s):
    slate(s,'vhs','Kit set the camcorder on top of the mailbag facing the brass flap in the landing door.',[
        (1,"cold street outside, the stiff hinge moves"),
        (14,"Kit whispers to Edie"),(41,"faint metal settles"),(62,"coat brushing wood"),
        (87,"Edie answers through the opening"),(111,"wind in a hollow box"),
        (154,"Kit again, close to the microphone"),(174,"footstep behind the wall"),
        (195,"bolt moves in the inner passage"),(210,"a key turns on the lip"),
        (218,"the slot opens"),(230,"an iron key drops onto the wooden shelf"),
        (233,"split ring, one high chink"),(238,"two short impacts"),
        (249,"camcorder strap against the case"),(281,"do not pick it up"),
        (310,"cloth and sleeve approach"),(330,"Kit asks why"),(352,"metal moves"),
        (361,"Edie answers close to the lens"),(394,"the bolt withdraws"),
        (430,"the flap shuts"),(435,"hinge rebounds"),(452,"one last breath")])
    s['scan8'].update(counter=44*60+7,wear=.82,poster_frame=300,handset=248,
        strain=229,pickup=.881,flare=219)


def practicals_only(tid,s):
    sc=T.reset()
    n=s['frames']
    sc.frame_start=1
    sc.frame_end=n
    L.FRAMES=n
    L.LIGHT_SCALE=L.AMBIENT_SCALE=1.
    return n,[0.]*n,[],[[.5,.5,.55]]*n


def finish(name,a,b,grain,bump,rough,metal=0.,stretch=(1.,1.,1.)):
    mat=M('Bell / '+name,a,rough=rough,metal=metal)
    tree=mat.node_tree
    def node(name):return tree.nodes.new('ShaderNode'+name)
    out=tree.nodes['Principled BSDF']
    tex=node('TexCoord')
    mult=node('VectorMath')
    mult.operation='MULTIPLY'
    mult.inputs[1].default_value=stretch
    tree.links.new(tex.outputs['Object'],mult.inputs[0])
    noise=node('TexNoise')
    noise.inputs['Scale'].default_value=grain
    noise.inputs['Detail'].default_value=4.7
    noise.inputs['Roughness'].default_value=.674
    tree.links.new(mult.outputs[0],noise.inputs['Vector'])
    ramp=node('ValToRGB')
    one,two=ramp.color_ramp.elements
    one.position=.24
    one.color=(*a,1.)
    two.position=.74
    two.color=(*b,1.)
    tree.links.new(noise.outputs['Fac'],ramp.inputs[0])
    tree.links.new(ramp.outputs[0],out.inputs['Base Color'])
    relief=node('Bump')
    relief.inputs['Strength'].default_value=.48
    relief.inputs['Distance'].default_value=bump
    tree.links.new(noise.outputs['Fac'],relief.inputs['Height'])
    tree.links.new(relief.outputs['Normal'],out.inputs['Normal'])
    return mat


@lru_cache(None)
def typeface(file):
    return bpy.data.fonts.load(str(FONTS/(file+'.ttf')),check_existing=True)


def letter(text,at,point,mat,parent=None,rot=(90,0,0),face='OldStandard-Bold',raised=.00004):
    label=print_on('Type / '+text,text,at,point,mat,rot,parent)
    label.data.font=typeface(face)
    label.data.extrude=raised
    label.data.bevel_depth=raised*.3
    label.data.bevel_resolution=1
    return label


def stain():
    global pine,walnut,leather,lacquer,paper,manila,enamel,brass,bright,black,verdigris,iron,ink,oxide,red,dark,white
    pine=finish("Chestnut boards",(.054,.014,.007),(.276,.086,.033),17.,.0005,.444,0.,(1.,13.,14.))
    walnut=finish("Door",(.022,.008,.006),(.173,.065,.031),6.,.0006,.432,0.,(23.,12.,1.))
    leather=finish("Book",(.025,.014,.013),(.123,.039,.032),292.,.00026,.61)
    lacquer=finish("Coach red",(.09,.009,.004),(.346,.029,.014),37,.00038,.407,.26,(1.5,1.7,.5))
    paper=finish("Stationery",(.408,.311,.221),(.876,.754,.61),122,.00013,.83)
    manila=finish("First day cover",(.251,.129,.049),(.738,.543,.311),154,.00016,.79)
    enamel=finish("Bottle paint",(.012,.023,.023),(.036,.102,.092),82,.00012,.364,.19)
    brass=finish("Bronze lip",(.124,.047,.012),(.651,.334,.078),34.,.000067,.341,.807,(1.,1.,2.93))
    bright=finish("Polished plate",(.248,.114,.037),(.881,.582,.242),81.,.000044,.253,.778)
    black=finish("Japan black",(.003,.002,.001),(.043,.035,.035),133,.00019,.47,.319)
    verdigris=finish("Corners",(.034,.039,.024),(.09,.177,.147),162,.00017,.69,.42)
    iron=finish("Warded key",(.121,.128,.11),(.489,.473,.388),67.,.000112,.278,.718)
    ink=M("Bell / postmark",(.043,.031,.029))
    oxide=M("Bell / red stamp",(.29,.035,.009))
    red=M("Bell / string",(.312,.014,.012),rough=.786)
    dark=M("Bell / turned recess",(.005,.003,.002))
    white=M("Bell / lettering",(.868,.741,.479))


def plate(d,z,y,w,h,mat):
    box('Moulding',(w,d,h),(0.,y,z),mat,min(.004,d*.274))


def screw(x,y,z,r=.004):
    p=V((x,y,z))
    rod('Screw',p,p-V((0,.002,0)),r,bright,24)
    turn=RNG.uniform(-pi,pi)
    line=V((r*cos(turn),0,r*sin(turn)))*.92
    q=p-V((0,.00208,0))
    rod('Nick',q-line,q+line,r*.097,black)


def flap():
    # Positive Y runs inside the chute. The slot spans Z .127 to .219.
    for sign in (-1.,1.):
        box("Stile",(.323,.049,.812),(sign*.328,.021,.226),walnut,.002)
        for x,depth,w in ((.432,.017,.027),(.416,.011,.009),(.385,.008,.047),(.358,.011,.012)):
            box('Reed',(w,depth,.811),(sign*x,-depth*.5,.226),pine,.003)
    for z,h in ((.430,.425),(-.027,.310)):
        box('Rail',(.335,.049,h),(0,.021,z),walnut,.001)
    for sign in (-1.,1.):
        box('Outer stile',(.048,.022,.229),(sign*.189,-.014,.173),lacquer,.005)
        box('Flap mortise',(.019,.031,.134),(sign*.172,-.023,.173),brass,.003)
        for x in (.203,.209):
            rod('Gold seam',(x*sign,-.026,.069),(x*sign,-.026,.277),.001,bright)
        for z in (.081,.259):
            screw(.189*sign,-.0265,z,.005)
        screw(.175*sign,-.0385,.171,.004)
    for z,h in ((.097,.062),(.253,.071)):
        plate(.022,z,-.014,.333,h,lacquer)
    for z in (.066,.284):
        plate(.008,z,-.023,.422,.003,bright)
    plate(.014,.251,-.029,.269,.053,brass)
    plate(.004,.251,-.0365,.25,.043,black)
    for x in (-.116,.116):screw(x,-.039,.25)
    letter("PRIVATE",(0,-.039,.2498),.037,white,raised=.00031)
    plate(.016,.119,-.035,.34,.013,brass)
    plate(.012,.127,-.028,.339,.004,bright)
    plate(.026,.085,-.024,.22,.022,enamel)
    letter("Nº  6     /     BELL STREET",(0.,-.038,.084),.0146,white,face='IBMPlexMono-SemiBold')
    # The hinge and its stop are seen at close range.
    rod("Pin",(-.175,-.04,.221),(.175,-.04,.221),.004,black,24)
    for i in range(7):
        x=i*.046-.138
        rod('Hinge barrel',(x-.021,-.04,.221),(x+.021,-.04,.221),.007,bright if i%2 else brass,32)
    part=empty("Letter flap",(0.,-.04,.221))
    box("Tongue",(.327,.008,.088),(0.,0.,-.048),brass,.0024,parent=part)
    box("Shadow in the casting",(.313,.004,.075),(0.,-.004,-.049),black,.0019,parent=part)
    box("Raised panel",(.308,.003,.071),(0.,-.006,-.049),brass,.0015,parent=part)
    for z in (-.022,-.076):
        rod("Raised border",(-.146,-.008,z),(.146,-.008,z),.0013,bright,16,parent=part)
    letter("LETTERS",(.0,-.00796,-.05),.053,bright,part,raised=.0016)
    for sign in [-1.,1.]:
        for off,thickness in [(.014,.0014),(.011,.0011)]:
            ring("Stud",(.123*sign,-.008,-.049),off,thickness,bright,(0,-1,0),part,36)
        sphere("Stud",(.123*sign,-.009,-.049),.009,bright,(1,.49,1),part)
    # A weak spring catches. The final return has two distinct bounces.
    swings=[(1,3.),(8,18.),(18,40.),(30,48.),(43,36.),(57,43.),
            (75,42.),(103,61.),(119,60.),(146,58.),(161,60.),(195,53.),
            (204,51.),(212,71.),(219,88.),(222,91.),(229,75.),(244,69.),
            (310,71.),(384,76.),(410,78.),(422,77.),(424,74.),
            (428,39.),(430,.25),(432,12.),(435,.25),(437,4.1),(440,.25),(456,0.)]
    key(part,'rotation_euler',[(f,(-rad(a),0,0)) for f,a in swings])


def behind():
    # A weighted brass sash hides the reserve chute. Its dark line rises
    # under the second number plate just after Kit finishes answering.
    slider=empty("Inner sash")
    box("Brass sash",(.268,.008,.046),(0,.202,.148),brass,.002,parent=slider)
    box("Raised bead",(.261,.008,.041),(0,.196,.148),black,.002,parent=slider)
    box("Bronze line",(.264,.008,.002),(0,.192,.132),bright,.00041,parent=slider)
    letter("6",(.0,.191,.149),.041,white,slider)
    key(slider,'location',[(f,(0,0,z)) for f,z in
        [(1,0.),(174,0.),(184,.005),(189,.003),(200,.045),(202,.049),(207,.043),
         (215,.046),(228,.045),(382,.044),(393,.04),(395,.016),(397,0.),(400,.003),(405,0.)]])
    # A second door where the stairs should be. Beyond it the lamp is on.
    box("Plaster",(.81,.031,.76),(.0,.395,.12),enamel)
    for x in (-.254,-.223,.202,.237):
        box("Panel",(.017,.018,.73),(x,.37,.149),pine,.003)
    for z in (.124,.244):
        plate(.029,z,.372,.428,.036,walnut)
    plate(.027,.19,.35,.223,.086,black)
    plate(.023,.19,.335,.214,.08,brass)
    plate(.019,.19,.324,.203,.067,walnut)
    # From above the slider masks the panel when open. Leave the brass blank.
    for y in [.315,.322]:
        for x in (-.081,.081):
            screw(x,y,.19)
    for sign in (-1,1):
        box("Apron",(.037,.394,.65),(.298*sign,.199,.236),walnut)
        box("Guide",(.017,.21,.022),(.118*sign,.086,.138),black,.003)
    box("Chute",(.334,.341,.012),(.0,.141,.115),enamel,.003)
    box("Chute lining",(.334,.341,.006),(.0,.141,.123),brass,.001)
    box("Ledge",(.32,.092,.006),(0.,.016,.126),brass,.001)
    plate(.28,.383,.174,.398,.021,black)


def mail(label,where,ang,n,cord=False):
    parent=empty(label,where)
    parent.rotation_euler.z=rad(ang)
    for i in range(n):
        env=empty("Creased fold")
        env.parent=parent
        env.location=(RNG.uniform(-.003,.003),RNG.uniform(-.003,.003),i*.0021)
        env.rotation_euler.z=rad(RNG.uniform(-2.3,2.3))
        stock=paper if (i%2 or i==n-1) else manila
        edge=(.179,.097,.002)
        box('Envelope',edge,(0,0,.001),stock,.0004,parent=env)
        if i%3==2 and i<n-2:
            box('Edge printing',(.179,.031,.0003),(0,.02,.00198),ink,.0001,parent=env)
    box("Postage",(.019,.024,.00029),(.071,.027,.00218),oxide,.0001,parent=env)
    letter("2",(.071,.028,.00242),.015,paper,env,(0,0,0))
    for radius in (.011,.014):
        ring('Cancellation',(.063,.021,.00257),radius,.00034,ink,parent=env,facets=39)
    for y in (.016,.021,.026):
        wire('Cancellation',[(.014+.039*j/36,y+.0013*sin(tau*j/36),.00256) for j in range(37)],.00028,ink,env,False)
    letter(label,(-.009,-.006,.0021),.013,ink,env,(0,0,-3),'SpecialElite-Regular')
    if cord:
        for x in (-.047,.049):
            for w in [x-.001,x+.001]:
                pts=[(w,-.049,.0),(w,-.049,.0021*n+.001),(w,.049,.0021*n+.001),(w,.049,.0)]
                wire('Linen cord',pts,.00088,red,parent,False)
        wire('Cross tie',[(-.09,0.,0.),(-.09,0,.0021*n+.0019),(.09,0,.0021*n+.0019),(.09,0,0)],.00112,red,parent,False)
    return parent


def shelf():
    # A mail-sorter's oak tray. Letter edges curl upward with the draft.
    for i in range(5):
        y=-.043-i*.088
        box("Rubbed boards",(.94,.0875,.034),(.0,y,-.017),pine,.0009)
    for sign in (-1.,1.):
        box("Rail",(.023,.38,.077),(sign*.441,-.191,.008),walnut,.006)
        rod('Low bar',(sign*.417,-.345,.065),(sign*.417,-.021,.065),.005,bright)
    box("Quarter round",(.892,.027,.023),(.0,-.012,.009),walnut,.008)
    for x in [-.232,.232]:
        box("Name holder",(.098,.019,.031),(x,-.006,.038),brass,.002)
        box("Window",(.086,.008,.021),(x,-.014,.038),paper,.001)
        letter("E.  VALE" if x<0 else "K.  VALE",(x,-.0184,.0381),.0145,ink,face='SpecialElite-Regular')
    mail("Miss K. Vale\n6, Bell Street",(-.179,-.093,.001),-14,12,True)
    mail("C/O Mrs Vale",(.213,-.071,.001),6,4)
    mail("Second request",(.34,-.181,.001),-8,17,True)
    mail("Return unopened",(-.168,-.246,.001),11,2)
    rag=mail("Kit Vale\nNo 6, Bell Street",(.174,-.242,.0005),-19,1)
    key(rag,'location',[(f,(.174+dx,-.242+dy,.0005)) for f,dx,dy in
        [(1,0,0),(73,0,0),(113,.0005,-.0015),(191,.001,-.0019),(240,.0025,-.004),(408,.0026,-.004),
         (431,.0027,-.0041),(435,.0041,-.0072),(455,.0041,-.0072)]])
    for i in range(65):
        x=RNG.uniform(-.36,.36)
        y=RNG.uniform(-.39,-.039)
        length=RNG.uniform(.004,.024)
        rod("Old screw scratch",(x,y,.000016),(x+length,y+RNG.uniform(-.001,.001),.000022),
            RNG.uniform(.00004,.00014),RNG.choice((ink,brass,manila)),5)
    # A pair of old brass letter hooks and the end of a perished pull cord.
    for sign in (-1.,1.):
        x=sign*.273
        box("Bell plaque",(.051,.011,.082),(x,-.005,.178),enamel,.003)
        for z in (.147,.209):screw(x,-.012,z,.003)
        rod("Handle collar",(x,-.011,.179),(x,-.028,.179),.017,brass,34)
        rod("Porcelain button",(x,-.026,.179),(x,-.037,.179),.012,paper,23,.008)
        for r in (.022,.021):
            ring("Trim",(x,-.012,.179),r,.00057,bright,(0,-1,0),facets=36)
    wire('Wire',[(.274,-.011,.137),(.276,-.019,.091),(.323,-.03,.074),(.365,-.029,.105),(.366,-.029,.458)],.0028,black)


def entrance_key():
    # Key local coordinates: X across the slot, bow on the left. Key and fob
    # are caught together at first. The fob lags the tooth as it falls.
    root=empty("Bitted key")
    rod("Steel stem",(-.016,0,0),(.062,0,0),.0047,iron,32,parent=root)
    for x in [-.016,-.01,-.008,.022,.025,.028,.06]:
        rod("Shoulder",(x-.00098,0,0),(x+.00098,0,0),.0063,bright,36,parent=root)
    for x,length,width in ((.033,.016,.005),(.046,.011,.006),(.055,.015,.005)):
        box("Ward",(width,length,.006),(x,-length*.5,0),iron,.0007,parent=root)
    box("Bit",(.022,.01,.006),(.046,-.0075,.0),iron,.001,parent=root)
    for r,dep in ((.016,.0036),(.011,.0016)):
        ring("Bow",(-.031,0,0),r,dep,iron,parent=root,facets=54)
    for sign in (-1.,1.):
        ring("Bow cast",(-.029,sign*.0087,0),.0062,.00125,bright,parent=root,facets=36)
    # A narrow red return ticket attached by a through loop.
    tag=empty("Ivory and enamel fob")
    tag.parent=root
    tag.location=(-.045,.009,.0005)
    ring("Split ring",(-.047,.007,0),.007,.00078,bright,(0.,-.81,.59),root,32)
    box("Fob",(.043,.026,.005),(-.024,0,0),brass,.00235,parent=tag)
    box("Fob face",(.039,.023,.003),(-.024,0,.0018),lacquer,.00142,parent=tag)
    letter("6",(-.026,0,.00346),.027,white,tag,(0,0,0),'OldStandard-Bold',.00014)
    for side in (-1,1):
        sphere("Rivet",(-.024+side*.016,0,.0036),.00158,bright,(1.,1.,.43),tag)
    motion=[(1,.027,.256,.136,0.,0.,-4.),(198,.027,.256,.136,0.,0.,-4.),
       (207,.021,.066,.136,0.,0.,6.),(215,.003,.032,.136,0.,0.,-1.),
       (219,.004,.005,.136,0.,0.,-8.),(222,.006,-.022,.136,.0,0.,-6.),
       (225,.007,-.044,.13585,0.,0.,-8.)]
    # The bow leaves the lip just past 225. A ballistic descent, then a small
    # series of returns. Centres and first contact heights include the teeth.
    for j in range(1,6):
        t=(j-.46)/30.
        motion.append((225+j,.007-.055*t,-.044-.0159*j,.13585-4.905*t*t,7.3*j,4.7*j,-8.-4*j))
    motion.extend([(231,-.003,-.127,.019,24.,11.,-32.),(232,-.006,-.138,.014,16.,-4.,-37.),
        (233,-.005,-.149,.0225,12.,-7.,-43.),(234,-.003,-.16,.021,-3.,-8.,-41.),
        (235,-.001,-.167,.012,-12.,-3.,-38.),(236,.003,-.172,.0074,-8.,-1.,-35.),
        (237,.005,-.181,.011,4.,3.,-31.),(238,.007,-.186,.009,7.,1.,-28.),
        (239,.009,-.189,.00655,2.,0.,-26.),(241,.012,-.195,.0069,1.,0.,-23.),
        (245,.014,-.199,.0064,.0,.0,-21.),(456,.014,-.199,.0064,0.,0.,-21.)])
    key(root,'location',[(i,(x,y,z)) for i,x,y,z,*_ in motion])
    key(root,'rotation_euler',[(row[0],tuple(map(rad,row[4:]))) for row in motion])
    key(tag,'rotation_euler',[(f,(rad(a),rad(b),rad(c))) for f,a,b,c in [
        (1,0,0,6),(206,0,0,6),(220,0,0,-6),(225,0,0,-4),
        (228,5,8,-32),(231,-18,3,-38),(233,-21,3,-47),(235,9,10,-53),
        (236,8,3,-47),(238,-9,5,-42),(240,.0,-1.,-37.),(246,0.,0.,-29.),
        (350,0.,0.,-29.),(356,0.,.0,-21.),(363,0.,.0,-18.),(456,0.,0.,-18.)]])


    # Constrain the bit, fillets and both rings on every contact. Measure after
    # the parent and fob rotations have been composed, in shelf space.
    tag.location.z=-.0027
    bpy.context.view_layer.update()
    solids=[]
    graph=bpy.context.evaluated_depsgraph_get()
    for ob in root.children_recursive:
        if ob.type not in ('MESH','CURVE'):continue
        e=ob.evaluated_get(graph)
        mesh=e.to_mesh()
        solids.append((ob,[v.co.copy() for v in mesh.vertices]))
        e.to_mesh_clear()
    sc=bpy.context.scene
    for frame in [1,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,241,242,243,244,245,246,350,356,363,456]:
        sc.frame_set(frame)
        bpy.context.view_layer.update()
        if frame==1:continue
        low=min((ob.matrix_world@v).z for ob,verts in solids for v in verts)
        gap={230:.0,231:.0051,232:.0081,233:.0101,234:.0062,235:0.,236:.002,237:.0027,238:.0,239:.00052}.get(frame)
        if frame>=240:gap=0.
        if low<0. or gap is not None:
            root.location.z+=.00008+(gap or .0)-low
            root.keyframe_insert('location',frame=frame)
    sc.frame_set(1)


def reaching():
    # A kitchen light outside the camera throws the hand onto the table.
    # Its fingertips stop short of the key. The shadow reaches it first.
    palm=empty("Kit reaches")
    sphere("Hand beyond the lens",(.0,.0,0),.043,dark,(1.24,.967,.41),palm)
    rod("Cuff",(.017,0.,0.),(.131,-.008,.014),.036,walnut,18,.043,palm)
    for path in [
        [(.006,.028,0),(-.013,.048,-.003),(-.038,.062,-.011),(-.056,.07,-.022)],
        [(-.024,.025,0),(-.066,.034,-.001),(-.091,.04,-.01),(-.112,.044,-.02)],
        [(-.028,.008,0),(-.074,.008,0),(-.102,.006,-.007),(-.123,.005,-.021)],
        [(-.026,-.011,.0),(-.071,-.013,.0),(-.097,-.021,-.009),(-.115,-.03,-.022)],
        [(-.018,-.027,.0),(-.059,-.036,.0),(-.078,-.046,-.006),(-.093,-.054,-.02)]]:
        for i,(a,b) in enumerate(zip(path,path[1:])):
            a,b=[(x,1.1*y,(-x*.17+z*.36)) for x,y,z in (a,b)]
            radius=(.0099,.0085,.0076,.0067)
            rod("Finger",a,b,radius[i],dark,16,radius[i+1],palm)
            sphere("Joint",b,radius[i+1],dark,parent=palm)
    move=[(1,.692,-.183,.119,0.),(288,.524,-.188,.122,.0),
        (311,.398,-.203,.084,-.134),(324,.345,-.199,.074,-.064),
        (337,.32,-.201,.071,.018),(351,.284,-.209,.069,.017),
        (363,.291,-.213,.073,.005),(374,.299,-.211,.075,-.037),
        (386,.331,-.215,.068,-.083),(396,.44,-.192,.089,-.163),
        (408,.551,-.186,.15,-.08),(456,.65,-.19,.14,0.)]
    key(palm,'location',[(f,(x,y,z)) for f,x,y,z,_ in move])
    key(palm,'rotation_euler',[(f,(a*.6,0.,a)) for f,*_,a in move])


def sources():
    L.world((.181,.246,.333),.174)
    def light(name,p,lux,col,w,h,target,shadow=True):
        return aim(lamp(name,'AREA',p,col,lux,w,h,shadow=shadow),target)
    # Practical separation: blue daylight from the stairs, the yellow bulb
    # in Kit's room and a hot, almost horizontal streak through the slot.
    light("Key / hall window",(-.405,-.436,.437),3.35,(.34,.624,1.),.262,.546,(.07,-.03,.139))
    light("Bulb / pantry",(.464,-.257,.21),4.7,(1.,.496,.196),.009,.012,(-.053,-.041,.101))
    light("Breath on ceiling",(.017,-.85,.511),.702,(1.,.716,.468),.32,.36,(0.,0.,.181),False)
    light("Reflected shelf",(.031,-.34,.032),.184,(.927,.445,.203),.346,.041,(0.,0.,.19),False)
    bulb=light("Edie's stair light",(-.113,.12,.312),2.471,(1.,.553,.179),.21,.04,(0.,.303,.165))
    warm=light("Across the opening",(-.008,.076,.19),1.24,(1.,.547,.174),.154,.023,(0.,-.21,.017))
    back=light("Cold glint",(-.051,-.017,.412),1.04,(.63,.805,1.),.197,.056,(0.,-.161,.014))
    intensity(bulb,[(1,1.871),(56,.94),(84,1.03),(105,1.496),(192,1.71),
                    (215,.746),(237,1.153),(317,1.816),(330,.481),(399,1.481),(440,1.04)])
    intensity(warm,[(1,.074),(27,.879),(82,.854),(108,.612),(153,.82),(195,.45),(218,1.87),
                    (243,1.313),(293,1.12),(324,1.236),(336,.679),(361,.874),
                    (414,.973),(428,.532),(430,.0),(434,.092),(441,.0)])
    intensity(back,[(1,1.012),(283,1.157),(314,.821),(351,.312),(399,.34),(421,1.115)])
    # Fine chips of paint and lint, no billboard particles.
    for i in range(57):
        p=V((RNG.uniform(-.21,.224),RNG.uniform(-.22,-.039),RNG.uniform(.054,.294)))
        motion=V((RNG.uniform(-.019,.019),-.061,-.074))
        ob=sphere("Thread",p,RNG.uniform(.00009,.00032),RNG.choice([paper,manila,white]),(1.,1.38,.74))
        key(ob,'location',[(f,p+motion*min(1.,(f-1)/455.)+V((.002*sin(i+f*.017),.006*cos(i-f*.014),.002*sin(f*.043+i)))) for f in (1,205,253,456)])


def camera(scene):
    data=bpy.data.cameras.new("Old Panasonic")
    cam=bpy.data.objects.new('Bell Street / SP',data)
    L.col().objects.link(cam)
    scene.camera=cam
    data.sensor_width=36.
    data.clip_start=.012
    data.clip_end=12.
    data.dof.use_dof=True
    data.dof.aperture_fstop=6.3
    data.dof.aperture_blades=7
    data.dof.aperture_ratio=1.04
    # A late arrival at the lip. The operator nearly misses the fall and
    # tilts down more quickly than the focus motor can follow.
    moves=[
      (1,(.126,-.761,.294),(-.044,-.021,.111),34.,.718,-.041),
      (21,(.141,-.773,.265),(-.01,-.021,.131),37.,.733,.017),
      (64,(.118,-.714,.246),(.003,-.033,.158),44.,.697,.01),
      (83,(.1,-.71,.214),(.018,-.034,.175),45.,.689,-.019),
      (121,(.05,-.646,.181),(-.003,-.027,.176),62.,.668,-.006),
      (133,(.044,-.641,.149),(.0,.041,.151),75.,.838,.009),
      (155,(.031,-.612,.151),(.014,.032,.153),69.,.811,.023),
      (177,(.037,-.626,.223),(.015,-.045,.175),48.,.651,.007),
      (202,(.002,-.572,.257),(.007,-.016,.147),38.,.569,-.015),
      (220,(-.026,-.59,.233),(.004,-.044,.126),37.,.571,.009),
      (227,(-.034,-.596,.224),(.004,-.058,.113),36.,.524,.023),
      (233,(-.042,-.599,.231),(.004,-.057,.098),35.,.527,.037),
      (238,(-.053,-.593,.246),(.003,-.091,.059),35.,.514,.02),
      (244,(-.072,-.557,.286),(.01,-.162,-.003),35.,.559,-.012),
      (249,(-.088,-.565,.328),(.014,-.203,-.016),39.,.572,-.041),
      (260,(-.081,-.569,.341),(.003,-.197,.011),43.,.501,-.012),
      (281,(-.061,-.542,.35),(-.004,-.182,.003),50.,.501,.018),
      (315,(-.03,-.494,.334),(-.011,-.177,.007),64.,.453,.012),
      (342,(-.004,-.465,.321),(-.01,-.176,.013),66.,.431,-.006),
      (365,(-.014,-.472,.322),(-.016,-.168,.01),66.,.436,-.012),
      (398,(-.033,-.493,.337),(-.006,-.166,.014),56.,.453,-.023),
      (417,(-.061,-.52,.346),(-.003,-.146,.017),43.,.49,.007),
      (427,(-.067,-.562,.329),(.006,-.062,.092),36.,.632,.064),
      (439,(-.087,-.619,.261),(.01,-.031,.157),38.,.617,.001),
      (456,(-.12,-.687,.25),(.042,-.04,.169),34.,.637,-.069)]
    for f,p,t,l,d,a in moves:
        cam.location=p
        cam.rotation_euler=((V(t)-V(p)).to_track_quat("-Z","Y")@Quaternion((0,0,1),a)).to_euler()
        cam.keyframe_insert("location",frame=f)
        cam.keyframe_insert("rotation_euler",frame=f)
        data.lens=l
        data.keyframe_insert("lens",frame=f)
        data.dof.focus_distance=d
        data.dof.keyframe_insert("focus_distance",frame=f)
    # Mechanical shake is additional to the operator's blocking.
    for f in range(1,457,2):
        scene.frame_set(f)
        cam.delta_location=(.000741*sin(f*.411)+.00131*cos(f*.121),.00083*cos(f*.296),.00081*sin(f*.311))
        cam.delta_rotation_euler=(.00151*sin(f*.41),.00079*sin(f*.881),.0012*cos(f*.271))
        cam.keyframe_insert('delta_location',frame=f)
        cam.keyframe_insert('delta_rotation_euler',frame=f)
    scene.frame_set(1)


def direct(tid,s,scene,actors,n):
    stain()
    flap()
    behind()
    shelf()
    entrance_key()
    reaching()
    sources()
    camera(scene)

