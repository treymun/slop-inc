"""A missing glove. A man alone on the bank with two uniforms' worth of hands."""
from period8_tools import *
from period8_traverse import S
from period8_weather import smoke
import period8_tunic as kit
import random


def prepare(s):
    s["set_opts"].update(seed=156,dress=False,shells=0,fill=45.,sun=.776,
          mist=dict(h=1.43,d=.071,c=(.693,.589,.511)))
    s.update(light_scale=.73,ambient_scale=.18,collar_bone="Spine")
    actor(s,12,"weak",[(1,.233),(12,.317),(28,.117),(38,.373),(51,.721),
           (61,.493),(73,.247),(88,.441),(93,.749),(107,.477),(122,.174),
           (135,.589),(149,.807),(164,.421),(176,.271)],
           [(1,-.493,-.727),(9,.113,-.642),(18,.371,.141),(34,.681,.027),
            (47,.419,-.14),(62,.453,.141),(68,.513,.074),(81,.581,-.154),
            (106,.803,-.259),(119,.623,-.211),(139,.597,-.67),
            (154,-.147,.214),(166,.331,-.527),(178,.446,-.449)],
           [8,32,45,58,67,86,108,132,148,155,172],hat=False,cut="short04",tight_collar=False,
           gripL=[(1,.251),(31,.167),(47,.361),(69,.721),(78,.693),(87,.44),
             (103,.283),(116,.097),(124,.067),(134,.274),(144,.421),
             (151,.151),(158,.117),(163,.372),(169,.249),(178,.427)],
           gripR=[(1,.331),(33,.193),(54,.511),(73,.147),(111,.177),(135,.249),(177,.281)],
           lids=[(1,.863),(24,.591),(35,.214),(51,.817),(72,.149),(88,.21),(99,.133),
             (121,.61),(141,.716),(156,.427),(175,.819)])
    bend(s,pose("Head","y",(1,19),(14,24),(29,15),(47,19),(62,24),(71,9),
            (94,8),(106,16),(126,13),(136,21),(157,22),(174,16)),
         pose("Head","x",(1,-6),(16,-18),(31,-23),(48,-16),(67,-29),(81,-19),
             (93,-27),(114,-32),(136,-12),(148,-11),(159,-26),(174,-13)),
         pose("neck","x",(1,-13),(21,-17),(53,-21),(79,-18),(119,-23),(134,-18),(158,-22),(172,-16)),
         pose("Spine02","y",(1,-5),(43,-9),(71,-13),(91,-19),(123,-12),(143,-9),(165,-13),(179,-6)))
    s["reach"]=[
        dict(bone="LeftForeArm",keys=[[1,[.926,.033,.103],1.],
         [22,[.93,.034,.101],1.],[39,[.939,.028,.101],1.],
         [52,[.949,.02,.103],1.],[69,[.943,.013,.094],1.],
         [76,[.949,.006,.105],1.],[86,[.958,-.025,.213],1.],
         [97,[.99,-.117,.282],1.],[103,[1.012,-.174,.307],1.],
         [114,[1.035,-.208,.26],1.],[122,[1.074,-.223,.214],1.],
         [127,[1.077,-.23,.183],1.],[132,[1.071,-.226,.121],1.],
         [136,[1.067,-.219,.117],1.],[139,[1.058,-.219,.118],1.],
         [144,[1.039,-.219,.123],1.],
         [152,[1.057,-.221,.133],1.],[158,[1.078,-.228,.105],1.],
         [160,[1.073,-.222,.102],1.],[163,[1.063,-.213,.114],1.],
         [166,[1.052,-.207,.111],1.],[169,[1.041,-.204,.114],1.],
         [173,[1.036,-.205,.121],1.],[177,[1.033,-.206,.13],1.],[180,[1.033,-.206,.131],1.]]),
        dict(bone="RightForeArm",keys=[
          [1,[.585,-.493,.093],1.],[34,[.594,-.489,.092],1.],
          [49,[.616,-.479,.09],1.],[66,[.605,-.482,.077],1.],
          [104,[.611,-.484,.088],1.],[137,[.617,-.479,.091],1.],
          [164,[.614,-.481,.084],1.]])]
    directions(s,"The tide is turning in a shell hole. A man on the bank tries to drag a glove towards him. A watch on the cuff moves by two links.",
         [(1,"wind over a marsh, ticking in close"),(17,"brittle stems brush the lens"),
          (32,"a dragging sound in mud"),(49,"a hard breath"),(77,"cloth pulls free, grit"),
          (91,"effort"),(113,"watch louder, no breath for a moment"),
          (132,"wet cuff, leather and a scrape"),(137,"metal clink"),(148,"breath breaks"),
          (158,"second scrape"),(164,"brass ticks against its chain"),(177,"one last tick")],
          dye="rose",wear=.781,edge_flare=.613)


def hands(a):
    palm(a,"Left",[(1,1.,(.46,-.89,-.259),(-.87,-.47,.051)),
         (32,1.,(.493,-.86,-.251),(-.89,-.37,.145)),
         (54,1.,(.61,-.76,-.219),(-.74,-.66,.081)),
         (73,1.,(.579,-.747,-.179),(-.71,-.69,.231)),
         (88,1.,(.624,-.752,.113),(-.711,-.493,.638)),
         (105,1.,(.683,-.643,.312),(-.71,-.414,.649)),
         (118,1.,(.816,-.541,.05),(-.514,-.78,.362)),
         (126,1.,(.869,-.432,-.113),(-.436,-.837,.194)),
         (132,1.,(.885,-.476,-.171),(-.493,-.837,.164)),
         (138,1.,(.884,-.468,-.117),(-.493,-.873,.197)),
         (152,1.,(.856,-.49,-.179),(-.482,-.81,.267)),
         (162,1.,(.887,-.466,-.079),(-.473,-.86,.211)),
         (180,1.,(.837,-.506,-.196),(-.517,-.813,.24))])
    palm(a,"Right",[(1,1.,(.792,.592,-.166),(-.614,.776,.134)),
         (39,1.,(.817,.497,-.091),(-.517,.891,.216)),
         (67,1.,(.743,.681,-.064),(-.611,.77,.094)),
         (115,1.,(.751,.637,-.19),(-.557,.791,.167)),
         (180,1.,(.771,.654,-.126),(-.536,.789,.17))])


def direct(s,scene,actors,n):
    a=actors["patient"]
    kit.dress(a,False,True,brace=True,watch=False,collar=.717)
    hands(a)
    marsh(n)
    watch(glove(),n)
    turning(s,scene,a,n)


ROLL={"sy_paralysis":(prepare,direct)}

def glove():
    leather=layered("Kid leather",(.041,.013,.004),(.321,.163,.063),13,.008,.633,.0,.047)
    faded=layered("Faded cuff",(.121,.066,.027),(.382,.263,.139),7,.004,.671,.0,.117)
    cord=layered("Stitches",(.186,.108,.047),(.47,.373,.237),6,.001,.634)
    dark=L.mat("Fold",(.027,.012,.003),rough=.849)
    steel=layered("Brass",(.081,.057,.031),(.451,.327,.121),17,.008,.351,.713)
    # Inset leather palm in the centre of a slightly crushed gauntlet.
    root=pivot("Glove",(1.167,-.263,.001))
    for label,xs,material in [
        ("Gauntlet",[(.003,.065,.012),(.009,.063,.0137),(.047,.059,.014),(.071,.053,.012),(.078,.05,.007)],faded),
        ("Glove",[(.061,.049,.005),(.076,.05,.015),(.084,.051,.016),(.089,.045,.014),
                  (.094,.049,.014),(.106,.049,.017),(.157,.047,.017),(.173,.045,.011),(.181,.033,.008),(.182,.0,.002)],leather)]:
        def point(x,w,h,phi):
            return V((x+.002*sin(7*phi),w*cos(phi)+.0027*sin(x*147),
               .014+h*sin(phi)+.0017*sin(phi*3)+.00221*cos(phi*2+x*194)+.0011*sin(8*phi+x*211)))
        grid=[[point(x,w,h,j*tau/42) for j in range(42)] for x,w,h in xs]
        skin(label,grid,material,root,True)
        if label=="Gauntlet":
            for x,w,h in ((.002,.065,.012),(.009,.064,.014),(.069,.054,.013)):
                prop(rope("Welt",[point(x,w,h,tau*j/42) for j in range(43)],cord,.00094),root)
            prop(L.ball("Inside",.063,(.01,.001,.014),dark,3,(.043,1.,.173)),root)
        else:
            for y0 in (-.026,.0,.021):
                prop(rope("Gather",[(.098+.008*i,y0*(.341+.083*i),.03+.002*cos(i*1.712))
                    for i in range(9)],leather,.0022),root)
    for k,(x,y,d,thick,length,lean) in enumerate([(.118,-.028,-.061,.014,.078,-.011),
              (.163,-.03,-.019,.012,.088,-.004),(.163,-.01,-.011,.011,.097,-.007),
              (.163,.013,.011,.011,.088,-.007),(.162,.031,.025,.01,.063,-.004)]):
        grid=[]
        for j in range(12):
            t=j/11.
            mid=V((x+length*t,y+d*(.714*t+.286*t*t),.013+lean*t+.002*sin(t*2.5*pi+k)))
            spread=V((-d,length,.0)).normalized()
            radius=thick*value([(0.,.69),(.19,1.),(.61,.84),(.78,.941),(.901,.769),(1.,.037)],t)
            grid.append([mid+radius*(cos(tau*i/19)*spread+V((.0,.0,.845*sin(tau*i/19)))) for i in range(19)])
        skin("Bent finger",grid,leather,root,True)
        prop(rope("Finger seam",[row[2] for row in grid],faded,.00073),root)
    box("Button strap",(.041,.031,.003),(.058,.041,.026),leather,root,rot=(3,2,18),edge=.001)
    prop(L.cyl("Cuff stud",.008,.005,(.055,.039,.029),steel,24),root)
    return root


def watch(root,n):
    brass=layered("Worn brass",(.163,.077,.013),(.593,.391,.127),13,.016,.241,.826)
    metal=layered("Nickel",(.171,.164,.161),(.679,.697,.713),23,.006,.237,.811)
    ivory=L.mat("Dial",(.791,.72,.513),rough=.411,emit=(.753,.663,.398),emit_strength=.213)
    black=L.mat("Enamelled hands",(.004,.003,.002),rough=.331,metal=.157)
    clock=prop(pivot("A stopped watch",(.126,.017,.037)),root)
    rings("Case",[(.0,.0,-.008),(.024,.024,-.007),(.029,.029,-.004),
         (.03,.03,.002),(.028,.028,.006),(.024,.024,.006),(.024,.024,.003)],brass,clock)
    prop(L.cyl("Face",.024,.002,(.0,.0,.0039),ivory,48),clock)
    for i in range(60):
        phi=i*tau/60.
        q=V((-.0209*sin(phi),.0209*cos(phi),.0051))
        box("Scale",(.0011,.0034,.00037) if not i%5 else (.00047,.0014,.00038),q,black,clock,
            rot=(0,0,6*i),edge=.0)
    for deg,length in ((47.,.014),(-57.,.019),(96.,.017)):
        phi=radians(deg)
        tip=V((-length*sin(phi),length*cos(phi),.0))
        prop(rod("Hand",(-.31*tip.x,-.31*tip.y,.0057),(tip.x,tip.y,.0057),
                 .0008 if deg!=96. else .00032,black,.00043),clock)
    prop(L.cyl("Axle",.0014,.001,(.0,.0,.006),metal,16),clock)
    prop(rod("Stem",(.0,.027,.0),(.0,.034,.0),.0021,metal),clock)
    prop(rod("Crown",(.0,.032,.0),(.0,.035,.0),.0046,brass),clock)
    prop(rope("Bow",[(.007*cos(tau*i/20),.041+.007*sin(tau*i/20),.0) for i in range(21)],brass,.0013),clock)
    # The watch and chain have just enough slack to overshoot the cuff.
    def gesture(f):
        drag=value([(1,.0),(133,.0),(137,-.006),(144,-.039),(148,-.037),(155,-.037),
            (159,-.038),(166,-.063),(174,-.069),(180,-.073)],f)
        jolt=damp(f,133,9.,8.)+.691*damp(f,159,8.,9.)
        return drag,jolt
    for f in range(1,n+1):
        drag,jolt=gesture(f)
        key(root,f,(1.167+drag,-.263-.117*drag,.001-.0014*abs(jolt)),(.0,.0,-1.1-67.*drag))
        key(clock,f,(.126+.0042*jolt,.017-.0016*jolt,.036+.0027*abs(jolt)),
            (-7.3+11.*jolt,8.6+9.2*jolt,-25.6+57.9*drag+7.9*jolt))
    # Follow the crown with actual oblong links all the way down to the wet sand.
    deps=bpy.context.scene
    old=deps.frame_current
    links=[prop(pivot("Link",(.0,.0,.0)),root) for _ in range(18)]
    for i,holder in enumerate(links):
        prop(rope("Albert",[(.00471*cos(tau*j/14),.0027*sin(tau*j/14),.0)
               for j in range(15)],brass if i%3 else metal,.00084),holder)
    for f in range(1,n+1,2):
        deps.frame_set(f)
        drag,jolt=gesture(f)
        start=clock.matrix_local@V((.0,.047,.0))
        end=V((.061,.042,.032))
        def pos(i):
            t=i/17.
            q=start.lerp(end,t)
            q+=V((-.004*t,.029*sin(t*pi),-.023*sin(t*pi)))
            q+=V((.0038,.0014,.005))*jolt*sin(i*.714)*sin(t*pi)
            return q
        for i,holder in enumerate(links):
            p=pos(i)
            axis=(pos(i+.5)-pos(i-.5)).normalized()
            holder.location=p
            holder.rotation_mode='QUATERNION'
            holder.rotation_quaternion=axis.to_track_quat('X','Z')@Quaternion((1,0,0),1.167*(i%2))
            holder.keyframe_insert("rotation_quaternion",frame=f)
            holder.keyframe_insert("location",frame=f)
    deps.frame_set(old)

def marsh(n):
    rng=random.Random(771)
    for o in bpy.context.scene.objects:
        if o.name.split('.')[0] in ("ground","rim","crater_water","stump"):
            o.hide_render=True
    sand=layered("Bank silt",(.031,.024,.017),(.193,.134,.081),26,.044,.561)
    mud=layered("Salt clay",(.016,.009,.005),(.081,.041,.021),9,.024,.327)
    salt=layered("Sand nodules",(.211,.143,.093),(.36,.259,.126),6,.03,.781)
    water=layered("Fresh water",(.031,.022,.02),(.139,.128,.109),6,.021,.145,.679)
    straw=layered("Old rush",(.081,.052,.013),(.417,.26,.071),15,.011,.812)
    stalk=layered("Reed",(.027,.016,.003),(.121,.097,.026),12,.01,.81)
    seed=layered("Heads",(.068,.021,.005),(.317,.163,.043),9,.01,.71,.0,.22)
    def bank(x,y):
        rim=x+.217+.181*cos(y*1.17)+.21*sin(y*3.07)+.32*cos(x*1.94-y*1.07)
        z=.00137*sin(x*47)*cos(y*41)+.0023*sin(24*x+3*y)
        h=max(.0,min(1.,(y-1.173)*.68,(x+4.19)*.185))
        return z-.24*max(.0,min(1.,.32-rim))+h*(.061+.187*cos(x*1.11-y*2.51)+.07*sin(y*6.37+x*3.01))
    skin("Marsh bank",[[(x,y,bank(x,y)) for x in (-7.047+i*.078 for i in range(151))]
             for y in (-2.943+j*.078 for j in range(153))],sand)
    # A shallow tongue of silt runs under his jacket and breaks away
    # at either elbow. Dry crests, darker runnels near the waterline.
    loam=layered("Alluvial seam",(.019,.013,.009),(.136,.092,.059),31,.026,.711)
    def tongue(x,y):
        d=(x-.538+.217*y)*2.253
        across=(y-.354)*1.373
        t=max(.0,1.-across*across-d*d)
        r=t*t*(3.-2.*t)
        g=.004*sin(45*y-6*x)+.007*cos(23*y+3*x)+.0025*sin(41*x-117*y)*sin(69*x+93*y)
        toe=.011*sin(18*x+11*y)+.017*sin(9*x-5*y)+.008*cos(34*x-23*y)
        return bank(x,y)-.006+(.094+toe+g)*r+g*t
    skin("Foreshore",[[(x,y,tongue(x,y)) for x in (-.151+i*.009 for i in range(142))]
             for y in (-.452+j*.009 for j in range(173))],loam)
    for i in range(71):
        x=rng.uniform(.217,.849)
        y=rng.uniform(-.36,.229)
        z=max(bank(x,y),tongue(x,y))
        chip=L.ball("Shale",rng.uniform(.003,.013),(x,y,z),salt if not i%3 else mud,1,
                    (1.28,.497,.481))
        chip.rotation_euler.z=rng.uniform(-3.,3.)
    for x,y,yaw in ((.628,-.258,1.),(.741,-.227,-.183),(.543,-.291,2.51),(.78,.122,1.78)):
        stem=[]
        for k in range(16):
            x+=.006*cos(yaw+.02*k)
            y+=.006*sin(yaw+.02*k)
            stem.append((x,y,max(bank(x,y),tongue(x,y))+.002+.002*sin(.37*k)))
        rope("Broken straw",stem,straw,.0016)
    rng=random.Random(771)
    for site in range(2):
        x0,y0,w,d=((-4.117,1.26,4.2,3.6),(1.091,.84,.861,.571))[site]
        def pond(i,j):
            x=x0+w*(i/53.-1.)
            y=y0+d*(j/51.-1.)
            z=(-.073 if not site else -.001)+.0017*sin(14*x-8*y)*sin(11*y)
            return (x,y,z)
        skin("Flood",[[pond(i,j) for i in range(105)] for j in range(101)],water)
    for k in range(491):
        x=rng.uniform(-.36,2.01)
        y=rng.uniform(-.971,1.334)
        r=rng.uniform(.004,.038)
        if .1<x<1.43 and -.553<y<1.19:
            if .31<x<1.475 and -.497<y<.174:
                if (x>.83 and y<-.156) or x<.77:
                    continue
            r*=.327
        o=L.ball("Silt",r,(x,y,bank(x,y)),mud if k%4 else salt,1,
                 (rng.uniform(.71,2.37),rng.uniform(.43,1.741),rng.uniform(.27,.817)))
        for v in o.data.vertices:
            v.co*=rng.uniform(.69,1.37)
    for i in range(30):
        x,y=((-1.46,.441),(-.364,-.554),(-.168,.273),(-1.723,1.921),
            (.08,1.611),(.673,1.749),(2.,1.161),(1.971,-.374),
            (1.811,-1.274),(-2.319,-1.147))[i] if i<10 else (rng.uniform(-2.313,1.611),rng.uniform(1.78,5.731))
        h=bank(x,y)
        root=pivot("Reeds",(x,y,h-.063))
        scale=(.446 if i in (6,7,8) else 1.)*rng.uniform(.69,1.219)
        verts=[]
        faces=[]
        for j in range(88):
            start=V((rng.gauss(.0,.119),rng.gauss(.0,.153),.0))
            height=rng.uniform(.147,.923)*scale
            v=V((rng.uniform(-.389,.407),rng.uniform(-.419,.413),1.))
            d=V((-v.y,v.x,.0)).normalized()*rng.uniform(.002,.011)
            prev=len(verts)
            for k in range(6):
                t=k/5.
                pt=start+height*(v*t+V((.193*t*t,.116*t*t,-.191*t*t)))
                a=d*(1.-.941*t)
                verts.extend([pt-a,pt+a])
                if k:
                    z=prev+k*2
                    faces.append((z-2,z-1,z+1,z))
        me=bpy.data.meshes.new("Rushes")
        me.from_pydata(verts,[],faces)
        me.materials.append(stalk if i%3 else straw)
        o=bpy.data.objects.new("Rushes",me)
        bpy.context.scene.collection.objects.link(o)
        prop(o,root)
        if i<15:
            for j in range(4):
                start=V((rng.gauss(.0,.117),rng.gauss(.0,.173),.0))
                axis=V((rng.uniform(-.217,.417),rng.uniform(-.19,.317),1.))
                end=start+axis*rng.uniform(.661,1.039)*scale
                prop(rod("Reed",start,end,.0041,stalk,.0017),root)
                prop(rod("Seed",end-.111*axis,end,.009,seed,.0079),root)
        for f in range(1,n+4,4):
            wind=3.7*cos(.107*f-.96*x+.819*y)+1.91*sin(.219*f-.7*x)+4.17*damp(f,17,24.,41.)
            key(root,f,angles=(.36*wind,.719*wind+3.,.83*wind))
    marker=pivot("Water mark",(-.531,.799,-.261),21.)
    marker.rotation_euler.x=radians(-14.)
    wood=S.M_timber()
    paint=layered("Whitewash",(.312,.244,.113),(.784,.654,.49),13,.017,.818)
    box("Post",(.072,.066,1.316),(.0,.0,.64),wood,marker)
    for k in range(15):
        box("Water level",(.064 if not k%3 else .031,.002,.017),(.0,-.034,.618+.044*k),paint,marker)
    for j in range(8):
        x=rng.uniform(-4.,-.717)
        y=rng.uniform(-.113,4.617)
        smoke("Marsh air",(.692,.647,.541),(x,y,.261),(.917,1.711,.341),.589,
              (1.73,.26,.091),-57+31*j,106,.719*j)
    for at,r in ((32,.067),(147,.05)):
        smoke("Cold air",(.83,.836,.792),(.716,-.234,.157),(.169,.112,r),.99,
              (.293,-.108,.064),at,27,at*.1)
    ground_contact([(.416,.416,.003,.67,1.661,-16),(.416,-.287,.0031,.241,.67,41),(.606,-.19,.0041,.271,.373,31),
                (.62,-.423,.0033,.359,.15,27),(.811,.163,.003,.32,.291,41),
                (1.29,-.256,.0035,.457,.206,8)],.619)


def turning(s,scene,a,n):
    panel((-.716,1.044,1.017),(.713,.0,.046),119.,.717,(1.,.639,.341))
    panel((1.21,-.611,.821),(.714,-.237,.21),33.7,.71,(.714,.861,1.))
    panel((.981,-.716,.483),(.587,-.273,.241),6.1,.841,(1.,.831,.631),False)
    panel((1.421,.841,.436),(1.23,-.246,.0),16.3,.311,(1.,.731,.516))
    panel((1.438,-.411,.729),(1.267,-.267,.082),6.,.491,(.731,.846,1.),False)
    scene.view_settings.exposure=-.673
    def survey(f):
        eye=value([(1,(1.807,-1.023,2.047)),(32,(1.693,-.714,1.313)),
                (62,(1.394,-.701,.413)),(81,(1.331,-.669,.243)),
                (111,(1.491,-.897,.287)),(132,(1.539,-.828,.357)),
                (156,(1.48,-.754,.416)),(180,(1.453,-.714,.437))],f)
        sight=value([(1,(.636,.227,.176)),(24,(.672,.05,.16)),(49,(.674,-.129,.194)),
                (67,(.676,-.21,.197)),(83,(.761,-.17,.223)),
                (99,(.866,-.189,.234)),(118,(1.016,-.231,.191)),
                (132,(1.168,-.219,.109)),(145,(1.215,-.242,.067)),
                (161,(1.225,-.247,.071)),(180,(1.209,-.243,.059))],f)
        focus0=V(a["bp"]["Head"][f-1])+V((.126,-.12,-.031))
        focus1=V(a["bp"]["LeftHand"][f-1])+V((.077,-.051,-.02))
        toe=focus(focus0,focus1,value([(1,.13),(34,.031),(57,.0),(86,.017),
             (104,.823),(118,.899),(131,1.)],f))
        sharp=focus(toe,(1.234,-.257,.043),value([(1,.0),(121,.0),(143,.746),(167,.81),(177,1.)],f))
        prime=value([(1,33.),(49,43.),(71,51.),(112,44.),(127,59.),(168,71.)],f)
        return eye,sight,prime,-1.23+1.7*damp(f,132,17.,24.),sharp
    operate(scene,n,survey,6.873,.317)

