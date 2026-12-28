"""On the approaches. A small iron steamer coasts through the last light.
The trough follows its stern; the sea and the hull continue to rise separately."""
from mathutils import Euler
import random
import numpy as np
from period8_tools import *
from period8_weather import smoke

BLACK=(.018,.022,.024)
WATER=-6.5


def channel(scene,n):
    sea=layered("Sounding",(.009,.021,.036),(.109,.177,.236),11,.053,.286,.357)
    foam=layered("Swell",(.112,.153,.179),(.413,.499,.537),7,.023,.467)
    m=sea.node_tree
    core=m.nodes.get("Principled BSDF")
    core.inputs["Emission Color"].default_value=(.012,.018,.031,1.)
    core.inputs["Emission Strength"].default_value=.877
    for ob in scene.objects:
        if ob.name.startswith("sea_plane"):
            ob.location.z-=.76
            ob.data.materials[0]=sea
    # A polar grid points all the resolution at the water the two
    # lenses see from the gallery. Deep-water waves travel at different
    # speeds, and ride on the same underlying swell throughout.
    phi,r=np.meshgrid(np.linspace(-.226,2.367,279),np.linspace(.061,1.,184)**1.23*66.)
    x,y=np.cos(phi)*r,np.sin(phi)*r
    pts=np.stack((x,y,np.full_like(x,WATER)),axis=-1)
    top=skin("A short sea",pts.tolist(),sea)
    top.data.flip_normals()
    top.shape_key_add(name="Soundings")
    values=[(.268,6.241,-.441,.682),(.183,4.694,.183,.951),(.114,3.376,1.496,1.241),
            (.089,2.183,2.001,1.817),(.047,.894,.922,2.872),(.074,1.746,-.572,2.483)]
    for j,(h,len_,ang,speed) in enumerate(values):
        heading=(cos(ang)*x+sin(ang)*y)*tau/len_
        for b in (0,1):
            keyframe=top.shape_key_add(name="Swell",from_mix=False)
            keyframe.slider_min=-1.
            movement=np.sin(heading+b*pi/2)
            wave=np.stack((x-.31*h*cos(ang)*movement,y-.31*h*sin(ang)*movement,
                           WATER+h*np.cos(heading+b*pi/2)),axis=-1)
            keyframe.data.foreach_set("co",wave.astype(np.float32).ravel())
            for f in range(1,n+8,6):
                keyframe.value=cos(j*.531-f*speed/30.-b*pi/2.)
                keyframe.keyframe_insert("value",frame=f)
    # Wind tears little strips off the crests. Most of the water
    # stays black. The engine wash belongs to the ship, separately.
    rng=random.Random(174)
    for j in range(131):
        x,y=rng.uniform(-4.,36.),rng.uniform(8.,38.)
        length=rng.uniform(.53,2.74)
        a=rng.uniform(-.943,-.391)
        width=.034+rng.random()*.104
        strip=skin("White water",[[((q*length),z*width*sin(pi*q)+.047*sin(9*q),.034*cos(17*q))
                      for z in (-.61,.482)] for q in (i/9 for i in range(10))],foam)
        f0=rng.randrange(-16,n)
        for f in (1,f0-1,f0+5,f0+17,f0+26,n):
            t=(f-f0)/30.
            key(strip,f,(x-.861*t,y-1.02*t,WATER+.31+.091*sin(t*3+j)),(0,0,a*57),
                max(.001,sin((f-f0)*pi/26.)) if f0<=f<f0+26 else .001)


def position(f):
    return V((13.07+f*.068,31.37-.049*f,WATER+.21*sin(.088*f)+.072*sin(f*.179)))


def angle(f):
    return (3.79*sin(f*.053+.41),1.853*sin(f*.113-.81)+.48*cos(f*.301),-35.21+1.13*sin(f*.027))


def bank(name,color,energy,at):
    mat=L.mat("Port "+name,color,rough=.27,emit=color,emit_strength=energy)
    strength=mat.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"]
    for f,w in ((1,.958),(at-8,.965),(at-3,1.),(at,.076),(at+3,.015),(at+5,0.)):
        strength.default_value=w*energy
        strength.keyframe_insert("default_value",frame=f)
    return mat


def hull(body,n):
    iron=layered("Plates",(.013,.019,.024),(.037,.048,.049),6,.019,.617,.328)
    black=L.mat("Stack",BLACK,rough=.537)
    red=layered("Freeboard",(.037,.014,.009),(.121,.056,.031),8,.024,.801)
    wood=layered("Wheelhouse",(.043,.029,.021),(.28,.226,.172),6,.008,.736)
    coat=layered("Whitewash",(.108,.118,.119),(.411,.421,.409),3,.008,.817)
    rope_mat=L.mat("Ship's lines",(.026,.023,.021),rough=.81)
    # Full breadth at the wheelhouse. Raked stem; high forecastle.
    sections=[(-7.327,-6.117,.043,1.641),(-7.26,-6.1,.82,1.626),(-6.491,-5.773,1.242,1.571),
            (-5.721,-5.193,1.461,1.47),(-4.372,-4.128,1.572,1.423),(-2.,-2.,1.626,1.397),
            (1.,1.,1.645,1.413),(2.237,2.21,1.591,1.472),(3.713,3.602,1.437,1.523),
            (4.287,4.166,1.293,1.597),(5.162,4.814,1.057,1.692),(6.134,5.639,.74,1.853),
            (7.441,6.539,.29,2.016),(8.146,7.127,.011,2.161)]
    def skin_line(side,u):
        return [(x+(keel-x)*u*u,side*(1.-.11*u-.431*u**4)*breadth,z+(-1.311-z)*u)
                 for x,keel,breadth,z in sections]
    for side in (-1,1):
        skin("Hull", [skin_line(side,u) for u in (.0,.096,.241,.541,.731,.91,1.)],iron,body)
        skin("Paint line",[[(x,y+side*.014,z) for x,y,z in skin_line(side,u)] for u in (.43,.51,.74)],red,body)
        prop(rope("Rubbing strake",skin_line(side,.046),black,.036),body)
        prop(rope("Rail",[(x,y,z+.371) for x,y,z in skin_line(side,.0)],iron,.021),body)
        for x,keel,breadth,z in sections[1:-1]:
            prop(rod("Stanchion",(x,side*breadth,z),(x,side*breadth,z+.381),.024,black),body)
    skin("Topside",[skin_line(-1,0.),skin_line(1,0.)],wood,body)
    def solid(name,size,p,m=iron,tilt=(0.,0.,0.),roll=.01):
        return box(name,size,p,m,body,rot=tilt,edge=roll)
    def post(name,p,end,r=.029,m=iron,r2=None):
        return prop(rod(name,p,end,r,m,r if r2 is None else r2),body)
    def cylinder(name,r,h,p,m=iron):
        return prop(L.cyl(name,r,h,p,m,32),body)
    solid("Poop deck",(2.73,2.61,.581),(-5.347,0.,1.681))
    solid("Stern roof",(2.86,2.791,.127),(-5.347,0.,2.021),wood)
    solid("Saloon",(6.649,2.671,1.176),(-.728,.0,1.962),coat)
    solid("Aft deck",(6.721,2.983,.163),(-.711,.0,2.572),black)
    solid("Flat",(6.831,3.087,.096),(-.711,.0,2.719),wood)
    solid("Bridge",(2.081,2.173,1.26),(.637,.0,3.363),wood)
    solid("Bridge cap",(2.273,2.474,.131),(.632,.0,4.026),coat)
    for sign in (-1,1):
        y=sign*1.491
        post("Saloon rail",(-3.947,y,3.216),(2.52,y,3.216),.023)
        for i in range(11):
            x=-3.964+i*.637
            post("Stanchion",(x,y,2.721),(x,y,3.216),.017)
        solid("Spray wing",(.637,.742,.513),(1.36,y,2.977),coat)
        solid("Running bridge",(.974,.91,.078),(1.032,y,2.811),black)
    chimney=(-1.293,.0,2.717)
    top=(-1.734,.0,5.879)
    post("Raked funnel",chimney,top,.562,black)
    post("Livery",(-1.529,.0,4.36),(-1.645,.0,5.19),.585,red)
    post("Lip",(-1.721,.0,5.794),top,.582,black)
    for x in (-.499,-2.361):
        cylinder("Vent",.149,.997,(x,.0,3.273),coat)
        prop(L.ball("Cowl",.216,(x,.0,3.693),coat,2),body)
        post("Mouth",(x+.072,.0,3.691),(x+.27,.0,3.691),.159,red,.171)
    for x in (-4.546,4.38):
        high=7.233 if x<0 else 8.152
        post("Mast",(x,.0,1.531),(x-.487,0,high),.082,wood,.044)
        post("Yard",(x-.314,-.973,high-.87),(x-.314,.973,high-.87),.036,wood)
        for dy in (-1,1):
            end=(x+(.153 if x<0 else -.21),dy*1.294,1.785)
            post("Shroud",(x-.401,.0,high-.669),end,.014,rope_mat)
        bow=7.973 if x>0 else -7.291
        post("Forestay",(x-.473,.0,high-.091),(bow,.0,2.09),.018,rope_mat)
        p=(x-.17,.0,2.773)
        q=(x+(-1.793 if x<0 else 1.823),.0,3.51)
        post("Derrick",p,q,.063,wood)
        post("Lift",q,(x-.371,.0,high-.568),.012,rope_mat)
        post("Fall",q,(q[0],q[1],2.1),.011,rope_mat)
    prop(rope("Signal halyards",[(x-5.09,.0,7.18+x*.101-.381*sin(x*pi/9.)) for x in (i*.45 for i in range(21))],
              rope_mat,.015),body)
    for side in (-1,1):
        root=prop(pivot("Boat chocks",(-2.461,side*1.166,3.297)),body)
        rings("Boat",[(.781,.183,-.166),(1.108,.282,-.021),(1.187,.333,.093),
              (1.097,.292,.056),(.886,.213,-.101)],coat,root,28,
              lambda p,r,i:(p[0],p[1],p[2]+.154*cos(r)**4))
        for sign in (-1,1):
            x=-2.461+sign*.841
            post("Davit",(x,side*1.422,2.679),(x,side*1.422,3.912),.034,coat)
            post("Jib",(x,side*1.422,3.912),(x,side*1.113,4.021),.033,coat)
            post("Haul",(x,side*1.113,4.021),(x,side*1.113,3.364),.011,rope_mat)
    for x in (-5.63,5.291):
        solid("Hatch",(1.372,1.44,.207),(x,0,2.12 if x<0 else 1.811),wood)
    # Three distinct electrical circuits and an independent mast lamp.
    side=bank("running",(.412,1.,.564),3.441,95)
    aft=bank("saloon",(.987,.611,.316),5.261,82)
    fore=bank("bunks",(.981,.873,.635),3.187,88)
    bridge=bank("pilot",(.991,.822,.557),7.561,98)
    mast=bank("mast",(.964,.918,.838),11.329,105)
    for i in range(9):
        x=-3.416+i*.646
        solid("Saloon window",(.409,.063,.472),(x,-1.338,2.026),black)
        solid("Warm glass",(.325,.038,.352),(x,-1.373,2.026),aft if i<5 else fore)
        solid("Mullion",(.021,.028,.374),(x,-1.397,2.026),iron)
    for i in range(12):
        x,y,z=skin_line(-1,.163)[i+1]
        post("Port rim",(x,y+.08,z),(x,y-.04,z),.141,iron)
        post("Port light",(x,y,z),(x,y-.049,z),.087,aft if i<6 else fore)
    for j in range(3):
        solid("Pilot's glass",(.465,.06,.517),(.036+.599*j,-1.089,3.521),bridge)
    prop(L.ball("Starboard",.153,(1.337,-1.826,3.358),side,3),body)
    prop(L.ball("Mast lantern",.179,(3.901,.0,8.114),mast,3),body)
    for label,q,c,power,at in (("Running lamp",(1.437,-1.949,3.327),(.422,1.,.613),119.,95),
                              ("Mast lamp",(3.923,-.06,8.131),(1.,.873,.722),871.,105),
                              ("Bunk light",(-1.081,-1.794,2.118),(1.,.688,.451),182.,87)):
        lamp=prop(L.light(label,"POINT",q,c,power,.281,shadow=False),body)
        key_power(lamp,[(1,power),(at-5,power),(at,.013*power),(at+3,0.)])
    # The vessel keeps running even as her lights fail.
    for f in range(1,n+4,2):
        key(body,f,position(f),angle(f))


def wash(n):
    r=random.Random(2719)
    foam=layered("Breakwater",(.159,.221,.264),(.509,.617,.647),3,.044,.48)
    pale=L.mat("Spindrift",(.288,.328,.352),rough=.793)
    m=foam.node_tree.nodes.get("Principled BSDF")
    m.inputs["Emission Color"].default_value=(.11,.142,.151,1.)
    m.inputs["Emission Strength"].default_value=.62
    base=pivot("Wake",(0,0,0))
    for f in range(1,n+3,2):
        x,y,z=position(f)
        key(base,f,(x,y,WATER+.028+.084*sin(.089*f)),(.0,.0,angle(f)[2]))
    for i in range(251):
        d=r.choice((-1.,1.))
        x=r.uniform(-18.137,7.26)
        y=(.744+.131*(7.81-x)+r.uniform(-.391,.741))*d
        p=prop(L.ball("Froth",r.uniform(.027,.095),(x,y,.0),foam,1),base)
        for f in range(1,n+8,8):
            t=f*.135
            w=1.163+.461*sin(t+3.7*i)
            key(p,f,(x+.517*sin(t*.327+i),y+.091*sin(t*.422-i),.179*cos(t+1.114*i)),
                  (0.,12*sin(t+i),-d*9.183),scale=(w*4.916,w*1.419,1.482*w))
    for j in range(78):
        at=r.randint(-5,n)
        p=prop(L.ball("Bow splash",r.uniform(.02,.076),(.0,.0,.0),pale,1),base)
        q=V((6.565+r.random()*.963,-.789-r.random()*.193,.129))
        v=V((-1.39-r.random(),-.51-r.random()*1.3,1.36+2.186*r.random()))
        for f in range(at-1,at+21,2):
            t=(f-at)/30.
            key(p,f,q+t*v+V((0.,0.,-4.9*t*t)),scale=1. if 0<t<.557 else .001)
    # Release of steam from the whistle just ahead of the funnel.
    for at in (98,101,105):
        p=position(at)+Euler(tuple(map(radians,angle(at)))).to_matrix()@V((.061,-.291,4.016))
        smoke("Whistle",(.937,.943,.977),p,(1.236,.811,1.741),10.633,
              (-.918,.0,1.682),at,27,phase=.157*at,anis=.044)
    # Exhaust is left in world space and torn astern by the wind.
    for j,at in enumerate(range(-64,n,14)):
        p=position(at)+Euler(tuple(map(radians,angle(at)))).to_matrix()@V((-1.73,0,5.931))
        smoke("Coal smoke",(.056,.059,.063),p,(2.751,1.491,1.917),2.732,
              (-3.771,.751,3.141),at,89,phase=j*.31,anis=.179)


def light(scene,n):
    channel(scene,n)
    ship=pivot("Night steamer",(0.,0.,0.))
    hull(ship,n)
    wash(n)
    # Moonlight catches the wave tops. The distant islands are all black.
    L.light("Offing","SUN",(0,0,23),(.541,.709,.998),.347,rot=(73,0,-117),shadow=False)
    basalt=layered("Bare islands",(.018,.014,.013),(.083,.064,.051),3,.014,.86)
    rng=random.Random(2791)
    for j in range(32):
        t=.348+.061*j
        d=54.+rng.random()*2.71
        size=rng.uniform(.711,2.481)
        L.ball("Skerry",size,(d*cos(t),d*sin(t),WATER-.354),basalt,1,(1.758,1.317,.79))

