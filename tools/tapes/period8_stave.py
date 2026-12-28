"""Water butt, June. Posted unfit. On the dry side of the bay the
water is dark. A mug goes in, comes up full, falls and skitters off."""
from period8_tools import *
from period8_traverse import trench,slit,board_sign,S
from period8_weather import smoke
import period8_tunic as kit
from mathutils import Euler
import random


# Local X toward his right, Y forwards, Z up. Left fingers wrap the
# ear of the cup. In the first movement the entire mug lists to starboard.
TILT=[(1,(0.,-11.,111.)),(12,(-9.,4.,119.)),(22,(0.,49.,128.)),(32,(0.,73.,127.)),
      (43,(2.,16.,129.)),(49,(2.,5.,127.)),(59,(3.,6.,122.)),(72,(7.,3.,116.)),
      (80,(19.,.0,115.)),(91,(43.,.0,115.)),(106,(52.,.0,115.)),(112,(42.,.0,115.)),
      (119,(14.,8.,117.)),(125,(-7.,14.,118.)),(132,(-19.,9.,125.))]
MOTION=[(1,(-.131,.814,1.191)),(9,(-.331,.913,1.194)),(14,(-.414,1.021,1.137)),
        (19,(-.426,1.074,1.039)),(25,(-.431,1.064,.983)),(32,(-.41,1.081,.981)),
        (39,(-.432,1.116,1.008)),(45,(-.437,1.122,1.086)),(53,(-.386,1.131,1.171)),
        (61,(-.284,1.093,1.238)),(70,(-.19,.993,1.326)),(76,(-.169,.931,1.407)),
        (80,(-.1222,.9292,1.4782)),(82,(-.122,.9296,1.4876)),(85,(-.1217,.931,1.5078)),
        (87,(-.1198,.9328,1.5266)),(91,(-.1166,.9371,1.5503)),(97,(-.1171,.9408,1.5556)),
        (103,(-.1121,.9406,1.5595)),(106,(-.11,.9381,1.5568)),(109,(-.1111,.9342,1.5432)),
        (112,(-.1209,.9265,1.5242)),(116,(-.162,.947,1.406)),(121,(-.192,.936,1.266)),
        (125,(-.223,.921,1.183)),(129,(-.267,.879,1.117)),(132,(-.241,.817,1.112))]
HANDLE=V((-.128,-.091,.0))


def angle(f):
    return Euler(tuple(map(radians,value(TILT,f))))


def prepare(s):
    o=s["set_opts"]
    o.pop("barrel")
    s.pop("props")
    s.update(light_scale=.862,ambient_scale=.228,collar_bone="Spine")
    o.update(length=5.3,half=1.291,depth=1.943,firestep=False,shells=0,seed=673,sign=None,
          no_clutter=True,mist=dict(h=1.34,d=.051,c=(.812,.731,.618)))
    actor(s,11,"weak",[(1,.167),(16,.231),(24,.419),(43,.263),(71,.157),(85,.317),
          (97,.549),(113,.417),(124,.887),(137,.918),(148,.413),(163,.471),(198,.873)],
          [(1,.416,-.319),(19,.176,-.684),(36,.583,-.232),(52,-.317,-.526),(78,-.142,-.64),
           (96,.513,-.713),(112,.139,-.592),(119,-.813,-.417),(127,.143,.481),
           (139,-.413,-.417),(161,-.391,-.417),(187,.417,.319),(198,-.623,.336)],
          [4,15,38,44,68,81,95,111,117,132,146,175],hat=False,cut="short04",tight_collar=False,
          gripL=[(1,.767),(19,.876),(44,.747),(58,.861),(89,.873),(116,.751),
                 (124,.876),(128,.537),(132,.031),(141,.128),(158,.898),(192,.491)],
          gripR=[(1,.178),(11,.071),(17,.529),(36,.851),(51,.617),(58,.417),(69,.217),
                 (89,.367),(118,.346),(143,.641),(163,.466),(193,.387)],
          lids=[(1,.163),(23,.327),(81,.086),(94,.237),(99,.657),(112,.11),(125,.61),
             (138,.817),(151,.559),(170,.349),(187,.091),(199,.517)])
    # Preserve the bent-knee landing. A moving foot on the retargeted
    # action was as much as a hand span above the lowered road.
    s["path"]=[[f,[dx,.0,dz]] for f,dx,dz in [
        (1,.0,-.002),(120,.0,-.002),(124,.011,-.013),(127,.033,-.04),
        (129,.056,-.091),(132,.121,-.127),(135,.134,-.094),(138,.139,-.057),
        (144,.153,-.078),(150,.146,-.084),(154,.122,-.119),(156,.101,-.123),
        (158,.087,-.044),(159,.078,-.024),(161,.073,-.032),(164,.066,-.089),
        (166,.063,-.105),(174,.061,-.113),(186,.063,-.109),(200,.059,-.116)]]
    s["pose_add"]=[]
    bend(s,pose("Spine02","x",(1,6),(10,14),(19,22),(31,23),(45,18),(59,10),
           (72,-1),(92,-3),(108,-4),(118,1),(133,-2),(146,-5),(171,-1),(200,-3)),
          pose("Spine01","x",(1,-2),(29,7),(47,3),(59,-1),(72,0),(133,-4),(141,-8),(173,4),(200,6)),
          pose("Head","x",(1,19),(14,17),(32,7),(49,17),(61,23),(72,19),(82,5),
          (91,-9),(104,-11),(111,-6),(118,14),(130,-3),(141,2),(157,-13),(179,-3),(199,-29)),
          pose("Head","y",(1,-3),(13,16),(22,13),(44,21),(64,17),(79,2),(99,-3),
          (117,2),(127,-11),(139,16),(151,14),(173,17),(193,3)),
          pose("neck","x",(1,2),(49,-2),(79,-4),(113,3),(142,-4),(161,.0)))
    trace=[]
    for f in range(1,133):
        p=V(value(MOTION,f))+angle(f).to_matrix()@HANDLE
        trace.append([f,list(p),1.])
    s["reach"]=[dict(bone="LeftForeArm",pole=(.963,-1.691,-.321),pole_angle=-136,keys=trace+[
        [139,[.043,.718,.943],.842],[147,[-.039,.821,.735],.696],
        [156,[-.058,.86,.649],.811],[179,[-.087,.943,.554],.707],[200,[-.061,.892,.552],.539]]),
        dict(bone="RightForeArm",pole=(-.718,2.431,.062),pole_angle=-48,keys=[
        [1,[-.099,1.21,1.142],.591],[11,[-.163,1.213,1.148],.981],
        [15,[-.127,1.176,1.064],1.],[37,[-.127,1.176,1.064],1.],
        [54,[-.127,1.176,1.064],1.],[68,[-.099,1.227,1.086],.651],
        [113,[-.053,1.312,1.014],.423],[126,[-.167,1.273,1.087],.832],
        [146,[-.117,1.319,.801],.521],[162,[-.077,1.184,.613],.682],
        [191,[-.054,1.181,.561],.578]])]
    directions(s,"A posted warning, noticed by the camp camera long before the thirsty man beside it. At the last moment the camera follows the mug instead of his face.",
        [(1,"fly, still air and a drumming finger on thin steel"),(14,"grip on oak"),
         (19,"tin breaks the surface"),(33,"water turned over, gurgle"),
         (46,"tapping drops back into the butt"),(80,"rim against lip"),(95,"gulp"),
         (119,"a tight inward breath"),(133,"his fingers open"),(146,"cup strikes wood"),
         (151,"second contact and spinning tin"),(157,"knees in mud"),
         (166,"a groan"),(181,"loose rim comes to a stop")],
        dye="amber",wear=.929,grab=157,edge_flare=.541)


BUTT=V((-.511,1.109,.0))


def barrel(n):
    top=pivot("Oak butt",BUTT)
    dark=layered("Wet oak",(.029,.017,.012),(.147,.084,.037),6,.017,.611)
    pale=layered("New stave",(.048,.021,.012),(.229,.141,.073),6,.017,.649)
    iron=layered("Black hoops",(.016,.014,.012),(.174,.137,.086),8,.013,.367,.714)
    brass=layered("Plug",(.059,.041,.018),(.426,.31,.156),4,.023,.311,.774)
    prop(L.cyl("Foot",.241,.093,(.0,.0,-.007),dark,48),top)
    planks=[(.241,.016),(.249,.041),(.263,.144),(.294,.361),(.303,.571),
            (.302,.691),(.298,.884),(.291,.977),(.291,1.018),(.287,1.023),
            (.266,1.023),(.263,1.017),(.262,.981),(.265,.894),(.272,.73)]
    rng=random.Random(271)
    # Individual oak staves and hoops, lapped and riveted.
    for i in range(26):
        def point(j,k):
            t=(i+(k+.03)/5.06)*tau/26
            r,z=planks[j]
            r+=.00172*cos(7*i)
            return (r*cos(t),r*sin(t),z+.00217*sin(11*i))
        skin("Oak stave",[[point(j,k) for k in range(6)] for j in range(len(planks))],
             dark if i%4 else pale,top,smooth=False)
    rings("Dark inside",[(.289,.289,.172),(.294,.294,.42),(.294,.294,.701),
                 (.277,.277,.893),(.271,.271,1.019)],dark,top)
    for z,r in ((.071,.261),(.253,.282),(.654,.308),(.877,.304),(.997,.297)):
        rings("Iron hoop",[(r-.007,r-.007,z-.023),(r,r,z-.022),(r,r,z+.021),
                         (r-.006,r-.006,z+.022)],iron,top)
        for k in range(6):
            t=k*tau/6.+.243
            prop(L.ball("Stud",.006,(r*cos(t),r*sin(t),z),brass,2),top)
    # Still water is displaced where the cup first goes in, then rings
    # travel out to the staves. Make an actual height field in the top.
    water=layered("Silty water",(.034,.021,.013),(.147,.113,.076),6,.071,.142,.37)
    rho=22
    grid=[[V((r*cos(t),r*sin(t),.989)) for t in (i*tau/64 for i in range(64))]
          for r in (.00014+.269*i/rho for i in range(rho+1))]
    pool=skin("Level",grid,water,top,True)
    pool.data.flip_normals()
    pool.shape_key_add(name="Still")
    centre=V((.073,-.053,.989))
    for i,f in enumerate(range(17,84,3)):
        k=pool.shape_key_add(name="Waves",from_mix=False)
        for v in k.data:
            d=(v.co-centre).length
            z=.0
            for at,p in ((18,.0193),(29,.015),(41,.021),(53,.0066),(61,.0048)):
                u=(f-at)/30.-d*1.113
                z+=.0 if u<0 else p*sin(31*u)*exp(-4.731*u)
            v.co.z+=z
        for t,w in ((f-3,.0),(f,1.),(f+3,.0)):
            k.value=w
            k.keyframe_insert("value",frame=t)
    chip=layered("Leaves",(.104,.077,.021),(.496,.394,.119),8,.031,.791)
    for j in range(31):
        t=rng.uniform(-pi,pi)
        r=rng.uniform(.171,.246)
        if abs(t)<1.35:
            continue
        q0=V((r*cos(t),r*sin(t),.99))
        flake=prop(L.ball("Chaff",rng.uniform(.002,.007),q0,chip,1,(2.417,1.,.361)),top)
        for f in range(1,n+3,4):
            k=.73*damp(f,23,11,19)+.68*damp(f,44,11,14)
            key(flake,f,q0+V((.004*cos(f*.071),.009*sin(.063*f+t),.009*k)),(17*k,19*k,43*sin(t+f*.029)))
    # A firmly driven notice with a hinge and nails. The angle exposes
    # the words before the shoulder cuts across the top of the frame.
    pole=V((-.581,1.465,.0))
    box("Post",(.063,.068,1.611),pole+V((.0,.0,.811)),pale,rot=(.0,-3.,9.))
    board_sign("Posting","board_water.png",(-.59,1.41,1.416),(.463,.231),17)
    box("Hinge",(.196,.057,.048),(-.591,1.431,1.303),iron,rot=(0.,0.,17.))
    box("Rest",(.08,.193,.28),(-.873,1.218,.15),dark,rot=(0.,6.,13.))
    return water


def mug_body():
    steel=layered("Spun steel",(.144,.128,.103),(.591,.532,.371),9,.013,.284,.753)
    tin=layered("Lining",(.199,.186,.157),(.39,.371,.313),6,.023,.351,.48)
    coal=L.mat("Under rim",(.031,.027,.021),metal=.481,rough=.449)
    mug=pivot("Half pint",(.0,.0,.0))
    rings("Cup",[(.0,.0,-.053),(.036,.036,-.053),(.04,.04,-.051),(.043,.043,-.041),
                 (.047,.047,.032),(.048,.048,.041),(.05,.05,.048),(.05,.05,.052),
                 (.047,.047,.052)],steel,mug)
    rings("Tinned",[(.047,.047,.052),(.046,.046,.046),(.04,.04,-.043),
                  (.039,.039,-.048),(.0,.0,-.048)],tin,mug)
    rings("Mark",[(.0464,.0464,.014),(.0474,.0474,.019)],coal,mug)
    for z,r in ((.017,.047),(.049,.049),(-.041,.043)):
        prop(rope("Turned rim",[(r*cos(t),r*sin(t),z) for t in (i*tau/42 for i in range(43))],
                  steel,.0022),mug)
    strap=[(-.046,.019,.039),(-.069,.019,.041),(-.082,.019,.033),
           (-.086,.019,.024),(-.086,.019,-.032),(-.079,.019,-.039),(-.042,.019,-.036)]
    skin("Folded handle",[[(x,.011*r,z) for r in (-1,1)] for x,y,z in strap],steel,mug).modifiers.new("Steel","SOLIDIFY").thickness=.0038
    prop(rope("Wood grip",[(-.085,.0,.033),(-.085,.0,-.033)],tin,.0094),mug)
    for z in (-.036,.038):
        prop(L.cyl("Ear",.011,.007,(-.047,.0,z),steel,16,(0,90,0)),mug)
    return mug


def lower(a,n,water):
    mug=mug_body()
    steel=L.mat("Rain bright",(.331,.294,.167),rough=.184,metal=.42)
    tilt=prop(pivot("In the tin",(.0,.0,.0)),mug)
    prop(L.cyl("Dreg",.039,.004,(.0,.0,.0),water,32),tilt)
    palm(a,"Right",[(1,.347,(-.91,.0,.06),(.03,-.891,.21)),(12,.976,(-.913,-.197,.079),(.194,-.938,.097)),
        (15,1.,(-.979,-.201,.0),(.201,-.979,.0)),(54,1.,(-.979,-.201,.0),(.201,-.979,.0)),
        (69,.79,(-.731,.04,-.616),(.163,-.941,.203)),
        (119,.27,(-.117,-.399,-.831),(-.351,-.831,.467)),
        (138,.684,(-.429,-.662,-.492),(.123,-.694,.75)),(164,.362,(-.367,-.837,-.321),(.073,-.73,.796)),
        (200,.827,(.071,-.838,-.312),(.167,-.397,.841))])
    path=[]
    poses={}
    for f in range(1,133):
        angles=value(TILT,f)
        m=angle(f).to_matrix()
        path.append((f,1.,tuple(m.col[1]),tuple(m.col[2])))
        xyz=a["bp"]["LeftHand"][f-1]-m@HANDLE
        key(mug,f,xyz,angles)
        poses[f]=(xyz,m)
        w=value([(1,.001),(19,.001),(26,.63),(33,1.),(86,1.),(99,.66),(109,.311),(116,.009)],f)
        key(tilt,f,(.0,.0,.07*w-.034),(-.53*angles[0],-.44*angles[1],.0),scale=(w**.43,w**.43,.98))
    path.extend([(138,.78,(-.299,.0,-.84),(-.241,-.716,.518)),
               (147,.81,(-.373,.821,-.098),(.213,-.177,.846)),
               (168,.926,(.334,.911,.041),(-.191,-.031,.981)),
               (194,.678,(.124,.841,.071),(.109,-.217,.981))])
    palm(a,"Left",path)
    # In flight the handle continues to turn. At contact compute the
    # clearance of foot, rim and handle at every angle. On the boards
    # the lip describes a shrinking circle before the cup settles flat.
    centre=xyz.copy()
    for f in range(133,n+1):
        dt=f-132
        t=dt/30.
        j=max(.0,f-146)
        if f<=146:
            angles=(-19.-1.46*dt,9.+1.461*dt,125.+dt*8.871)
        else:
            fade=max(.0,1.-j/37.)**1.21
            turn=.294*j+.0081*j*j
            angles=(fade*(-39.44*cos(turn)+29.45*sin(turn)),fade*(29.45*cos(turn)+39.44*sin(turn)),
                     249.19+237*(1.-exp(-j*.057)))
        rot=Euler(tuple(map(radians,angles))).to_matrix()
        edge=.0511*abs(rot[2][2])+.049*(rot[2][0]**2+rot[2][1]**2)**.5
        handle=.095*rot[2][0]+.038*abs(rot[2][2])
        z=.052+max(edge,handle)+abs(.037*damp(f,146,9.9,7.))
        fly=centre+V((.124*t,-.967*t,-.133*t-4.905*t*t))
        if f<146:
            p=V((fly.x,fly.y,max(z,fly.z)))
        else:
            drift=1.-exp(-j*.069)
            p=V((centre.x+.058+.053*drift+.018*sin(.433*j)*exp(-.043*j),
                 centre.y-.451-.17*drift+.017*sin(.427*j)*exp(-.051*j),z))
        poses[f]=(p,rot)
        key(mug,f,p,angles)
    rng=random.Random(451)
    for i in range(97):
        at=rng.choice((19,21,29,44,45,48,51,54,116,133,136,139,145,147))
        at+=rng.randint(-1,2)
        drop=L.ball("Drops",rng.uniform(.0017,.0061),(.0,.0,.0),steel,2)
        c,m=poses[at]
        r=rng.uniform(-pi,pi)
        origin=c+m@V((.047*cos(r),.047*sin(r),.051))
        if at<35:
            origin.z=.99
        v=V((rng.uniform(-.39,.43),rng.uniform(-.57,.19),rng.uniform(-.18,.47)))
        if at<43:
            v.z+=.731
        if at>=132:
            v.y-=.42
            v.z+=1.021 if at>143 else -.317
        for k in range(-1,19):
            t=k/30.
            p=origin+v*t+V((.0,.0,-4.905*t*t))
            ok=(k>=0 and p.z>.051 and (p.z>=.989 or (p.xy-BUTT.xy).length>.265))
            key(drop,at+k,p,scale=(1.,1.,1.+2.371*t) if ok else 0.)
    return poses


def direct(s,scene,actors,n):
    a=actors["patient"]
    kit.dress(a,False,False,brace=True,collar=.821)
    for ob in scene.objects:
        if ob.name=="Turned down":
            ob.scale.x*=.962
            ob.scale.y*=1.017
            ob.scale.z*=1.061
            ob.location.y+=.027
    shade=layered('Issued undershirt',(.037,.026,.016),(.176,.152,.093),8,.03,.91)
    fold=bind(a,'neck','Wool top',(-.003,-.002,1.395))
    rings('Overcast edge',[(.089,.087,-.036),(.086,.087,.001),(.081,.083,.033),
          (.076,.076,.039),(.059,.059,.037),(.053,.052,-.019)],shade,fold,56,
          draw=lambda p,r,i:(p[0],p[1]+.002,p[2]+.017*sin(r)))
    water=barrel(n)
    poses=lower(a,n,water)
    h,end,d=trench(s,n,673)
    slit(.674,2.711,1.491,21)
    slit(-1.1,2.817,1.66,8)
    for j in range(3):
        smoke("Summer dust",(.496,.446,.324),(-.267,4.071,1.297),
               (1.441,1.126,1.115),1.341,(1.327,-.937,.316),-33+j*81,141,phase=.816*j)
    panel((.571,1.881,2.259),(.07,1.151,1.183),91,1.674,(1.,.789,.53))
    panel((-.791,.719,2.188),(-.41,1.091,1.016),23,1.116,(.871,.929,1.))
    panel((-.192,.189,1.471),(-.011,1.017,1.49),14,1.173,(1.,.869,.687))
    panel((-.528,-.219,.582),(-.166,.246,.089),16,.978,(.871,.927,1.))
    scene.view_settings.exposure=-.768
    def thirsty(f):
        mug=poses[f][0]
        h=a["bp"]["Head"][f-1]
        if f<60:
            eye=value([(1,(.011,-.139,1.529)),(24,(-.193,.127,1.498)),
                  (43,(-.24,.181,1.607)),(59,(-.291,.049,1.515))],f)
            aim=value([(1,(-.423,1.247,1.291)),(23,(-.39,1.028,1.096)),
                  (37,(-.417,1.061,1.052)),(58,(-.193,1.031,1.189))],f)
            at=focus((-.592,1.411,1.39),mug,value([(1,.0),(11,.043),(19,.78),(24,1.)],f))
            return eye,aim,46,-.81,at
        if f<136:
            eye=value([(60,(-.544,.026,1.381)),(80,(-.41,.181,1.473)),
                  (104,(-.436,.113,1.46)),(121,(-.612,.041,1.433)),(135,(-.603,-.17,1.292))],f)
            aim=value([(60,(-.167,.991,1.373)),(81,(-.034,1.01,1.49)),
                  (109,(-.031,1.061,1.523)),(122,(-.066,1.067,1.381)),(135,(-.186,1.06,1.257))],f)
            return eye,aim,51,-1.341,focus(h,mug,value([(60,.89),(72,.42),(82,.153),(112,.21),(129,.027)],f))
        eye=value([(136,(-.334,-1.011,.414)),(147,(-.289,-.943,.303)),
                   (158,(-.194,-.904,.261)),(181,(-.036,-.971,.364)),(200,(.041,-.993,.483))],f)
        aim=value([(136,(-.171,.926,.761)),(145,(-.147,.613,.523)),
                  (157,(-.137,.587,.448)),(178,(-.172,.571,.401)),(199,(-.149,.841,.50))],f)
        at=focus(mug,h,value([(136,.441),(144,.014),(167,.0),(187,.914),(200,1.)],f))
        return eye,aim,29,1.31+1.76*damp(f,157,17,11),at
    operate(scene,n,thirsty,4.567,.717)
    s["scan8"]["cuts"]=[60,136]



ROLL={"tx_water":(prepare,direct)}


def nape(a):
    """Keep the full neck boundary for a low stand collar. Shape the
    cropped shoulder edge down into the jacket in every facial channel,
    so a man leaning into view never shows an open triangular seam.
    """
    rig=a["arm"]
    mesh=next((ob.data for ob in rig.children if ob.name.startswith("Portrait")),None)
    if not mesh:
        return
    channels=[mesh.vertices]
    if mesh.shape_keys:
        channels.extend(k.data for k in mesh.shape_keys.key_blocks)
    for i,v in enumerate(mesh.vertices):
        old=v.co*a["scale"]
        x,y,z=old
        if z>1.449:
            continue
        dx=x+.004
        dy=y+.023
        r=max(.001,(dx*dx+dy*dy)**.5)
        # The narrower arc beneath the chin stays at the original
        # width. Only the broad outer shoulders taper to the collar.
        k=max(.0,min(1.,(1.449-z)/.037))
        t=max(.0,min(1.,(r-.053)/.042))
        s=1.-max(.0,1.-.055/r)*min(1.,k+t*.621)
        dest=V((-.004+dx*s,-.023+dy*s,z-.061*t-.021*k))
        delta=(dest-old)/a["scale"]
        for arr in channels:
            arr[i].co+=delta
    mesh.update()

