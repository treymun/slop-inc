"""The waiting boots. January, first night in the iron hut."""
from period8_tools import *
from period8_billet import shirt
from period8_station import hurricane
from period8_tunic import dress
import period8_ward as W

Z=.537


def boot(x,y,r,sign):
    """A pair of lace-up boots, wet to the welt, left at the bedside."""
    sole=W.tint("Shoe black",(.004,.003,.004),(.044,.033,.021),.011,.414)
    heel=W.tint("Rubber",(.011,.009,.007),(.074,.047,.023),.023,.727)
    oily=W.tint("Oilskin",(.021,.014,.009),(.126,.084,.039),.007,.314)
    felt=W.tint("Worn lining",(.019,.019,.017),(.093,.083,.077),.017,.831)
    metal=W.brass()
    dark=W.rivet()
    flax=W.tint("Leather string",(.009,.006,.003),(.134,.073,.026),.004,.636)
    root=pivot("Left behind",(x,y,.0),r)
    def form(p,t,i):
        dx,dy,z=p
        return dx-.008*sign*sin(t),dy-.061,z+.015*max(.0,sin(t))
    rings("Sole",[(.003,.003,.002),(.047,.146,.001),(.058,.158,.007),
           (.057,.161,.016),(.054,.151,.021)],heel,root,62,form)
    rings("Welt",[(.058,.159,.014),(.059,.16,.016),(.054,.159,.022)],sole,root,62,form)
    box("Heel",(.094,.083,.024),(.0,.054,.013),sole,root,edge=.013)
    for t in (i*tau/56 for i in range(56)):
        if sin(t)>.37:
            continue
        p=form((.0571*cos(t),.1581*sin(t),.019),t,0)
        prop(L.ball("Stitch",.0014,p,flax,1),root)
    sections=[(-.217,.0,.023,.018),(-.212,.027,.043,.011),
       (-.196,.044,.057,.01),(-.164,.051,.061,.011),(-.136,.053,.067,.011),
       (-.109,.054,.07,.013),(-.084,.053,.083,.014),(-.06,.052,.097,.017),
       (-.039,.051,.137,.023),(.014,.051,.164,.024),
       (.047,.049,.129,.026),(.083,.044,.099,.027),(.091,.039,.073,.026),(.096,.0,.044,.024)]
    upper=[]
    for j,(yy,w,h,base) in enumerate(sections):
        row=[]
        for k in range(31):
            t=pi*k/30.
            p=.0014*sin(3*t+4*j)
            row.append(((w+p)*cos(t)-.006*sign*sin(17.*yy),yy,
                base+h*max(.0,sin(t))**.491+.0017*cos(t*3.+j)))
        upper.append(row)
    skin("Toe",upper,oily,root)
    for j in (4,5,10,11):
        prop(rope("Run",[V(p)+V((.0,.0,.001)) for p in upper[j]],sole,.0013),root)
    def collar(t,z,w):
        d=.0037*sin(7*t+49*z)
        return (.011*sign*(z/.26)**2+(w+d)*sin(t),.017+.017*z-(w+.013+d)*cos(t),
                z+(.009*sin(t)+.014*cos(t*3))*max(.0,(z-.119)*8.))
    rows=[[collar(i*tau/48,z,w) for i in range(48)] for z,w in
          ((.054,.051),(.109,.054),(.135,.054),(.146,.048),
          (.167,.051),(.19,.053),(.209,.051),(.24,.053),(.253,.059),
          (.25,.053),(.231,.049),(.214,.047),(.154,.041))]
    upper0=skin("Ankle",rows,oily,root,loop=True)
    upper0.data.materials.append(felt)
    for p in upper0.data.polygons:
        p.material_index=int(p.index//48>=9)
    for i in (6,8,9):
        prop(rope("Piping",rows[i]+[rows[i][0]],sole,.0021),root)
    # The top two laces have been pulled free.
    tongue=skin("Tongue",[[(-.031+.0151*k,-.062-.059*exp(-.77*j),.077+.157*j/9.)
             for k in range(5)] for j in range(10)],sole,root)
    tongue.modifiers.new("Roll","SOLIDIFY").thickness=.004
    for s in (-1.,1.):
        path=[]
        facing=skin("Lace stay",[[((.016+.007*i)*s,-.061-.061*exp(-.696*j)+.004*i+.001*i*i,
               .079+.021*j-.002*i) for i in range(5)] for j in range(9)],oily,root)
        facing.modifiers.new("Creased edge","SOLIDIFY").thickness=.003
        for j in range(8):
            pos=V(((.021+.004*sin(1.71*j))*s*(-1.)**j,
                   -.061-.063*exp(-.73*j),.087+.021*j))
            prop(L.cyl("Eyelet",.0041,.014,pos,metal,18,(90,0,0)),root)
            prop(L.cyl("Recess",.0027,.016,pos,dark,12,(90,0,0)),root)
            if j<6:
                if path:
                    path.append((.0,pos.y-.014,pos.z-.01+s*.002))
                path.append(tuple(pos))
        p=path[-1]
        for k in range(1,26):
            t=k/25.
            path.append((p[0]-(.079*s+p[0])*(1-(1-t)**2.73),
               p[1]-.013*sin(t*pi)*(1.-t)-.021*t,.192-.143*t**1.29))
        prop(rope("Loose",path,flax,.0024),root)
        prop(rod("End",path[-1],(-.079*s,-.081,.031),.0028,metal),root)
    return root


def pair():
    b=boot(-.147,-.093,-9.,1)
    boot(.097,-.057,24.,-1)
    water=L.mat("Drips",(.091,.146,.156),rough=.056,metal=.61,emit=(.061,.079,.121),emit_strength=.097)
    for j in (13,24):
        drip=prop(L.ball("Drip",.003,(.079,-.081,.031),water,3),b)
        for f in range(j-7,j+2):
            v=value([(j-7,.0),(j-2,1.),(j,1.),(j+1,.0)],f)
            d=max(.0,(f-j+2.)/30.)
            key(drip,f,(.079,-.081,.027-4.905*d*d),scale=(v,v,v*1.67))
        pulse=prop(rope("Drop",[(cos(t),sin(t),.0) for t in (i*tau/18 for i in range(19))],
                      water,.037),b)
        for k in range(9):
            v=.007*k
            key(pulse,j+k,(.079,-.081,.004 if k<8 else -.004),scale=(v,v,v))
    prop(L.ball("Wet",1.,(.079,-.081,.0001),water,3,(.073,.063,.0021)),b)
    ground_contact([(-.151,-.139,.003,.091,.163,-9.),(.119,-.11,.003,.081,.159,24.)],.914)
def prepare(s):
    W.clear(s,843,.122)
    s["skin"].pop("pattern",None)
    s["skin"]["tint_amt"]=.329
    s.update(pos=[.0,.0,Z+.017],yaw=90.)
    actor(s,13,"weak",[(1,.231),(24,.319),(34,.39),(46,.777),(63,.59),
            (78,.739),(88,.971),(101,.691),(130,.46),(142,.814),(168,.371)],
          [(1,.0,.0),(27,-.61,-.384),(44,-.81,-.341),(71,-.51,-.76),
           (82,-.214,-.617),(94,.127,-.376),(134,.0,.0),(143,-.311,-.63)],
          [29,37,61,75,87,92,108,134],hat=False,cut="short01",tight_collar=False,
          gripL=[(1,.213),(46,.517),(74,.417),(92,.18),(131,.231)],
          gripR=[(1,.16),(27,.177),(39,.39),(51,.141),(61,.227),(69,.619),
                 (77,.347),(86,.079),(94,.26),(112,.237),(125,.39),(142,.171),
                 (153,.263),(166,.19)],lids=[(1,.69),(37,.241),(67,.349),(94,.897),(131,.77)])
    bend(s,pose("Head","y",(1,-27),(31,-41),(48,-32),(62,-37),
          (79,-51),(92,-28),(137,-29),(155,-33)),
         pose("Head","z",(1,0),(54,-9),(83,7),(99,-7),(166,-3)))
    s["reach"]=[
        dict(bone="LeftForeArm",pole=(.031,.917,.717),pole_angle=-136.,keys=[
             [1,[.04,.23,.703],1.],[47,[.034,.233,.733],1.],
             [66,[.026,.219,.733],1.],[87,[.041,.233,.697],1.]]),
        dict(bone="RightForeArm",pole=(-.177,-1.311,.817),pole_angle=-48.,keys=[
             [1,[-.16,-.27,.764],1.],[24,[-.161,-.277,.767],1.],
             [37,[-.247,-.261,.877],1.],[46,[-.259,-.284,.911],1.],
             [56,[-.281,-.269,.924],1.],[69,[-.224,-.314,.899],1.],
             [74,[-.211,-.373,.881],1.],[79,[-.189,-.433,.834],1.],
             [82,[-.177,-.49,.681],1.],[85,[-.17,-.522,.521],1.],
             [86,[-.168,-.53,.48],1.],[89,[-.159,-.526,.534],1.],
             [94,[-.146,-.522,.483],1.],[97,[-.149,-.522,.511],1.],
             [104,[-.139,-.529,.496],1.],[121,[-.146,-.532,.492],1.],
             [144,[-.143,-.534,.494],1.],[157,[-.141,-.536,.498],1.],[170,[-.145,-.537,.501],1.]])]
    c=dict(char="soldier",glb="soldier_lib0.glb",pos=[.177,-1.29,.004],yaw=167.,
            inplace=1.,clips=[{"clip":"Mirror_Viewing","from":0,"to":187,"speed":.293}],
            collar_bone="Spine")
    c["path"]=[[1,[.647,-.33,.0]],[71,[.501,-.17,.0]],[84,[.324,-.11,.0]],
                [103,[.0,.0,.0]],[128,[-.031,.031,.0]],[163,[.0,.0,.0]]]
    actor(c,2,"dread",[(1,.091),(69,.137),(89,.27),(114,.117),(126,.241),
          (138,.477),(142,.613),(156,.267),(168,.74)],
         [(1,.461,-.514),(66,.667,-.517),(91,.461,-.541),(104,-.611,-.717),
          (113,-.719,-.591),(123,-.661,-.547),(134,-.471,-.411),(141,.713,.131),
          (146,.517,.219),(153,.616,.097),(167,.614,.01)],[87,116,137,149,154],
          hat=True,hair=False,tight_collar=False,gripL=[(1,.841),(117,.893),(139,.814),(158,.931)],
          gripR=[(1,.311),(97,.247),(114,.131),(132,.117),(161,.391)])
    bend(c,pose("Spine","x",(1,2),(89,4),(109,19),(128,21),(149,12),(163,4)),
          pose("Spine01","x",(1,6),(81,1),(107,21),(122,26),(136,27),(151,19),(166,2)),
          pose("Spine02","x",(1,0),(73,8),(115,13),(142,11),(167,2)),
          pose("Head","x",(1,2),(74,5),(98,23),(117,9),(123,4),(141,-14),(154,-23),(168,-7)),
          pose("Head","y",(1,-3),(61,9),(82,12),(119,-3),(133,11),(141,29),(154,34),(167,12)))
    c["reach"]=[
        dict(bone="LeftForeArm",pole=(-.731,-1.341,.316),pole_angle=-136.,keys=[
            [1,[.346,-1.07,.991],1.],[77,[.341,-.966,.911],1.],
            [95,[.196,-.866,.921],1.],[101,[.111,-.817,.884],1.],
            [111,[-.059,-.769,.77],1.],[118,[-.12,-.779,.703],1.],
            [124,[-.149,-.771,.682],1.],[129,[-.139,-.767,.693],1.],
            [137,[-.153,-.791,.714],1.],[144,[-.167,-.801,.739],1.],
            [149,[-.153,-.814,.76],1.],[158,[-.141,-.861,.921],1.],
            [165,[-.096,-.914,1.072],1.],[170,[-.019,-.961,1.044],1.]]),
        dict(bone="RightForeArm",pole=(1.177,-1.331,.473),pole_angle=-48.,keys=[
            [1,[.907,-1.11,1.07],.74],[81,[.919,-1.12,.961],.83],
            [99,[.397,-.91,.814],1.],[117,[.316,-.997,.717],1.],
            [137,[.301,-.936,.731],1.],[149,[.274,-.741,.963],1.],
            [159,[.24,-.647,1.007],1.],[167,[.223,-.663,1.03],1.]])]
    s["extras"]=[c]
    directions(s,"Two wet boots under the cot. A man turns his hand in a band of moonlight. An orderly brings his lamp.",
         [(1,"wind through a louvre"),(13,"water drips from a loose lace"),
          (24,"another drop"),(33,"upright with a rustle"),(46,"long intake of breath"),
          (68,"fabric shifts"),(79,"hand falls"),(86,"arm against side of cot"),
          (94,"pillows creak"),(101,"soft shoe on wood"),(113,"lamp creaks on its bail"),
          (124,"tin rattles"),(143,"short strained breath"),(159,"lamp lifted")],
          cuts=[28,81,111],dye="night",wear=.901,edge_flare=.511)


def cold(a):
    """Play the cold blue at the tips differently from the warmth above
    the cuff. The turning hand makes the discolouration visible only once."""
    import numpy as np
    hand=next((m for m in a["arm"].children if m.name.startswith("Fingers") and "Right" in m.name),None)
    if hand is None:
        return
    bm=a['arm'].data.bones
    v=np.asarray([p.co*a['scale'] for p in hand.data.vertices])
    wrist=bm["RightHand"].head_local
    d=(wrist-bm["RightForeArm"].head_local).normalized()
    k=np.clip(((v-np.asarray(wrist)*a["scale"])@np.asarray(d)-.014)/.141,.0,1.)
    shade=hand.data.attributes.new(name="Cold",type="FLOAT",domain="POINT")
    shade.data.foreach_set("value",k.astype(np.float32))
    mat=hand.active_material=hand.active_material.copy()
    tree=mat.node_tree
    base=tree.nodes.get("Principled BSDF").inputs["Base Color"]
    read=tree.nodes.new("ShaderNodeAttribute")
    read.attribute_name="Cold"
    tint=tree.nodes.new("ShaderNodeMixRGB")
    tint.blend_type="MULTIPLY"
    tint.inputs[2].default_value=(.163,.213,.276,1.)
    tree.links.new(read.outputs["Fac"],tint.inputs[0])
    tree.links.new(base.links[0].from_socket,tint.inputs[1])
    tree.links.new(tint.outputs[0],base)
def night_round(c,n):
    from period8_runner import knit,inner
    dress(c,"cap",True,False,tilt=-7,brace=False,collar=.73)
    knit(c)
    inner(c,low=.004)
    # The wire bail rides between the first and second finger. As the
    # bearer bends, keep the lamp on the light side of the dropping hand.
    d=V((-.491,.783,-.324)).normalized()
    u=V((.047,.14,1.))
    side=d.cross(u).normalized()
    palm(c,"Left",[(1,1.,tuple(d),tuple(u)),(170,1.,tuple(d),tuple(u))])
    grip=.094*d+.0445*side
    lamp=hurricane((.0,.0,.0),n,e=2.1,phase=1,jolt=123,scale=.791)
    lamp.animation_data_clear()
    hook=W.tint("Bail",(.019,.017,.011),(.119,.091,.039),.011,.437,.679)
    prop(rod("Wire",(-.051,.0,.001),(.051,.0,.001),.0051,hook),lamp)
    for f in range(1,n+1):
        p=c["bp"]["LeftHand"][f-1]+grip
        angle=-3.1*sin(.134*f)-8.4*damp(f,96,39.,34.)+11.*damp(f,147,41.,39.)
        key(lamp,f,p,(1.61*cos(.071*f)-7.7*damp(f,124,31,19.),angle,34.))
    return lamp
def direct(s,scene,actors,n):
    a=actors["patient"]
    c=actors["extra0"]
    palm(a,"Left",[(1,1.,(.939,-.117,-.181),(.113,.931,-.304)),
                    (170,1.,(.939,-.117,-.181),(.113,.931,-.304))])
    palm(a,"Right",[(1,.761,(.03,-.331,.991),(-.817,-.571,.041)),
       (28,1.,(-.091,-.394,.924),(-.971,-.611,-.111)),
       (46,1.,(-.173,-.193,.961),(-.719,-.743,-.041)),
       (61,1.,(-.114,-.246,.941),(.271,-.911,-.111)),
       (74,.91,(.046,-.631,.713),(.617,-.741,.016)),
       (83,1.,(.189,-.959,.073),(.781,.286,.084)),
       (88,1.,(.214,-.374,-.917),(.676,.44,-.143)),
       (96,1.,(.117,-.147,-.993),(.961,.212,-.141)),
       (111,1.,(.07,-.063,-.974),(.873,.389,-.019)),
       (137,.981,(.189,.061,-.966),(.814,.411,.31)),
       (158,1.,(.061,.031,-.991),(.711,.547,.051)),
       (170,.941,(.121,.099,-.976),(.877,.479,.13))])
    shirt(a,(.289,.312,.334),False,True)
    lamp=night_round(c,n)
    W.hall(s,n,843,.229,(.39,.637,.934),.041)
    root=W.cot(.0,.0,Z,"11",hang=False)
    W.cushion(root,n,.114,[(1,.14),(21,.19),(46,.789),(71,.517),
                (92,.15),(98,.151),(141,.131),(166,.16)])
    W.bedroll(root,n,.136,.231,(.253,.239,.231),
        [(1,.0),(21,.001),(47,1.),(71,.821),(92,.074),(101,.091),(139,.01),(152,.119)])
    W.cot(.071,1.119,.447,"13",support="wood",hang=False)
    W.cot(-.129,-2.643,.456,"06")
    pair()
    edge_light(a,c,scene,lamp,n)


def edge_light(a,c,scene,lamp,n):
    panel((.497,-.377,1.974),(-.317,-.211,.681),21.,.411,(.436,.716,.989),True,.127)
    panel((-.071,.416,.997),(-.131,-.163,.069),4.6,.336,(.537,.741,.934))
    panel((-1.097,-.618,1.13),(-.397,-.163,.634),11.,.619,(.581,.717,1.))
    panel((-.513,-1.413,1.367),(.117,-.391,.731),7.1,.399,(.479,.817,.919))
    panel((.741,-1.317,1.16),(.117,-.841,.619),21.,.317,(.744,.819,.996))
    # A strip of sky under the shutter reaches the boards below the cot.
    panel((.217,-.414,.273),(-.117,-.093,.106),2.316,.191,(.611,.793,1.),False,.074)
    panel((-.286,.131,.271),(.149,-.083,.094),3.91,.141,(.536,.741,1.),True,.054)
    panel((-.531,-.216,.681),(-.136,-.527,.406),1.61,.174,(.74,.866,.997),False)
    key_power(panel((-.627,-.343,.896),(.209,-.987,1.313),21.7,.491,(1.,.731,.419),False),
           [(1,.0),(85,.0),(112,7.31),(139,18.7),(153,22.),(170,16.)])
    scene.view_settings.exposure=-.711
    def view(f):
        p=a["bp"]["Head"][f-1]+V((-.057,-.071,.089))
        h=a["bp"]["RightHand"][f-1]
        q=c["bp"]["Head"][f-1]+V((-.031,.091,.019))
        if f<28:
            eye=value([(1,(.213,-.746,.143)),(16,(.029,-.679,.139)),
                       (27,(-.147,-.647,.104))],f)
            pt=value([(1,(.076,-.161,.129)),(13,(-.079,-.151,.083)),
                    (24,(-.083,-.141,.079))],f)
            return eye,pt,59,.937,pt
        if f<81:
            eye=value([(28,(-.771,-.781,.969)),(43,(-.71,-.687,1.081)),
                  (62,(-.839,-.694,1.229)),(79,(-.951,-.794,1.147))],f)
            k=focus(p,h+V((-.011,-.061,.113)),value([(28,.337),(45,.483),(58,.55),(79,.632)],f))
            return eye,k,37,-4.513,focus(p,h,value([(28,.0),(43,.217),(54,.997),(76,.631)],f))
        if f<111:
            eye=value([(81,(-.434,-1.201,.608)),(89,(-.541,-.991,.376)),
                     (104,(-.683,-.854,.39))],f)
            pt=h+V(value([(81,(.0,.0,.019)),(83,(.0,.0,-.009)),
                     (93,(.011,.034,-.086)),(109,(.017,.047,-.097))],f))
            return eye,pt,46,2.14+3.7*damp(f,86,11.,17.),pt
        eye=value([(111,(-.947,-.517,.511)),(127,(-.911,-.514,.457)),
             (148,(-.921,-.526,.471)),(163,(-.936,-.537,.441))],f)
        hand=h+V((.029,.009,-.091))
        wick=c["bp"]["LeftHand"][f-1]+V((-.051,.096,-.267))
        seen=focus(hand,wick,.463)
        k=value([(111,.041),(125,.017),(138,.561),(147,.947),(157,.843),(169,.158)],f)
        return eye,focus(seen,q,k),39,-1.473,focus(hand,q,min(1.,k*1.17))
    operate(scene,n,view,4.126,.394)


ROLL={"sy_necrosis":(prepare,direct)}

