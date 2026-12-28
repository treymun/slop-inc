"""Midday, the upper lip of the lower bowl. A tight sporting telephoto
drifts with the first pass, then releases as the gallery gets to its feet.
The runners and stewards are invented; there is no portrait of a player.
"""
import numpy as np
from modern8_bed import *
from modern8_stands import gallery,spectator,ensemble,SKIN


def prepare(tid,s):
    slate(s,"stream","The first boot over the centre spot. The pass goes back as the lower tier comes up in front of the lens. A scarf fills the camera.",
       [(1,"midday stadium roar, horns and two drums on the near side"),
        (13,"a louder shout, shrill whistles from stands"),(28,"one last drum tattoo"),
        (37,"single whistle"),(40,"first contact"),(45,"roar breaks"),
        (52,"near supporter jumps, a heavy footfall"),(60,"bleacher shakes, hands striking metal"),
        (68,"second touch and crowd rising"),(79,"swept on, massive shout"),
        (93,"sustained horns from the right, flags flapping"),(115,"rhythmic feet and clapping"),
        (128,"scarf brushes against lens"),(143,"full stadium and near cheers")])
    o=gallery(s)
    H.kick_crowd=lambda *_:None
    o.update(amb=.429,sun=4.136,sun_el=51.,sun_az=142.,
          flags=[(-5.44,8.9,28),(3.25,7.1,39),(5.34,9.21,29),(-7.75,5.1,26)],
          kick=40,smoke_d=.551,rate=.181)
    s.update(props={},fx={},pos=(-.544,-56.607,9.887),yaw=182.,light_scale=.803,
             ambient_scale=.747,path=[(1,(.0,.0,.0)),(44,(.0,.0,.0)),
               (49,(.0,.061,-.081)),(54,(.019,.014,.163)),(60,(.027,.041,-.047)),
               (65,(.031,.061,.127)),(72,(-.042,.034,-.071)),(79,(-.011,.04,.159)),
               (85,(-.016,.043,-.083)),(93,(.014,.027,.073)),(101,(.022,.047,.0)),
               (117,(.031,.017,-.061)),(127,(.064,-.027,.184)),(134,(.071,.024,-.079)),
               (141,(.027,.093,.04)),(149,(.081,.064,.0))])
    s["scan8"].update(packet=117,handset=55,pickup=1.163,wear=.418)
    import modern8_costume as outfits
    outfits.COLOURS["supporter"]=((.017,.253,.114),(.026,.101,.067),(.511,.64,.571),None)
    act(s,9,"calm",[(1,.147),(26,.476),(39,.19),(48,.73),(57,.54),(92,.731),(116,.214),(124,.827)],
      [(1,.11,-.376),(32,.49,-.257),(47,-.34,-.086),(56,-.813,-.173),
         (93,-.331,.231),(128,.496,.163)],shirt="supporter",lived=True,tuck=True,
       cut="short04",blink=[12,36,48,89,137],gripL=[(1,.831),(63,.91),(107,.81),(127,.921)],
       gripR=[(1,.817),(67,.936),(102,.819),(129,.871)])
    pose(s,"Head","x",[(1,13),(26,1),(36,15),(48,-7),(63,-2),(99,-21),(114,16),(128,-9),(145,-11)])
    pose(s,"Head","y",[(1,7),(27,2),(43,-11),(61,-13),(78,-31),(91,-43),(126,23),(137,39),(149,6)])
    pose(s,"Spine01","z",[(1,-2),(47,-8),(71,-19),(92,5),(119,21),(139,-13)])
    # Slightly off centre in the photographers' lane. The horizon only
    # appears after the ball has reached the midfielder.
    mark(s,[(1,(.311,-58.613,12.521),(.007,.279,1.121)),
        (14,(.309,-58.571,12.552),(.121,.281,.864)),
        (26,(.271,-58.616,12.514),(.179,-.051,.43)),
        (36,(.318,-58.513,12.529),(.233,-.271,.347)),
        (41,(.349,-58.474,12.484),(.331,-.094,.354)),
        (46,(.316,-58.419,12.474),(-1.413,.113,.471)),
        (53,(.228,-58.331,12.494),(-5.214,.141,.39)),
        (61,(.116,-58.374,12.439),(-9.681,.461,.986)),
        (68,(.137,-58.463,12.416),(-13.171,.545,.931)),
        (76,(.147,-58.404,12.381),(-12.547,.188,.773)),
        (84,(.18,-58.411,12.379),(-10.446,.361,.471)),
        (91,(.131,-58.437,12.377),(-5.117,.834,1.86)),
        (99,(.047,-58.507,12.314),(-2.694,.261,4.86)),
        (107,(.019,-58.613,12.241),(-.174,-.037,6.863)),
        (117,(-.061,-58.497,12.203),(1.129,.483,5.743)),
        (127,(-.136,-58.413,12.033),(1.74,.783,4.29)),
        (138,(-.213,-58.43,12.211),(-1.94,1.114,8.632)),
        (150,(-.267,-58.36,12.277),(-3.747,2.971,7.971))],
        [(1,276),(16,303),(26,406),(40,419),(48,241),(58,176),(72,134),(79,124),
          (93,61),(104,29),(114,22),(122,19),(138,24),(150,27)],
          .00171,-.459,1219)


# The player motion is built at the same scale as the camera, one metre
# per unit. Boot goals are in each runner's facing frame. The outer foot
# is planted by the ball during contact. Secondary legs are out of phase.
X=V((1.,.0,.0))
Y=V((.0,1.,.0))
INK=(.017,.019,.024)
GREY=(.617,.691,.714)
KITS=[((.011,.237,.117),(.734,.791,.74),(.781,.141,.024)),
      ((.76,.556,.021),(.034,.193,.097),(.131,.094,.03)),
      ((.023,.024,.031),(.016,.019,.024),(.611,.647,.684)),
      ((.687,.193,.019),(.014,.017,.027),(.531,.619,.661)),
      ((.264,.093,.431),(.183,.047,.296),(.666,.617,.776))]


def blend(x):
    x=max(.0,min(1.,x))
    return x*x*(3.-2.*x)


def joint(start,end,l1,l2,pole):
    axis=(end-start).normalized()
    dist=max(.001,(end-start).length)
    along=(l1*l1-l2*l2+dist*dist)/2./dist
    r=sqrt(max(.0,l1*l1-along*along))
    return start+along*axis+r*(pole-axis*pole.dot(axis)).normalized()


def athlete(row,index,n):
    rng=Random(334+index)
    kicker=index==8
    receive=index==6
    close=kicker or receive
    skin=SKIN[rng.randrange(len(SKIN))]
    hair=rng.choice([(.037,.029,.014),(.117,.044,.017),(.024,.016,.011)])
    shirt,shorts,edge=KITS[row["var"]]
    boot=INK if index%4 else (.741,.141,.019)
    alpha=rng.uniform(.0,tau)
    speed=rng.uniform(.287,.357)
    gait=rng.uniform(.911,1.014)
    samples=14 if close else 7
    trig=[(cos(i*tau/samples),sin(i*tau/samples))for i in range(samples)]
    faces=[]
    colors=[]
    def pose(f,first=False):
        verts=[]
        at=lambda keys:H.keyed(keys,f)
        age=f-40-row["shift"]
        run=blend(age/14.)
        phase=alpha+f*speed
        path=V(at(row["path"]))
        yaw=radians(at(row["yaw_keys"]))
        if kicker:
            path=V((at([(1,.472),(22,.519),(34,.367),(40,.261),(46,.193),(51,.257),
                       (64,.472),(76,1.641),(99,4.396),(150,13.167)]),
                    at([(1,.26),(32,.146),(40,.142),(51,.161),(82,.619),(150,4.83)]),.03))
            yaw=at([(1,-1.47),(33,-1.46),(40,-1.568),(48,-1.763),(57,-1.481),(68,-3.71),
                  (77,-4.393),(96,-4.299),(149,-4.943)])
            run=blend((f-56)/17.)
        if receive:
            path=V((at([(1,-15.59),(42,-15.59),(58,-14.119),(67,-13.454),(76,-13.284),
                   (84,-13.104),(91,-12.594),(119,-9.713),(150,-6.481)]),
                   at([(1,.36),(43,.36),(61,.841),(68,.889),(79,1.103),(94,.031),(150,-4.73)]),.03))
            yaw=at([(1,1.287),(43,1.193),(56,1.681),(68,1.591),(79,1.107),(109,.637)])
            run=blend((f-39)/13.)*(1.-blend((f-53)/10.))+blend((f-81)/13.)
        R=-cos(yaw)*X-sin(yaw)*Y
        F=sin(yaw)*X-cos(yaw)*Y
        def loft(entries,c,axis=X,b=None):
            if b is None:
                direction=(entries[-1][0]-entries[0][0]).normalized()
                b=direction.cross(axis).normalized()
                axis=b.cross(direction).normalized()
            start=len(verts)
            for j,p in enumerate(entries):
                point,w,h=p[:3]
                tint=p[3] if len(p)>3 else 1.
                verts.extend([point+axis*(w*x)+b*(h*y) for x,y in trig])
                if not first:continue
                colors.extend([(c[0]*tint,c[1]*tint,c[2]*tint,1.)]*samples)
                q=start+(j-1)*samples
                for k in range(samples):
                    if j:
                        a=q+k
                        e=q+(k+1)%samples
                        faces.append((a,e,e+samples,a+samples))
                    if (j==0 or j==len(entries)-1) and 1<=k<samples-1:
                        c0=q+samples
                        face=(c0,c0+k,c0+k+1)
                        faces.append(face[::-1]if j==0 else face)
        def oval(p,w,h,d,color):
            loft([(p-.92*h*U,w*.31,d*.31),(p-.41*h*U,w*.92,d*.91),(p+.39*h*U,w*.92,d*.9),
                  (p+.91*h*U,w*.333,d*.33)],color,X,Y)
        stance=.031*cos(.097*f+alpha)
        crouch=at([(1,.0),(32,.041),(40,.11),(44,.17),(58,.0)])if kicker else .0
        hips=X*stance+U*(.918+.006*sin(.107*f+alpha)-run*.071+.043*cos(phase*2.)*run-.49*crouch)
        lean=.043+.011*cos(.167*f+alpha)+.116*run+.372*crouch
        chest=hips+X*(.027*sin(phase)*run-.771*crouch)+Y*lean+U*(.495-.046*run-.171*crouch)
        collar=chest+.064*U+.016*Y
        neck=collar+.047*U
        loft([(hips-.081*U,.166,.111,.69),(hips,.183,.137),(hips+.091*U,.171,.119)],shorts,X,Y)
        def centre(t):return hips.lerp(chest,t)
        loft([(centre(-.093),.183,.143,.714),(centre(-.019),.191,.151,.897),(centre(.041),.192,.152),
           (centre(.131),.181,.144,.84),(centre(.279),.15,.114,1.04),(centre(.407),.159,.119,.91),
           (centre(.718),.197,.136),(centre(.861),.217,.133,1.04),
           (centre(1.),.203,.117),(collar-.019*U,.161,.103),(collar,.084,.073)],shirt,X,Y)
        loft([(collar-.01*U,.106,.088),(collar+.009*U,.094,.077)],edge,X,Y)
        # Head swivels towards the pass, with a lower eyeline at the strike.
        ang=.211*cos(.127*f+alpha)+.29*sin(.043*f-alpha)
        if kicker:ang=at([(1,.031),(12,.29),(25,-.136),(39,-.119),(53,-.011),(74,-.519),(91,.036)])
        pitch=.11+.053*cos(.071*f-alpha)+2.37*crouch
        S=cos(ang)*X+sin(ang)*Y
        A=(cos(ang)*Y-sin(ang)*X)*cos(pitch)-sin(pitch)*U
        B=S.cross(A)
        head=neck+.109*U+.038*Y
        athead=lambda x,y,z:head+S*x+A*y+B*z
        loft([(collar-.007*U,.068,.064),
              (neck-.008*U-.006*Y,.058,.057),
              (athead(0.,-.021,-.063),.056,.053),
              (athead(0.,-.013,-.018),.054,.067)],skin,X,Y)
        loft([(athead(.0,.039,-.107),.031,.037,.727),
           (athead(.0,.036,-.087),.054,.059,.91),
           (athead(.0,.022,-.068),.067,.084,.91),(athead(.0,.0,-.023),.079,.103),
           (athead(.0,.0,.006),.082,.099,.86),
           (athead(.0,-.001,.024),.083,.101,.92),
           (athead(.0,-.003,.039),.084,.096),(athead(.0,-.021,.104),.069,.069),
           (athead(.0,-.019,.129),.014,.019)],skin,S,A)
        loft([(athead(.0,-.069,-.061),.051,.037,.631),
           (athead(.0,-.054,.014),.083,.063),(athead(.0,-.014,.064),.088,.111),
           (athead(.0,-.017,.103),.076,.091,1.17),(athead(.0,-.019,.143),.033,.034,.97)],hair,S,A)
        loft([(athead(.0,.097,-.043),.017,.012,.73),(athead(.0,.109,-.034),.016,.013),
              (athead(.0,.096,.014),.008,.012)],skin,S,A)
        if close:
            oval(athead(.0,.104,-.067),.024,.006,.009,(.146,.053,.019))
            oval(chest+X*.081+Y*.124-.071*U,.027,.031,.011,GREY)
            for i in range(3):
                z=chest+X*(-.073+.015*i)+Y*.121-U*.049
                loft([(z,.005,.007),(z+.034*U,.005,.007)],edge,X,Y)
        for side in (-1,1):
            oval(athead(side*.083,.011,-.011),.016,.033,.017,skin)
            if close:
                oval(athead(side*.033,.091,.007),.017,.005,.009,INK)
                oval(athead(side*.033,.093,.021),.024,.005,.011,hair)
            shoulder=chest+X*(.193*side)
            wrist=shoulder+X*side*(.081+.026*sin(f*.117+side)+1.533*crouch)+Y*(.119+.033*sin(.137*f)+
                  run*(.194+.21*sin(phase)*side))-U*(.524-.287*run-1.619*crouch)
            elbow=joint(shoulder,wrist,.311,.267,X*.347*side-Y*.899-U*.641)
            loft([(shoulder+U*.059,.069,.061),(shoulder,.081,.084),
              (shoulder.lerp(elbow,.526),.076,.084),(shoulder.lerp(elbow,.616),.074,.083,.89)],shirt,Y)
            loft([(shoulder.lerp(elbow,.576),.077,.085),(shoulder.lerp(elbow,.627),.076,.083)],edge,Y)
            loft([(shoulder.lerp(elbow,.539),.053,.059),(elbow,.053,.052),
                  (elbow.lerp(wrist,.362),.049,.049),(wrist,.033,.03)],skin,X)
            direction=(wrist-elbow).normalized()
            finish=wrist+direction*.116
            loft([(wrist-.023*direction,.028,.029),(wrist+.021*direction,.039,.031),
                  (wrist+.084*direction,.042,.041),(finish,.027,.023)],skin,X)
            if close:
                oval(wrist+.057*direction-.022*X*side+.024*Y,.017,.029,.019,skin)
            ankle=X*(side*.137)+Y*(.027*side+.286*run*sin(phase)*side)+U*(.089+max(.0,-cos(phase)*side)*run*.356*gait)
            hip=hips+.091*X*side
            if kicker and side<0:
                j=at([(1,-.113),(25,-.094),(35,-.516),(38,-.371),(40,-.041),(43,.381),
                      (46,.596),(51,.337),(57,.12),(64,-.041)])
                z=at([(1,.091),(26,.091),(36,.411),(39,.13),(40,.107),(43,.274),(46,.481),
                      (53,.187),(57,.09)])
                ankle=ankle.lerp(V((-.143,j,z)),1.-run)
            if receive and side>0:
                touch=blend((f-58)/6.)*(1.-blend((f-82)/6.))
                # Cushion the arriving ball with the toe, let it roll clear
                # during the backswing and meet it square again on the pass.
                t=max(.0,min(1.,(f-68)/11.))
                contact=V((-12.931-.143*sin(t*pi),.671+.037*sin(t*pi),.141))
                delta=(contact-path)/row["scale"]
                follow=at([(65,-.016),(68,.0),(71,.026),(73,.078),
                           (76,.314),(77,.341),(79,.0),(82,-.20)])
                j=min(.383,delta.dot(F)-.3-follow)
                x=max(.136,min(.226,delta.dot(R)))
                ankle=ankle.lerp(V((x,j,.101+.091*max(.0,follow))),touch)
            knee=joint(hip,ankle,.444,.42,Y+.17*side*X)
            shin=knee-ankle
            thigh=hip-knee
            loft([(ankle+shin*.71,.063,.064),(knee,.069,.071),
                  (knee+.411*thigh,.078,.094)],skin,X)
            loft([(ankle-.049*shin,.051,.051),(ankle+.21*shin,.051,.054),
                (ankle+.631*shin,.069,.074),(ankle+.749*shin,.071,.074)],shirt,X)
            loft([(ankle+.677*shin,.071,.074),(ankle+.773*shin,.074,.076)],GREY,X)
            loft([(knee+.261*thigh,.095,.109,.73),(knee+.289*thigh,.099,.111),
                 (knee+.776*thigh,.097,.121),(hip,.109,.117)],shorts,X)
            if close:
                loft([(knee+.287*thigh,.102,.116),(knee+.32*thigh,.102,.116)],shirt,X)
            # Follow the shin into dorsiflexion on the backswing. Return
            # to the measured contact angles for all three passes.
            tilt=atan2(-shin.y,shin.z)*.826*blend((ankle.z-.152)*4.33)
            foot=cos(tilt)*Y+sin(tilt)*U
            normal=cos(tilt)*U-sin(tilt)*Y
            toe=ankle+normal*(-.041)+foot*.071
            loft([(toe-.044*normal,.062,.131,.6),(toe-.023*normal,.071,.141),
                (toe+.006*normal,.071,.137),(ankle,.066,.086),(ankle+.017*normal,.051,.061)],boot,X,foot)
            if close:
                loft([(toe-.046*normal,.068,.136),(toe-.033*normal,.071,.142)],INK,X,foot)
                for j in range(3):
                    q=toe+foot*(.034*j-.021)+.01*normal
                    loft([(q,.066,.007),(q+.021*normal,.064,.007)],GREY,X,foot)
        array=np.array(verts,dtype="f")
        return np.array(path)+array@np.array([R,F,U])*row["scale"]
    v=pose(1,True)
    m=bpy.data.materials.get("8 Away kit")
    if not m:
        m=M("8 Away kit",GREY,rough=.641)
        nt=m.node_tree
        attr=nt.nodes.new("ShaderNodeAttribute")
        attr.attribute_name="jersey"
        nt.links.new(attr.outputs["Color"],nt.nodes["Principled BSDF"].inputs["Base Color"])
    body=H.mesh_from("8 Half",v,faces,m,True)
    c=body.data.color_attributes.new(name="jersey",domain="POINT",type="FLOAT_COLOR")
    c.data.foreach_set("color",np.asarray(colors,dtype="f").ravel())
    body.shape_key_add(name="Ready")
    frames=([6,12,18,24,29,32]+list(range(34,88))+list(range(89,n+3,3))
               if close else [11,21,31,39]+list(range(41,n+4,3)))
    for l,f,r in zip([1]+frames,frames,frames[1:]+[n+6]):
        k=body.shape_key_add(name=str(f),from_mix=False)
        k.data.foreach_set("co",pose(f).astype("f").ravel())
        key(k,"value",[(l,.0),(f,1.),(r,.0)])
    H._interp(body.data.shape_keys,"LINEAR")


def passback(n):
    hide("ko_ball")
    cream=M("8 Stitched",(.781,.774,.702),rough=.467)
    navy=M("8 Seam",(.021,.049,.093),rough=.311)
    ball=empty("8 Football")
    sphere("8 Panel",(.0,.0,.0),.111,cream,parent=ball)
    for i in (-1,1):
        axes=[U*i]+[V((.894*cos(t*tau/5),.894*sin(t*tau/5),.447))*i for t in range(5)]
        for a in axes:
            rod("8 Hex",a*.101,a*.108,.046,navy,5,.041,ball)
    last=V((.0,.0,.141))
    r=.0
    for f in range(1,n+1):
        if f<=40:
            x,y,h=.0,.0,.141
        elif f<=68:
            t=(f-40)/28.
            x=-12.931*(1.137*t-.137*t*t)
            y=.671*t
            h=.141+.127*max(.0,sin(t*pi*1.563))+.041*abs(sin(t*pi*4.))*(1.-t)
        elif f<=79:
            t=(f-68)/11.
            x=-12.931-.143*sin(t*pi)
            y=.671+.037*sin(t*pi)
            h=.141+.04*max(.0,sin(t*2.*pi))
        else:
            t=(f-79)/30.
            x=-12.931+t*(13.61-1.841*t)
            y=.671-t*(7.481-.711*t)
            h=.141+.531*max(.0,sin(t*2.833))+.141*abs(sin(t*6.437))*exp(-.97*t)
        p=V((x,y,h))
        r+=(p.x-last.x)/.112
        last=p
        ball.location=p
        ball.rotation_euler=(.577*max(0.,y),r,.19*r)
        ball.keyframe_insert("location",frame=f)
        ball.keyframe_insert("rotation_euler",frame=f)
    # Close field detail. Alternate patchy strips and the faint white
    # residues of the centre spot under the new paint.
    rng=Random(4537)
    line=M("8 Lime",(.414,.463,.331),rough=.971)
    sand=M("8 Roots",(.083,.081,.028),rough=.953)
    grass=M("8 Tip",(.127,.311,.053),rough=.783)
    pale=M("8 End",(.183,.411,.086),rough=.614)
    for mat,count in ((grass,7003),(pale,3401),(sand,1137),(line,838)):
        pts=[]
        faces=[]
        for i in range(count):
            x,y=rng.gauss(.0,4.147),rng.gauss(.0,3.027)
            if mat==line:
                x=rng.uniform(-.061,.061)
            elif abs(x)<.067 or x*x+y*y<.017:continue
            dx=rng.uniform(-.009,.012)
            p=len(pts)
            pts.extend([(x-.003,y,.03),(x+.006,y,.03),(x+dx,y+.006,.045+rng.uniform(-.006,.006))])
            faces.append((p,p+1,p+2))
        H.mesh_from("8 Turf",pts,faces,mat,True)
    rod("8 Mark",(.0,.0,.031),(.0,.0,.033),.142,line,32)


def gallery_rows(o,n):
    rng=Random(40)
    palette=[(.017,.163,.081),(.027,.296,.154),(.021,.249,.159),
              (.651,.623,.493),(.609,.636,.784),(.537,.039,.011),(.017,.061,.037),
              (.071,.084,.112),(.673,.457,.041)]
    people=[]
    for sp in o["_fans"]:
        x,y,z=sp["pos"]
        # Leave the steps and the lane in front of the long lens open.
        if .24<x<1.14 or abs(x+.5)<.481 and y<-55.671:continue
        people.append(spectator((x,y,z),sp["yaw"],
               rng.choice(("jump","jump","phone","clap","cheer","clap","jump","point")),
               rng.randrange(34,53),tilt=-.11))
    ensemble(people,n,13,4,palette,individual=True)
    ends(palette)
    pale=M("8 Stand Lime",(.514,.533,.516),rough=.876)
    concrete=M("8 Beam",(.117,.136,.144),rough=.796)
    metal=M("8 Rail alloy",(.044,.063,.073),metal=.451,rough=.47)
    steel_m=steel()
    yellow=M("8 Yellow",(.677,.449,.034),rough=.331)
    white=M("8 Score",(.847,.847,.811),emit=(.78,.791,.784),emit_strength=.531)
    ground=M("8 Paint",(.046,.167,.101),rough=.717)
    red=M("8 Accent paint",(.484,.029,.011),rough=.717)
    dark=M("8 Display paint",(.013,.027,.037),rough=.746)
    rally(n)
    # Treads and the access railing that run down past our section.
    for i in range(16):
        z=1.631+.562*i
        box("8 Row",(25.3,.863,.606),(.0,-44.429-.85*i,z),concrete,.0)
        for j in range(2):
            box("8 Step",(1.1,.434,.294),(.717,-44.227-.85*i-.422*j,z+.307+.28*j),pale,.0)
            box("8 Toe",(1.11,.09,.037),(.714,-44.041-.85*i-.422*j,z+.46+.28*j),yellow,.0)
    for x in (.201,1.231):
        for j in range(5):
            y=-44.311-2.91*j
            z=2.061+1.919*j
            rod("8 Rail",(x,y,z-.317),(x,y,z+.93),.023,steel_m)
            if j<4:
                rod("8 Rail",(x,y,z+.93),(x,y-2.91,z+2.849),.026,steel_m)
    # The far side is broken into seating sections by stairways, tunnel
    # mouths and hanging flags. Two tiers of roof braces catch the sun.
    for i in range(-6,7):
        x=i*10.61
        for a,b in ((.0,28.),(31.,54.)):
            z1,z2=(1.6,20.) if a==0. else (25.346,43.174)
            if abs(x)>57 and a==.0:continue
            y=H.stand_xy(62.,44.,a,x,side=1)
            y2=H.stand_xy(62.,44.,b,x,side=1)
            l=sqrt((y2-y)**2+(z2-z1)**2)
            angle=atan2(z2-z1,y2-y)*180./pi
            box("8 Gangway",(1.147,l,.141),(x,(y+y2)*.5-.241,(z1+z2)*.5),pale,.0,(angle,0,0))
            y3=(y+y2)*.5-.734
            z3=(z1+z2)*.5
            box("8 Entry",(3.74,2.7,2.83),(x,y3,z3),metal,.0)
            box("8 Fascia",(4.1,2.841,.411),(x,y3,z3+1.443),pale,.0)
            for sign in (-1,1):
                rod("8 Rail",(x+.541*sign,y,1.09+z1),(x+.541*sign,y2,1.09+z2),.054,metal)
        x+=5.14
        y=H.stand_xy(62.,44.,.0,x,side=1) if abs(x)<61. else 44.
        if abs(x)<59.:
            for j,c in enumerate((ground,pale,red)):
                box("8 Support flag",(1.793,.066,1.947),(x+1.78*(j-1),y-1.317,2.091),c,.0)
        for k in range(5):
            y0=68.+5.91*k
            rod("8 Truss",(x,y0,47.7),(x,y0+5.91,45.94),.149,metal,7)
            rod("8 Truss",(x,y0,45.94),(x,y0+5.91,45.94),.166,concrete,7)
            rod("8 Truss",(x,y0,45.94),(x,y0,47.81),.14,concrete,7)
        rod("8 Rail",(x,68.,45.94),(x+10.617,68.,45.94),.26,metal)
        for j in range(4):
            box("8 Floods",(1.174,.784,.783),(x+1.2*j,68.,45.643),metal,.0)
            box("8 Lens",(1.11,.73,.547),(x+1.2*j,67.839,45.419),white,.0,(31,0,0))
    # Signs and time. Spectators remain visible between the fascia and roof.
    hide("ko_board","ko_screen")
    for side in (-1,1):
        for i in range(-8,8):
            x=6.94*i+3.47
            y=38.*side
            box("8 Line",(6.911,.23,.99),(x,y,.513),[red,ground,dark][i%3],.031)
            if side==1:
                print_on("8 Banner",("ESTADIO","MÉXICO","2026")[i%3],(x,y-.137,.521),.79,white)
    box("8 Jumbotron",(26.412,1.721,7.4),(.0,69.,42.1),dark,.011)
    for z in (43.1,44.1,46.1):
        box("8 Catwalk",(27.,2.21,.317),(.0,69.19,z),metal,.0)
    for x in (-9.,9.):
        rod("8 Support",(x,69.,41.13),(x,69.,48.36),.414,steel_m)
    print_on("8 Score","MEX   0  :  0   RSA",(.0,68.,42.277),2.76,white)
    for i in range(4):
        counter=print_on("8 Time","00 : 0"+str(i),(.0,68.,39.957),1.5,white)
        on=1 if i==0 else 40+i*30
        off=70+30*i
        key(counter,"hide_render",[(on-1,True),(on,False),(off,True)])


def direct(tid,s,scene,actors,n):
    o=s["set_opts"]
    passback(n)
    field()
    for j,player in enumerate(o["_players"]):
        athlete(player,j,n)
    gallery_rows(o,n)
    H.volume_range(219.,71.,"4",41)
    scene.eevee.use_volume_custom_range=True
    focus(scene,[(1,60.271),(31,59.477),(45,59.891),(68,61.791),(81,60.461),(97,37.171),
        (113,8.17),(129,2.416),(139,12.16),(148,33.471)],8.1)
    exposure(scene,[(1,-.271),(34,-.417),(53,-.139),(93,-.371),(109,-.52),(129,.296),(146,-.176)])


def postcast(tid,s,scene,actors,n):
    from modern8_contact import plant
    from modern8_watch import align
    a=actors["patient"]
    collar_fit(a,-.005)
    handles=[]
    for side,sgn in (("Left",-1.),("Right",1.)):
        path=[]
        guides=[]
        for j,p in enumerate(a["bp"][side+"Arm"]):
            f=j+1
            h=H.keyed([(1,-.073),(45,-.11),(55,.114),(76,.19),(86,.039),
              (102,.314),(116,.414),(126,.49),(132,.442),(144,.349),(150,.437)],f)
            w=H.keyed([(1,.133),(42,.161),(61,.221),(91,.281),(119,.339),(127,.177),(137,.199),(150,.237)],f)
            path.append((f,tuple(p+V((sgn*w+.039*cos(.14*f),
                .346-.473*h+.012*sin(f*.166),h+sgn*.073*cos(f*.139)))),1.))
            guides.append((f,tuple(p+V((sgn*.264,.046,-.191)))))
        plant(a,side,path,guides)
        hand=align(a,side,lambda f:Quaternion((.0,1.,.0),-1.289)@
                    Quaternion((1.,.0,.0),-sgn*1.497))
        handles.append([m@V((.097,.0,-sgn*.041)) for m in hand])
    green=W.cloth("8 Tricot",(.016,.277,.106),(.067,.381,.171),thread=.004)
    red=W.cloth("8 Hems",(.529,.041,.016),thread=.003)
    pale=cotton("Tassels",True)
    def scarf(u,v,f):
        x=(u-.113)/.774
        l,r=(a[f-1]for a in handles)
        p=l.lerp(r,x)
        slack=max(.0,1.34-(l-r).length)
        s=4.*x*(1.-x)
        fringe=max(0.,abs(x-.5)-.5)
        pinch=blend((min(abs(x),abs(1.-x))-.031)*8.613)
        p.y+=pinch*(.076*s*cos(.334*f+v)+.011*sin(34.*u+v)+.22*fringe*sin(2.*v+.417*f))
        p.z+=(.034+.133*pinch)*(v-.5)-.013*sin(.137*f+u*31.)*pinch
        p.z-=pinch*(max(0.,s)*slack*(.126+.086*cos(f*.33))+.811*fringe)
        return p
    fabric=profile("Stands",green,lambda u,v:scarf(u,v,1),68,10,None,.004)
    fabric.data.materials.append(pale)
    fabric.data.materials.append(red)
    for face in fabric.data.polygons:
        i=face.index%68
        j=face.index//68
        if i<4 or i>=64:face.material_index=2
        elif i in (5,6,12,13,54,55,61,62) or j in (1,8):face.material_index=1
    fabric.shape_key_add(name="Ready")
    for f in range(3,n+2,2):
        shape=fabric.shape_key_add(name=str(f),from_mix=False)
        for j,pt in enumerate(shape.data):
            v,u=divmod(j,69)
            pt.co=scarf(u/68.,v/10.,min(f,n))
        key(shape,"value",[(f-2,.0),(f,1.),(f+2,.0)])
    H._interp(fabric.data.shape_keys,"LINEAR")


def field():
    """Procedurally chalk the blades in world metres. The original markings
    alias at the long end of the lens; new arcs and lines share one mask."""
    mat,nt,out=H.node_mat("8 Kikuyu")
    node,link=nt.nodes.new,nt.links.new
    xyz=node("ShaderNodeNewGeometry").outputs["Position"]
    separate=node("ShaderNodeSeparateXYZ")
    link(xyz,separate.inputs[0])
    x,y,_=separate.outputs
    op=lambda k,a,b=0.:H.math_node(nt,k,a,b)
    mul=lambda a,b:op("MULTIPLY",a,b)
    add=lambda a,b:op("ADD",a,b)
    magnitude=lambda a:op("ABSOLUTE",a)
    inside=lambda a,b:op("LESS_THAN",a,b)
    def noise(k):
        blade=node("ShaderNodeTexNoise")
        link(xyz,blade.inputs[0])
        blade.inputs["Scale"].default_value=k
        blade.inputs["Detail"].default_value=2.67
        blade.inputs["Roughness"].default_value=.681
        return add(blade.outputs["Fac"],-.5)
    cut=noise(23.891)
    worn=noise(2.413)
    broad=noise(.447)
    radius=op("SQRT",add(mul(x,x),mul(y,y)))
    width=add(.057,mul(cut,.039))
    mask=op("MAXIMUM",inside(magnitude(x),width),inside(magnitude(add(radius,-9.15)),width))
    mask=op("MAXIMUM",inside(radius,.174),mask)
    from_goal=add(52.5,mul(-1.,magnitude(x)))
    for depth,span in ((16.5,20.16),(5.5,9.16)):
        side=mul(inside(from_goal,depth),inside(magnitude(add(magnitude(y),-span)),width))
        end=mul(inside(magnitude(y),span),inside(magnitude(add(from_goal,-depth)),width))
        mask=op("MAXIMUM",mask,op("MAXIMUM",side,end))
    end=add(from_goal,-11.)
    penalty=op("SQRT",add(mul(end,end),mul(y,y)))
    arc=mul(inside(magnitude(add(penalty,-9.15)),width),inside(16.5,from_goal))
    mask=op("MAXIMUM",mask,op("MAXIMUM",arc,inside(penalty,.177)))
    mask=op("MAXIMUM",mask,inside(from_goal,.116))
    mask=op("MAXIMUM",mask,inside(add(34.,mul(magnitude(y),-1.)),.116))
    stripe=inside(op("FRACT",mul(x,1./10.5)),.5)
    cross=inside(op("FRACT",mul(y,1./8.5)),.5)
    tone=add(add(.389,mul(cut,.85)),add(mul(worn,.421),mul(broad,.311)))
    tone=add(tone,add(mul(stripe,.137),mul(cross,.047)))
    turf=H.ramp_node(nt,tone,[(.0,(.011,.049,.009)),(.31,(.034,.152,.019)),
        (.51,(.061,.239,.027)),(.69,(.117,.337,.044)),(.84,(.201,.349,.071)),(1.,(.296,.41,.101))])
    line=H.ramp_node(nt,tone,[(.0,(.136,.183,.056)),(.21,(.321,.396,.231)),
                      (.43,(.616,.687,.499)),(.71,(.811,.824,.713)),(1.,(.973,.951,.874))])
    mix=node("ShaderNodeMix")
    mix.data_type="RGBA"
    link(mask,mix.inputs[0])
    link(turf.outputs[0],mix.inputs[6])
    link(line.outputs[0],mix.inputs[7])
    bs=node("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value=.826
    bs.inputs["Specular IOR Level"].default_value=.219
    link(mix.outputs[2],bs.inputs["Base Color"])
    link(bs.outputs[0],out.inputs[0])
    scene=bpy.context.scene
    scene.objects["ko_pitch"].data.materials[0]=mat


def ends(palette):
    """Keep relative column coordinates across the sweep of each bank.
    Add animated physical rows at the foot of every stairway, in front of
    the detail sheet. Their heads pop up at different parts of the move."""
    shell=bpy.context.scene.objects["st_ko"].data
    uv=shell.uv_layers[0]
    for p in shell.polygons:
        m=shell.materials[p.material_index]
        if not m.name.startswith("ko_stand"):continue
        loop=list(p.loop_indices)
        for a,b in ((0,1),(3,2)):
            lower,upper=uv.data[loop[a]],uv.data[loop[b]]
            u=(upper.uv.x+lower.uv.x)*.5
            lower.uv.x=u
            upper.uv.x=u
    r=Random(4121)
    vs=[]
    fs=[]
    colours=[]
    mode=[]
    def quad(ids):fs.append(tuple(ids))
    for j in range(14):
        y=j*.714
        h=1.411+j*.469
        for i in range(-99,100):
            x=i*.597+.139*sin(j*2.13+i)+.099*sin(i*3.173)
            if min((x+.0)%10.61,10.61-x%10.61)<.636:continue
            if r.uniform(.0,1.)<.046:continue
            p=V((x,H.stand_xy(62.,44.,y,x,side=1),h))
            color=r.choice(palette)
            hair=r.choice(((.033,.017,.013),(.109,.073,.034),(.041,.026,.01)))
            face=r.choice(SKIN)
            t=r.uniform(.761,1.14)
            anim=r.randrange(4)
            start=len(vs)
            for k,(z,width,depth,col) in enumerate([(.0,.193,.144,color),(.407,.242,.167,color),
                     (.576,.184,.159,color),(.631,.09,.076,face),
                     (.757,.103,.119,face),(.841,.08,.091,hair)]):
                a=len(vs)
                for dx,dy in ((-1,-1),(1,-1),(1,1),(-1,1)):
                    vs.append(p+V((dx*width,dy*depth,z*t)))
                    colours.append((*col,1.))
                    mode.append((anim,min(1.,z*4),x))
                if k:
                    for t1 in range(4):
                        b=a+(t1+1)%4
                        quad((a-4+t1,b-4,b,a+t1))
            quad((a,a+1,a+2,a+3))
    m=M("8 Ends",(.17,.144,.129),rough=.691)
    nt=m.node_tree
    data=nt.nodes.new("ShaderNodeAttribute")
    data.attribute_name="bank"
    nt.links.new(data.outputs["Color"],nt.nodes["Principled BSDF"].inputs["Base Color"])
    spectators=H.mesh_from("8 Distant seats",vs,fs,m,True)
    attr=spectators.data.color_attributes.new("bank","FLOAT_COLOR","POINT")
    attr.data.foreach_set("color",np.asarray(colours,dtype="f").ravel())
    spectators.shape_key_add(name="Seated")
    for i in range(4):
        move=spectators.shape_key_add(name="Surge",from_mix=False)
        xyz=np.asarray(vs,dtype="f")
        phase,weight,pos=np.asarray(mode).T
        xyz[:,2]+=(phase==i)*weight*(.421+.12*np.sin(3.471*pos))
        move.data.foreach_set("co",xyz.ravel())
        key(move,"value",[(1,.0),(36+3*i,.0),(56+5*i,1.),(72+2*i,.311),(84+4*i,.946),
                         (99+3*i,.461),(116+4*i,1.),(132+i,.36),(149+2*i,.853)])



def rally(n):
    """Printed supporters' flags. Crease at the tie, falling fly on the
    downward stroke, and an amber football across the middle band."""
    mat=bpy.data.materials["ko_tricolour"]
    nt=mat.node_tree
    link=nt.links.new
    ux=nt.nodes.new("ShaderNodeSeparateXYZ")
    link(nt.nodes.new("ShaderNodeTexCoord").outputs["UV"],ux.inputs[0])
    op=lambda k,a,b=.0:H.math_node(nt,k,a,b)
    sq=lambda a:op("MULTIPLY",a,a)
    dx=op("MULTIPLY",1.5,op("SUBTRACT",ux.outputs[0],.5))
    dz=op("SUBTRACT",ux.outputs[1],.5)
    d=op("ADD",sq(dx),sq(dz))
    masks=[op("LESS_THAN",op("ABSOLUTE",op("SUBTRACT",d,.041)),.00271)]
    for i in range(6):
        t=tau*i/5.
        r=.153 if i<5 else .0
        r2=op("ADD",sq(op("SUBTRACT",dx,r*sin(t))),sq(op("SUBTRACT",dz,r*cos(t))))
        masks.append(op("LESS_THAN",r2,.002117 if i<5 else .003731))
    mask=masks.pop()
    for value in masks:
        mask=op("MAXIMUM",value,mask)
    bs=nt.nodes["Principled BSDF"]
    tint=nt.nodes.new("ShaderNodeMix")
    tint.data_type="RGBA"
    link(bs.inputs["Base Color"].links[0].from_socket,tint.inputs[6])
    tint.inputs[7].default_value=(.387,.181,.031,1.)
    link(mask,tint.inputs[0])
    link(tint.outputs[2],bs.inputs["Base Color"])
    for i in range(4):
        flag=bpy.context.scene.objects["flag_ko"+str(i)]
        flag.modifiers.clear()
        flag.shape_key_add(name="Still")
        for f in range(4,n+5,3):
            shape=flag.shape_key_add(name="Gust")
            for p in shape.data:
                u=p.co.x/1.8
                a=f*.331-8.147*u+.691*p.co.y+i*3.17
                p.co.z=u*(.164*sin(a)+.081*cos(a*2.13))
                p.co.y+=u*(.061*cos(a)-.099+.136*sin(f*.19+i*1.2))
                p.co.x-=u*(.131+.043*sin(a))
            key(shape,"value",[(f-3,.0),(f,1.),(f+3,.0)])
        H._interp(flag.data.shape_keys)

