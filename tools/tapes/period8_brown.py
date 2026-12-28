"""Four-legged cast for THE RATION PARTY.

The body advances on a trail. Each pair of paws remembers the distance
to its last planted footprint so no small feet ski across the boards.
The tail follows a delayed trace of the pelvis and settles in a bend.
All linear dimensions here in metres.
"""
from period8_tools import *
from mathutils import Euler
from math import floor
import random


def coat(name,root,profile,fur,short,long,seed,count):
    """Shell sections along Y. Guard hairs follow the grain towards the tail."""
    def point(p,t,w=.0):
        y,centre,rx,rz=p
        return V(((rx+w)*cos(t),y,centre+(rz+w)*sin(t)))
    ob=skin(name,[[point(r,tau*k/36.) for k in range(36)] for r in profile],fur,root,True)
    ob.data.flip_normals()
    sub=ob.modifiers.new("Soft back","SUBSURF")
    sub.render_levels=1
    rng=random.Random(seed)
    verts=[]
    tris=[]
    mats=[]
    for i in range(count):
        t=rng.uniform(-pi,pi)
        j=rng.randrange(1,len(profile)-2)
        q=rng.uniform(.0,1.)
        tau0=t+.025*sin(3*t+j)
        p=point(profile[j],t,-.00054).lerp(point(profile[j+1],tau0,-.00054),q)
        u=V((-sin(t),.0,cos(t)))*rng.uniform(.00018,.0005)
        length=rng.uniform(.0012,.0046)
        n=V((cos(t),.0,sin(t)))
        m=p+V((rng.uniform(-.0006,.0006),length,rng.uniform(-.0007,.0007)))+n*rng.uniform(.00079,.002)
        verts.extend((p-u,p+u,m))
        tris.append((3*i,3*i+1,3*i+2))
        mats.append(0 if i%5 else 1)
    mesh=bpy.data.meshes.new(name+" hairs")
    mesh.from_pydata(verts,[],tris)
    mesh.materials.append(short)
    mesh.materials.append(long)
    mesh.polygons.foreach_set("material_index",mats)
    obj=bpy.data.objects.new(name+" hairs",mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent=root
    return ob


def face(core,tones,seed):
    fur,felt,tip,rose,pink,wet=tones
    head=prop(pivot("Muzzle",(0,-.065,.047)),core)
    coat("Snout",head,[(-.063,-.011,.002,.002),(-.058,-.012,.007,.006),
         (-.051,-.011,.012,.009),(-.042,-.007,.015,.013),(-.031,-.001,.019,.018),
         (-.026,.003,.021,.021),(-.012,.006,.022,.023),(.0,.006,.022,.023),
         (.012,.001,.019,.021),(.025,-.003,.013,.01),(.031,-.004,.001,.001)],
         fur,felt,tip,seed+117,1643)
    prop(L.ball("Chin",.011,(.0,-.039,-.013),felt,2,(1.134,1.74,.684)),head)
    sniff=prop(pivot("Sniff",(.0,-.058,-.01)),head)
    prop(L.ball("Nose",.0054,(.0,-.001,.0),rose,2,(1.251,.871,.733)),sniff)
    gleam=L.mat("Liquid highlight",(.413,.371,.239),rough=.121,emit=(1.,.731,.419),emit_strength=.6)
    ears=[]
    whiskers=[]
    for side in (-1,1):
        prop(L.ball("Nostril",.00147,(side*.003,-.00417,.0011),wet,2),sniff)
        gaze=V((side*.01897,-.026,.007))
        prop(L.ball("Shadow of eye",.00737,gaze-V((side*.001,.0,.0)),felt,3,(.671,1.11,.871)),head)
        prop(L.ball("Eye",.00537,gaze,wet,3),head)
        prop(L.ball("Bead",.001,gaze+V((.00383*side,-.00274,.0017)),gleam,2),head)
        ear=prop(pivot("Pinna",(side*.015,-.008,.014)),head)
        eargrid=[]
        for r in (.002,.41,.81,.96,1.,.971,.86,.417,.001):
            i=len(eargrid)
            eargrid.append([(.0133*cos(t)*r,-.0073*r**1.8+(.0021 if i>=5 else 0.),
                .0141+.0163*r*sin(t)) for t in (tau*j/31 for j in range(31))])
        lobes=skin("Ear",eargrid,pink,ear,True)
        lobes.data.materials.append(rose)
        for poly in lobes.data.polygons:
            if poly.index>91:
                poly.material_index=1
        prop(rope("Inner ear",[(.011*cos(t),-.0063,.015+.013*sin(t)) for t in
             (tau*k/25-.763 for k in range(19))],rose,.00073),ear)
        ears.append(ear)
        cheek=prop(pivot("Whiskers",(side*.01,-.05,-.009)),head)
        rng=random.Random(seed+side)
        for k in range(11):
            d=rng.uniform(.032,.077)
            x=rng.uniform(-.016,.026)
            z=rng.uniform(-.013,.016)
            strand=rope("Whisker",[(side*d*t,-.009*sin(t*pi)+.741*t*x,
                 z*t+.003*sin(t*pi)-.002*t*t) for t in (j/9. for j in range(10))],tip,.00021)
            strand.parent=cheek
            for j,pt in enumerate(strand.data.splines[0].points):
                pt.radius=1.3-.098*j
        whiskers.append(cheek)
    return head,sniff,ears,whiskers


def legs(core,tones):
    fur,felt,tip,rose,pink,wet=tones
    limbs=[]
    for side in (-1,1):
        for rear in (False,True):
            hip=V((side*(.021 if rear else .014),.034 if rear else -.036,.046))
            r=.0154 if rear else .0097
            thigh=prop(L.ball("Haunch" if rear else "Shoulder",1.,(0,0,0),fur,2),core)
            shin=prop(L.ball("Hock",1.,(0,0,0),felt,2),core)
            ankle=prop(L.ball("Heel",1.,(0,0,0),rose,2),core)
            toes=prop(pivot("Foot",(0,0,.0)),core)
            prop(L.ball("Pad",.0053,(0,-.0059,.00456),rose,2,(1.31,2.04,.66)),toes)
            for i in range(5 if rear else 4):
                d=i-(2 if rear else 1.5)
                m=V((d*.0023,-.013,.00273))
                t=V((d*.0044,-.023+.00156*d*d,.00181))
                prop(rod("Digit",m,t,.00134,pink,.001),toes)
                prop(rod("Nail",t,t+V((d*.00056,-.0023,-.0011)),.00083,tip,.00026),toes)
            limbs.append((side,rear,hip,r,thigh,shin,ankle,toes))
    return limbs


def legpart(ob,f,a,b,w):
    d=b-a
    ob.location=(a+b)*.5
    ob.scale=(w,w,d.length*.59)
    ob.rotation_mode="QUATERNION"
    ob.rotation_quaternion=d.to_track_quat("Z","Y")
    for field in ("location","scale","rotation_quaternion"):
        ob.keyframe_insert(field,frame=f)


def run(path,look,size,n,seed,alt=False,grip=None):
    """path=(f,(x,y,floor,yaw)), look=(f,(pitch,tilt,turn)).
    The catch at the front of a step uses the next planted position,
    relative to the advancing body. Returns world nose and eye tracks.
    """
    fur=layered("Dark fur" if alt else "Grey fur",
         (.013,.009,.006) if alt else (.039,.022,.011),
         (.104,.086,.063) if alt else (.249,.157,.076),37,.013,.937,.0,.256)
    felt=layered("Sable guard",(.033,.022,.013),(.134,.067,.051),43,.018,.81)
    tip=layered("Pale tips",(.174,.112,.061),(.543,.381,.214),18,.013,.796)
    rose=layered("Skin of ear",(.082,.029,.022),(.346,.164,.119),14,.016,.641)
    pink=layered("Pink tissue",(.19,.058,.046),(.616,.309,.221),11,.024,.684)
    wet=L.mat("Black glass",(.002,.0017,.0013),rough=.083,spec=.784)
    tones=fur,felt,tip,rose,pink,wet
    core=pivot("Brown rat",(0,0,.0))
    core.scale=(size,)*3
    shell=prop(pivot("Hump",(0,0,.0)),core)
    coat("Back",shell,[(-.081,.044,.004,.004),(-.072,.044,.019,.018),
         (-.054,.048,.026,.028),(-.042,.048,.028,.029),(-.029,.045,.028,.03),
         (-.012,.046,.029,.033),(.011,.051,.033,.036),(.029,.053,.036,.04),
         (.052,.054,.039,.041),(.069,.051,.039,.041),(.083,.048,.034,.036),
         (.096,.044,.026,.026),(.104,.039,.016,.016),(.109,.036,.006,.004)],
         fur,felt,tip,seed,4447)
    prop(L.ball("Soft belly",.028,(.0,.01,.034),tip,3,(.924,2.41,.746)),shell)
    head,sniff,ears,whiskers=face(core,tones,seed)
    limbs=legs(core,tones)
    if grip is not None:
        grip['root']=head
        grip['scale']=size
        grip['tones']=tones
    tail=rope("Tail",[(0.,0.,0.) for i in range(21)],rose,.0061*size)
    points=tail.data.splines[0].points
    tail.data.bevel_resolution=2
    for i,p in enumerate(points):
        p.radius=1.-.834*i/20.
    frames={}
    dist={}
    p=None
    s=0.
    tailpos=[]
    for f in range(-7,n+9):
        x,y,z,yaw=value(path,f)
        loc=V((x,y,z))
        m=Matrix.Rotation(radians(yaw),3,"Z")
        if p is not None:
            s+=(loc-p).length/size
        frames[f]=(loc,m,yaw)
        dist[f]=s
        p=loc
    eye={}
    nose={}
    for f in range(1,n+1):
        loc,m,yaw=frames[f]
        key(core,f,loc,(0.,0.,yaw))
        v=min(1.,(dist[f+1]-dist[f-1])*13)
        stride=.149
        u=dist[f]/stride
        b=.00163*sin(f*.391+seed)+v*.0043*sin(u*tau)
        lean=.009*min(1.,max(.0,-value(look,f)[0]/26))
        key(shell,f,(.0,.0,b),(-267*lean,4.*v*sin(u*pi+.871),.0))
        pitch,bank,twist=value(look,f)
        pose=(pitch+3.*v*sin(u*tau+seed),bank,twist+2.9*sin(f*.091+seed))
        at=V((.0,-.064,.047+b*.39+lean))
        key(head,f,at,pose)
        key(sniff,f,(.0,-.059-.00187*sin(f*2.13+seed),-.01+.0013*cos(f*2.1+seed)))
        r=Euler(tuple(map(radians,pose))).to_matrix()
        nose[f]=loc+m@(at+r@V((.0,-.062,-.011)))*size
        if grip is not None:
            grip[f]=(loc+m@at*size,m@r)
        eye[f]=loc+m@(at+r@V((.0,-.026,.007)))*size
        for i,ear in enumerate(ears):
            d=-1 if i==0 else 1
            key(ear,f,angles=(-19-28*v-21*damp(f,78+17*i+seed%9,7.,6.),
                  19*d+4*sin(f*.164),d*(36+11*cos(f*.236+seed))))
            key(whiskers[i],f,angles=(8.*sin(f*.651),4*d,d*(7.9*sin(f*.859+seed)+9.*v)))
        # A foot stays down for 47 percent of a cycle. Find its mark on
        # the floor from the distance curve at the middle of the stance.
        def mark(r):
            last=f-8
            while last<f+7 and dist[last+1]<r:
                last+=1
            k=max(.0,min(1.,(r-dist[last])/max(1.e-7,dist[last+1]-dist[last])))
            orig=frames[last][0].lerp(frames[last+1][0],k)
            yaw=frames[last][2]+k*(frames[last+1][2]-frames[last][2])
            q=orig+size*(Matrix.Rotation(radians(yaw),3,"Z")@rest)
            return m.transposed()@(q-loc)/size
        for side,rear,h,r,thigh,shin,ankle,toes in limbs:
            rest=V((side*(.032 if rear else .019),.044 if rear else -.051,.0))
            phase=(u+(.21 if rear else .73)+(.5 if side>0 else .0))%1.
            anchor=dist[f]+(.235-phase)*stride
            step=mark(anchor)
            if phase>.47:
                t=(phase-.47)/.53
                step=step.lerp(mark(anchor+stride),t*t*(3.-2*t))
                step.z+=.019*v*sin(t*pi)
            step=step.lerp(rest,max(.0,1.-v*2.9))
            step.x=max(.014,min(.058,step.x*side))*side
            step.y=max(rest.y-.046,min(rest.y+.046,step.y))
            step.z=max(.0,min(.032,step.z))
            key(toes,f,step,angles=(.0,0,11.*side))
            hook=step+V((0,.013 if rear else .002,.012))
            top=h+V((.0,.0,b))
            knee=(hook+top)*.5+V((.001*side,(-.019 if rear else .013),.002))
            legpart(thigh,f,top,knee,r)
            legpart(shin,f,knee,hook,r*.601)
            legpart(ankle,f,hook,step+V((.0,-.013,.003)),.0049)
        anchor=loc+m@V((.0,.097,.041+b))*size
        if not tailpos:
            tailpos=[loc+m@V((.0,.097+.011*i,.009))*size for i in range(len(points))]
        for i,pt in enumerate(points):
            t=i/(len(points)-1)
            if not i:
                q=anchor
            else:
                wiggle=.061*sin(f*.132+seed+i*.267)+.082*sin(i*.438+seed)
                sig=m@V((wiggle,.0,.0))
                d=tailpos[i]-q
                d.z=0
                d=(d.normalized()+sig).normalized()
                q=q+d*(.0112*size)
                q.z=loc.z+size*(.001+.005*pt.radius+max(.0,.035+b)*max(0.,1-i/5.)**1.38)
            tailpos[i]=q.copy()
            pt.co=(*q,1.)
            pt.keyframe_insert("co",frame=f)
    return nose,eye

