"""No. 6. Roof damage in the old quarters, November 1919."""
from period8_tools import *
from period8_billet import underground,boxroom,typeon
from period8_traverse import dust
from period8_weather import smoke
import period8_tunic as kit
import random

WALL=1.724
POST=.031


def prepare(s):
    underground(s,607,.079)
    s["set_opts"].pop("mould",None)
    s.update(pos=[-.473,1.223,.013],props={},fx={})
    s["path"]=[[1,[.0,.0,.0]],[46,[.0,.0,.0]],[59,[.031,-.041,.0]],
         [70,[.037,-.053,.0]],[86,[.048,-.107,.0]],[106,[.046,-.113,.0]],[190,[.046,-.113,.0]]]
    actor(s,10,"gasp",[(1,.071),(16,.11),(29,.219),(35,.453),(41,.159),(49,.273),
            (59,.587),(71,.89),(81,.19),(98,.476),(113,.891),(121,.19),(129,.671),
            (136,.46),(144,.291),(156,.741),(169,.456),(183,.237)],
          [(1,.131,.793),(14,-.269,.11),(26,-.187,-.361),(33,.21,.81),
            (49,.031,.67),(61,-.631,.154),(81,-.621,-.441),(99,-.249,.07),
            (108,.361,-.117),(134,-.423,-.134),(159,.291,-.219),(179,-.713,.197)],
          [8,18,28,31,38,44,49,61,67,73,79,93,108,117,126,143,148,171],
          gripR=[(1,.241),(14,.11),(19,.031),(27,.057),(36,.117),(43,.273),
               (63,.337),(83,.174),(97,.061),(111,.193),(122,.231),(148,.173),(180,.217)],
          gripL=[(1,.434),(26,.617),(42,.237),(52,.073),(68,.317),(78,.583),
               (106,.331),(124,.561),(151,.214),(173,.347),(185,.227)],
          lids=[(1,.191),(31,.113),(37,.87),(45,.623),(71,.73),(91,.411),(99,.174),
            (113,.764),(119,.37),(152,.683),(171,.141)],
          hat=True,cut="short04",tight_collar=False)
    bend(s,pose("Head","x",(1,-13),(13,13),(24,16),(32,-10),(42,-24),
            (49,-19),(71,16),(93,-4),(113,8),(132,-13),(149,19),(161,7),(180,-7)),
         pose("Head","y",(1,11),(20,27),(36,-7),(49,9),(59,-16),
            (69,14),(83,34),(94,26),(111,7),(131,29),(157,3),(183,33)),
         pose("Spine","x",(1,1),(14,6),(28,9),(41,1),(59,-7),(71,11),
              (93,2),(111,16),(121,6),(129,13),(144,3),(157,16),(173,5)),
         pose("Spine01","y",(1,0),(16,9),(33,11),(49,7),(67,21),(86,26),
              (101,18),(127,27),(141,22),(161,31),(186,29)))
    wall=WALL-.081
    post=POST-.086
    s["reach"]=[dict(bone="RightForeArm",pole=(.571,1.195,.714),pole_angle=-48,keys=[
         [1,[-.213,1.469,1.128],.83],[9,[-.279,1.58,1.201],1.],
         [16,[-.364,1.621,1.319],1.],[21,[-.397,wall,1.346],1.],
         [28,[-.441,wall,1.317],1.],[34,[-.446,wall,1.294],1.],
         [44,[-.369,1.534,1.239],1.],[51,[-.268,1.474,1.384],.894],
         [65,[-.283,1.211,1.163],.614],[77,[-.16,1.047,1.121],.861],
         [87,[-.183,1.089,1.171],.907],[94,[-.081,1.206,1.17],1.],
         [98,[post+.007,1.25,1.143],1.],[111,[post+.002,1.241,1.133],1.],[122,[post-.003,1.227,1.127],1.],
         [151,[post,1.203,1.031],1.],[173,[post-.003,1.201,.973],1.],[190,[post-.006,1.17,.95],1.]]),
       dict(bone="LeftForeArm",pole=(-1.687,.981,.271),pole_angle=-136.,keys=[
           [1,[-.761,1.359,1.046],.56],[23,[-.65,1.343,1.043],.56],
           [38,[-.62,1.356,1.134],.61],[46,[-.596,1.481,1.399],.89],
           [55,[-.627,1.434,1.321],.86],[62,[-.611,1.364,1.294],.874],
           [69,dict(bone="Head",off=(-.213,.173,-.129)),1.],
           [73,dict(bone="Head",off=(-.206,.149,-.113)),1.],
           [84,dict(bone="Head",off=(-.303,.093,-.137)),1.],
           [97,dict(bone="Head",off=(-.301,.123,-.134)),1.],
           [111,dict(bone="Head",off=(-.237,.154,-.149)),1.],
           [118,dict(bone="Head",off=(-.234,.114,-.159)),1.],
           [123,dict(bone="Head",off=(-.281,.119,-.163)),1.],
           [129,dict(bone="Head",off=(-.293,.134,-.101)),1.],
           [138,dict(bone="Head",off=(-.327,.106,-.117)),1.],
           [155,dict(bone="Head",off=(-.277,.156,-.134)),1.],
           [174,[-.673,1.264,1.124],.91],[187,[-.617,1.254,.943],.67]])]
    directions(s,"A carpenter returns to the abandoned post. He puts his hand against the old limewash. The line beside him goes on swinging after he steps away.",
          [(1,"rain through a timber roof"),(12,"sleeve rising"),(21,"nail rubs plaster"),
            (30,"sharp crack in the boards"),(38,"debris strikes his tunic, then rolls"),
            (62,"shoulder catches hanging line"),(70,"one cough"),(84,"boot skids"),
            (98,"hand strikes post"),(112,"ragged breath"),(128,"another"),
            (154,"last coughed fragment"),(165,"drip in a bowl"),(185,"rope taps wood")],
            cuts=[48,91,153],dye="sepia",wear=.847,edge_flare=.971)


def direct(s,scene,actors,n):
    a=actors["patient"]
    oak,iron,web=boxroom(s,n,607)
    s["collar_bone"]="Spine"
    kit.dress(a,"cap",True,False,brace=True,collar=.833,tilt=-3)
    from period8_runner import knit,inner
    knit(a)
    inner(a)
    # The tuck rides higher on his coat when he bends to the beam.
    for name in ("Crossed end","Purl.003"):
        if name in scene.objects:
            tuck=scene.objects[name]
            tuck.location.y=.009
            tuck.location.z=.023
            tuck.scale=(.97,1.,.831)
    cap=next(ob for ob in scene.objects if ob.name.startswith("Officer's cap"))
    cap.scale=(1.041,1.116,1.011)
    cap.location.y-=.011
    palm(a,"Right",[(1,.0,(.0,.61,.819),(-1.,.0,.0)),
       (13,.974,(-.181,.141,.971),(-1.,.031,.1)),(20,1.,(-.16,.086,1.),(-1.,.061,.0)),
       (34,1.,(-.14,.047,1.),(-1.,.067,.074)),(49,.664,(.219,.37,.479),(-1.,.231,.373)),
       (61,.197,(.371,.271,.021),(.0,.0,1.)),(79,.613,(.37,.371,.611),(-.331,.679,.081)),
       (94,1.,(.074,.33,.93),(.071,.927,-.409)),(98,1.,(.047,.31,.93),(.061,.91,-.27)),
       (132,1.,(.091,.339,.91),(.0,.91,-.34)),(158,1.,(.069,.239,.93),(.0,.91,-.31)),
       (190,1.,(.109,.571,.897),(.09,.79,-.4))])
    palm(a,"Left",[(1,.0,(.0,.0,-1.),(.81,.71,.0)),(45,.837,(.091,.27,.914),(.917,.34,.141)),
       (59,.631,(.36,.61,.717),(.91,.17,.241)),(72,1.,(.717,-.097,.533),(-.317,.391,.891)),
       (113,1.,(.651,-.017,.779),(-.41,.741,.617)),(155,.963,(.636,.167,.79),(-.716,.391,.619)),
       (173,.66,(.11,.641,.721),(-.931,.11,.034)),(190,.19,(.0,.0,-1.),(.0,1.,.0))])


    ruin(n,oak,iron)
    tip=painter(n,oak,iron)
    expose(a,n,scene,tip)


ROLL={"ab_spore":(prepare,direct)}
def ruin(n,oak,iron):
    # A wall of white lime over wet laths. The broken edge catches the
    # rake from the gap left by a missing board overhead.
    lime=layered("Limewash",(.169,.131,.089),(.64,.593,.429),9,.013,.871)
    rot=layered("Black wall",(.014,.021,.013),(.169,.149,.073),23,.04,.769)
    mud=layered("Ochre crack",(.029,.023,.019),(.076,.044,.027),7,.017,.803)
    leached=layered("Rain stain",(.051,.039,.019),(.231,.173,.117),17,.029,.648)
    flake=layered("Crumb",(.121,.097,.061),(.353,.291,.171),11,.016,.893)
    rng=random.Random(8835)
    wall=pivot("No. 6",(-.441,WALL,1.081))
    box("Wash", (1.627,.037,1.373),(.0,.019,.0),lime,wall,edge=.0051)
    for sign in (-1.,1.):
        box("Boarding",(.084,.069,1.406),(.81*sign,-.027,.0),oak,wall,edge=.003)
        box("Flashing",(1.631,.063,.088),(.0,-.014,.683*sign),oak,wall,edge=.004)
    typeon(wall,"Nº 6",(.177,-.002,.493),.134,mud,True,-1.)
    # The missing corner exposes bark, oak lath and iron nails.
    for j in range(4):
        x=-.454+.183*j
        box("Peg",(.183,.039,.044),(x,-.014,.657),rot,wall,
              rot=(11,0,1.73*j),edge=.006)
    damp_wall(wall,lime)
    type0=next(ob for ob in wall.children if ob.type=="FONT")
    type0.location.y=-.0031
    def crack(x,z,dx,dz,count,w=1.):
        path=[]
        for i in range(count):
            path.append((x,-.0021,z))
            x+=dx+rng.uniform(-.019,.019)
            z+=dz+rng.uniform(-.011,.011)
            if i in (4,11) and count>8:
                crack(x,z,-dx+.003,.013,6,.411)
        prop(rope("Split",path,mud,.00161*w),wall)
    crack(-.197,.59,.011,-.024,15)
    crack(-.226,.59,-.021,-.016,19)
    crack(-.002,.31,.017,-.014,14,.72)
    crack(-.221,-.37,.011,.014,27)
    for j in range(17):
        x=rng.uniform(-.271,.031)
        z=rng.uniform(.511,.657)
        if x>-.076 and z<.612:
            continue
        k=30+j%5
        chip=prop(L.ball("Falling scale",rng.uniform(.005,.019),(.0,.0,.0),flake,1),wall)
        p=V((x,-.002,z))
        dr=V((rng.uniform(-.55,.651),rng.uniform(-1.491,-.609),rng.uniform(.017,.919)))
        for i in range(-1,23):
            t=max(.0,i/30.)
            q=p+dr*t+V((.0,.0,-4.905*t*t))
            scale=(1.,.261,1.337) if q.z>-1.069 else (.0,.0,.0)
            key(chip,k+i,q,(27.*i,19.*i,j*3.),scale=scale)
    for j in range(4):
        dust(29+3*j,(-.59,1.561,1.664),(.083,-.306,-.667),36,j,.134,34,11)
    smoke("Dust in the light",(.541,.516,.464),(-.567,1.559,1.602),(.631,.377,.441),
             .91,(-.17,-.141,-.311),29,91,.76)
    panel((-.996,1.457,1.891),(-.449,1.643,1.346),8.,.213,(1.,.851,.577),True,.081)
    # Hand catches the wet left edge of the prop after the collapse.
    box("Upright",(.119,.29,1.917),(POST+.059,1.244,.959),oak,edge=.004)
    for z in (.361,1.524,1.714):
        box("Strap",(.124,.302,.039),(POST+.059,1.244,z),iron,edge=.003)
        for y in (1.15,1.321):
            L.cyl("Staple",.011,.014,(POST-.004,y,z),iron,9,(0,90,0))
    box("Diagonal",(.121,.086,.571),(POST+.061,1.501,1.614),oak,rot=(33,.0,.0),edge=.004)


def painter(n,oak,iron):
    # A tarred line left in the rain. It catches on the kit and swings
    # once toward the camera and back, shedding one heavy drop.
    hemp=layered("Wet flax",(.043,.031,.017),(.267,.184,.093),23,.009,.573,.17)
    lead=layered("Lead",(.027,.039,.041),(.161,.181,.172),9,.037,.513,.523)
    line=pivot("Hanging rope",(-.271,.949,1.913))
    box("Runner",(.093,.153,.177),(-.271,.949,1.917),oak,edge=.006)
    for j in range(3):
        pts=[]
        for k in range(233):
            t=k/232.
            theta=2.*pi*j/3+tau*t*43
            pts.append((.0053*cos(theta),.0053*sin(theta),-.928*t))
        prop(rope("Ply",pts,hemp,.0057),line)
    for j in range(5):
        r=.017+.0021*sin(j*4.)
        prop(rope("Serving",[(r*cos(t),r*sin(t),-.841-j*.009+.0018*cos(3*t))
              for t in (i*tau/16 for i in range(17))],hemp,.0054),line)
    prop(L.cyl("Plumb",.017,.047,(.0,.0,-.906),lead,16),line)
    prop(L.ball("Weight",.021,(.0,.0,-.929),lead,2,(1.,1.,1.309)),line)
    tip={}
    for f in range(1,n+1):
        dx,dy=value([(1,(-.365,1.014)),(28,(-.371,1.015)),(59,(-.369,1.011)),(61,(-.367,1.006)),(64,(-.343,.979)),
            (72,(-.073,.593)),(79,(.079,.554)),(93,(-.097,.777)),(106,(-.117,.711)),
            (117,(-.049,.649)),(129,(.087,.611)),(143,(-.067,.719)),
            (158,(-.141,.763)),(169,(-.063,.723)),(185,(.058,.675)),(190,(.013,.683))],f)
        ray=V((dx-line.location.x,dy-line.location.y,-.94)).normalized()
        rotation=V((.0,.0,-1.)).rotation_difference(ray)
        line.rotation_mode='QUATERNION'
        line.rotation_quaternion=rotation
        line.keyframe_insert("rotation_quaternion",frame=f)
        tip[f]=line.location+.955*ray
    # Pin is attached to the same block of packing timber as the bowl.
    box("Packing case",(.467,.456,.675),(-.041,.693,.338),oak,edge=.011)
    box("Tongue",(.043,.047,.424),(.0669,.701,.8635),oak,edge=.004)
    for z in (.681,.731,.961):
        L.cyl("Nail",.009,.011,(.051,.701,z),iron,9,(0,90,0))
    bowl=pivot("Catch",(-.136,.762,.677))
    enamel=layered("Pail",(.247,.314,.333),(.689,.708,.697),14,.021,.327,.429)
    water=L.mat("Rain",(.237,.266,.271),metal=.581,rough=.089)
    rings("Basin",[(.001,.001,.0),(.092,.092,.001),(.121,.121,.097),(.132,.132,.109),
           (.132,.132,.114),(.119,.119,.113),(.103,.103,.092),(.089,.089,.027),(.0,.0,.021)],enamel,bowl)
    rings("Pipe",[(.126,.126,.108),(.133,.133,.109),(.133,.133,.113),(.129,.129,.116),
            (.123,.123,.116)],lead,bowl)
    prop(L.cyl("Pool",.111,.003,(.0,.0,.092),water,52),bowl)
    drop=L.ball("Leak",.006,tip[159],water,3)
    for f in range(151,167):
        p=tip[min(f,159)].copy()
        if f>=159:
            p.z-=4.905*((f-159.)/30.)**2
        gate=value([(151,.01),(157,.94),(160,1.),(164,.81),(165,.01)],f)
        key(drop,f,p,scale=(gate,gate,1.611*gate))
    for j in range(3):
        r=prop(rope("Ripple",[(cos(t),sin(t),.0) for t in (i*tau/31 for i in range(32))],water,.019),bowl)
        for i in range(11):
            rad=max(.0001,.011*i)
            key(r,165+2*j+i,(.0,.0,.094 if i<10 else .089),scale=(rad,rad,rad))
    return tip
def expose(a,n,scene,tip):
    panel((.417,1.541,1.587),(-.417,1.221,1.34),27.,.317,(.667,.793,.931))
    panel((-1.087,.819,1.647),(-.427,1.143,1.491),16.,.391,(.929,.773,.49))
    panel((-.496,1.664,1.817),(-.443,1.181,1.226),4.1,.261,(1.,.791,.617),False)
    panel((.243,.673,1.049),(-.147,.731,.843),9.3,.213,(.759,.864,1.))
    key_power(panel((-.343,.867,1.83),(-.537,1.693,1.363),7.,.171,(.963,.797,.584),True,.041),
          [(1,1.4),(29,1.7),(32,9.),(39,7.),(81,6.),(189,5.)])
    scene.view_settings.exposure=-.771
    def operator(f):
        hp=a["bp"]["Head"][f-1]
        hand=a["bp"]["RightHand"][f-1]
        if f<48:
            c=value([(1,(-.081,1.151,1.631)),(21,(-.129,1.218,1.503)),(34,(-.083,1.196,1.531)),
                 (47,(-.087,.981,1.379))],f)
            aim=value([(1,(-.271,1.711,1.559)),(22,(-.44,1.677,1.418)),(32,(-.473,1.66,1.416)),
                 (44,(-.463,1.593,1.558))],f)
            return c,aim,43,2.17-3.041*damp(f,32,8.,12.),aim
        if f<91:
            c=value([(48,(-1.163,1.556,1.574)),(61,(-1.301,1.499,1.491)),
                    (79,(-1.451,1.304,1.529)),(90,(-1.409,1.233,1.414))],f)
            return c,focus(hp,tip[f]+V((.0,.0,.257)),.253),37,-.611,hp
        if f<153:
            c=value([(91,(-.172,1.679,1.039)),(98,(-.155,1.673,1.086)),
              (122,(-.121,1.659,1.291)),(142,(-.073,1.636,1.419)),(152,(-.019,1.611,1.461))],f)
            q=hp+V((.036,.111,.066))
            hand=hand+V((.014,.013,.061))
            return c,focus(q,hand,value([(91,.939),(99,.937),(119,.143),(149,.041)],f)),37,1.671,focus(q,hand,
               value([(91,1.),(99,.968),(113,.073),(148,.011)],f))
        c=value([(153,(-.416,.13,1.086)),(164,(-.377,.161,.981)),(185,(-.329,.171,.934))],f)
        aim=value([(153,(-.141,.746,.973)),(165,(-.124,.753,.897)),
               (175,(-.057,.714,.946)),(187,(.023,.699,1.016))],f)
        return c,aim,51,-1.16,aim
    operate(scene,n,operator,3.971,.541)


def damp_wall(wall,lime):
    """A running stain in the upper plaster. Iterate in local wall
    coordinates to keep the broken material contours in register with
    the corresponding change in surface height, including the close view.
    """
    import numpy as np
    rng=np.random.default_rng(691)
    cols=541
    rows=405
    x,z=np.meshgrid(np.linspace(-.794,.794,cols),np.linspace(-.661,.661,rows))
    clip=lambda v:np.minimum(1.,np.maximum(.0,v))
    def noise(x,z):
        i,j=np.floor(x).astype(int),np.floor(z).astype(int)
        u,v=x-i,z-j
        u=u*u*(3.-2.*u);v=v*v*(3.-2.*v)
        i-=i.min();j-=j.min()
        a=rng.uniform(-1.,1.,(i.max()+2,j.max()+2))
        return ((a[i,j]*(1.-u)+a[i+1,j]*u)*(1.-v)
                +(a[i,j+1]*(1.-u)+a[i+1,j+1]*u)*v)
    mottle=(.9*noise(x*11,z*8)+.673*noise(x*23,z*19)+.459*noise(x*47,z*51)+
       .331*noise(x*97,z*81)+.193*noise(x*173,z*161))
    coarse=noise(51*x+2.,2*z+.3)+.71*noise(74*x,5*z-.7)
    a=.5+z-.953+.14*mottle+.051*coarse+.091*noise(x*7,z*3)
    a=np.maximum(a,(.51-z)*.41-.409+.063*mottle+.049*coarse)
    lower=clip(8.*a+1.)
    body=clip((a+.013)*61.+.29*mottle)
    flecks=clip(16.*(a-.039)+mottle*.19)
    edge=clip(1.-abs(a+.034)*91.)
    grain=rng.uniform(-1.,1.,x.shape)
    attr=np.zeros(x.shape+(4,),dtype=np.float32)
    light=.881+.136*grain+.081*mottle+.063*coarse
    for i,(c,t,w) in enumerate(((.864,.246,.031),(.796,.163,.027),(.706,.094,.011))):
        val=c*(1.-.39*lower)+.057*mottle
        val=val*(1.-body)+t*body
        val=val*(1.-flecks)+w*flecks
        attr[:,:,i]=clip(light*val-edge*.167)
    attr[:,:,3]=1.
    height=(-.00091-.0011*body-.00031*mottle-.00037*grain)
    faces=np.arange(cols*rows,dtype=np.int32).reshape(rows,cols)[:-1,:-1].ravel()
    faces=np.column_stack((faces,faces+1,faces+1+cols,faces+cols))
    geom=bpy.data.meshes.new("Damp")
    geom.from_pydata(np.column_stack((x.ravel(),height.ravel(),z.ravel())).tolist(),[],faces.tolist())
    geom.polygons.foreach_set("use_smooth",[True]*len(geom.polygons))
    ink=geom.color_attributes.new("Lime",type="FLOAT_COLOR",domain="POINT")
    ink.data.foreach_set("color",attr.ravel())
    material=lime.copy()
    tree=material.node_tree
    end=tree.nodes.get("Principled BSDF").inputs["Base Color"]
    if end.links:
        src=end.links[0].from_socket
        node=tree.nodes.new("ShaderNodeVertexColor")
        node.layer_name="Lime"
        mix=tree.nodes.new("ShaderNodeMixRGB")
        mix.blend_type="MULTIPLY"
        mix.inputs[0].default_value=1.
        tree.links.new(src,mix.inputs[1])
        tree.links.new(node.outputs[0],mix.inputs[2])
        tree.links.new(mix.outputs[0],end)
    geom.materials.append(material)
    geom.update()
    ob=bpy.data.objects.new("Seeping wall",geom)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent=wall

