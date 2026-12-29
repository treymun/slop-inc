"""The shaving glass. Silver wearing thin at the corner of a dugout mirror."""
from period8_tools import *
from period8_billet import underground,boxroom,desk,taper,shirt
import random


PLANE=-.387
LEFT=-.492
RIGHT=-.082
CENTER=(LEFT+RIGHT)*.5
STOP=1.484


def hem(f):
    x=value([(1,-.531),(151,-.531),(155,-.453),(159,-.212),(162,-.074),
             (164,-.057),(167,-.069),(170,-.063)],f)
    return x


def prepare(s):
    underground(s,157,.091)
    s.update(pos=[-.066,.2,.0],yaw=0.)
    s["path"]=[[1,[.0,.0,.0]],[125,[.0,.0,.0]],[148,[-.018,-.084,.0]],[170,[-.016,-.139,.0]]]
    s['set_opts'].update(fill=.0,day_e=3.)
    s["skin"].update(pattern_edge=[.67,[78,.584],[170,.543]])
    actor(s,6,"fear",[(1,.136),(15,.213),(39,.347),(57,.441),(73,.391),
           (90,.263),(104,.379),(117,.591),(131,.371),(139,.691),(151,.259),(167,.199)],
          [(1,-.463,.13),(14,-.369,-.17),(24,-.781,.167),(34,-.471,.119),
           (43,-.117,.071),(51,-.311,-.491),(67,-.311,-.617),
           (73,.337,-.49),(87,-.17,-.614),(98,-.447,.074),(108,-.782,-.031),
           (117,-.436,.137),(128,.717,.141),(134,.617,-.381),(142,-.371,-.349),
           (151,-.621,.137),(157,-.479,.169),(168,.617,.167)],
          [23,44,55,79,93,109,131,141,167],hat=False,cut="short01",tight_collar=False,
          gripR=[(1,.319),(11,.183),(18,.061),(23,.021),(37,.021),(48,.147),
                 (59,.199),(64,.471),(74,.211),(88,.039),(95,.371),(109,.244),
                 (121,.317),(135,.417),(144,.189),(148,.127),(151,.574),(162,.579),(170,.461)],
          gripL=[(1,.181),(31,.331),(46,.211),(61,.109),(67,.417),(84,.191),
                  (96,.339),(112,.243),(127,.68),(140,.419),(157,.24),(161,.774)],
          lids=[(1,.113),(16,.19),(28,.163),(43,.291),(71,.147),(87,.08),
             (106,.074),(113,.031),(126,.179),(142,.517),(151,.183),(164,.39)])
    bend(s,pose("Head","x",(1,-3),(22,-13),(39,-16),(53,-7),(65,4),(79,-3),
           (98,-7),(108,-6),(119,-4),(133,7),(142,-13),(154,-14),(167,-7)),
        pose("Head","y",(1,-7),(13,-14),(24,-16),(33,-19),(47,-8),(59,-7),
           (77,6),(89,-3),(101,-9),(111,-18),(124,-14),(132,6),
           (141,-17),(151,-19),(166,17)))
    s["reach"]=[dict(bone="RightForeArm",pole=(-1.63,.367,.217),pole_angle=-48.,keys=[
          [1,[-.394,-.031,1.121],.617],[8,[-.457,-.146,1.171],.781],
          [15,[-.467,-.177,1.211],.913],[19,[-.443,-.25,1.302],.986],
          [22,[-.399,-.318,1.337],1.],[30,[-.361,-.318,1.386],1.],
          [37,[-.322,-.318,1.417],1.],[41,[-.317,-.207,1.376],1.],
          [44,[-.321,-.178,1.314],1.],[49,[-.337,-.179,1.169],1.],[56,[-.367,-.179,1.063],1.],
          [60,[-.356,-.13,1.017],1.],[68,[-.367,-.119,1.024],1.],
          [76,[-.346,-.117,1.111],.967],[87,[-.414,-.159,1.219],.729],
          [99,[-.441,-.10,1.126],.85],[107,[-.537,.0,1.103],.213],
          [114,[-.411,.289,1.019],.0],[119,[-.037,.311,1.041],.0],[132,[-.14,.267,.971],.0],
          [141,[-.513,.03,1.237],.719],[145,[-.647,-.127,1.317],.931],
          [149,[-.663,-.209,1.439],1.]]+
          [[f,[hem(f)-.101,-.227,STOP],1.] for f in range(151,171)]),
       dict(bone="LeftForeArm",pole=(1.54,.279,-.073),pole_angle=-136.,keys=[
          [1,[.143,-.011,1.097],.271],[13,[.149,-.087,1.087],.629],
          [26,[.163,-.146,1.143],.671],[43,[.119,-.114,1.127],.549],
          [57,[-.021,-.084,1.134],.943],[62,[-.068,-.136,1.049],.961],
          [66,[-.071,-.189,1.019],.973],[72,[-.036,-.118,1.086],.983],
          [84,[-.041,-.069,1.121],.779],[96,[.111,.016,1.097],.851],
          [106,[.163,.038,1.093],.747],[113,[-.237,.069,1.127],.639],
          [124,[-.534,.01,1.093],.407],[134,[-.497,-.029,1.213],.877],
          [146,[.006,-.087,1.157],.813],[163,[.091,-.098,1.169],.921]])]
    directions(s,"The barber's stall. One finger trails across the silver. A man inspects his own palms in a chipped basin, hears the latch behind him and pulls the blind across his reflection.",
       [(1,"drip in a tin bowl"),(8,"nervous breath"),(22,"fingers squeak on mirror"),
        (37,"wet glass"),(47,"sleeve"),(60,"hand skims enamel rim"),(66,"running water, small spill"),
        (80,"drops on enamel"),(94,"a dry inward breath"),(108,"latch opens"),
        (115,"draught behind him, curtain"),(139,"short groan"),
        (151,"metal click against brass"),(157,"curtain runners on brass rod"),
        (164,"last ring stops")],cuts=[49,91],wear=.89,edge_flare=.597,dye="sepia")


def hands(a):
    palm(a,"Right",[(1,.41,(.08,-.37,-.89),(.513,-.41,.17)),
           (14,.849,(.27,-.66,.713),(.884,.347,.167)),
           (21,1.,(.087,-.114,.975),(.991,.17,.0)),
           (37,1.,(.087,-.114,.975),(.991,.17,.0)),
           (46,1.,(.226,-.789,.37),(.874,-.113,.519)),
           (59,1.,(.817,-.558,-.217),(.571,.821,.211)),
           (66,1.,(.83,-.537,-.19),(.556,.831,.104)),
           (79,.943,(.416,-.467,.54),(-.117,.691,.671)),
           (95,.749,(.354,-.741,-.461),(.591,-.191,.416)),
           (111,.133,(-.377,-.433,-.719),(.711,-.437,.271)),
           (133,.173,(-.471,-.573,-.531),(.147,.161,.799)),
           (145,.947,(.217,-.611,.749),(.17,.779,.741)),
           (150,1.,(.767,-.633,.057),(.047,.0,1.)),
           (170,1.,(.767,-.633,.057),(.047,.0,1.))])
    palm(a,"Left",[(1,.317,(-.211,-.441,-.711),(-.761,.17,.37)),
           (47,.731,(-.089,-.623,-.681),(-.759,.411,.359)),
           (59,1.,(-.811,-.577,-.317),(-.529,.637,.319)),
           (66,1.,(-.73,-.669,-.21),(-.417,.781,.149)),
           (83,1.,(-.417,-.593,.641),(.417,.643,.819)),
           (103,.197,(-.313,-.379,-.794),(-.821,-.137,.149)),
           (137,.117,(-.113,-.316,-.793),(-.641,-.531,.147)),
           (159,.317,(-.441,-.593,-.611),(-.544,.631,.113))])


def direct(s,scene,actors,n):
    a=actors["patient"]
    hands(a)
    boxroom(s,n,152,stairs=False)
    shirt(a,(.329,.321,.264),False,False)
    basin(n)
    brass=fitting(n)
    runner(n,brass)
    exposure(a,n,scene)


ROLL={"sy_skin_lesions":(prepare,direct)}

def basin(n):
    rng=random.Random(823)
    lining=layered("Enamel",(.341,.339,.234),(.817,.783,.667),17,.006,.261)
    blue=L.mat("Rim",(.043,.114,.181),rough=.213,metal=.366)
    clay=layered("Bar",(.43,.279,.119),(.764,.669,.41),14,.013,.63)
    iron=L.mat("Waste",(.036,.044,.05),rough=.47,metal=.78)
    water=L.mat("Basin water",(.187,.211,.219),rough=.064,metal=.384)
    moist=water.node_tree.nodes.get("Principled BSDF")
    moist.inputs["Transmission Weight"].default_value=.171
    moist.inputs["IOR"].default_value=1.334
    brass=layered("Tarnished brass",(.096,.047,.02),(.717,.371,.117),14,.01,.217,.74)
    ash=layered("Wash stand",(.021,.013,.006),(.143,.077,.04),11,.014,.517)
    stand=pivot("Wash stand",(-.218,-.217,.841))
    box("Shelf",(.729,.332,.031),(.0,.0,-.016),ash,stand,edge=.004)
    for sign in (1.,-1.):
        box("Knee",(.034,.283,.033),(.284*sign,.0,-.166),ash,stand,rot=(45.,.0,.0))
    rings("Bowl",[(.0,.0,.0),(.081,.081,.0),(.091,.091,.011),(.14,.14,.091),
          (.146,.146,.099),(.151,.151,.103),(.143,.143,.104),(.136,.136,.091),
          (.091,.091,.017),(.083,.083,.016),(.0,.0,.016)],lining,stand)
    rings("Blue enamel",[(.149,.149,.099),(.155,.155,.101),(.156,.156,.106),
           (.154,.154,.109),(.146,.146,.109),(.146,.146,.106),(.149,.149,.099)],blue,stand)
    box("Washing soap",(.057,.119,.027),(.283,-.014,.016),clay,stand,rot=(.0,.0,21.),edge=.011)
    rings("Dish",[(.0,.0,.0),(.061,.061,.003),(.071,.071,.013),
         (.067,.067,.014),(.059,.059,.007)],brass,pivot("Platter",(.065,-.231,.843)))
    for x,y,z in ((-.251,-.049,.036),(-.251,-.019,.037),(-.251,.011,.037)):
        prop(rod("Head",(.0+x,y,z),(x,y-.019,z),.011,iron),stand)
    box("Spare brush",(.029,.109,.069),(-.25,.0,.034),brass,stand,edge=.009)
    root=prop(pivot("Water",(.0,.0,.093)),stand)
    def grid(f):
        rows=[]
        for j in range(28):
            r=.0001+.132*j/27.
            row=[]
            for i in range(63):
                t=tau*i/63.
                x=r*cos(t)
                y=r*sin(t)
                wave=.121*sin(103*x+58*y+f*.391)
                for k,x0,y0 in ((1,-.053,.043),(59,-.011,.0),(64,.04,-.03),(68,.031,.0),(80,.06,.037)):
                    progress=(f-k)/30.
                    dist=((x-x0)**2+(y-y0)**2)**.5
                    if progress>=.0:
                        w=3.7 if 59<=k<=68 else .911
                        wave+=w*exp(-7.*progress-173.*(dist-.76*progress)**2)*sin(98.*dist-81*progress)
                row.append((x,y,.00194*wave))
            rows.append(row)
        return rows
    pool=skin("Ripple",grid(-3),water,root,True)
    pool.shape_key_add(name="Flat")
    for f in list(range(1,18,2))+list(range(58,91,2)):
        wave=pool.shape_key_add(name="Wave",from_mix=False)
        for v,p in zip(wave.data,[p for row in grid(f) for p in row]):
            v.co=p
        for i,p in ((f-2,.0),(f,1.),(f+2,.0)):
            wave.value=p
            wave.keyframe_insert("value",frame=i)
    # Water carried on the fingertips leaves the bowl on an arc.
    for j in range(57):
        k=62+j%8
        q=V((.041+rng.uniform(-.03,.034),-.019+rng.uniform(-.047,.039),.083))
        v=V((rng.uniform(-.481,.684),rng.uniform(-.644,.537),rng.uniform(.411,1.57)))
        spray=prop(L.ball("Spray",rng.uniform(.00071,.00211),(.0,.0,.0),water,2),stand)
        for f in range(k-1,k+13):
            dt=(f-k)/30.
            h=q+v*dt+V((.0,.0,-4.905*dt*dt))
            key(spray,f,h,scale=(.9,1.,1.671) if dt>.0 and h.z>.073 else .001)
    for j,(x,y,f) in enumerate(((-.057,.043,1),(.061,.039,80),(.027,-.034,82),(.041,.017,84))):
        drop=prop(L.ball("Drip",.0029,(x,y,.0),water,2),stand)
        for k in range(f-7,f+2):
            t=(k-f+5)/30.
            key(drop,k,(x,y,.229-4.905*t*t),scale=(1.,1.,1.4+.17*(k-f+5)) if f-5<=k<f else .001)

def fitting(n):
    rng=random.Random(117)
    wood=layered("Pine",(.059,.034,.017),(.291,.141,.061),14,.009,.731)
    japan=layered("Black japan",(.009,.006,.004),(.041,.037,.024),7,.014,.471)
    backing=layered("Split laths",(.017,.009,.007),(.117,.061,.032),9,.033,.811)
    brass=layered("Cabinet trim",(.167,.111,.037),(.467,.279,.096),9,.011,.397,.749)
    verdigris=layered("Lost silver",(.017,.019,.013),(.081,.091,.037),31,.007,.431,.279)
    dust=layered("Thumb marks",(.149,.149,.133),(.471,.437,.411),26,.013,.37,.213)
    # Plank returns enclose a genuine aperture exactly in the silver plane.
    # Squared stiles, flush inlay and a battered brass cap at the corners.
    for x0,x1 in ((-1.961,LEFT-.013),(RIGHT+.013,1.961)):
        num=max(1,round((x1-x0)/.147))
        w=(x1-x0)/num
        for j in range(num):
            x=x0+(j+.5)*w
            box("Cabinet side",(w-.0003,.051,1.931),(x,PLANE-.053,rng.uniform(.944,.964)),
               backing,edge=.002)
            for z in (.531,.961,1.801):
                rod("Nail",(x,PLANE-.036,z),(x,PLANE-.024,z),.0049,brass)
    for z,h in ((.628,1.261),(1.89,.277)):
        box("Cabinet centre",(.46,.061,h),(CENTER,PLANE-.061,z),backing,edge=.003)
    for x,d in ((LEFT,-1.),(RIGHT,1.)):
        box("Stile",(.053,.051,.551),(x+d*.021,PLANE,1.514),wood,edge=.0047)
        box("Bead",(.009,.013,.507),(x+d*.003,PLANE+.023,1.514),japan,edge=.0031)
        box("Line",(.004,.007,.511),(x+d*.029,PLANE+.025,1.514),brass,edge=.001)
        for z in (1.297,1.744):
            rod("Screw",(x+d*.023,PLANE+.014,z),(x+d*.023,PLANE+.031,z),.0056,brass)
    for z,d in ((1.274,-1.),(1.754,1.)):
        box("Apron",(.417,.053,.051),(CENTER,PLANE,z+d*.016),wood,edge=.0031)
        box("Bead",(.423,.014,.008),(CENTER,PLANE+.023,z-d*.006),japan,edge=.0027)
        box("Line",(.421,.007,.003),(CENTER,PLANE+.027,z+d*.019),brass,edge=.0013)
    # Silver lost around the bottom right, a few round fly specks and
    # two moustache-thin diagonal fractures. No translucent overdraw.
    for j in range(119):
        u=rng.random()
        if j%2:
            x=LEFT+.421*rng.random()
            z=1.261+.057*u**3
        else:
            x=RIGHT-.048*u**4
            z=1.273+.473*rng.random()
        r=rng.uniform(.00073,.0047)
        L.ball("Oxide",r,(x,PLANE,z),verdigris,1,(1.394,.124,.937))
    for j in range(171):
        x=rng.uniform(LEFT,RIGHT)
        z=rng.uniform(1.279,1.744)
        L.ball("Fleck",rng.uniform(.00017,.00091),(x,PLANE,z),dust if j%3 else verdigris,1,(1.,.231,1.12))
    for path in [[(-.489,1.677),(-.463,1.684),(-.435,1.669),(-.426,1.673),(-.396,1.667)],
                 [(-.461,1.683),(-.447,1.707),(-.449,1.717),(-.423,1.747)]]:
        rope("Crack",[(x,PLANE,z) for x,z in path],verdigris,.0007)
        rope("Edge",[(x,PLANE,z+.0011) for x,z in path],dust,.00039)
    # These fine tracks coincide with the measured wet fingertips.
    for finger,sweep in enumerate([(-.384,-.307,1.523,1.603),(-.375,-.289,1.511,1.586)]):
        x0,x1,z0,z1=sweep
        for j in range(17):
            t=j/17.
            r=rng.uniform(.00021,.00129)
            p=(x0+(x1-x0)*t+.006*sin(t*pi)+.0017*cos(71.*t),PLANE+.00053,z0+(z1-z0)*t)
            bead=L.ball("Wet print",r,p,dust,2)
            at=22+14*t
            key(bead,at-1,scale=.001)
            key(bead,at+1,scale=(1.,.21,1.17))
            key(bead,at+23,(p[0],p[1],p[2]-.0037*r/.001),scale=(.76,.11,1.57))
    # A latch behind the sitter, seen only in the reflection. The first
    # cold shaft falls through the seam between lengths of blackout.
    for d in (-1,1):
        wing=pivot("Curtain at door",(.371+d*.31,-2.113,1.931))
        rows=[]
        for j in range(17):
            v=j/16.
            rows.append([((k/53.-.5)*.639,.037*cos(k*.751+v*.661),-1.741*v) for k in range(54)])
        skin("Blanket",rows,japan,wing)
        for f in range(1,n+2,3):
            key(wing,f,(.371+d*(.31+.053*abs(damp(f,107,41,24))),-2.113,1.931),
                 (1.1*sin(.071*f)+7.1*damp(f,109,29,27),-d*9.4*damp(f,109,57,23),.0))
    return brass


def runner(n,brass):
    cotton=layered("Checks",(.063,.027,.017),(.339,.166,.099),17,.032,.739,.0,.211)
    dark=layered("Woven selvage",(.081,.044,.026),(.149,.076,.051),11,.013,.841)
    rod("Slide",(-.934,-.316,1.847),(.114,-.316,1.847),.009,brass)
    for x in (-.914,.094):
        box("Foot",(.047,.071,.047),(x,-.38,1.847),brass,edge=.004)
        rod("Stand",(x,-.391,1.847),(x,-.317,1.847),.0071,brass)
        L.ball("Knob",.014,(x,-.316,1.847),brass,2)
    def point(f,u,v):
        stop=hem(f)
        dx=stop+.839
        sag=sin(u*pi)*sin(v*pi)
        x=-.839+u*dx-.087*sag*damp(f,152,23,16)
        y=-.333+(.029-(dx-.31)*.014)*sin(20.*pi*u-.094*v)
        z=1.817-.611*v+.0047*cos(20.*pi*u+.207*v)
        y+=.021*sin(v*pi*.9)*sin(u*7.)*damp(f,151,21.,17.)
        z+=.031*sag*damp(f,154,29.,16.)
        return x,y,z
    def shift(obj,grid):
        obj.shape_key_add(name="Rest")
        for f in range(151,n+1):
            shape=obj.shape_key_add(name="Draw",from_mix=False)
            for p,q in zip(shape.data,[v for row in grid(f) for v in row]):
                p.co=q
            for j,k in ((f-1,.0),(f,1.),(f+1,.0)):
                if f==n and j>f:
                    break
                shape.value=k
                shape.keyframe_insert("value",frame=j)
    def surface(f):
        return [[point(f,i/119.,j/23.) for i in range(120)] for j in range(24)]
    curtain=skin("Shaving curtain",surface(1),cotton)
    shift(curtain,surface)
    def stripe(f):
        return [[V(point(f,i/119.,v))+V((.0,.003,.0)) for i in range(120)] for v in (.903,.926)]
    edge=skin("Stripe",stripe(1),dark)
    shift(edge,stripe)
    for j in range(11):
        ring=pivot("Ring",(.0,-.316,1.847))
        prop(rope("Ring",[(.0,.021*cos(t),.027*sin(t)) for t in (tau*i/22. for i in range(23))],brass,.00251),ring)
        for f in range(151,n+1):
            key(ring,f,(point(f,j/10.,.0)[0],-.316,1.847),
                 (.0,3.1*sin(f*.34+j*.61),5.9*damp(f,153+j*.4,9,7)))
    grip=pivot("Grip",(hem(1),-.252,STOP))
    rodset=[((.0,-.077,-.096),(.0,-.021,-.096)),((.0,-.021,-.096),(.0,.0,-.079)),
           ((.0,.0,-.079),(.0,.0,.079)),((.0,.0,.079),(.0,-.021,.096)),
           ((.0,-.021,.096),(.0,-.077,.096)),((.0,-.077,-.27),(.0,-.077,.326))]
    for a,b in rodset:
        prop(rod("Handle",a,b,.0087,brass),grip)
    prop(rod("Wooden sleeve",(.0,.0,-.069),(.0,.0,.069),.0127,dark),grip)
    for f in range(151,n+1):
        key(grip,f,(hem(f),-.252,STOP))

def silver(a):
    """Duplicate the skinned surface after posing. A second optical path
    shares the same hand, gaze, hair and eyelids with the man at the glass.
    No screen texture, recursive material or translucent picture plane."""
    plane=pivot("Mirror plane",(CENTER,PLANE,1.514))
    family=set(a["root"].children_recursive)|set(a["arm"].children_recursive)|set(a["meshes"])
    for ob in family:
        if ob.type!="MESH":
            continue
        m=ob.modifiers.new("Silver","MIRROR")
        m.mirror_object=plane
        m.use_axis=(False,True,False)
        m.use_mirror_merge=False
        m.use_clip=False


def exposure(a,n,scene):
    # Duplicate the practicals as well as their subject. The key from
    # the left bounces from a sheet at the back of the stall.
    for sign,k in ((1,.73),(-1,1.)):
        def reflect(p):
            x,y,z=p
            return x,PLANE+sign*(y-PLANE),z
        panel(reflect((.381,-.238,1.726)),reflect((-.186,.09,1.47)),17.3*k,.261,(1.,.69,.361))
        panel(reflect((-.861,.371,1.379)),reflect((-.226,.0,1.396)),17.7*k,.348,(.684,.757,.937))
        fill=panel(reflect((-.398,-.29,1.666)),reflect((-.166,.093,1.476)),3.3*k,.311,(1.,.83,.72),False)
        # The shaving bounce sits between the lamp and the glass.
        # Let it fall away with the lamp when the blind covers the
        # aperture. Otherwise its emitting plane bisects three pleats.
        key_power(fill,[(1,3.3*k),(152,3.3*k),(155,1.2*k),(157,.0)])
    panel((.284,.096,1.159),(-.181,-.196,.981),5.6,.417,(1.,.763,.41),False)
    door=panel((.391,-1.901,1.689),(-.17,-.939,1.561),1.,.118,(.74,.836,1.),True,1.571,"Latch light")
    key_power(door,[(1,.47),(108,.471),(113,34.),(124,46.),(134,3.71),(144,1.18),(155,.47)])
    panel((-.581,.213,1.947),(-.29,-.344,1.561),5.8,.717,(.971,.831,.691),False)
    key_power(panel((-.117,-.374,1.261),(-.223,-.217,.934),2.7,.191,(.681,.836,.981),False,.034),
              [(1,2.7),(152,2.7),(157,.0)])
    key_power(panel((-.717,.374,1.747),(-.276,-.317,1.507),.0,.447,(1.,.813,.703),False,.761),
              [(1,.0),(152,.0),(157,2.94),(163,3.17)])
    scene.view_settings.exposure=-.821
    def through(f):
        h=V(a["bp"]["Head"][f-1])
        image=V((h.x-.031,2.*PLANE-h.y+.15,h.z+.111))
        at=V(a["bp"]["RightHand"][f-1])+V((.017,-.057,.119))
        if f<49:
            eye=value([(1,(-.656,.636,1.624)),(18,(-.562,.491,1.579)),
                       (32,(-.517,.359,1.517)),(48,(-.543,.241,1.551))],f)
            aim=focus(image,at,value([(1,.021),(12,.041),(22,.137),(32,.23),(40,.171),(48,.031)],f))
            sharp=focus(image,at,value([(1,.0),(13,.0),(24,.823),(32,.376),(39,.0),(48,.0)],f))
            prime=value([(1,54),(24,59),(36,63),(48,57)],f)
            return eye,aim,prime,.817,sharp
        if f<91:
            eye=value([(49,(.256,-.239,1.286)),(73,(.239,-.273,1.316)),(90,(.219,-.261,1.353))],f)
            aim=value([(49,(-.229,-.173,1.146)),(59,(-.233,-.182,.991)),
              (67,(-.213,-.196,.966)),(77,(-.211,-.167,1.071)),(90,(-.231,-.127,1.139))],f)
            return eye,aim,43,1.417+1.311*damp(f,61,14,19),aim
        eye=value([(91,(-.617,.671,1.446)),(114,(-.631,.536,1.557)),
             (137,(-.596,.484,1.611)),(154,(-.569,.398,1.547)),
             (167,(-.527,.376,1.531))],f)
        at=V((hem(f),-.252,STOP))
        close=value([(91,.0),(141,.0),(151,.314),(157,.749),(166,.0)],f)
        aim=focus(image,at,close)
        aim=focus(aim,(CENTER,PLANE,1.547),value([(91,.0),(152,.0),(167,1.)],f))
        sharp=focus(image,at,value([(91,.0),(144,.0),(153,.617),(161,.994)],f))
        return eye,aim,value([(91,61),(125,57),(143,55),(170,47)],f),-.57,sharp
    operate(scene,n,through,6.241,.379)
