"""A third blow opens a seam, outside the Clover Bar."""
import random
from period8_tools import *
from period8_street import bank_front, traffic, menswear, outfit
from period8_traverse import dust

YAW=-19.
X=V((cos(radians(YAW)),sin(radians(YAW)),0.))
F=V((sin(radians(YAW)),-cos(radians(YAW)),0.))
Z=V((0.,0.,1.))
ORIGIN=V((5.211,10.213,0))
CASK=ORIGIN+.832*F+Z*.144
BLOWS=(32,70,108)


def keys():
    return [
        (1,(.393,1.273,11)),(6,(.389,1.322,18)),(13,(.337,1.499,36)),
        (21,(.311,1.746,71)),(24,(.317,1.731,73)),(28,(.393,1.523,39)),
        (32,(.414,1.193,-1.1)),(33,(.413,1.187,-1.14)),(35,(.398,1.231,4)),
        (38,(.411,1.196,-.8)),(42,(.387,1.237,7)),
        (48,(.417,1.358,18)),(54,(.349,1.604,53)),(60,(.304,1.731,81)),
        (63,(.307,1.716,77)),(67,(.387,1.458,31)),(70,(.409,1.174,-2.04)),
        (71,(.408,1.168,-2.12)),(73,(.402,1.204,1.67)),(77,(.408,1.179,-1.97)),
        (81,(.406,1.261,9.63)),(87,(.374,1.517,41)),(93,(.316,1.746,77)),
        (98,(.31,1.729,79)),(101,(.332,1.633,68)),(105,(.413,1.393,26)),
        (108,(.402,1.146,-4.63)),(109,(.41,1.124,-6.08)),
        (111,(.418,1.173,-4.24)),(114,(.411,1.168,-4.47)),
        (120,(.419,1.181,-3.47)),(128,(.381,1.307,4.441)),
        (137,(.352,1.403,24)),(148,(.343,1.317,13)),(161,(.374,1.211,17)),
        (173,(.378,1.179,21)),(180,(.354,1.194,19))]


def station(f):
    u,z,a=value(keys(),f)
    t=radians(a)
    return ORIGIN+u*F+z*Z,F*cos(t)+Z*sin(t),F*sin(t)-Z*cos(t)


def target(f,side):
    centre,up,out=station(f)
    return centre+side*(.071*up-.043*X)-.095*out


def prep(s):
    o=s["set_opts"]
    for k in ("smash","tip","pools","clones","crowd"):
        o.pop(k,None)
    o.update(barrels=[[6.614,5.872,.14],[6.931,6.51,.14],[6.801,6.01,1.041],
        [6.771,7.271,.14],[6.031,6.168,.14],[6.272,7.02,.14],
        [4.961,7.277,.466,90,0,-31]],snow_gaps=[[1,2.91,13.48]],drain=[4.061,9.077,-.002],
        y0=-5,y1=39,lamps=[15.218,23.4],ambient=.444,sun=1.968,fill=691,
        sun_rot=[58,0,-32],sun_soft=18,sky_e=1.24,
        mist=dict(h=8,d=.009,c=(.813,.837,.883)))
    s.update(pos=[ORIGIN.x+.091*F.x,ORIGIN.y+.091*F.y,.143],yaw=YAW,light_scale=.878,ambient_scale=.873)
    menswear(s,.109)
    actor(s,6,"anger",[(1,.123),(13,.244),(23,.27),(29,.71),(34,.512),(46,.13),(58,.317),
          (69,.826),(82,.22),(96,.28),(106,.88),(113,.63),(137,.17),(160,.25)],
          [(1,-.11,-.49),(17,.14,-.36),(29,.04,-.46),(37,-.32,-.384),(50,-.07,-.54),
           (65,-.05,-.47),(71,-.02,-.42),(84,-.51,-.27),(107,.14,-.44),(125,-.791,-.59),(172,-.71,-.15)],
          [9,33,53,71,92,109,131,166],hat=True,hair=False,gripL=[(1,.929),(42,.89),(79,.913),(114,.939)],
          gripR=[(1,.926),(33,.968),(41,.882),(65,.931),(77,.89),(108,.96),(147,.916)])
    bend(s,pose("Head","x",(1,12),(23,16),(36,-9),(48,6),(59,22),(72,-9),
          (86,6),(97,15),(108,-9),(130,9),(159,-6)),
         pose("Head","y",(1,1),(19,-6),(32,11),(53,-8),(70,13),(86,-6),
           (97,-8),(113,9),(137,-27),(154,-36)),
         pose("Spine01","x",(1,3),(21,-11),(24,-9),(33,18),(38,16),(57,-9),(63,-11),
            (71,21),(76,18),(94,-13),(100,-6),(109,22),(118,17),(139,4),(177,14)),
         pose("Spine","y",(1,-5),(17,7),(29,-4),(33,-3),(60,6),(70,-6),(95,7),(108,-7),(132,2)))
    s["reach"]=[dict(bone=side+"ForeArm",keys=[[f,list(target(f,d)),1.] for f in range(1,181)])
        for side,d in (("Right",1),("Left",-1))]
    # Four separate witnesses, with enough space for the swing. The
    # man who flinches is in front of the shuttered bar.
    s["extras"]=s["extras"][1:4]+[s["extras"][5]]
    for i,b in enumerate(s["extras"]):
        b.pop("reach",None)
        b.update(pos=[[5.876,8.116,.142],[6.49,9.433,.143],[5.973,11.336,.145],[5.009,12.283,.145]][i],
                 yaw=[-114,-91,-57,-46][i])
        menswear(b,[.074,.167,.083,.107][i])
        actor(b,[7,3,14,8][i],["still","fear","speak","calm"][i],
              [(1,.09),(32,.171),(52,.19),(68,.27),(99,.197),(111,.613),(149,.29)],
              [(1,-.19,-.217),(26,.04,.42),(36,.21,-.492),(59,.17,.28),(73,.273,-.49),
               (92,.134,.46),(111,.24,-.618),(143,.311,-.417)],[16+i,33,68+i,108+i,145],
              hat=True,hair=False,lod="support" if i>=2 else "featured",gripR=[(1,.19),(49,.26),
                    (66,.18),(94,.47),(112,.77),(163,.18)])
        bend(b,pose("Head","x",(1,8),(25,-15+i),(36,17),(61,-9),(77,15),(96,-14),(112,11),(127,14)),
             pose("Head","y",(1,2-8*i),(37,-8),(66,-13),(85,-11+i*3),(109,-7-i*4),(139,-21),(179,1)),
             pose("Spine","x",(1,5),(30,-3),(53,3),(74,-3),(101,4),(113,-9+i*3),(135,7)))
    s['extras'][2]['clips']=[dict(clip='retarget_clip',src='office_vomiting.glb',speed=.013,**{'from':0,'to':2})]
    s['extras'][1]['reach']=[dict(bone="LeftForeArm",keys=[
        [1,[6.699,9.215,.951],0],[61,[6.673,9.219,1.314],.12],[94,[6.382,9.191,1.373],.31],
        [107,[6.341,9.243,1.601],1],[114,[6.418,9.314,1.681],1],[132,[6.5,9.274,1.286],.74],
        [152,[6.524,9.259,1.037],.31]])]
    directions(s,"A news cameraman starts across from the tavern, comes in too close to the flying stave and follows the last of the barrel to the drain.",
        [(1,"street in frost, faint trickle at the gutter"),(12,"ash handle creaks"),
         (32,"mallet and hard oak, first strike"),(36,"a hoop rattles"),(44,"splice to the agent"),
         (61,"a short intake"),(70,"second blow, rebound"),(82,"wood under strain"),
         (89,"cut to the barrel head"),(108,"third strike, dry split and copper rivet snaps"),
         (111,"gush through the seam"),(119,"drops hit pavement"),(123,"the stream strikes the grate"),(138,"grate rattles"),
         (149,"klaxon, witness calls out"),(166,"distant cart, slow splash under the street")],
        cuts=[44,89],wear=.969,grab=109,splice_strength=.834)


def hammer(a,n):
    # Both hands must turn with the same haft. Compute the wrist matrix
    # from the handle course and pivot about the centre between the fists.
    track=[]
    prop_root=pivot("Edge and haft",ORIGIN)
    prop_root.rotation_mode="QUATERNION"
    for f in range(1,n+1):
        p,u,w=station(f)
        q=Matrix((X,-w,u)).transposed().to_quaternion()
        prop_root.location=p
        prop_root.rotation_quaternion=q
        prop_root.keyframe_insert("location",frame=f)
        prop_root.keyframe_insert("rotation_quaternion",frame=f)
        track.append((f,1.,list(w),list(u)))
    palm(a,"Right",track)
    palm(a,"Left",track)
    wood=layered("Hickory",(.116,.059,.023),(.451,.207,.091),4,.006,.496)
    iron=layered("Blue iron",(.018,.016,.013),(.116,.113,.091),8,.02,.418,.65)
    edge=L.mat("Whetted steel",(.481,.44,.356),rough=.244,metal=.731)
    rings("Haft",[(0,0,-.22),(.019,.023,-.217),(.017,.021,-.171),(.016,.019,.074),
           (.014,.017,.274),(.017,.019,.412),(.016,.018,.474),(0,0,.477)],wood,prop_root,28)
    box("Eye",(.073,.106,.073),(0,.021,.426),iron,prop_root,edge=.009)
    # Fan the edge slightly for the last centimetres.
    for m,y0,y1,w0,w1,r0,r1 in ((iron,-.016,-.137,.031,.075,.029,.004),(edge,-.137,-.156,.075,.081,.004,.0006)):
        skin("Bit",[[(x*r,y,.426+w*sign) for x,sign in [(-1,-1),(1,-1),(1,1),(-1,1)]]
             for y,w,r in ((y0,w0,r0),(y1,w1,r1))],m,prop_root,True,smooth=False)
    box("Wedge",(.011,.026,.019),(0,.0,.478),edge,prop_root,rot=(0,0,42))
    return prop_root


def cooperage(n):
    oak=[layered("Pale stave",(.267,.121,.032),(.581,.363,.181),5,.008,.78),
         layered("Soaked stave",(.123,.041,.018),(.426,.248,.084),7,.007,.726),
         layered("Dry stave",(.156,.073,.029),(.481,.278,.134),8,.006,.829)]
    ash=layered("Split grain",(.419,.29,.164),(.669,.547,.327),9,.009,.741)
    hoops=layered("Rust",(.036,.022,.018),(.196,.114,.069),8,.011,.498,.487)
    brass=layered("Bonded brass",(.137,.061,.017),(.531,.304,.107),7,.015,.431,.633)
    print_m=L.mat("Stencil",(.024,.013,.008),rough=.817)
    cask=pivot("Barrel",CASK)
    rng=random.Random(851)
    # Three blows run along the top grain. The third sends one plank
    # down and opens the two half-staves between the uppermost hoops.
    for j in range(23):
        t=tau*j/23+.182
        o=prop(pivot("Stave",(0,0,0)),cask)
        grid=[]
        for z in [k*.05 for k in range(19)]:
            rad=.244+.063*sin(pi*z/.9)
            row=[]
            for k in range(7):
                a=t+(k-3)*tau/(23*6.14)
                top=z+.0031*sin(k*1.39+j) if z>.889 else z
                row.append((rad*cos(a),rad*sin(a),top))
            grid.append(row)
        stave=rng.choice(oak)
        if j==12:
            anchor=V(grid[12][3])
            hinge=prop(pivot("Split",anchor),o)
            flap=skin("Riven plank",[[V(v)-anchor for v in u] for u in grid[12:]],stave,hinge)
            flap.modifiers.new("Thickness","SOLIDIFY").thickness=.016
            for frame,angle in ((1,0),(70,0),(73,-1.6),(107,-1.),(110,-23.),(114,-79.),(118,-121.),(125,-105.),(147,-111.)):
                key(hinge,frame,angles=(-angle*.24,angle,0))
            grid=grid[:13]
        slab=skin("Oak stave",grid,stave,o)
        slab.modifiers.new("Cooper","SOLIDIFY").thickness=.024
        rounded=slab.modifiers.new("Worn edge","BEVEL")
        rounded.width=.0014;rounded.segments=2
        if j in (11,12,13):
            centre=j==12
            for f in (1,32,42,70,77,90,108,110,113,117,123,135,151,180):
                spread=value([(1,0),(30,0),(35,.123),(40,.06),(70,.131),(74,.28),(96,.23),
                    (107,.23),(114,1.21),(121,.919),(130,1.)],f)
                key(o,f,angles=(.672*spread,(-.3 if centre else -.173)*spread,
                    [0.,-1.2,2.01,1.327][j-10]*spread))
    for j,z in enumerate((.074,.251,.664,.837)):
        r=.249+.064*sin(pi*z/.9)
        material=hoops if j in (0,2) else brass
        hoop=prop(pivot("Rolled hoop",(0,0,z)),cask)
        surface=rings("Hoop",[(r-.01,r-.01,-.023),(r,r,-.022),(r+.003,r+.003,-.019),
            (r+.003,r+.003,.019),(r,r,.022),(r-.009,r-.009,.021)],material,hoop,72)
        if j==3:
            surface.shape_key_add(name="Closed")
            broken=surface.shape_key_add(name="Collapsed",from_mix=False)
            for vert in broken.data:
                x,y,z=vert.co
                collapse=max(0.,1.-(abs(y+.079)/.16))**.51 if x<-.128 else 0.
                vert.co.z-=collapse*.191
                vert.co.x-=collapse*.059
            for f,u in ((1,0),(108,0),(112,.5),(118,1.)):
                broken.value=u
                broken.keyframe_insert("value",frame=f)
        for k in range(11):
            t=k*tau/11+j*.04
            if j==3 and cos(t)<-.781:
                continue
            prop(L.ball("Rivet",.008,((r+.001)*cos(t),(r+.001)*sin(t),0),
                 brass if j%2==0 else hoops,2),hoop)
        for f in range(1,n+1):
            ring=sum(damp(f,k,6,6) for k in BLOWS)
            shift=value([(1,0),(108,0),(114,1.)],f) if j==3 else 0.
            key(hoop,f,(0,0,z+.004*ring-.029*shift),(ring*.47,ring*.61-6.3*shift,ring*.891))
    lid=prop(pivot("Head",(0,0,.871),YAW),cask)
    for j in range(-4,5):
        x=.0495*j
        z=.001 if j!=0 else .0
        p=prop(pivot("Lid board",(x,0,z)),lid)
        r=(.232**2-(abs(x)+.016)**2)**.5
        box("Staves",(.0486,r*2,.021),(0,0,0),oak[(j+1)%3],p,edge=.0014)
        # The edge breaks the central stave and splinters off one end.
        if abs(j)<=2:
            for f in range(1,n+1):
                tilt=value([(1,0),(31,0),(32,.149),(37,.061),(68,.073),
                    (71,.351),(77,.191),(107,.211),(110,.91),(113,1.23),(119,1.)],f)
                rate=(1.,.371,.141)[abs(j)]
                key(p,f,(x+tilt*j*.012,0,z-.114*tilt*rate),
                      (31*tilt*rate if not j else -17*tilt*rate,tilt*(31 if j>=0 else -42)*rate,tilt*7*rate))
    # Maker's mark and bung signal that the barrel head has been readied.
    prop(L.cyl("Bung",.033,.012,(-.149,-.041,.014),brass,36),lid)
    prop(L.cyl("Wax",.024,.013,(-.149,-.041,.015),hoops,36),lid)
    prop(rope("Stencilled ring",[(.139+.039*cos(t),.018+.039*sin(t),.013)
            for t in (j*tau/36 for j in range(37))],print_m,.0027),lid)
    for x in (.127,.139,.151):
        box("Brand",(.004,.042,.002),(x,.018,.013),print_m,lid)
    # Momentum and rebound. Chipped wood spins over the top lip.
    for j in range(37):
        f0=32 if j<6 else 70 if j<16 else 108
        f0+=rng.randint(0,2)
        p=CASK+V((rng.uniform(-.071,.062),rng.uniform(-.114,.088),.881))
        vel=V((rng.uniform(-1.72,.317),rng.uniform(-1.021,1.149),rng.uniform(.457,2.1)))
        l=rng.uniform(.013,.069)
        chip=rod("Sliver",(0,0,-l*.5),(0,0,l*.5),rng.uniform(.002,.009),ash,.00031)
        rot=rng.uniform(-11,11)
        # rod() is constructed about its midpoint. Restore XYZ for the spin.
        chip.rotation_mode='XYZ'
        key(chip,f0-1,scale=0)
        for k in range(22):
            t=k/30.
            a=p+t*vel-4.905*t*t*Z
            floor=.154 if a.x>4.52 else .032
            key(chip,f0+k,a,(t*rot*69,j*35+t*rot*61,t*431),1 if a.z>floor and k<21 else 0)
    for f in BLOWS:
        dust(f,CASK+Z*.893,(-.178,-.201,.184),21,f,.123,17,6)


def spill(n):
    """A thin leak between the top two hoops. The release strikes
    the gutter with a twelve-frame flight time and sprays unevenly."""
    ripple=L.mat("Spirits",(.214,.128,.057),rough=.181,metal=.234,alpha=.501)
    wet=L.mat("Wet edge",(.061,.049,.028),rough=.123,metal=.432,alpha=.723)
    tea=L.mat("Small splash",(.513,.431,.237),rough=.094,metal=.208,alpha=.491)
    wood=L.mat("Wet end grain",(.177,.103,.061),rough=.171,alpha=.433)
    root=pivot("Liquid",(CASK.x,CASK.y,.991))
    prop(L.cyl("Surface",.234,.012,(0,0,0),wet,48),root)
    for f in (1,32,37,68,71,79,108,111,116,121,134,149,167,180):
        key(root,f,(CASK.x,CASK.y,value([(1,.997),(109,.992),(117,.957),(142,.95),(180,.921)],f)),
            angles=(.41*cos(f),.321*sin(f),0))
    rng=random.Random(592)
    def arc(t):
        return V((4.69-1.31*t+.163*t*t,9.337-.446*t,.916+.279*t-4.905*t*t))
    # The flow opens broad at the mouth, contracts then breaks into
    # separate reflective ribbons at the bottom. A travelling edge
    # follows the fall all the way to the first grate splash.
    def jet(f,branch):
        grid=[]
        gt=max(0.,min(.465,(f-109)/30.))
        fade=min(1.,gt*27.)
        for j in range(35):
            t=gt*j/34
            p=arc(t)
            pressure=value([(108,1.),(117,1.),(131,.963),(151,.801),(180,.632)],f-t*30)
            s=26*t-.863*f+branch*.79
            p.x+=t*(.242*(1.-pressure)+.027*sin(s))
            p.y+=.0091*branch+.011*sin(s*.821+branch*.31)+t*(.033*branch+.042*sin(s+branch*3.121)+.018*sin(s*3.631+branch))
            p.z+=.0042*sin(s*.591)+.121*t*branch*.244
            a=V((-.271,-.962,.0))
            b=V((.961*.87*t,-.134*t,1.-t))
            row=[]
            for i in range(13):
                q=tau*i/13
                radius=.031 if branch==0 else .0121*(.63+.46*cos(2.09*s+branch))
                r=fade*radius*pressure*(1.-t*.7)*(.94+.237*sin(s+q)+.354*cos(q*3+s)+.228*sin(4.71*s+q))
                row.append(p+1.613*a*(r*sin(q))+.916*b*(r*cos(q)))
            grid.append(row)
        return grid
    for j in (0,-1,1,2):
        obj=skin("Sheet of spirit",jet(108,j),ripple if j==0 else tea if j==2 else wet,loop=True)
        obj.shape_key_add(name="Closed")
        for f in range(109,181):
            spray=obj.shape_key_add(name="Run",from_mix=False)
            spray.data.foreach_set("co",[v for row in jet(f,j) for pt in row for v in pt])
            for i,q in ((f-1,0),(f,1),(f+1,0)):
                spray.value=q
                spray.keyframe_insert("value",frame=i)
    # A few wet trails appear before the gush comes through.
    for j in range(4):
        t=pi+.251+j*.039
        trail=rope("Leak",[(0,0,0)]*20,wood,.0021)
        for i,q in enumerate(trail.data.splines[0].points):
            z=.798-.73*i/19.
            r=.251+.064*sin(pi*z/.9)
            q.co=(*(CASK+V((r*cos(t),r*sin(t),z))),1.)
            for f,e in ((65,0),(78+j*3,.2),(97,.51),(118,1.),(180,.717)):
                q.radius=max(0.,min(1.,e*20.-i))
                q.keyframe_insert("radius",frame=f)
    hit=arc(.457)
    for j in range(227):
        start=110+rng.randint(0,61)
        upper=j<26
        origin=V((4.702,9.363,.946)) if upper else hit+V((rng.uniform(-.061,.193),rng.uniform(-.082,.091),.023))
        if not upper:
            start=max(123,start)
        v=V((rng.uniform(-1.087,.663),rng.uniform(-1.167,1.217),rng.uniform(.251,1.366)))
        splash=L.ball("Splash",rng.uniform(.002,.012),origin,rng.choice((wet,tea,ripple,tea)),2)
        key(splash,start-1,scale=0.)
        for f in range(16):
            t=f/30
            z=origin+t*v-4.905*t*t*Z
            key(splash,start+f,z,scale=(.83,.75,1.37) if f<15 and z.z>.017 else 0.)
    # Concentric capillary waves break wherever they cross a bar.
    # The upper bowl is a single deforming sheet. Off its edge the film
    # of liquid stretches into the gutter under the kerb.
    def bowl(f):
        path=arc(.45)
        path.x+=.055*sin(.112*(f-121))+.075*(1.-exp(-.021*(f-123)))
        path.y+=.018*cos(.38*f)
        age=max(.0,f-122)
        swell=min(1.,.221*age)
        dr=min(.384,.031+.022*age)
        grid=[]
        for k in range(17):
            row=[]
            u=k/16.
            for j in range(61):
                t=tau*j/61
                wobble=cos(8*t+.173*age)+.38*sin(19*t+age*.817)
                r=dr*u*(.777+.063*wobble+.136*sin(t))
                x=path.x+r*cos(t)
                y=path.y+r*sin(t)*1.241
                # Cast iron ribs carry a meniscus where it runs over them.
                height=.018*(max(.0,cos((x-4.061)*tau/.07)))**.53
                z=.019+height+.0051*sin(.94*age-84*r)*swell
                z+=.069*exp(-172*(r-.044)**2)*(.66+.41*wobble+.12*cos(71*r+.73*age))
                z-=.173*max(.0,u-.827)+.021*max(.0,(r-.139)/.29)
                row.append((x,y,max(.0,z)*swell))
            grid.append(row)
        return grid
    distort=skin("Breaking surface",bowl(122),wet,loop=True)
    distort.shape_key_add(name="Dry")
    for f in range(123,181):
        change=distort.shape_key_add(name="Turbulence",from_mix=False)
        change.data.foreach_set("co",[v for row in bowl(f) for pt in row for v in pt])
        for k,w in ((f-1,0),(f,1),(f+1,0)):
            change.value=w
            change.keyframe_insert("value",frame=k)
    for j in range(16):
        y=8.972+rng.uniform(-.383,.417)
        run=L.ball("Gutter film",1.,(4.416,y,.007),wet,2)
        start=129+int(49*abs(y-9.123))
        key(run,start-1,scale=0.)
        key(run,180,scale=(rng.uniform(.113,.225),rng.uniform(.217,.349),rng.uniform(.004,.009)))
    panel((4.471,9.718,.481),(4.193,9.11,.03),8.75,.26,(1.,.837,.697),False,.473)


def shoot(s,scene,actors,n):
    a=actors["patient"]
    outfit(a,"homburg",.077,2)
    for i in range(4):
        outfit(actors["extra"+str(i)],["peaked","bowler","homburg","cap"][i],
               [.053,.136,.1,.074][i],(3,1,0,4)[i])
    hammer(a,n)
    traffic(52,4.5,39,clear=(1,5.,7.))
    bank_front(7.5,8.,3.907)
    # The neighbouring shops have put up their slatted shutters. A
    # painted hoarding shelters the two men furthest from the camera.
    wood=layered("Weathered boards",(.025,.019,.011),(.161,.113,.086),8,.009,.81)
    pale=layered("Empty cornice",(.123,.081,.037),(.372,.282,.153),5,.018,.811)
    for i,y in enumerate((12.114,15.897,19.704)):
        x=7.321
        box("Shutters",(.131,3.82,2.411),(x,y,1.353),wood)
        for j in range(17):
            box("Louvre",(.057,3.761,.138),(x-.067,y,.241+j*.139),wood,rot=(0,13,0),edge=.008)
        for z in (.311,1.727,2.646):
            box("Shutter lock",(.093,3.857,.083),(x-.137,y,z),pale,edge=.017)
        for j in (-1,1):
            box("Shutter rail",(.203,.137,2.573),(x-.053,y+1.871*j,1.414),pale)
        box("Hood",(.527,3.821,.144),(x-.18,y,2.771),pale,edge=.031)
    for p in scene.objects:
        if p.name.startswith(("sign_h19_sign_saloon","sign_h19_sign_wines")):
            p.location.x=7.262
        elif p.name.startswith("sign_"):
            p.location.x+=.056
    cooperage(n)
    spill(n)
    panel((3.213,8.037,2.765),(5.097,9.934,1.342),97,.911,(1.,.759,.513))
    panel((6.719,10.019,3.331),(5.203,9.722,1.443),131,1.29,(1.,.753,.41))
    panel((4.133,8.917,1.017),(4.961,9.469,.811),5.163,.413,(1.,.621,.342),False)
    panel((4.342,8.763,2.838),(5.931,9.553,1.069),54,.718,(.728,.781,.85))
    scene.view_settings.exposure=-.297
    def release(f):
        if f<44:
            pos=value([(1,(.417,5.987,1.563)),(39,(.716,6.376,1.491))],f)
            return pos,(5.491,9.024,1.789),31,1.3,ORIGIN+F*.432+Z*1.424
        if f<89:
            pos=value([(44,(3.06,8.428,1.091)),(79,(2.857,8.719,.991))],f)
            aim=value([(44,(5.141,9.731,1.392)),(61,(5.163,9.851,1.69)),(73,(5.,9.693,1.271)),
                (88,(5.06,9.763,1.416))],f)
            return pos,aim,39,1.07+1.53*damp(f,70,11,8),a["bp"]["Head"][f-1]
        pos=value([(89,(3.914,8.854,1.312)),(107,(3.842,8.731,1.443)),
            (122,(3.729,8.362,1.257)),(146,(3.614,8.133,1.197)),(180,(3.522,8.089,.914))],f)
        aim=value([(89,(4.906,9.379,1.041)),(108,(4.899,9.404,1.086)),
            (115,(4.831,9.371,.973)),(128,(4.672,9.339,.644)),(145,(4.363,9.213,.203)),
            (169,(4.228,9.094,.091)),(180,(4.181,9.094,.079))],f)
        return pos,V(aim)+Z*.041*damp(f,108,9,6),41,1.18+3.1*damp(f,108,12,9),aim
    operate(scene,n,release,5.32,.56)


ROLL={"hi_prohibition":(prep,shoot)}
