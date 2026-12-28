"""The parish hall has become an improvised relief clinic. A caller keeps
the lens trained on the indicator before finding her partner among the chairs."""
from modern8_practical import *
import wardrobe8


def prepare(tid,s):
    slate(s,"vhs","The next patient has left their camcorder on over a seat back, first watching the queue indicator then catching the man's relief.",
          [(1,"quiet hall murmur, vinyl creak under the operator"),(20,"number counter clicks and chimes in the hall"),
           (42,"stapled card shivers against chair"),(72,"nurse leans in, paper and blue cotton"),
           (89,"short inhale"),(124,"single chair leg scrape"),(139,"relieved exhale and case latch")])
    s["scan8"].update(wear=.74,grab=38)
    s["set_opts"].update(sun_e=3.7,pend_e=124,win_e=69,sleeve=False,nurse=None)
    act(s,5,"dread",[(1,.13),(50,.33),(68,.46),(87,.78),(108,.62),(138,.27),(161,.09),(180,.13)],
        [(1,.21,-.11),(52,.34,-.58),(76,-.38,-.71),(98,-.04,-.05),(121,-.36,-.37),(159,.18,.23)],
        shirt="overtime",rolled=["Left"],hair=False,blink=[32,63,87,94,132,165],
        gripR=[(1,.32),(45,.39),(73,.51),(86,.86),(96,.96),(111,.929),(123,.58),(156,.23)],
        gripL=[(1,.08),(59,.14),(79,.29),(91,.72),(101,.85),(117,.63),(132,.24),(159,.09)])
    staff=s["extras"][0]
    staff.update(char="gown",glb="gown_lib0.glb",pos=[.714,.576,0.])
    staff["reach"][0]["keys"]=[
        [1,[.621,.276,.984],.91],[41,[.62,.281,.996],.94],[54,[.517,.329,1.022],1.],
        [66,[.481,.451,.986],1.],[84,[.482,.551,.917],1.],[112,[.482,.551,.917],1.],
        [120,[.47,.432,.969],1.],[133,[.491,.304,1.024],1.],[152,[.586,.287,1.062],.98],
        [180,[.571,.263,1.04],.981]]
    s["extras"]=[staff,s["extras"][3]]
    act(staff,13,"calm",[(1,.31),(63,.34),(94,.55),(117,.36),(141,.16)],
        [(1,-.36,-.7),(61,.05,-.82),(82,-.1,-.76),(103,-.27,-.74),(137,-.3,.17),(162,.04,.08)],
        outfit="ward",standing=True,tight_collar=True,cut="ponytail01",blink=[16,53,74,112,169],
        gripL=[(1,.73),(77,.67),(98,.78),(131,.71)],gripR=[(1,.26),(68,.14),(112,.25),(151,.22)])
    pose(staff,"Head","x",[(1,4),(44,8),(73,19),(89,18),(118,21),(137,8),(158,3),(180,5)])
    pose(staff,"Spine","x",[(1,-3),(53,3),(75,8),(109,9),(129,4),(165,-2)])
    pose(staff,"Head","z",[(1,9),(76,13),(110,11),(150,-12),(177,-15)])
    for i,a in enumerate(s["extras"][1:]):
        dress=dict(hands=False,lod="support")
        act(a,[19,14,9,15,6][i],"weak",[(1,.46),(56,.64),(105,.31),(180,.52)],**dress)
        pose(a,"Head","z",[(1,-14+i*4),(18,5),(31+i*4,19-4*i),(84,17),(166,-12)])
    mark(s,[(1,(-1.551,-2.184,1.209),(-1.786,2.886,1.251)),
        (26,(-1.55,-2.18,1.24),(-1.843,2.832,1.276)),
        (42,(-1.47,-2.134,1.289),(-.43,2.928,1.578)),
        (72,(-.928,-1.831,1.368),(.406,.622,1.057)),
        (87,(-.868,-1.738,1.421),(.411,.633,1.084)),
        (126,(-.759,-1.621,1.421),(.377,.601,1.09)),
        (144,(-.751,-1.615,1.41),(.388,.606,1.149)),
        (179,(-.783,-1.684,1.361),(.369,.632,1.168))],
        [(1,43),(22,48),(42,31),(65,42),(80,56),(115,63),(137,56),(181,49)],.0044,1.08,409)


def direct(tid,s,scene,actors,n):
    ink=M("8 Carbon",(.033,.037,.049))
    printred=M("8 Faded red",(.244,.028,.023))
    paper=M("8 Queue ticket",(.494,.401,.231),rough=.76)
    blue=M("8 Stacking chair",(.03,.095,.139),rough=.42)
    chalk=M("8 Chalk",(.464,.449,.383),rough=.86)
    tube=M("8 Chrome",(.117,.115,.107),metal=.715,rough=.258)
    varnish=M("8 Mahogany",(.144,.047,.018),rough=.39)
    # Chair directly in front. An unsurrendered queue slip tucked under its
    # corner screw is passing through focus as the witness stands up.
    box("8 Chair back",(.516,.039,.279),(-1.673,-1.253,.972),blue,.019)
    for x in (-1.902,-1.442):
        rod("8 Chair leg",(x,-1.239,0),(x,-1.239,1.075),.013,tube)
        rod("8 Chair rivet",(x,-1.28,1.056),(x,-1.252,1.056),.0082,tube)
    slip=empty("8 Stub",(-1.441,-1.282,1.052))
    box("8 Ticket",(.084,.0014,.139),(-.019,0,.052),paper,.0005,parent=slip)
    print_on("8 Session","SESSION    C",(-.018,-.0014,.095),.0096,ink,parent=slip)
    print_on("8 Number","215",(-.018,-.0014,.059),.038,printred,parent=slip)
    print_on("8 Parish","PARISH HALL",(-.018,-.0014,.029),.0096,ink,parent=slip)
    key(slip,"rotation_euler",[(1,(-.078,.075,-.06)),(21,(-.17,.087,-.013)),(42,(-.43,.118,-.03)),
           (47,(-.17,.09,-.013)),(52,(-.256,.1,.018)),(78,(-.078,.124,-.03))])
    # The stage is still dressed for last week's amateur dramatic society.
    hide("ev_curt_")
    damask=wardrobe8.cloth("8 Velvet",(.066,.013,.016),thread=.009)
    ruffle("8 Backdrop",0,4.06,3.46,6.12,2.73,damask,19,.104,.213)
    for sign in (-1,1):
        ruffle("8 Wing",2.131*sign,3.202,3.47,1.779,2.735,damask,10,.071,.191,12 if sign==1 else 6)
        box("8 Footing",(.357,.387,.091),(sign*2.56,2.604,.097),varnish,.021)
        rod("8 Queue support",(sign*2.56,2.604,.119),(sign*2.56,2.604,2.089),.038,varnish)
    for i in range(3):
        box("8 Step",(.897,.313,.24*(i+1)),(-1.091,2.223+i*.31,.12*(i+1)),varnish)
        box("8 Step marker",(.899,.054,.009),(-1.091,2.097+i*.31,.24*(i+1)),paper)
    rod("8 Case support",(-1.891,2.931,.036),(-1.891,2.931,1.167),.036,tube)
    box("8 Case base",(.372,.283,.048),(-1.891,2.875,.042),ink)
    dial=lamp("8 Called number","POINT",(-1.872,2.574,1.305),(1.,.21,.059),4.,.216)
    intensity(dial,[(1,1.8),(19,1.8),(21,10.3),(24,2.),(26,6.),(32,3.4)])
    for x in (-2.213,-1.591):
        for z in (1.097,1.393):
            sphere("8 Case screw",(x,2.872,z),.007,tube,(1,.72,1))
    clear=M("8 Clear bag",(.61,.657,.623),rough=.28,alpha=.43)
    for j in range(13):
        x,y=-.381+.061*j,1.162+.09*sin(.915*j)
        box("8 Card",(.121,.077,.0021),(x,y,.763+.003*j),paper if j%3 else chalk,rot=(0,0,.25*sin(j*.91)))
        box("8 Wallet",(.124,.079,.0023),(x,y,.764+.003*j),clear,rot=(0,0,.25*sin(j*.91)))
    focus(scene,[(1,1.17),(6,1.45),(14,4.95),(32,4.89),(49,3.16),(78,2.764),(120,2.449),(171,2.528)],3.71)
    exposure(scene,[(1,-.38),(26,-.16),(54,-.263),(90,-.169),(132,-.014),(174,.136)])
    bounce=aim(lamp("8 Hall bounce","AREA",(-1.231,-.289,2.342),(1.,.842,.672),144.,1.6),(.32,.64,.97))
    bounce.data.use_shadow=False
    bulletin=aim(lamp("8 Reading light","AREA",(-1.81,-1.941,1.741),(.821,.921,1.),17.,.85),(-1.44,-1.2,1.111))
    bulletin.data.use_shadow=False
    side=aim(lamp("8 Sun patch","AREA",(1.427,.133,1.862),(.741,.862,1.),47.,.791),(.337,.592,.931))
    side.data.use_shadow=False
    lamp("8 Stage leak","POINT",(-.64,3.481,1.978),(.762,.434,.254),18.,.317)


def postcast(tid,s,scene,actors,n):
    a,b=actors["patient"],actors["extra0"]
    from modern8_bed import collar_fit
    collar_fit(a,-.012)
    collar_fit(b,-.006)
    exposed_wrist(a,"Left")
    # The small orange housing is mostly obscured by the hand. Keep the
    # contact fixed in the camera-facing side of the sleeve even as he turns.
    grip=glove_space(b,"Left")
    housing=empty("8 Orange cover")
    amber=M("8 Canary",(.671,.256,.057),rough=.24)
    plastic=M("8 White moulding",(.68,.64,.525),rough=.35)
    rod("8 Sleeve",(0,0,-.038),(0,0,.038),.011,plastic,parent=housing)
    rod("8 Collar",(0,0,-.036),(0,0,-.026),.019,amber,parent=housing)
    rod("8 Orange tip",(0,0,.028),(0,0,.058),.009,amber,parent=housing)
    poses=[]
    for i,g in enumerate(grip):
        co=g@V((.096,.009,.033))
        upper=a["bp"]["LeftArm"][i].lerp(a["bp"]["LeftForeArm"][i],.455)
        aimat=upper+V((.024,-.039,.013))
        q=(aimat-co).to_track_quat("Z","Y")
        poses.append(Matrix.Translation(co)@q.to_matrix().to_4x4())
    fasten(housing,poses,(0,0,0))


def exposed_wrist(a,side):
    """Blend the hand's allowance into the shaped rolled-up forearm."""
    wrist=a["arm"].data.bones[side+"Hand"].head_local
    elbow=a["arm"].data.bones[side+"ForeArm"].head_local
    axial=(wrist-elbow).normalized()
    for ob in bpy.context.scene.objects:
        if ob.parent!=a["arm"] or not ob.name.startswith("Fingers") or side not in ob.name:
            continue
        keys=ob.data.shape_keys
        for block in (keys.key_blocks if keys else [None]):
            for vert in block.data if block else ob.data.vertices:
                rel=vert.co-wrist
                reach=rel.dot(axial)
                u=min(1.,max(0.,(-a["scale"]*reach-.011)/.037))
                vert.co-=(rel-axial*reach)*(.41*u*u*(3.-2.*u))
        ob.modifiers[0].use_deform_preserve_volume=True
        ob.data.update()

