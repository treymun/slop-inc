"""An aperture. Countershot in the sealed room, and a sealed inner doorway."""
import copy
import random
from period8_tools import *
from period8_tailor import fit
from period8_station import hurricane
from period8_traverse import dust


def prep(s):
    # Substitute carved guardians for the two people painted black.
    s["extras"]=[]
    s["set_opts"].update(clones=[],couches=[[1.846,1.55,178,1.673]],
        hole_n=41,boxes=[[-1.31,2.286],[2.04,3.4]])
    s['set_opts'].update(ambient=.024,passage_light=7.,passage_at=[.21,6.79,1.837],
        hole=[.3,1.501,.937,.721],seal_t=.203,hole_flare=1.161,hole_n=41,
        hole_jag=.126,lumps=13,rubble=21,door_c=[.526,.469,.391],passage_w=2.6)
    s.update(light_scale=.92,pos=[.532,5.539,.01],yaw=-11)
    s['outfit']=dict(paint=dict(arms=[.097,.091,.076],torso=[.113,.102,.093],legs=[.082,.077,.069]))
    s['path']=[[1,[.181,.364,0]],[21,[.113,.226,0]],[38,[.048,.096,0]],[56,[.014,.018,0]],
        [78,[.021,-.013,-.032]],[119,[-.011,.013,-.011]],[139,[.003,.008,-.016]],[164,[.021,.021,.007]],[180,[.054,.047,0]]]
    actor(s,5,"speak",[(1,.061),(39,.18),(57,.21),(68,.46),(77,.026),(93,.337),(158,.12),(178,.49)],
        [(1,-.59,-.16),(42,-.42,-.39),(49,-.48,.023),(58,.051,.54),(67,.24,.44),
        (79,-.061,.07),(92,-.477,.41),(143,-.56,.039),(162,-.116,.56),(171,-.16,.22)],
        [9,45,72,86,139,179],cut="short04",
        gripL=[(1,.311),(28,.11),(67,.27),(93,.5),(117,.34),(154,.44),(179,.73)],
        gripR=[(1,.911),(31,.858),(67,.91),(104,.909),(139,.899),(170,.918)])
    bend(s,pose("Spine01","x",(1,3),(17,9),(43,17),(65,23),(78,21),(99,24),(147,21),(166,18),(180,16)),
        pose("Head","x",(1,2),(39,-6),(52,-13),(64,-24),(79,-16),(101,-22),(132,-8),(154,-26),(174,-34)),
        pose("Head","z",(1,0),(48,4),(69,15),(102,1),(166,9),(179,16)),
        pose("Head","y",(1,4),(25,-17),(41,13),(64,-11),(83,22),(105,-4),(163,-17),(180,7)))
    s['reach']=[dict(bone='RightForeArm',keys=[
        [1,[.422,5.664,1.113],1],[11,[.388,5.428,1.189],1],[25,[.322,5.246,1.316],1],
        [43,[.238,5.063,1.322],1],[55,[.201,4.974,1.328],1],[67,[.182,4.931,1.296],1],
        [82,[.193,4.971,1.334],1],[107,[.133,4.921,1.351],1],[138,[.244,4.994,1.269],1],
        [151,[.277,4.998,1.287],1],[173,[.219,4.992,1.33],1],[179,[.197,5.042,1.317],1]]),
        dict(bone='LeftForeArm',keys=[[1,[.904,5.691,1.196],.19],[25,[.948,5.531,1.321],1.],
            [66,[.968,5.462,1.494],1.],[125,[.963,5.456,1.491],1.],[179,[.961,5.471,1.481],1.]])]
    b=dict(char="office",glb="office_lib0.glb",clips=copy.deepcopy(s["clips"]),pos=[-.013,5.719,-.075],
        yaw=16,outfit=dict(paint=dict(arms=[.14,.122,.098],torso=[.11,.088,.061],legs=[.081,.076,.063])),
        path=[[1,[-.111,.339,0]],[34,[-.041,.113,-.018]],[59,[.004,.017,-.019]],
            [92,[.013,-.018,-.017]],[137,[.009,.006,-.017]],[180,[-.019,.047,.013]]])
    actor(b,15,"gasp",[(1,.0),(41,.26),(64,.32),(92,.667),(120,.41),(151,.27),(163,.13),(172,.53)],
        [(1,.19,-.017),(41,.418,-.367),(66,.414,-.21),(73,.13,-.11),(89,.514,.363),
         (151,.233,.216),(163,.512,.434),(176,.711,.23)],[11,49,79,128,161],
         cut="receding",gripR=[(1,.52),(51,.61),(99,.21),(155,.26),(180,.11)])
    bend(b,pose("Spine","x",(1,0),(43,4),(71,11),(109,14),(149,9),(179,18)),
        pose("Head","x",(1,4),(41,8),(62,6),(79,-7),(93,-19),(147,-7),(168,-13),(181,-11)),
        pose("Head","y",(1,-16),(59,18),(92,-11),(131,-4),(151,17),(176,27)),
        pose("Head","z",(1,-4),(65,-13),(101,1),(133,-7),(174,-12)))
    b['reach']=[dict(bone='RightForeArm',keys=[[1,[-.247,5.781,1.113],.45],
        [34,[-.304,5.531,1.149],.91],[49,[-.281,5.46,1.413],1.],
        [85,[-.267,5.447,1.491],1],[128,[-.269,5.447,1.487],1],[180,[-.27,5.441,1.496],1]])]
    s['extras'].append(b)
    directions(s,"A watchman on either side of a sealed inner door. The first operator frames the break from the dark side of the excavation.",
        [(1,"dry brushing and shuffling in a low passage"),(11,"knuckle off limestone"),
         (24,"candle crosses the threshold, weak hiss in the draught"),(35,"fine powder and plaster"),
         (45,"cut in, creak of leather"),(59,"breath held"),(70,"last chips come down"),
         (84,"whisper and a scrape"),(91,"splice to the waiting figures"),
         (116,"widen out into a much larger echo"),(136,"small clay chips settling below"),
         (157,"back at the candle"),(170,"low words in reply")],dye="amber",cuts=[45,91,157],wear=1.021,edge_flare=.53)


def chamberstick(a,n):
    # At this degree of curl the centre of the space between the first two
    # joints is 95 mm forward of the wrist and 43 mm toward the heel.
    metal=layered("Hot brass",(.088,.044,.022),(.437,.268,.084),9,.015,.328,.64)
    wax=layered("Beeswax",(.311,.227,.139),(.894,.771,.533),17,.012,.68)
    char=L.mat("Carbon",(.012,.009,.006),rough=.82)
    r=pivot("Spill stick",(0,0,0))
    for rad,z,h,m in [(.019,0,.143,metal),(.022,-.07,.018,metal),(.024,.072,.019,metal),
            (.071,.079,.005,metal),(.066,.081,.006,wax),(.016,.124,.095,wax),(.002,.176,.017,char)]:
        prop(rolled(L.cyl("Grip",rad,h,(0,0,z),m,48),.00162),r)
    rings("Catch pan",[(.029,.029,.067),(.041,.041,.068),(.072,.072,.077),(.075,.075,.086),
        (.072,.072,.088),(.071,.071,.079),(.052,.052,.079)],metal,r)
    for v in (-.17,.72,1.41,3.,4.397):
        x,y=.016*cos(v),.016*sin(v)
        h=.031+.019*cos(3*v)
        prop(rod("Wax",(x,y,.166),(x,y,.166-h),.003,wax,.002),r)
        prop(L.ball("Wax",.003,(x,y,.166-h),wax,2,(1.,1.,1.67)),r)
    red=L.mat("Fire",(.98,.603,.287),emit=(1,.522,.16),emit_strength=8)
    flame=prop(pivot("Convection",(0,0,.177)),r)
    core=rings("Candle flame",[(0,0,-.004),(.008,.006,.005),(.008,.007,.011),(.005,.005,.022),
        (.002,.002,.028),(0,0,.04)],red,flame,18,lambda p,t,i:(p[0]+.001*sin(i*1.6),p[1],p[2]))
    light=prop(L.light("Wick","POINT",(0,-.006,.204),(1,.531,.269),4.7,.036),r)
    for f in range(1,n+1):
        p=a['bp']['RightHand'][f-1]+V((.043,-.095,-.001))
        flutter=.15*sin(.417*f)+.074*cos(.723*f)+.037*cos(1.309*f)
        draught=damp(f,23,16,17)-damp(f,65,18,11)+damp(f,152,19,12)
        key(r,f,p,(2*sin(f*.174),1.7*cos(f*.214),0))
        key(flame,f,angles=(38*draught,39*flutter-19*draught,7*f),
            scale=(1.,1.,.97+flutter*.84-.312*draught))
        light.data.energy=(1.+.461*flutter-.18*draught)*value([(1,3.1),(24,2.62),(47,3.2),
            (83,4.8),(132,5.317),(164,3.86)],f)
        light.data.keyframe_insert('energy',frame=f)
    return r


def stones(n):
    rng=random.Random(435)
    limestone=layered("Crust",(.17,.129,.064),(.704,.62,.416),6,.008,.932)
    ore=layered("Margin",(.051,.032,.022),(.44,.319,.251),6,.011,.868)
    # The lip is a flared Boolean cut. Nominal radii leave crumbs
    # unsupported on the low side. Trace the actual stone at both
    # depths, leaving only part of each chip clear of its bed.
    for ob in list(bpy.context.scene.objects):
        if ob.name.startswith("seal_lump"):
            ob.hide_render=True
    dep=bpy.context.evaluated_depsgraph_get()
    wall=bpy.data.objects["seal_wall"].evaluated_get(dep)
    mat=wall.matrix_world
    inv=mat.inverted()
    sill=min((mat@V(p)).y for p in wall.bound_box)
    fixed=[]
    for j in range(153):
        t=rng.random()*tau
        r=rng.uniform(.006,.029)
        if j>115:
            r*=1.57
        y=sill+rng.uniform(.004,.192)
        start=V((.3,y,1.501))
        d=V((cos(t),.0,sin(t)))
        ok,p,norm,_=wall.ray_cast(inv@start,inv.to_3x3()@d)
        if not ok:
            continue
        hit=mat@p
        if (hit-start).length>.721:
            continue
        fixed.append((hit,t,r,rng.choice((ore,limestone))))
    for p,t,r,material in fixed:
        shard=L.ball("Granular edge",r,p,material,2,(1.091,.847,.691))
        shard.rotation_euler.y=-t+.347
        for v in shard.data.vertices:
            v.co*=rng.uniform(.886,1.113)
        shard.data.update()
    # Fine moving grit follows the original paths.
    rng=random.Random(435)
    for j in range(104):
        rng.random(); rng.random(); rng.random(); rng.choice((0,1))
    for j in range(48):
        f0=rng.choice((11,33,68))+rng.randint(0,5)
        x=rng.choice((-.071,.665))+.031*rng.random()
        y=5.206+.037*rng.random()
        z=1.642+.187*rng.random()
        rock=L.ball("Drifting grit",.002+.008*rng.random(),(x,y,z),limestone,1,(1.46,.73,1.16))
        vx,vy=rng.uniform(-.102,.107),rng.uniform(-.136,-.016)
        key(rock,f0-1,scale=0)
        for k in range(16):
            t=k/30.
            key(rock,f0+k,(x+vx*t,y+vy*t,z-4.8*t*t),(268*t,201*t,j*6+434*t),(1.46,.73,1.16) if k<15 else 0)
    for j in range(2):
        dust(23+j*31,(.093+j*.53,5.243,1.526),(.021,-.563,-.372),34,j,.161,49,8)
    dust(104,(.12,3.466,1.633),(.323,-.541,-.286),47,7,.617,74,15)


def sentinel(root,j,gilt,white,blue):
    """Two invented votive figures, carved in place for this view.
    Dark lacquer on wood. The pendant and the ears are hammered gold."""
    ebony=layered("Lacquer",(.006,.006,.006),(.038,.023,.011),4,.017,.341,.14)
    rust=layered("Red jasper",(.091,.017,.013),(.231,.053,.024),7,.014,.39)
    def band(name,levels,m=gilt):
        return rings(name,levels,m,root,44)
    def stone(p,r,s,m=ebony):
        return prop(L.ball("Stone",r,p,m,3,s),root)
    def bar(p,q,r,m=gilt,r2=None):
        return prop(rod("Turned",p,q,r,m,r2),root)
    def line(points,r,m=gilt):
        return prop(rope("Prayer",points,m,r),root)
    # A single draped body above an uneven stance, worked by hand in
    # joined horizontal sections rather than the cut of a modern jacket.
    for d in (-1,1):
        v=.098 if d==1 else -.063
        stone((d*.104,v+.067,.139),.081,(.92,1.877,.52))
        bar((d*.102,v,.163),(d*.083,v*.712,.487),.038,ebony,.066)
        bar((d*.083,v*.712,.487),(d*.081,.0,.875),.066,ebony,.089)
        for k in range(3):
            z=.197+k*.022
            bar((d*.102,v,z),(d*.102,v,z+.019),.053,blue if k==1 else gilt)
        for k in range(4):
            y=v+.164
            stone((d*.104+(k-1.5)*.028,y,.138),.017,(1.,1.7,1.),gilt)
    rings("Pleats",[(.188,.156,.624),(.227,.182,.627),(.219,.179,.667),(.181,.149,.932),
        (.177,.136,1.016),(.161,.131,1.13)],gilt,root,112,
        lambda p,r,i:(p[0]*(1.+.02*cos(42*r)),p[1]*(1.+.024*cos(42*r)),p[2]-.027*sin(r)))
    for z in (.636,.652,.672):
        rings("Hem",[(.229,.182,z),(.227,.184,z+.009)],blue,root,64,lambda p,r,i:(p[0],p[1],p[2]-.027*sin(r)))
    band("Lacquer",[(.176,.132,1.032),(.151,.119,1.163),(.173,.133,1.266),
        (.193,.127,1.345),(.207,.124,1.407),(.197,.111,1.46),(.129,.094,1.497),
        (.091,.08,1.539),(.085,.078,1.663)],ebony)
    # Layered broad collar and pectoral.
    for k in range(6):
        x=.101+.021*k
        y=.114+.014*k
        z=1.557-.022*k
        rings("Collar",[(x,y,z),(x+.02,y+.012,z-.021)],(gilt,blue,gilt,rust,gilt,blue)[k],
            root,56,lambda p,r,i:(p[0],p[1],p[2]-(.026+.021*k)*max(0.,sin(r))))
    for k in range(13):
        t=(k-6)*.211
        stone((.214*sin(t),.186*cos(t),1.412-.13*cos(t)),.017,(1.,1.,1.46),gilt)
    stone((0,.196,1.269),.047,(.881,.316,1.369),gilt)
    stone((0,.208,1.269),.034,(.881,.316,1.369),blue)
    bar((0,.155,1.134),(0,.181,1.247),.012,gilt)
    sign=1 if not j else -1
    for d in (-1,1):
        high=d==sign
        elbow=V((d*.244,.068,1.186 if high else 1.14))
        hand=V((d*.237,.291,1.202)) if high else V((d*.216,.096,.919))
        wrist=hand.lerp(elbow,.23)
        bar((d*.176,0,1.437),elbow,.068,ebony,.046)
        stone(elbow,.047,(1.,1.,1.))
        bar(elbow,wrist,.048,ebony,.036)
        bar(wrist,hand,.033,ebony,.048)
        bar(wrist.lerp(elbow,.249),wrist.lerp(hand,.071),.055)
        bar(wrist.lerp(elbow,.173),wrist.lerp(elbow,.112),.056,blue)
        for k in range(3):
            z=1.324+.022*k
            bar((d*.21,.034,z),(d*.21,.034,z+.017),.067,blue if k==1 else gilt)
        stone(hand,.052,(.891,1.,1.187 if high else 1.53))
        if high:
            x,y,z=hand
            bar((x,y,.104),(x,y,2.021),.018)
            for k in range(4):
                v=z-.036+.024*k
                line([(x+d*.023,y-.037,v),(x+d*.026,y+.013,v),(x,y+.034,v),(x-d*.031,y+.013,v)],
                    .011,ebony)
            stone((x,y,2.033),.034,(1.,1.,1.347),gilt)
            for v in (1.958,1.979,.161,.186):
                bar((x,y,v),(x,y,v+.017),.023,blue)
    # Black masks under a flared headdress. One long pointed nose,
    # the other a small curved beak. A glint from the inlaid glass.
    stone((0,.009,1.681),.12,(1.,1.032,1.112))
    band("Hood",[(.127,.127,1.746),(.133,.121,1.779),(.12,.119,1.821),
        (.103,.094,1.854),(.064,.068,1.867),(0,0,1.871)])
    for d in (-1,1):
        for k in range(17):
            u=k/17
            x=d*(.119+.06*u)
            z=1.764-.294*u
            section=[(x-d*.032,-.069,z),(x+d*.027,-.067,z),(x+d*.011,.111,z),(x-d*.018,.118,z)]
            skin("Lappet",[section,[(p[0]+.003*d,p[1],p[2]-.019) for p in section]],
                blue if k%2==1 else gilt,root,True)
        stone((d*.051,.112,1.695),.025,(1.176,.418,.573),white)
        stone((d*.048,.12,1.696),.009,(.928,.768,1.31),ebony)
        line([(d*.019,.119,1.714),(d*.052,.119,1.716),(d*.104,.108,1.699)],.005)
        if j==0:
            grid=[[(d*(.047+.077*q),.059,z),(d*(.087+.037*q),.084,z),
                    (d*(.133-.009*q),.048,z),(d*(.104+.02*q),-.024,z)]
                    for q,z in ((0,1.79),(.11,1.839),(.56,1.907),(1.,1.971))]
            skin("Ear",grid,ebony,root,True)
            line([(d*.058,.079,1.821),(d*.092,.071,1.877),(d*.124,.065,1.971)],.006)
    if j==0:
        bar((0,.072,1.658),(0,.218,1.621),.065,ebony,.032)
        stone((0,.223,1.629),.024,(1.51,.881,.733),gilt)
        line([(-.039,.183,1.61),(0,.232,1.608),(.039,.183,1.61)],.003)
    else:
        stone((0,.133,1.651),.042,(1.,1.431,1.113),gilt)
        line([(0,.161,1.662),(0,.199,1.633),(0,.184,1.597)],.014)
        stone((0,0,1.909),.084,(1.,.291,1.),rust)
        line([(.084*cos(t),.013,1.909+.084*sin(t)) for t in (i*tau/44 for i in range(45))],.008)

def guardians():
    gilt=layered("Crown",(.238,.104,.032),(.679,.429,.116),8,.013,.334,.8)
    blue=L.mat("Lapis",(.009,.029,.052),rough=.218,metal=.234)
    white=L.mat("Alabaster",(.64,.534,.327),rough=.56)
    for j,x in enumerate((-.34,.94)):
        podium=pivot("Guardian",(x,2.75,0))
        sentinel(podium,j,gilt,white,blue)
        # Rifted stone and gold eyelets on the cove moulding.
        for z,w,h in ((.008,.618,.016),(.083,.604,.006),(.095,.639,.011)):
            box("Fillet",(w,.568,h),(0,0,z),gilt,podium)
        for i in range(9):
            q=(i-4)*.058
            prop(rod("Eyelet",(q,.284,.036),(q,.289,.036),.013,gilt),podium)
            prop(rod("Eyelet",(q,.288,.036),(q,.291,.036),.009,blue),podium)
        for i in range(4):
            rings("Belt",[(.162+i*.002,.131,1.126+.011*i),(.164+i*.002,.132,1.137+.011*i)],
                gilt if i in (0,3) else blue,podium,44)
        # A dropped panel with reed striping and a bead fringe.
        for i in range(-6,7):
            p=(.0139*i,.224-.00038*i*i,.941)
            box("Strip",(.0139,.008,.318),p,blue if i%3==0 else gilt,podium,rot=(-8,0,0))
            prop(L.ball("Edge bead",.0073,(p[0],p[1]-.021,.778),white,2),podium)
        for i in range(4):
            t=.009*i
            rings("Diadem",[(.114+t*.4,.122+t*.6,1.796-t),(.114+t*.4,.122+t*.6,1.803-t)],
                blue if i%2 else gilt,podium,48)
        prop(L.ball("Keystone",.021,(0,.132,1.789),gilt,3,(.973,.614,1.692)),podium)
        prop(L.ball("Keystone",.014,(0,.144,1.791),blue,3,(1.,.51,1.61)),podium)
    # Fine trims to the innermost door, a glimpse of the matching seal.
    paint=layered("Brown ochre",(.093,.05,.023),(.334,.123,.049),9,.013,.91)
    for x in (-.249,.85):
        for t in (x-.009,x+.009):
            box("Left edge",(.006,.006,1.871),(t,1.084,.938),paint)
    for z in (1.816,1.829):
        box("Upper edge",(1.103,.006,.006),(.3,1.084,z),paint)
    L.cyl("Seal",.124,.022,(.296,1.093,1.258),paint,56,(90,0,0))
    for j in range(6):
        t=tau*j/6
        L.cyl("Emblem",.048,.009,(.296+.067*cos(t),1.104,1.258+.067*sin(t)),gilt,6,(90,30,0))


def shoot(s,scene,actors,n):
    a,b=actors['patient'],actors['extra0']
    fit(a,.107,2)
    fit(b,.119,0)
    palm(a,"Right",[(1,1.,(0,-1,0),(0,0,1)),(180,1.,(0,-1,0),(0,0,1))])
    palm(a,"Left",[(18,0.,(.18,0,.9),(-1,0,0)),(32,1.,(.23,.02,.9),(-1.,0,0)),
                  (113,1.,(.16,.01,1),(-1,0,0)),(180,1.,(.16,.01,1),(-1,0,0))])
    palm(b,"Right",[(37,0.,(-.11,.1,.94),(1,0,0)),(55,1.,(-.09,.01,1),(1,0,0)),
                (180,1.,(-.061,.021,1),(1,0,0))])
    chamberstick(a,n)
    stones(n)
    guardians()
    # A cold, distant light above the steps, a lantern outside. In the
    # inner room the two gold surfaces light up a beat apart.
    hurricane((-.714,6.327,1.877),n,7.,1.3,42,.744)
    panel((-.014,7.413,2.481),(.12,5.611,1.501),28,.719,(.518,.697,.972))
    panel((.32,4.007,1.742),(.309,5.62,1.46),4.612,.443,(1,.594,.33),False)
    panel((.141,5.382,1.638),(-.008,5.724,1.473),2.24,.293,(1.,.57,.26),False)
    panel((-.211,4.741,1.541),(.562,5.48,1.612),2.89,.38,(1.,.71,.456),False)
    for x,k in ((.89,28),(-.447,43)):
        lamp=panel((.421+x*.13,4.189,1.593),(x,2.749,1.18),11.,.477,(1,.654,.269),True,1.17)
        key_power(lamp,[(1,.16),(k,1.191),(k+19,13.813),(78,14.759),(93,16.138),
             (112,24.652),(138,36.311 if x<0 else 34.771),(179,27.321)])
    for x in (-1.791,2.373):
        panel((x,1.998,2.166),(.321,2.781,1.173),14,.474,(1.,.541,.245),False)
    panel((.023,2.187,2.39),(.311,1.112,.66),8.7,.641,(.691,.678,.633),False)
    scene.view_settings.exposure=-.071
    def opening(f):
        if f<45:
            loc=value([(1,(-.484,3.23,1.242)),(24,(-.354,3.427,1.304)),(44,(-.149,3.62,1.394))],f)
            return loc,(.272,5.311,1.5),42,1.311,(.32,5.104,1.463)
        if f<91 or f>=157:
            loc=value([(45,(.121,4.133,1.381)),(88,(.156,4.203,1.442)),(156,(.061,4.136,1.421)),
                (172,(.037,4.19,1.462)),(180,(.041,4.139,1.482))],f)
            aim=value([(45,(.283,5.52,1.459)),(77,(.253,5.573,1.512)),(141,(.25,5.629,1.523)),
                (180,(.212,5.526,1.498))],f)
            return loc,aim,46,1.137,focus((.28,4.917,1.51),(.267,5.486,1.545),
                value([(45,.12),(58,.975),(83,.953),(156,.959),(180,1.)],f))
        loc=value([(91,(.183,5.599,1.614)),(114,(.102,5.301,1.599)),
               (137,(.081,4.869,1.447)),(156,(.137,4.618,1.302))],f)
        aim=value([(91,(.379,2.857,1.625)),(117,(.319,2.811,1.332)),(156,(.374,2.292,1.307))],f)
        return loc,aim,28,-.731,(.433,2.748,1.361)
    operate(scene,n,opening,4.726,.461)


ROLL={'hi_tutankhamun':(prep,shoot)}
