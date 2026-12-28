"""Stranded. Each destination has a station of individual rotating blades.
The last goes red just as a woman notices the aircraft behind the rain.
"""
from modern8_bed import *


SWITCH=(30,44,58,72,86,100)


def prepare(tid,s):
    slate(s,"vhs","Terminal B is closed. The departure board loses all six flights. She turns to the parked plane, then lowers the unused ticket into her lap.",
          [(1,"terminal air and vinyl belt twang"),(8,"quiet PA chime and tinny hiss")]+
          [(f,"row of split flaps clacks down over nine frames") for f in SWITCH]+
          [(61,"steel curtain runs down off to left and grows louder"),(110,"curtain reaches floor"),
           (116,"muffled jet thrum through glass"),(132,"rain and faint wiper motor"),
           (137,"sharp breath as she turns"),(148,"paper crinkles in her fingers"),
           (157,"unused ticket lowered"),(173,"slow exhale, rain and baggage cart bell")])
    s["scan8"].update(pickup=.843,wear=1.088,grab=119)
    s.update(fx={},props={},light_scale=.451,ambient_scale=.099)
    s.pop("coat",None)
    s["set_opts"].update(bags=[],board_glow=.0,tube_e=61.,lit=[0,4,7],stutter=-1)
    act(s,6,"dread",[(1,.18),(48,.19),(101,.36),(115,.41),(126,.503),(137,.91),
        (143,.671),(156,.488),(164,.673),(175,.328),(180,.237)],
        [(1,.023,-.211),(112,.13,-.126),(127,.527,.036),(138,.643,.093),(143,.688,-.028),
         (151,.241,-.444),(161,-.147,-.658),(170,.027,-.492),(179,-.092,-.281)],
        blink=[16,46,66,91,96,115,127,146,149,165,172],cut="ponytail01",outfit="pullover",dye=5,
        gripL=[(1,.584),(133,.652),(144,.677),(158,.621),(170,.793),(179,.671)],
        gripR=[(1,.26),(115,.261),(137,.246),(154,.179),(165,.127),(175,.136)])
    pose(s,"Head","x",[(1,-17),(100,-19),(124,-28),(138,-37),(146,-33),(160,-29),(174,-23),(180,-22)])
    pose(s,"Head","y",[(1,0),(114,-14),(123,-16),(137,27),(144,19),(157,-24),(177,-28)])
    pose(s,"Spine02","x",[(1,-3),(111,-2),(136,-12),(154,3),(171,13),(179,16)])
    pose(s,"Spine02","z",[(1,0),(123,3),(136,19),(145,17),(158,0),(176,-1)])
    nap,window=s["extras"]
    for extra in s["extras"]:extra.pop("coat",None)
    nap["pos"]=(-.316,3.014,.524)
    act(nap,3,"weak",[(1,.43),(60,.49),(122,.406),(178,.41)],blink=[5,49,71,139],
        cut="bob02",outfit="cardigan",dye=0,lod="support")
    act(window,10,"calm",[(1,.161),(127,.389),(156,.621),(178,.277)],
        [(1,-.08,.0),(112,-.041,.059),(134,.461,.014),(162,.227,.11)],
        cut="short04",shirt="midnight",tuck=True,lived=True,lod="support")
    pose(window,"Head","y",[(1,-1),(125,-7),(147,-34),(178,-12)])
    mark(s,[(1,(-1.323,-.968,1.16),(-.316,6.146,1.874)),
          (11,(-1.238,-.798,1.327),(-.291,7.146,2.217)),
          (24,(-1.097,-.656,1.405),(-.129,8.298,2.483)),
          (38,(-.811,-.487,1.413),(.049,8.511,2.697)),
          (57,(-.636,-.332,1.371),(.046,8.616,2.615)),
          (75,(-.463,-.274,1.389),(-.037,8.461,2.417)),
          (96,(-.37,-.241,1.41),(.118,8.46,2.371)),
          (111,(-.228,-.21,1.46),(.017,8.319,2.424)),
          (118,(-.159,-.124,1.478),(.336,6.177,2.037)),
          (124,(-.083,-.046,1.423),(1.089,4.991,1.242)),
          (131,(.049,.113,1.351),(2.176,3.668,.967)),
          (139,(.251,.287,1.317),(2.501,3.214,.949)),
          (149,(.391,.411,1.323),(2.341,3.036,.851)),
          (160,(.631,.598,1.291),(2.228,3.047,.861)),
          (170,(.827,.701,1.248),(2.234,3.016,.806)),
          (180,(.879,.829,1.227),(2.223,3.004,.738))],
          [(1,34),(11,36),(24,43),(36,48),(70,48),(88,49),
           (116,42),(126,32),(137,36),(152,51),(166,66),(178,71)],.0046,.773,844)


def split_board():
    """The front of each flap carries the old top half. The back of the
    same flap becomes the new bottom. Fixed cells complete both letters.
    """
    import bmesh
    hide("ev_board","ev_row")
    dark=M("8 Bezel",(.014,.017,.02),rough=.647)
    slate=M("8 Cell",(.024,.027,.034),rough=.489,emit=(.017,.018,.023),emit_strength=.317)
    roller=M("8 Spine",(.032,.034,.04),rough=.413,metal=.137)
    typeface=M("8 Letter",(.642,.723,.781),emit=(.818,.906,1.),emit_strength=1.371)
    amber=M("8 Amber",(.621,.352,.099),emit=(1.,.638,.089),emit_strength=1.691)
    early=M("8 Open",(.386,.672,.433),emit=(.364,.941,.547),emit_strength=1.023)
    late=M("8 Cancelled",(.781,.127,.046),emit=(1.,.084,.016),emit_strength=2.921)
    board=empty("8 Departures",(.0,8.563,2.411))
    box("8 Case",(5.327,.318,2.847),(.0,.136,.0),dark,.053,parent=board)
    box("8 Clock",(.786,.076,.361),(2.095,-.024,1.04),slate,.026,parent=board)
    print_on("8 Departures","DEPARTURES",(-1.285,-.069,1.022),.339,amber,parent=board)
    print_on("8 Terminal","B",(.456,-.069,1.038),.318,typeface,parent=board)
    print_on("8 Time","23 47",(2.094,-.078,1.046),.224,amber,parent=board)
    print_on("8 Flights","FLIGHT       TO                                          GATE                STATUS",
        (-.092,-.059,.748),.105,typeface,parent=board)
    for z in (.994,1.081):
        lamp=sphere("8 Time",(2.097,-.076,z),.018,amber,parent=board)
        key(lamp,"hide_render",[(k*15+1,k%2==1)for k in range(13)])
    for x in (-.312,.138,2.511,-2.511):
        box("8 Support",(.0376,.087,1.67),(x,.116,1.903),dark,.007,parent=board)
    # Geometry cache keyed only by the half-character. Mesh centred in XZ.
    halves={}
    def put(glyph,upper,colour,pivot,front,x,z,y):
        if glyph==" ":return
        token=glyph,upper,colour.name
        if token not in halves:
            temp=print_on("8 Cut",glyph,(0.,0.,0.),.216,colour,(0,0,0))
            deps=bpy.context.evaluated_depsgraph_get()
            m=bpy.data.meshes.new_from_object(temp.evaluated_get(deps))
            bpy.data.objects.remove(temp,do_unlink=True)
            mesh=bmesh.new()
            mesh.from_mesh(m)
            bmesh.ops.bisect_plane(mesh,geom=mesh.verts[:]+mesh.edges[:]+mesh.faces[:],
                plane_co=(.0,.0,.0),plane_no=(.0,1.,.0),dist=1e-5,clear_inner=upper,clear_outer=not upper)
            mesh.to_mesh(m)
            mesh.free()
            halves[token]=m
        obj=bpy.data.objects.new("8 Cell letter",halves[token])
        L.col().objects.link(obj)
        obj.parent=pivot
        obj.location=(x,y,z)
        obj.rotation_euler.x=pi*.5 if front else -pi*.5
    rows=[("NW742","LONDON","16","BOARDING"),("CX348","OSAKA","12","ON TIME"),("AC993","CAIRO","07","DELAYED"),
        ("TC218","TORONTO","20","ON TIME"),("NW177","PERTH","01","ON TIME"),("BL028","OSLO","04","ON TIME")]
    rng=Random(131)
    for row,(flight,dest,gate,old) in enumerate(rows):
        z=.496-.318*row
        for width,x,label,align in ((.914,-1.937,flight,"CENTER"),(1.161,-.726,dest,"CENTER"),(.446,.184,gate,"CENTER")):
            box("8 Fixed",(width,.036,.283),(x,-.036,z),slate,.007,parent=board)
            print_on("8 Fixed",label,(x,-.057,z),.208,typeface,parent=board)
            box("8 Hinge",(width,.007,.009),(x,-.062,z),dark,.0,parent=board)
        for i in range(9):
            x=.683+i*.209
            initial=old.ljust(9)[i]
            end="CANCELLED"[i]
            box("8 Poster",(.201,.042,.283),(x,-.039,z),slate,.007,parent=board)
            leaf=empty("8 Split",(x,-.084,z))
            leaf.parent=board
            box("8 Leaf",(.201,.012,.136),(.0,.0,.075),slate,.004,parent=leaf)
            rod("8 Axle",(x-.103,-.082,z),(x+.103,-.082,z),.009,roller,8,parent=board)
            put(initial,True,early,leaf,True,.0,.0,-.008)
            put(initial,False,early,board,True,x,z,-.061)
            put(end,True,late,board,True,x,z,-.061)
            put(end,False,late,leaf,False,.0,.0,.008)
            f=SWITCH[row]+rng.choice((0,0,1))+i//2
            key(leaf,"rotation_euler",[(f-1,(.0,.0,.0)),(f+1,(.568,.0,.0)),
                (f+2,(1.596,.0,.0)),(f+4,(pi,.0,.0)),(f+5,(3.017,.0,.0)),(f+7,(pi,.0,.0))])
        box("8 Rib",(4.881,.023,.019),(-.015,-.052,z-.156),roller,.004,parent=board)



def vestibule():
    from modern8_apron import regional
    from modern8_baggage import hardcase
    hide("ev_dapron","seat_arm","seat_pan","seat_back","case","ev_board","ev_row")
    chrome=steel()
    navy=W.cloth("8 Airport blue",(.021,.043,.067),(.064,.093,.129),thread=.003)
    olive=W.cloth("8 Raincoat",(.083,.097,.046),(.173,.148,.054),thread=.0041)
    edge=M("8 Moulding",(.011,.016,.024),rough=.392)
    brass=M("8 Locks",(.389,.244,.091),rough=.34,metal=.68)
    red=W.cloth("8 Barrier",(.351,.013,.008),(.581,.038,.018),thread=.004)
    white=M("8 Marking",(.691,.637,.517),emit=(.361,.293,.189),emit_strength=.266)
    # Passing right through the now-shut concourse. One belt out of latch.
    for x in (-2.636,-.916,.961):
        rod("8 Post",(x,-.153,.011),(x,-.153,1.154),.027,chrome)
        rod("8 Stanchion",(x,-.153,.013),(x,-.153,.107),.167,edge,22,.035)
        rod("8 Reel",(x,-.153,1.046),(x,-.153,1.184),.044,edge,22)
        ring("8 Cap",(x,-.153,1.173),.041,.006,brass)
    profile("Webbing",red,lambda u,v:(-2.609+1.674*u,-.153+.018*sin(pi*u),
             1.052-.067*sin(pi*u)+.08*v),28,5,None,.003)
    for x in (-2.179,-1.514):
        print_on("8 Closed","CLOSED",(x,-.174,1.032),.054,white,(90,3 if x< -2. else -3,0))
    for i in range(3):
        for j in range(2):
            offset=-1.6 if j==0 else 1.4
            y=1.+2.*i
            for k in range(5):
                x=offset+.56*(k+.5)
                box("8 Seat",(.523,.502,.11),(x,y,.409),navy,.036,(2,0,0))
                box("8 Pad",(.513,.115,.531),(x,y+.237,.714),navy,.037,(-8,0,0))
                box("8 Rail",(.514,.121,.076),(x,y+.274,.97),edge,.021,(-8,0,0))
                for side in (-1,1):
                    ax=x+.269*side
                    wire("8 Bracket",[(ax,y-.163,.322),(ax,y-.196,.443),
                          (ax,y+.129,.472),(ax,y+.183,.531),(ax,y+.233,.917)],.014,chrome)
                if (i==1 and j==0)or k==0:continue
                low=.047 if i==1 and j==1 and k in (1,2) else .0
                wire("8 Short arm",[(x-.28,y+.128,.333),(x-.28,y+.117,.568-low),
                     (x-.28,y-.156,.598-low),(x-.28,y-.209,.339)],.016,chrome)
                box("8 Armrest",(.056,.33,.037),(x-.28,y-.027,.608-low),edge,.014)
    # A heavy wool scarf doubled over the traveller's lap. The fingers
    # settle on the fold as she lowers her ticket.
    scarf=W.cloth("8 Dove",(.058,.094,.153),(.101,.162,.239),thread=.0035)
    trim=W.cloth("8 Stripe",(.483,.376,.219),thread=.003)
    def drape(u,v):
        x=(u-.5)*.474
        z=.561-.221*(1.-v)**7.1-.117*(2.*u-1.)**8
        z+=.0051*sin(34*u+6*v)+.011*cos(9.*u+.431*v)+.0041*sin(71*u-4*v)
        seam=1.-max(0.,min(1.,(v-.154)/.137))
        seam=seam*seam*(3.-2.*seam)
        z+=.012*seam
        y=2.589+.469*v-.013*sin(13*u+3*v)-.019*seam
        return (2.24+x,y,z)
    wrap=profile("Lap",scarf,drape,73,42,None,.007)
    wrap.data.materials.append(trim)
    for p in wrap.data.polygons:
        y,x=divmod(p.index,73)
        if y in (1,4,5) or x in (1,3,69,71):p.material_index=1
    for i in range(39):
        x,y,z=drape(.013+.0254*i,0.)
        wire("8 Tassel",[(x,y,z),(x-.009*cos(i),y-.004,z-.026),
             (x+.005*sin(i),y+.006,z-.063+.009*cos(63.*i))],.0023,trim if i%7 in (0,1) else scarf)
    # A bundled coat on the seat supports the sleeping passenger's head.
    box("8 Ballast",(.346,.329,.134),(.134,3.013,.51),olive,.064,(2,0,-9))
    sphere("8 Knot",(.128,3.031,.548),.121,olive,(1.777,1.141,.468))
    for i in range(4):
        x=-.986+.124*i
        wire("8 Wrinkle",[(x,2.727,.582),(x+.031,2.911,.72),(x-.046,3.138,.617)],
              .013,olive)
    def wrap(u,v):
        x=-1.197+.893*u
        y=2.658+.583*v
        z=.731-.079*(1.-u)**2-.041*u+.022*sin(u*39+v*4)
        z+=.012*cos(7*v-23*u)+.181*u*u
        return x+.05*cos(8*v+6.*u),y,z-1.033*exp(-v*9.32)*.431-.123*exp(-11*(1.-v))
    profile("Raincoat",olive,wrap,77,37,None,.004)
    for i,(x,y,z,angle,tag) in enumerate(((2.82,3.012,.471,.073,"P33"),
                                     (1.624,2.626,.0,-.387,"A09"),
                                     (3.274,1.748,.0,.286,"D21"))):
        base=empty("8 Left luggage",(x,y,z))
        base.rotation_euler.z=angle
        base.scale=(.731,.794,.788)
        if i==1:
            base.scale=(.939,.996,.947)
            base.rotation_euler.y=pi*.5
            base.location.z=.34
        hardcase(base,((.181,.079,.047),(.038,.127,.109),(.153,.037,.028))[i],(.613,.507,.31),tag,i==0)
    # Rain running in the silicone channel and down the large panes.
    rain=M("8 Rain",(.044,.068,.111),rough=.082,spec=.794,metal=.524,
        emit=(.089,.164,.326),emit_strength=.627,alpha=.751)
    glass=M("8 Reflection",(.046,.066,.094),rough=.161,spec=.851,metal=.396,alpha=.112)
    for k in range(6):
        y=.711+k*1.5
        box("8 Glass",(.009,1.446,3.063),(5.476,y,1.991),glass,.0)
        box("8 Frame",(.086,1.472,.047),(5.451,y,2.871),edge,.006)
    rng=Random(881)
    for i in range(106):
        y,z=rng.uniform(1.749,8.981),rng.uniform(.68,3.516)
        r=rng.uniform(.0008,.0049)
        h=rng.uniform(.041,.448)
        wire("8 Streak",[(5.491,y+.011*sin(6*j+i),z-h*j/5)for j in range(6)],r,rain)
        if i%3==2:
            bead=sphere("8 Bead",(5.498,y,z),.013,rain,(.51,.88,1.811))
            key(bead,"location",[(120,(5.49,y,z)),(152,(5.49,y+.011,z-.51*h)),
                  (181,(5.49,y-.008,z-1.071*h))])
    # Nose of the last aircraft parked outside. Cold taxi lights and a
    # ramp beacon sweep over his silhouette. There is no movement at gate.
    jet=regional("NORTHWAY")
    jet.location=(18.238,13.781,.439)
    jet.rotation_euler.z=-1.786
    black=M("8 Apron",(.016,.026,.039),metal=.459,rough=.463)
    box("8 Apron",(73.,93.,.083),(32.,6.,-2.758),black,.003)
    blue=M("8 Taxi",(.041,.131,.341),emit=(.021,.196,1.),emit_strength=5.716)
    orange=M("8 Mark",(.361,.086,.018),emit=(1.,.386,.046),emit_strength=4.781)
    for j in range(3):
        for i in range(20):
            y=-7.73+i*2.261
            sphere("8 Lamp",(9.857+j*8.391,y,-2.51),.096,orange if j==1 else blue)
    bounce((10.327,6.421,4.173),(18.133,9.781,.47),(.437,.661,.84),2296.,5.671,True)
    bounce((16.017,.317,2.736),(17.177,5.214,-.328),(1.,.519,.151),731.,3.172,True)



def direct(tid,s,scene,actors,n):
    split_board()
    vestibule()
    # Amber metal blades and the reflected apron. The last flash is a
    # clearance beacon, not a jump cut. Room units shift to neutral blue.
    bounce((.94,6.141,3.08),(.17,8.281,2.31),(.846,.939,.981),64.,3.347,True)
    bounce((.0,8.06,2.28),(.0,2.11,.814),(1.,.114,.042),
        [(1,3.)]+[(f,15.+row*19.)for row,f in enumerate(SWITCH)],3.913)
    bounce((.617,1.603,1.616),(2.131,2.969,.859),(.534,.771,1.),47.,.897,True)
    bounce((1.791,2.149,1.183),(2.23,3.017,.88),(.416,.691,.91),15.,.511)
    bounce((-.881,1.476,1.933),(-.198,3.086,.746),(.372,.463,.639),42.,.926,True)
    bounce((-.314,4.631,3.745),(-.032,8.432,2.391),(.559,.691,.931),137.,1.766,True)
    bounce((2.19,4.151,1.841),(2.214,3.043,.718),(1.,.426,.136),
        [(1,9.),(61,21.),(98,32.),(118,34.),(133,23.),(154,31.),(177,24.)],.896,True)
    bounce((4.85,4.134,1.72),(4.979,5.23,1.24),(.964,.427,.154),39.,.571,True)
    bounce((5.192,3.119,1.192),(2.148,2.977,1.026),(.461,.702,.867),
        [(1,16.),(109,18.),(118,37.),(138,163.),(147,38.),(158,27.),(171,96.),(180,31.)],.974,True)
    bounce((-1.113,-.68,1.367),(-1.132,.107,1.121),(.666,.716,.945),4.183,.389)
    focus(scene,[(1,.851),(6,1.366),(12,3.117),(17,7.38),(22,9.227),
                 (91,8.936),(114,8.814),(127,6.412),(138,4.693),(149,3.271),
                 (163,2.978),(180,2.507)],4.936)
    exposure(scene,[(1,-.539),(9,-.43),(18,-.183),(46,-.097),(74,-.264),
            (113,-.463),(124,-.247),(136,.166),(147,.081),(156,.224),
            (171,.117),(179,.327)])


def postcast(tid,s,scene,actors,n):
    from modern8_contact import plant
    a=actors["patient"]
    collar_fit(a,.102)
    collar_fit(actors["extra0"],.102)
    collar_fit(actors["extra1"],-.005)
    # Hands are attached to the little rectangles torn from the printed
    # boarding pass. Keep the other hand under the wrist as she folds over.
    path=[(1,(2.34,2.812,.671),1.),(114,(2.339,2.8,.672),1.),
          (134,(2.381,2.811,.714),1.),(141,(2.375,2.809,.728),1.),
          (146,(2.318,2.791,.769),1.),(151,(2.299,2.773,.753),1.),
          (157,(2.364,2.731,.711),1.),(165,(2.362,2.749,.703),1.),
          (170,(2.361,2.787,.697),1.),(179,(2.369,2.791,.677),1.)]
    plant(a,"Left",path,[(1,(2.439,2.968,.628)),(132,(2.467,3.026,.655)),
                  (151,(2.463,2.978,.667)),(173,(2.431,2.974,.576))])
    other=[(1,(2.106,2.867,.635),1.),(119,(2.098,2.877,.641),1.),
           (131,(2.179,2.79,.648),1.),(143,(2.128,2.81,.624),1.),
           (157,(2.109,2.795,.623),1.),(170,(2.11,2.813,.614),1.),(180,(2.11,2.85,.597),1.)]
    plant(a,"Right",other,[(1,(1.978,2.966,.713)),(113,(1.985,2.959,.684)),
                 (136,(1.993,2.907,.68)),(178,(2.001,2.913,.597))])
    from modern8_watch import align
    align(a,"Right",lambda f:Quaternion(U,-1.27+.074*sin(.127*f))
       @Quaternion((.0,1.,.0),H.keyed([(1,.109),(128,.2),(145,.19),(167,.132),(179,.01)],f))
       @Quaternion((1.,.0,.0),H.keyed([(1,.339),(121,.221),(130,.141),(143,.173),
          (159,.124),(171,.201),(180,.317)],f)))
    target=empty("8 Wrist")
    c=a["arm"].pose.bones["LeftHand"].constraints.new("COPY_ROTATION")
    c.owner_space=c.target_space="WORLD"
    c.target=target
    target.rotation_mode="QUATERNION"
    matrices=[]
    for j,m in enumerate(glove_space(a,"Left")):
        f=j+1
        t=H.keyed([(1,-.317),(110,-.41),(128,-.167),(145,-.376),
                   (155,-.079),(163,.119),(170,.029),(180,.176)],f)
        # +X fingers diagonally forward, +Y index up, +Z left palm in.
        r=Quaternion(U,-3.009+.139*sin(f*.117))@Quaternion((.0,1.,.0),t)@Quaternion((1.,.0,.0),1.904)
        q=r@m.to_quaternion().inverted()@a["mats"]["LeftHand"][j].to_quaternion()
        if q.dot(target.rotation_quaternion)<0.:q.negate()
        target.rotation_quaternion=q
        target.keyframe_insert("rotation_quaternion",frame=f)
        matrices.append(Matrix.Translation(m.translation)@r.to_matrix().to_4x4())
    slip=empty("8 NW742")
    fasten(slip,matrices,(.102,.061,.043),Matrix.Rotation(-.31,4,'Y'))
    cream=M("8 Receipt",(.737,.713,.647),rough=.738)
    ink=M("8 Receipt ink",(.024,.043,.116),rough=.479)
    rust=M("8 Orange stripe",(.871,.241,.013),rough=.536)
    box("8 Boarding pass",(.101,.179,.0021),(.0,.0,.0),cream,.0005,parent=slip)
    for k in (-1,1):
        box("8 Stripe",(.096,.041,.002),(.0,.061,.0011*k),rust,.0004,parent=slip)
        r=(0,0,0)if k==1 else (0,180,0)
        print_on("8 Seat","742",(.0,.061,.0023*k),.031,ink,r,slip)
        print_on("8 Stub","B16",(.0,.021,.0023*k),.018,ink,r,slip)
        for i in range(7):
            box("8 Text",(.081,.003,.001),(.0,-.011-.009*i,.0012*k),ink,0.,parent=slip)

