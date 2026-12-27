"""Domestic costumes. Cable knit, canvas zip and a darned bed jacket.

Cut to the home actor's resting pose. The knit pattern follows the stitches
around the wearer. A separate, jointed band joins either end of the sleeve.
"""
from math import sin, cos, pi, exp
import numpy as np
import bpy, bmesh
import cast_geo8 as G
import cast8 as C
from wardrobe8 import cloth, solid, loft, arm_ring

TAU=pi*2
COLOURS=[
    ((.252,.118,.073),(.101,.042,.028),(.538,.365,.204)),
    ((.105,.166,.19),(.033,.066,.076),(.379,.464,.411)),
    ((.267,.23,.16),(.159,.112,.065),(.71,.58,.401)),
    ((.095,.085,.113),(.029,.024,.042),(.47,.37,.38)),
    ((.107,.14,.084),(.051,.075,.038),(.354,.375,.187)),
    ((.245,.124,.142),(.104,.049,.052),(.638,.43,.372)),
    ((.056,.082,.162),(.029,.032,.073),(.615,.603,.479)),
]


def sleeve(a,side,fabric,edging,light,kind):
    shoulder,elbow,wrist=[C.rest(a,side+b) for b in ("Arm","ForeArm","Hand")]
    # A continuous two-piece sleeve. Weighting goes over the shoulder to
    # keep the armhole closed when the actor reaches above their head.
    sh=G.basis(elbow-shoulder,(0,-1,.13))
    lo=G.basis(wrist-elbow,(0,-1,.13))
    def shape(j,row,t):
        u,r,curl=row
        frame=sh+(lo-sh)*max(0,min(1,(u-.83)/.39))
        c=shoulder+(elbow-shoulder)*min(u,1.)+(wrist-elbow)*max(0.,u-1.)
        dr=curl*(.0031*sin(7*t+u*4.6)+.0017*cos(t*12+u)+.0025*sin(28*u+5*t))
        dr+=.0032*exp(-((u-1.05)/.244)**2)*sin(u*47+2.*cos(5.*t))
        p=c+frame[:,1]*((r*1.09+dr)*cos(t))+frame[:,2]*((r+dr)*sin(t))
        w=np.interp(u,[-.33,.02,.21,.7,.94,1.03,1.26],[.151,.241,.333,.333,.43,.54,.667])
        return p,w
    rows=[(-.27,.016,.17),(-.21,.039,.21),(-.17,.058,.44),(-.076,.071,.7),
          (.03,.072,.65),(.29,.071,.94),(.49,.066,.94),(.70,.063,1.3),
          (.83,.067,1.3),(.9,.057,.88),(.94,.053,.7),(1.,.061,.9),(1.13,.062,1.25),
          (1.23,.058,1.13),(1.34,.064,1.2),(1.47,.059,.9),(1.62,.057,.85),
          (1.71,.054,1.35),(1.78,.059,1.37),(1.82,.055,.94),(1.84,.041,.57),(1.855,.034,.36)]
    def sew(name,material,rows,cap=False):
        return loft(a,name,material,["Spine",side+"Arm",side+"ForeArm",side+"Hand"],rows,shape,48,1,cap)
    sew("Gusset sleeve",fabric,rows,True)
    sew("Armhole welt",fabric,[(.132,.071,.7),(.136,.073,.7),(.151,.073,.7),(.155,.07,.7)])
    if kind=="zipper":
        sew("Arm badge",edging,[(.319,.071,.88),(.325,.072,.94),(.387,.072,.93),(.395,.069,.94)])
        sew("Arm badge trim",light,[(.329,.072,.91),(.339,.0726,.91)])
    elif kind=="pullover":
        for k in [0,.116,.16]:
            sew("Raised wool",light,[(.299+k,.0715,.91),(.307+k,.073,.95),(.319+k,.071,.95)])
    arm_ring(a,side,edging,-.051,-.009,.043,.029,"Ribbed cuff")
    if kind!="zipper":
        arm_ring(a,side,light,-.029,-.025,.037,.036,"Wrist yarn")


def keep_lower(a):
    for m in a["meshes"]:
        bm=bmesh.new()
        bm.from_mesh(m.data)
        basis=a["arm"].matrix_world.inverted() @ m.matrix_world
        kill=[]
        for pt in bm.verts:
            x,y,z=(basis@pt.co)*a["scale"]
            if z>.946 or abs(x)>.191 and z>.54:
                kill.append(pt)
        bmesh.ops.delete(bm,geom=kill,context="VERTS")
        bm.to_mesh(m.data)
        bm.free()
        m.data.update()


def fix(a,n):
    act=a["spec"]["acting"]
    kind=act["outfit"]
    act["tight_collar"]=True
    keep_lower(a)
    color=act.get("dye",act["identity"])%len(COLOURS)
    dyed,dark,pale=COLOURS[color]
    body=cloth("Knit • "+kind,tuple(.77*q for q in dyed),
               tuple(q*1.6 for q in dyed),thread=.004 if kind=="zipper" else .008)
    nt=body.node_tree
    grain=nt.nodes.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value=173.
    grain.inputs["Detail"].default_value=2.3
    nt.links.new(nt.nodes.get("Texture Coordinate").outputs["Generated"],grain.inputs["Vector"])
    mix_node=nt.nodes.new("ShaderNodeMixRGB")
    mix_node.blend_type="MULTIPLY"
    mix_node.inputs[0].default_value=.72
    old=nt.nodes.get("Principled BSDF").inputs[0]
    nt.links.new(old.links[0].from_socket,mix_node.inputs[1])
    nt.links.new(grain.outputs[0],mix_node.inputs[2])
    nt.links.new(mix_node.outputs[0],old)
    facing=cloth("Rolled edge",dark,thread=.0085)
    wool=cloth("Ecru thread",pale,thread=.0072)
    twin=cloth("Darn",tuple(.7*p+.3*d for p,d in zip(pale,dyed)),thread=.009)
    brass=solid("Oxidized zip",(.187,.102,.038),.427,.64)
    ivory=solid("Horn",(.324,.274,.165),.304)
    for side in ("Left","Right"):
        sleeve(a,side,body,facing,wool,kind)

    # Draughted through bust, side seam, armhole and neck. Extra room
    # at the hips keeps the centre front off the thighs in seated poses.
    bottom=.817 if kind=="cardigan" else .854
    panel=[(bottom,.185,.153,-.013,.74),(bottom+.014,.188,.155,-.013,.73),
           (.893,.186,.154,-.013,.84),(.962,.178,.151,-.015,1.04),
           (.99,.184,.144,-.015,1.07),(1.013,.164,.142,-.013,1.34),
           (1.056,.16,.136,-.008,1.),(1.093,.169,.132,-.012,.93),
           (1.143,.172,.137,-.011,.71),(1.179,.177,.141,-.009,.63),
           (1.204,.184,.139,-.008,.72),(1.252,.187,.126,-.003,.93),
           (1.299,.183,.109,.005,.63),(1.317,.169,.102,.008,.42),
           (1.341,.112,.087,.003,.27),(1.35,.071,.063,.003,.18)]
    chain=["Hips","Spine02","Spine01","Spine"]
    length=np.array(panel)
    x0=C.rest(a,"Hips")[0]
    def surface(h,t,stand=0):
        w,d,y,gather=[np.interp(h,length[:,0],col) for col in length.T[1:]]
        front=cos(t)
        ridge=.0022*sin(11.*t-12.*h)+.0033*sin(5.*t+11.4*h)+.0018*cos(23.*t+2.*h)
        ridge+=.007*sin(46*h+3.1*cos(t*3.))*exp(-((h-.995)/.082)**2)
        ridge*=gather
        ridge+=.0044*sin(94*h+cos(t*3.)*3.6)*exp(-((h-1.111)/.136)**2)*sin(t)**4
        if kind=="pullover":
            ridge+=.0013*cos(68.*t+.67*sin(93.*h))
        if kind=="cardigan":
            ridge+=.0041*max(0,cos(t*3.1))**4
        x=(w+ridge+stand)*sin(t)+x0
        y-=(d+ridge+stand)*front
        z=h+(.006*sin(t-.9)+.0075*sin(3.*t+8.3*h))*gather
        return np.array((x,y,z)),np.interp(h,[.938,1.038,1.146,1.25],[0,1./3,2./3,1.])
    def border(name,material,zlist,offset):
        def point(i,row,t):
            return surface(row,t,offset)
        return loft(a,name,material,chain,zlist,point,64,1,False)
    jumper=border("Dressing jacket",body,[row[0] for row in panel],0)
    border("Welt",facing,[bottom-.006,bottom+.001,bottom+.026,bottom+.028],.0035)
    border("Understitch",wool,[bottom+.021,bottom+.024],.0042)
    # Raised patterned yoke with real contrast thread. Use a zigzag
    # in stitch space instead of a decal which slides when the arm moves.
    if kind=="pullover":
        for z,wave,mat in [(1.173,0,wool),(1.185,.013,twin),(1.211,.013,wool),(1.225,0,twin)]:
            def points(i,row,t):
                saw=abs((t*7/pi)%2-1)-.5
                return surface(row+saw*wave*2,t,.0046)
            loft(a,"Fair Isle",mat,chain,[z-.003,z+.001,z+.006],points,112,0,False)
    def frontstrip(name,start,end,width,material,stand=.008,position=lambda h:0.):
        def p(i,h,t):
            point,s=surface(h,position(h)+width*sin(t),stand+.003*cos(t))
            return point,s
        loft(a,name,material,chain,np.linspace(start,end,51),p,18,1)
    if kind=="cardigan":
        def opening(z):
            return .079+.32*np.clip((z-1.02)/.25,0.,1.)**1.3
        for sign in (-1.,1.):
            frontstrip("Folded facing",bottom,1.343,.099,facing,.009,lambda h:sign*opening(h))
            frontstrip("Button seam",bottom+.012,1.336,.012,wool,.0126,lambda h:sign*(.064+opening(h)))
        frontstrip("Placket",bottom+.002,1.327,.069,twin,.006)
        studs=np.arange(bottom+.048,1.34,.074)
    elif kind=="zipper":
        frontstrip("Storm flap",bottom-.001,1.33,.135,facing)
        frontstrip("Brass zip",bottom+.004,1.34,.021,brass,.014)
        frontstrip("Draw loop",1.257,1.314,.042,wool,.02)
        studs=[1.308]
    else:
        studs=[]
    for z in studs:
        def stud(i,row,t):
            q,k=surface(z,0.,.014)
            r,d=row
            return q+np.array((r*sin(t),d,r*cos(t))),k
        loft(a,"Button",ivory if kind=="cardigan" else brass,chain,
             [(.007,.005),(.010,.001),(.009,-.004),(.007,-.006),(.005,-.005)],stud,18,1)
    def neck(i,row,t):
        z,w,d=row
        crimp=.0015*sin(t*27.)+.0022*sin(t*8.+z*2.)
        dip=max(0.,cos(t))**4
        return (x0+sin(t)*(w+crimp),-.004-cos(t)*(d+crimp),z-.018*dip+.004*sin(t+37*z)),np.clip((z-1.328)/.104,0.,.81)
    collar=["Spine","neck"]
    c=[(1.292,.107,.091),(1.311,.117,.116),(1.327,.108,.109),(1.335,.096,.101),
       (1.353,.086,.094),(1.363,.085,.090),(1.375,.078,.076),(1.377,.062,.068),(1.349,.049,.05)]
    loft(a,"Rolled neck",facing if kind!="cardigan" else twin,collar,c,neck,72,1,False)
    loft(a,"Interlock",wool,collar,[(1.352,.087,.096),(1.356,.087,.095)],neck,72,0,False)

