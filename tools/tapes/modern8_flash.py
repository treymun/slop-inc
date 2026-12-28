"""A miniature VNB studio inside the living-room console. No inserted
video. The newsreader, screen glass, captions, viewer and remote share one
physical focus throw and one continuous camera move.
"""
from modern8_bed import *


LEVELS=("677557"
        "6257762 14888887754 7982   577"
        "7651     772  153  588873111  ")


def prepare(tid,s):
    slate(s,"vhs","A news flash breaks into the evening. A man on VNB confirms the alert. The woman on the sofa sits forward when she hears it and cups her hand over her mouth.",
          [(1,"faint late-evening television and flyback"),(7,"remote clicked off camera"),
           (13,"news ident stinger"),(34,"VNB public read. desk_modern_flash second sentence, starting at 1.8s"),
           (50,"confirmed"),(62,"update"),(72,"at the"),(80,"desk"),
           (99,"reader closes mouth, TV continues muted behind the operator"),
           (118,"lamp fizz"),(131,"filament clicks and goes out"),(139,"weight shifts in cushion"),
           (149,"stifled intake of breath"),(165,"slowly drawn breath against the hand")])
    s["scan8"].update(strain=8,wear=.811,pickup=.829)
    s.update(fx={},props={},ambient_scale=.039,light_scale=.147)
    s["set_opts"].update(flamp_mult=.0,tv_glow=.0,tlamp_e=.0,fill_mult=.09)
    s.pop("reach",None)
    s.pop("pose_add",None)
    act(s,1,"dread",[(1,.046),(69,.126),(99,.248),(119,.313),(126,.533),(139,.794),
            (147,.913),(153,.758),(169,.887),(179,.571)],
        [(1,.027,.096),(84,.013,-.046),(118,.166,.086),(132,.073,-.119),(140,-.123,.107),
         (152,.447,-.226),(163,.134,-.027),(169,-.121,.024),(179,.034,-.073)],
        blink=[31,65,99,129,144,154,171],cut="bob02",outfit="cardigan",dye=4,
        gripL=[(1,.374),(114,.34),(132,.293),(149,.203),(157,.26),(172,.273)],
        gripR=[(1,.314),(115,.319),(138,.393),(163,.347),(179,.308)])
    pose(s,"Head","x",[(1,-19),(82,-21),(116,-26),(128,-27),(148,-23),(161,-33),(178,-22)])
    pose(s,"Head","y",[(1,6),(82,2),(116,-13),(134,-21),(143,-17),(161,-26),(179,-21)])
    pose(s,"Spine02","x",[(1,-3),(106,-5),(129,2),(148,8),(172,11),(180,13)])
    presenter=dict(char="office",glb="office_lib0.glb",pos=(0.,0.,0.),yaw=90,
        clips=[{"clip":"Mirror_Viewing","src":"gown_lib0.glb","from":0,"to":12,"speed":.067}])
    assert len(LEVELS)==66
    vowels=[(1,.0),(33,.0)]+[(34+j,(int(ch) if ch.isdigit() else 0)*.076) for j,ch in enumerate(LEVELS)]+[(100,.0),(151,.0)]
    act(presenter,8,"speak",vowels,
        [(1,.0,.0),(41,-.11,.035),(58,.0,-.017),(76,.086,.06),(90,.0,-.067),(99,-.249,-.389)],
        blink=[41,75,98],shirt="midnight",tie=True,lived=True,wear=.44,tuck=True,
        pocket=False,cut="short02")
    pose(presenter,"Head","x",[(1,0),(33,1),(44,-3),(54,-1),(62,1),(76,-3),(86,-1),(99,4),(119,2)])
    pose(presenter,"Head","y",[(1,0),(34,1),(54,-3),(67,-1),(79,2),(86,3),(97,8),(114,1)])
    s["extras"]=[presenter]
    mark(s,[(1,(-.597,.283,.961),(-1.839,.295,.917)),
      (19,(-.657,.309,.934),(-1.848,.302,.918)),
      (34,(-.699,.324,.928),(-1.856,.291,.913)),
      (65,(-.741,.331,.927),(-1.872,.292,.924)),
      (93,(-.743,.292,.906),(-1.876,.298,.917)),
      (99,(-.731,.277,.914),(-1.846,.314,.934)),
      (106,(-.706,.206,.973),(-1.341,.824,1.044)),
      (113,(-.583,.054,1.06),(-.361,1.19,1.024)),
      (121,(-.473,-.183,1.132),(.436,.957,.91)),
      (127,(-.419,-.344,1.146),(.719,.881,.899)),
      (139,(-.381,-.376,1.11),(.783,.857,.929)),
      (152,(-.332,-.343,1.063),(.774,.859,.958)),
      (165,(-.281,-.327,1.073),(.741,.857,.949)),
      (180,(-.269,-.319,1.071),(.736,.862,.933))],
       [(1,42),(17,46),(34,47),(56,45),(88,47),(102,42),(114,31),
        (123,34),(137,48),(151,61),(176,69)],.0031,1.11,668)


def set_in_set():
    hide("ev_tv","dm_sframe","dm_vhs","dm_remote")
    shell=M("8 TV body",(.039,.041,.043),rough=.48,metal=.146)
    surround=M("8 Inner rim",(.016,.019,.022),rough=.351,spec=.678)
    grille=M("8 Tin",(.163,.153,.148),rough=.391,metal=.717)
    wood=M("8 Console",(.16,.098,.047),rough=.711,tex="planks.png",tile=.337)
    black=M("8 Grille",(.009,.009,.009),rough=.616)
    red=M("8 Red card",(.381,.013,.016),emit=(.681,.037,.014),emit_strength=1.231)
    white=M("8 Teletext",(.692,.711,.669),emit=(.891,.971,1.),emit_strength=2.34)
    yellow=M("8 Amber chyron",(.634,.381,.012),emit=(1.,.641,.019),emit_strength=1.72)
    blue=M("8 World",(.017,.036,.267),emit=(.014,.062,.301),emit_strength=1.1)
    sky=M("8 Studio",(.051,.11,.244),emit=(.013,.192,.574),emit_strength=.911)
    line=M("8 Studio trim",(.142,.229,.37),emit=(.176,.316,.574),emit_strength=1.13)
    pivot=empty("8 VNB",(-1.799,.299,.917))
    pivot.rotation_euler.z=pi*.5
    # Local TV coordinates are X to screen right and Z to screen top.
    for j in (-1,1):
        x=j*.383
        box("8 Sides",(.131,.089,.716),(x,-.001,-.058),shell,.023,parent=pivot)
        box("8 Sides",(.041,.498,.716),(j*.47,.275,-.058),shell,.017,parent=pivot)
        box("8 Chamfer",(.029,.051,.522),(j*.332,-.021,0.),surround,.013,parent=pivot)
        box("8 Vent",(.069,.036,.411),(j*.397,-.049,-.009),black,.011,parent=pivot)
        for k in range(37):
            box("8 Vent",(.067,.003,.003),(j*.397,-.068,-.208+.011*k),grille,0.,parent=pivot)
        box("8 Frame",(.722,.059,.041),(0.,-.023,j*.26),surround,.016,parent=pivot)
    box("8 Top",(.746,.088,.073),(0.,.003,.292),shell,.017,parent=pivot)
    box("8 Top",(.891,.483,.079),(0.,.278,.372),shell,.016,parent=pivot)
    box("8 Lower",(.786,.553,.164),(0.,.226,-.332),shell,.024,parent=pivot)
    print_on("8 Maker","T E L E M A T I C",(.0,-.054,-.303),.02,grille,parent=pivot)
    for i in range(6):
        box("8 Button",(.024,.019,.013),(.129+i*.032,-.058,-.364),grille,.004,parent=pivot)
    sphere("8 Pilot",(-.312,-.056,-.347),.007,red,parent=pivot)
    wire("8 Cord",[(-.42,.409,-.31),(-.482,.318,-.466),(-.554,.288,-.739),
               (-.495,.461,-.911),(-.688,.617,-.913)],.008,black,pivot)
    # Studio physically behind both slates. The backing is bright blue,
    # while the screen rim casts a narrow shadow onto the newsreader.
    box("8 Back cloth",(.942,.019,.78),(0.,.532,-.009),blue,.008,parent=pivot)
    rng=Random(117)
    for i in range(22):
        h=rng.uniform(.184,.557)
        x=-.429+.041*i
        box("8 Skyline",(.037,.006,h),(x,.516,h*.5-.324),sky,.002,parent=pivot)
        for z in range(int(h/.049)):
            if rng.random()<.529:
                box("8 Window",(.023,.006,.011),(x,.509,-.291+.049*z),line,.002,parent=pivot)
    for i in range(5):
        box("8 Reflected bar",(.916,.014,.005),(0.,.509,.161+i*.044),line,.001,parent=pivot)
    # A real raised ident, followed by the studio and its lower third.
    slug=empty("8 Newsflash")
    slug.parent=pivot
    base=empty("8 Live")
    base.parent=pivot
    box("8 Ident",(.713,.013,.511),(0.,.028,.0),red,.001,parent=slug)
    for i in range(14):
        box("8 Wipe",(.023,.006,.557),(-.334+.051*i,.017,.0),blue,0.,(0,23,0),slug)
    box("8 Banner",(.688,.016,.226),(0.,.0,.0),red,.004,parent=slug)
    box("8 Band",(.651,.009,.063),(0.,-.011,.059),white,.002,parent=slug)
    print_on("8 Slug","NEWSFLASH",(.0,-.017,.059),.067,red,parent=slug)
    print_on("8 Title","OUTBREAK",(.0,-.017,-.039),.1,white,parent=slug)
    for child in (slug,base):
        box("8 Logo",(.104,.011,.047),(-.231,-.034,.184),blue,.002,parent=child)
        print_on("8 Logo","VNB",(-.231,-.041,.184),.037,white,parent=child)
        box("8 Logo",(.107,.009,.047),(.223,-.034,.184),red,.002,parent=child)
        print_on("8 Logo","LIVE",(.223,-.04,.184),.034,white,parent=child)
    box("8 Red strip",(.652,.009,.078),(0.,-.017,-.117),red,.002,parent=base)
    box("8 Blue strip",(.654,.009,.067),(0.,-.019,-.186),blue,.002,parent=base)
    print_on("8 Alert","NEW DISEASE",(.0,-.023,-.116),.063,white,parent=base)
    print_on("8 Alert","HOSPITALS  ON  ALERT",(.0,-.025,-.184),.039,yellow,parent=base)
    key(slug,"scale",[(33,(1.,1.,1.)),(34,(0.,0.,0.))])
    key(base,"scale",[(33,(0.,0.,0.)),(34,(1.,1.,1.))])
    # Raster ribs cross lettering too, much finer than the home tape.
    ribs=M("8 Phosphor gap",(.037,.058,.101),rough=.415,alpha=.224)
    for k in range(110):
        z=-.24+.0044*k
        wire("8 Scan line",[(x,-.058+.146*x*x+.111*z*z,z)for x in
             (-.327,-.213,-.061,.0,.078,.186,.327)],.00048,ribs,pivot)
    # Low-powered studio lighting inside the console.
    bounce((-1.857,.197,1.171),(-2.094,.301,.983),(.896,.882,.95),9.12,.146,True)
    bounce((-1.838,.437,1.065),(-2.137,.311,1.018),(.776,.817,.948),5.64,.158)
    bounce((-2.267,.417,1.218),(-2.072,.312,.994),(.247,.378,.777),7.716,.11)
    bounce((-1.309,.541,1.549),(-1.838,.377,1.014),(.364,.52,.817),8.311,.416,True)


def huddle():
    from modern8_parlour import lampstand
    hide("ev_sofa","ev_throw","flamp","dm_cushion","dm_phone","dm_lamp","dm_remote","painting",
         "leaf","stem","pot","dm_pic","dm_frame")
    upholstery=W.cloth("8 Woven",(.063,.039,.047),(.137,.066,.041),thread=.004)
    raised=W.cloth("8 Tuft",(.196,.086,.049),(.246,.127,.072),thread=.0048)
    cream=W.cloth("8 Cream",(.483,.391,.267),(.751,.579,.397),thread=.003)
    green=W.cloth("8 Plaid",(.051,.089,.067),(.132,.207,.137),thread=.004)
    box("8 Loveseat",(.841,2.089,.269),(.858,.672,.224),upholstery,.068)
    for y in (.244,1.082):
        box("8 Cushion",(.672,.831,.177),(.762,y,.393),upholstery,.061)
        box("8 Squab",(.223,.822,.684),(1.14,y,.686),upholstery,.087,(0,13,0))
        # Follow the padded, tilted front rather than projecting straight
        # runs through the bevel. Return each end inside the seam.
        def seam(u,v,sink):
            return V((1.14,y,.686))+Quaternion((0.,1.,.0),radians(13))@V((-.112+sink,u,v))
        for j in range(7):
            for k in (-1,1):
                z=-.231+j*.076+k*.003
                wire("8 Horizontal",[seam(i*.036,z,max(.0,abs(i)-9.)**2*.013)
                  for i in range(-10,11)],.0016,raised,smooth=False)
        for j in range(4):
            v=-.229+j*.154
            wire("8 Vertical",[seam(v,.028*i,max(.0,abs(i)-9.)**2*.019)
              for i in range(-10,11)],.0017,raised,smooth=False)
    for y in (-.267,1.651):
        box("8 Armrest",(.829,.237,.521),(.783,y,.42),upholstery,.092)
    def shawl(u,v):
        # Across both knees, under the remote, down to the carpet.
        x=H.keyed([(0,.193),(.363,.284),(.573,.334),(.659,.402),
              (.913,.791),(1.,.976)],v)
        x+=.014*sin(19*u+v*6)+.021*cos(33*u+v*4)*(1.-v)+.017*sin(9*u)
        y=.509+.683*u+.021*sin(5.*v+u*4.36)
        z=H.keyed([(0,.041),(.463,.469),(.637,.563),(.756,.566),
             (.892,.579),(.955,.502),(1.,.399)],v)
        fold=exp(-((u-.31)/.134)**2)+.84*exp(-((u-.661)/.14)**2)
        z+=.013*sin(u*29.+v*5.)+.006*cos(u*49.-v*3.)+.043*fold*min(1.,2*v)
        z-=(.139*(1.-u)**9+.121*u**8)*min(1.,v*2.)
        z+=.119*max(.0,1.-v/.47)*((1.-u)**9+u**8)
        return x,y,z
    profile("Blanket",green,shawl,81,44,None,.003)
    for i in range(8):
        t=.064+.113*i
        piping("Plaid",cream,shawl,[(t,j/33)for j in range(34)],.0023,None)
    for j in (2,3,6,14,15,17,23,24,32,39):
        piping("Stripe",cream,shawl,[(i/77,j/44) for i in range(78)],.0019,None)
    for i in range(41):
        p=V(shawl(i/40,0.))
        wire("8 Tassel",[p,p+V((.003,.001,-.024)),p+V((.017,.008*sin(i),-.054))],.0021,cream)
    lampstand((.419,1.843,1.34),[(1,8.),(117,14.),(120,3.),(122,11.),(129,14.),
                             (131,.0),(133,4.),(135,.0)],True)
    # Worn framed embroidery, an old coat and a line of paper ticket stubs.
    timber=M("8 Wood",(.102,.051,.024),rough=.713)
    for i,(x,z) in enumerate(((-.756,1.208),(-.278,1.582),(-.142,1.113))):
        box("8 Frame",(.323,.036,.317),(x,2.178,z),timber,.018,(0,2,0))
        box("8 Mat",(.268,.026,.266),(x,2.149,z),cream,.006,(0,2,0))
        for j in range(9):
            a=tau*j/9
            sphere("8 Pressed petals",(x+.067*cos(a),2.136,z+.072*sin(a)),
                  .026,green if j%2 else raised,(.891,.181,1.427))
    ruffle("8 Old coat",1.461,2.077,1.827,.399,.964,raised,5,.036,.279,71)


def direct(tid,s,scene,actors,n):
    set_in_set()
    huddle()
    # The TV is the only cool source in the room. A warm lamp fails
    # during the swing, leaving the skin tone in the blue of the report.
    cathode=lamp("8 Room spill","AREA",(-1.464,.294,.916),(.48,.688,1.),1.,.572)
    aim(cathode,(.812,.941,1.0))
    key(cathode.data,"color",[(1,(1.,.26,.147)),(33,(1.,.213,.09)),(34,(.379,.616,1.)),
        (105,(.36,.629,1.)),(108,(.691,.413,.431)),(119,(.428,.689,1.)),
        (148,(.324,.441,.771)),(156,(.337,.621,.923)),(174,(.49,.682,.9))])
    intensity(cathode,[(1,26.),(37,33.),(68,29.),(93,33.),(118,37.),(137,44.),
            (149,34.),(157,55.),(177,48.)])
    bounce((1.834,-.232,1.621),(.777,.917,.919),(.267,.461,.769),19.,.621)
    bounce((1.013,1.592,1.34),(.877,.891,1.023),(1.,.472,.11),
        [(1,3.),(115,5.),(121,2.7),(129,4.5),(131,.0),(133,2.),(135,.0)],.471)
    bounce((-.138,1.083,1.112),(.797,.871,1.032),(.41,.691,.978),
        [(1,0.),(108,.0),(119,3.),(133,5.),(153,4.),(166,3.),(176,5.)],.524)
    focus(scene,[(1,1.23),(27,1.19),(34,1.26),(58,1.194),(92,1.184),
             (108,1.153),(118,1.413),(137,1.726),(152,1.507),(171,1.43)],5.471)
    exposure(scene,[(1,-.726),(18,-.494),(32,-.509),(48,-.181),(81,-.291),
             (103,-.191),(112,-.07),(121,.059),(137,.147),(157,.207),(179,.216)])


def postcast(tid,s,scene,actors,n):
    from modern8_contact import plant
    a=actors["patient"]
    presenter=actors["extra0"]
    collar_fit(a,.102)
    # The lower body is covered entirely by the jointed knee blanket.
    # Suppress the original rigid skirt, which cuts through both cushions.
    for m in a["meshes"]:m.hide_render=True
    collar_fit(presenter,-.005)
    scale=.761
    tiny=empty("8 Miniature",(-2.081,.297,-.253))
    tiny.scale=(scale,)*3
    presenter["root"].parent=tiny
    # Tuck the remote into her other hand. The blue and amber buttons can
    # be seen on the way around the table rather than in the final close-up.
    path=[(1,(.658,1.016,.748),1.),(82,(.632,1.043,.749),1.),
          (128,(.643,.997,.764),1.),(179,(.673,1.031,.754),1.)]
    plant(a,"Right",path,[(1,(.827,1.118,.666)),(141,(.758,1.081,.681))])
    remote=empty("8 Remote")
    # Inclined between the bent thumb and fingers. Check clearance in
    # the full range of the grip, including its brief squeeze.
    roll=Matrix.Rotation(.324,4,"X")@Matrix.Rotation(.586,4,"Y")@Matrix.Rotation(-.022,4,"Z")
    fasten(remote,glove_space(a),(.0897,.011,-.0492),roll)
    ink=M("8 Bakelite",(.012,.014,.015),rough=.412)
    keys=M("8 Grey keys",(.261,.283,.267),rough=.826)
    amber=M("8 Ochre",(.441,.293,.044),rough=.697)
    box("8 Wand",(.043,.184,.019),(.0,.0,.0),ink,.004,parent=remote)
    for i in range(3):
        for j in range(3):
            box("8 Key",(.009,.009,.005),(-.013+.013*i,.049+j*.016,.011),
                amber if j==2 else keys,.002,parent=remote)
    wrist=[]
    guides=[]
    reaches=[]
    strength=[(1,0.),(128,0.),(134,.199),(144,.87),(149,1.),(172,1.),(180,.961)]
    nose_tip=nose(a)
    for j,m in enumerate(skin_frames(a,"Head")):
        f=j+1
        amount=H.keyed(strength,f)
        local=Matrix(((-1.,0.,0.),(0.,0.,1.),(0.,1.,0.))).to_quaternion()
        palm=m.to_quaternion()@Quaternion(V((0.,1.,0.)),.476)@local
        target=m@(nose_tip+V((.03,-.004,-.069)))
        p=target-palm@V((.081,0.,0.))
        p.x-=.164*sin(pi*amount)
        p.z-=.061*(1.-amount)
        rest=V(H.keyed([(1,(.656,.561,.704)),(129,(.612,.548,.697))],f))
        wrist.append((f,tuple(rest.lerp(p,amount)),1.))
        guides.append((f,(.713,.607,.728)))
        reaches.append(palm)
    plant(a,"Left",wrist,guides)
    target=empty("8 Cover")
    target.rotation_mode="QUATERNION"
    c=a["arm"].pose.bones["LeftHand"].constraints.new("COPY_ROTATION")
    c.owner_space=c.target_space="WORLD"
    c.target=target
    key(c,"influence",strength)
    for j,m in enumerate(glove_space(a,"Left")):
        q=reaches[j]@m.to_quaternion().inverted()@a["mats"]["LeftHand"][j].to_quaternion()
        if q.dot(target.rotation_quaternion)<0.:q.negate()
        target.rotation_quaternion=q
        target.keyframe_insert("rotation_quaternion",frame=j+1)

