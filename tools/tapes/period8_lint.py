"""A damaged communication trench, sometime in August. One weight, a second.
The silhouette has to tell it. The binding is a structured piece of cloth
laid over the coat sleeve, pressed in by several wet turns of tape."""
from period8_tools import *
from period8_traverse import trench,slit,dust,S
from period8_weather import smoke
import period8_tunic as kit
from period8_action import turn as ease_turn
import random


def prepare(s):
    s["fx"].pop("lumps")
    s.update(light_scale=.778,ambient_scale=.237,collar_bone="Spine")
    s["set_opts"].update(seed=288,half=1.137,depth=1.774,sky_light=83,sun=.611,sign=None,
        no_clutter=True,firestep=False,shells=0,rain=False,
        mist=dict(h=2.171,d=.041,c=(.774,.729,.664)))
    actor(s,9,"weak",[(1,.171),(21,.464),(34,.312),(55,.591),(67,.867),(79,.684),
        (92,.312),(111,.381),(127,.71),(145,.911),(156,.79),(171,.271),(179,.741)],
        [(1,.491,.127),(14,.634,-.314),(29,.551,-.764),(41,.367,-.439),(53,.212,-.148),
         (67,.493,-.314),(78,-.182,.419),(99,-.166,-.11),(118,-.784,-.261),
         (129,-.784,-.714),(151,.132,.136),(166,-.397,.47),(174,.381,.091),(180,.542,-.307)],
        [17,36,67,87,113,147,171],hat=True,hair=False,
        gripL=[(1,.381),(14,.224),(24,.087),(32,.069),(38,.483),(54,.843),(82,.724),
               (112,.731),(124,.626),(137,.139),(145,.091),(160,.316),(180,.393)],
        gripR=[(1,.641),(36,.311),(67,.211),(79,.47),(129,.219),(148,.644),(176,.497)],
        lids=[(1,.13),(23,.41),(63,.217),(72,.581),(83,.12),(118,.296),(138,.716),(155,.081),(178,.563)])
    bend(s,pose("Head","x",(1,16),(24,24),(31,26),(39,16),(58,1),
            (73,21),(86,-4),(98,13),(132,21),(144,13),(158,-7),(174,9),(180,21)),
           pose("Head","y",(1,17),(23,29),(47,14),(67,4),(86,-4),(94,-14),
            (114,-19),(127,-27),(143,-14),(157,-33),(168,-16),(179,7)),
           pose("Spine","y",(1,9),(23,12),(46,8),(73,4),(92,-3),(124,-16),(151,-7),(169,4)),
           pose("RightArm","y",(1,-4),(37,-9),(62,-26),(78,-23),(97,-6),(135,-22),(179,-3)),
           pose("Spine02","x",(1,-4),(53,-1),(81,2),(119,3),(158,-6),(180,-4)))
    s["reach"]=[dict(bone="LeftForeArm",keys=[
        [1,[.481,2.396,1.013],.026],[17,[.367,2.396,1.168],.817],
        [27,[.493,2.27,1.184],.996],[36,[.451,2.24,1.128],1.],
        [44,[.447,2.238,1.113],1.],[68,[.447,2.219,1.113],1.],
        [88,[.447,2.132,1.113],1.],[103,[.447,1.943,1.113],1.],
        [121,[.447,1.802,1.113],1.],[129,[.447,1.779,1.113],1.],
        [138,[.439,1.664,1.147],.987],[145,[.396,1.593,1.121],.873],
        [153,[.319,1.571,1.097],.361],[177,[.411,1.487,1.126],.053]])]
    directions(s,"Through a broken beam we can see a man trying to get his weight off one shoulder. A cut across the path reveals how badly his coat no longer fits.",
        [(1,"heavy boot on a board, flies above the wire"),(23,"dry sleeves rub"),
         (31,"short step, a breath swallowed"),(38,"fingers find an iron stay"),
         (53,"wood gives a little"),(67,"jacket creaks as he hangs on"),
         (81,"boot on wood"),(88,"a new angle close enough to hear his breathing"),
         (94,"cloth tag starts to beat against his back"),(111,"dragged step and rail squeak"),
         (135,"palm scrapes free"),(148,"air catches in his throat"),
         (161,"hard step"),(171,"breathing through the mouth")],
        cuts=[88],dye="sepia",wear=1.019,splice_strength=.697)


def linen(a,n):
    arm=a["arm"]
    b=arm.data.bones["RightArm"]
    size=arm.matrix_local.to_scale().x
    shoulder=b.head_local*size
    down=(arm.data.bones["RightForeArm"].head_local*size-shoulder).normalized()
    out=V((0,1,0)).cross(down).normalized()
    back=down.cross(out).normalized()
    root=bind(a,"RightArm","Outer sleeve",shoulder)
    wool=layered("Worn through",(.036,.029,.022),(.231,.196,.106),5,.023,.836,0,.331)
    mat=layered("Linen",(.142,.109,.067),(.552,.472,.317),6,.018,.927,0,.179)
    seam=layered("Twill",(.084,.069,.046),(.411,.329,.223),8,.023,.798,0,.192)
    shadow=layered("Sweat",(.039,.018,.013),(.247,.129,.079),5,.022,.917)
    # Gauss bumps on a continuous tailored sleeve. The fore-and-aft turn
    # changes how much of the displacement is visible. Tape bears in across
    # the swell and runs to a frayed knot on the back.
    def bulge(h,t):
        shape=value([(-.128,.008),(-.119,.049),(-.091,.073),(-.057,.082),(.006,.092),
           (.046,.088),(.084,.094),(.126,.091),(.176,.088),(.205,.079),(.23,.074),(.245,.063)],h)
        u=max(.0,min(1.,(h+.128)/.053,(.245-h)/.046))
        r=shape+u*(.051*exp(-164*(h+.049)**2+1.51*(cos(t+.543)-1.))
                   +.099*exp(-198*(h-.049)**2+2.52*(cos(t-.24)-1.))
                   +.039*exp(-541*(h-.118)**2+3.93*(cos(t+.671)-1.))
                   +.0041*sin(11*t+22*h)+.0021*cos(17*t+28*h)+.0036*sin(63*h+1.27*cos(3*t)))
        for k in range(5):
            dist=h+.081-.059*k-.016*cos(t-3*k)
            r-=.014*exp(-2317*dist*dist)
        return max(.004,r)
    def surface(h,t,depth=.0):
        return down*h+(out*cos(t)+back*sin(t))*(bulge(h,t)+depth)
    rows=[[surface(-.128+.371*i/83,j*tau/64) for j in range(64)] for i in range(84)]
    sleeve=skin("Strained sleeve",rows,wool,root,True)
    sleeve.modifiers.new("Turn","SOLIDIFY").thickness=.004
    for j in range(19):
        a0=.037+j*.006
        prop(rope("Snag",[surface(a0+q*.009,-.179+.027*sin(j*.41)+.041*q,.0027)
                   for q in (i/5. for i in range(6))],seam,.00131),root)
    for k in range(5):
        def wrap(i,j):
            t=j*tau/96
            h=-.081+.059*k+.016*cos(t-3*k)+(i/15.-.5)*.081
            return surface(h,t,.007+.0022*k+.0017*sin(i*6+t*3)+.003*cos(i*pi/15))
        rows=[[wrap(i,j) for j in range(96)] for i in range(16)]
        band=skin("Turn of cloth",rows,mat if k%2 else seam,root,True)
        band.modifiers.new("Selvage","SOLIDIFY").thickness=.0024
        for edge in (0,15):
            prop(rope("Lint edge",rows[edge]+rows[edge][:1],mat,.0019),root)
    rng=random.Random(191)
    pin=surface(.066,.373,.013)
    loose=prop(pivot("Loose end",pin),root)
    prop(L.ball("Knot",.023,(.0,.0,.0),seam,2,(.82,1.27,.971)),loose)
    for j in range(3):
        prop(rope("Knot",[(.019*cos(t),.007*j,.019*sin(t)) for t in (i*tau/28 for i in range(29))],
             mat,.0052),loose)
    for j in range(2):
        q=.113+.036*j
        rows=[]
        for i in range(15):
            u=i/14
            rows.append([(-.064*u+.013*sin(u*5),.097*u-.031*j*u+.014*k+.004*sin(u*11),-q*u+.012*sin(k*3+u*4))
               for k in range(-1,2)])
        skin("Flapping ends",rows,mat if j else seam,loose)
        for k in range(13):
            p=V(rng.choice(rows[-1]))
            prop(rope("Fray",[p,p+V((.0,.006,.014)),p+V((rng.uniform(-.013,.013),.011,-rng.uniform(.013,.038)))],
                     seam,.00073),loose)
    for f in range(1,n+1,3):
        gust=value([(1,.218),(81,.279),(97,1.),(131,.671),(158,.178),(179,.462)],f)
        key(loose,f,angles=(11+gust*13*sin(.494*f),gust*22*sin(.356*f),17*sin(.401*f)))
    # Second seam at the temple, with a lopsided crown. Keep the eyes
    # clear of the lowest turn. The roll cuts under the mastoid.
    hat=bind(a,"Head","Temple",arm.data.bones["Head"].head_local*size+V((.0,-.042,.099)))
    def cloth(h,t,edge=.0):
        v=sin(t)
        u=max(.0,min(1.,(h+.047)/.082,(.129-h)/.039))
        p=value([(-.049,.068),(-.031,.081),(.017,.093),(.046,.092),
                 (.079,.078),(.093,.067),(.11,.049),(.123,.027),(.129,.001)],h)
        r=p+u*(.0261*exp(-312*(h-.039)**2+4.01*(cos(t-3.481)-1.))
             +.015*exp(-591*(h-.084)**2+2.971*(cos(t-3.067)-1.)))
        r+=edge+.0024*sin(t*11+h*67)
        return (r*cos(t),1.164*r*sin(t)+.003,h-.031*v+.0041*cos(t))
    rows=[[cloth(-.027+i*.155/45,tau*j/68,.003) for j in range(68)] for i in range(46)]
    skin("Head cloth",rows,seam,hat,True)
    for k in range(4):
        def turn(i,j):
            t=j*tau/84
            return cloth(-.017+.028*k+.005*sin(t+k*3)+.0041*i,t,.006+.0024*k+.0011*sin(5*i))
        rows=[[turn(i,j) for j in range(84)] for i in range(12)]
        roll=skin("Wrap",rows,mat if k%2 else seam,hat,True)
        roll.modifiers.new("Knit","SOLIDIFY").thickness=.002
        prop(rope("Felled edge",rows[0]+rows[0][:1],mat,.0015),hat)


def broken(s,n):
    h,end,d=trench(s,n,288)
    wood=S.M_timber()
    dark=layered("Rail iron",(.021,.021,.016),(.246,.207,.139),7,.021,.413,.673)
    slit(-1.097,3.877,1.582,27)
    post=slit(.734,3.139,1.981,-23)
    # An improvised iron handrail, polished where palms travel. At the base
    # an old support has given way. Look through the splintered end.
    rod("Iron rail",(.541,.916,1.069),(.541,2.773,1.069),.022,dark)
    for y in (.95,2.63):
        box("Rise",(.081,.093,.954),(.581,y,.476),wood)
        rod("Collar",(.541,y,1.069),(.541,y,.878),.031,dark)
        rod("Web",(.541,y,.918),(.594,y,.776),.019,dark)
        prop(L.cyl("Rail stop",.033,.061,(.541,y,1.069),dark,18,(90,0,0)))
    def split(p,q,width):
        axis=V(q)-V(p)
        base=pivot("Split support",p)
        base.rotation_mode="QUATERNION"
        base.rotation_quaternion=axis.to_track_quat("Z","Y")
        box("Beam",(width,width,axis.length),(.0,.0,axis.length*.5),wood,base,edge=.009)
        r=random.Random(43)
        for i in range(42):
            x,y=r.uniform(-.47,.47)*width,r.uniform(-.47,.47)*width
            prop(rod("Split",(x,y,axis.length-.071),(x+.041*sin(i),y+.017*cos(i),axis.length+r.uniform(.031,.29)),
                     r.uniform(.006,.021),wood,.001),base)
    split((1.044,1.101,1.877),(.616,1.256,.306),.184)
    split((-.97,2.287,.086),(-.835,1.842,1.02),.201)
    dust(51,(.56,2.389,1.23),(.044,.016,-.982),21,41,.198,22)
    smoke("Wind",(.517,.468,.374),(-.581,4.044,1.289),(2.311,1.364,1.636),
           1.17,(.931,-.3,.116),-52,270,.617)


def direct(s,scene,actors,n):
    a=actors["patient"]
    ease_turn(a,n,(81,161),before=5,after=4)
    kit.dress(a,False,False,brace=True,collar=.587)
    palm(a,"Left",[(1,.0,(.327,-.114,-.963),(-.619,-.704,.004)),
        (20,.87,(.673,-.491,-.253),(-.613,-.621,.371)),
        (32,.993,(.965,-.139,-.184),(-.115,-.951,.196)),
        (38,1.,(1.,.0,.0),(.0,-1.,.0)),(131,1.,(1.,.0,.0),(.0,-1.,.0)),
        (147,.81,(.791,.074,-.374),(.0,-.978,.193)),
        (156,.17,(.463,.071,-.816),(.02,-.975,.273)),(172,.0,(.211,.061,-.896),(.018,-.93,.33))])
    linen(a,n)
    broken(s,n)
    panel((.874,2.541,1.852),(.17,2.279,1.487),32,.712,(1.,.761,.474))
    panel((-.748,1.068,1.771),(.013,1.935,1.373),23,1.379,(.91,.964,1.))
    panel((-.266,2.954,2.207),(.0,1.873,1.276),88,1.19,(1.,.849,.648))
    scene.view_settings.exposure=-.524
    def relief(f):
        head=a["bp"]["Head"][f-1]
        arm=a["bp"]["RightArm"][f-1]+V((-.071,-.041,.0))
        if f<88:
            eye=value([(1,(.309,.341,.874)),(29,(.124,.537,.981)),
                 (54,(.172,.591,1.037)),(87,(.173,.596,1.226))],f)
            aim=value([(1,(.369,2.456,1.217)),(32,(.254,2.336,1.254)),
                 (51,(.212,2.24,1.243)),(78,(.127,2.138,1.317)),(87,(.11,2.13,1.327))],f)
            at=focus(a["bp"]["LeftHand"][f-1],head,value([(1,.719),(24,.231),(37,.011),(63,.139),(84,1.)],f))
            return eye,aim,41,-.317,at
        eye=value([(88,(-.788,2.599,1.463)),(103,(-.87,2.304,1.504)),
                   (127,(-.871,1.892,1.511)),(154,(-.74,1.25,1.484)),(180,(-.517,.71,1.503))],f)
        aim=focus(arm,head,value([(88,.079),(116,.019),(135,.319),(157,.836),(180,.736)],f))
        aim.z+=value([(88,-.093),(109,-.031),(135,.031),(166,.038)],f)
        return eye,aim,39,1.761,aim
    operate(scene,n,relief,4.617,.481)


ROLL={"sy_tumours":(prepare,direct)}

