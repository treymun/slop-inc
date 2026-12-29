"""Street disturbance. The lens comes up over a kitchen sill. Lights
on the opposite wall, a shutter coming down, two people running around
a car that has already gone up. The tape ends in the curtain.
"""
from modern8_bed import *


def prepare(tid,s):
    slate(s,"vhs","Across the sill as a storefront shutter slams. A man on the pavement throws a bottle. A shower of sparks sends the camera back into the room.",
       [(1,"car fire under crowd noise and footsteps"),(9,"window catches on frame"),
        (20,"metal shutter runs in tracks"),(37,"metal stops with a long rattle"),
        (48,"feet rush across papers, a woman's short cry"),
        (65,"passing siren doppler"),(78,"male voice in doorway"),
        (94,"small glass clink"),(105,"sneaker squeak against brick"),
        (114,"short hard shout as hand opens"),(131,"glass explodes on street"),
        (133,"flare and sharp intake of breath"),(142,"yelping alarm"),
        (154,"debris rattles the window"),(160,"camera wrenched backwards"),
        (166,"heavy knock and plant falls"),(172,"curtain drags across recorder")])
    s.update(fx={},props={},ambient_scale=.124,light_scale=.467,
         set_opts=dict(crowd=True,burning=(-1.941,.531),burning_yaw=71,bin=(-4.713,-1.267),
         cars=[(-9.4,-2.15,0,(.12,.18,.23)),(-5.1,2.12,180,(.47,.42,.36)),
               (13.5,2.2,180,(.39,.08,.047)),(-16.,2.2,180,(.24,.31,.17))],
         beacon_e=833.,sodium_e=1597.,beacon_period=17,facade_emit=.081))
    s["scan8"].update(grab=160,wear=1.166,pickup=1.142,strain=165,loss=173)
    s["extras"]=[s["extras"][j]for j in (5,2)]
    b,c=s["extras"]
    for a in (s,b,c):
        for k in ("coat","reach","trousers","path","inplace"):a.pop(k,None)
    s.update(pos=(2.497,3.918,.14),yaw=33,inplace=1.)
    act(s,9,"fear",[(1,.161),(44,.214),(66,.397),(78,.713),(97,.361),(113,.987),
        (118,.373),(130,.224),(141,.749),(158,.513)],
        [(1,-.677,.0),(71,.297,-.473),(112,.376,-.227),(141,.649,-.213)],
        cut="short04",shirt="midnight",tuck=True,dart=True,tie=False,lived=True,
        gripR=[(1,.78),(75,.786),(99,.813),(112,.814),(113,.72),(114,.337),(115,.017),(128,.197),(148,.316)],
        blink=[19,49,83,103,117,129,134,145,151])
    pose(s,"Head","y",[(1,-9),(47,28),(73,-28),(106,19),(111,3),(129,18),(138,-23),(149,-41)])
    pose(s,"Head","x",[(1,-11),(84,3),(105,-12),(119,63),(130,28),(144,19),(166,-4)])
    pose(s,"Spine01","z",[(1,4),(66,6),(86,-4),(105,47),(116,-29),(123,-17),(147,11)])
    pose(s,"Spine02","x",[(1,4),(75,8),(94,4),(106,-21),(112,-6),(116,27),(124,31),
          (138,1),(156,11)])
    b.update(pos=(-7.161,-2.374,.0),yaw=90)
    c.update(pos=(10.471,2.111,.0),yaw=-90)
    act(b,8,"terror",[(1,.37),(45,.87),(67,.641),(84,.313),(135,.621)],
        [(1,.39,.041),(57,-.476,.182),(87,-.091,.073)],
        cut="ponytail01",outfit="zipper",dye=3,lod="support")
    act(c,1,"fear",[(1,.16),(69,.14),(136,.811),(151,.389)],
        [(1,.345,-.246),(113,.717,.027),(136,.117,.079)],
        cut="short02",shirt="overtime",lived=True,tuck=True,lod="support")
    pose(b,"Head","z",[(1,2),(44,8),(57,-9),(68,4)])
    pose(c,"Head","y",[(1,4),(94,-13),(121,-27),(138,36),(160,49)])
    mark(s,[(1,(-.061,-5.467,8.386),(-.188,-4.849,7.763)),
          (10,(-.04,-5.394,8.644),(-.946,-2.783,4.019)),
          (19,(-.123,-5.246,8.911),(-2.161,.227,.467)),
          (36,(-.169,-5.177,8.971),(-1.813,1.713,1.279)),
          (54,(-.081,-5.113,8.884),(-1.666,.207,.794)),
          (72,(.057,-5.164,8.947),(.516,.24,1.13)),
          (85,(.11,-5.199,9.007),(1.441,2.246,1.117)),
          (94,(.097,-5.11,8.877),(2.361,3.573,1.084)),
          (107,(.129,-5.069,8.942),(2.771,3.436,1.379)),
          (115,(.217,-5.107,8.929),(2.841,3.133,1.193)),
          (126,(.241,-5.073,8.94),(3.533,1.911,1.047)),
          (133,(.261,-5.113,8.937),(3.761,.463,.443)),
          (143,(.18,-5.109,8.896),(3.393,.894,1.114)),
          (154,(.227,-5.131,8.891),(3.94,.373,.486)),
          (160,(.14,-5.298,8.712),(2.669,-1.617,3.717)),
          (165,(-.043,-5.627,8.419),(.459,-4.933,7.671)),
          (169,(-.117,-5.884,8.174),(.321,-5.313,7.946)),
          (174,(-.217,-6.039,7.996),(-.521,-5.633,7.861)),
          (180,(-.413,-6.239,7.784),(-.893,-5.68,7.708))],
        [(1,23),(24,32),(52,39),(76,31),(89,42),(102,68),(114,63),
         (124,53),(131,39),(144,33),(154,31),(168,22),(177,21)],.0121,2.19,397)


def sill():
    hide("ev_curt","ev_plant","ev_leaf","ev_shopq","ev_binsmoke","ev_smoke","ev_carsmoke",
       "ev_carfire","ev_binfire","ev_ember2","ev_paper")
    dust=M("8 Sash",(.381,.354,.266),rough=.816)
    painted=M("8 Landlord",(.261,.143,.091),rough=.569)
    dark=rubber()
    tin=steel()
    for i in (-1,1):
        box("8 Sill",(.981,.183,.081),(.313*i,-5.322,7.948),dust,.007)
        wire("8 Track",[(i*.707,-5.31,7.936),(i*.707,-5.194,8.087),
              (i*.707,-5.194,9.142)],.014,tin)
    box("8 Sill",(.103,.071,.014),(-.273,-5.311,8.0),tin,.003)
    ring("8 Latch",(-.273,-5.341,8.037),.034,.007,dark,V((0.,1.,.0)))
    wine=W.cloth("8 Drape",(.057,.009,.019),(.146,.037,.043),thread=.0041)
    lace=W.cloth("8 Embroidery",(.324,.194,.097),thread=.007)
    def wave(u,v,t):
        flap=sin(u*7.347+v*3.261+t)
        r=.239*v**1.6
        return (-1.093+.561*u+r*cos(8*u+2.*v+t),-5.357-.081*cos(36*u+1.41*v)
              -.317*v*v-.127*flap,9.486-2.446*v+.033*flap)
    curtain=profile("Curtain",wine,lambda u,v:wave(u,v,0.),66,24,None,.004)
    curtain.data.materials.append(lace)
    for p in curtain.data.polygons:
        if p.index%66 in (51,56,61):p.material_index=1
    curtain.shape_key_add(name="Still")
    for i,t in enumerate((1.,2.,2.8,4.7)):
        shape=curtain.shape_key_add(name="Rush")
        for j,pt in enumerate(shape.data):
            row,col=divmod(j,67)
            pt.co=wave(col/66,row/24,t)
        f=[17,136,164,176][i]
        key(shape,"value",[(f-12,.0),(f,1.),(f+11,.0)])
    # A rosemary pot teeters; one dry twig breaks off as the operator
    # drags the recorder away from the sill.
    pot=empty("8 Pot")
    clay=M("8 Clay",(.351,.117,.044),rough=.717)
    rod("8 Ceramic",(.0,.0,.0),(.0,.0,.146),.071,clay,24,.089,pot)
    ring("8 Lip",(.0,.0,.144),.087,.009,clay,parent=pot)
    rod("8 Soil",(.0,.0,.141),(.0,.0,.149),.081,dark,18,parent=pot)
    for j in range(12):
        t=j*2.74
        end=V((.11*cos(t),.11*sin(t),.207+.104*abs(cos(7*t))))
        wire("8 Rosemary",[(.0,.0,.132),tuple(end*.31+U*.117),tuple(end)],.0041,painted,pot)
        for k in range(3):
            ob=sphere("8 Leaf",tuple(end-U*.021*k),.021,painted,(.516,1.816,.207),pot)
            ob.rotation_euler=(.217*k,-.482*cos(t),t+k*.671)
    poses=[(1,(.513,-5.34,7.989),.0),(155,(.513,-5.34,7.989),.0),
      (162,(.501,-5.356,7.99),.017),(166,(.487,-5.419,8.041),.77),
      (169,(.434,-5.584,8.023),1.36),(173,(.38,-5.676,7.876),1.73),
      (180,(.364,-5.76,7.316),2.411)]
    key(pot,"location",[(f,p)for f,p,_ in poses])
    key(pot,"rotation_euler",[(f,(r,-.37*r,.191*r))for f,p,r in poses])


def shutter():
    ink=M("8 Sign",(.031,.046,.051),rough=.574)
    white=M("8 Shop",(.73,.657,.421),emit=(.813,.681,.311),emit_strength=.741)
    steel_m=M("8 Corrugation",(.187,.181,.157),metal=.516,rough=.563)
    dark=M("8 Shade",(.031,.057,.077),rough=.241,metal=.341)
    brass=M("8 Bronze",(.324,.161,.036),metal=.37)
    shop=M("8 Lamp",(.319,.167,.049),emit=(1.,.423,.031),emit_strength=1.617)
    for i,(x,name,colour) in enumerate([(-8.614,"MARKET",(.057,.119,.034)),(-4.41,"DRUGS",(.046,.073,.149)),
         (-.211,"GROCER",(.177,.027,.017)),(3.971,"T V   /   V I D E O",(.026,.049,.144)),
         (8.119,"CHEMIST",(.073,.147,.061))]):
        board=M("8 Sign "+name,colour,rough=.747)
        box("8 Sign",(4.174,.38,.51),(x,4.713,2.847),board,.01)
        print_on("8 Caption",name,(x,4.513,2.848),.358 if i!=3 else .297,white)
        box("8 Store",(4.03,.11,2.413),(x,4.891,1.332),ink,.008)
        for k in range(4):
            box("8 Window",(.911,.077,2.217),(x-1.44+.963*k,4.794,1.371),dark,.004)
        for j in range(2):
            box("8 Track",(.147,.217,2.446),(x+(-1)**j*1.946,4.71,1.344),steel_m)
        shutter=empty("8 Shutter",(x,4.691,1.376))
        for j in range(24):
            box("8 Roll",(3.799,.067,.104),(.0,.0,-1.117+.101*j),steel_m,.019,(3,0,0),shutter)
        box("8 Foot",(3.831,.079,.141),(.0,.0,-1.166),brass,.012,parent=shutter)
        if i==2:
            key(shutter,"location",[(1,(x,4.69,2.58)),(19,(x,4.69,2.58)),(24,(x,4.69,2.43)),
                   (37,(x,4.69,1.361)),(39,(x,4.69,1.389)),(42,(x,4.69,1.372))])
            box("8 Inset",(3.617,.016,.671),(x,4.73,.819),shop,.0)
            glow(shop,[(1,1.31),(26,1.47),(38,.071)])
            bounce((x,4.291,.84),(x,2.971,.0),(1.,.416,.061),
              [(1,54.),(23,57.),(37,2.),(42,.0)],.947)
        for j in range(3):
            box("8 Bay",(.831,.216,.104),(x+.913*(j-1),4.447,3.126),ink,.007)
    rng=Random(722)
    paper=cotton("Receipts")
    for j in range(28):
        x=rng.uniform(-4.4,7.31)
        y=rng.uniform(-2.71,1.971)
        ob=box("8 Newsprint",(.171,.31,.005),(x,y,.008),paper,0.,(0.,.0,33*j))
        f=29+j*4
        if j%2==0:
            key(ob,"location",[(1,(x,y,.009)),(f,(x,y,.009)),(f+15,(x+.277,y-.398,1.005)),
                 (f+36,(x+1.51,y+.21,1.71)),(f+71,(x+3.84,y+.49,.015))])
            key(ob,"rotation_euler",[(1,(.0,.0,.71*j)),(f,(.0,.0,.71*j)),
               (f+26,(4.641,.867,1.917)),(f+45,(7.19,1.179,.337)),(f+71,(9.421,.031,1.671))])



def combustion(name,p,w,d,h,count,seed):
    """Curled sheets of flame, rising out of the wreck rather than
    facing the lens. Ascending eddies curl up the edges and detach."""
    m,g,out=H.node_mat("8 "+name,"BLENDED")
    m.use_backface_culling=True
    new=g.nodes.new
    link=g.links.new
    opt=lambda kind,a,b:H.math_node(g,kind,a,b)
    src=new("ShaderNodeTexCoord").outputs["Generated"]
    age=new("ShaderNodeSeparateXYZ")
    link(src,age.inputs[0])
    offset=new("ShaderNodeCombineXYZ")
    for j,k in enumerate((-.021,.013,-.065)):
        link(H.time_node(g,k),offset.inputs[j])
    plus=new("ShaderNodeVectorMath")
    plus.operation="ADD"
    link(src,plus.inputs[0])
    link(offset.outputs[0],plus.inputs[1])
    scaled=new("ShaderNodeVectorMath")
    scaled.operation="MULTIPLY"
    link(plus.outputs[0],scaled.inputs[0])
    scaled.inputs[1].default_value=(5.3,4.1,2.47)
    gas=new("ShaderNodeTexNoise")
    link(scaled.outputs[0],gas.inputs[0])
    for slot,val in (("Scale",1.),("Roughness",.562),("Detail",3.),("Distortion",.411)):
        gas.inputs[slot].default_value=val
    t=opt("SUBTRACT",gas.outputs[0],opt("MULTIPLY",age.outputs[2],.461))
    color=H.ramp_node(g,t,[(.07,(.083,.001,.001)),(.229,(.389,.039,.001)),(.31,(.731,.146,.001)),
         (.353,(1.,.263,.007)),(.431,(1.,.417,.031)),(.53,(1.,.687,.146))])
    emission=new("ShaderNodeEmission")
    link(color.outputs[0],emission.inputs[0])
    emission.inputs[1].default_value=3.146
    mix=new("ShaderNodeMixShader")
    link(opt("MULTIPLY",opt("SUBTRACT",t,.201),4.87),mix.inputs[0])
    link(new("ShaderNodeBsdfTransparent").outputs[0],mix.inputs[1])
    link(emission.outputs[0],mix.inputs[2])
    link(mix.outputs[0],out.inputs["Surface"])
    rng=Random(seed)
    points=[]
    faces=[]
    for i in range(count):
        x,y=rng.uniform(-.5,.5)*w,rng.uniform(-.5,.5)*d
        r=rng.uniform(.048,.114)*w
        lift=rng.uniform(.44,1.21)
        base=len(points)
        for j in range(12):
            z=j/11.
            for k in range(9):
                t=k*tau/9
                s=r*(1.-.871*z)*rng.uniform(.86,1.113)
                points.append((x+s*cos(t)+w*(.231*z*z+.064*cos(.58*j+i)),
                    y+s*sin(t)+d*.137*sin(i+.66*j),z*h*lift+rng.uniform(-.031,.031)*h))
                if j:
                    q=base+9*(j-1)
                    a=q+k
                    b=q+(k+1)%9
                    faces.append((a,b,b+9,a+9))
    torch=H.mesh_from("8 "+name,points,faces,m,True)
    H.no_shadow(torch)
    torch.location=p
    # Deform the tongue itself, separately from the rising fuel pattern.
    # A long eddy pulls each tip out before a shorter tongue succeeds it.
    import numpy as np
    base=np.asarray(points,dtype="f")
    age=np.maximum(.0,base[:,2]/h)
    phase=np.floor(np.arange(len(points))/108)*.719
    torch.shape_key_add(name="Still")
    for f in range(4,184,3):
        k=torch.shape_key_add(name=str(f),from_mix=False)
        warm=base.copy()
        warm[:,0]+=.159*w*age*np.cos(phase+.27*f-6.1*age)
        warm[:,1]+=.121*d*age*np.sin(.467*phase+.319*f-8.47*age)
        warm[:,2]+=.161*h*age*np.cos(2.619*phase+.47*f)
        k.data.foreach_set("co",warm.ravel())
        key(k,"value",[(f-3,.0),(f,1.),(f+3,.0)])
    H._interp(torch.data.shape_keys,"LINEAR")


def direct(tid,s,scene,actors,n):
    from modern8_bridge import soot
    sill()
    shutter()
    combustion("Bonnet",(-2.853,.921,.481),1.357,1.041,3.714,28,149)
    combustion("Seats",(-1.73,.534,.347),1.81,1.247,3.074,24,276)
    combustion("Bin",(-4.685,-1.251,.037),.781,.364,1.476,16,199)
    H.volume_range(15.,2.,"4",45)
    scene.eevee.use_volume_custom_range=True
    soot("Riot",(-1.94,.54,.894),6.881,8.4,.714,1.216,heat=2.417,rate=.023,density=2.21)
    flame=soot("Side",(-3.01,.376,.317),2.239,3.811,.31,2.817,heat=3.41,rate=.041)
    flash=soot("Debris",(3.96,.491,.02),4.56,5.31,.241,.716,heat=2.873,rate=.024,density=1.657)
    key(flash,"hide_render",[(1,True),(130,True),(131,False)])
    p=flash.location.copy()
    key(flash,"scale",[(f,(r,r,h))for f,r,h in
        ((131,.171,.036),(135,1.287,.91),(144,1.141,1.137),(154,.94,.93),(175,.627,1.116))])
    key(flash,"location",[(f,(p.x,p.y,.02+2.28*h))for f,h in
        ((131,.036),(135,.91),(144,1.137),(154,.93),(175,1.116))])
    spark=M("8 Spark",(.881,.36,.041),emit=(1.,.33,.011),emit_strength=6.3)
    rng=Random(1437)
    for i in range(146):
        if i<80:
            f=rng.randrange(1,121)
            x,y,z=-2.+rng.uniform(-1.16,1.16),.44,1.18
            sx,sy,sz=rng.uniform(.14,1.1),rng.uniform(-.8,.8),rng.uniform(1.86,4.41)
            t=rng.randrange(14,49)
        else:
            f=rng.randrange(131,136)
            x,y,z=3.966,.491,.031
            sx,sy,sz=rng.uniform(-1.9,1.9),rng.uniform(-1.4,1.4),rng.uniform(.47,2.7)
            t=rng.randrange(7,18)
        ob=rod("8 Spark",(.0,.0,.0),(.0,.0,.063),.011,spark,5)
        key(ob,"location",[(f,(x,y,z)),(f+t//2,(x+.51*sx,y+.47*sy,z+.613*sz)),
                    (f+t,(x+sx,y+sy,z+sz))])
        ob.rotation_euler=V((sx,sy,sz)).to_track_quat("Z","Y").to_euler()
        key(ob,"hide_render",[(f-1,True),(f,False),(f+t,True)])
    # Two alternating colours continue to sweep after the camera dips.
    for j,col in enumerate(((.121,.29,1.),(1.,.257,.046))):
        bounce((.39,-4.571,7.343),(.191,-5.721,8.117),col,
            [(f,(.4+max(0.,cos(f*.39+pi*j))**2)*3.8)for f in range(1,181,2)],.717)
    bounce((3.951,.471,.846),(3.741,2.761,.196),(1.,.247,.029),[(1,.0),(130,.0),
        (131,469.),(136,397.),(143,97.),(151,177.),(162,61.)],.717,True)
    bounce((-.31,-5.998,8.281),(.32,-5.33,8.045),(.71,.381,.133),
            [(1,7.31),(154,8.471),(165,9.09),(178,7.31)],.374)
    bounce((.494,-5.847,9.038),(.343,-5.387,7.976),(.367,.583,.911),
            [(1,14.1),(153,11.7),(165,21.1),(172,9.773),(179,15.071)],.411)
    bounce((1.449,1.619,4.331),(2.45,3.81,1.143),(.39,.641,.89),54.,1.536,True)
    exposure(scene,[(1,.116),(9,.048),(22,-.61),(47,-.681),(76,-.311),(94,.038),
      (123,-.157),(135,-.587),(144,-.614),(154,-.344),(165,.01),(172,.471),(180,.531)])
    focus(scene,[(1,.641),(9,2.1),(16,9.87),(31,10.61),(67,9.93),
       (94,11.417),(116,11.496),(132,10.43),(145,10.174),(161,7.24),
       (166,1.61),(169,.681),(180,.589)],4.38)


def postcast(tid,s,scene,actors,n):
    a=actors["patient"]
    collar_fit(a,-.005)
    collar_fit(actors["extra0"],.102)
    collar_fit(actors["extra1"],-.005)
    from modern8_contact import plant,ease_stride
    # Offset steps on opposite pavements. Neither action finishes on its
    # starting support leg, so the return swing must be carried across.
    for name,marks in [("extra0",range(21,162,20)),("extra1",(28,54,80,106,133,159))]:
        ease_stride(actors[name],scene,[(f-4,f+4) for f in marks])
    path=[(1,(2.706,3.716,1.091),.41),(83,(2.57,3.663,1.043),.84),
        (92,(2.174,3.444,1.257),1.),(97,(1.916,3.78,1.592),1.),
        (102,(2.124,4.17,1.911),1.),
        (106,(2.217,4.221,1.933),1.),(110,(2.427,3.915,1.902),1.),
        (112,(2.511,3.819,1.854),1.),(113,(2.576,3.662,1.827),1.),
        (114,(2.608,3.465,1.811),1.),(119,(2.871,3.296,1.117),1.),
        (127,(2.503,3.459,.97),.769),(151,(2.31,3.7,1.013),.224)]
    plant(a,"Right",path,[(1,(2.169,3.687,1.139)),(85,(2.246,3.834,1.118)),
       (105,(1.933,3.871,1.518)),(112,(2.211,3.381,1.741)),(117,(2.574,3.211,1.417)),
       (132,(2.157,3.504,1.118))])
    glass=M("8 Bottle",(.19,.263,.117),rough=.131,metal=.201)
    paper=M("8 Label",(.739,.64,.487),emit=(.487,.421,.216),emit_strength=.337)
    ob=empty("8 Bottle")
    # Broad base, tapered shoulders and a narrow glass collar. The thumb
    # and two fingers hold the neck. The heavy base stays outside the fist.
    rod("8 Neck",(.0,.0,.051),(.0,.0,.155),.016,glass,18,.013,ob)
    rod("8 Shoulder",(.0,.0,.025),(.0,.0,.052),.043,glass,18,.016,ob)
    rod("8 Bottle",(.0,.0,-.117),(.0,.0,.026),.043,glass,18,parent=ob)
    rod("8 Label",(.0,.0,-.091),(.0,.0,-.02),.045,paper,18,parent=ob)
    # The elbow passes the throwing plane. Keep the grip rolling forward
    # through that instant instead of inheriting a pole-vector reversal.
    from modern8_watch import align
    free=glove_space(a)
    def orient(x,y):
        x=V(x).normalized()
        z=x.cross(V(y)).normalized()
        return Matrix((x,z.cross(x),z)).transposed().to_quaternion()
    sweep=[(79,free[78].to_quaternion()),
           (91,orient((.01,-.96,-.073),(-.53,-.04,.89))),
           (95,orient((-.27,-.74,.67),(-.88,.09,.18))),
           (98,orient((-.208,-.14,.94),(-.9,-.454,-.177))),
           (104,orient((.02,.544,.86),(-.86,-.614,.17))),
           (109,orient((.238,.533,.811),(-.31,-.93,.163))),
           (112,orient((.72,.211,.597),(.01,-.961,.216))),
           (114,orient((.822,-.497,.21),(.06,-.92,-.31))),
           (118,orient((.52,-.489,-.711),(.63,.77,-.33))),
           (124,free[123].to_quaternion())]
    def carry(f):
        for (lo,start),(hi,end) in zip(sweep,sweep[1:]):
            if lo<=f<=hi:return start.slerp(end,(f-lo)/(hi-lo))
        return free[f-1].to_quaternion()
    grip=align(a,"Right",carry)
    axis=V((.04,1.,-.05)).normalized()
    seat=V((.100,0.,-.044))+axis*.117
    neck=U.rotation_difference(-axis)
    ob.rotation_mode="QUATERNION"
    for i,g in enumerate(grip[:114]):
        ob.location=g@(seat+(V((.018,0.,-.019)) if i==113 else V()))
        q=g.to_quaternion()@neck
        if q.dot(ob.rotation_quaternion)<0.:q.negate()
        ob.rotation_quaternion=q
        ob.keyframe_insert("location",frame=i+1)
        ob.keyframe_insert("rotation_quaternion",frame=i+1)
    origin=ob.location.copy()
    r=ob.rotation_quaternion.copy()
    for f in range(115,132):
        t=(f-114)/17.
        ob.location=origin.lerp(V((3.963,.487,.09)),t)+U*(4.905*(17./30.)**2*t*(1.-t))
        ob.rotation_quaternion=Quaternion((-.947,.13,.297),6.24*t)@r
        ob.keyframe_insert("location",frame=f)
        ob.keyframe_insert("rotation_quaternion",frame=f)
    key(ob,"scale",[(130,(1.,1.,1.)),(131,(.001,.001,.001))])

