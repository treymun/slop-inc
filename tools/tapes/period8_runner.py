"""Four incident films recorded along the supply traverse."""
from period8_tools import *
from period8_traverse import trench,S,slit,dust,conduit,board_sign
import period8_tunic as kit
from period8_weather import smoke
import random


def damp_skin(a,n):
    """Catch beads on the brow in the same hard light as the standpipe."""
    from mathutils.bvhtree import BVHTree
    rig=a['arm']
    head=next((o for o in rig.children if o.name.startswith("Portrait")),None)
    if head is None:
        return
    m=head.data.materials[0]=head.data.materials[0].copy()
    rough=m.node_tree.nodes.get("Principled BSDF").inputs["Roughness"]
    wet=m.node_tree.nodes.new('ShaderNodeTexNoise')
    wet.inputs["Scale"].default_value=26
    wet.inputs["Detail"].default_value=3
    wet.inputs["Roughness"].default_value=.518
    levels=m.node_tree.nodes.new('ShaderNodeMapRange')
    levels.inputs['From Min'].default_value=.381
    levels.inputs['From Max'].default_value=.632
    levels.inputs['To Min'].default_value=.243
    levels.inputs['To Max'].default_value=.58
    m.node_tree.links.new(wet.outputs[0],levels.inputs[0])
    m.node_tree.links.new(levels.outputs[0],rough)
    # Project the drops in costume rest coordinates. The moved face and
    # its droplets share the same upper skull weight.
    geom=BVHTree.FromPolygons([v.co*a['scale'] for v in head.data.vertices],
                              [list(p.vertices) for p in head.data.polygons])
    origin=rig.data.bones["Head"].head_local*a['scale']
    hook=bind(a,"Head","Sweating",origin)
    glass=L.mat("Sweat",(.122,.068,.037),rough=.137,spec=.631,metal=.064)
    rng=random.Random(216)
    for i in range(28):
        x=rng.uniform(-.052,.048)
        if i in (1,12):
            x=-.053 if i==1 else .052
        z=rng.uniform(.111,.145)
        height=.036 if i in (1,12) else rng.uniform(.002,.0065)
        width=.0029 if i in (1,12) else rng.uniform(.00068,.0019)
        bead=L.ball("Perspiration",width,(0,0,0),glass,2)
        bead.parent=hook
        f0=41+i*3
        for k in range(11):
            f=f0+4*k
            t=k/10
            p=origin+V((x+.0016*sin(8*t),-.288,z-height*t*t))
            loc,normal,_,_=geom.ray_cast(p,V((0,1,0)))
            if loc is None:
                bead.hide_render=True
                break
            key(bead,f,loc-origin+.136*width*normal,scale=(.81,.81,1.+.49*t*t))

def _prepare_dry(s):
    s.update(ambient_scale=.23,light_scale=.937,pos=[.1,.6,.041])
    s['set_opts'].update(sign=None,seed=208,sun=2.38,sky_light=146,depth=1.711,half=1.486,
         no_clutter=True,firestep=False,skin="sand",iron=False)
    s["fx"].pop("sweat")
    s['props']['swarm'].update(centers=[[.1,.58,1.58],[-.394,.374,.949]],count=16,radius=.318,size=.0031)
    actor(s,7,"pain",[(1,.26),(14,.41),(46,.69),(64,.867),(82,.51),(96,.97),(117,.81),(146,.607)],
        [(1,-.69,-.51),(19,.23,-.34),(48,.5,-.22),(72,-.41,-.21),(93,-.75,-.54),
         (119,.21,.29),(138,-.68,-.31)],[11,38,60,84,122],hat=False,
        gripL=[(1,.33),(27,.44),(61,.723),(89,.49),(112,.81),(139,.09)],
        gripR=[(1,.368),(21,.21),(47,.087),(66,.53),(94,.28),(137,.71)])
    bend(s,pose("Head","y",(1,-24),(26,-12),(64,-17),(92,-32),(116,-11),(146,-59)),
        pose("Head","x",(1,17),(32,2),(57,-7),(85,0),(106,1),(125,-13),(145,-4)),
        pose("Spine01","x",(1,6),(23,8),(44,1),(83,6),(123,-3),(144,3)),
        pose("Spine","y",(1,-6),(19,-21),(37,-9),(76,-3),(95,-17),(121,-16),(144,-3)))
    s['reach']=[dict(bone="RightForeArm",keys=[
        [1,[-.098,.479,.934],.87],[11,[-.202,.426,1.144],1.],[19,[-.246,.483,1.249],1.],
        [24,[-.184,.464,1.207],1.],[36,[-.133,.413,1.075],1.],[59,[-.136,.51,.947],.97],
        [109,[-.184,.518,.897],.91],[141,[-.134,.526,.883],.77]]),
        dict(bone="LeftForeArm",keys=[[1,[.294,.469,1.178],.24],[25,[.243,.396,1.357],.83],
            [45,[.19,.418,1.419],.92],[64,[.16,.482,1.472],.81],[87,[.131,.477,1.437],.842],
            [106,[.15,.472,1.404],.76],[129,[.193,.379,1.278],.764],[148,[.323,.389,1.132],.86]])]
    directions(s,"A depot camera checks the standpipe. His sleeve knocks an empty dipper and there is only one last drop.",
        [(1,'hot wind at the depot'),(8,'dry squeak from brass'),
         (18,'fingers catch the handle of an empty dipper'),(26,'tin knocks wood'),(35,'smaller tick'),
         (45,'a single drop'),(62,'cloth pulled hard at the neck'),(84,'insects near lens'),
         (117,'catch of breath'),(142,'unsteady foot')],wear=.91,dye='amber',edge_flare=1.21)


def _hydrant(n):
    steel=layered("Iron cistern",(.021,.019,.013),(.119,.091,.063),9,.019,.54,.5)
    bronze=layered("Green brass",(.088,.064,.027),(.421,.297,.121),8,.017,.46,.72)
    tin=layered("Mottled zinc",(.122,.112,.079),(.479,.467,.415),5,.007,.431,.413)
    wood=layered("Ebonised oak",(.014,.011,.008),(.132,.085,.042),4,.009,.88)
    board=pivot("Standpipe",(-.401,.581,0),4)
    for i in range(5):
        box("Boards",(.139,.098,1.572),(-.142*i,0,.788),wood,board,edge=.004)
        for z in (.479,1.478):
            prop(L.cyl("Fixing",.008,.006,(-.142*i,-.051,z),steel,12,(90,0,0)),board)
    for z in (.468,1.478):
        box("Bracing",(.684,.059,.12),(-.261,.059,z),wood,board)
    post=prop(pivot("Cold tap",(-.229,-.083,0)),board)
    prop(L.cyl("Feed",.041,1.246,(0,0,.623),steel,32),post)
    for z in (.27,.381,.955,1.167,1.24):
        prop(rolled(L.cyl("Collar",.059,.021,(0,0,z),bronze,28),.0034),post)
    prop(rope("Delivery",[(0,0,1.239),(0,-.011,1.264),(0,-.035,1.275),(0,-.181,1.275),
          (0,-.196,1.265),(0,-.212,1.242),(0,-.212,1.211)],bronze,.024),post)
    prop(L.cyl("Spigot",.028,.026,(0,-.212,1.213),bronze,22),post)
    prop(L.cyl("Mouth",.02,.004,(0,-.212,1.2),steel,22),post)
    prop(L.cyl("Valve",.023,.092,(0,-.106,1.309),bronze,24),post)
    prop(L.cyl("Handle",.011,.12,(0,-.106,1.357),steel,20,(0,90,0)),post)
    for x in (-.058,.058):
        prop(L.ball("Tee",.018,(x,-.106,1.357),bronze,2),post)
    wash=prop(pivot("Basin",(-.229,-.119,.786)),board)
    rings("Bucket",[(.073,.078,-.17),(.11,.117,-.053),(.121,.126,0),(.124,.127,.009),
          (.119,.122,.011),(.114,.118,-.008),(.076,.078,-.161),(.006,.006,-.161)],steel,wash)
    for j in range(2):
        prop(rope("Handle",[(.114*cos(t),-.073-.073*sin(t),-.042+j*.016)
              for t in (i*pi/17 for i in range(18))],bronze,.004),wash)
    liquid=L.mat("Last drop",(.29,.356,.376),rough=.083,metal=.338,emit=(.63,.671,.784),emit_strength=.37)
    drip=prop(L.ball("Bead",.0067,(0,-.212,1.19),liquid,3),post)
    for f in range(1,48):
        w=min(1,.204+f*.019)
        t=max(0,f-35)/30
        key(drip,f,(0,-.212,1.198-.008*w-4.905*t*t),scale=(w,w,1.6*w) if f<46 else .001)
    # Wire cup hangs free of the board on its sling. A ring scrapes the board twice.
    prop(rod("Peg",(.046,-.04,1.408),(.046,-.121,1.408),.008,bronze),board)
    line=prop(pivot("Dipper hook",(.046,-.1,1.408)),board)
    short=L.mat("Dipper tape",(.122,.066,.027),rough=.713)
    for j in (-1,1):
        box("Tape",(.017,.007,.118),(.019*j,0,-.053),short,line,(0,-15*j,0))
        prop(L.cyl("Stud",.005,.009,(.029*j,0,-.093),bronze,16,(90,0,0)),line)
    cup=prop(pivot("Empty dipper",(0,0,-.151)),line)
    rings("Tin",[(.004,.004,-.059),(.061,.06,-.057),(.065,.065,-.05),
            (.067,.066,.061),(.07,.069,.063),(.068,.067,.066),(.064,.064,.063),
            (.062,.061,-.048),(.056,.057,-.053),(.004,.004,-.053)],tin,cup)
    prop(rope("Dipper handle",[(.055,0,.041),(.082,0,.04),(.101,0,.023),
         (.101,0,-.019),(.091,0,-.036),(.059,0,-.039)],steel,.0056),cup)
    for f in range(1,n+1,2):
        key(line,f,angles=(-5-18*abs(damp(f,17,18,17)),3+24*damp(f,18,23,21),-9+13*damp(f,18,14,16)))


def _dry(s,scene,actors,n):
    a=actors['patient']
    kit.dress(a,False,True,True)
    half,end,h=trench(s,n,208,wire=False)
    _hydrant(n)
    # The strap cuts across the damp front of the shirt.
    strap=layered("Wicking strap",(.037,.033,.019),(.21,.174,.094),6,.014,.81)
    patch=bind(a,'Spine','Damp mark')
    skin("Shoulder strap",[[(-.162+t*.026+q*.04,-.128+.06*(t-.44)**2,1.347-.207*t)
         for q in (0.,.5,1.)] for t in (j/8 for j in range(9))],strap,patch)
    # A strip of canvas on the far rungs passes over the operator.
    cloth=layered("Canvas Sun",(.248,.187,.117),(.589,.523,.419),7,.011,.92)
    for j in range(5):
        box("Rung",(2.84,.086,.102),(0,1.249+j*.792,2.243),S.M_timber(),rot=(0,.061,3.3))
    sheet=skin("Shade",[[(-1.41+i*.141,.956+j*.179,2.18+.024*sin(1.97*i)-.224*sin(pi*i/20))
           for i in range(21)] for j in range(20)],cloth)
    sheet.modifiers.new("Seam","SOLIDIFY").thickness=.006
    for j in range(6):
        dust(2+j*22,(.114,.201,1.228),(.75,.436,.126),19,j,.274,35,11)
    panel((.686,1.314,1.874),(.14,.54,1.447),64,.487,(1,.83,.638))
    panel((-.77,-.277,1.822),(-.11,.44,1.236),22,.844,(1,.874,.696),False)
    scene.view_settings.exposure=-.42
    def thirsty(f):
        q=a['bp']['Head'][f-1]
        loc=value([(1,(-.383,-.619,1.353)),(22,(-.349,-.674,1.315)),(49,(-.37,-.758,1.329)),
                   (78,(-.392,-.94,1.489)),(124,(-.225,-.912,1.481)),(149,(-.16,-.992,1.423))],f)
        aim=value([(1,(-.448,.439,1.227)),(17,(-.386,.461,1.214)),(38,(-.458,.457,1.133)),
              (51,(-.317,.421,1.226)),(74,(.062,.642,1.439)),(105,(.072,.657,1.48)),(141,(-.062,.558,1.432))],f)
        return loc,aim,47,1.129,focus((-.447,.347,1.259),q,value([(1,0),(45,0),(65,.985)],f))
    operate(scene,n,thirsty,4.21,.68)


def _prepare_haze(s):
    s.update(pos=[0,5.4,.03],ambient_scale=.29,light_scale=.857)
    s['set_opts'].update(seed=134,half=1.071,depth=2.26,sign=None,shells=0,sun=.64,
        sky_light=78,no_clutter=True,iron=True,mist=dict(h=1.6,d=.083,c=(.691,.761,.516)))
    actor(s,5,"gasp",[(1,.23),(18,.41),(36,.66),(65,.47),(85,.69),(107,.683),
        (119,.564),(132,.667),(151,.731),(164,.582)],[(1,-.66,.27),(24,-.37,-.43),(49,.18,.04),
          (73,-.27,-.17),(98,.55,.25),(114,.74,-.413),(143,.67,-.59),(164,-.61,.07)],
        [17,43,66,91,128,147,165],hat=False,cut="short04",tight_collar=False,
        gripL=[(1,.36),(33,.55),(62,.94),(96,.66),(126,.074),(145,.083),(166,.113)],
        gripR=[(1,.41),(33,.69),(61,.49),(92,.76),(131,.09),(162,.61)])
    bend(s,pose("Head","x",(1,-6),(24,-4),(62,-7),(77,0),(103,-2),(131,-8),(157,-23),(170,-37)),
        pose("Head","y",(1,-27),(19,-15),(38,9),(68,-4),(84,-11),(102,21),(125,29),(141,21),(161,-15),(170,-23)),
        pose("Spine","z",(1,-3),(31,1),(96,-2),(128,6),(143,11),(167,0)))
    s["reach"]=[dict(bone="LeftForeArm",keys=[
       [104,[.26,.622,1.221],0],[113,[.429,.531,1.198],.716],
       [117,[.463,.493,1.173],.933],[120,[.503,.462,1.141],1.],
       [123,[.525,.439,1.016],1.],[126,[.526,.427,1.015],1.],
       [134,[.521,.39,1.015],1.],[141,[.511,.335,1.008],1.],
       [146,[.521,.308,1.009],1.],[155,[.521,.294,1.01],1.],[169,[.524,.268,1.011],1.]])]
    directions(s,"The operator is watching the wet rail when a man breaks through the drifting haze. He can run as far as the rail.",
        [(1,'water ticking on a wet rail'),(21,'sharp intake, wire hum far back'),
         (39,'boots beginning to strike hard'),(54,'heel catches a warped tread'),(68,'footfall carries out of haze'),
         (78,'telegraph line twangs'),(90,'heavy footfall'),(109,'missed step'),
         (123,'cuff slaps wet rail'),(143,'wheeze and a dragging sleeve'),(155,'creak under weight'),
         (164,'gasp')],dye='gas',wear=1.05)


def _haze(s,scene,actors,n):
    a=actors['patient']
    kit.dress(a,False,True,True,collar=.591)
    palm(a,"Left",[(102,0,(.31,-.83,-.28),(-1.,0,0)),(113,.75,(.41,-.86,-.18),(-1.,0,0)),
        (121,1,(.436,-.836,.051),(-1.,0,.227)),(133,1,(.41,-.826,.051),(-1.,0,.227)),
        (146,1,(.28,-.791,.041),(-1.,0,.101)),(170,1,(.184,-.762,.038),(-1.,0,.073))])
    from period8_weather import hazy_sky
    half,end,h=trench(s,n,134)
    hazy_sky()
    for ob in scene.objects:
        if ob.name.startswith(("Blasted trunk","Fracture","Broken limb")):
            ob.hide_render=True
    conduit(half,.911,4.482,1,1.66)
    board_sign("Signal board","sign_gas.png",(.766,1.437,1.779),(.411,.228),-31)
    # A single bead on the bright edge catches the eye.
    wet=layered("Soaked timber",(.011,.01,.006),(.149,.108,.063),6,.007,.416,.231)
    iron=L.mat("Spike",(.068,.057,.041),metal=.652,rough=.249)
    glass=L.mat("Gutter",(.308,.387,.363),rough=.167,metal=.35)
    for y in (-.237,.951):
        box("Rest",(.11,.085,.945),(.591,y,.476),wet,edge=.006)
        box("Strut",(.067,.094,.671),(.789,y,.627),wet,rot=(0,-32,0))
        box("Cap iron",(.142,.121,.021),(.58,y,.913),iron)
        prop(L.cyl("Joint",.019,.014,(.531,y,.827),iron,20,(0,90,0)))
    box("Stretcher rail",(.157,1.445,.064),(.597,.418,.937),wet,edge=.008)
    for i in range(22):
        p=(.522,.113+.147*sin(i*7.34),.973)
        L.ball("Prism",.007*(.3+.7*abs(cos(i*4.27))),p,glass,2,(1,.916,.57))
    droplet=L.ball("Water",.0059,(.512,-.013,.93),glass,2)
    for f in range(1,29):
        t=max(0,f-9)/30
        key(droplet,f,(.516,-.013,.916-4.91*t*t),scale=(1,1,1.314+1.045*t) if t<.42 else .001)
    taut=L.mat("Telegraph cord",(.029,.024,.017),rough=.531,metal=.123)
    wire=rope("Swinging cable",[(-1.02+2.04*t/30,2.85,2.281-.332*sin(t*pi/30)) for t in range(31)],taut,.008)
    for f in range(1,n+1,2):
        d=damp(f,76,18,23)
        key(wire,f,(0,.012*sin(.11*f)-.059*d,.014*cos(.211*f)+.17*d))
    # The mist moves across the run. The ground stays in view as support shifts.
    for j in range(4):
        smoke("Low loose haze",(.661,.752,.496),(-1.16,5.36-.799*j,.408+.173*cos(7*j)),(1.31,1.54,1.27),
             3.963,(3.08,-.711,.191),-22+j*25,119,j*1.117)
    for f,x,y in [(53,-.044,3.917),(66,.12,2.861),(80,.01,1.737),(91,.126,1.102),(117,.19,.498)]:
        dust(f,(x,y,.109),(.279,-.418,.021),11,f,.083,23,3)
    panel((-.43,6.71,2.44),(0,3.775,.571),187,1.003,(.901,1.,.691))
    panel((.938,1.482,2.063),(.03,.582,1.138),97,.713,(.881,.939,.608))
    panel((-.718,-.393,1.697),(.01,.416,1.059),19,.749,(.669,.783,.801),False)
    panel((-.419,3.711,1.472),(0,4.313,1.297),8,.802,(.867,.813,.647),False)
    scene.view_settings.exposure=-.239
    def observe(f):
        pos=value([(1,(.472,-.835,.988)),(21,(.301,-.891,1.02)),(51,(.267,-.989,1.112)),
          (92,(-.079,-1.211,1.197)),(129,(-.242,-1.231,1.257)),(159,(-.169,-1.129,1.127)),(169,(-.074,-1.023,1.063))],f)
        target=value([(1,(.033,3.173,1.031)),(42,(.043,3.384,1.079)),(86,(.045,1.678,1.164)),
              (111,(.037,.803,1.293)),(134,(.162,.479,1.252)),(157,(.13,.364,1.066)),(170,(.13,.327,1.109))],f)
        focus_y=value([(1,-.066),(8,.03),(23,5.138),(32,5.094),(51,3.863),
                         (74,2.337),(96,1.116),(133,.456),(150,.327),(170,.212)],f)
        return pos,target,38,1.132+.89*damp(f,122,21,16),(.143,focus_y,1.232)
    operate(scene,n,observe,3.34,.593)


def _prepare_snag(s):
    s.update(pos=[-.09,1.5,.023],light_scale=.914,ambient_scale=.29,sway=.0051)
    s["set_opts"].update(half=1.12,depth=1.794,iron=False,no_clutter=True,seed=45,
             sun=.51,sky_light=96,sign=None,shells=0,firestep=False)
    actor(s,3,"fear",[(1,.19),(21,.61),(31,.77),(55,.38),(76,.813),(94,.61),(110,.96),(127,.89)],
          [(1,-.76,-.077),(11,.52,-.32),(26,.04,.28),(41,.17,.14),(63,-.21,-.34),
           (79,.72,-.49),(96,.26,.045),(106,.57,-.48),(119,-.04,.038),(131,-.42,-.26)],
          [14,33,72,99,117],hat=True,hair=False,tight_collar=False,gripL=[(1,.47),(18,.616),(44,.23),(78,.59),
          (91,.54),(102,.14),(114,.31),(126,.67)],gripR=[(1,.44),(41,.26),(66,.63),(107,.31)])
    bend(s,pose("Head","y",(1,-31),(14,13),(29,-14),(56,6),(77,22),(97,21),(112,13),(128,-27)),
         pose("Head","x",(1,-7),(16,12),(27,-14),(47,-4),(64,-21),(75,-31),(86,-29),(98,-39),
             (112,-24),(122,-13),(137,-23)),
         pose("Spine01","x",(1,6),(19,10),(29,-1),(61,0),(97,-5),(115,-1),(133,13)),
         pose("LeftArm","x",(1,3),(19,12),(33,-6),(45,0)))
    s['reach']=[dict(bone='LeftForeArm',keys=[
        [82,[.381,-.249,1.239],0.],[95,[.319,-.681,1.319],.57],
        [104,[.302,-.944,1.303],.93],[111,[.226,-1.041,1.286],1.],
        [114,[.23,-1.143,1.279],.96],[119,[.243,-1.263,1.207],1.],
        [134,[.246,-.989,.959],.21]])]
    directions(s,"The patrol's last clean frames. The man drives the signal gate towards the operator on his last stumbling stride.",
        [(1,'twisted strands under strain'),(12,'turn of cloth'),(31,'lurch on wet wood'),
          (44,'sole lands heavily'),(64,'stumble'),(86,'a rattle in the catch'),
          (104,'operator backs into a loop'),(112,'forearm hits the gate'),
          (116,'signal flag slaps the lens housing'),(124,'crank drops and the picture tips'),
          (134,'wooden case skids')],dye='rose',wear=1.17,grab=116,burn=134)


def _snag(s,scene,actors,n):
    from period8_weather import hazy_sky
    a=actors["patient"]
    kit.dress(a,"cap",True,False,brace=True,collar=.681)
    knit(a,True)
    palm(a,"Left",[(96,0.,(-.1,-1.,0.),(-1.,0,0)),(107,.83,(-.218,-1.,.059),(-1.,0,0)),
        (111,1.,(-.11,-1.,.067),(-1.,0,0)),(114,1.,(-.143,-1.,.056),(-1.,0,0)),
        (119,.35,(.033,-1.,-.1),(-1.,0,0)),(126,.0,(.12,-.91,-.3),(-1.,0,0))])
    for ob in scene.objects:
        if ob.name.startswith("Officer's cap"):
            ob.delta_scale=(1.035,1.133,1.011)
            ob.location.y-=.015
        elif ob.name.startswith("Worsted collar"):
            ob.delta_scale=(.949,.946,.861)
        elif ob.name.startswith("puddle"):
            ob.hide_render=True
    half,end,h=trench(s,n,45)
    hazy_sky((.684,.461,.316),2.3,.124)
    conduit(half,.08,3.582,-1,1.35)
    slit(-1.072,2.917,1.826,11)
    timber=S.M_timber()
    gate=pivot("Swing bar",(.857,-1.125,0))
    iron=layered("Brass latch",(.052,.037,.014),(.491,.263,.092),7,.015,.37,.61)
    canvas=layered("Gate warning",(.061,.012,.007),(.391,.089,.063),5,.018,.896)
    web=layered("Faded webbing",(.181,.123,.067),(.522,.414,.263),7,.016,.918)
    box("Pillar",(.127,.174,1.667),(.962,-1.124,.826),timber)
    rod("Hinge",(.854,-1.125,.714),(.854,-1.125,1.341),.046,iron)
    for z in (1.206,.786):
        box("Gate end",(.689,.053,.103),(-.321,0,z),timber,gate,edge=.007)
        box("Strap iron",(.134,.072,.08),(-.062,0,z),iron,gate)
        prop(L.cyl("Pin",.012,.059,(-.597,0,z),iron,20,(90,0,0)),gate)
    box("Drop bar",(.093,.042,.437),(-.611,0,.993),timber,gate)
    box("Tie",(.054,.03,.611),(-.312,.011,1.),timber,gate,(0,-52,0))
    prop(rod("Flag staff",(-.532,-.033,1.11),(-.532,-.033,1.512),.012,iron),gate)
    rag=prop(pivot("Silk",(-.53,-.031,1.477)),gate)
    flag=skin("Rag",[[(-.461*i/24,.004*i*cos(.422*i+.27*j),-.021*j-.088*(i/24)**2+
          .01*sin(.38*i+.4*j)) for i in range(25)] for j in range(11)],canvas,rag)
    flag.modifiers.new("Hem","SOLIDIFY").thickness=.0019
    for i in range(4):
        box("Canvas stay",(.069,.046,.013),(-.582,0,1.247-i*.014),web,gate)
    buckle=prop(pivot("Loose end",(-.572,-.041,1.243)),gate)
    skin("Loose webbing",[[(-.007*k*cos(k*.63)+.022*j,.005*k*sin(k*.74)-.008,-.022*k)
        for j in (-1,1)] for k in range(15)],web,buckle)
    box("Weighted clasp",(.056,.009,.028),(.092,.0,-.313),iron,buckle)
    for f in range(1,n+1):
        angle=value([(1,1.8),(34,-.7),(78,1.8),(94,-.4),(111,0),(115,11),(121,57),(129,77),(136,62)],f)
        key(gate,f,angles=(0,0,angle))
        key(rag,f,angles=(17*sin(.14*f)-28*damp(f,112,17,12),-9+6*sin(.137*f),
             113+12*sin(.17*f)-value([(1,0),(99,0),(112,22),(116,104),(124,140),(130,106)],f)))
        key(buckle,f,angles=(.991*sin(.21*f)-44*damp(f,112,28,24),5.33*sin(.16*f),1.7))
    dust(63,(-.274,.235,.18),(-.38,-.277,-.087),17,43,.237)
    dust(114,(.171,-1.241,1.32),(-.21,-.326,-.36),19,26,.16,18,3)
    panel((-.357,2.337,2.111),(-.034,.414,1.449),139,.817,(1.,.636,.336))
    panel((.54,-1.431,1.896),(-.14,.622,1.289),26,.771,(.859,.745,.646),False)
    panel((-.741,-1.515,1.934),(-.04,-.634,1.326),17,.781,(.697,.763,.851),False)
    scene.camera.data.clip_start=.016
    def evade(f):
        p=value([(1,(-.314,-.937,1.32)),(41,(-.312,-.971,1.313)),(67,(-.232,-1.286,1.221)),
             (92,(-.162,-1.412,1.216)),(107,(-.086,-1.629,1.334)),(118,(.022,-1.679,1.314)),
             (128,(-.169,-1.784,.939)),(136,(-.328,-1.801,.324)),(140,(-.323,-1.781,.341))],f)
        aim=V(value([(1,(-.111,1.388,1.213)),(48,(-.089,.582,1.162)),(69,(-.14,.199,1.202)),
              (89,(-.041,-.24,1.246)),(104,(.117,-.492,1.296)),(113,(.108,-.716,1.276)),
              (124,(-.147,-.771,1.362)),(132,(-.618,-.233,.611)),(138,(-.609,-.488,.204))],f))
        roll=value([(1,1.),(66,-1.91),(91,4.1),(113,-1.),(121,-14.),(136,-72.),(140,-67.)],f)
        j=damp(f,117,12,14)
        return p,aim+V((.084*j,0,j*.091)),28,roll+8*j,focus(a['bp']['Head'][f-1],aim,
               value([(1,0),(112,.1),(125,.68),(140,1.)],f))
    operate(scene,n,evade,3.76,1.571)
    for f,e in [(1,-.123),(115,-.14),(128,-.331),(134,-.631),(140,-3.41)]:
        scene.view_settings.exposure=e
        scene.view_settings.keyframe_insert("exposure",frame=f)


ROLL={'sy_systemic_inf':(_prepare_snag,_snag),'sy_pulm_fibrosis':(_prepare_haze,_haze),'sy_sweating':(_prepare_dry,_dry)}

def knit(a,brown=False):
    """A doubled length of knitting under the pack straps. Give the lap
    a diagonal return so the two thicknesses read in grazing light."""
    for name in ("Field muffler","Upright collar"):
        ob=bpy.data.objects.get(name)
        if ob:
            ob.hide_render=True
    b=bind(a,"Spine","Roll",(-.004,-.017,1.372))
    wool=layered("Homespun",(.043,.027,.013) if brown else (.041,.047,.039),
           (.276,.185,.103) if brown else (.227,.209,.161),9,.004,.879,.0,.231)
    rib=layered("Worsted hem",(.037,.024,.01) if brown else (.037,.031,.019),
            (.167,.086,.039) if brown else (.147,.126,.097),17,.006,.821,.0,.134)
    def drape(p,angle,k):
        x,y,z=p
        # Falls down the sternum, rises at the back of the neck. Leave
        # a close dark ring of wool under the nape when he turns.
        wrinkle=.0016*sin(17*angle+12*z)+.0023*cos(9*angle-9*z)
        x+=cos(angle)*wrinkle
        y+=sin(angle)*wrinkle
        z+=.012*sin(angle)-.013*cos(angle)+.004*sin(4.*angle+.31*k)
        return x,y-.009,z
    profile=[(.086,.102,-.074),(.104,.125,-.061),(.111,.133,-.057),
           (.118,.134,-.047),(.115,.129,-.041),(.114,.124,-.037),
           (.119,.134,-.032),(.12,.139,-.027),(.116,.136,-.019),
           (.116,.13,-.017),(.114,.128,-.013),(.117,.129,-.007),
           (.118,.127,.0),(.113,.121,.009),(.101,.114,.011),
           (.103,.117,.017),(.106,.119,.021),(.103,.109,.029),
           (.093,.099,.034),(.083,.086,.039),(.071,.07,.041),
           (.061,.064,.038),(.052,.047,.036),(.043,.039,.011),(.043,.037,-.039)]
    cloth=rings("Doubled muffler",profile,wool,b,98,drape)
    sub=cloth.modifiers.new("Loop stitch","SUBSURF")
    sub.render_levels=1
    for k in (2,7,16):
        x,y,z=profile[k]
        prop(rope("Purl",[drape(((x+.0007)*cos(t),(y+.0008)*sin(t),z),t,k)
              for t in (j*tau/161. for j in range(162))],rib,.00121),b)
    # A narrow rib across the tucked end. Keep it on the outside of
    # the coat but behind both shoulder straps.
    rows=[]
    for j in range(25):
        t=j/24.
        x=-.086+.169*t
        z=-.041+.083*t
        rows.append([(x-.006*k,-.151+.063*(2.*t-1.)**2+.0021*k*k,
                 z+.011*k-.0051*sin(t*pi*3.)) for k in range(-2,3)])
    tab=skin("Crossed end",rows,wool,b)
    tab.modifiers.new("Double","SOLIDIFY").thickness=.0026
    prop(rope("Purl",[row[0] for row in rows],rib,.00181),b)

def underchin(a):
    # Fine penumbra from the jaw on the light knitted roll. The upper
    # torso shifts with a heavy pack and grazes the original shadow map.
    import numpy as np
    ob=next(o for o in a['arm'].children if o.name.startswith("Portrait"))
    mesh=ob.data
    arm=a["arm"]
    rest=arm.data.bones["Head"].head_local*a["scale"]
    xyz=np.array([v.co*a["scale"]-rest for v in mesh.vertices])
    back=np.clip((xyz[:,1]+.137)/.049,.0,1.)
    k=np.clip((.061-xyz[:,2])/.065,.0,1.)*back
    attr=mesh.attributes.new(name="Chin",type="FLOAT",domain="POINT")
    attr.data.foreach_set("value",k.astype(np.float32))
    mat=ob.active_material=ob.active_material.copy()
    tree=mat.node_tree
    dest=tree.nodes.get("Principled BSDF").inputs["Base Color"]
    src=dest.links[0].from_socket
    read=tree.nodes.new("ShaderNodeAttribute")
    read.attribute_name="Chin"
    mix=tree.nodes.new("ShaderNodeMixRGB")
    mix.blend_type="MULTIPLY"
    mix.inputs[2].default_value=(.439,.367,.311,1.)
    tree.links.new(read.outputs["Fac"],mix.inputs[0])
    tree.links.new(src,mix.inputs[1])
    tree.links.new(mix.outputs[0],dest)
def inner(a,summer=False,low=.0):
    """Close the inner turn of the scarf around the shirt neckband. The
    outer wool stays on the chest, the second turn goes with the nape."""
    from period8_serge import sew
    wool=layered("Drill" if summer else "Shepherd",
        (.19,.133,.073) if summer else (.047,.035,.021),
        (.47,.36,.19) if summer else (.209,.153,.093),23,.009,.771,.0,.107)
    tape=layered("Tape",(.067,.041,.029),(.247,.176,.134),16,.004,.763)
    profile=[(.071,.073,1.337),(.097,.109,1.368),(.102,.111,1.391),
             (.098,.109,1.399),(.096,.101,1.403),(.091,.092,1.411),
             (.087,.093,1.419),(.087,.089,1.423),(.083,.086,1.427),
             (.082,.097,1.437),(.079,.096,1.441),(.077,.091,1.446),
             (.064,.071,1.451),(.059,.064,1.444),(.047,.057,1.419)]
    rows=[]
    for i,(rx,ry,z) in enumerate(profile):
        row=[]
        for j in range(73):
            t=tau*j/73
            wave=.0023*cos(7*t+i*.34)+.0015*sin(13.*t-.17*i)
            rise=.009*sin(t)+.009*cos(t)+.0021*sin(7*t+.3*i)
            row.append((-.004+(rx+wave)*cos(t),-.031+(ry+wave)*sin(t),
                   z+rise+.008*sin(t)-.0073*max(.0,-sin(t))
                     -low*(.718-.381*sin(t))*min(1.,i/5.)))
        rows.append(row)
    ob=sew(a,"Under the scarf",rows,wool,True,
            [("Spine",1.367-.47*low),("neck",1.431-1.31*low),("Head",1.512-1.98*low)],.0014)
    ob.data.materials.append(tape)
    for face in ob.data.polygons:
        face.material_index=int(face.index//73 in (4,11))
    return ob
