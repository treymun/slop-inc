"""Dispatch riders, night watches and the edge of the signal post."""
from period8_tools import *
import period8_tunic as kit
from period8_traverse import trench,dust,slit,board_sign,conduit,S


def hurricane(loc,n,e=8,phase=0,jolt=0,scale=1):
    """Hanging storm lamp with a sprung bail, wire guard and breathing wick."""
    metal=layered("Oiled black tin",(.019,.014,.008),(.143,.092,.044),7,.015,.38,.59)
    alloy=L.mat("Solder",(.163,.111,.062),rough=.51,metal=.56)
    wick=L.mat("Gaslight",(.76,.51,.157),emit=(1,.32,.09),emit_strength=3.5)
    glass=L.mat("Lamp glass",(.29,.19,.08),rough=.163,alpha=.157)
    hang=pivot("Lantern eye",loc,-12)
    hang.scale=(scale,)*3
    body=prop(pivot("Fenestration",(0,0,-.291)),hang)
    for z,z1,r,r1 in [(-.12,-.106,.097,.096),(-.106,-.076,.096,.081),(-.076,-.059,.08,.052),
            (-.059,-.05,.054,.051),(-.05,-.034,.026,.02),(.11,.121,.099,.097),(.121,.149,.095,.042),
            (.146,.171,.048,.045),(.17,.18,.053,.05),(.18,.184,.049,.003)]:
        prop(rolled(L.cyl("Spun tin",r,z1-z,(0,0,(z1+z)*.5),metal,44,r2=r1),.0012),body)
    for z,r in [(-.106,.095),(-.076,.081),(.113,.096),(.153,.045)]:
        prop(L.cyl("Rolled joint",r+.002,.005,(0,0,z),alloy,44),body)
    for s in (-1,1):
        line=[(.071*s,0,-.085),(.088*s,0,-.077),(.106*s,0,-.048),(.106*s,0,.114),
              (.102*s,0,.136),(.089*s,0,.151),(.034*s,0,.159)]
        prop(rope("Oil riser",line,metal,.009),body)
        prop(L.cyl("Trunnion",.012,.026,(.106*s,0,.104),alloy,24,(90,0,0)),body)
        path=[(.106*s,0,.104),(.106*s,0,.2),(.086*s,0,.249),(.054*s,0,.28),(0,0,.291)]
        prop(rope("Bail",path,metal,.0035),body)
        for v in (-1,1):
            line=[(.078*cos(t),.078*sin(t)*s,.036+.058*cos(t)*v) for t in (j*pi/26 for j in range(27))]
            prop(rope("Guard",line,metal,.002),body)
    rings("Chimney",[(.047,.047,-.051),(.063,.063,-.038),(.069,.069,-.016),(.062,.062,.034),
          (.05,.05,.08),(.047,.047,.11)],glass,body,32)
    root=prop(pivot("Burner",(0,0,-.03)),body)
    flame=rings("Wavering flame",[(.004,.004,0),(.011,.009,.01),(.014,.019,.02),(.013,.013,.031),
        (.008,.008,.047),(.007,.005,.06),(.001,.001,.074)],wick,root,24,lambda p,r,i:(p[0]+.012*sin(i*1.2)*i/7.,p[1],p[2]))
    light=prop(L.light("Oil light","POINT",(.007,0,.022),(1,.52,.216),e,.037,shadow=False),body)
    for f in range(1,n+1,2):
        pulse=.067*sin(.35*f)+.082*sin(.141*f+phase)+.045*sin(.911*f)
        ring=0 if not jolt else damp(f,jolt,39,54)
        key(root,f,angles=(pulse*45,-12*ring+3*sin(.34*f),f*7),scale=(1,1,.93+2*pulse))
        key(hang,f,angles=(1.1*sin(.104*f+phase)+4.8*ring,2.5*sin(.129*f)+11*ring,-12))
        light.data.energy=e*(.89+pulse-.19*ring)
        light.data.keyframe_insert("energy",frame=f)
    return hang


def _prepare_watch(s):
    o=s["set_opts"]
    o.pop('lantern',None)
    o.update(half=1.,mist=dict(h=.86,d=.06,c=(.627,.479,.387)),no_clutter=True,
             sky_light=37,sun=.18,shells=0,sign=None,firestep=False,seed=74)
    s.update(pos=[.708,1.555,.036],yaw=-59,light_scale=.91,ambient_scale=.235)
    actor(s,9,"weak",[(1,.65),(38,.24),(59,.85),(76,.74),(103,.44),(142,.86),(165,1.)],
          [(1,-.79,-.49),(33,.78,.09),(59,-.48,-.15),(79,.12,-.55),(144,.08,-.93)],
          [19,57,95],gripR=[(1,.28),(51,.17),(82,.44),(157,.22)],hat=False,cut="short04",lids=[(112,.17),(141,.63),(158,.91),(180,.988)],
          gripL=[(1,.949),(42,.903),(58,.967),(65,.921),(69,.782),(72,.34),(75,.03),(103,.134),(136,.093),(164,.226)])
    bend(s,pose("Head","x",(1,1),(32,-31),(55,-21),(69,-7),(88,1),(142,5),(180,15)),
        pose("Head","y",(1,-9),(39,25),(54,16),(88,-12),(125,11),(165,19)),
        pose("Spine","x",(1,-3),(31,-12),(54,-9),(77,7),(107,1),(168,16)),
        pose("Spine02","z",(1,2),(45,6),(71,-4),(162,1)))
    s['reach']=[dict(bone="LeftForeArm",keys=[[1,[.547,1.152,.779],1.],[41,[.511,1.167,.854],1.],
        [60,[.501,1.153,.862],1.],[71,[.477,1.142,.746],1.],[89,[.531,1.154,.68],1.],
        [151,[.507,1.122,.643],1.],[180,[.524,1.124,.634],1.]]),
             dict(bone="RightForeArm",keys=[[1,[.382,1.631,.621],1.],[54,[.397,1.631,.635],1.],
                  [82,[.38,1.618,.624],1.],[136,[.378,1.667,.617],1.],[180,[.376,1.671,.607],1.]])]
    directions(s,'A watch camera moves past the lamp, following a dropped dispatch before returning to the bearer.',
      [(1,'crosswind on the flue'),(27,'uniform shifts against the bench'),(56,'cloth over brass'),
       (71,'canvas freed from the fingers'),(81,'dispatch pouch strikes planking'),(85,'buckle skips'),
       (108,'watch lamp ticks in the quiet'),(142,'a long sigh against the wood')],dye='amber',wear=.93)


def _watch(s,scene,actors,n):
    a=actors['patient']
    kit.dress(a,False,True)
    half,end,h=trench(s,n,74)
    wood=S.M_timber()
    for o in scene.objects:
        if o.name.startswith("helmet"):
            o.hide_render=True
    tint=layered("Worn scaffold",(.029,.019,.011),(.233,.16,.09),3,.03,.81)
    for j in range(10):
        y=.869+j*.124
        box("Platform backing",(.052,.117,.438),(.929,y,.218),tint,rot=(0,.6*sin(j),0))
    for y in (.924,2.068):
        box("Bench leg",(.128,.084,.461),(.703,y,.232),tint,rot=(0,2,0))
    box("Below the seat",(.163,1.41,.07),(.768,1.481,.456),tint)
    for y in (.848,1.023,1.201,1.381,1.56,1.74):
        box("Footboard",(.426,.168,.041),(.561,y,.027),wood,rot=(0,1.11,.6),edge=.005)
    box("Slatted bench",(.396,1.427,.02),(.768,1.481,.486),wood)
    for j in range(5):
        box("Lumber",(.044,1.445,.134),(.921,1.534,.581+j*.154),wood,rot=(0,-4,0))
    box("Lantern spar",(.54,.065,.041),(.876,.989,1.615),wood)
    hurricane((.719,.987,1.59),n,3.41,.6,81,.83)
    conduit(half,1.,3.9,1,1.364)
    canvas=layered("Dispatch",(.094,.068,.033),(.39,.251,.094),6,.011,.88)
    leather=L.mat("Dispatch leather",(.069,.034,.016),rough=.71)
    brass=L.mat("Tab brass",(.36,.221,.083),metal=.46,rough=.53)
    # The forefinger and thumb meet below a sprung lip in this position.
    # Use the measured centre of the grip inside the curled palm.
    forward=V((-.46947,-.88295,0.))
    thumb=V((-.88295,.46947,0.))
    palm(a,"Left",[(1,1.,forward,thumb),(56,1.,forward,thumb),
        (67,1.,forward,thumb),(72,1.,forward+V((0,0,-.22)),thumb),
        (80,.681,forward+V((0,0,-.711)),thumb),(109,.477,forward+V((0,0,-.82)),thumb),
        (163,.721,forward+V((0,0,-1.61)),thumb),(180,.82,forward+V((0,0,-2.)),thumb)])
    bag=pivot("Half empty case",(0,0,0))
    box("Wallet",(.16,.053,.118),(0,0,-.06),canvas,bag,edge=.018)
    box("Lid",(.162,.018,.058),(0,-.024,-.031),leather,bag,edge=.007)
    box("Tab",(.026,.013,.068),(0,-.036,-.051),leather,bag)
    box("Latch",(.034,.012,.026),(0,-.045,-.074),brass,bag)
    for j in (-1,1):
        box("Envelope",(.125,.009,.099),(0,j*.007,-.046),L.mat("Dispatch paper",(.667,.573,.395)),bag)
    stitch=L.mat("Bleached hemp",(.477,.348,.149),rough=.889)
    for j in (-1,1):
        box("Riser",(.019,.041,.011),(j*.065,0,.002),leather,bag,edge=.004)
        prop(L.cyl("Hook",.009,.006,(j*.065,-.022,.006),brass,12,(90,0,0)),bag)
        line=[(j*.076,-.032,-.008),(j*.076,-.032,-.052),(j*.016,-.032,-.052)]
        prop(rope("Edge braid",line,stitch,.0011),bag)
        for h in range(8):
            x=j*(.066-.007*h)
            prop(rod("Stitch",(x,-.029,-.111),(x+.003,-.029,-.111),.00084,stitch),bag)
    prop(L.cyl("Clasp",.007,.009,(0,-.053,-.073),leather,16,(90,0,0)),bag)
    prop(L.cyl("Wax stamp",.013,.004,(-.047,-.034,-.026),L.mat("Seal wax",(.214,.036,.017),rough=.61),20,(90,0,0)),bag)
    prop(rod("Fold",(.051,.002,.001),(.069,.002,.017),.0038,L.mat("Dispatch paper")),bag)
    strap=prop(pivot("Soft handle",(0,0,0)),bag)
    handle=[(-.065,0,.002),(-.061,0,.031),(-.053,0,.043),(.053,0,.043),(.061,0,.031),(.065,0,.002)]
    prop(rope("Handle",handle,leather,.009),strap)
    prop(rod("Leather wrap",(-.046,0,.043),(.046,0,.043),.013,leather),strap)
    for f in (1,71,76,80,82,85,89,99):
        sag=value([(1,0),(70,0),(76,-13),(80,17),(82,-39),(85,-11),(91,-26),(100,-21)],f)
        key(strap,f,angles=(sag,0,0))
    def pickup(f):
        return a['bp']['LeftHand'][f-1]+.095*forward-V((0,0,.086))
    p0=pickup(71)
    for f in range(1,n+1):
        if f<71:
            key(bag,f,pickup(f),(3.2*sin(f*.14),1.3*sin(.19*f),-28))
        else:
            t=(f-71)/30
            if f<=81:
                xyz=p0+V((-.205*t,-.093*t,-.253*t-4.905*t*t))
                xyz.z=max(.082+(.076*cos(t*4.71)),xyz.z)
            else:
                xyz=p0+V((-.068-.022*min(1,(f-81)/8),-.031,0))
                xyz.z=.08+.043*abs(damp(f,81,10,4))
            key(bag,f,xyz,(-90*min(1,t*3)-24*damp(f,81,9,5),3*damp(f,81,13,9),-28+11*min(1,t*3)))
    dust(80,(.301,1.088,.12),(-.15,-.18,.02),11,5,.33,19,4)
    dust(86,(.226,1.272,.096),(-.079,-.113,.032),13,8,.091,12,3)
    panel((-.69,2.226,1.717),(.51,1.447,.945),42,.576,(.58,.68,.91))
    panel((.341,.944,1.19),(.641,1.426,1.058),3.1,.302,(1.,.547,.231),False)
    def follow(f):
        pos=value([(1,(-.261,.134,1.104)),(43,(-.47,.374,1.025)),(85,(-.652,.173,.785)),(141,(-.43,.507,.891)),(180,(-.379,.526,.88))],f)
        aim=value([(1,(.601,1.283,.993)),(47,(.572,1.46,.914)),(68,(.462,1.428,.821)),
                (84,(.347,1.15,.31)),(99,(.347,1.15,.31)),(141,(.513,1.502,.833)),(176,(.473,1.47,.89))],f)
        rack=value([(1,(.754,1.,1.341)),(31,(.547,1.475,1.034)),(65,(.52,1.381,.92)),(88,(.29,1.163,.08)),
                (100,(.29,1.163,.08)),(126,(.548,1.486,1.107)),(162,(.575,1.497,1.102))],f)
        return pos,aim,39,.714+damp(f,81,25,6),rack
    operate(scene,n,follow,3.5,.445)


def _prepare_heat(s):
    s.update(inplace=.209,pos=[-.061,5.61,.051],ambient_scale=.417,light_scale=.938)
    o=s['set_opts']
    o.update(half=1.373,depth=1.64,sky_light=178,sun=4.32,sky_e=1.55,length=6.41,
             seed=137,sign=None,firestep=False,no_clutter=True)
    s['fx']['sweat'].update(every=7)
    s['props']['swarm'].update(count=12,size=.00287)
    actor(s,0,'gasp',[(1,.34),(27,.71),(50,.39),(81,.62),(101,.451),(116,.574),(141,.481),(160,.236)],
          [(1,.17,.41),(26,-.13,.77),(53,.11,.19),(82,-.16,-.23),(115,.3,-.41),(155,.63,.58)],
          [19,28,56,62,94,127],hat=False,cut="short04",
          gripL=[(1,.4),(54,.11),(102,.43),(119,.23),(159,.19)],
          gripR=[(1,.3),(41,.23),(49,.089),(63,.08),(82,.42),(114,.33),(144,.16)])
    bend(s,pose("Head","y",(1,11),(21,-14),(45,-23),(72,-11),(99,15),(131,10),(154,25)),
         pose("Head","x",(1,-4),(29,-13),(52,-18),(83,-13),(117,-12),(133,1),(158,-47)),
         pose("Spine","x",(1,0),(43,-3),(72,-4),(127,5),(159,-8)))
    def near(f,x,y,z,p):
        return [f,dict(bone="Head",off=[x,y,z]),p]
    s['reach']=[dict(bone="RightForeArm",keys=[near(1,-.293,-.223,-.38,0),
        near(24,-.34,-.24,-.17,.04),near(39,-.262,-.228,.025,.94),
        near(52,-.163,-.197,.121,1.),near(64,-.171,-.197,.133,1.),
        near(75,-.196,-.193,.016,.72),near(91,-.318,-.215,-.36,0)]),
        dict(bone="LeftForeArm",keys=[near(1,.27,-.196,-.326,0),near(36,.302,-.193,-.441,.25),
            near(54,.239,-.216,-.464,.96),near(69,.286,-.17,-.51,.78),near(95,.286,-.17,-.57,0),
            [119,[.152,1.183,.718],1.],[128,[.143,1.189,.719],1.],
            [143,[.141,1.201,.719],1.],[160,[.141,1.198,.716],1.]])]
    directions(s,'A desert dispatch camera steps into the mouth of a torn shelter and compensates late for the white sky.',
        [(1,'wind fretting a loose tent corner'),(23,'heavy heel on sun-baked wood'),
         (47,'sleeve comes up against the glare'),(64,'flies close to operator'),(82,'brass fastener on awning flaps'),
         (101,'last step scuffs sand'),(119,'knees bend and cloth tightens'),(145,'laboured breath')],dye='sepia',wear=1.06,edge_flare=1.16)


def _heat(s,scene,actors,n):
    a=actors['patient']
    from period8_runner import knit,inner
    s['collar_bone']='Spine'
    s['acting']['tight_collar']=False
    kit.dress(a,False,True,True,brace=True,collar=.693)
    knit(a,True)
    inner(a,True,.019)
    # Deflect the glare with the back of the fingers. The carrier turns
    # his wrist deliberately before the brim crosses his line of sight.
    palm(a,"Right",[(29,0.,(.59,-.12,.77),(.23,.91,-.11)),
                    (41,.71,(.67,-.29,.632),(.33,.87,-.031)),
                    (49,1.,(.893,-.187,.396),(.316,.9,-.12)),
                    (57,1.,(.934,-.184,.304),(.181,.929,-.171)),
                    (66,1.,(.941,-.102,.174),(.202,.899,-.291)),
                    (77,.71,(.721,-.401,-.317),(.113,.751,-.581)),
                    (91,0.,(.592,-.478,-.641),(.151,.761,-.632))])
    palm(a,"Left",[(106,0.,(-.13,-.33,-.917),(-.91,.109,.184)),
                   (119,1.,(-.212,-.379,-.909),(-.931,.143,.16)),
                   (n,1.,(-.243,-.388,-.914),(-.919,.176,.19))])
    for ob in scene.objects:
        if ob.name.startswith('Worsted collar'):
            ob.delta_scale=(.893,.892,.811)
            ob.delta_location.z-=.015
    half,end,h=trench(s,n,137,wire=False)
    wood=S.M_timber()
    cotton=layered("Bleached ticking",(.371,.231,.098),(.76,.654,.431),3,.025,.93,0,.22)
    iron=L.mat("Iron loop",(.029,.019,.011),rough=.46,metal=.5)
    for o in list(scene.objects):
        if o.name.startswith("pt_sweat"):
            o.delta_scale=(.347,.408,.347)
    # The operator is in the full shade of the awning. A free edge and a
    # torn narrow strip catch the wind. Rough lines cast the moving shadow.
    for side in (-1,1):
        for y in (-.829,1.208):
            box("Shade post",(.093,.081,2.28),(.956*side,y,1.14),wood,rot=(0,side,0),edge=.008)
        box("Shade rail",(.085,2.222,.087),(.961*side,.194,2.275),wood,edge=.008)
    def canopy(t,r,phase=0):
        x=1.91*t-.954
        y=-.89+r*2.219+.084*sin(t*24)*r
        z=2.26-.251*sin(t*pi)+.026*sin(r*24+phase)*sin(t*pi)+.009*sin(31*t)
        return x,y,z
    shade=skin("Canvas shelter",[[canopy(i/32,k/21) for i in range(33)] for k in range(22)],cotton)
    shade.modifiers.new("Canvas edge","SOLIDIFY").thickness=.005
    for i in (2,3,4,5,8,11,12,17,22,26,28):
        x,y,z=canopy(i/32,1)
        tassel=prop(pivot("Torn edge",(x,y,z)))
        w=.058 if i%3 else .041
        length=.114+.146*abs(sin(i*4))
        skin("Fray",[[(-w/2,.018*sin(k),-length*k/6),(w/2,.013*sin(k),-length*k/6)] for k in range(7)],cotton,tassel)
        for f in range(1,n+1,3):
            key(tassel,f,angles=(21+24*sin(i*.33+f*.28),-9+21*sin(i+.166*f),12))
    for j in range(4):
        y=1.54+j*.22
        rope("Shade lines",[(-1.33+2.66*i/22,y+.11*sin(i*.3),2.06+j*.102-.12*sin(i*pi/22)) for i in range(23)],iron,.009 if j!=3 else .021)
    for i in range(4):
        dust(3+i*39,(-.43,2.6-.394*i,1.123),(.83,-.47,-.318),23,23+i,.289,51,30)
    S.mist((-1.3,1.5,2.381,6.946,.031,2.851),.025,(.911,.705,.448))
    panel((.141,3.759,2.07),(.031,1.538,1.321),272,.445,(1,.78,.5))
    panel((-.831,.973,1.652),(.035,1.89,1.198),52,.912,(1,.76,.54),False)
    sun=bpy.data.objects.get("sun")
    if sun:
        sun.rotation_euler=V((.17,-.89,-1.43)).to_track_quat("-Z","Y").to_euler()
    for f,e in ((1,.07),(18,.11),(37,-.49),(79,-.59),(128,-.38),(154,-.26)):
        scene.view_settings.exposure=e
        scene.view_settings.keyframe_insert("exposure",frame=f)
    def retreat(f):
        source=value([(1,(-.38,.084,1.386)),(51,(-.271,.056,1.212)),(82,(-.146,.026,1.169)),
                (118,(-.352,-.264,1.033)),(159,(-.36,-.272,.892))],f)
        head=a['bp']['Head'][f-1]
        look=value([(1,(0,3.28,1.251)),(54,(-.118,1.723,1.278)),(88,(-.061,1.476,1.348)),
                    (106,(0,1.223,1.323)),(133,(-.019,1.03,1.077)),(160,(0,1.08,1.097))],f)
        return source,look,31,1.71-.87*sin(f*.044),head
    operate(scene,n,retreat,4.28,.916)


def _prepare_look(s):
    s.update(light_scale=.92,ambient_scale=.221)
    o=s["set_opts"]
    o.pop("lantern",None)
    o.update(half=1.23,depth=1.931,seed=84,flare_at=28,flare_e=2026,flare_y=6.1,flare_z=7.,
             flare_x=-.27,moon=.36,shells=0,firestep=False,sign=None,
             mist=dict(h=1.28,d=.079,c=(.439,.517,.663)))
    actor(s,10,"fear",[(1,.18),(27,.45),(41,.78),(75,.49),(119,.74),(141,.86),(162,1.),(173,.77)],
          [(1,-.5,.03),(21,.11,.36),(29,-1,.14),(54,-.75,.16),(78,.57,.142),(109,.79,-.3),
           (124,-.89,.18),(147,.79,.25),(159,.79,-.32),(168,-.77,.18)],
          [16,30,83,136,161],hat=True,hair=False)
    bend(s,pose("Head","x",(1,-11),(26,-18),(52,-22),(81,-27),(126,-11),(149,-21),(170,-17)),
         pose("Head","y",(1,1),(21,-11),(39,7),(74,2),(121,-14),(149,11),(175,42)))
    # A man appears behind the watched one, traverses the slit and is gone.
    # He remains off-camera before and after the lamp is unmasked.
    rear=dict(pos=[-1.35,8.081,.04],yaw=86,
        clips=[dict(clip="walking_man",src="../meshy/soldier_walking.glb",**{"from":.8,"to":25.6},loops=5,speed=.71)],
        path=[[1,[0,0,0]],[31,[0,0,0]],[105,[2.719,-.083,0]],[175,[2.719,-.083,0]]],path_linear=True,
        show=[[0,0],[28,1],[105,0]])
    actor(rear,7,'still',[(1,1)],[(1,-.05,.01)],hat=True)
    s["extras"]=[rear]
    directions(s,'A sentry works back along the trench, turning at a far latch. The observer checks the opening and almost loses him.',
        [(1,'soft wet steps on planks'),(26,'flare ignition and latch spring'),(43,'rear gate knocks'),
         (63,'a second set of quicker steps crosses the opening'),(89,'latch drops'),
         (112,'cloth turns against webbing'),(139,'boots scramble close'),
         (162,'camera shoulder strikes wall'),(171,'a breath and torn tail')],dye='night',wear=1.04,burn=171,grab=162)


def _look(s,scene,actors,n):
    a=actors['patient']
    kit.dress(a,'steel',True,False,-7)
    kit.dress(actors['extra0'],'cap',False)
    half,end,h=trench(s,n,84)
    timber=S.M_timber()
    iron=L.mat("Rusted hinge",(.081,.058,.041),metal=.77,rough=.408)
    for side in (-1,1):
        x=side*.9
        for j in range(4):
            box("Far gate",(.231,.12,1.971+.016*j),(x+.217*(j-1.5),7.337,.976),timber)
    gate=pivot("Unlatched",(-.459,7.25,0))
    for j in range(6):
        box("Gate spar",(.149,.089,1.767),(.071+.151*j,0,.89),timber,gate,rot=(0,.436*sin(j),0))
    for z in (.31,1.238):
        box("Cross rail",(.872,.063,.104),(.45,-.075,z),timber,gate)
        box("Hinge plate",(.31,.018,.046),(.137,-.116,z),iron,gate)
    box("Latch",(.247,.037,.036),(.819,-.116,1.238),iron,gate)
    for f,angle in [(1,0),(27,0),(33,-18),(43,-86),(56,-92),(71,-81),(88,0),(93,-8),(108,-2),(175,0)]:
        key(gate,f,angles=(0,0,angle))
    hurricane((-.696,7.157,1.789),n,5.6,1.5,87,1.075)
    panel((.391,7.618,1.832),(-.214,8.014,1.483),4.67,.471,(1.,.731,.493),False)
    panel((.14,8.871,1.81),(0,7.228,1.066),72,.83,(.93,.84,.66))
    panel((.772,4.87,2.42),(.11,3.719,1.18),58,.514,(.63,.746,1.))
    panel((-.558,2.031,1.357),(.117,3.381,1.452),27,.671,(.67,.728,1.),False)
    panel((-.658,4.33,1.518),(.281,6.114,1.411),17,.521,(.751,.773,.912),False)
    # The camera peeks from the opposite side of a local bank of battens.
    slit(-1.16,2.74,1.85,-7)
    conduit(half,2.353,4.62,-1,1.576)
    dust(27,(-.272,6.421,1.776),(.4,-.21,-.97),13,1,.41,56)
    dust(161,(-.53,2.74,1.73),(.283,-.23,-.267),16,15,.32,17)
    def follow(f):
        c=value([(1,(-.662,2.104,1.416)),(24,(-.458,2.078,1.391)),
                 (54,(-.644,2.19,1.403)),(89,(-.619,2.146,1.451)),(132,(-.371,2.062,1.413)),
                 (158,(-.119,2.126,1.358)),(166,(-.34,1.982,1.219)),(175,(-.317,1.841,1.229))],f)
        head=a['bp']['Head'][f-1]
        glance=value([(1,.08),(26,.11),(49,.98),(72,.97),(95,.11),(121,.1),(130,.06),(158,0),(175,0)],f)
        aim=focus(head-V((0,0,.158)),(-.123,7.033,1.36),glance)
        jolt=damp(f,161,12,11)
        return c,aim+V((jolt*.17,.0,.09*jolt)),49,-.91+jolt*7.14,focus(head,(0,7.712,1.49),glance)
    operate(scene,n,follow,3.,.91)


ROLL={'sy_paranoia':(_prepare_look,_look),'ab_heat':(_prepare_heat,_heat),'sy_anaemia':(_prepare_watch,_watch)}

