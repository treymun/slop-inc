"""Four incident films recorded along the supply traverse."""
from period8_tools import *
from period8_traverse import trench,S,slit,dust,conduit,board_sign
import period8_tunic as kit
from period8_weather import smoke
import random


def _prepare_dry(s):
    s.update(ambient_scale=.23,light_scale=.937,pos=[.1,.6,.041])
    s['set_opts'].update(sign=None,seed=208,sun=2.38,sky_light=146,depth=1.711,half=1.486,
         no_clutter=True,firestep=False,skin="sand",iron=False)
    s["fx"].pop("sweat")
    s['props']['swarm'].update(centers=[[.1,.58,1.58],[-.394,.374,.949]],count=16,radius=.318,size=.0031)
    actor(s,7,"pain",[(1,.26),(14,.41),(46,.69),(64,.867),(82,.51),(96,.97),(117,.81),(146,.607)],
        [(1,-.69,-.51),(19,.23,-.34),(48,.5,-.22),(72,-.41,-.21),(93,-.75,-.54),
         (119,.21,.29),(138,-.68,-.31)],[11,38,60,84,122],hat=False,
        gripL=[(1,.33),(27,.44),(61,.723),(89,.49),(112,.81),(139,.09)],
        gripR=[(1,.368),(21,.21),(47,.087),(66,.53),(94,.28),(137,.71)])
    bend(s,pose("Head","y",(1,-24),(26,-12),(64,-17),(92,-32),(116,-11),(146,-59)),
        pose("Head","x",(1,17),(32,2),(57,-7),(85,0),(106,1),(125,-13),(145,-4)),
        pose("Spine01","x",(1,6),(23,8),(44,1),(83,6),(123,-3),(144,3)),
        pose("Spine","y",(1,-6),(19,-21),(37,-9),(76,-3),(95,-17),(121,-16),(144,-3)))
    s['reach']=[dict(bone="RightForeArm",keys=[
        [1,[-.098,.479,.934],.87],[11,[-.202,.426,1.144],1.],[19,[-.246,.483,1.249],1.],
        [24,[-.184,.464,1.207],1.],[36,[-.133,.413,1.075],1.],[59,[-.136,.51,.947],.97],
        [109,[-.184,.518,.897],.91],[141,[-.134,.526,.883],.77]]),
        dict(bone="LeftForeArm",keys=[[1,[.294,.469,1.178],.24],[25,[.243,.396,1.357],.83],
            [45,[.19,.418,1.419],.92],[64,[.16,.482,1.472],.81],[87,[.131,.477,1.437],.842],
            [106,[.15,.472,1.404],.76],[129,[.193,.379,1.278],.764],[148,[.323,.389,1.132],.86]])]
    directions(s,"A depot camera checks the standpipe. His sleeve knocks an empty dipper and there is only one last drop.",
        [(1,'hot wind at the depot'),(8,'dry squeak from brass'),
         (18,'sleeve catches tin dipper'),(26,'tin knocks wood'),(35,'smaller tick'),
         (44,'a single drop'),(62,'cloth pulled hard at the neck'),(84,'insects near lens'),
         (117,'catch of breath'),(142,'unsteady foot')],wear=.91,dye='amber',edge_flare=1.21)


def _hydrant(n):
    steel=layered("Iron cistern",(.021,.019,.013),(.119,.091,.063),9,.019,.54,.5)
    bronze=layered("Green brass",(.088,.064,.027),(.421,.297,.121),8,.017,.46,.72)
    tin=layered("Mottled zinc",(.122,.112,.079),(.479,.467,.415),5,.007,.431,.413)
    wood=layered("Ebonised oak",(.014,.011,.008),(.132,.085,.042),4,.009,.88)
    board=pivot("Standpipe",(-.401,.581,0),4)
    for i in range(5):
        box("Boards",(.139,.098,1.572),(-.142*i,0,.788),wood,board,edge=.004)
        for z in (.479,1.478):
            prop(L.cyl("Fixing",.008,.006,(-.142*i,-.051,z),steel,12,(90,0,0)),board)
    for z in (.468,1.478):
        box("Bracing",(.684,.059,.12),(-.261,.059,z),wood,board)
    post=prop(pivot("Cold tap",(-.229,-.083,0)),board)
    prop(L.cyl("Feed",.041,1.246,(0,0,.623),steel,32),post)
    for z in (.27,.381,.955,1.167,1.24):
        prop(rolled(L.cyl("Collar",.059,.021,(0,0,z),bronze,28),.0034),post)
    prop(rope("Delivery",[(0,0,1.239),(0,-.011,1.264),(0,-.035,1.275),(0,-.181,1.275),
          (0,-.196,1.265),(0,-.212,1.242),(0,-.212,1.211)],bronze,.024),post)
    prop(L.cyl("Spigot",.028,.026,(0,-.212,1.213),bronze,22),post)
    prop(L.cyl("Mouth",.02,.004,(0,-.212,1.2),steel,22),post)
    prop(L.cyl("Valve",.023,.092,(0,-.106,1.309),bronze,24),post)
    prop(L.cyl("Handle",.011,.12,(0,-.106,1.357),steel,20,(0,90,0)),post)
    for x in (-.058,.058):
        prop(L.ball("Tee",.018,(x,-.106,1.357),bronze,2),post)
    wash=prop(pivot("Basin",(-.229,-.119,.786)),board)
    rings("Bucket",[(.073,.078,-.17),(.11,.117,-.053),(.121,.126,0),(.124,.127,.009),
          (.119,.122,.011),(.114,.118,-.008),(.076,.078,-.161),(.006,.006,-.161)],steel,wash)
    for j in range(2):
        prop(rope("Handle",[(.114*cos(t),-.073-.073*sin(t),-.042+j*.016)
              for t in (i*pi/17 for i in range(18))],bronze,.004),wash)
    liquid=L.mat("Last drop",(.29,.356,.376),rough=.083,metal=.338,emit=(.63,.671,.784),emit_strength=.37)
    drip=prop(L.ball("Bead",.0067,(0,-.212,1.19),liquid,3),post)
    for f in range(1,48):
        w=min(1,.204+f*.019)
        t=max(0,f-35)/30
        key(drip,f,(0,-.212,1.198-.008*w-4.905*t*t),scale=(w,w,1.6*w) if f<46 else .001)
    # Wire cup hangs free of the board on its sling. A ring scrapes the board twice.
    prop(rod("Peg",(.046,-.04,1.408),(.046,-.121,1.408),.008,bronze),board)
    line=prop(pivot("Dipper hook",(.046,-.1,1.408)),board)
    short=L.mat("Dipper tape",(.122,.066,.027),rough=.713)
    for j in (-1,1):
        box("Tape",(.017,.007,.118),(.019*j,0,-.053),short,line,(0,-15*j,0))
        prop(L.cyl("Stud",.005,.009,(.029*j,0,-.093),bronze,16,(90,0,0)),line)
    cup=prop(pivot("Empty dipper",(0,0,-.151)),line)
    rings("Tin",[(.004,.004,-.059),(.061,.06,-.057),(.065,.065,-.05),
            (.067,.066,.061),(.07,.069,.063),(.068,.067,.066),(.064,.064,.063),
            (.062,.061,-.048),(.056,.057,-.053),(.004,.004,-.053)],tin,cup)
    prop(rope("Dipper handle",[(.055,0,.041),(.082,0,.04),(.101,0,.023),
         (.101,0,-.019),(.091,0,-.036),(.059,0,-.039)],steel,.0056),cup)
    for f in range(1,n+1,2):
        key(line,f,angles=(-5-18*abs(damp(f,17,18,17)),3+24*damp(f,18,23,21),-9+13*damp(f,18,14,16)))


def _dry(s,scene,actors,n):
    a=actors['patient']
    kit.dress(a,False,True,True)
    half,end,h=trench(s,n,208,wire=False)
    _hydrant(n)
    # The same strap that touches the bucket darkens with sweat.
    strap=layered("Wicking strap",(.037,.033,.019),(.21,.174,.094),6,.014,.81)
    patch=bind(a,'Spine','Damp mark')
    skin("Shoulder strap",[[(-.162+t*.026+q*.04,-.128+.06*(t-.44)**2,1.347-.207*t)
         for q in (0.,.5,1.)] for t in (j/8 for j in range(9))],strap,patch)
    # A strip of canvas on the far rungs passes over the operator.
    cloth=layered("Canvas Sun",(.248,.187,.117),(.589,.523,.419),7,.011,.92)
    for j in range(5):
        box("Rung",(2.84,.086,.102),(0,1.249+j*.792,2.243),S.M_timber(),rot=(0,.061,3.3))
    sheet=skin("Shade",[[(-1.41+i*.141,.956+j*.179,2.18+.024*sin(1.97*i)-.224*sin(pi*i/20))
           for i in range(21)] for j in range(20)],cloth)
    sheet.modifiers.new("Seam","SOLIDIFY").thickness=.006
    for j in range(6):
        dust(2+j*22,(.114,.201,1.228),(.75,.436,.126),19,j,.274,35,11)
    panel((.686,1.314,1.874),(.14,.54,1.447),64,.487,(1,.83,.638))
    panel((-.77,-.277,1.822),(-.11,.44,1.236),22,.844,(1,.874,.696),False)
    scene.view_settings.exposure=-.42
    def thirsty(f):
        q=a['bp']['Head'][f-1]
        loc=value([(1,(-.383,-.619,1.353)),(22,(-.349,-.674,1.315)),(49,(-.37,-.758,1.329)),
                   (78,(-.392,-.94,1.489)),(124,(-.225,-.912,1.481)),(149,(-.16,-.992,1.423))],f)
        aim=value([(1,(-.448,.439,1.227)),(17,(-.386,.461,1.214)),(38,(-.458,.457,1.133)),
              (51,(-.317,.421,1.226)),(74,(.062,.642,1.439)),(105,(.072,.657,1.48)),(141,(-.062,.558,1.432))],f)
        return loc,aim,47,1.129,focus((-.447,.347,1.259),q,value([(1,0),(45,0),(65,.985)],f))
    operate(scene,n,thirsty,4.21,.68)


ROLL={'sy_sweating':(_prepare_dry,_dry)}
