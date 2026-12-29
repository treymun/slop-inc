"""When do we sail? A party of men waiting for their return passage.
A board made of siding comes up in the lane. A window bursts out.
"""
from period8_tools import *
from period8_billet import shirt
from period8_bridgecoat import pea
from period8_tunic import dress
from period8_action import turn
from period8_assembly import Assembly
from period8_weather import smoke
from period8_traverse import S
import period8_ward as W
import random

HOLD=[(1,(-.557,.221,1.017,-4.,-19.,-7.)),(8,(-.579,.197,1.094,-1.,-14.,-2.)),
      (15,(-.546,.177,1.277,-13.,-11.,7.)),(24,(-.531,.13,1.41,-9.,-7.,11.)),
      (31,(-.594,.136,1.373,-1.,-17.,7.)),(38,(-.611,.207,1.323,7.,-21.,3.)),
      (49,(-.587,.226,1.161,11.,-12.,-6.)),(62,(-.549,.167,1.189,4.,-14.,3.)),
      (71,(-.471,.249,1.097,-5.,-16.,-13.)),(81,(-.49,.247,1.141,-7.,-9.,-16.)),
      (91,(-.47,.314,1.146,-17.,-16.,-11.)),(99,(-.491,.29,1.177,-9.,-13.,-13.)),
      (106,(-.614,.177,.951,11.,-24.,-21.)),(112,(-.56,.103,.943,21.,-31.,-23.)),
      (116,(-.541,.107,1.19,14.,-29.,-17.)),(124,(-.571,.199,1.397,4.,-16.,-6.)),
      (134,(-.627,.294,1.471,-7.,-8.,7.)),(142,(-.593,.27,1.404,-13.,-9.,21.)),
      (150,(-.54,.209,1.573,-21.,-13.,27.))]
# As the shoulders come forward and the body turns, the right hand
# reaches out beyond the chest to keep the board clear of the peak.
HOLD=[(f,(x,y-value([(1,.0),(54,.0),(73,.129),(91,.214),(109,.041),(126,.117),(149,.107)],f),
          h,rx,ry,rz)) for f,(x,y,h,rx,ry,rz) in HOLD]
MARCH=[(-2.373,3.97,1.191,9,4),(4.841,4.93,-1.293,4,13),
       (-6.914,3.97,1.347,11,32)]


def grip(f):
    *pos,rx,ry,rz=value(HOLD,f)
    mat=Matrix.Rotation(radians(rz),3,"Z")@Matrix.Rotation(radians(ry),3,"Y")@Matrix.Rotation(radians(rx),3,"X")
    up=mat@V((.0,.0,1.))
    d=mat@V((-.214,-.977,.0))
    return V(pos)-.095*d+.043*d.cross(up),d,up


def prepare(s):
    W.clear(s,349,.047)
    s.update(set="aidpost",char="soldier",inplace=1.,pos=[-.183,.569,-.013],yaw=-6.,
       clips=[dict(clip="Mirror_Viewing",**{"from":1,"to":71},speed=.114)])
    actor(s,7,"gasp",[(1,.29),(6,.11),(12,.53),(17,.17),(21,.53),(24,.977),(31,.79),
          (36,.23),(42,.341),(49,.94),(55,.717),(59,.071),(64,.41),(69,.09),(75,.474),
          (84,.341),(97,.64),(102,.97),(109,.261),(116,.361),(121,.973),(133,.91),(139,.29),(146,.79)],
          [(1,-.419,.016),(11,.41,-.317),(17,-.817,.176),(31,-.69,.41),(47,-.76,.41),
           (52,-.441,.217),(61,-.193,-.047),(66,.93,.191),(71,.347,.216),(81,.411,.098),
           (93,.79,.619),(103,-.12,-.217),(116,-.71,-.67),(126,-.217,.319),(149,-.26,.171)],
          [9,15,39,54,59,67,94,99,102,105,109,119,135],hat=False,cut="short04",
          tight_collar=False,gripR=[(1,.837),(17,.789),(44,.814),(72,.91),(87,.77),
          (103,.884),(114,.851),(139,.819)],
          gripL=[(1,.719),(19,.611),(27,.941),(39,.776),(45,.439),(49,.111),
           (62,.079),(73,.31),(79,.549),(95,.119),(108,.16),(116,.531),(129,.941),(141,.763)])
    bend(s,pose("Head","x",(1,7),(9,11),(17,-9),(28,-14),(37,1),(43,3),(51,-17),
         (59,-9),(66,-4),(79,-9),(94,-17),(98,-11),(103,19),(109,31),(117,12),(126,-9),(136,-3),(147,-17)),
         pose("Head","y",(1,-21),(9,11),(19,-31),(31,-37),(44,-9),(58,-4),(66,24),(73,44),
              (86,53),(97,46),(102,1),(109,-37),(119,-27),(131,7),(147,19)),
         pose("Head","z",(1,-4),(27,11),(35,3),(45,-11),(61,3),(69,9),(78,-9),(97,1),
              (106,19),(113,6),(127,-7),(149,-12)),
         pose("Spine","x",(1,9),(17,-3),(23,-7),(38,4),(46,11),(56,4),(71,9),(86,3),
              (98,-3),(106,23),(111,26),(118,7),(137,-4),(147,-7)),
         pose("Spine01","x",(1,-3),(19,3),(39,-7),(66,3),(94,-4),(107,13),(115,4),(123,-3),(143,1)),
         pose("Spine01","y",(1,-7),(23,-11),(48,-7),(65,-1),(77,19),(97,27),(104,-11),(112,-19),
              (119,-7),(132,1),(149,13)))
    left=[[1,[.119,.469,1.014],1.],[14,[.21,.317,1.139],1.],[22,[.271,.261,1.414],1.],
          [27,[.224,.171,1.54],1.],[37,[.143,.211,1.341],1.],
          [44,[.071,.191,1.177],1.],[51,[.043,.049,1.441],1.],[57,[.01,.077,1.34],1.],
          [66,[.106,.141,1.137],1.],[74,[.281,.291,1.11],1.],[89,[.299,.461,1.27],1.],
          [95,[.247,.397,1.379],1.],[99,[.169,.341,1.541],1.],
          [104,dict(bone="Head",off=[.167,-.189,.177]),1.],
          [110,dict(bone="Head",off=[.096,-.171,.19]),1.],
          [115,dict(bone="Head",off=[.147,-.187,.16]),1.],
          [123,[.137,.194,1.431],1.],[131,[.267,.189,1.577],1.],
          [138,[.24,.27,1.411],1.],[146,[.267,.177,1.647],1.],[150,[.279,.193,1.709],1.]]
    s["reach"]=[dict(bone="RightForeArm",pole=(-1.49,.701,1.017),pole_angle=-48.,
                    keys=[[f,list(grip(f)[0]),1.] for f in range(1,151)]),
                dict(bone="LeftForeArm",pole=(1.17,.41,.831),pole_angle=-136.,keys=left)]
    s["extras"]=[]
    for j,(x,y,speed,identity,skip) in enumerate(MARCH):
        p=dict(char="soldier",glb="soldier_lib0.glb",pos=[x,y,-.011],yaw=90 if speed>0 else -90,
           path=[[1,[.0,.0,.0]],[150,[149*speed*.0466,.0,.0]]],path_linear=True,inplace=1.,
           clips=[dict(clip="walking_man",src="../meshy/soldier_walking.glb",
                       **{"from":.0,"to":32.},speed=abs(speed),loops=8)])
        actor(p,identity,"anger",[(1,.317),(24+skip,.914),(47+skip,.351),(99,.683),
              (122,.819),(139,.411)],[(1,.317,-.27),(58,.813,.31),(97,.631,.173),(139,-.711,-.19)],
              [14+skip,97+j,107+skip],hat=j!=0,hair=j==0,lod="support",cut="short04",gripR=[(1,.56)],gripL=[(1,.47)])
        bend(p,pose("Head","y",(1,11),(9+skip,-31),(41+skip,-47),(99,27),(122,17),(137,-17)),
             pose("Head","x",(1,-6),(41+skip,-9),(103,13),(139,3)),pose("Spine","x",(1,7),(107,17),(129,6)))
        s["extras"].append(p)
    for j,(x,y,yaw,identity) in enumerate(((.793,2.236,16.,2),(-1.439,2.514,-11.,13),(.0,5.937,17.,6))):
        p=dict(char="soldier",glb="soldier_lib0.glb",pos=[x,y,-.017],yaw=yaw,inplace=1.,
          clips=[dict(clip="Mirror_Viewing",**{"from":1,"to":71},speed=.151+.031*j)])
        actor(p,identity,"anger",[(1,.291),(19+j*4,.761),(39+j*7,.14),(61+j*4,.711),
              (83+j*3,.31),(103,.94),(112,.131),(124,.81),(141,.41)],
              [(1,.417,.211),(63,-.11,.39),(84,.713,.31),(106,-.716,.071),(137,.133,-.214)],
              [21+j*9,77+j*3,99+j,111,129+j*6],hat=j!=1,hair=j==1,cut="short04",
              gripR=[(1,.671),(41,.961),(79,.41),(109,.17),(121,.71)],gripL=[(1,.471),(67,.86),(97,.98),(109,.27)],
              lod="support" if j else "lead")
        bend(p,pose("Head","x",(1,6),(27+j*7,-17),(41+j*9,7),(97,-12),(106,19),(117,-9),(149,-21)),
             pose("Head","y",(1,-29),(31+j*6,-7),(67,27-j*11),(93,39-j*8),(111,-37),(139,-17+j*11)),
             pose("Spine01","x",(1,7),(28,-7),(56,7),(97,-9),(104,26),(111,23),(124,-6)),
             pose("Spine","z",(1,-4),(39,6),(97,-4),(106,19),(119,-9),(143,-7)))
        p["reach"]=[]
        for d,side in ((1,"Left"),(-1,"Right")):
            raise0=(j==1)==(d<0)
            p["reach"].append(dict(bone=side+"ForeArm",pole=(x+1.311*d,y+.136,1.061),pole_angle=-136. if d>0 else -48.,
              keys=[[f,[x+dx*d,y+dy,z],1.] for f,dx,dy,z in (
              (1,.301,-.241,1.077 if raise0 else .881),(24+7*j,.274,-.241,1.811 if raise0 else .964),
              (41+j*7,.293,-.193,1.476 if raise0 else .937),(49+j*9,.241,-.137,1.311 if raise0 else .947),
              (77+j*4,.351,-.124,1.634 if raise0 else .941),(97,.351,-.23,1.411 if raise0 else .927),
              (104,.167,-.397,1.37 if raise0 else 1.136),(113,.171,-.317,1.417),
              (121+j*4,.31,-.219,1.673 if raise0 else 1.34),(131+j*4,.261,-.317,1.367),(149,.316,-.317,1.643 if raise0 else 1.079))]))
        s["extras"].append(p)
    directions(s,"When do we sail? Waiting on a return passage. In the lane by the pay office a window goes. The same demand goes up a second time.",
        [(1,"camp in the dark, fire in the far billet"),(8,"flare goes up"),(24,"first roar at the board overhead"),
        (49,"one man's voice breaks through"),(66,"whistle off to the right"),(89,"window frame creaks"),
        (98,"pane gives way on camera right, glass and heat"),(106,"timber kick and brief recoil"),
        (118,"full gathering shout behind the second lift"),(141,"burning grit across the lens")],
        cuts=[39,76,96,114],dye="fire",edge_flare=1.17,wear=1.16)


LETTERS={
    "W":[[(0,1),(.21,0),(.5,.69),(.73,.01),(1,1)]],
    "H":[[(.093,1),(.0,.0)],[(.96,1),(.893,.0)],[(.01,.51),(.93,.57)]],
    "E":[[(1.,1.),(.07,.97),(.0,.0),(.96,.03)],[(.033,.511),(.779,.534)]],
    "N":[[(.0,.0),(.079,1.),(.89,.0),(.97,.947)]],
    "D":[[(.167,1.),(.07,.0)],[(.0,1.),(.559,.96),(.881,.79),(.969,.54),(.833,.19),(.657,.11),(.0,.014)]],
    "O":[[(.393,1.),(.216,.913),(.07,.63),(.033,.33),(.249,.097),(.51,.01),(.791,.106),
          (.941,.331),(.971,.741),(.763,.941),(.419,1.)]],
    "S":[[(.967,.943),(.55,.997),(.239,.934),(.09,.761),(.219,.593),(.671,.466),
          (.921,.303),(.829,.113),(.569,.0),(.219,.033),(.0,.114)]],
    "A":[[(.0,.0),(.51,1.),(.919,.0)],[(.217,.326),(.789,.369)]],
    "I":[[(.51,1.),(.41,.0)],[(.19,1.),(.871,1.)],[(.11,.01),(.731,.037)]],
    "L":[[(.137,1.),(.04,.0),(.981,.013)]],
    "?":[[(.0,.796),(.131,.974),(.533,.994),(.829,.89),(.867,.693),(.717,.54),(.443,.441),(.381,.241)],
         [(.43,.0),(.423,.037)]]}


def board(n):
    rng=random.Random(311)
    board=pivot("Offcut",(.0,.0,.0))
    chalk=layered("A little white paint",(.471,.439,.297),(.969,.947,.837),31,.011,.739)
    board0=W.brown()
    black=W.rivet()
    box("Stake",(.046,.039,1.28),(.0,.0,.101),W.wood(),board,edge=.009)
    for i in range(3):
        planks=layered("Tarred siding",(.017,.013,.009),(.121,.094,.059),17,.021,.911)
        box("Deal",(.991+.014*cos(i*17),.024,.186),(.012*cos(i*11),-.031,.291+i*.187),planks,board)
        for t in (-1.,1.):
            prop(L.cyl("Head",.008,.014,(.029*t,-.047,.291+i*.186),black,11,(90,0,0)),board)
        for _ in range(13):
            w=rng.uniform(.017,.19)
            x=rng.uniform(-.47,.471-w)
            z=.291+i*.187+rng.uniform(-.073,.073)
            box("Streak",(w,.004,rng.uniform(.0017,.004)),(x+w*.5,-.044,z),board0,board,edge=.0)
    for j,line0 in enumerate(("WHEN DO","WE SAIL?")):
        x=-.424
        z=.512-.247*j
        for c in line0:
            if c==" ":
                x+=.059
                continue
            w=.091 if c!="W" else .099
            h=rng.uniform(.164,.191)
            fall=rng.uniform(-.017,.017)
            for stroke in LETTERS[c]:
                radius=rng.uniform(.0061,.0097)
                coords=[(x+w*p+.011*q+rng.uniform(-.003,.003),-.056,z+q*h+.019*x+fall) for p,q in stroke]
                prop(rope("Brush",coords,chalk,radius),board)
                prop(rope("Dry brush",[V(p)+V((.011,.001,.003)) for p in coords],chalk,.0019),board)
            x+=.112 if j else .129
    for f in range(1,n+1):
        pts=value(HOLD,f)
        key(board,f,pts[:3],pts[3:])


def pane(x,y,z,wood,glass,house,left):
    """The two panes nearest the lens go together. Cut the common
    centre into shards before it breaks. Momentum carries them out
    over the clear space between the man and the pay-office wall."""
    rng=random.Random(391 if left else 429)
    corners=[(-.389,-.441),(.389,-.441),(.389,.441),(-.389,.441)]
    centre=V((x,y+rng.uniform(-.197,.047),z+rng.uniform(-.06,.21)))
    edge=[]
    for i in range(4):
        a,b=corners[i],corners[(i+1)%4]
        for t in (.0,rng.uniform(.157,.39),rng.uniform(.561,.793)):
            edge.append(V((x,y+(1.-t)*a[0]+t*b[0],z+(1.-t)*a[1]+t*b[1])))
    for i,a in enumerate(edge):
        b=edge[(i+1)%len(edge)]
        mid=(a+b+centre)/3.
        p,q,r=(a-mid)*.997,(b-mid)*.997,(centre-mid)*.997
        shard=skin("Old glass",[[p,q],[r*.997,r]],glass)
        shard.modifiers.new("Thickness","SOLIDIFY").thickness=.004
        shard.location=mid
        if not left and i in (9,11):
            continue
        start=98+rng.choice((0,0,0,1,2,3))+(0 if left else 2)
        velocity=V((rng.uniform(-2.31,-.66),rng.uniform(-1.07,1.21),rng.uniform(-.939,1.631)))
        pitch=rng.uniform(-231.,314.)
        roll=rng.uniform(211.,747.)
        key(shard,1,mid)
        key(shard,start-1,mid,(.0,.0,.0))
        for f in range(start,start+31):
            t=(f-start+1.)/30.
            pos=mid+t*velocity+V((.0,.0,-4.9*t*t))
            if pos.z<.131:
                key(shard,f,(pos.x,pos.y,.011),(rng.choice((-11.,0.,8.)),90.,pitch*t))
                break
            key(shard,f,pos,(pitch*t,roll*t,133.*t))


def barrack(n):
    tar=layered("Tar siding",(.019,.014,.011),(.131,.079,.031),21,.017,.817)
    wood=W.wood()
    glass=L.mat("Drawn glass",(.141,.069,.017),rough=.201,metal=.517,alpha=.719,
                 emit=(1.,.341,.09),emit_strength=.271)
    iron=W.rivet()
    red=layered("Rust",(.031,.014,.007),(.211,.093,.041),11,.011,.63)
    ground=layered("Ash on mud",(.031,.017,.013),(.149,.106,.071),44,.031,.534)
    box("Yard",(24.,24.,.134),(.0,4.471,-.071),ground)
    ground_contact([(-.181,.571,.003,.771,.621,.0),(.871,2.317,.003,.897,.677,.0)],.713)
    for x,y in ((2.,1.61),(-5.317,1.639),(2.711,7.131),(-4.211,7.171)):
        for j in range(15):
            h=.091+.176*j
            for d in (.0,3.31):
                if d==.0 and x==2. and .964<h<1.937:
                    for sgn in (-1.,1.):
                        box("Deal",(.079,.723,.174),(x,y+1.167*sgn,h),tar)
                else:
                    box("Plank",(.079,3.091,.173),(x+d,y,h),wood if j%5==0 else tar)
            for d in (-1.,1.):
                box("Plank",(3.37,.093,.173),(x+1.667,y+1.561*d,h),tar)
        for d in (-1.,1.):
            for k in (-1.,1.):
                box("Corner",(.147,.147,2.69),(x+1.657+1.626*d,y+1.553*k,1.31),wood)
            box("Pitched roof",(2.04,3.54,.117),(x+1.666+.864*d,y,3.),iron,rot=(.0,22.*d,.0))
            box("Gutter",(.13,3.571,.141),(x+1.659+1.813*d,y,2.599),red)
            for k in range(7):
                h=2.659+.107*k
                box("Eaves",(3.319-.48*k,.071,.114),(x+1.653,y+1.573*d,h),tar)
    for h in (1.017,1.973):
        box("Sill",(.21,1.739,.087),(1.967,1.61,h),wood)
    for y in (.789,1.61,2.431):
        box("Sash",(.117,.061,.977),(1.941,y,1.491),wood)
    for d in (-1.,1.):
        pane(1.931,1.61+d*.411,1.491,wood,glass,tar,d<0.)
    # The burned-out building at the end of the lane.
    for x in (-3.611,-1.97,-1.413,-.337,.836,1.173,2.437,3.19):
        box("Charred post",(.141,.181,3.617),(x,11.77,1.766),iron,rot=(.0,4.*sin(9.*x),.0))
    for j in range(7):
        box("Board",(6.783,.073,.161),(.0,11.77,.191+j*.178),wood)
    box("Beam",(7.131,.21,.217),(.0,11.71,2.827),iron,rot=(.0,-7.1,.0))
    for x in (-.091,1.091):
        rod("Telegraph pole",(x,7.413,.0),(x,7.413,5.37),.069,tar)
    for z in (4.17,4.39,4.61):
        rope("Sag",[(x,7.413,z+.137*x*x) for x in (-3.+k*.1 for k in range(63))],iron,.017)
    rng=random.Random(302)
    for i in range(191):
        x,y=rng.uniform(-1.813,1.77),rng.uniform(-.714,4.137)
        s=rng.uniform(.01,.043)
        L.ball("Clinker",s,(x,y,-.004),iron,1,(1.3,.591,.44))
    for d in (-1.,1.):
        x=d*1.553
        box("Packing crate",(.579,.671,.493),(x,.493,.247),tar)
        for h in (.041,.491):
            box("Strap",(.583,.679,.073),(x,.493,h),wood)


def burning(n):
    # Flow the edge of the flame upwards as the surface itself
    # billows and turns. The top breaks open before the root.
    mat=L.mat("Gusts",(.91,.17,.011),rough=.91,alpha=.91,
                emit=(1.,.49,.137),emit_strength=3.17)
    tree=mat.node_tree
    add=tree.nodes.new
    link=tree.links.new
    bs=tree.nodes.get("Principled BSDF")
    p=add("ShaderNodeTexCoord").outputs["Generated"]
    step=add("ShaderNodeVectorMath")
    step.operation='ADD'
    link(p,step.inputs[0])
    for f in range(1,n+22,20):
        step.inputs[1].default_value=(-.0017*f,-.0002*f,-f*.021)
        step.inputs[1].keyframe_insert("default_value",frame=f)
    noise=add("ShaderNodeTexNoise")
    noise.noise_dimensions="4D"
    noise.inputs["Scale"].default_value=3.711
    noise.inputs["Detail"].default_value=3.4
    noise.inputs["Roughness"].default_value=.617
    noise.inputs["Distortion"].default_value=.714
    for f in (1,n):
        noise.inputs["W"].default_value=.014*f
        noise.inputs["W"].keyframe_insert("default_value",frame=f)
    link(step.outputs[0],noise.inputs[0])
    split=add("ShaderNodeSeparateXYZ")
    link(p,split.inputs[0])
    fall=add("ShaderNodeMath")
    fall.operation="MULTIPLY"
    fall.inputs[1].default_value=.537
    link(split.outputs["Z"],fall.inputs[0])
    mix=add("ShaderNodeMath")
    mix.operation='SUBTRACT'
    link(noise.outputs[0],mix.inputs[0])
    link(fall.outputs[0],mix.inputs[1])
    alpha=add("ShaderNodeMapRange")
    alpha.inputs[1].default_value=.044
    alpha.inputs[2].default_value=.267
    alpha.inputs[4].default_value=.919
    link(mix.outputs[0],alpha.inputs[0])
    link(alpha.outputs[0],bs.inputs["Alpha"])
    shade=add("ShaderNodeValToRGB")
    shade.color_ramp.elements[0].position=.036
    shade.color_ramp.elements[0].color=(.431,.034,.009,1.)
    shade.color_ramp.elements[1].position=.491
    shade.color_ramp.elements[1].color=(1.,.771,.417,1.)
    shade.color_ramp.elements.new(.209).color=(1.,.184,.009,1.)
    link(mix.outputs[0],shade.inputs[0])
    link(shade.outputs[0],bs.inputs["Emission Color"])
    rng=random.Random(117)
    def flame(loc,w,h,phase,reach,flash):
        def shape(f):
            grid=[]
            for j in range(27):
                t=j/26.
                time=phase-.441*f+9.31*t
                pulse=.061*sin(.179*f+phase)+.17*sin(time*.319+2.17*t)
                row=[]
                for i in range(23):
                    a=i*tau/23
                    curl=sin(7*a+4.31*t+time*.513)
                    r=w*(1.-t**1.639)*(.89+.21*sin(time+.714)+.317*sin(3*a+time)+.21*curl)
                    z=h*t*(.913+pulse+.071*cos(5*a-7*t))
                    x=r*cos(a)+reach*t+.27*w*sin(4.7*t+time)
                    y=.917*r*sin(a)+.271*w*cos(16*t+phase-.33*f)
                    row.append((x,y,z))
                grid.append(row)
            return grid
        ob=skin("Gust",shape(1),mat,loop=True)
        ob.location=loc
        ob.visible_shadow=False
        ob.shape_key_add(name="Cut")
        for f in range(1,43,3):
            k=ob.shape_key_add(name="Updraught",from_mix=False)
            k.data.foreach_set("co",[c for row in shape(f) for p in row for c in p])
            for start in range(f-42,n+44,42):
                for t,v in ((-3,.0),(0,1.),(3,.0)):
                    k.value=v
                    k.keyframe_insert("value",frame=start+t)
        for f in range(1,n+5,5):
            wave=1.+.183*sin(f*.227+phase)+.13*sin(.591*f+phase)
            flare=1.+flash*exp(-((f-104.)/7.7)**2)
            key(ob,f,scale=(flare,1.,wave*flare))
        return ob
    for j,(x,y,z,w,h,d) in enumerate(((2.311,1.13,.981,.237,1.327,-.091),
            (2.296,1.917,.983,.294,1.314,.017),(2.666,1.717,2.731,.711,2.497,-.63),
            (2.177,2.36,2.57,.579,1.971,-.517),(2.09,2.311,1.214,.23,.94,-.139),
            (3.941,1.969,3.017,.869,3.419,-.751),(-2.447,2.19,2.531,.691,2.536,-.433),
            (-2.731,1.71,2.479,.577,3.191,-.671),(-1.31,12.53,.61,2.14,6.47,-1.61),
            (-.17,11.947,.47,1.99,5.337,-.771),(2.167,12.61,1.071,1.347,7.193,-1.41))):
        flame((x,y,z),w,h,rng.uniform(-4.,4.),d,.969 if j<2 else .13)
    for j in range(9):
        x,y,z=(2.11,1.31,2.73) if j<5 else (-2.014,1.841,2.991)
        smoke("Rolling smoke",(.171,.084,.043),(x+rng.uniform(-.31,.47),y+rng.uniform(-.41,.49),z),
              (2.794,2.931,2.897),1.91,(-1.401,.49,2.347),rng.randint(-41,81),119,rng.random())
    smoke("Spill",(.416,.171,.07),(1.81,1.47,1.613),(1.347,1.57,2.16),1.617,
          (-1.731,-.49,1.441),98,74,.117)
    hot=L.mat("Cinders",(.7,.09,.037),rough=.741,emit=(1.,.37,.053),emit_strength=5.37)
    cold=W.rivet()
    for i in range(417):
        start=rng.randint(-73,n)
        life=rng.randint(31,89)
        x,y,z=rng.uniform(-2.11,4.714),rng.uniform(-.391,8.61),rng.uniform(.517,4.13)
        r=rng.uniform(.002,.017)
        live=rng.random()<.73
        ob=L.ball("Grit",r,(x,y,z),hot if live else cold,1)
        ob.visible_shadow=False
        dx,dy,dz=-rng.uniform(1.47,4.31),rng.uniform(-1.131,.879),rng.uniform(1.,3.1) if live else -1.867
        w=rng.uniform(1.1,2.91)
        for u in (.0,.13,.39,.73,.94,1.):
            t=round(start+life*u)
            key(ob,t,(x+dx*u,y+dy*u+.137*sin(11*u),z+dz*u+.181*sin(9*u)),(121.*u,513.*u,311.*u),
                (.83,w,.317) if .0<u<1. else .001)
    S.mist((-2.19,2.161,.11,6.137,.0,4.71),.041,(.73,.416,.219))
    S.mist((-6.11,6.07,6.14,12.17,.0,7.13),.091,(.629,.417,.31))


def exposure(a,scene,n):
    fire=(1.,.319,.079)
    moon=(.394,.571,.91)
    panel((-.419,-2.437,2.837),(-.471,.241,1.251),113.,2.11,moon,False)
    panel((-1.181,.076,1.461),(-.173,.457,1.341),83.,.719,(1.,.641,.371),False)
    panel((1.171,-.713,1.671),(-.237,.493,1.614),67.,1.311,(1.,.694,.317),True)
    window=panel((1.781,1.371,1.631),(-.56,.313,1.081),417.,.94,fire,True)
    rim=panel((-1.673,2.361,3.17),(.217,.237,1.24),743.,1.131,(1.,.467,.079),True)
    glow=panel((.167,6.673,2.873),(-.146,2.491,1.873),1631.,2.31,fire,True)
    flare=panel((2.47,-.37,4.417),(.063,2.771,1.511),1147.,.83,(1.,.846,.587),False)
    panel((1.443,11.19,3.07),(-.134,6.21,1.211),1431.,2.719,fire,False)
    key_power(flare,[(1,.0),(7,.0),(9,1174.),(12,861.),(16,757.),(31,181.),(41,13.),(53,.0)])
    for i,(ob,p) in enumerate(((window,194.),(rim,449.),(glow,629.))):
        key_power(ob,[(f,p*(.94+.143*cos(f*.493+2.1*i)+.183*sin(f*.23+i)
                              +(.41 if not i else .13)*exp(-((f-104.)/6.7)**2)))
                      for f in range(1,n+1,3)])
    scene.view_settings.exposure=-1.71
    def shoot(f):
        h=V(a["bp"]["Head"][f-1])+V((-.031,-.063,.091))
        post=V(value(HOLD,f)[:3])+V((-.123,.0,.447))
        if f<39:
            eye=focus((-1.019,-2.417,1.319),(-.631,-1.479,1.197),(f-1.)/38.)
            aim=focus(post,h,value([(1,.851),(8,.61),(21,.31),(33,.419),(38,.63)],f))
            return eye,aim,38.+.051*f,-2.11+1.37*sin(.171*f),post
        if f<76:
            eye=focus((.079,-.471,1.364),(.237,-.391,1.493),(f-39.)/37.)
            target=focus(h,(.111,.137,1.357),.117)
            return eye,target,53.,1.441+.79*sin(.317*f),h
        if f<96:
            eye=focus((-.714,-1.063,1.391),(-.11,-.571,1.821),(f-76.)/20.)
            target=focus(h,(1.767,1.11,1.82),value([(76,.231),(81,.318),(89,.76),(95,.937)],f))
            return eye,target,32.,-3.3+.17*(f-76.)
        if f<114:
            k=damp(f,99,21,11)
            eye=(.461-.191*k,.441-.419*k,.891+.219*k)
            target=(1.941,1.436+.237*k,1.457+.141*k)
            return eye,target,39.,-3.-7.*k
        eye=focus((.439,-1.217,.944),(.113,-2.671,.799),(f-114.)/36.)
        target=focus(h,post,value([(114,.113),(127,.214),(134,.341),(150,.491)],f))
        return eye,target,28.,3.041-.141*(f-114.),post
    operate(scene,n,shoot,5.6,1.914)


def direct(s,scene,actors,n):
    W.wipe()
    a=actors["patient"]
    shirt(a,(.477,.381,.241),False,True)
    palm(a,"Right",[(f,1.,*grip(f)[1:]) for f in range(1,151)])
    palm(a,"Left",[(1,.71,(.17,-.61,-.63),(-.47,-.537,.19)),(25,1.,(.117,-.73,.681),(-.61,.17,.451)),
                    (52,1.,(-.079,-.937,.311),(-.77,.063,.331)),(91,.573,(.641,-.39,.017),(-.113,.17,.971)),
                    (102,1.,(-.831,.031,.317),(.0,.117,.961)),(112,1.,(-.917,-.017,.243),(.0,.291,.937)),
                    (123,.761,(.11,-.51,.914),(-.391,.817,.431)),(149,1.,(.141,-.517,.913),(-.531,.413,.214))])
    for j,(_,_,speed,_,_) in enumerate(MARCH):
        p=actors["extra"+str(j)]
        turn(p,n,[round(1+32*k/abs(speed)) for k in range(1,7) if 32*k/abs(speed)<145],3,4)
        if j==0:
            shirt(p,(.431,.319,.241),False,True)
        else:
            dress(p,"steel",False,False,-4,j==1)
    dress(actors["extra3"],"cap",False,False,-7,True)
    shirt(actors["extra4"],(.311,.237,.163),True)
    pea(actors["extra5"])

    crew=Assembly(n,97)
    for j in range(17):
        i,k=divmod(j,4)
        crew.place(-1.31+.861*k+.136*sin(j),6.916+.844*i+.107*cos(2.31*j),39.*sin(7.*j),
                   soldier=True,tall=.937+.11*abs(cos(j*4.2)),pavement=.0,gesture=[0,2,2,1,3][j%5])
    barrack(n)
    burning(n)
    board(n)
    exposure(a,scene,n)

ROLL={"ev_anarchy":(prepare,direct)}
