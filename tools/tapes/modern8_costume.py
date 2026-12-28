"""The witnesses' dress shirts. Fitted collar, creased centre placket, spare
pen in the ticket pocket, a draped tie and folded French cuffs. The shirt
panels have their own skinning weights so wrist and tie can move separately.
"""
from math import pi,sin,cos,exp
import numpy as np
import bpy,bmesh
import cast8 as C
import knit8
from wardrobe8 import cloth, solid, loft, arm_ring

# Upper, fold, trimming, optional tie. Only original cloth and stitching here.
COLOURS={
    "oxford": ((.364,.382,.344),(.243,.257,.235),(.459,.47,.406),(.091,.035,.015)),
    "midnight": ((.057,.078,.093),(.029,.041,.053),(.116,.142,.147),(.184,.112,.052)),
    "terminal": ((.195,.257,.31),(.144,.18,.215),(.239,.298,.351),(.021,.029,.045)),
    "driver": ((.202,.159,.12),(.135,.096,.068),(.311,.278,.21),None),
    "overtime": ((.159,.154,.149),(.081,.075,.067),(.228,.213,.183),None),
    "ward": ((.087,.146,.137),(.043,.082,.068),(.138,.197,.16),None),
    "canvas": ((.117,.083,.053),(.085,.05,.025),(.19,.137,.095),None),
    "blue": ((.098,.131,.173),(.064,.082,.114),(.125,.16,.222),None),
    "linen": ((.404,.389,.365),(.289,.265,.243),(.483,.448,.391),None),
    "evening": ((.248,.185,.166),(.151,.128,.107),(.337,.28,.24),(.051,.038,.031)),
}


def trim(a):
    for m in a["meshes"]:
        bm=bmesh.new()
        bm.from_mesh(m.data)
        basis=a["arm"].matrix_world.inverted()@m.matrix_world
        clear=[]
        for pt in bm.verts:
            x,y,z=(basis@pt.co)*a["scale"]
            if z>1.027 or abs(x)>.229 and z>.564:
                clear.append(pt)
            elif z>.854 and a["spec"]["acting"].get("tuck"):
                # Fold the old waistband inside the untucked shirt tail.
                if z>.964:
                    clear.append(pt)
                    continue
                p=basis@pt.co
                fac=min(1.,max(0.,(z-.854)/.072))
                p.x*=1.-.135*fac
                p.y*=1.-.26*fac
                pt.co=basis.inverted()@p
            elif z>.882 and a["spec"].get("acting",{}).get("dart"):
                amount=min(1.,(z-.882)/.076)
                p=basis@pt.co
                p.x*=1.-.11*amount
                p.y*=1.-.28*amount
                pt.co=basis.inverted()@p
        bmesh.ops.delete(bm,geom=clear,context="VERTS")
        bm.to_mesh(m.data)
        bm.free()
        m.data.update()


def office(a):
    act=a["spec"]["acting"]
    model=act["shirt"]
    dye,fold,thread,tie=COLOURS[model]
    trim(a)
    poplin=cloth("8 Poplin",dye,thread=.0048)
    facing=cloth("8 Fold",fold,thread=.0051)
    hemming=cloth("8 Stitching",thread,thread=.0052)
    leather=cloth("8 Brown leather",(.051,.029,.018),rough=.46,sheen=.04,thread=.0016)
    white=solid("8 Horn",(.415,.377,.326),.312)
    pen=solid("8 Reservoir",(.026,.042,.059),.283)
    brass=solid("8 Pen clip",(.261,.19,.092),.326,.68)
    for side in ("Left","Right"):
        if side in act.get("rolled",()):
            rolled_sleeve(a,side,poplin,facing,hemming)
            continue
        knit8.sleeve(a,side,poplin,poplin,hemming,"shirt")
        arm_ring(a,side,facing,-.061,-.013,.047,.042,"8 French cuff")
        arm_ring(a,side,hemming,-.019,-.017,.043,.043,"8 Bound edge")
    for welt in bpy.context.scene.objects:
        if welt.parent==a["arm"] and welt.name.startswith("Armhole welt"):
            welt.hide_render=True
    body=["Hips","Spine02","Spine01","Spine"]
    if act.get("tie_clip"):
        body=["Hips","Spine02","Spine"]
    # Rest panels measured at hem, waist and hip, three darts at the upper
    # chest, a breast pocket centred clear of the armhole and the tie.
    panel=np.array([
        (.923,.172,.133,.014,.23),(.951,.185,.153,.014,.34),(.974,.191,.157,.012,.44),
        (.986,.188,.156,.008,.61),(.998,.193,.158,.011,1.),(1.017,.20,.164,.007,1.3),
        (1.049,.196,.163,.004,1.1),(1.091,.181,.152,.01,.87),(1.127,.176,.147,.013,.86),
        (1.168,.181,.148,.016,.64),(1.227,.191,.151,.02,.56),(1.284,.202,.145,.024,.58),
        (1.339,.216,.144,.026,.68),(1.383,.214,.13,.039,.39),(1.418,.194,.116,.041,.38),
        (1.438,.157,.102,.041,.26),(1.449,.103,.089,.042,.17),(1.463,.073,.064,.044,.03)])
    x0=C.rest(a,"Hips")[0]
    if act.get("dart"):
        for row in panel:
            z=row[0]
            fac=min(1.,max(0.,(z-.978)/.062))
            row[2]-=.029*exp(-((z-1.046)/.135)**2)*fac
            row[3]+=.009*exp(-((z-1.038)/.158)**2)*fac
    def surface(z,t,relief=0):
        w,d,y,f=[np.interp(z,panel[:,0],col) for col in panel.T[1:]]
        wrinkle=.0034*sin(t*8+.8*z)+.0014*sin(t*22-6*z)+.0024*cos(4.*t+z*15.)
        wrinkle+=.008*exp(-((z-1.039)/.114)**2)*cos(t*3.+z*61.+2.*cos(t*2.))
        wrinkle+=.0034*exp(-((z-1.359)/.078)**2)*sin(15*t+z*27.)
        if act.get("lived"):
            # Compressed cotton creases fan out from the side seams.
            # Darts at the breast and placket pull against the grain.
            side=sin(t)
            gather=exp(-((z-1.213)/.173)**2)*(.37+.63*abs(side))
            gather*=act.get("wear",1.)
            wrinkle+=gather*(.0082*cos(92*z+15*side-1.8*cos(t*5))+
                             .0043*sin(159*z-9*side+3*cos(t*6+13*z)))
            dart=exp(-((z-1.324)/.109)**2)*max(0.,cos(t))
            wrinkle+=dart*.0051*sin(54*z+27*t+1.2*cos(t*6))
        r=f*wrinkle+relief
        p=np.array((x0+(w+r)*sin(t),y-(d+r)*cos(t),z+.003*f*sin(9*t+2.4*z)))
        if act.get("dart") and z<.951:
            fac=max(.5,1.-10.*(.951-z))
            p[:2]*=fac
        if act.get("tie_clip"):
            return p,np.interp(z,[1.012,1.092,1.39],[0,.5,1.])
        return p,np.interp(z,[1.012,1.127,1.232,1.354],[0,1/3,2/3,1.])
    def seam(name,material,heights,relief):
        def sample(i,z,t):
            return surface(z,t,relief)
        return loft(a,name,material,body,heights,sample,60,1,False)
    heights=np.unique(np.r_[panel[:,0],np.linspace(.999,1.428,51)]) if act.get("lived") else panel[:,0]
    seam("8 Shirt",poplin,heights,0.)
    seam("8 Belt",leather,[.942,.947,.951,.967,.977,.979],.004)
    seam("8 Belt seam",facing,[.973,.975],.0057)
    if model=="driver" or act.get("long_tail"):
        def hem(i,row,t):
            p,weight=surface(row,t,.013)
            if act.get("long_tail"):
                p[2]-=.094*max(0.,(1.031-row)/.057)
            else:
                p[2]-=.038*max(0.,-cos(t))**4
            return p,weight
        loft(a,"8 Shirt tails",poplin,body,[.974,.977,.997,1.012,1.021,1.031],hem,48,1,False)
    def strip(name,material,zs,u,w,stand,d=.002,seg=18):
        def p(i,z,t):
            ang=u(z) if callable(u) else u
            amount=w(z) if callable(w) else w
            off=stand(z) if callable(stand) else stand
            return surface(z,ang+amount*sin(t),off+d*cos(t))
        return loft(a,name,material,body,zs,p,seg,1)
    placket=np.linspace(.972,1.457,56)
    if act.get("tie_clip"): placket=np.linspace(.972,1.196,24)
    lean=lambda z:.013+.019*sin((z-1.21)*7.8)
    strip("8 Placket",facing,placket,lean,.077,.0058)
    strip("8 Facing",poplin,placket,lean,.069,.0076)
    for sign in (-1.,1.):
        strip("8 Seam",hemming,placket,lambda z:lean(z)+.058*sign,.0036,.0096,.0009)
    for h in [1.039,1.119,1.201,1.281,1.371,1.419]:
        if act.get("tie_clip"): continue
        strip("8 Shirt stud",white,[h-.005,h-.004,h,h+.004,h+.005],lean,
              lambda z:.026-.016*((h-z)/.005)**2,.011,.0028,14)
    # Right breast double hemmed pocket with retaining clip.
    if act.get("pocket",True):
        u=.562
        strip("8 Ticket pocket",poplin,np.linspace(1.193,1.319,21),u,.287,.0063)
        strip("8 Pocket seam",facing,[1.301,1.314,1.317,1.32],u,.289,.012)
        strip("8 Hastily borrowed pen",pen,[1.311,1.315,1.349,1.357],u-.085,.028,.012,.005)
        strip("8 Pen cap",brass,[1.345,1.352,1.357],u-.085,.028,.013,.0053)
        strip("8 Nib",brass,[1.299,1.303,1.342,1.35],u-.085,.009,.021)
    # Collar stand folds over the rear neck seam, then two separate points
    # descend either side of the tie knot. Front gap is deliberately uneven.
    neck=["Spine","neck"]
    def profile(i,row,t):
        w,d,z,roll=row
        p=(x0+w*sin(t),.04-d*cos(t)-.024*max(0.,cos(t)),z-.026*max(0.,cos(t)))
        return np.array(p),roll
    loft(a,"8 Stand",poplin,neck,[(.098,.093,1.425,.12),(.104,.094,1.439,.16),
        (.093,.079,1.473,.35),(.088,.075,1.492,.51),(.086,.071,1.498,.5),(.06,.052,1.486,.58)],profile,48,1,False)
    for sign in (-1.,1.):
        def lapel(i,row,t):
            x,z,w,d,amt=row
            depth=sin(t)*w
            if act.get("lived"):
                sag=max(0.,(1.446-z)/.066)**1.7
                x+=sign*sag*.006
                z+=sign*sag*.011
                d-=sag*(.006+.004*sign)
            return np.array((x0+sign*(x+depth),d+cos(t)*.004+depth*.31,z+depth*.26)),amt
        loft(a,"8 Collar point",hemming,neck,[
            (.071,1.38,.002,-.091,.059),(.069,1.385,.011,-.091,.071),
            (.058,1.419,.041,-.081,.11),(.057,1.438,.045,-.068,.22),
            (.057,1.458,.041,-.056,.29),(.061,1.472,.023,-.036,.39)],lapel,24,1)
    if tie and act.get("tie",True):
        silk=cloth("8 Dull silk",tie,rough=.51,sheen=.091,thread=.0034)
        def point(i,row,t):
            z,w,d,u=row
            return surface(z,u+w*sin(t),d+.005*cos(t)+.0022*cos(t*3.))
        scarf=[
            (1.003,.004,.028,.21),(1.051,.222,.029,.189),(1.058,.224,.029,.186),
            (1.109,.218,.029,.161),(1.181,.175,.024,.114),(1.246,.152,.023,.062),
            (1.358,.092,.021,.018),(1.403,.13,.021,.008),(1.426,.083,.022,.003)]
        if act.get("tie_clip"):
            # Preserve the central fold through the patient's sharp forward
            # heave. The silk and the shirt now carry the same vertex rows.
            ref=np.array(scarf)
            zs=sorted({*ref[:,0],*(v for v in panel[:,0] if 1.01<v<1.426)})
            scarf=[(z,np.interp(z,ref[:,0],ref[:,1])*1.11,
                     np.interp(z,[1.003,1.187,1.221,1.284,1.339,1.361,1.409],[.024,.02,.022,.038,.036,.025,.019]),
                     np.interp(z,ref[:,0],ref[:,3])*.63) for z in zs]
            strip("8 Tie clip",brass,[1.192,1.193,1.2,1.201],.053,.209,.029,.0023,24)
        loft(a,"8 Four in hand",silk,body,scarf,point,28,1)
        loft(a,"8 Knot",silk,body,[(1.388,.074,.023,.004),(1.398,.117,.031,.003),
              (1.429,.192,.033,.002),(1.44,.216,.025,0.),(1.451,.112,.012,0.)],point,24,1)



def rolled_sleeve(a,side,poplin,facing,thread):
    """Lift one sleeve above an exposed upper arm. Arm and wrist keep the
    character's actual skin and UVs. Sleeve has an inverted outer turn."""
    import cast_geo8 as G
    raw=G.shape(a["spec"]["acting"]["identity"],False)[0]
    points=G.xyz(raw)
    tag="."+side[0]
    p,e,w=[G.point(points,k+tag) for k in ("upperarm01","lowerarm01","wrist")]
    shoulder,elbow,wrist=[C.rest(a,side+k) for k in ("Arm","ForeArm","Hand")]
    upper,lower=side+"Arm",side+"ForeArm"
    sh=G.basis(elbow-shoulder,[0,-1,0])
    lo=G.basis(wrist-elbow,[0,-1,.13])
    localUp=(points-e)@G.basis(e-p,[0,-1,0])
    localLo=(points-e)@G.basis(w-e,[0,-1,.13])
    up=localUp.copy()
    fore=localLo.copy()
    up[:,0]*=np.linalg.norm(elbow-shoulder)/np.linalg.norm(e-p)
    fore[:,0]*=np.linalg.norm(wrist-elbow)/np.linalg.norm(w-e)
    depth=(up[:,0]+fore[:,0])*.5
    limb=np.zeros(len(points),dtype=bool)
    limb[G.GROUP["body"]]=True
    limb &= (depth>-.218)&(fore[:,0] < np.linalg.norm(wrist-elbow)-.006)
    limb &= (np.minimum(np.linalg.norm(fore[:,1:],axis=1),np.linalg.norm(up[:,1:],axis=1))<.087)
    blend=np.clip(depth/.094+.5,0.,1.)
    blend=(blend**2*(3.-2.*blend))[:,None]
    v=elbow+(fore@lo.T)*blend+(up@sh.T)*(1.-blend)
    glove=next(o for o in bpy.context.scene.objects if o.parent==a["arm"] and o.name.startswith("Fingers") and side in o.name)
    skin=glove.data.materials[0]
    ids,faces,uv=G.subset(limb)
    arm=C.form(a,upper,"8 Rolled arm",v[ids],faces,uv,skin)
    C.distribute(arm,(upper,lower),blend[ids,0])
    arm.modifiers[0].use_deform_preserve_volume=True
    def ring(i,row,t):
        u,r=row
        radius=r+.0027*sin(t*7+u*13.)+.0019*cos(t*5-u*28.)
        center=shoulder+(elbow-shoulder)*u
        if a["spec"]["acting"].get("short"):
            radius*=.886
            center[0]*=1.-.062*np.clip((.131-u)/.266,0.,1.)
            center[2]-=.008*np.clip((.14-u)/.26,0.,1.)
        point=center+sh[:,1]*(radius*1.08*cos(t))+sh[:,2]*(radius*sin(t))
        return point,np.interp(u,[-.28,.09,.24],[.41,.86,1.])
    loft(a,"8 High sleeve",poplin,["Spine",upper],[(-.29,.02),(-.25,.047),(-.19,.067),(-.09,.083),
         (.05,.084),(.14,.077),(.22,.079),(.258,.076),(.277,.082),(.299,.072),(.31,.064)],ring,44,1,True)
    loft(a,"8 Turnback",facing,["Spine",upper],[(.216,.078),(.228,.083),(.297,.084),(.314,.078),(.32,.068)],ring,44,1,False)
    loft(a,"8 Upper arm seam",thread,["Spine",upper],[(.244,.084),(.252,.084)],ring,44,1,False)



def day_shift(a):
    """Refit ward fabric for standing and walking. Seated episodes retain the
    original rise and gather. Rolled fronts can follow a lifted elbow without
    passing through the waist when the actor reaches down."""
    collars=[]
    candidates=[ob for ob in bpy.context.scene.objects if ob.parent==a["arm"] and ob.type=="MESH"]
    for ob in candidates:
        if ob.name.startswith(("Ward blouse","Hem binding")) and ob.data.shape_keys:
            gather=ob.data.shape_keys.key_blocks.get("Gather")
            if gather:
                gather.mute=True
        if ob.name.startswith(("Collar","Narrow piping")):
            collars.append(ob)
        if not ob.name.startswith(("Sleeve","Binding")):
            continue
        # Follow the existing centreline of each pattern row so the blend
        # weights stay continuous when the elbow folds in.
        verts=ob.data.vertices
        if len(verts)%36: continue
        for start in range(0,len(verts),36):
            batch=[verts[i] for i in range(start,start+36)]
            center=sum((p.co.copy() for p in batch),batch[0].co*0.)/36
            h=center.z*a["scale"]
            strength=np.clip((h-1.248)/.137,0.,1.)
            k=.772+.013*strength
            for point in batch:
                flat=point.co-center
                point.co.x=center.x+k*flat.x
                point.co.y=center.y+(k+.024)*flat.y
                point.co.z=center.z+.83*flat.z
                point.co.x*=1.-.059*strength
                point.co.z-=.007*strength/a["scale"]
        ob.data.update()
    if collars:
        mat=collars[0].data.materials[0]
        def neck(i,row,t):
            z,w,d=row
            front=max(0.,cos(t))**6
            return (w*sin(t),.011-(d+.021*front)*cos(t),z-.021*front),.124
        loft(a,"8 Neckband",mat,["Spine","neck"],[
          (1.385,.123,.089),(1.398,.132,.104),(1.414,.125,.105),(1.436,.101,.095),
          (1.453,.089,.091),(1.462,.08,.08),(1.469,.075,.073),(1.461,.065,.061)],neck,48,1,False)


def shoe_contact(scene,actors,n):
    """Match the floor to the replacement rubber outsole for each footfall."""
    shifts=[]
    for a in actors.values():
        if not a["spec"].get("acting",{}).get("footfall"):
            continue
        soles=[]
        for obj in bpy.context.scene.objects:
            if obj.parent==a["arm"] and obj.name.startswith("Rubber sole"):
                soles.append((a["arm"].pose.bones[obj.vertex_groups[0].name],
                              [v.co.copy() for v in obj.data.vertices[:40]]))
        bodies=[]
        if a["spec"]["acting"]["footfall"]=="body":
            bodies=[ob for ob in scene.objects if ob.type=="MESH" and not ob.hide_render and ob.parent==a["arm"]]
        if soles or bodies: shifts.append((a,soles,bodies,[]))
    if not shifts:return
    for f in range(1,n+1):
        scene.frame_set(f)
        for a,soles,bodies,path in shifts:
            h=[]
            if bodies:
                graph=bpy.context.evaluated_depsgraph_get()
                from mathutils import Vector
                for ob in bodies:
                    ev=ob.evaluated_get(graph)
                    h.append(min((ev.matrix_world@Vector(co)).z for co in ev.bound_box))
                path.append(max(-.116,min(.079,.0015-min(h))))
                continue
            for bone,points in soles:
                m=a["arm"].matrix_world@bone.matrix@bone.bone.matrix_local.inverted()
                h.append(min((m@v).z for v in points))
            path.append(max(-.041,min(.041,.0009-min(h))))
    for a,soles,bodies,path in shifts:
        root=a["root"]
        smooth=np.convolve(np.pad(path,1,mode='edge'),[.184,.632,.184],mode='valid')
        for i,offset in enumerate(smooth,1):
            root.delta_location.z=offset
            root.keyframe_insert("delta_location",index=2,frame=i)

