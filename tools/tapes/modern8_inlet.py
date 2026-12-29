"""Mallacoota in morning darkness. A couple at the tide line, watching
their luggage and the last boats across the inlet. One hand on an upper
arm, a bit of scorched paper, a gust and a point toward a signal."""
from modern8_bed import *
from modern8_stands import gallery,spectator,ensemble


def prepare(tid,s):
    slate(s,"phone","Ash drifts across two people sheltering beside their luggage. A gust, a hand on the sleeve and a signal across the inlet in the red morning.",
       [(1,"stripped wind, wave wash, a zipper pulled"),(6,"hot paper scuffs the canvas"),
        (15,"distant low flame roar, someone coughs"),(23,"gust swats fabric"),
        (37,"two heavy breaths, she holds her mask"),(48,"hasty words through a face cover"),
        (54,"ash brushes coat, close"),(57,"look out there, muffled"),
        (71,"footsteps in sand"),(84,"rattle of a boatswain's chain"),(94,"horn from across jetty"),
        (111,"brief radio squeal"),(123,"wave runs back"),(136,"a crack from trees and another gust")])
    o=gallery(s,1)
    o.update(water_emit=None,glow=.527,sun=.93,amb=.276,fog=.00107,fog_e=.000216,
        fire_s=3.12,plume_d=.00141,plume_glow_s=.214,ember_s=.733,n_embers=133,glow_pow=3,
        n_crowd=81,sun_col=(.931,.046,.011),glow_col=(.916,.081,.017),
        sky_stops=[(.0,(2.931,.42,.063)),(.063,(1.437,.152,.012)),(.103,(.62,.061,.014)),
            (.267,(.169,.011,.007)),(.56,(.031,.006,.007)),(1.,(.01,.003,.006))])
    s.update(fx={},props={},pos=(.136,-2.214,.0),yaw=227.,ambient_scale=.769,light_scale=.936)
    s["scan8"].update(flare=83,handset=62,wear=.633,pickup=1.163)
    b=s["extras"][0]
    b.update(pos=(-.661,-2.267,.0),yaw=119.)
    act(s,10,"fear",[(1,.334),(12,.271),(21,.414),(33,.863),(42,.714),(54,.541),(69,.312),(121,.573)],
        [(1,-.116,-.54),(21,.331,-.091),(35,.241,-.218),(56,-.327,.051),(74,-.147,.134)],
        shirt="canvas",lived=True,tuck=True,cut="short01",gripR=[(1,.512),(31,.889),(51,.167),(72,.164)],
        gripL=[(1,.39),(31,.237),(44,.399),(61,.374),(74,.527),(114,.483)],
        blink=[4,19,26,32,39,47,59,71,79,99])
    pose(s,"Head","x",[(1,13),(17,21),(25,32),(37,21),(51,13),(66,-2),(77,11),(105,6)])
    pose(s,"Head","y",[(1,29),(17,9),(25,36),(43,26),(55,-2),(63,-21),(85,-16)])
    pose(s,"Spine","x",[(1,3),(22,7),(27,17),(42,11),(56,3),(69,6)])
    act(b,13,"pain",[(1,.261),(17,.431),(23,.78),(31,.984),(43,.471),(61,.691),(83,.331)],
        [(1,.419,-.477),(14,.311,-.19),(28,-.051,-.344),(52,-.321,.321),(66,-.091,.214)],
        blink=[9,16,24,28,34,42,53,68],cut="ponytail01",outfit="zipper",dye=4,
        gripL=[(1,.337),(16,.593),(28,.517),(56,.34),(79,.226)],
        gripR=[(1,.713),(26,.916),(46,.807),(69,.841)])
    pose(b,"Head","x",[(1,13),(18,11),(28,37),(42,16),(57,3),(69,-2)])
    pose(b,"Head","y",[(1,-8),(21,-17),(27,-24),(41,-9),(50,26),(64,39)])
    pose(b,"Spine","x",[(1,9),(18,4),(28,19),(41,9),(63,-3)])
    mark(s,[(1,(-.413,-3.819,.517),(-.332,-2.46,.366)),
         (12,(-.426,-3.864,.786),(-.326,-2.42,.823)),
         (21,(-.413,-3.908,1.399),(-.364,-2.311,1.271)),
         (34,(-.381,-3.846,1.42),(-.379,-2.221,1.289)),
         (49,(-.321,-3.794,1.426),(-.161,-2.212,1.292)),
         (61,(-.233,-3.707,1.569),(-.056,-2.049,1.452)),
         (72,(-.114,-3.611,1.671),(-.077,1.056,1.917)),
         (85,(.027,-3.43,1.843),(-1.472,21.968,3.17)),
         (94,(.06,-3.273,1.844),(-.951,28.426,2.94)),
         (108,(.114,-3.112,1.839),(-2.331,83.283,5.331)),
         (121,(.106,-2.961,1.826),(7.,93.561,5.913)),
         (139,(.132,-2.834,1.809),(49.,173.,14.33)),
         (150,(.156,-2.827,1.803),(54.,177.,13.951))],
       [(1,42),(12,32),(24,34),(46,39),(71,31),(89,36),(109,51),(124,54),(150,61)],.0076,-1.186,119)


def tide(name,z,edge,n,warm=True,peaks=None,day=False):
    """Broad travelling swells and wind-driven chop. The emissive caustics
    track actual horizontal sight-lines across the water from this camera."""
    import numpy as np
    m,nt,out=H.node_mat("8 "+name)
    node=nt.nodes.new
    link=nt.links.new
    op=lambda k,a,b:H.math_node(nt,k,a,b)
    mul=lambda a,b: op("MULTIPLY",a,b)
    add=lambda a,b: op("ADD",a,b)
    p=node("ShaderNodeSeparateXYZ")
    link(node("ShaderNodeNewGeometry").outputs["Position"],p.inputs[0])
    x,y,_=p.outputs
    sec=H.time_node(nt,1./30.)
    inv=op("DIVIDE",1.,op("MAXIMUM",3.,add(y,3.)))
    slope=mul(x,inv)
    def wave(u,v,w):
        a=node("ShaderNodeCombineXYZ")
        link(add(mul(x,u),mul(sec,w)),a.inputs[0])
        link(add(mul(inv,v),mul(sec,-w*.65)),a.inputs[1])
        link(mul(sec,w*.46),a.inputs[2])
        flat=node("ShaderNodeTexNoise")
        flat.inputs["Scale"].default_value=1.
        flat.inputs["Roughness"].default_value=.496
        flat.inputs["Distortion"].default_value=.443
        flat.inputs["Detail"].default_value=1.91
        link(a.outputs[0],flat.inputs[0])
        return add(flat.outputs["Fac"],-.5)
    chop=wave(.411,3647.,1.1)
    fine=wave(1.73,9731.,1.844)
    broad=wave(.136,954.,.497)
    intensity=add(.52,add(chop,add(mul(fine,.46),mul(broad,.57))))
    palette=[(.16,(.013,.003,.005)),(.39,(.046,.004,.004)),(.51,(.144,.011,.004)),
           (.61,(.271,.024,.006)),(.729,(.511,.058,.011)),(.891,(1.07,.211,.046))] if warm else [
           (.211,(.001,.003,.006)),(.472,(.006,.011,.017)),(.616,(.011,.023,.048)),(.862,(.163,.192,.273))]
    if day:
        palette=[(.16,(.043,.078,.109)),(.396,(.103,.21,.27)),(.561,(.163,.31,.417)),
                 (.719,(.376,.546,.61)),(.801,(.834,.931,1.11)),(.967,(1.383,1.417,1.71))]
    rgb=H.ramp_node(nt,intensity,palette).outputs[0]
    ray=add(slope,add(mul(broad,.249),mul(chop,.106)))
    bright=mul(7.34,op("POWER",op("MAXIMUM",.0,intensity),4.1))
    for pos,width,col,amt in peaks or []:
        sep=mul(op("SUBTRACT",ray,pos),1./width)
        flash=mul(bright,op("DIVIDE",1.,add(1.,mul(sep,sep))))
        tint=node("ShaderNodeVectorMath")
        tint.operation="SCALE"
        tint.inputs[0].default_value=col
        g=flash
        if isinstance(amt,list):
            gain=node("ShaderNodeValue").outputs[0]
            for f,v in amt:
                gain.default_value=v
                gain.keyframe_insert("default_value",frame=f)
            g=mul(flash,gain)
        else:g=mul(flash,amt)
        link(g,tint.inputs["Scale"])
        mix=node("ShaderNodeVectorMath")
        mix.operation="ADD"
        link(rgb,mix.inputs[0]);link(tint.outputs[0],mix.inputs[1])
        rgb=mix.outputs[0]
    em=node("ShaderNodeEmission")
    link(rgb,em.inputs[0]);link(em.outputs[0],out.inputs["Surface"])
    X,Y=np.meshgrid(np.linspace(-1.84,1.84,129),edge+.8*(np.geomspace(1.,3901.,153)-1.))
    X=X*(Y+9.)
    def surface(f):
        t=f/30.
        wave=.044*np.sin(1.621*Y+.538*X+1.692*t)*np.sin(.647*X+.981*Y+.817*t)
        wave+=.022*np.cos(.803*X+3.91*Y-1.37*t)
        return np.stack((X,Y,z+wave),axis=2).astype("f").reshape((-1,3))
    ids=np.arange(X.size).reshape(X.shape)[:-1,:-1].ravel()
    ob=H.mesh_from("8 Wind chop",surface(1),np.stack((ids,ids+1,ids+130,ids+129),axis=1),m,True)
    ob.shape_key_add(name="Swell")
    for f in range(8,n+7,7):
        k=ob.shape_key_add(name=str(f),from_mix=False)
        k.data.foreach_set("co",surface(f).ravel())
        key(k,"value",[(f-7,.0),(f,1.),(f+7,.0)])
    H._interp(ob.data.shape_keys)


def evacuation():
    dark=M("8 Vinyl",(.016,.061,.081),rough=.446)
    rope=W.cloth("8 Rope",(.251,.169,.081),thread=.0037)
    canvas=W.cloth("8 Canvas",(.086,.091,.069),thread=.011)
    rubber_=rubber()
    white=M("8 Paint",(.631,.629,.543),rough=.441)
    orange=M("8 Safety",(.912,.293,.021),rough=.59)
    steel_=steel()
    r=Random(411)
    bag=empty("8 Holdall",(-.017,-2.679,.061))
    bag.rotation_euler.z=-.107
    for j in range(3):
        c=empty("8 Lifebelt",(-.269-j*.014,.021*j,.086+.074*j))
        c.parent=bag
        c.rotation_euler=(.04,.084+j*.017,.121*j)
        box("8 Fold",(.413,.364,.082),(.0,.0,.0),orange,.033,parent=c)
        for x in (-.113,.113):
            box("8 Webbing",(.044,.368,.084),(x,.0,.002),white,.009,parent=c)
            box("8 Buckle",(.056,.022,.041),(x,-.188,.017),rubber_,.006,parent=c)
        wire("8 Tie",[(.186,.016,.0),(.26,-.084,-.049),(.157,-.196,-.083),(.101,-.197,-.014)],.008,dark,c)
    box("8 Trunk",(.753,.536,.373),(-.99,-2.798,.197),dark,.053,(0.,0.,-7.))
    box("8 Lid",(.767,.543,.13),(-.99,-2.798,.374),white,.047,(0.,0.,-7.))
    for i in range(12):
        ring("8 Line",(-.964+.016*cos(i),-2.807+.007*sin(i),.451+.011*i),.144+i*.003,.011,rope)
    for j in range(2):
        x=-1.232+j*.461
        box("8 Clasp",(.061,.041,.107),(x,-3.084+(.061-.108*j),.353),rubber_,.009)
    p=(.291,-2.709)
    x,y=p
    box("8 Petrol",(.294,.216,.421),(x,y,.217),orange,.033)
    box("8 Plug",(.083,.1,.059),(x-.091,y,.446),rubber_,.014)
    wire("8 Handle",[(x-.014,y,.401),(x-.014,y,.486),(x+.113,y,.486),(x+.113,y,.421)],.017,orange)
    box("8 Warning",(.174,.006,.131),(x,y-.109,.256),white,.004)
    print_on("8 Distance","18  L",(x,y-.116,.273),.041,dark)
    for k in range(6):
        box("8 Print",(.097-.031*(k%2),.002,.003),(x,y-.116,.231-.006*k),dark,0)
    for j in range(33):
        x=r.uniform(-1.,1.)
        y=r.uniform(-3.867,-2.916)
        ob=L.ball("8 Char",r.uniform(.004,.023),(x,y,.003),rubber_,1,scale=(1.,.576,.119))
        ob.rotation_euler.z=r.random()*pi
    for j in range(63):
        x=r.uniform(-5.,.5)
        y=r.uniform(-2.814,5.)
        z=r.uniform(.871,4.146)
        t=r.randint(-55,121)
        slip=empty("8 Gust")
        obj=profile("Cinder",dark if j%3==0 else white,
          lambda u,v:((u-.5)*.021,(v-.5)*.028,.008*sin(4*u+v)),5,2,slip)
        obj.scale=(.341,)*3 if j%4 else (1.,)*3
        key(slip,"location",[(t,(x,y,z)),(t+29,(x+1.213,y-.247,z-.296)),
           (t+64,(x+2.67,y-1.12,z-.157)),(t+112,(x+5.19,y-1.684,z-.843))])
        key(slip,"rotation_euler",[(t,(.1,.3,.1)),(t+109,(7.*r.random(),9.*r.random(),18.))])



def inlet(o,n):
    from modern8_bridge import soot
    hide("rs_water")
    verge()
    blue=[(1,.04)]+[(f+i,v)for f in (4,38,68,92,112,131,145)
            for i,v in ((-1,.066),(0,5.734),(3,4.114),(5,.117))]
    tide("Inlet",-.147,10.,n,True,
        [(12/88,.027,(.127,.467,.987),blue),(-16/69,.012,(1.,.61,.329),1.513),
         (.361,.126,(1.,.093,.007),.796),(-.219,.217,(1.,.074,.014),.613)])
    soot("Fire front",(-131.,935.,51.),294.,346.,.73,.61,density=.411,heat=.287)
    soot("Crown",(277.,991.,42.),141.,223.,1.17,1.37,density=.541,heat=.391)
    soot("Point",(517.,921.,61.),193.,351.,1.03,.72,density=.421,heat=.341)
    H.volume_range(1569.,1.54,"8",83)
    scene=bpy.context.scene
    scene.eevee.use_volume_custom_range=True
    scene.eevee.volumetric_sample_distribution=.61
    metals=steel()
    dark=M("8 Fibreglass",(.007,.011,.013),rough=.367)
    paint=M("8 Harbour",(.441,.511,.581),rough=.391)
    light=M("8 Blue",(.037,.137,.801),emit=(.136,.497,1.),emit_strength=1.)
    glow(light,[(f,v*7.31)for f,v in blue])
    for j,(x,y,length,yaw,signal) in enumerate(o["boats"]):
        boat=bpy.context.scene.objects[f"boat_rs{j}"]
        for f in range(1,n+8,8):
            boat.location.z=-.491+.087*sin(f*.131+j)
            boat.keyframe_insert("location",frame=f,index=2)
            boat.rotation_euler=(.087*sin(f*.117+j),.037*sin(f*.129-j*.471),radians(yaw)+.026*cos(f*.061+j))
            boat.keyframe_insert("rotation_euler",frame=f)
        if j>4:continue
        rod("8 Radio",(-.083*length,.0,2.113),(-.083*length,.0,4.163),.039,metals,parent=boat)
        for k in (-1,1):
            box("8 Side",(.233*length,.037,.573),(-.071*length,k*.121*length,1.766),dark,.021,parent=boat)
            wire("8 Rail",[(v*length,k*.159*length,.91+r)for v,r in
                ((-.46,.0),(-.46,.477),(.17,.497),(.17,.0))],.023,paint,boat)
        if j==2:
            box("8 Rescue",(.794,.416,.319),(-.083*length,.0,4.117),light,.049,parent=boat)
            box("8 Bridge",(.267*length,.049,.216),(-.057*length,-.17*length,.618),paint,.014,parent=boat)
        wire("8 Forestay",[(-.46*length,.0,.96),(-.083*length,.0,4.),(.419*length,.0,1.107)],.013,metals,boat)
    r=Random(933)
    crowd=[]
    for j,person in enumerate(o["_spots"]):
        x,y=person["pos"][:2]
        if abs(x)<.826+(y+2.)*.039:continue
        sitting=person.get("kind","")=="sit"
        member=spectator((x,y),person["yaw"],r.choice(["phone","watch","point","watch","watch"]),
           r.randrange(1,115),sitting,tilt=.116)
        # The last silhouettes, in order along the shore. The woman on
        # the phone stops filming. Two people with their backs to the
        # water brace when the crack comes from the tree line.
        if abs(x-1.783)<.01 and abs(y-5.076)<.01:
            member.update(yaw=213.,tilt=.051,evac="read")
        elif abs(x-3.393)<.01 and abs(y-7.87)<.01:
            member.update(yaw=233.,h=1.044,evac="point")
        elif abs(x-3.82)<.01 and abs(y-7.106)<.01:
            member.update(p=(4.043,7.336),yaw=108.,h=1.042,evac="pack")
        elif abs(x-3.706)<.01 and abs(y-5.941)<.01:
            member.update(p=(4.631,5.671),yaw=224.,h=.928,evac="brace")
        elif abs(x-5.515)<.01 and abs(y-6.027)<.01:
            member.update(p=(5.654,6.287),yaw=246.,h=.984,evac="cover")
        elif not sitting and abs(x)<6.91:
            member.update(evac="brace" if x<.0 else "pack")
        crowd.append(member)
    ensemble(crowd,n,18,4,masked=True,individual=True)
    bounce((.0,1.361,2.544),(.0,-2.286,1.213),(1.,.067,.017),
         [(1,121.),(24,137.),(47,77.),(57,147.),(73,114.),(81,71.),(116,121.)],1.764)
    bounce((-1.906,-3.027,1.709),(-.413,-2.193,1.37),(1.,.264,.087),22.263,.761)
    bounce((.994,-2.817,.937),(-.374,-2.313,.681),(.344,.461,.751),
       [(1,1.344),(22,1.341),(28,4.164),(35,11.),(43,2.641),(68,1.817),(78,.441)],.614)


def direct(tid,s,scene,actors,n):
    evacuation()
    inlet(s["set_opts"],n)
    focus(scene,[(1,1.191),(17,1.577),(31,1.487),(54,1.507),(67,1.564),
          (77,6.114),(86,74.713),(116,105.481),(133,71.031),(150,187.)],5.717)
    exposure(scene,[(1,.017),(18,.261),(28,.17),(46,-.071),(63,.166),
       (79,.641),(89,-.277),(102,-.067),(118,.116),(133,.063),(150,-.087)])


def postcast(tid,s,scene,actors,n):
    from modern8_flight import mask
    from modern8_contact import plant
    from modern8_watch import align
    a,b=actors["patient"],actors["extra0"]
    collar_fit(a,-.005)
    collar_fit(b,.102)
    mask(a,False)
    mask(b,True)
    # The nearest forearm is the shelter, the other signals toward rescue.
    left=[]
    for j in range(n):
        f=j+1
        # Pressure follows the sleeve as her right arm turns toward the water.
        press=H.keyed([(1,-.184),(24,-.144),(28,-.141),(34,-.15),(38,-.149),
                       (43,-.152),(48,-.162),(52,-.171),(56,-.174),(65,-.176)],f)
        target=b["bp"]["RightArm"][j]+V((.087,press,-.112))
        wait=V((-.091,-2.496,.917))
        level=H.keyed([(1,.0),(17,.0),(24,.717),(32,1.),(67,1.),(84,.014)],f)
        left.append((f,tuple(wait.lerp(target,level)),1.))
    plant(a,"Left",left,[(1,(.03,-2.603,.916)),(22,(-.024,-2.61,1.056)),
        (39,(-.089,-2.561,1.171)),(61,(-.091,-2.556,1.174)),(88,(-.063,-2.49,.96))])
    align(a,"Left",lambda f:Quaternion(U,3.192)@Quaternion((.0,1.,.0),-.261)@
           Quaternion((1.,.0,.0),1.399),[(1,.0),(16,.0),(25,1.),(62,1.),(83,.0)])
    plant(a,"Right",[(1,(.311,-1.966,1.159),.287),(47,(.21,-1.92,1.093),.31),
             (57,(.239,-1.638,1.493),1.),(64,(.264,-1.581,1.492),1.),
             (72,(.252,-1.649,1.527),1.),(97,(.327,-1.827,1.106),.112)],
       [(1,(.333,-2.196,1.018)),(53,(.414,-1.939,1.147)),(63,(.466,-1.886,1.387)),
               (82,(.407,-1.917,1.251))])
    align(a,"Right",lambda f:Quaternion(U,1.451)@Quaternion((.0,1.,.0),-.113),
          [(1,.0),(46,.0),(58,1.),(74,.97),(94,.0)])
    press=[]
    face=skin_frames(b,"Head")
    N=nose(b)
    for j,m in enumerate(face):
        f=j+1
        weight=H.keyed([(1,.34),(17,.541),(22,.741),(27,.964),(31,1.),(48,.96),(61,.713),
             (74,.184),(92,.09)],f)
        spot=m@(N+V((.051,-.037,-.096)))
        press.append((f,tuple(spot),weight))
    plant(b,"Left",press,[(1,(-.537,-1.914,.961)),(22,(-.457,-1.931,1.033)),
               (43,(-.436,-1.957,1.038)),(79,(-.514,-1.876,1.071))])
    align(b,"Left",lambda f:face[f-1].to_quaternion()@Quaternion((.0,1.,.0),-1.69)@
          Quaternion((1.,.0,.0),-1.576),[(1,.0),(17,.0),(24,.948),(55,.947),(74,.0)])
    # A wet canvas case. Strap trapped in the low hand, bag follows
    # the wrist, with a small opposing rotation in the gust.
    plant(b,"Right",[(1,(-.764,-2.489,.844),1.),(21,(-.719,-2.453,.864),1.),
          (36,(-.719,-2.429,.861),1.),(57,(-.686,-2.464,.897),1.),(82,(-.644,-2.461,.829),1.)],
         [(1,(-.853,-2.516,1.131)),(37,(-.871,-2.497,1.121)),(82,(-.731,-2.468,1.041))])
    hand=align(b,"Right",lambda f:Quaternion(U,.419)@Quaternion((.0,1.,.0),1.067))
    bag=empty("8 Satchel")
    key(bag,"location",[(j+1,m@V((.094,.011,-.039)))for j,m in enumerate(hand)])
    key(bag,"rotation_euler",[(j+1,(.081*sin(j*.061),.124*cos(j*.119),.186+.074*sin(j*.097)))for j in range(n)])
    khaki=W.cloth("8 Drill",(.111,.157,.116),thread=.004)
    trim=W.cloth("8 Zip",(.076,.044,.027),thread=.003)
    label=cotton("ID")
    box("8 Case",(.368,.164,.241),(.0,.0,-.233),khaki,.039,parent=bag)
    box("8 Pocket",(.273,.063,.127),(.0,-.077,-.253),trim,.011,parent=bag)
    for side in (-1,1):
        wire("8 Webbing",[(-.117,.057*side,-.197),(-.096,.046*side,-.067),
             (-.043,.0,.0),(.036,.0,.0),(.083,.053*side,-.074),(.119,.057*side,-.191)],.009,trim,bag)
    box("8 Card",(.112,.006,.061),(.011,-.112,-.254),label,.003,parent=bag)
    print_on("8 Tag","FILES",(.011,-.118,-.254),.024,trim,parent=bag)


def verge():
    """Ragged silhouettes break the ridgeline where the front descends.
    Use the actual station heights from the bank, including any first-light
    embers prematurely hidden by the old faceted strip."""
    r=Random(530)
    ash=M("8 Ash",(.014,.006,.004),rough=.914)
    red=M("8 Brush",(.016,.004,.001),emit=(1.,.033,.009),emit_strength=.29)
    hot=M("8 Ambertips",(.016,.004,.001),emit=(1.,.127,.009),emit_strength=1.17)
    ridge=bpy.context.scene.objects["rs_hills"]
    vertices=[v.co.copy()for v in ridge.data.vertices if abs(v.co.y-1100.)<.04 and v.co.z>1.]
    if len(vertices)<6:return
    def plant(name,tr,indices,mat):
        if tr:H.mesh_from("8 "+name,tr,indices,mat)
    def fire(x):
        return sin(x*.019)+cos(x*.041)+.4*sin(.231*x)
    shapes=[([],[])for _ in range(3)]
    foliage=Random(995)
    fm=H.flame_mat("8 Brushfire",strength=2.61,speed=1.94)
    for section,(a,b) in enumerate(zip(vertices,vertices[1:])):
        if not -877.<a.x<1157.:continue
        # The front moves faster along individual folds in the ground.
        if fire(a.x)>.591:
            for p in range(1+section%3):
                pt=a.lerp(b,foliage.random())
                pt.z-=5.
                pt.y-=foliage.uniform(.0,16.)
                fb=H.billboard("8 Ember front",foliage.uniform(11.,23.),
                      foliage.uniform(13.,29.),pt,fm)
                H.flicker_scale(fb,.177,seed=327+5*section+p)
        for k in range(23):
            v=a.lerp(b,k/23.)
            v.y-=r.uniform(2.,51.)
            high=r.uniform(5.,17.)+2.71*fire(v.x)
            bend=r.uniform(-4.,3.)
            width=r.uniform(1.,3.51)
            border=0 if r.random()>.16*max(.0,fire(v.x)+.714) else r.choice((1,1,1,2))
            verts,faces=shapes[border]
            points=[(-width,-12.),(width,-12.),(width*.23+bend*.49,high*.611),
                (width+bend,high*.77),(bend+width*.71,high),
                (bend,high*.94),(bend-width*.581,high*1.041),
                (bend-width,high*.686),(-width*.23+bend*.49,high*.577)]
            i=len(verts)
            verts.extend([v+V((x,.0,z))for x,z in points])
            faces.append(tuple(range(i,i+len(points))))
            # Dark, ragged stands. Leave the hot ones bare and patchy.
            if not border and foliage.random()>.174:
                for t in range(3):
                    size=width*foliage.uniform(.66,1.84)
                    x=bend+size*(t-1)*.81
                    base=high*(.96-.147*abs(t-1))-.13*size
                    i=len(verts)
                    for s in range(9):
                        theta=2.*pi*s/9
                        dz=sin(theta)*size*foliage.uniform(.39,1.06)
                        dx=cos(theta)*size*foliage.uniform(.72,1.03)
                        verts.append(v+V((x+dx,-.231*t-.01,base+dz)))
                    faces.append(tuple(range(i,i+9)))
    for pair,mat in zip(shapes,(ash,red,hot)):
        plant("Burn scars",*pair,mat)

