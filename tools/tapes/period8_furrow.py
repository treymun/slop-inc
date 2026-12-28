"""Return to open country. A winter cart track, a broken church on the
skyline, pools with submerged edges, sun through telegraph wires.
"""
from period8_tools import *
from period8_traverse import S
from period8_weather import smoke
import random


def open_country(s,seed,winter):
    s["set_opts"].update(seed=seed,dress=False,shells=0,fill=67.,sun=1.73 if winter else 1.12,
          mist=dict(h=1.61,d=.061 if winter else .046,c=(.716,.627,.559)))
    s.update(light_scale=.742,ambient_scale=.163,collar_bone="Spine")


def track(n,winter,seed):
    rng=random.Random(seed)
    for ob in bpy.context.scene.objects:
        if ob.name.split('.')[0] in ("ground","rim","crater_water","stump","horizon","sky_top"):
            ob.hide_render=True
    clay=layered("Clay of the lane",(.031,.023,.014),(.162,.106,.064),18,.119,.637)
    dried=layered("Baked ridges",(.047,.021,.006),(.211,.153,.087),19,.093,.831)
    broken=layered("Sod",(.016,.011,.007),(.094,.063,.036),13,.037,.816)
    wet=layered("Wet tracks",(.073,.071,.063),(.173,.129,.091),11,.039,.137,.467)
    sky=bpy.data.objects.get("sky")
    if sky:
        sky.scale.y*=1.63
    def road(x,y):
        c=min(1.,max(.0,max(abs(x-.181)-.997,abs(y-.073)-1.479)))
        cut=sin(x*2.157+y*.317)+.91*cos(x*3.171+y*.31)
        z=.001+.128*c*(cut+.58*cos(y*3.4-x*.31)+.4*sin(y*5.713))+.028*c*c+.009*y*c
        if y<2.5:
            z-=.047*min(1.,max(.0,(abs(x)-.436)*2.31))*(.5+.5*cos(x*22.-.41*y))
        if x>1.61 and y<1.371:
            z+=.143
        return z
    # Uneven road substrate. Levelling follows the wheel tracks through
    # the passage nearest the lens, without raising the heels.
    rows=[]
    for j in range(172):
        y=-5.761+.153*j
        row=[]
        for i in range(133):
            x=-11.221+i*.168
            z=road(x,y)
            row.append((x,y,z+rng.uniform(-.002,.002)+max(.0,min(.038,(abs(x)-1.24)*.02))*rng.uniform(-1.,1.)))
        rows.append(row)
    skin("Lane",rows,clay)
    for x in (-.871,.887):
        for k in range(3):
            offset=rng.uniform(-.019,.017)
            def p(i,d):
                y=-2.971+i*.097
                u=x+offset+.043*sin(y*.819)+d*.087
                return (u,y,-.012+.0033*sin(y*2.138))
            skin("Rill",[[p(i,d) for d in (-1.,-.4,.08,.62,1.)] for i in range(52)],wet)
            x+=.091
    for i in range(713):
        x=rng.uniform(-4.2,4.6)
        y=rng.uniform(-2.4,5.8)
        if -.679<x<1.194 and -1.1<y<1.716:
            continue
        r=rng.uniform(.012,.119)
        base=road(x,y)-.17*r
        clod=L.ball("Pied earth",r,(x,y,base),broken if i%3 else dried,
            1,(rng.uniform(.73,1.331),rng.uniform(.51,2.6),rng.uniform(.27,.61)))
        for v in clod.data.vertices:
            v.co*=rng.uniform(.72,1.38)
    for j in range(23):
        x=rng.uniform(-8.,7.3)
        y=rng.uniform(2.712,12.8)
        rr=rng.uniform(.236,1.736)
        grid=[]
        for k in range(7):
            row=[]
            for i in range(37):
                t=tau*i/37.
                r=rr*(.17+.149*k)+rng.uniform(-.073,.076)
                z=road(x+r*cos(t),y+r*sin(t))+max(0.,.29-.029*(k-3.)**2)
                row.append((x+r*cos(t),y+r*sin(t),z+rng.uniform(-.11,.071)))
            grid.append(row)
        skin("Crater",grid,broken,loop=True)
    grass=layered("Stubble",(.019,.012,.003),(.227,.146,.041),14,.033,.91)
    straw=layered("Rushes",(.086,.057,.016),(.359,.267,.146),7,.026,.827)
    # Gather stalks in a few meshes. Varied lean and terminal colour
    # make individual broken stems visible on an enlarged print.
    for group in range(19):
        x=rng.uniform(-3.33,3.17)
        y=rng.uniform(-1.1,5.57)
        if -1.16<x<1.415 and y<1.88:
            x=1.619+.037*group
        verts=[]
        faces=[]
        for i in range(137 if winter else 254):
            u=rng.gauss(x,.161)
            v=rng.gauss(y,.137)
            v0=V((u,v,road(u,v)-.013))
            wind=V((rng.uniform(-.076,.113),rng.uniform(-.141,.143),rng.uniform(.033,.237 if winter else .34)))
            k=len(verts)
            w=rng.uniform(.0014,.0047)
            for j in range(3):
                t=j/2
                q=v0+wind*t+V((.04*t*t,.029*t*t,.027*sin(pi*t)))
                for side in (-1,1):
                    verts.append(q+V((side*w*(1.-.83*t),side*w*t,.0)))
                if j:
                    d=k+j*2
                    faces.append((d-2,d-1,d+1,d))
        me=bpy.data.meshes.new("Stubble")
        me.from_pydata(verts,[],faces)
        me.materials.append(grass if group%4 else straw)
        bpy.context.scene.collection.objects.link(bpy.data.objects.new("Burned over",me))
    for i in range(7):
        smoke("Wind",(.517,.437,.364),(rng.uniform(-5.,2.),rng.uniform(2.,4.),.361),
            (1.891,1.017,.791),.673,(3.491,.872,.917),-63+i*41,121,phase=.41*i)
    S.mist((-12.,12.,5.717,20.,.0,6.717),.087,(.811,.737,.616))
    return wet,broken


def skyline(side,scale=1.):
    wood=S.M_timber()
    dark=layered("Char",(.007,.006,.004),(.054,.032,.023),14,.021,.891)
    stone=layered("Rubble",(.071,.057,.047),(.341,.299,.264),7,.113,.91)
    copper=L.mat("Tower",(.023,.029,.032),rough=.842)
    white=L.mat("Face",(.714,.611,.412),rough=.789,emit=(1.,.796,.561),emit_strength=.19)
    iron=L.mat("Wire",(.037,.023,.016),rough=.59,metal=.418)
    rng=random.Random(174)
    tower=pivot("Old parish",(side*2.69,14.217,.047),-13*side)
    tower.scale=(scale,)*3
    box("Tower",(1.63,1.859,4.817),(.0,.0,2.383),stone,tower)
    for z in (1.103,3.16,4.683):
        box("Course",(1.833,2.077,.147),(.0,.0,z),stone,tower,edge=.024)
    for x in (-.691,.691):
        box("Pier",(.171,.219,4.614),(x,-.989,2.303),stone,tower)
        for z in (1.461,2.41):
            box("Arch",(.271,.036,.671),(x*.62,-.923,z),dark,tower,edge=.071)
    prop(L.cyl("Clock",.446,.077,(.0,-.951,3.933),dark,48,(90,0,0)),tower)
    prop(L.cyl("Dial",.397,.017,(.0,-.997,3.933),white,48,(90,0,0)),tower)
    for t in (.143,4.217):
        prop(rod("Hand",(.0,-1.016,3.933),(.331*cos(t),-1.016,3.933+.331*sin(t)),.013,dark),tower)
    prop(L.cyl("Steeple",1.257,2.561,(.0,.0,6.018),copper,4,(0,0,45),.037),tower)
    for i in range(4):
        prop(L.cyl("Spike",.147,.681,(.813*(1 if i&1 else -1),.926*(1 if i&2 else -1),5.01),stone,4,(0,0,45),.021),tower)
    prop(rod("Cross",(.0,.0,7.227),(.0,.0,7.967),.031,dark),tower)
    prop(rod("Cross",(-.271,.0,7.681),(.271,.0,7.681),.036,dark),tower)
    for j in range(13):
        x=-13.+j*2.151
        h=rng.uniform(.761,2.416)
        y=rng.uniform(12.,17.)
        if abs(x-side*2.69)<1.2:
            continue
        box("Cottage",(1.981,2.637,h),(x,y,h*.51),stone)
        for sign in (-1,1):
            if j%4==1:
                for dy in (-1.21,-.461,.047,.723):
                    rod("Split rafter",(x+sign*1.019,y+dy,h),(x+.117,y+dy,h+.716),.061,dark)
            else:
                box("Slate",(1.379,2.714,.091),(x+.56*sign,y,h+.361),dark,rot=(0,sign*34,0))
            box("Window",(.247,.046,.453),(x+.519*sign,y-1.319,.677*h),dark)
        box("Flue",(.211,.231,.969),(x-.614,y+.607,h+.641),stone)
    for j in range(14):
        x=rng.uniform(-9.,9.)
        y=rng.uniform(5.187,11.)
        z=rng.uniform(.971,4.617)
        lean=rng.uniform(-.611,.647)
        top=V((x+lean,y,z))
        rod("Willow",(x,y,-.27),top,.164,dark,.067)
        for i in range(9):
            at=top.lerp(V((x,y,.0)),rng.uniform(.0,.61))
            end=at+V((rng.uniform(-.61,.891),rng.uniform(-.517,.443),rng.uniform(.231,.917)))
            rod("Branch",at,end,.051,dark,.013)
            for k in range(3):
                rod("Stub",end,end+V((rng.uniform(-.343,.294),rng.uniform(-.12,.461),
                    rng.uniform(-.104,.531))),.011,dark,.002)
    for j in range(4):
        x=-side*(2.91+.629*j)
        y=1.932+4.497*j
        z=3.741-.011*j
        rod("Telegraph",(x,-.49+y,-.396),(x,y,z),.107,wood,.069)
        box("Crossbar",(1.931,.119,.114),(x,y,z-.264),wood,edge=.009)
        for i in (-.786,-.461,.461,.786):
            L.cyl("Pot",.047,.179,(x+i,y,z-.145),white,12)
            path=[]
            for k in range(23):
                t=k/22.
                path.append((x+i-.629*side*t,y+4.497*t,z-.121-.013*t-.337*sin(t*pi)))
            rope("Line",path,iron,.007)
    panel((.0,9.,6.77),(.0,12.,2.413),411.,6.,(1.,.681,.414),False)

