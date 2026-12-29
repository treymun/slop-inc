"""Three visitors on the open corridor and on the isolation ward. Separate
routes, one listener filming with a loose strap and a borrowed camera."""
from modern8_bed import *


def prepare(tid,s):
    s.setdefault("set_opts",{}).update(tube_e=17.,flicker=.014,dead_b=True,win_emit=.41)
    s.update(light_scale=.56,ambient_scale=.177)
    if tid=="sy_cysts":
        slate(s,"vhs","A visitor goes to read the instructions clipped to the cot and swings up when the woman trying to stand has to catch herself on the sheet.",
          [(1,"cable drags over the bars"),(19,"knuckle clips the notes"),(39,"sharp inhale"),
           (51,"cot spring compresses"),(66,"cloth gripped in left hand"),(97,"second quieter breath"),
           (108,"mattress shifts under a bent elbow"),(139,"a hand misses the call button")])
        s["scan8"].update(grab=49,strain=113,wear=.91)
        s["fx"]={}
        s["set_opts"]["win_emit"]=.87
        act(s,11,"pain",[(1,.14),(29,.31),(48,.79),(66,.88),(88,.68),(112,.95),(143,.62)],
            [(1,.57,-.22),(28,.38,-.08),(39,.24,-.73),(62,.13,-.83),(91,.61,-.19),(111,-.12,-.76),(144,.39,-.59)],
            outfit="ward",cut="ponytail01",standing=True,tight_collar=False,blink=[14,34,47,68,103,116,134],
            gripL=[(1,.11),(29,.23),(53,.41),(65,.78),(103,.86),(121,.55),(136,.21),(148,.57)],
            gripR=[(1,.21),(28,.12),(53,.44),(81,.39),(116,.69),(143,.44)])
        pose(s,"Head","x",[(1,-1),(33,-9),(49,7),(70,13),(96,-11),(108,14),(121,7),(148,-4)])
        pose(s,"Head","z",[(1,26),(27,19),(48,8),(63,11),(94,33),(104,23),(136,13),(150,29)])
        pose(s,"Spine","x",[(1,1),(41,-3),(68,4.5),(89,-2.7),(109,5),(127,-1),(148,2)])
        s["reach"]=[dict(bone="LeftForeArm",keys=[
            [1,[.276,.803,.58],1.],[26,[.297,.814,.573],1.],[41,[.286,.819,.568],1.],
            [52,[.279,.871,.553],1.],[59,[.278,.874,.521],1.],[101,[.281,.877,.524],1.],
            [115,[.277,.876,.523],1.],[129,[.281,.869,.537],1.],[143,[.299,.883,.553],1.],[149,[.291,.869,.534],1.]]),
            dict(bone="RightForeArm",pole=[-.691,.826,.38],pole_angle=-45,
              keys=[[1,[-.292,.783,.574],1.],[29,[-.291,.721,.594],1.],
              [43,[-.187,.631,.819],1.],[59,[-.152,.613,.774],1.],[74,[-.162,.624,.766],1.],
              [97,[-.163,.623,.777],1.],[111,[-.15,.637,.792],1.],[137,[-.162,.625,.776],1.],[150,[-.153,.627,.754],1.]])]
        mark(s,[(1,(.858,.254,.499),(.635,.838,.341)),(16,(.839,.26,.561),(.643,.842,.367)),
             (33,(.756,.215,.977),(.106,.877,1.036)),(43,(.696,.184,1.032),(.041,.848,1.022)),
             (55,(.629,.101,.959),(-.018,.738,.836)),(79,(.53,.056,.841),(.04,.744,.721)),
             (92,(.449,.035,.811),(-.041,.638,.87)),(118,(.408,.027,.797),(-.048,.645,.822)),
             (138,(.483,.052,.793),(.027,.669,.779)),(150,(.525,.084,.74),(.092,.712,.697))],
            [(1,33),(19,34),(34,30),(58,26),(85,31),(103,36),(126,34),(150,32)],.0035,.923,112)
    elif tid=="sy_pulm_oedema":
        slate(s,"vhs","The operator disturbs both screens at the ward entrance, then finds a gap below her folded elbows just as the reading lamp wakes up.",
          [(1,"a ring drags on the rail"),(23,"short rush of cloth"),(33,"dry intake"),
           (57,"two rattling rings and a lamp switch"),(65,"air rattles in a held breath"),
           (81,"fabric scrapes under matching hands"),(109,"breath tries again"),(142,"rings slide back")])
        s["scan8"].update(strain=57,grab=88,wear=1.06)
        s["set_opts"].update(tube_e=7.,win_emit=.713)
        act(s,8,"fear",[(1,.39),(17,.64),(38,.42),(63,.47),(76,.89),(94,.69),(113,.92),(144,.83)],
            [(1,.33,-.72),(27,-.49,-.57),(63,-.32,-.67),(76,-.68,.014),(97,-.43,-.66),(118,-.24,.33),(148,-.21,-.11)],
            outfit="ward",cut="braid01",standing=True,tight_collar=False,blink=[8,32,49,62,81,91,108,123,138],
            gripL=[(1,.41),(27,.21),(54,.36),(81,.58),(106,.36),(143,.62)],
            gripR=[(1,.53),(38,.31),(76,.74),(106,.41),(139,.69)])
        pose(s,"Head","x",[(1,-11),(17,-24),(33,-8),(55,-22),(67,-18),(74,-39),(99,-26),(112,-48),(141,-29)])
        pose(s,"Head","z",[(1,-18),(22,-14),(52,-29),(71,-18),(96,-21),(104,-6),(142,-15)])
        pose(s,"Spine","x",[(1,1),(15,-4),(31,1),(54,3),(72,-4.7),(91,2.1),(109,-3.4),(141,4.1)])
        s["reach"]=[dict(bone="RightForeArm",keys=[
          [1,[.049,.916,.769],0.],[46,[.072,.915,.733],.81],[65,[.043,.932,.759],.86],
          [84,[.011,.966,.787],1.],[106,[-.001,1.006,.794],1.],[116,[-.008,1.01,.804],1.],
          [131,[-.003,.982,.794],1.],[146,[.006,.954,.781],1.],[150,[.007,.962,.779],1.]])]
        mark(s,[(1,(-.551,-.919,1.281),(.125,1.188,.936)),(31,(-.488,-.625,1.116),(.136,1.072,.962)),
            (49,(-.347,-.258,.953),(.144,1.035,.914)),(71,(-.281,-.051,.715),(.121,1.13,.953)),
            (87,(-.197,.109,.692),(.154,1.133,.863)),(105,(-.133,.182,.668),(.132,1.162,.877)),
            (133,(-.056,.203,.676),(.148,1.118,.941)),(150,(-.071,.167,.722),(.179,1.125,.924))],
             [(1,41),(31,36),(65,31),(82,38),(104,42),(123,39),(148,42)],.0031,1.04,404)
    else:
        slate(s,"vhs","A visitor films from outside the isolation lock, seeking eye contact past warning tape and a partition that keeps bowing as the extract fan cycles.",
          [(1,"muffled slow ventilation and a distant wheel"),(24,"seal bows in under pressure"),(51,"soft plastic rattle"),
           (78,"a single tap outside the partition"),(93,"an answer through the barrier"),(129,"the vent shuts off"),(157,"film crackles back into place")])
        s["scan8"].update(strain=139,wear=.89,pickup=.72)
        s["set_opts"].update(tube_e=13.,win_emit=.39)
        act(s,3,"weak",[(1,.48),(32,.27),(55,.49),(78,.24),(91,.46),(112,.74),(127,.57),(162,.76),(179,.39)],
            [(1,-.22,-.27),(24,.14,-.64),(53,-.18,-.51),(75,.12,-.67),(81,.59,.02),(91,.23,.28),
             (137,.07,.19),(153,.18,.19),(165,.05,-.06),(179,-.23,-.37)],
            outfit="ward",cut="afro01",standing=True,tight_collar=True,blink=[29,63,79,101,117,141,159,172],
            gripL=[(1,.36),(46,.49),(78,.13),(101,.29),(148,.42),(168,.52)],
            gripR=[(1,.23),(63,.33),(79,.11),(99,.42),(122,.71),(159,.34),(174,.14)])
        pose(s,"Head","z",[(1,-6),(42,13),(68,-6),(79,-1),(88,21),(118,8),(156,7),(178,-11)])
        pose(s,"Head","x",[(1,4),(51,14),(78,7),(89,-13),(128,-3),(153,-5),(179,14)])
        pose(s,"Spine","x",[(1,3),(49,7),(79,8),(103,-5),(141,-4),(173,3)])
        s["reach"]=[dict(bone="RightForeArm",keys=[
           [1,[-.271,.758,.536],1.],[78,[-.269,.755,.534],1.],[96,[-.141,.588,.773],.91],
           [113,[-.15,.506,.937],1.],[133,[-.169,.537,.967],.98],[147,[-.161,.584,.896],.96],
           [167,[-.197,.681,.699],1.],[177,[-.261,.738,.545],1.]]),
           dict(bone="LeftForeArm",keys=[[1,[.277,.756,.539],1.],[38,[.279,.768,.535],1.],
             [79,[.268,.753,.539],1.],[118,[.27,.741,.549],1.],[139,[.266,.744,.551],1.],[177,[.27,.749,.531],1.]])]
        mark(s,[(1,(.649,-1.206,1.314),(.166,.808,.974)),(26,(.493,-1.139,1.274),(.054,.844,.913)),
              (57,(.37,-1.047,1.207),(.01,.916,.922)),(79,(.308,-.952,1.125),(-.007,.877,1.046)),
              (103,(.273,-.94,1.114),(-.036,.825,1.031)),(126,(.178,-.923,1.111),(-.033,.814,1.049)),
              (152,(.149,-.927,1.147),(.001,.891,1.067)),(180,(.087,-1.02,1.152),(-.062,.851,.962))],
             [(1,46),(28,39),(62,54),(84,69),(113,76),(124,81),(159,81),(180,72)],.0028,.55,29)



def direct(tid,s,scene,actors,n):
    if tid=="sy_cysts":
        bed_frame(s["set_opts"],(.156,.124,.083),offset=.122,
                  deflection=[(1,.14),(29,.05),(48,.19),(54,.93),(66,.74),(104,.57),(111,.97),(129,.44),(147,.72)])
        # At the top of the pan the clock must clear the reading light.
        for name in ("dm_rlight","dm_rlight_face"):
            scene.objects[name].hide_render=True
        scene.objects["clock"].location=(-.32,2.194,1.876)
        shade=M("8 Reading shade",(.343,.353,.306),rough=.454)
        box("8 Folded housing",(.361,.14,.071),(-.75,1.88,1.802),shade,.009)
        box("8 Thumb switch",(.018,.027,.022),(-.57,1.842,1.804),rubber(),.005)
        for j in range(9):
            box("8 Perforation",(.009,.003,.016),(-.674+.0095*j,1.81,1.816),rubber(),.001)
        # Actual hinged side chart. The cot has its guard up on the far side
        # only. Chart rides on a nickel spring attached to the lower rail.
        rod("8 Chart hook",(.639,.84,.192),(.639,.837,.502),.011,steel())
        ring("8 Chart ring",(.639,.806,.485),.036,.0033,steel(),(1.,0.,0.))
        chart((.64,.77,.489),0,"B   06",[(1,1),(17,1.8),(21,8),(26,-5),(32,4),(44,-2),(52,4),(57,-3),(72,1),(116,-2),(150,.4)])
        alert=M("8 Red plastic",(.316,.039,.018),rough=.22)
        cable=M("8 Receiver",(.227,.251,.178),rough=.511)
        sphere("8 Call switch",(.384,.988,.566),.033,alert,(.83,1.,.96))
        wire("8 Trailing call cord",[(.378,.997,.553),(.329,1.061,.546),(.224,1.359,.533),(.119,1.698,.556),
              (.034,1.883,.409),(-.148,2.131,.515),(-.19,2.163,1.394)],.0057,cable)
        for j in range(5):
            box("8 Chart tab",(.028,.038,.024),(.445+j*.06,1.046,.561),[alert,cable][j%2],.004)
        bed_light((-.75,1.88,1.8),[(1,14.),(86,17.),(133,14.)])
        bounce((1.401,-.401,1.12),(.09,.696,.851),(.983,.826,.671),[(1,24.),(35,32.),(76,37.),(117,21.),(141,17.)],.66,True)
        bounce((-.79,.244,.85),(-.02,.73,1.022),(.427,.621,.97),9.,.61)
        focus(scene,[(1,.553),(19,.551),(28,.794),(34,.982),(56,.873),(69,.787),(94,.738),(117,.74),(148,.717)],5.84)
        exposure(scene,[(1,-.48),(24,-.37),(48,-.68),(76,-.51),(107,-.399),(148,-.23)])
    elif tid=="sy_pulm_oedema":
        bed_frame(s["set_opts"],(.083,.111,.129),offset=.039,
            deflection=[(1,.53),(14,.81),(31,.22),(46,.39),(70,.85),(96,.22),(111,.97),(143,.52)])
        privacy((-.355,.388,2.242),.858,n,(.347,.311,.246),[
            (1,-.122,.09),(22,-.261,1.4),(39,-.343,-.82),(57,-.456,.33),(82,-.495,-.19),
            (121,-.452,.64),(146,-.332,-.6),(150,-.312,-.24)],2)
        privacy((.716,.414,2.242),1.05,n,(.329,.296,.24),[
            (1,-.204,-1.14),(24,-.097,1.26),(34,-.124,-.81),(59,.094,.34),(73,.056,.45),
            (108,.122,-.52),(131,.151,.27),(147,.014,-.76)],5,False)
        bed_light((-.75,1.88,1.8),[(1,2.5),(53,2.),(59,32.),(78,24.),(142,28.)],
           (1.,.597,.319),(.108,1.131,.917),(-.453,1.533,1.628))
        bounce((.154,.596,.641),(.141,1.13,1.024),(.791,.568,.393),
            [(1,.003),(39,.003),(51,3.),(63,10.),(101,8.),(122,12.)],.35)
        bounce((1.139,.675,1.231),(.144,1.18,.924),(.318,.594,.98),21.,.64,True)
        bounce((.69,-.71,1.751),(.213,.392,1.15),(.438,.568,.746),15.,.76)
        focus(scene,[(1,1.41),(18,1.64),(37,1.744),(59,1.319),(83,1.061),(94,1.022),(108,.947),(147,.941)],4.76)
        exposure(scene,[(1,-.08),(17,.1),(44,.32),(71,-.45),(92,-.31),(115,-.23),(148,-.31)])
    else:
        bed_frame(s["set_opts"],(.048,.063,.132),offset=.074)
        airlock(n)
        bed_light((-.75,1.88,1.8),[(1,6.),(73,9.),(129,7.),(133,.17),(165,.38)],(.156,1.,.708))
        for name,power in [("iso_key",7.),("dm_iso_spill",11.),("win_light",18.)]:
            ob=scene.objects.get(name)
            if ob:ob.data.energy=power
        bounce((.63,-.143,1.248),(.014,.84,1.021),(.893,.832,.641),[(1,15.),(75,9.),(95,18.),(118,16.),(143,16.),(176,11.)],.686)
        bounce((-.179,-1.133,1.862),(.499,-.469,1.246),(.774,.858,.774),18.,.513)
        bounce((-.87,.843,1.322),(-.015,.843,1.081),(.335,.919,.681),[(1,17.),(116,21.),(141,10.)],.41,True)
        exposure(scene,[(1,-.271),(31,-.22),(53,.14),(92,-.27),(143,-.069),(174,.17)])
        focus(scene,[(1,.818),(9,.821),(26,1.841),(41,2.073),(81,1.852),(119,1.642),(134,1.765),(164,1.823),(178,.958)],7.54)


def airlock(n):
    hide("iso_front","dm_iso_zip","dm_iso_sign")
    barrier=empty("8 Seal",(0,-.446,0))
    clear=M("8 Pressure film",(.157,.203,.191),alpha=.064,rough=.339,spec=.38)
    tape=M("8 Quarantine tape",(.513,.377,.035),rough=.381,emit=(.531,.366,.043),emit_strength=.316)
    gloss=M("8 Lamination",(.231,.38,.36),alpha=.227,rough=.15)
    ink=M("8 Transfer",(.042,.053,.044),rough=.586)
    def flex(u,v):
        x=(u-.5)*2.096
        y=.022*sin(18*u)+.013*cos(49*u+2*v)+.0018*sin(221*u+14*v)
        return (x,y,2.384*v)
    plastic=profile("Partition",clear,flex,121,45,barrier)
    plastic.shape_key_add(name="Slack")
    bow=plastic.shape_key_add(name="Extract")
    for pt in bow.data:
        x,y,z=pt.co
        pt.co.y+=.109*sin(z*pi/2.384)*cos(x*pi/2.14)
    key(bow,"value",[(1,.23),(24,.93),(49,.41),(57,.96),(83,.69),(125,.91),(131,.064),(144,.24),(154,.06),(169,.2),(179,.1)])
    # Bowed edge markings move with the film. Tiny scratches, maintenance
    # tape and two torn scraps are on the outer face of the opaque border.
    for x in (-.709,.704):
        box("8 Heat seal",(.019,.003,2.363),(x,-.016,1.186),gloss,parent=barrier)
    for z in (.661,1.567):
        box("8 Stripe",(2.086,.002,.034),(0,-.018,z),tape,.001,parent=barrier)
        for j in range(27):
            box("8 Diagonal",(.033,.001,.038),(-1.+j*.077,-.021,z),ink,0,(0,.63,0),barrier)
    for x,y,d in [(-.704,1.28,.131),(.702,.936,.177),(.557,1.319,.125)]:
        box("8 Repair",(d,.003,.046),(x,-.023,y),gloss,.001,(0,.51,0),barrier)
    box("8 Yellow tab",(.282,.006,.159),(.563,-.027,1.229),tape,.003,parent=barrier)
    print_on("8 Lock ID","ISOLATION",(.562,-.031,1.255),.044,ink,parent=barrier)
    print_on("8 Lock ID","KEEP  OUT      B-19",(.562,-.031,1.192),.023,ink,parent=barrier)
    rng=Random(202)
    for j in range(31):
        x=rng.uniform(-.45,.64)
        z=rng.uniform(.81,1.474)
        if .063<x<.293:continue
        height=rng.uniform(.003,.082)
        wire("8 Scuff",[(x,-.031,z),(x+.003,-.031,z-height*.42),(x+.007,-.031,z-height)],
              rng.uniform(.00021,.00093),gloss,barrier)
    key(barrier,"rotation_euler",[(f,(radians(r),0.,0.)) for f,r in
        [(1,-.92),(22,-2.53),(46,-1.61),(61,-2.4),(112,-1.97),(131,.31),(144,-.71),(156,.03),(180,-.25)]])


def postcast(tid,s,scene,actors,n):
    a=actors["patient"]
    collar_fit(a)
    if tid=="sy_cysts":
        print_gown(a,"ice","cross")
        # A thin rolled cotton under-collar stays in contact on the last,
        # deep turn. The outer collar intentionally sits off the neckline.
        understitch(a)
        skin_detail(a,"Forearm",[(.289,-.011,1.052,.038,.017),(.316,.011,1.006,.027,.012),
                   (-.317,-.033,1.022,.031,.014),(-.288,.026,1.041,.041,.021)],
                   (.248,.044,.027,1.),.86,[(1,.1),(26,.62),(52,.1),(76,.85),(108,.16),(133,.72),(149,.47)])
        skin_detail(a,"Portrait",[(.069,-.079,1.55,.03,.018),(.057,-.068,1.53,.018,.009),
                                   (.044,-.064,1.478,.024,.016)],(.236,.034,.023,1.),.843)
        turn_under(a)
        temple(a,scene)
    elif tid=="sy_pulm_oedema":
        print_gown(a,"marsh","dots")
        turn_under(a)
        understitch(a)
        for part in scene.objects:
            if part.parent!=a["arm"]:continue
            if part.name.startswith(("Pocket","Welt","Topstitch","V ","Bias piping","Placket","Pearl stud")):
                part.hide_render=True
            if part.name.startswith(("Sleeve","Binding")):
                for j in range(0,len(part.data.vertices),36):
                    ring=[part.data.vertices[i] for i in range(j,j+36)]
                    centre=sum((v.co.copy() for v in ring),V((0,0,0)))/36.
                    high=min(1.,max(0.,(centre.z*a["scale"]-1.295)/.04))
                    factor=1.-.18*min(1.,max(0.,(1.332-centre.z*a["scale"])/.067))-.117*high
                    for v in ring:v.co=centre+(v.co-centre)*factor
                part.data.update()
            if part.name.startswith(("Patient band","Ward B")):
                for j in range(0,len(part.data.vertices),32):
                    ring=part.data.vertices[j:j+32]
                    centre=sum((v.co.copy() for v in ring),V((0,0,0)))/32.
                    for v in ring:v.co=centre+(v.co-centre)*.918
                part.data.update()
    else:
        print_gown(a,"pearl","dots")
        skin_detail(a,"Portrait",[(.057,-.063,1.51,.029,.003),(-.051,-.071,1.529,.031,.002)],
                    (.161,.054,.034,1.),.618)


def understitch(a):
    mat=W.cloth("8 Understitch",(.109,.142,.144),thread=.0037)
    def roll(i,row,t):
        h,w,d,b=row
        return (w*sin(t),.009-d*cos(t),h-.019*max(0.,cos(t))),b
    W.loft(a,"8 Inner collar",mat,["Spine","neck"],[(1.432,.092,.086,.12),(1.457,.082,.081,.31),
        (1.469,.078,.078,.47),(1.474,.068,.064,.62),(1.467,.055,.049,.68),(1.448,.051,.046,.41)],roll,48,1,False)


def turn_under(a):
    """Continue the exposed edge under the band even when the head tips back."""
    from collections import Counter
    skin=portrait(a)
    seam=Counter(tuple(sorted(edge)) for f in skin.data.polygons for edge in f.edge_keys)
    boundary=set(j for edge,k in seam.items() if k==1 for j in edge)
    for shape in skin.data.shape_keys.key_blocks:
        for j in boundary:
            p=shape.data[j].co
            z=p.z*a["scale"]
            if z>1.51 or z<1.432:continue
            t=min(1.,(z-1.432)/.032)
            p.x*=1.-.21*t
            p.y*=1.-.18*t
            p.z=(z-.036*t)/a["scale"]
    skin.data.update()


def temple(a,scene):
    """Comb a few light and dark hairs from the hairline back toward the tie."""
    import random
    import numpy as np
    from mathutils.bvhtree import BVHTree
    hair=scene.objects["Hair"]
    fringe=scene.objects["Loose strands"]
    fringe.data.materials[0]=W.solid("8 Flax",(.293,.179,.101),.68)
    # Sweep fine ribbons across the surface without lifting off the scalp.
    points=[p.co*a["scale"] for p in hair.data.vertices]
    tree=BVHTree.FromPolygons(points,[tuple(poly.vertices)for poly in hair.data.polygons])
    rng=random.Random(1994)
    centre=V((0.,-.012,1.634))
    for hue,count in [((.144,.081,.044),164),((.27,.16,.083),95),((.364,.25,.152),74)]:
        vs=[];fs=[]
        for strand in range(count):
            angle=rng.uniform(-1.89,1.89)
            theta=.85+.835*abs(sin(angle))**2
            root=V((.081*sin(angle),-.064-.037*cos(angle),1.63+.069*cos(angle)))-centre
            tip=V((.025*sin(angle),.077,1.665+.007*cos(angle)))-centre
            middle=V((.112*sin(angle),.0,1.658+.115*cos(angle)))-centre
            side=V((cos(angle),0.,-sin(angle)))
            fine=rng.uniform(.00011,.00036)
            prev=None
            for i in range(18):
                u=(i+rng.random()*.33)/18.
                ray=(root*(1.-u)**2+2.*middle*u*(1.-u)+tip*u*u).normalized()
                hit=tree.ray_cast(centre+.131*ray,-ray,.084)[0]
                if not hit or hit.z<1.611:
                    prev=None
                    continue
                j=len(vs)
                pos=hit+ray*(.0004+.00037*sin(u*5.+theta))
                offset=side*fine*(.17+.83*sin(u*pi)**.5)
                if prev is not None and (pos-prev).length<.021:fs.append((j-2,j-1,j+1,j))
                vs.extend([pos-offset,pos+offset])
                prev=pos
        W.C.form(a,"Head","8 Comb",np.array(vs),fs,np.zeros((4*len(fs),2)),W.solid("8 Root",hue,.625))

