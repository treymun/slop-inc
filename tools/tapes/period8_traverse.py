"""The front. Broken revetment, filled sacks, timber and weighted cables."""
from period8_tools import *
import random
import tape_sets_1919 as S


def bag_mesh(name,mat,rng):
    # Filled cloth rolls into the end seams. Side walls flatten under load.
    def power(x,a):
        return abs(x)**a*(1 if x>0 else -1)
    rows=[]
    twist=rng.uniform(-.3,.3)
    for i in range(27):
        t=(i-13)/13
        q=max(.02,1-t**4)
        row=[]
        for j in range(28):
            a=(j+.5)*tau/28+twist*t
            x=.274*t
            y=.162*power(cos(a),.62)*(.72+.28*q)
            z=.096*power(sin(a),.65)*q**.48
            wrinkles=.003*cos(a*6+3*t)+.008*cos(9*a+4*t)*abs(t)**5
            row.append((x+wrinkles*t,y+wrinkles*cos(a),z+wrinkles*sin(a)+.008*t*t))
        rows.append(row)
    obj=skin(name,rows,mat,loop=True)
    obj.data.flip_normals()
    return obj


def broken_horizon(seed,end):
    original=bpy.data.objects.get("horizon")
    if original:
        original.hide_render=True
    m=L.mat("Charred silhouettes",(.016,.013,.009),rough=.88)
    r=random.Random(seed)
    for i in range(8):
        x=r.uniform(-4.18,4.37)
        y=r.uniform(max(10,end+.28),14.38)
        z=r.uniform(1.96,3.84)
        d=r.uniform(-.53,.67)
        top=V((x+d,y,z))
        rod("Blasted trunk",(x,y,.35),top,r.uniform(.083,.147),m,.036)
        for j in range(5):
            t=r.uniform(.49,.97)
            p=V((x,y,.35)).lerp(top,t)
            a=r.choice((-1,1))*r.uniform(.2,.78)
            q=p+V((a,r.uniform(-.294,.175),r.uniform(.113,.582)))
            rod("Fracture",p,q,.039,m,.01)
            for k in range(2):
                v=q+V((r.uniform(-.305,.36),r.uniform(-.216,.308),r.uniform(.086,.452)))
                rod("Broken limb",q,v,.011,m,.003)
    u=r.uniform(-.715,.512)
    for j in range(4):
        x=-2.2+j*1.82+u
        high=r.uniform(1.83,2.71)
        box("Far masonry",(1.711,1.279,high),(x,14.,high*.5),m)
        for side in (-1,1):
            rod("Rafter",(x+side*.891,13.46,high),(x,13.46,high+.42),.051,m)
        box("Flue",(.187,.173,.607),(x+.361,13.53,high+.267),m)


def trench(s,n,seed,wire=True,boards=True):
    o=s['set_opts']
    end=o.get('length',5.)
    half=o.get('half',.9)
    depth=o.get('depth',2.)
    rng=random.Random(seed)
    if not o.get("horizon_tex"):
        broken_horizon(seed,end)
    hessian=layered("Sackcloth",(.091,.068,.032),(.49,.37,.21),2,.012,.95,0,.14)
    rust=layered("Rusted ties",(.026,.022,.016),(.133,.091,.052),9,.016,.63,.53)
    timber=S.M_timber()
    # One row often slumps into another where the ground gives way.
    bags=[ob for ob in bpy.context.scene.objects if ob.name.partition('.')[0] in ('bag','fallen_bag')]
    templates=[bag_mesh("Hessian mould",hessian,rng) for _ in range(4)]
    for ob in bags:
        ob.data=rng.choice(templates).data
        ob.rotation_euler.x+=rng.uniform(-.085,.085)
        ob.rotation_euler.y+=rng.uniform(-.099,.099)
        ob.scale=(rng.uniform(.95,1.09),rng.uniform(.91,1.17),rng.uniform(.93,1.18))
        if ob.name.split('.')[0]=='bag':
            x,y,z=ob.location
            drop=.014*sin(3*y+x)+.029*sin(1.9*y-2*x+seed)
            ob.location.z+=drop
            if z>depth+.28 and sin(4*y-seed*x)<-.69:
                ob.location.z-=.068
                ob.location.x+=.068
    for ob in templates:
        bpy.data.objects.remove(ob,do_unlink=True)
    # Planking with real broken edges and binding wire, behind the men.
    for side in (-1,1):
        y=-2.25+(0 if side==-1 else .44)
        while y<end:
            x=side*(half-.074)
            h=depth+rng.uniform(-.31,.16)
            alpha=rng.uniform(-4,4)
            box("Revetment",(.099,.107,h),(x,y,h*.5),timber,rot=(alpha,0,0),edge=.008)
            for j in range(3):
                z=h-.24-.022*j
                rope("Spun binding",[(x+.067*cos(phi),y+.075*sin(phi)-.44*h*sin(radians(alpha)),z+.01*sin(phi)) for phi in
                    (tau*i/16 for i in range(17))],rust,.004)
            box("Spar",(.064,1.22,.07),(x-side*.03,y+.56,h-.284),timber,rot=(rng.uniform(-6,4),0,0),edge=.007)
            if wire:
                length=min(end-y,1.4)
                kink=rng.uniform(-.12,.15)
                strand=[]
                for i in range(22):
                    t=i/21
                    strand.append((x+.028*sin(4*t),y+t*length,depth+.49+kink*t-.16*sin(pi*t)))
                rope("Telegraph wire",strand,rust,.005)
                rod("Picket",(x,y,h-.15),(x,y,depth+.61),.026,timber,.018)
                for i in range(3,21,5):
                    a=V(strand[i])
                    for m in (-1,1):
                        d=V((.01*m,.028,m*.034))
                        rod("Snag",a-d,a+d,.0024,rust,.0015)
            y+=1.4
    if boards:
        ob=bpy.data.objects.get('duckboard')
        if ob:
            ob.location.z-=.034
        count=round((end+3)/.178)
        for i in range(count):
            y=-3+(i+.5)*.178
            box("Loose tread",(.72+rng.uniform(-.055,.037),.168,.041),
                (rng.uniform(-.032,.032),y,.029),timber,rot=(0,rng.uniform(-.66,.66),rng.uniform(-2,2)),edge=.005)
    # The field camera does not have the same view of all the old clutter.
    for ob in list(bpy.context.scene.objects):
        if ob.name.partition('.')[0] in ("stock","bolt","barrel") and ob.parent and ob.parent.name.startswith("rifle"):
            ob.hide_render=True
        if ob.name.startswith(("pt_droplet","pt_mist")):
            ob.delta_scale=(.19,.19,.17)
    return half,end,depth


def slit(x,y,h,yaw=0,loose=False):
    wood=S.M_timber()
    root=pivot("Rough opening",(x,y,0),yaw)
    for i in range(3):
        box("Revetted plank",(.171,.069,h-.027*i),(.165*i,0,h*.5),wood,root,(0,.7*i,0),.005)
    for z in (.47,h-.29):
        box("Brace",(.595,.029,.12),(.198,-.044,z),wood,root,(0,2,0),.006)
    if loose:
        return prop(pivot("Latch",(.483,-.065,1.45)),root)
    return root


def board_sign(name,texture,loc,size=(.46,.24),yaw=0):
    frame=pivot(name,loc,yaw)
    w,h=size
    box("Name board",(w+.044,.027,h+.038),(0,0,0),S.M_timber(),frame,edge=.004)
    prop(L.quad(name,w,h,(0,-.015,0),L.mat("plate_"+texture,tex=texture,uv_fixed=True)),frame)
    for x in [-w*.455,w*.455]:
        prop(L.ball("Clock nail",.006,(x,-.019,0),L.mat("Clock steel",(.072,.064,.048)),2),frame)
    return frame


def dust(start,loc,drift=(.26,.065,-.2),count=25,salt=0,bright=.45,span=35,delay=9):
    """Light chaff kicked free. Individual paths lose speed in the lee of the board."""
    rng=random.Random(start+salt)
    mat=L.mat("Pale chaff "+str(bright),(.42,.32,.15),rough=.79,emit=(1,.82,.59),emit_strength=bright)
    for _ in range(count):
        p=V(loc)+V([rng.uniform(-.17,.17) for _ in range(3)])
        offset=V(drift)*rng.uniform(.5,1.7)+V([rng.uniform(-.092,.092) for _ in range(3)])
        ob=L.ball("Chaff",rng.uniform(.0012,.0048),p,mat,1)
        t0=start+rng.randrange(delay)
        shape=(1,.62,rng.uniform(.8,1.72))
        for j in range(6):
            u=j/5
            point=p+offset*(1.5*u-.5*u*u)+V((.021*sin(11*u),0,-.084*u*u))
            key(ob,t0+round(span*u),point,(0,j*43,j*77),scale=shape if j not in (0,5) else .00001)


def conduit(half,y0,y1,side=-1,height=1.51):
    black=L.mat("Oiled cable",(.012,.011,.008),rough=.38)
    for wire in range(3):
        start=V(((half-.148)*side,y0,height-.03*wire))
        path=[]
        for i in range(26):
            t=i/25
            path.append(start+V((.03*sin(t*7+wire),t*(y1-y0),-.19*sin(pi*t)*(1+.22*wire))))
        rope("Signal cable",path,black,.007)

