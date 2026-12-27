"""Costume shop • tailored hospital separates, ID clip and articulated cuffs.
All dimensions in metres in each actor's undisturbed fitting pose.
"""
import math
import random
import numpy as np
import bpy
from mathutils import Vector, Matrix
from math import cos, sin, exp, pi, atan2
import cast_geo8 as G
import cast8 as C

TAU=2*pi


def cloth(name, c, faded=None, rough=.74, sheen=.16, thread=.007):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    nt=m.node_tree
    new=nt.nodes.new
    link=nt.links.new
    bs=nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value=rough
    bs.inputs["Sheen Weight"].default_value=sheen
    bs.inputs["Specular IOR Level"].default_value=.26
    coords=new("ShaderNodeTexCoord")
    cotton=new("ShaderNodeTexNoise")
    cotton.inputs["Scale"].default_value=7.
    cotton.inputs["Detail"].default_value=4.
    cotton.inputs["Roughness"].default_value=.73
    link(coords.outputs["Generated"],cotton.inputs[0])
    mix=new("ShaderNodeMixRGB")
    link(cotton.outputs[0],mix.inputs[0])
    mix.inputs[1].default_value=(*c,1)
    mix.inputs[2].default_value=(*(faded or [v*1.35 for v in c]),1)
    link(mix.outputs[0],bs.inputs[0])
    fine=new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value=1./thread
    fine.inputs["Detail"].default_value=2.
    link(coords.outputs["Generated"],fine.inputs[0])
    bump=new("ShaderNodeBump")
    bump.inputs["Strength"].default_value=.30
    bump.inputs["Distance"].default_value=.00072
    link(fine.outputs[0],bump.inputs["Height"])
    link(bump.outputs[0],bs.inputs["Normal"])
    return m


def solid(name,col,r=.6,metal=0.):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs[0].default_value=(*col,1)
    bs.inputs["Roughness"].default_value=r
    bs.inputs["Metallic"].default_value=metal
    return m


def loft(a,name,mat,bones,rows,profile,seg=48,finish=1,caps=True):
    """Each row has centre, width, depth and phase. The profile gives
    a fitted point and a progress value along a deforming bone chain."""
    v=[];weights=[];fs=[]
    for i,row in enumerate(rows):
        for j in range(seg):
            p,s=profile(i,row,TAU*j/seg)
            v.append(p)
            weights.append(s)
            if i>0:
                u=(i-1)*seg+j
                w=(i-1)*seg+((j+1)%seg)
                fs.append((u,w,w+seg,u+seg))
    if caps:
        fs.append(tuple(reversed(range(seg))))
        fs.append(tuple(range(len(v)-seg,len(v))))
    mesh=C.form(a,bones[0],name,np.array(v),fs,np.zeros((sum(map(len,fs)),2)),mat)
    if len(bones)>1:
        C.distribute(mesh,bones,np.clip(np.array(weights),0.,1.))
    mesh.modifiers[0].use_deform_preserve_volume=True
    if finish:
        sub=mesh.modifiers.new("Tailoring","SUBSURF")
        sub.levels=1
        sub.render_levels=finish
    return mesh


def arm_skin(a,side,actor,skin):
    # Keep the arm skin separate from the sleeve so it cannot stretch
    # across a bent elbow. The glove covers the transition at the wrist.
    raw=G.shape(actor,True)[0]
    v=G.xyz(raw)
    tag="."+side[0]
    src=[G.point(v,b+tag) for b in ("upperarm01","lowerarm01","wrist")]
    dst=[C.rest(a,side+b) for b in ("Arm","ForeArm","Hand")]
    p,e,w=src
    middle=G.normalize(e-p)+G.normalize(w-e)
    middle=G.normalize(middle)
    u=(v-e)@middle
    lower=G.basis(w-e,(0,-1,.13))
    upper=G.basis(e-p,(0,-1,0))
    goal_low=G.basis(dst[2]-dst[1],(0,-1,.13))
    goal_up=G.basis(dst[1]-dst[0],(0,-1,0))
    lower_p=(v-e)@lower
    upper_p=(v-e)@upper
    lower_p[:,0]*=np.linalg.norm(dst[2]-dst[1])/np.linalg.norm(w-e)
    upper_p[:,0]*=np.linalg.norm(dst[1]-dst[0])/np.linalg.norm(e-p)
    mask=np.zeros(len(v),dtype=bool)
    mask[G.GROUP["body"]]=True
    mask &= (u>-.139) & (lower_p[:,0] < np.linalg.norm(dst[2]-dst[1])-.008)
    mask &= (np.minimum(np.linalg.norm(lower_p[:,1:],axis=1),np.linalg.norm(upper_p[:,1:],axis=1))<.09)
    ids,faces,uv=G.subset(mask)
    t=np.clip(u/.09+.5,0.,1.)
    t=(t*t*(3-2*t))[:,None]
    points=dst[1]+t*(lower_p@goal_low.T)+(1-t)*(upper_p@goal_up.T)
    arm=C.form(a,side+"Arm","Forearm",points[ids],faces,uv,skin)
    C.distribute(arm,(side+"Arm",side+"ForeArm"),t[ids,0])
    arm.modifiers[0].use_deform_preserve_volume=True


def arm_ring(a,side,mat,d0,d1,r0,r1,name):
    wrist=C.rest(a,side+"Hand")
    elbow=C.rest(a,side+"ForeArm")
    basis=G.basis(wrist-elbow,(0,-1,.13))
    def profile(i,row,theta):
        x,r=row
        return wrist + basis@np.array([x,r*1.12*cos(theta),r*sin(theta)]),0.
    return loft(a,name,mat,[side+"ForeArm"],[(d0,r0*.91),(d0,r0),(d0+.002,r0),(d1-.002,r1),(d1,r1),(d1,r1*.91)],
                profile,32,1,False)


def sleeves(a,side,shirt,welt,stitch):
    upper,lower=side+"Arm",side+"ForeArm"
    shoulder=C.rest(a,upper)
    elbow=C.rest(a,lower)
    shoulder[1]-=.019
    def profile(j,row,theta):
        t,w,y=row
        dr=(.0018*sin(8*theta+3.8*t)+.004*cos(theta*4-.2-t*1.9)+.002*sin(11*theta+t*7))
        curve=np.array((0.,-.008*sin(t*pi),.012*cos(theta)*t))
        co=(1-t)*shoulder+t*elbow+curve
        co+=np.array(((w+dr)*sin(theta),-(y+dr)*cos(theta),-.014*sin(theta)*(1 if side=="Left" else -1)))
        return co,np.clip(1.-(.17-t)*1.25,.58,1.)
    # Cross sections run from hem to shoulder.
    loft(a,"Sleeve",shirt,["Spine",upper],[(.62,.086,.087),(.61,.088,.087),(.54,.082,.081),(.45,.086,.083),
        (.38,.078,.08),(.21,.092,.09),(.11,.087,.095),(-.02,.086,.09),(-.15,.076,.071),(-.21,.045,.047),(-.22,.017,.022)],
        profile,36,1)
    loft(a,"Binding",welt,["Spine",upper],[(.656,.084,.083),(.652,.088,.088),(.646,.09,.09),(.589,.09,.092),(.581,.087,.09)],
        profile,36,1,False)
    loft(a,"Sleeve stitch",stitch,["Spine",upper],[(.603,.091,.094),(.596,.091,.094)],profile,36,0,False)


def trousers(a,side,pants,edging,shoes,sole):
    leg,knee,ankle=[C.rest(a,side+b) for b in ("UpLeg","Leg","Foot")]
    sign=1 if side=="Left" else -1
    def body(i,row,t):
        h,wide,deep,crinkle=row
        x=np.interp(h,[ankle[2],knee[2],leg[2]],[ankle[0],knee[0],leg[0]])
        y=np.interp(h,[ankle[2],knee[2],leg[2]],[ankle[1],knee[1],leg[1]])
        wr=crinkle* (.003*sin(t*10.+4.2*h)+.004*sin(t*5.+12*h)+.003*cos(27*h+t*4.))
        return (x+sin(t)*(wide+wr),y-cos(t)*(deep+wr),h+.008*crinkle*sin(t*2.6+i*1.2)), np.interp(h,[knee[2]-.068,knee[2]+.068,.81,.963],[0.,.5,.5,1.])
    rows=[(.174,.071,.072,1),(.184,.072,.073,1),(.206,.067,.067,1),(.229,.076,.078,1.4),
        (.243,.067,.072,.6),(.257,.075,.078,1.4),(.281,.069,.067,.8),(.346,.069,.075,.8),(.42,.066,.074,1.),
        (.454,.074,.075,1.2),(.475,.063,.07,.8),(.493,.071,.085,1.1),(.522,.072,.093,.6),(.541,.069,.086,1.),
        (.58,.076,.079,.8),(.633,.078,.088,.6),(.735,.087,.105,.75),(.824,.097,.113,.65),
        (.886,.093,.114,.56),(.949,.082,.105,.45),(1.005,.079,.095,.4)]
    chain=[side+"Leg",side+"UpLeg","Hips"]
    loft(a,"Creased trousers",pants,chain,rows,body,44,1)
    loft(a,"Turn-up",edging,chain,[(.177,.073,.075,1.),(.183,.073,.075,1.),(.188,.074,.075,1.)],body,44,0,False)
    def shoe(i,row,t):
        h,w,d=row
        front=max(0,cos(t))
        return (ankle[0]+sign*.013+sin(t)*w,ankle[1]-.058-d*cos(t),h+front*.006),0
    foot=[side+"Foot"]
    loft(a,"Rubber sole",sole,foot,[(.004,.052,.123),(.006,.065,.135),(.019,.068,.137),(.027,.068,.135),(.035,.066,.133)],shoe,40,1)
    loft(a,"Nursing shoe",shoes,foot,[(.026,.065,.13),(.046,.068,.131),(.076,.066,.127),(.09,.062,.113),(.111,.05,.081),(.126,.05,.075)],shoe,40,1)
    def sock(i,row,t):
        h,r=row
        p=ankle+np.array((r*sin(t),-r*cos(t),h-ankle[2]))
        return p,np.clip((h-.11)/.09,0.,1.)
    loft(a,"Cotton sock",edging,[side+"Foot",side+"Leg"],[(.064,.044),(.124,.044),(.2,.048),(.242,.055)],sock,32,1)


def orderly(a,scene,n,identity,skin):
    for m in a["meshes"]:
        m.hide_render=True
    shirt=cloth("Surgical twill",(.047,.114,.127),(.135,.265,.283))
    trousers_mat=cloth("Ward slacks",(.022,.047,.057),(.060,.137,.149))
    edge=cloth("Teal trim",(.016,.050,.056),(.038,.096,.10))
    lining=cloth("Lining",(.148,.285,.283),(.20,.31,.33))
    thread=solid("Cream stitching",(.38,.49,.44))
    shoes=solid("Cracked leather",(.026,.032,.028),.36)
    sole=solid("Rubber",(.012,.014,.013),.78)
    band=solid("Ward ID bracelet",(.68,.67,.48),.38)
    ward=solid("Registration stripe",(.43,.038,.024))
    for side in ("Left","Right"):
        sleeves(a,side,shirt,edge,thread)
        trousers(a,side,trousers_mat,edge,shoes,sole)
        arm_skin(a,side,identity,skin)
    arm_ring(a,"Right",band,-.067,-.023,.029,.025,"Patient band")
    arm_ring(a,"Right",ward,-.061,-.053,.0298,.0295,"Ward B • stripe")
    # The fabric rides clear of the table. The shallow wave and alternating
    # folds break the outline even in a badly underexposed medium shot.
    chain=["Hips","Spine02","Spine01","Spine"]
    def profile(i,row,t):
        h,w,d,y,crinkle=row
        x=sin(t)
        front=cos(t)
        f=.005*sin(t*6.0-2.0*h)+.004*sin(t*14.0+h*4.1)+.004*cos(t*9.-2.1*h)
        f+=.005*sin(38*h+sin(t)*4.2-.96)*sin(t*1.5)**2
        # Bias seams toward the flanks and break the specular across the back.
        f-=.004*exp(-((h-1.165-.028*sin(t))/.015)**2)*front**4
        f+=.003*sin(58*h+.91*cos(6*t))*exp(-((h-1.1)/.086)**2)
        f*=crinkle
        drape=.003*sin(t*3.+12.*h)+.004*cos(2.*t+.2)
        px=(w+f)*x + .002*cos(t*13)
        py= y-(d+f)*front
        z=h+drape*crinkle
        return (px,py,z),np.interp(z,[.985,1.106,1.224,1.346],[0,.333,.667,1.])
    rows=[(.895,.207,.145,.01,1.),(.905,.208,.146,.01,1.1),(.928,.203,.142,.01,1.12),
           (.981,.196,.132,.011,.98),(1.031,.173,.123,.012,.85),(1.057,.168,.129,.014,1.6),
           (1.083,.158,.121,.01,.84),(1.14,.155,.119,.014,.82),(1.204,.166,.124,.003,.85),
           (1.255,.183,.133,-.002,.85),(1.304,.198,.132,.004,.78),(1.364,.209,.108,.015,.46),
           (1.4,.18,.105,.01,.26),(1.42,.153,.084,.015,.23),(1.438,.087,.072,.015,.22),
           (1.437,.059,.051,.016,.05)]
    torso=loft(a,"Ward blouse",shirt,chain,rows,profile,68,2,False)
    v=np.array([pt.co for pt in torso.data.vertices])*a["scale"]
    delta=np.zeros_like(v)
    delta[:,1]=-.009*np.exp(-((v[:,2]-1.247)/.092)**2)*np.clip(-v[:,1]*12.,0,1.)
    delta[:,2]=-.0018*np.sin(v[:,0]*9.)
    C.keys(torso,v,delta,a["scale"],"Breath",[(1,0),(53,0),(69,.82),(80,.28),(95,.69),(117,.32),
        (143,.87),(163,.21),(191,.75),(207,.43),(228,.98),(256,.31),(282,.48),(303,1.),(316,.26)])
    hem=loft(a,"Hem binding",edge,chain,[(.897,.211,.149,.01,1.),(.901,.212,.149,.01,1.),(.92,.211,.148,.01,1.1)],
         profile,68,1,False)
    for clothpiece in (torso,hem):
        v=np.array([pt.co for pt in clothpiece.data.vertices])*a["scale"]
        drape=np.zeros_like(v)
        w=np.clip((1.042-v[:,2])/.14,0.,1.)*np.clip((-.001-v[:,1])/.059,0.,1.)
        drape[:,2]=.097*w
        drape[:,1]=-.008*w
        C.keys(clothpiece,v,drape,a["scale"],"Gather",[(1,0.),(86,0.),(112,.64),(135,1.),(174,.88),(193,.52),(207,.13),(222,0.),(330,0.)])
    tailoring(a,profile,rows,chain,edge,lining,thread)
    def neck(i,row,t):
        h,w,d=row
        front=max(cos(t),0.)**12
        return (w*sin(t),.013-(d+.018*front)*cos(t),h-.023*front),.085
    loft(a,"Collar",edge,["Spine","neck"],[(1.405,.112,.095),(1.415,.119,.094),
        (1.447,.086,.083),(1.46,.077,.076),(1.463,.071,.071),(1.423,.067,.067)],neck,56,1,False)
    loft(a,"Narrow piping",lining,["Spine","neck"],[(1.444,.094,.088),(1.449,.089,.086),(1.451,.088,.085)],neck,56,1,False)



def tailoring(a,profile,rows,chain,edge,lining,thread):
    """Pocket, garment vents, front placket, piping, thread and dull snaps."""
    table=np.array(rows)
    def surface(x,z,off=.004):
        j=min(len(rows)-1,max(1,int(np.searchsorted(table[:-1,0],z))))
        r0,r1=table[j-1],table[j]
        weight=np.clip((z-r0[0])/max(.001,r1[0]-r0[0]),0.,1.)
        def at(row,k):
            angle=math.asin(np.clip(x/row[1],-.994,.994))
            pt,_=profile(k,row,angle)
            return np.array(pt)
        return at(r0,j-1)*(1.-weight)+at(r1,j)*weight+np.array([0.,-off,0.])
    def patch(name,mat,corners,off=.004,w=8,h=8):
        p=[]
        fs=[]
        c1,c2,c3,c4=[np.array(x) for x in corners]
        for i in range(h+1):
            for j in range(w+1):
                s,t=j/w,i/h
                x,z=((1.-t)*(c1*(1.-s)+c2*s)+t*(c3*(1.-s)+c4*s))
                p.append(surface(x,z,off))
                if i and j:
                    u=(i-1)*(w+1)+j-1
                    fs.append((u,u+1,u+2+w,u+1+w))
        v=np.array(p)
        ob=C.form(a,chain[0],name,v,fs,np.zeros((4*len(fs),2)),mat)
        C.distribute(ob,chain,np.interp(v[:,2],[.985,1.106,1.224,1.346],[0,.333,.667,1.]))
        ob.modifiers[0].use_deform_preserve_volume=True
        return ob
    patch("V • binding",edge,[(-.011,1.297),(.012,1.292),(-.089,1.427),(-.047,1.428)],.010,4,11)
    patch("V • facing",edge,[(-.014,1.291),(.017,1.298),(.045,1.428),(.092,1.426)],.010,4,11)
    patch("V • underside",lining,[(-.007,1.317),(.005,1.317),(-.041,1.421),(.043,1.421)],.009,6,10)
    patch("Bias piping",thread,[(.002,1.302),(.006,1.302),(.076,1.421),(.08,1.421)],.013,2,10)
    patch("Bias piping",thread,[(-.003,1.302),(.001,1.302),(-.08,1.421),(-.076,1.421)],.013,2,10)
    patch("Placket",edge,[(-.015,1.188),(.014,1.188),(-.015,1.302),(.013,1.302)],.011,4,14)
    patch("Pocket",lining,[(.045,1.162),(.125,1.169),(.032,1.294),(.136,1.296)],.012)
    patch("Welt",edge,[(.032,1.28),(.136,1.282),(.031,1.295),(.137,1.297)],.016)
    for y in (1.283,1.291):
        patch("Topstitch",thread,[(.033,y),(.134,y+.002),(.033,y+.0011),(.134,y+.0031)],.017,8,1)
    for d in (0,.024):
        patch("Utility pocket",edge,[(-.173, .936+d),(-.063,.955+d),(-.173,.943+d),(-.063,.962+d)],.011,14,2)
    ceramic=solid("Resin snaps",(.19,.29,.29),.35)
    for h in (1.216,1.258,1.29):
        p=surface(0.,h,.014)
        def circular(i,row,t):
            return p+np.array([sin(t)*row[1],-row[0],cos(t)*row[1]]),np.interp(h,[1.224,1.346],[0.,1.])
        loft(a,"Pearl stud",ceramic,["Spine01","Spine"],[(0.,.006),(.003,.006),(.004,.005)],circular,14,0)


def wisps(a,n,v,hair,mount):
    """Broken hairs at the hairline and two longer strands at one ear."""
    rng=random.Random(533)
    root=np.array(mount)
    raw=v-root
    fibres=solid("Hair • separate wisps",(.021,.008,.003),.55)
    points=[]
    faces=[]
    dynamics=[]
    for side in (-1,1):
        for j in range(38):
            z=rng.uniform(.069,.107)
            fine=rng.uniform(.00017,.00049)
            tilt=rng.uniform(.28,.73)
            depth=rng.uniform(-.008,.011)
            # Anchor to real hair-card vertices near the chosen temple.
            start=np.array((side*.062,-.055+depth,z))
            start=raw[np.argmin(np.linalg.norm(raw-start,axis=1))]
            direction=np.array((side*rng.uniform(.002,.013),.01,rng.uniform(-.08,-.027)))
            if j<3 and side<0:
                direction=np.array((-.008,-.013,-.127))
                fine=.00055
            idx=len(points)
            phase=rng.uniform(0,TAU)
            for k in range(10):
                t=k/9.
                tip=start+direction*t
                tip+=np.array((side*(.006*sin(t*3.8)+.0018*sin(t*6+phase)), -.004*sin(t*5+phase),.004*sin(t*pi)))
                for h in range(3):
                    radius=fine*(1.-t*.91)
                    points.append(root+tip+np.array([radius*cos(h*TAU/3),radius*sin(h*TAU/3),0.]))
                    dynamics.append((t*t,phase))
                    if k:
                        s=idx+3*(k-1)
                        faces.append((s+h,s+(h+1)%3,s+(h+1)%3+3,s+h+3))
    points=np.array(points)
    strand=C.form(a,"Head","Loose strands",points,faces,np.zeros((4*len(faces),2)),fibres)
    swing=np.array([[w*(.008+.003*sin(phase)),.006*w*cos(phase),-.001*w] for w,phase in dynamics])
    C.keys(strand,points,swing,a["scale"],"Draft",[(1,.11),(65,0),(97,-.8),(117,.15),(135,.8),(162,-.13),
        (180,.24),(201,.67),(222,-.31),(241,-.5),(257,.38),(278,.15),(290,-.33),(297,.93),(305,-.42),(315,.25),(330,.62)])

