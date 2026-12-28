"""Daywear. A short walking coat and a pleated skirt carried by the
knees and waist, separately simulated for each woman in the first ranks."""
from period8_tools import *
from period8_street import felt
import bmesh


def patron(s,base=.267):
    s["outfit"]=dict(paint=dict(torso=[base,base*.94,base*.891],arms=[base,base*.94,base*.891],
                            legs=[base*.35,base*.33,base*.294],feet=[.039,.031,.027]))


def sew(a,name,rows,mat,closed=False,weight=None,edge=.0):
    ob=skin(name,rows,mat,loop=closed)
    ob.parent=a["root"]
    groups={}
    if not weight:
        weight=[("Hips",.936),("Spine02",1.054),("Spine01",1.169),
                ("Spine",1.266),("neck",1.339),("Head",1.41)]
    for v in ob.data.vertices:
        z=v.co.z
        for u,q in zip(weight,weight[1:]):
            if z<=q[1]:
                t=max(0.,min(1.,(z-u[1])/(q[1]-u[1])))
                for b,w in ((u[0],1.-t),(q[0],t)):
                    if w==0.:
                        continue
                    if b not in groups:
                        groups[b]=ob.vertex_groups.new(name=b)
                    groups[b].add([v.index],w,"REPLACE")
                break
        else:
            b=weight[-1][0]
            if b not in groups:
                groups[b]=ob.vertex_groups.new(name=b)
            groups[b].add([v.index],1.,"REPLACE")
    mod=ob.modifiers.new("On the body","ARMATURE")
    mod.object=a["arm"]
    mod.use_deform_preserve_volume=True
    if edge:
        turn=ob.modifiers.new("Edge","SOLIDIFY")
        turn.thickness=edge
        turn.offset=0.
    return ob


def soft_layers(a,colour,j,sash):
    # Keep the original boots and stocking tops. The jacket
    # and shoulder cover a trimmed neckline, which varies between cuts.
    arm=a["arm"]
    for m in a['meshes']:
        if m.type!="MESH":
            continue
        bm=bmesh.new()
        bm.from_mesh(m.data)
        matrix=Matrix.Scale(arm.matrix_local.to_scale().x,4) @ arm.matrix_world.inverted() @ m.matrix_world
        tx={v:matrix@v.co for v in bm.verts}
        cut=[v for v,p in tx.items() if p.z>.317]
        bmesh.ops.delete(bm,geom=cut,context="VERTS")
        bm.to_mesh(m.data)
        bm.free()
    dye=tuple(q*.691 for q in colour)
    trim=tuple(q*.371 for q in colour)
    cloth=layered("Daywear"+str(j),dye,colour,8,.006,.852,0,.18)
    silk=L.mat("Facings"+str(j),trim,rough=.594)
    ivory=L.mat("Bone",(.696,.582,.41),rough=.592)
    black=L.mat("Horn",(.047,.023,.011),rough=.51)
    # The jacket broadens below the belt, leaving the skirt free.
    levels=[(.712,.243,.207,-.012),(.731,.242,.209,-.012),(.797,.228,.182,-.012),
        (.884,.209,.171,-.031),(.922,.196,.161,-.022),(.973,.184,.151,-.019),
        (1.011,.169,.142,-.018),(1.05,.16,.142,-.012),(1.087,.162,.141,-.011),
        (1.144,.171,.151,-.014),(1.197,.183,.158,-.01),(1.236,.185,.149,-.009),
        (1.281,.186,.139,-.003),(1.306,.177,.126,.006),(1.335,.143,.103,.002),
        (1.354,.096,.084,-.007),(1.361,.057,.059,-.019)]
    def surface(t,h,depth=0.):
        for u,v in zip(levels,levels[1:]):
            if h<=v[0]:
                f=max(0.,min(1.,(h-u[0])/(v[0]-u[0])))
                w,r,c=[b+(q-b)*f for b,q in zip(u[1:],v[1:])]
                break
        else:
            w,r,c=levels[-1][1:]
        width=max(.161,min(1.,(1.17-h)*3.711))
        dr=(.004*sin(6*t+5.1*h)+.003*sin(t*11-h*2.4)+.003*sin(t*9-h*7.63))*width
        return V(((w+dr+depth)*sin(t)-.006,c-(r+dr+depth)*cos(t),h))
    def panel(label,mat,hs,depth):
        return sew(a,label,[[surface(tau*i/64,h,depth) for i in range(64)] for h in hs],mat,True,edge=.0021)
    panel("Jacket",cloth,[u[0] for u in levels],0.)
    panel("Belt",silk,[.99,.994,1.028,1.031],.007)
    panel("Piping",silk,[.718,.721,.73],.003)
    def border(name,mat,edges,depth):
        return sew(a,name,[[surface(u+(v-u)*t/13,h,depth+.0026*sin(pi*t/13))
                        for t in range(14)] for h,u,v in edges],mat,edge=.0036)
    for d in (-1,1):
        border("Notch",ivory if j%2==1 else silk,
             [(1.106,.031*d,.079*d),(1.188,.076*d,.291*d),(1.258,.211*d,.571*d),
              (1.289,.319*d,.926*d),(1.312,.436*d,.657*d),(1.341,.611*d,.834*d)],.006)
        border("Lapel",silk if j%2==1 else ivory,
             [(1.231,.183*d,.183*d),(1.263,.238*d,.397*d),(1.282,.204*d,.494*d),
               (1.325,.376*d,.791*d),(1.344,.468*d,1.041*d)],.013)
        border("Welt",silk,[(.921,.391*d,.912*d),(.935,.388*d,.894*d)],.006)
    # Ruffled high neck with a dark tie pin and insert.
    panel("Stand",ivory,[1.322,1.33,1.342,1.351],.001)
    insert=[[(w*sin(t)-.005,-.017-r*cos(t),h-.009*cos(t)+.002*sin(22*t))
             for t in (i*tau/64 for i in range(64))]
             for w,r,h in [(.061,.059,1.322),(.083,.079,1.337),(.084,.084,1.359),
                            (.081,.082,1.373),(.057,.061,1.377),(.04,.043,1.362)]]
    sew(a,"Lace",insert,ivory,True)
    # A deep, folded undercollar goes under the back of the neck.
    gusset=[[(-.005+w*sin(t),-.005-r*cos(t),
              h-.011*cos(t)+.009*max(0.,sin(t))+.002*sin(24*t+i*.147))
              for t in (k*tau/64 for k in range(64))]
            for i,(w,r,h) in enumerate([(.138,.129,1.316),(.139,.133,1.329),(.126,.114,1.34),
              (.106,.097,1.355),(.08,.077,1.377),(.068,.063,1.384),(.046,.052,1.379)])]
    sew(a,"French seam",gusset,ivory,True,edge=.0013)
    if sash:
        p=L.mat("Sash stripe"+str(j),sash,rough=.642)
        for off,width,mat in ((0.,.224,p),(-.209,.019,ivory),(.209,.019,ivory)):
            curve=[]
            for k in range(34):
                u=k/33.
                t=.946-1.807*u+off
                h=.857+.493*u
                curve.append([surface(t+width*(i-5)/5.,h,.034+(.003 if off else 0))
                     for i in range(11)])
            sew(a,"Sash",curve,mat,edge=.0021)
    for i,h in enumerate((.782,.848,.915,.976,1.067,1.122,1.187)):
        mid=surface(-.07,h,.008)
        rows=[]
        for z,r in ((.0,.008),(-.004,.0086),(-.006,.006),(-.006,.001)):
            rows.append([mid+V((r*cos(t),z,r*sin(t))) for t in (k*tau/12 for k in range(12))])
        sew(a,"Horn",rows,black if i%3 else ivory,True)
    for d,side in ((-1,"Right"),(1,"Left")):
        elbow,wrist,shoulder=[arm.data.bones[side+k].head_local*arm.matrix_local.to_scale().x
                              for k in ("ForeArm","Hand","Arm")]
        rot=(wrist-elbow).normalized().to_track_quat("Z","Y").to_matrix()
        rows=[]
        for h,r in ((-.093,.048),(-.087,.058),(-.046,.054),(-.019,.046),(-.012,.05),(.001,.048),(.003,.035)):
            rows.append([wrist+rot@V((r*cos(t),r*sin(t),h)) for t in (i*tau/32 for i in range(32))])
        sew(a,"Rolled cuff",rows,silk,True,weight=[(side+"ForeArm",0.)])
        # A cut armhole carries an eased sleeve. The seam takes a
        # little of the shoulder's rotation and shares the elbow bend.
        profile=[(-.297,.032),(-.202,.059),(-.102,.071),(-.01,.076),(.121,.079),
            (.289,.076),(.592,.067),(.836,.059),(.916,.063),(1.,.061),
            (1.091,.062),(1.218,.059),(1.481,.053),(1.691,.051),(1.756,.046),(1.91,.045)]
        rows=[]
        for u,r in profile:
            axis=elbow-shoulder if u<1 else wrist-elbow
            centre=(shoulder+axis*u if u<1 else elbow+axis*(u-1))
            q=(elbow-shoulder).lerp(wrist-elbow,max(0.,min(1.,(u-.71)/.57)))
            m=q.normalized().to_track_quat("Z","Y").to_matrix()
            ring=[]
            for i in range(24):
                t=tau*i/24
                radius=r+.0023*sin(4*t-.043+u*11)+.0031*sin(7*t+u)
                ring.append(centre+m@V((radius*cos(t),radius*sin(t),0)))
            rows.append(ring)
        sleeve=skin("Gathered sleeve",rows,cloth,loop=True)
        sleeve.parent=a["root"]
        sg=[sleeve.vertex_groups.new(name=b) for b in ("Spine",side+"Arm",side+"ForeArm")]
        for k,(u,r) in enumerate(profile):
            gh=max(0.,min(.88,(-u+.093)*2.131))
            gf=max(0.,min(1.,(u-.742)/.459))
            for g,w in zip(sg,(gh,1-gh-gf,gf)):
                if w>.0:
                    g.add(list(range(24*k,24*(k+1))),w,"REPLACE")
        follow=sleeve.modifiers.new("Tailoring","ARMATURE")
        follow.object=arm
        follow.use_deform_preserve_volume=True
        sleeve.modifiers.new("Steam the crease","SUBSURF").render_levels=1
    return cloth,silk


def pleats(a,n,cloth,edging,j,hem=.196):
    rig=a["arm"]
    bp=a["bp"]
    # Capture knee and shin after the turn into the street. Drive the
    # folds from the projected outer edges of each leg, with a short lag.
    rot=Matrix.Rotation(radians(a["spec"].get("yaw",0)),3,"Z")
    inv=rot.inverted()
    scene=bpy.context.scene
    y0=a["spec"]["pos"][2]
    steps=list(range(1,n+1,5))
    if steps[-1]!=n:
        steps.append(n)
    rods=[]
    for f in steps:
        scene.frame_set(f)
        h=bp['Hips'][f-1].copy()
        row=[]
        for side in ("Right","Left"):
            row.append([inv@(rig.matrix_world@rig.pose.bones[side+str(k)].head-h) for k in ("Leg","Foot")])
        rods.append((h,row))
    def form(k):
        h,(one,two)=rods[k]
        prev=rods[max(k-1,0)][1]
        layers=[]
        for u in (0.,.031,.058,.092,.211,.327,.4,.483,.591,.714,.83,.937,.973,.99,1.):
            row=[]
            height=(h.z+.078)*(1-u)+(hem+y0)*u
            for i in range(48):
                t=i*tau/48
                side=sin(t)
                front=-cos(t)
                north=1 if front>0 else -1
                alpha=min(1.,max(0.,(u-.271)*1.39))
                depth=.134+.055*u
                extents=[]
                for d,leg in enumerate((one,two)):
                    knee,heel=leg
                    outer=knee.lerp(heel,max(0.,(u-.52)*1.79))
                    sidefit=1.-min(.82,abs(side-(-.27 if d==0 else .27))*.84)
                    extension=max(.0,north*outer.y)*(.52+.48*sidefit)
                    extents.append(extension)
                depth+=max(extents)*alpha
                dr=(.006+.012*u)*(.801*sin(14*t+.48*sin(6*u)+k*.153)+.357*sin(31*t+u*3.4+j))
                width=.147+.094*u+.018*sin(u*pi)
                lag=.032*sin((k-j*.36)*.451+t)*u
                pt=rot@V(((width+dr)*side,(depth+dr)*front+lag,
                    height+.008*u*sin(17*t+4*u)+.027*u*u*abs(front)**3))
                row.append((h.x+pt.x,h.y+pt.y,pt.z))
            layers.append(row)
        return layers
    garment=skin("Pleated skirt",form(0),cloth,loop=True)
    garment.data.flip_normals()
    garment.data.materials.append(edging)
    for q in garment.data.polygons:
        if q.index//48==12:
            q.material_index=1
    garment.shape_key_add(name="First step")
    for k in range(1,len(steps)):
        f=steps[k]
        step=garment.shape_key_add(name="Walking",from_mix=False)
        step.data.foreach_set("co",[p for row in form(k) for v in row for p in v])
        for t,w in ((steps[k-1],0),(f,1),(steps[min(k+1,len(steps)-1)],0)):
            if t==f and not w:
                continue
            step.value=w
            step.keyframe_insert("value",frame=t)
    skirt=garment.modifiers.new("Edge","SOLIDIFY")
    skirt.thickness=.003


def walking(a,n,j,colour=(.616,.537,.441),hat="wide",sash=False,hem=.193):
    cloth,edging=soft_layers(a,colour,j,sash)
    pleats(a,n,cloth,edging,j,hem)
    if hat:
        felt(a,hat,.167 if j%2 else .078,-3+j%4,4-j%5,j%3+1)
        arm=a["arm"]
        head=arm.data.bones["Head"].head_local*arm.matrix_local.to_scale().x
        root=bind(a,"Head","Chignon",head+V((0,-.014,.077)))
        hair=layered("Tucked hair"+str(j),(.011,.007,.004),(.083,.039,.011) if j%2 else (.047,.021,.009),
                     9,.018,.613,0,.091)
        # A low twist at the nape, brushed back from each temple.
        def brushed(p,t,i):
            x,y,z=p
            exposed=max(0.,-sin(t))
            return (x,y,z+(.157-.023*i)*exposed**1.56)
        rings("Parting",[(.063,.077,-.073),(.084,.091,-.047),(.089,.099,-.011),
             (.092,.106,.028),(.091,.109,.059),(.075,.092,.096),(.03,.066,.109)],
             hair,root,46,brushed)
        prop(L.ball("Low twist",.034,(0,.089,-.049),hair,3,(1.533,1.065,.893)),root)
        highlight=L.mat("Hair ribbon",(.111,.062,.042) if j%2 else (.052,.033,.019),rough=.553)
        for d in (-1,1):
            for i in range(8):
                t=.054+.11*i
                line=[]
                for k in range(31):
                    u=k/30.
                    v=-.711+.034*i+2.224*u
                    dz=.056-.005*i-.103*u+.007*sin(pi*3*u+i*.131)
                    line.append((d*(.087+.003*sin(i*3))*cos(v),.099*sin(v),dz))
                prop(rope("Tucked curl",line,hair if i%3 else highlight,.0056 if i%3 else .0024),root)
