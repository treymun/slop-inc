"""Timber quarters, lamplight, furnaces and shirtsleeves, 1919.
The same small room seen from eight very different corners.
"""
from period8_tools import *
from period8_tumble import typeon
from period8_traverse import S,dust
from period8_weather import smoke
from period8_bridgecoat import clear,sleeve
from period8_serge import sew
import random


def underground(s,seed,ambient=.14):
    s["set_opts"].update(seed=seed,shells=0,dress=False,lantern_e=.0,candle_e=.0,
          fill=13.,day_e=11.,lights=[],pack=False)
    s.update(light_scale=.714,ambient_scale=ambient,collar_bone="Spine")


def boxroom(s,n,seed,berth=False,stairs=True,ceiling=True):
    rng=random.Random(seed)
    # Leave original props out of new camera paths. The shell of the set
    # remains the old 4 metre room, with real returns behind both doors.
    strip=("table_top","table_leg","crate","letter","trench_map","photo","rifle",
           "barrel","stock","bolt","gas_curtain","dug_candle","dug_lantern")
    for ob in list(bpy.context.scene.objects):
        if ob.name.startswith(strip) or (not berth and ob.name.startswith(("bunk","ubunk"))) or (
                  not stairs and ob.name.startswith("step")):
            ob.hide_render=True
    oak=S.M_timber()
    dark=layered("Creosote",(.024,.016,.013),(.144,.079,.041),8,.021,.776)
    steel=layered("Waisted nails",(.027,.023,.021),(.239,.174,.14),7,.009,.443,.623)
    web=layered("Rain hood",(.026,.024,.017),(.164,.132,.067),16,.013,.827,.0,.113)
    for side in (-1,1):
        for j in range(5):
            y=-2.391+j*1.021
            box("Retaining prop",(.083,.103,2.011),(1.933*side,y,1.),oak,edge=.009)
            for z in (.416,1.674):
                box("Washer",(.013,.083,.104),(1.881*side,y,z),steel,edge=.003)
                rod("Coach bolt",(1.861*side,y,z),(1.913*side,y,z),.012,steel)
        for z in (.317,.437,1.766):
            box("Bearer",(.074,4.441,.084),(1.847*side,-.313,z),dark,edge=.009)
        for i in range(7):
            y=rng.uniform(-2.077,1.747)
            z=rng.uniform(.887,1.619)
            rod("Peg",(1.991*side,y,z),(1.867*side,y,z+.041),.013,oak)
    for j in range(25):
        x=-1.947+j*.162
        depth=rng.uniform(.009,.034)
        box("Return",(.156,depth,2.034),(x,1.974,.996),oak,rot=(0.,rng.uniform(-.7,.7),0.),edge=.003)
        if j%4==0:
            box("Header",(.066,.119,1.998),(x,1.911,.997),dark,edge=.007)
    for z in (.39,.723,1.642,1.781):
        box("Dado",(3.814,.047,.081),(.0,1.82,z),dark,edge=.006)
        for i in range(8):
            x=-1.77+.506*i
            L.cyl("Spike",.009,.017,(x,1.793,z),steel,16,(90.,.0,.0))
    if ceiling:
        for i in range(15):
            y=-2.391+i*.293
            box("Deck beam",(3.847,.109,.119),(.0,y,1.959),oak,edge=.007)
    for k in range(3):
        x0=-.931+.017*k
        z=1.781+.016*k
        path=[]
        for j in range(73):
            t=j/72
            x=-1.897+t*3.733
            path.append((x,1.604+.031*cos(x*4.+1.*k),
                z-.17*abs(sin(2*pi*t))-.014*sin(31*t)-.031*k))
        rope("Telephone wire",path,steel,.0031)
    for i in range(7):
        x=.631*i-1.779
        rod("Staple",(x,1.713,1.781),(x,1.91,1.831),.0073,steel)
    # Folded blackouts with an irregular cool line on the stair side.
    if stairs:
        for side in (-1,1):
            rows=[]
            x0=-1.548
            for i in range(19):
                t=i/18.
                row=[]
                for j in range(33):
                    u=j/32.
                    row.append((x0+side*(.453*u+.101*t*(1.-u)),-.427+.061*cos(7.*pi*u+t*.37),
                             1.897-.837*t+.02*sin(4.*pi*u)))
                rows.append(row)
            skin("Blackout",rows,web)
        panel((-1.481,-.821,1.354),(-1.246,1.031,1.341),77.,.361,(.614,.769,.951),True,.681)
    # A little haze catches the grazing light under the ceiling.
    S.mist((-1.973,1.972,-2.41,1.971,.034,2.01),.041,(.611,.589,.521))
    for at in (-18,27,81,126):
        dust(at,(rng.uniform(-.911,.771),rng.uniform(.177,.913),1.71),
             (-.33,.311,-.711),17,seed+at,.177,74,24)
    return oak,steel,web


def stool(x,y,z=.457,turn=.0):
    oak=S.M_timber()
    tar=layered("Carved seat",(.04,.014,.003),(.217,.157,.106),16,.031,.664)
    root=pivot("Stool",(x,y,.0),turn)
    box("Seat",(.427,.383,.041),(.0,.0,z-.021),oak,root,edge=.009)
    for sign in (-1.,1.):
        for side in (-1.,1.):
            box("Stile",(.047,.059,z),(.173*sign,.149*side,z*.5),tar,root,edge=.009)
        box("Rung",(.061,.319,.044),(.176*sign,.0,.19),oak,root,edge=.006)
        box("Brace",(.372,.051,.041),(.0,.137*sign,.134),oak,root,edge=.007)
    return root


def desk(x,y,h=.721,w=1.07,d=.57,turn=.0):
    oak=S.M_timber()
    iron=layered("Corner iron",(.021,.014,.011),(.076,.051,.031),14,.009,.483,.791)
    root=pivot("Desk",(x,y,.0),turn)
    for i in range(4):
        box("Plank",(w,d/4.-.0016,.041),(.0,d*((i+.5)*.25-.5),h-.021),oak,root,edge=.002)
    for sign in (-1.,1.):
        for side in (-1.,1.):
            box("Stile",(.076,.063,h-.047),((w*.5-.061)*sign,(d*.5-.069)*side,h*.5-.026),oak,root,edge=.007)
            prop(L.cyl("Lug",.006,.002,((w*.5-.024)*sign,(d*.5-.024)*side,h),iron,16),root)
        box("End band",(.047,d+.006,.004),((w*.5-.024)*sign,.0,h-.002),iron,root,edge=.001)
        box("Ledger",(w-.129,.031,.079),(.0,(d*.5-.119)*sign,h-.084),oak,root,edge=.004)
    return root


def taper(point,n,seed=23,strength=11.,falter=0):
    wax=layered("Tallow",(.339,.251,.139),(.881,.712,.471),13,.017,.669,.0,.091)
    brass=layered("Candle brass",(.089,.061,.021),(.371,.191,.047),9,.016,.286,.743)
    black=L.mat("Charred wick",(.014,.012,.009),rough=.931)
    amber=L.mat("Sodium",(.691,.183,.03),emit=(.97,.411,.074),emit_strength=2.6,rough=.33)
    white=L.mat("Core",(.914,.741,.39),emit=(1.,.751,.271),emit_strength=14.,rough=.471)
    root=pivot("Chamberstick",point)
    rings("Saucer",[(.0,.0,.0),(.053,.053,.001),(.061,.061,.006),(.067,.067,.019),
       (.068,.068,.024),(.066,.066,.024),(.056,.056,.009),(.046,.046,.006),
       (.039,.039,.008),(.027,.027,.016),(.024,.024,.044),(.021,.021,.047),
       (.019,.019,.039)],brass,root,48)
    prop(rope("Handle",[(.057+.046*sin(t),.0,.046+.032*cos(t)) for t in
        (j*pi/19 for j in range(20))],brass,.0049),root)
    prop(L.cyl("Rest",.013,.006,(.058,.0,.076),brass,18),root)
    rings("Candle",[(.016,.016,.024),(.017,.017,.083),(.016,.016,.11),(.017,.017,.129),
        (.014,.014,.138),(.011,.011,.134),(.002,.002,.127)],wax,root,56,
        lambda p,t,i:(p[0],p[1],p[2]+.0031*sin(t*4.7)*i/6.))
    rng=random.Random(seed)
    for i in range(11):
        t=rng.uniform(.0,tau)
        x,y=.016*cos(t),.016*sin(t)
        length=rng.uniform(.011,.089)
        prop(rope("Run",[(x,y,.133),(x*1.043,y*1.043,.124),(x,y,.133-length)],wax,
                 rng.uniform(.00147,.0029)),root)
        prop(L.ball("Wax",.00287,(x,y,.133-length),wax,2,(1.,1.,1.631)),root)
    prop(rod("Wick",(.0,.0,.127),(.003,.0,.146),.0013,black),root)
    flame=prop(pivot("Flame",(.003,.0,.139)),root)
    rings("Halo",[(.002,.002,.0),(.008,.008,.007),(.008,.007,.014),
           (.006,.006,.023),(.003,.003,.031),(.0,.0,.041)],amber,flame,24,
        lambda p,t,i:(p[0]+.004*sin(.79*i),p[1],p[2]))
    prop(L.ball("Heart",.0067,(.006,-.002,.013),white,2,(1.,1.,1.621)),flame)
    shine=prop(L.light("Candle","POINT",(.007,.0,.176),(1.,.49,.146),strength,.027,shadow=True),root)
    power=[]
    for f in range(1,n+2,2):
        wave=.761*sin(.317*f)+.47*sin(.779*f)+.376*cos(1.137*f)+rng.uniform(-.144,.144)
        k=damp(f,falter,21.,13.) if falter else .0
        key(flame,f,angles=(3.*wave,11.7*wave+61.*k,2.*wave),
            scale=(1.,1.,max(.13,1.-.47*abs(k)+.173*wave)))
        power.append((f,strength*max(.1,1.+.134*wave-.69*abs(k))))
    key_power(shine,power)
    return root

def shirt(a,colour=(.539,.48,.38),braces=True,open_top=False):
    """A collarless flannel work shirt. Shoulder and cuff driven by the
    actual cloth bones. Lap overlaps a short, separately fitted waist."""
    clear(a,.901)
    cloth=layered("Brushed flannel",tuple(.347*v for v in colour),colour,21,.009,.784,.0,.17)
    facing=layered("Worn facing",tuple(.467*v for v in colour),tuple(1.073*v for v in colour),
                21,.009,.769,.0,.136)
    serge=layered("Trousers",(.041,.03,.014),(.137,.109,.071),16,.023,.917,.0,.19)
    button=layered("Horn",(.093,.064,.029),(.376,.294,.176),19,.007,.307)
    strap=layered("Woven tape",(.023,.017,.012),(.076,.054,.033),17,.013,.731,.0,.19)
    buckle=layered("Clip",(.083,.063,.047),(.319,.241,.133),15,.014,.273,.79)
    profile=[(.816,.18,.142),(.846,.204,.149),(.931,.197,.144),
          (.977,.189,.149),(.998,.183,.147),(1.023,.181,.144),(1.034,.169,.136),
          (1.053,.173,.147),(1.066,.179,.146),(1.082,.178,.147),(1.14,.173,.152),
          (1.201,.184,.16),(1.253,.193,.152),(1.307,.192,.143),
          (1.342,.203,.134),(1.364,.19,.114),(1.382,.159,.098),
          (1.395,.091,.081),(1.401,.068,.067)]
    w=[("Hips",.941),("Spine02",1.047),("Spine01",1.184),("Spine",1.307),("neck",1.398)]
    def pt(h,u,out=.0):
        for (z,x,y),(z2,x2,y2) in zip(profile,profile[1:]):
            if h<=z2:
                v=max(.0,min(1.,(h-z)/(z2-z)))
                x+=v*(x2-x)
                y+=v*(y2-y)
                break
        tuck=exp(-71*(h-1.)**2)
        pleat=sin(16*u+4*h)+.661*cos(11*u-9*h)+.37*sin(21*u-3.7*h)
        r=.0037*(1.+tuck*.39)*pleat
        return V((-.004+(x+r+out)*sin(u),-.016+(h-1.)*.019-(y+out+r)*cos(u),h))
    def shirtpart(name,grid,mat,closed=False,thick=.0017):
        return sew(a,name,grid,mat,closed,w,thick)
    shirtpart("Flannel",[[pt(h,tau*j/72) for j in range(72)]
        for h,_,_ in profile if h>=.977],cloth,True)
    shirtpart("Waist",[[pt(h,tau*j/72,.004) for j in range(72)]
        for h,_,_ in profile if h<=.998],serge,True)
    shirtpart("Trouser band",[[pt(h,tau*j/72,.011) for j in range(72)] for h in
         (.933,.939,.987,.996)],strap,True)
    shirtpart("Button stand",[[pt(h,.103*j-.103,.007) for j in range(3)] for h,_,_ in profile[5:]],facing)
    def stud(h,t,r,material,reach):
        p=pt(h,t,reach)
        m=Matrix.Rotation(t,3,"Z")
        shirtpart("Fastener",[[p+m@V((rr*cos(u),y,rr*sin(u))) for u in (tau*i/16 for i in range(16))]
           for rr,y in ((.41*r,.004),(r,.001),(r,-.002),(.78*r,-.003),(0.,-.003))],material,True,.0)
    for h in (1.071,1.126,1.181,1.236,1.291,1.341):
        stud(h,.0,.0079,button,.011)
    # Short neckband, standing clear of the chin when the writer bows.
    shirtpart("Neckband",[[(-.004+sin(t)*r,-.019-cos(t)*r,
              z-.013*cos(t)+.0017*sin(t*9)) for t in (tau*j/64 for j in range(64))]
           for r,z in ((.127,1.33),(.118,1.376),(.09,1.411),(.089,1.438),
                    (.084,1.442),(.061,1.442),(.043,1.404))],facing,True)
    if open_top:
        for side in (-1.,1.):
            shirtpart("Tab",[[pt(h,side*(x+(y-x)*k/10),.009) for k in range(11)] for h,x,y in
                 ((1.316,.279,.281),(1.341,.211,.463),(1.377,.129,.691),(1.386,.011,.841))],facing)
    for i,side in enumerate(("Left","Right")):
        sign=1-2*i
        sleeve(a,side,cloth,strap,button,.891,False)
        if braces:
            def angle(h):
                return sign*(.521+.271*(h-.97)/.399+.163*max(.0,(h-1.331)*9.))
            rows=[]
            for h,x,y in profile:
                if .947<h<=1.382:
                    rows.append([pt(h,angle(h)+.097*j/2.,.012 if h>1.01 else .021)
                       for j in range(-2,3)])
            p=V(rows[-1][2])
            for j in range(1,15):
                t=pi*j/14
                rows.append([V((p.x+.0073*k+.023*sign*sin(t),-.013-.071*cos(t),
                       1.383+.014*sin(1.17*t))) for k in range(-2,3)])
            for h,x,y in reversed(profile):
                if .947<h<=1.382:
                    rows.append([pt(h,sign*pi-angle(h)-.091*k/2,.012) for k in range(-2,3)])
            shirtpart("Braces",rows,strap)
            for h in (1.157,1.181):
                shirtpart("Web slide",[[pt(h+f,angle(h)+.127*k/4.,.016) for k in range(-4,5)]
                   for f in (-.003,.0,.003)],buckle)
            stud(.981,angle(.981),.011,buckle,.024)
    return cloth,facing


def writing(sheet,strings,offset,colour,scale=.009,lead=.014,slope=.14):
    """Lettering flat on a desk, the top of the page away from the writer."""
    for j,text in enumerate(strings):
        label=typeon(sheet,text,(offset[0],offset[1]+j*lead,offset[2]),scale,colour)
        label.data.align_x='LEFT'
        label.data.shear=slope
        label.rotation_euler=(.0,.0,pi)
    return sheet

def band(a):
    """Tuck the portrait through the neckband without a ridge in front.
    An extra half-stop in the shade below the chin keeps it separate
    from the soft cotton under the journal's very low practical light.
    """
    from period8_stave import nape
    from period8_runner import underchin
    rig=a["arm"]
    ob=next((o for o in rig.children if o.name.startswith("Portrait")),None)
    if ob is None:
        return
    underchin(a)
    nape(a)
    mesh=ob.data
    channels=[mesh.vertices]
    if mesh.shape_keys:
        channels.extend(k.data for k in mesh.shape_keys.key_blocks)
    # Follow the rest-space throat, leaving the chin and hair untouched.
    for i,v in enumerate(mesh.vertices):
        origin=v.co*a["scale"]
        x,y,z=origin
        if z>=1.465:
            continue
        d=V((x+.004,y+.019,.0))
        radius=max(.001,d.length)
        t=min(1.,max(.0,(1.465-z)/.023))
        t*=t*(3.-2.*t)
        h=max(.0,min(1.,(z-1.397)/.068))
        width=.054+h*.0091
        d*=t*(width/radius-1.)
        for arr in channels:
            arr[i].co+=d/a["scale"]
    mesh.update()

