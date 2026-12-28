"""April 10, 2019. Aides' press-pool video off the shoulder of Camera B.
The lens follows that operator's monitor onto an audience full of phones.
The still changes on both displays, with the monitor three frames behind.
"""
from modern8_bed import *
from modern8_stands import gallery,spectator,ensemble


def prepare(tid,s):
    slate(s,"stream","Camera B. A tally light, a slip of focus, the new picture. Reporters' hands and screens make a low skyline below the podium.",
       [(1,"amplifier air, cloth on the microphone"),(7,"folding chair in the aisle"),
        (14,"muffled cue from producer nearby"),(22,"wait and freeze in the hall"),
        (28,"pencil hits floor"),(43,"presenter inhales"),
        (45,"click on projector change"),(48,"camera servo corrects"),
        (54,"scattered shutters on left"),(62,"a gasp, then applause around recorder"),
        (69,"second shutter burst, near"),(83,"short servo whirr as lens runs in"),
        (98,"snappers fire in a cluster"),(113,"applause swells as shutters quicken"),
        (135,"somebody calls from crowd"),(149,"another shutter")])
    s["extras"]=s["extras"][2:4]
    o=gallery(s,2)
    o.update(snappers=[],stage_e=1310.,panel_e=324.,over_e=102.,screen_s=1.43,fill=.937)
    s.update(ambient_scale=.438,light_scale=.83,props={},fx={},pos=(-2.113,1.588,.0),yaw=194.)
    s["scan8"].update(flare=98,handset=18,wear=.47,pickup=.853)
    act(s,6,"calm",[(1,.24),(11,.15),(23,.28),(48,.612),(66,.337),(92,.417)],
        [(1,.276,-.119),(17,.384,-.241),(27,.27,.318),(56,.512,.124)],
        cut="short02",shirt="blue",tuck=True,lived=True,pocket=False,
        blink=[15,37,49,89,124],gripR=[(1,.659),(9,.537),(23,.77),(42,.661),(62,.819),(138,.681)])
    pose(s,"Head","x",[(1,11),(16,8),(26,-7),(39,-13),(53,-5),(82,13),(117,-13)])
    pose(s,"Head","y",[(1,-18),(23,-26),(42,-12),(86,-21),(116,-4)])
    p,q=s["extras"]
    p.update(pos=(-1.426,12.763,.647),yaw=21)
    q.update(pos=(1.153,12.639,.716),yaw=-11)
    q["clips"][0].update({"from":8,"to":66})
    act(p,13,"calm",[(1,.16),(23,.36),(35,.19),(44,.77),(52,.29),(101,.31),(143,.37)],
         [(1,-.31,-.11),(32,.46,-.51),(42,-.39,.12),(64,.719,.31),(83,.77,.423),
          (104,-.491,-.083),(138,.219,-.281)],cut="short04",shirt="oxford",tie=True,
          lived=True,wear=.691,lod="support",gripL=[(1,.41),(42,.12),(69,.137),(93,.06),(107,.317)],
          blink=[12,21,48,73,95,127,143])
    act(q,4,"calm",[(1,.27),(26,.12),(46,.74),(49,.273),(81,.651),(97,.31),(117,.23)],
         [(1,.49,-.26),(38,-.311,-.31),(49,-.741,.571),(87,-.61,.291),(127,.441,-.123)],
         cut="ponytail01",outfit="cardigan",dye=3,lod="support",blink=[17,41,57,86,127,149],
         gripR=[(1,.271),(47,.139),(62,.067)],gripL=[(1,.433),(61,.052)])
    for person,sign in ((p,1.),(q,-1.)):
        pose(person,"Head","x",[(1,11),(39,6),(43,-6),(55,-21),(88,-11),(127,2),(136,11)])
        pose(person,"Head","y",[(1,-4*sign),(24,-14*sign),(38,-18*sign),
           (54,51*sign),(86,44*sign),(104,17*sign),(143,-16*sign)])
        pose(person,"Spine01","z",[(1,-11*sign),(39,-9*sign),(58,36*sign),
                   (72,29*sign),(89,31*sign),(109,-14*sign),(132,-3*sign)])
    mark(s,[(1,(-1.396,.7,1.639),(-1.707,1.815,1.636)),
          (10,(-1.356,.744,1.649),(-1.699,1.794,1.682)),
          (18,(-1.259,.819,1.803),(-1.611,2.389,1.713)),
          (27,(-1.087,1.018,1.974),(-.951,8.137,2.586)),
          (33,(-1.031,1.14,1.963),(-.732,13.636,2.784)),
          (43,(-1.007,1.167,1.914),(-.343,13.733,2.953)),
          (51,(-1.029,1.166,1.883),(-.637,13.641,2.817)),
          (65,(-.947,1.189,1.971),(-.423,13.896,3.132)),
          (74,(-.929,1.193,1.96),(-.237,14.001,3.039)),
          (90,(-.882,1.316,2.104),(.411,14.216,3.616)),
          (104,(-.954,1.273,2.166),(-.119,14.694,3.483)),
          (117,(-.911,1.246,2.123),(-.111,14.524,3.477)),
          (134,(-.94,1.176,2.011),(.256,14.313,3.12)),
          (150,(-.908,1.197,2.086),(.097,14.366,3.269))],
          [(1,54),(12,47),(25,23),(56,30),(70,29),(74,33),(91,65),
            (109,63),(128,48),(150,46)],.0031,-.573,1371)


def pool():
    stand=empty("8 Second unit",(-1.696,2.047,1.666))
    stand.rotation_euler.z=-.116
    camera=empty("8 ENG")
    camera.parent=stand
    key(camera,"rotation_euler",[(1,(.035,.0,-.019)),(19,(.043,.0,-.015)),(41,(.08,.0,.0)),
           (49,(.089,.0,.017)),(79,(.096,.0,.019)),(121,(.084,.0,.015)),(150,(.072,.0,.016))])
    black=M("8 Satin black",(.012,.014,.018),rough=.319)
    dark=M("8 Charcoal",(.052,.056,.063),rough=.461)
    metal=steel()
    rub=rubber()
    label=M("8 White ink",(.49,.578,.573),rough=.791,emit=(.52,.599,.632),emit_strength=.317)
    slot=M("8 Grille",(.004,.008,.007),rough=.613)
    red=M("8 Tally",(.581,.004,.018),emit=(1.,.007,.014),emit_strength=.096)
    green=M("8 Ready",(.043,.594,.368),emit=(.091,1.,.438),emit_strength=1.614)
    for i in range(3):
        a=i*tau/3
        off=V((sin(a),cos(a),0))
        rod("8 Tripod",off*.052-.211*U,off*.496-1.67*U,.03,black,parent=stand)
        rod("8 Tripod",off*.106-.347*U,off*.376-1.192*U,.035,metal,parent=stand)
        rod("8 Brace",off*.091-.082*U,off*.122-.317*U,.009,rub,parent=stand)
    box("8 Tilt",(.191,.263,.183),(.0,.0,-.193),black,.031,parent=stand)
    box("8 Chassis",(.173,.559,.184),(.0,.041,-.014),black,.024,parent=camera)
    box("8 Power",(.143,.089,.157),(.0,-.219,-.014),dark,.013,parent=camera)
    box("8 Cover",(.152,.057,.117),(.0,-.241,-.0),rub,.009,parent=camera)
    for i in range(9):
        box("8 Fin",(.009,.007,.089),(-.052+.013*i,-.269,-.0),slot,.002,parent=camera)
    for j,(y,r,r2,mat) in enumerate([(.287,.071,.084,black),(.344,.093,.084,metal),
                (.366,.089,.096,rub),(.441,.091,.106,dark),(.513,.092,.128,black)]):
        rod("8 Zoom",(.0,y,.0),(.0,y+.073,.0),r,mat,29,r2,camera)
    rod("8 Pedestal",(.0,.0,.03),(.0,-.09,.153),.023,dark,parent=camera)
    box("8 Monitor",(.343,.049,.191),(.0,-.088,.166),black,.013,parent=camera)
    box("8 Matte",(.33,.024,.179),(.0,-.109,.167),dark,.007,parent=camera)
    box("8 Matte",(.312,.014,.161),(.0,-.119,.167),slot,.004,parent=camera)
    # The pool operator has the direct slide feed with embedded indicators.
    slide=H.cell_screen("8 Slide feed","hi_slide_bh.png",2,[[0,0],[48,1]],
        .198,.148,(.0,-.127,.167),.989)
    slide.parent=camera
    for j,text in enumerate(("PGM","02","EVT","9:07")):
        print_on("8 OSD",text,(-.123,-.128,.227-.037*j),.014,green if j==0 else label,parent=camera)
    for i in range(12):
        box("8 Modulation",(.017,.002,.006),(.132,-.127,.11+.009*i),green if i<7 else rub,0.,parent=camera)
    box("8 LED",(.073,.017,.024),(.0,-.087,.27),red,.006,parent=camera)
    glow(red,[(1,.18),(8,.24),(9,6.8),(11,4.967)])
    tally=lamp("8 Tally","POINT",(.0,-.105,.276),(1.,.009,.007),.41,.047)
    tally.parent=camera
    intensity(tally,[(1,.0),(8,.0),(9,.21),(16,.14)])
    print_on("8 Mark","POOL   B",(.0,-.269,-.07),.023,label,parent=camera)
    for j in range(2):
        wire("8 Coax",[(.069-j*.014,.121,.134),(.146,-.074,.041),(.071,-.274,-.065),
            (.117,-.33,-.291),(.138,-.174,-.36),(.085,-.074,-.173)],.005,rub,camera)
    rod("8 Boom",(-.051,.0,-.16),(-.151,-.367,-.301),.012,metal,parent=stand)
    rod("8 Grip",(-.12,-.261,-.256),(-.179,-.462,-.336),.022,dark,parent=stand)


def platform():
    hide("pr_tvcam","pr_tvleg")
    cold=M("8 Track",(.023,.051,.114),metal=.78,rough=.271)
    white=M("8 White",(.639,.681,.686),emit=(.513,.687,1.),emit_strength=.391)
    blue=M("8 Stage",(.079,.117,.23),emit=(.041,.166,.673),emit_strength=.431)
    gold=M("8 Flyer",(.663,.392,.16),emit=(.924,.467,.113),emit_strength=.516)
    cloth=W.cloth("8 Theatre black",(.007,.008,.013),(.019,.017,.024))
    for sign in (-1,1):
        for x in (3.47,6.467,8.271):
            cx=x*sign
            for k in range(2):
                rod("8 Tube",(cx-.124+.248*k,14.976,.617),(cx-.124+.248*k,14.976,5.95),.027,cold)
            for k in range(18):
                r=.124*(-1.)**k
                rod("8 Brace",(cx-r,14.976,.617+.292*k),(cx+r,14.976,.909+.292*k),.012,cold)
        profile("Wing",cloth,lambda u,v:(sign*(6.613+7.91*u),14.312+.124*sin(124*u),
            .613+5.473*v),192,12,None)
        x=4.97*sign
        box("8 Banner",(2.326,.052,4.791),(x,15.076,3.479),blue,.014)
        for j in range(4):
            ring("8 Radio",(x,15.037,4.091),.576-j*.079,.013,gold,(.0,1.,.0),facets=48)
        rod("8 Orbit",(x-.624,15.034,3.812),(x+.629,15.034,4.37),.027,white)
        for z,text,h in ((3.184,"EVENT",.299),(2.884,"HORIZON",.304),(2.546,"TELESCOPE",.227),
                     (1.842,"2019",.373)):
            print_on("8 Event",text,(x,15.035,z),h,white)
        bounce((x,14.221,.747),(x,15.11,4.294),(.273,.477,1.),211.,.68)
    for j in range(9):
        x=(j-4)*2.167
        mat=white if j%2 else blue
        box("8 Edge",(2.08,.041,.047),(x,9.48,.564),mat,.009)
    for k,(x,y) in enumerate([(-4.2,11.593),(-1.4,11.593),(1.4,11.593),(4.2,11.593)]):
        print_on("8 Placard",("ARRAY","IMAGING","OPTICS","SCIENCE")[k],(x-.15,y,1.429),.082,cold)
        rod("8 Mic",(x+.25,11.81,1.641),(x+.25,11.884,1.74),.026,cold)
    print_on("8 Panel","MESSIER  87      /      RADIO  IMAGING",(.0,11.589,1.058),.199,white)
    # A short, unblocked caption between the presenters' eye-lines.
    black,nt,out=H.node_mat("8 Black")
    em=nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value=(.0,.0,.0,1.)
    nt.links.new(em.outputs[0],out.inputs["Surface"])
    strip=box("8 Matting",(6.397,.009,.612),(.0,15.823,1.506),black,.0)
    caption=print_on("8 Caption","M87     /     55 MILLION LIGHT YEARS",(.0,15.816,1.621),.129,white)
    for ob in (strip,caption):
        key(ob,"hide_render",[(1,True),(44,True),(45,False)])


def reporters(s,o,n):
    r=Random(178)
    seats=[]
    for obj in bpy.context.scene.objects:
        if obj.name.startswith("pr_chair") and (obj.location.y<.164 or
            (obj.location.y<3.37 and -2.66<obj.location.x<-.896)):
            obj.hide_render=True
    for x,y,ri,k in o["_seats"]:
        if y<.487 or (y<3.746 and -2.66<x<-.896):continue
        kind=r.choice(("phone","clap","clap","clap","watch","phone","point"))
        seats.append(spectator((x,y),180+r.uniform(-4,4),kind,r.randint(44,65),True,tilt=.164))
    for x,y,z in o["_panel"]:
        if abs(x)<2:continue
        seats.append(spectator((x,y,z),r.uniform(-8,8),r.choice(("watch","clap")),r.randint(72,83),True))
    seats.append(spectator(o["_speaker"],11,"point",24))
    for k,(x,y,times) in enumerate([(-3.417,7.831,[54,84,113,149]),(3.117,7.861,[69,98,131]),
             (5.19,7.473,[62,81,101,110]),(-5.993,8.21,[56,77,124,141])]):
        seats.append(spectator((x,y),180.,"camera",30))
        flash=lamp("8 Burst","POINT",(x,y+.442,1.743),(1.,.891,.794),.0,.061)
        flash.data.use_shadow=False
        intensity(flash,[(1,.0)]+[(t+j,q)for t in times for j,q in ((-1,.0),(0,337.),(1,21.),(2,.0))])
    ensemble(seats,n,12,3)
    bounce((.0,14.916,4.773),(.0,4.612,.0),(.949,.39,.147),
           [(1,.0),(44,.0),(46,717.),(49,386.)],4.74)
    bounce((-.951,2.918,2.597),(-2.037,1.714,1.617),(.416,.616,1.),26.,.619)
    bounce((-1.231,.724,2.383),(-1.682,1.884,1.587),(.773,.934,1.),5.3,.719)
    bounce((-1.03,.617,1.251),(-1.853,1.746,1.411),(.93,.431,.184),2.61,.537)


def direct(tid,s,scene,actors,n):
    pool()
    platform()
    reporters(s,s["set_opts"],n)
    exposure(scene,[(1,.121),(12,-.014),(29,.201),(46,.27),(55,-.124),(77,.047),(95,-.134),(137,.136)])
    focus(scene,[(1,1.321),(11,1.216),(18,1.147),(25,3.31),(32,14.49),
          (42,17.381),(48,9.414),(53,15.113),(75,12.716),(99,14.54),(150,14.189)],4.113)


def postcast(tid,s,scene,actors,n):
    from modern8_contact import plant
    from modern8_watch import align
    a=actors["patient"]
    collar_fit(a,-.005)
    plant(a,"Right",[(1,(-1.964,1.659,1.421),1.),(n,(-1.964,1.659,1.421),1.)],
        [(1,(-1.911,1.411,1.241)),(n,(-1.879,1.437,1.25))])
    align(a,"Right",lambda _:Quaternion(U,.437)@Quaternion((0.,1.,.0),.239))
    p=actors["extra0"]
    q=actors["extra1"]
    collar_fit(p,-.005)
    collar_fit(q,.102)
    plant(p,"Left",[(1,(-1.13,12.361,1.421),.74),(44,(-1.14,12.422,1.417),.81),
           (58,(-.876,13.173,1.911),1.),(69,(-.961,13.221,2.116),1.),
           (85,(-.863,13.317,2.093),1.),(91,(-.761,13.212,2.133),1.),
           (103,(-.914,12.771,1.783),1.),(116,(-1.064,12.41,1.43),.87)],
           [(1,(-.972,12.891,1.431)),(61,(-.869,13.143,1.69)),(90,(-.883,13.21,1.74)),
            (120,(-.956,12.826,1.317))])
    align(p,"Left",lambda f:Quaternion(U,.716)@Quaternion((.0,1.,.0),-1.17),
           [(1,.0),(49,.0),(58,1.),(98,1.),(112,.0)])
    # She follows the reveal, then joins in the applause. Alternating
    # beats settle into an uneven rhythm after the first camera burst.
    for side,sign in (("Right",-1.),("Left",1.)):
        beats=[]
        for f in range(1,n+1):
            t=H.keyed([(1,.0),(54,.0),(67,1.),(n,1.)],f)
            opening=.5-.5*cos((f-68.)*.527+.511*sin(f*.133))
            centre=(q["bp"]["LeftArm"][f-1]+q["bp"]["RightArm"][f-1])*.5
            x=centre.x-.104+sign*(.163*(1.-t)+(.024+.117*opening)*t)
            y=centre.y-.31+.03*opening
            z=1.44+(centre.z-1.351+.036*cos(f*.104)+.019*sign)*t
            beats.append((f,(x,y,z),1.))
        plant(q,side,beats,[(1,(1.351+sign*.276,12.916,1.34)),
                             (n,(1.369+sign*.311,12.879,1.37))])
        align(q,side,lambda f:Quaternion((1.,.0,.0),.34)@Quaternion((.0,1.,.0),-1.57))

