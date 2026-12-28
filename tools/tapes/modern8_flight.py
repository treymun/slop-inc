"""Control room, February 18 2021. A spare headset in hand,
listening, then a glancing impact on the console and a private
high-five in the aisle. The picture from the surface interrupts.
"""
from modern8_bed import *
from modern8_stands import gallery,spectator,ensemble


def prepare(tid,s):
    slate(s,"stream","A dropped headset, a high-five between two masked flight controllers. A camera tries to keep up with the first image from the ground.",
        [(1,"console hiss and someone quietly counting"),(12,"small breath in mask"),
         (22,"two-way radio open"),(26,"two quick console beeps"),(42,"chair creaks"),
         (50,"excited intercom 'Touchdown confirmed!'"),(54,"switch clicks"),
         (57,"close controller hollers as the background rises"),(65,"loose headset hits table"),
         (69,"headset plastic second impact"),(74,"brief whistle behind recorder"),
         (87,"two hands slap, a laugh through mask"),(97,"a second wave of cheering"),
         (112,"radio tone"),(120,"picture appears"),(123,"collective gasp"),
         (137,"palm thumps console and a whoop"),(152,"rounded static under cheering")])
    o=gallery(s,1)
    o.update(rows=[6.5,2.5,-1.5],n_back=0,screen_s=1.141,wall_e=149.,over_e=103.)
    s.update(ambient_scale=.847,light_scale=.781,props={},fx={},pos=(1.237,-2.287,.0),yaw=195.)
    s["scan8"].update(flare=120,handset=63,wear=.513,pickup=.981)
    b=s["extras"][0]
    b.update(pos=(.099,-2.291,.0),yaw=161.)
    act(s,14,"calm",[(1,.216),(41,.346),(52,.721),(87,.933),(123,.416)],
         [(1,.117,.086),(24,.236,-.172),(45,-.25,.136),(79,-.461,.024),(118,.057,.127)],
         cut="short01",shirt="terminal",tuck=True,lived=True,pocket=False,
         gripL=[(1,.576),(36,.681),(52,.619),(55,.284),(58,.017),(81,.063),(86,.021),
            (92,.133),(98,.356),(122,.137),(146,.474)],
         gripR=[(1,.537),(51,.614),(66,.871),(122,.327)])
    pose(s,"Head","x",[(1,-11),(18,-7),(43,-14),(62,-21),(77,-9),(85,-14),(104,12),(120,-7)])
    pose(s,"Head","y",[(1,16),(18,9),(42,17),(59,23),(74,47),(99,51),(121,8),(137,-7)])
    pose(s,"Spine02","x",[(1,12),(46,8),(56,1),(63,-11),(81,-6),(97,5),(117,9),(130,7)])
    pose(s,"Spine","y",[(1,3),(62,14),(73,26),(94,26),(119,-3)])
    act(b,11,"calm",[(1,.316),(42,.617),(67,.834),(91,.967),(121,.339)],
        [(1,.034,.077),(53,-.17,.216),(78,.531,.011),(84,.641,.084),(119,.28,.168)],
        blink=[26,49,56,88,114,128,151],cut="ponytail01",outfit="pullover",dye=5,
        gripR=[(1,.467),(52,.671),(63,.887),(77,.034),(88,.02),(104,.276),(127,.157)],
        gripL=[(1,.416),(52,.637),(64,.723),(75,.531),(102,.307),(147,.679)])
    pose(b,"Head","x",[(1,-7),(17,-4),(33,-14),(61,-18),(72,-7),(85,-19),(95,7),(120,-14)])
    pose(b,"Head","y",[(1,-11),(45,-16),(56,-4),(69,-31),(81,-43),(92,-41),(117,-7)])
    pose(b,"Spine","y",[(1,-4),(59,-11),(75,-25),(89,-19),(109,-7)])
    b["path"]=[(1,(.0,.0,.0)),(54,(.0,.0,.0)),(61,(.063,.023,.121)),(68,(.131,.044,.0)),
       (73,(.174,.071,.078)),(79,(.22,.112,.0)),(94,(.22,.112,.0)),(108,(-.069,-.036,.0)),
       (129,(-.211,-.017,.0)),(160,(-.187,.068,.0))]
    mark(s,[(1,(.617,-3.091,1.436),(1.071,-1.903,1.133)),
         (12,(.584,-3.213,1.523),(.96,-1.679,1.323)),
         (22,(.602,-3.211,1.626),(.491,4.726,2.183)),
         (29,(.616,-3.234,1.634),(.064,11.184,2.715)),
         (42,(.579,-3.203,1.617),(.037,11.167,2.694)),
         (53,(.551,-3.181,1.61),(.066,11.17,2.649)),
         (59,(.511,-3.311,1.677),(.191,7.81,2.273)),
         (67,(.594,-3.449,1.548),(.747,-1.73,1.36)),
         (73,(.572,-3.514,1.518),(.637,-1.661,1.454)),
         (86,(.539,-3.546,1.49),(.683,-2.108,1.529)),
         (92,(.513,-3.519,1.514),(.623,-2.193,1.524)),
         (104,(.549,-3.548,1.571),(.619,-1.969,1.491)),
         (114,(.561,-3.317,1.661),(.381,5.043,2.162)),
         (121,(.581,-3.11,1.803),(.186,10.388,2.774)),
         (134,(.641,-2.981,1.951),(-.382,11.036,2.917)),
         (149,(.659,-2.861,1.981),(.129,10.913,2.751)),
         (160,(.638,-2.831,1.924),(.083,11.167,2.796))],
         [(1,45),(15,38),(23,39),(38,47),(55,46),(63,26),(73,25),
          (87,29),(93,28),(107,25),(121,44),(139,56),(160,52)],.0041,-.618,1314)


def watchfloor(o,n):
    r=Random(34)
    people=[]
    for i,(x,y,ri) in enumerate(o["_seats"]):
        if abs(x)>12.7 or ri==2 and abs(x)<3.:continue
        stand=r.randint(53,66)
        action=r.choice(("cheer","jump","clap","cheer","clap"))
        people.append(spectator((x,y),r.uniform(171,189),action,stand,True,True,.153))
        root=empty("8 Swivel",(x,y,.0))
        root.rotation_euler.z=pi
        H.chair_for("8 Chair",root,stand,5,.32,r.uniform(-6,6))
    for x,y,ri in o["_standing"]:
        if ri==2 or abs(x)>11.:continue
        people.append(spectator((x,y),r.uniform(149.,204.),r.choice(("jump","clap","cheer")),
              r.randint(56,64),tilt=.139))
    ensemble(people,n,42,3,masked=True,dress=[(.024,.047,.236),(.326,.371,.519),(.574,.616,.728),
                (.38,.037,.016),(.143,.368,.479),(.039,.082,.091)])
    led=M("8 LED",(.091,.438,.652),emit=(.117,.523,1.),emit_strength=.817)
    green=M("8 Task light",(.067,.43,.171),emit=(.117,1.,.38),emit_strength=.451)
    glow(green,[(1,.174),(53,.119),(54,2.218),(58,1.177),(111,1.131),(120,.614)])
    white=M("8 Frost",(.461,.579,.613),emit=(1.,.714,.418),emit_strength=1.35)
    ink=M("8 Blue",(.023,.061,.214),rough=.326)
    shell=M("8 Casing",(.043,.054,.066),rough=.29)
    lilac=M("8 Keys",(.251,.336,.384),rough=.514)
    dark=rubber()
    for side in (-1,1):
        x=1.269*side
        for j in range(3):
            y=6.5-4*j
            for k in range(5):
                xx=x+2.4*side*k
                box("8 Screen strip",(2.243,.167,.102),(xx+side*.896,y+.29,1.365),shell,.017)
                box("8 Task",(.748,.107,.014),(xx+side*.424,y+.246,1.308),white,.006,(0.,0.,0.))
                for m in range(4):
                    box("8 Strip",(.139,.069,.034),(xx+side*(1.109+.239*m),y+.191,1.363),
                      led if m%2==1 else green,.01)
                if k<2:
                    box("8 Name",(.366,.037,.107),(xx,y-.512,.666),ink,.004)
                    print_on("8 Name","SYS  "+str(37+j*2+k),(xx,y-.536,.676),.067,led)
            box("8 End",(.146,.352,.209),(x-side*.203,y+.067,.858),shell,.021)
            for row in range(5):
                for p in range(2):
                    box("8 Key",(.038,.026,.017),(x-side*(.176+.056*p),y-.061+row*.046,.967),
                     lilac if row!=4 else green,.006)
            for row in range(3):
                box("8 LED",(.071,.009,.013),(x-side*.201,y-.111,.829+.037*row),led,.003)
    # Clock and hard lamps, a cable ladder following the main aisle.
    for j in range(9):
        y=-3+j*1.617
        box("8 Transom",(18.458,.166,.174),(.0,y,4.787),shell,.031)
        for x in (-6.1,-2.8,2.8,6.1):
            box("8 Recess",(2.916,.281,.084),(x,y+.314,4.95),shell)
            for k in (0,1):
                box("8 Tube",(2.731,.057,.03),(x,y+.263+.117*k,4.894),led)
    for x in (-4.581,4.581):
        box("8 Clock housing",(1.07,.123,3.741),(x,11.779,2.703),dark,.032)
        for j,text in enumerate(("FLIGHT","18.02","LOOP","01","EDL")):
            print_on("8 Indicator",text,(x,11.671,3.983-.617*j),.214 if j in (0,2) else .297,
                white if j<2 else green)
    for x in (-2.5,2.5):
        for y in (4.,.0,-1.73):
            bounce((x,y,3.481),(x,y+.451,.937),(.251,.438,.764),73.,1.759)
    bounce((.67,11.274,2.471),(.22,2.134,.971),(.311,.56,1.),
         [(1,377.),(53,297.),(54,736.),(61,611.),(119,494.),(120,1971.),(134,1247.)],5.813)
    bounce((.571,-1.578,2.037),(.791,-2.317,1.375),(.196,.521,1.),
      [(1,14.),(46,9.3),(54,38.),(59,28.),(119,21.),(120,109.),(131,57.)],.831)
    bounce((1.818,-1.81,1.234),(.917,-2.397,1.411),(1.,.671,.394),14.48,.517)
    bounce((.667,-3.211,2.034),(.667,-2.107,1.569),(.682,.793,.914),9.717,1.24)


def direct(tid,s,scene,actors,n):
    watchfloor(s["set_opts"],n)
    # Final descent updates the downlink at 4 Hz. Keep the main annunciator
    # unobstructed until the cut over to touchdown on frame 54.
    ink=M("8 Telemetry",(.0,.0,.0),emit=(.213,.872,.317),emit_strength=1.194)
    navy=M("8 Screen lower",(.0,.0,.0),emit=(.0018,.0037,.016),emit_strength=1.14)
    strip=empty("8 Readout")
    box("8 Backing",(7.979,.004,1.073),(.0,11.889,2.006),navy,.0,parent=strip)
    key(strip,"location",[(53,(0,0,0)),(54,(0,1,0))])
    for f in range(1,54,7):
        value=(54-f)*.75/30.
        display=print_on("8 Altitude",f"ALT  {value:.2f} M      0.75 M/S",(.0,11.881,2.066),.561,ink)
        display.data.offset=.009
        key(display,"hide_render",[(f-1,True),(f,False),(min(f+7,54),True)])
    focus(scene,[(1,1.171),(12,1.388),(23,12.66),(44,13.86),(54,12.317),
        (61,4.731),(66,1.954),(73,1.286),(92,1.339),(109,1.66),(118,13.431),(160,14.087)],4.113)
    exposure(scene,[(1,.279),(26,.316),(55,.207),(66,-.184),(96,-.127),
        (115,.218),(120,.767),(127,-.491),(141,-.074),(158,.183)])


def mask(a,blue):
    cloth=W.cloth("8 Mask",(.101,.201,.326)if blue else (.329,.473,.569),thread=.001)
    white=cotton("Ear loop",True)
    cover=empty("8 Mask")
    N=nose(a)
    def shape(u,v):
        x=u*2.-1.
        # Cheekbone wings taper towards the chin and collapse the pleats.
        y=-.008+.012*(1-v)+.027*(1-v)**7
        y+=(.069+.018*v)*abs(x)**1.783+.003*abs(x)
        fold=v*3.35+.065*sin(3.73*x)+.067*x*x
        y-=(1-x*x)*(.00096*sin(tau*fold)+.00035*sin(2*tau*fold))
        return ((.057+.020*v)*sin(x*1.354),y,
           -.084+.102*v+.043*x*x-.059*x*x*v-.006*abs(x))
    profile("Mask",cloth,shape,38,52,cover,.0014)
    for v in (.027,.947):
        piping("Seam",white,shape,[(j/25,v)for j in range(26)],.00072,cover)
    for sig in (-1,1):
        e=0 if sig<0 else 1
        piping("Hem",cloth,shape,[(e,j/22)for j in range(23)],.00176,cover)
        wire("8 Loop",[shape(e,.936),(.079*sig,.107,.018),(.074*sig,.134,.036),
         (.072*sig,.146,.021),(.073*sig,.141,-.008),(.079*sig,.115,-.024),
         shape(e,.05)],.0013,white,cover)
    fasten(cover,skin_frames(a,"Head"),N)



def headset(left,n):
    from modern8_inpatient import lead
    band=empty("8 Communications")
    black=M("8 Plastic",(.026,.034,.039),rough=.317)
    cloth=W.cloth("8 Foam",(.009,.013,.014),thread=.0017)
    steel_=steel()
    red=M("8 Lanyard",(.416,.041,.014),rough=.716)
    for sig in (-1,1):
        x=sig*.082
        rod("8 Cup",(x,.0,-.064),(x+.031*sig,.0,-.064),.038,black,21,.041,band)
        rod("8 Cap",(x+.031*sig,.0,-.064),(x+.042*sig,.0,-.064),.029,steel_,19,.026,band)
        ring("8 Ear seal",(x-.009*sig,.0,-.064),.027,.011,cloth,(1.,.0,.0),band)
        rod("8 Slider",(x+.033*sig,.0,-.057),(x+.029*sig,.0,.016),.007,steel_,11,parent=band)
        rod("8 Track",(x+.027*sig,.0,-.017),(x+.027*sig,.0,.037),.01,black,12,parent=band)
        rod("8 Lock",(x+.027*sig,.0,.017),(x+.027*sig,.0,.029),.011,red,12,parent=band)
    wire("8 Headband",[(-.108,.0,.027),(-.064,.0,.079),(.0,.0,.097),
       (.063,.0,.078),(.108,.0,.027)],.01,black,band)
    wire("8 Mic",[(.121,.0,-.064),(.094,-.003,-.131),(.044,-.004,-.143)],.004,steel_,band)
    sphere("8 Windshield",(.044,-.004,-.141),.012,cloth,(1.63,.817,.89),band)
    prev=None
    line=[]
    band.rotation_mode='QUATERNION'
    for i,hand in enumerate(left):
        f=i+1
        angle=H.keyed([(1,-.227),(14,-.161),(39,-.116),(53,-.227),(57,-.174)],f)
        roll=H.keyed([(1,-.019),(18,.054),(49,-.077),(54,.017),(57,.16)],f)
        q=Quaternion(U,angle)@Quaternion((1.,.0,.0),roll)
        center=hand@V((.086,.009,.032))-q@V((.0,.0,.091))
        if f==57:release=center.copy(),q.copy()
        if f>57:
            w=min(1.,(f-57)/8.)
            center=release[0].lerp(V((1.227,-1.789,.808)),w)
            center.z=release[0].z*(1-w*w)+.808*w*w
            tilt=H.keyed([(57,.161),(65,1.536),(67,1.71),(69,1.516),
                (72,1.581),(75,pi*.5)],f)
            center.z+=H.keyed([(57,.0),(65,.0),(67,.022),(69,-.004),
                (71,.004),(74,-.006)],f)
            center.y+=H.keyed([(57,.0),(65,.0),(69,.031),(74,.038)],f)
            angle=H.keyed([(57,-.174),(65,.371),(69,.486),(75,.54)],f)
            q=Quaternion(U,angle)@Quaternion((1.,.0,.0),tilt)
        if prev and prev.dot(q)<0.:q.negate()
        band.location=center
        band.rotation_quaternion=prev=q
        band.keyframe_insert("location",frame=f)
        band.keyframe_insert("rotation_quaternion",frame=f)
        line.append(center+q@V((.096,.0,-.091)))
    lead("8 Audio lead",[line,[V((p.x+.039,p.y,max(.775,p.z-.041)))for p in line],
               [V((p.x+.074,p.y+.011,max(.769,p.z-.136)))for p in line],
               (1.483,-1.713,.773),(1.53,-1.607,.771),(1.376,-1.516,.772),
               (1.281,-1.392,.784),(1.274,-1.317,.813)],black,.0034)


def open_hand(actor,side):
    # Even the most relaxed hand has curled knuckles and an opposed thumb.
    # Extend each knuckle into the plane of the high five as they reach.
    import cast_geo8 as geo
    import cast8 as cast
    sign=1. if side=="Right" else -1.
    center=V(cast.rest(actor,side+"Hand"))
    frame=Matrix(geo.basis(cast.rest(actor,side+"Hand")-cast.rest(actor,side+"ForeArm"),(0.,-1.,.13)))
    skin=next(o for o in bpy.context.scene.objects
        if o.parent==actor["arm"] and o.name.startswith("Fingers") and side in o.name)
    keypose=skin.shape_key_add(name="Touch",from_mix=False)
    verts=[frame.transposed()@(p.co*actor["scale"]-center) for p in keypose.data]
    weights=[]
    neighbours=[[] for p in verts]
    for edge in skin.data.edges:
        i,j=edge.vertices
        neighbours[i].append(j)
        neighbours[j].append(i)
    for x,y,z in verts:
        t=max(0.,min(1.,(y-sign*z-.018)/.034))*max(.0,min(1.,(x-.009)/.036))
        weights.append(t*max(.0,min(1.,(.129-x)/.032)))
    for _ in range(8):
        weights=[.33*w+.67*sum(weights[i] for i in ids)/len(ids) if ids else w
                 for w,ids in zip(weights,neighbours)]
    for p,v,stretch in zip(keypose.data,verts,weights):
        x,y,z=v
        v=Quaternion((1.,.0,.0),.738*sign*stretch)@v
        v.z+=sign*(.056*max(.0,min(.068,x-.015))+.203*max(.0,x-.083))
        p.co=(center+frame@v)/actor["scale"]
    key(keypose,"value",[(70,.0),(79,.326),(84,.781),(86,1.),(89,1.),(95,.419),(107,.0)])


def celebration(a,b,n):
    from modern8_contact import plant
    from modern8_watch import align
    target=V((.662,-2.151,1.559))
    for actor,side,sig in ((a,"Left",1),(b,"Right",-1)):
        open_hand(actor,side)
        if actor==a:
            route=[(1,(1.141,-2.011,1.159),1.),(11,(1.126,-2.021,1.156),1.),
                (22,(1.139,-2.039,1.132),1.),(42,(1.163,-2.037,1.148),1.),
                (51,(1.161,-2.009,1.158),1.),(57,(1.137,-1.984,1.187),1.),
                (65,(.901,-2.076,1.377),1.),(73,(.968,-2.172,1.479),1.)]
            guides=[(1,(.969,-2.381,.927)),(38,(1.,-2.337,.983)),(53,(.949,-2.326,.961)),
                    (63,(.973,-2.403,1.213)),(73,(.922,-2.478,1.206))]
        else:
            route=[(1,(.447,-2.163,1.213),.24),(53,(.291,-2.021,1.119),.311),
               (62,(.331,-2.231,1.49),1.),(73,(.371,-2.308,1.423),1.)]
            guides=[(1,(.337,-2.322,.976)),(52,(.314,-2.437,.914)),(63,(.418,-2.361,1.313)),
                  (76,(.436,-2.41,1.279))]
        route.extend([(f,tuple(target+V((sig*x,y,z))),w) for f,x,y,z,w in (
            (78,.274,-.103,-.126,1.),(82,.219,-.023,-.078,1.),(85,.112,-.017,-.027,1.),
            (87,.024,.0,.0,1.),(88,.0236,.006,.007,1.),(89,.035,.009,.008,1.),
            (92,.151,-.026,-.014,1.),(96,.217,-.054,-.099,1.),
            (104,.241,-.126,-.393,.79),(114,.331,.0,-.352,.237),(127,.391,.0,-.489,.0))])
        guides.extend([(f,tuple(target+V((sig*x,y,z))))for f,x,y,z in (
            (81,.261,-.233,-.329),(87,.232,-.086,-.247),(99,.344,-.26,-.283),
            (109,.307,-.291,-.381),(121,.381,-.324,-.537))])
        plant(actor,side,route,guides)
        def high(f):
            pitch=H.keyed([(1,-.147),(51,-.151),(56,-.063),(67,-1.213),(78,-1.33),
                    (84,-1.477),(87,-pi*.5),(89,-pi*.5),(96,-1.41),(106,-.431)],f)
            inward=H.keyed([(1,1.332),(51,1.416),(57,1.467),(66,1.167),
                    (75,.17),(83,.053),(87,.0),(90,.0),(101,.231),(112,1.36)],f)
            twist=H.keyed([(1,-2.734),(51,-2.764),(57,-2.681),(67,-.613),(78,-.137),
                (85,-.017),(87,.0),(90,.0),(99,-.129),(111,-2.03)],f)
            return Quaternion(U,inward)@Quaternion((.0,1.,.0),pitch)@Quaternion((1.,.0,.0),twist)
        palms=align(actor,side,high,[(1,1. if actor==a else .0),(53,1. if actor==a else .0),
             (66,1.),(98,1.),(114,.07),(124,.0)])
        if actor==a:headset(palms,n)
        other="Right" if side=="Left" else "Left"
        plant(actor,other,[(1,(.67+.789*sig,-2.097,1.091),.04),
            (50,(.67+.763*sig,-2.031,1.124),.063),(63,(.67+.879*sig,-2.13,1.679),1.),
            (71,(.67+.893*sig,-2.05,1.651),1.),(82,(.67+.841*sig,-2.043,1.38),1.),
            (98,(.67+.871*sig,-2.071,1.303),.574),(109,(.67+.932*sig,-2.064,1.229),.41),
            (123,(.67+.946*sig,-2.073,1.307),.28),(136,(.67+.842*sig,-2.036,1.591),.83),
            (158,(.67+.879*sig,-2.06,1.329),.393)],
            [(1,(.67+.89*sig,-2.329,.97)),(69,(.67+1.14*sig,-2.359,1.419)),
              (83,(.67+.99*sig,-2.397,1.13)),(113,(.67+1.037*sig,-2.336,1.013)),
              (132,(.67+1.066*sig,-2.413,1.362))])


def postcast(tid,s,scene,actors,n):
    a,b=actors["patient"],actors["extra0"]
    collar_fit(a,-.005)
    collar_fit(b,.102)
    mask(a,True)
    mask(b,False)
    celebration(a,b,n)

