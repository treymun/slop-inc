"""Visitors' ward. Reusable cots with spring deflection and creases, worn
call rail, paper clip, the reading lamp and the visitor's side of the screen.
All dimensions in metres. Local Y of a bed runs from feet towards pillow.
"""
from modern8_practical import *
from modern8_hall import steel,rubber
import wardrobe8 as W


def cotton(name,light=False):
    return W.cloth("8 "+name,(.39,.426,.386) if light else (.251,.282,.259),
                   (.637,.661,.61) if light else (.46,.514,.491),thread=.0028)


def profile(name,mat,shape,xn,yn,parent,stitch=0.):
    vertices=[shape(i/xn,j/yn) for j in range(yn+1) for i in range(xn+1)]
    faces=[(m,m+1,m+xn+2,m+xn+1) for j in range(yn) for i in range(xn) for m in [j*(xn+1)+i]]
    ob=H.mesh_from("8 "+name,vertices,faces,mat,True)
    ob.parent=parent
    if stitch:
        mod=ob.modifiers.new("8 Folded edge","SOLIDIFY")
        mod.thickness=stitch
        mod.offset=-1.
    return ob


def piping(name,mat,shape,points,radius,parent):
    return wire("8 "+name,[shape(x,y) for x,y in points],radius,mat,parent,False)


def bed_frame(settings,cloth=None,seat=True,foot=True,offset=0.,collapse=False,deflection=None):
    # Mattress coordinate system with origin in the centre of the top sheet.
    bx,by=settings.get("bed",(.3,1.15))
    yaw=settings.get("bed_yaw",0)
    top=settings.get("bed_top",.62)
    hide("bed_mattress","blanket","pillow")
    root=empty("8 Folding hospital bed",(bx,by,top))
    root.rotation_euler.z=radians(yaw)
    cotton_a=cotton("Coutil")
    cotton_b=cotton("Pillow case",True)
    lining=W.cloth("8 Serge",(.141,.175,.158),thread=.004)
    stripe=W.cloth("8 Indigo",(.049,.099,.133),thread=.005)
    # Inner foam and double welts beneath the fitted sheet.
    box("8 Chassis cushion",(.912,1.926,.113),(0,0,-.099),lining,.037,parent=root)
    for z in (-.116,-.058):
        pts=[]
        for i in range(96):
            def rounded(v):return abs(v)**.11*(1 if v>0 else -1)
            pts.append((.461*rounded(cos(tau*i/96)),.976*rounded(sin(tau*i/96)),z))
        wire("8 Piping",pts,.0047,cotton_b,root,False,True)
    def centre(u,v):
        x,y=(u-.5)*.922,(v-.5)*1.952
        edge=max(abs(x/.461),abs(y/.976))
        dx=x+.35 if seat else x
        dy=y+offset
        pinch=exp(-((dx/.173)**2+(dy/.263)**2)) if seat else exp(-((dx/.39)**2+((dy-.22)/.74)**2))
        radius=sqrt(dx**2+.63*dy**2)
        t=atan2(dy,dx)
        z=.01-.021*edge**8-.008*edge**27-.023*pinch
        z+=.003*sin(15*x+23*y)*cos(17*y-11*x)+.0025*cos(57*x+11*y)
        z+=.005*(sin(t*13+radius*4.)+.4*sin(t*29+radius*12.))*exp(-((radius-.274)/.168)**2)
        return (x,y,z)
    cover=profile("Gathered sheet",cotton_a,centre,72,122,root,.051)
    if deflection:
        cover.shape_key_add(name="Floor")
        drop=cover.shape_key_add(name="Spring")
        for p in drop.data:
            p.co.z-=.03*exp(-((p.co.x+.37)/.18)**2-((p.co.y+offset)/.286)**2)
        key(drop,"value",deflection)
    # Pillow is drawn as an inflated, flattened double panel. Sleeper's
    # pressure hollows both faces at once. Hem runs outside the filling.
    pillow=empty("8 Feather tick",(.017 if seat else -.018,.746 if seat else .679,.013))
    pillow.parent=root
    pillow.rotation_euler.z=-.072 if seat else .055
    def bulge(u,v):
        x,y=2*u-1,2*v-1
        puff=max(0.,1.-abs(x)**3.6)*max(0.,1.-abs(y)**3.1)
        weight=exp(-((x-.05)**2*4+(y+.21)**2*2.))
        folds=.0071*cos(y*13+x*4)*x**4+.006*sin(x*18+.8*y)*y**4
        folds+=.004*sin(atan2(y,x)*23+2*x)*(1.-puff)
        z=.046+.071*puff**.618+folds-.051*weight*(.23 if seat else 1.)
        return (.324*x*(.981+.022*y*y),.192*y*(.941+.051*x*x),z)
    profile("Tick",cotton_b,bulge,56,40,pillow,.048)
    for s in [0,1]:
        piping("Tick end",cotton_b,bulge,[(s,j/40) for j in range(41)],.004,pillow)
        piping("Hem",cotton_b,bulge,[(j/56,s) for j in range(57)],.004,pillow)
    piping("Laundry mark",stripe,bulge,[(.04,j/40) for j in range(41)],.0016,pillow)
    if foot:
        blanket=W.cloth("8 Visitor blanket",cloth or (.053,.119,.133),thread=.0081)
        def ripple(u,v):
            # Pulled to one side as the patient gets up. Distinct curl on
            # the folded edge. A moving hand can now catch the bias tape.
            end=.985-v*.607+.03*sin(5*u)
            x=(u-.5)*1.042
            spill=max(0.,abs(x)-.401)
            drop=(spill/.124)**1.82
            x=(1 if x>0 else -1)*(abs(x)-.021*drop)
            fold=exp(-((v-.851)/.066)**2)
            z=.059-.176*drop+.047*fold
            z+=.018*cos(28*u+3.1*v)+.012*sin(11*u-16*v+.5*sin(u*15))
            z+=.007*sin(53*v+24*u+8*drop)+.003*cos(42*u-66*v)
            return (x,-end+v*.018*sin(9*u),z)
        roll=profile("Folded blanket",blanket,ripple,80,92,root,.023)
        roll.data.materials.append(cotton_a)
        for p in roll.data.polygons:
            if p.index//80 in (72,74,88):p.material_index=1
    return root


def chart(at,yaw=0,unit="C  12",mobile=False):
    """Paper chart and hinge. Its pivot is the hook at the top."""
    anchor=empty("8 Hanger",at)
    anchor.rotation_euler.z=radians(yaw)
    hard=M("8 Masonite",(.116,.068,.041))
    ivory=M("8 Fax stock",(.578,.556,.43))
    ink=M("8 Ink",(.025,.037,.068))
    rules=M("8 Blue lines",(.121,.189,.231))
    stamp=M("8 Stamp",(.257,.024,.011))
    box("8 Spine",(.219,.008,.295),(0,0,-.136),hard,.003,parent=anchor)
    box("8 Paper",(.207,.008,.274),(0,-.008,-.138),ivory,.002,parent=anchor)
    box("8 Retainer",(.084,.024,.026),(0,-.011,-.014),steel(),.008,parent=anchor)
    rod("8 Brass",(-.043,-.025,-.016),(.043,-.025,-.016),.004,steel(),parent=anchor)
    print_on("8 Heading","INPATIENT   /   "+unit,(0,-.0128,-.045),.013,ink,parent=anchor)
    print_on("8 Footer","NOTES    -    REF  4.19",(-.041,-.0128,-.26),.008,ink,parent=anchor)
    for i in range(14):
        box("8 Ruling",(.183,.0004,.00078),(0,-.0123,-.063-.014*i),rules,0,parent=anchor)
    for x in (-.092,-.064,.026,.092):
        box("8 Divider",(.00063,.0004,.182),(x,-.0124,-.154),rules,0,parent=anchor)
    rng=Random(873)
    for i in range(8):
        z=-.072-i*.014
        print_on("8 Shift","%02d:40"%(i+6),(-.078,-.013,z),.007,ink,parent=anchor)
        wire("8 Hand",[(-.057+j*.003,-.013,z+rng.uniform(-.002,.004)) for j in range(rng.randint(8,25))],.00066,ink,anchor,False)
    print_on("8 Stamp","HOLD",(.054,-.013,-.174),.013,stamp,(90,11,0),anchor)
    if mobile:
        key(anchor,"rotation_euler",[(f,(radians(t),.037,radians(yaw))) for f,t in mobile])
    return anchor


def bed_light(p,keyframes,colour=(1.,.586,.313),throw=(0,1,.814),pos=None):
    x,y,z=p
    bulb=M("8 Warm tube",(.584,.467,.302),emit=colour,emit_strength=2.43)
    box("8 Lens",(.281,.107,.027),(x,y-.023,z-.039),bulb,.011)
    reading=aim(lamp("8 Reading spot","AREA",pos or (x,y-.091,z-.102),colour,16.,.35),throw)
    intensity(reading,keyframes)
    glow(bulb,[(t,.126*v) for t,v in keyframes])
    return reading


def bounce(p,target,color,power,size=.48,shadow=False):
    ob=aim(lamp("8 Bounce","AREA",p,color,power[0][1] if isinstance(power,(list,tuple)) else power,size),target)
    ob.data.use_shadow=shadow
    if isinstance(power,(list,tuple)):
        intensity(ob,power)
    return ob



def privacy(at,width,n,palette,keys,seed=0,rail=True):
    anchor=empty("8 Visiting rail",at)
    if rail:
        rod("8 Curtain rod",(-1.41,0,0),(1.41,0,0),.016,steel(),parent=anchor)
    hanger=empty("8 Runner")
    hanger.parent=anchor
    drape=W.cloth("8 Privacy screen",palette,thread=.0033)
    tape=W.cloth("8 Seam tape",tuple(c*.58 for c in palette),thread=.0033)
    height=at[2]-.264
    folds=8
    def cut(u,v):
        wave=u*folds*tau+.34*cos(v*6.2+seed)
        x=(u-.5)*width*(1.+.051*v)+.007*v*sin(u*32)+.014*sin(4.*v+u*8.+seed)
        y=.037*sin(wave)+.011*sin(1.9*wave)+.054*v*v*sin(u*11.+v*3.1+seed)
        z=-height*v-.072+.014*v*v*cos(u*26)
        return (x,y,z)
    curtain=profile("Drape",drape,cut,96,26,hanger,.0031)
    curtain.data.materials.append(tape)
    for p in curtain.data.polygons:
        y,x=divmod(p.index,96)
        if y in (0,3,24) or x in (1,94):
            p.material_index=1
    for i in range(folds+1):
        x,y,z=cut(i/folds,0)
        ring("8 Ring",(x,.0,-.021),.039,.004,steel(),(1.,.0,.0),hanger,16)
        rod("8 Tab",(x,0,-.049),(x,y,-.081),.004,steel(),parent=hanger)
    key(hanger,"location",[(f,(x,0,0)) for f,x,t in keys])
    key(curtain,"rotation_euler",[(f,(t*.014,t*.025,-t*.043)) for f,x,t in keys])
    return anchor


def print_gown(a,colour,symbol="dots"):
    """Small printed laundry pattern in garment space. The coarse stitching
    follows the pulled edges of the bias tape. Units remain in metres."""
    from modern8_corridor import uniforms
    uniforms({"patient":a},[colour])
    blouse=next(o for o in bpy.context.scene.objects if o.parent==a["arm"] and o.name.startswith("Ward blouse"))
    if not symbol:return
    mat=blouse.data.materials[0]
    nodes=mat.node_tree.nodes
    add=nodes.new
    link=mat.node_tree.links.new
    bs=next(o for o in nodes if o.type=="BSDF_PRINCIPLED")
    tex=add("ShaderNodeTexCoord")
    scale=add("ShaderNodeVectorMath")
    scale.operation="MULTIPLY"
    scale.inputs[1].default_value=(14.,12.,20.) if symbol=="dots" else (11.,8.,13.)
    link(tex.outputs["Generated"],scale.inputs[0])
    xy=add("ShaderNodeSeparateXYZ")
    link(scale.outputs[0],xy.inputs[0])
    sep=[]
    for i in (0,2):
        wave=add("ShaderNodeMath");wave.operation="MULTIPLY"
        wave.inputs[1].default_value=tau
        link(xy.outputs[i],wave.inputs[0])
        sine=add("ShaderNodeMath");sine.operation="SINE"
        link(wave.outputs[0],sine.inputs[0])
        sep.append(sine)
    product=add("ShaderNodeMath");product.operation="MULTIPLY"
    link(sep[0].outputs[0],product.inputs[0])
    link(sep[1].outputs[0],product.inputs[1])
    mask=add("ShaderNodeMath");mask.operation="GREATER_THAN"
    link(product.outputs[0],mask.inputs[0])
    mask.inputs[1].default_value=.904 if symbol=="dots" else .635
    blend=add("ShaderNodeMixRGB")
    blend.blend_type="MULTIPLY"
    blend.inputs[2].default_value=(.28,.39,.45,1.)
    link(mask.outputs[0],blend.inputs[0])
    link(bs.inputs[0].links[0].from_socket,blend.inputs[1])
    link(blend.outputs[0],bs.inputs[0])


def skin_detail(a,name,centres,colour=(.183,.053,.034,1.),strength=.71,pulse=()):
    """Smooth displacement and mottling directly on the moving skin.
    Centres must be given in the rest pose so they follow every gesture.
    Shape keys are allowed, but only if the underlying part lacks its own.
    """
    import numpy as np
    for part in bpy.context.scene.objects:
        if part.parent!=a["arm"] or not part.name.startswith(name) or part.type!="MESH":continue
        co=np.array([v.co for v in part.data.vertices])*a["scale"]
        normal=np.array([v.normal for v in part.data.vertices])
        falloff=np.zeros(len(co))
        displacement=np.zeros(len(co))
        for x,y,z,r,h in centres:
            j=np.linalg.norm(co-np.array([x,y,z]),axis=1).argmin()
            if np.linalg.norm(co[j]-np.array([x,y,z]))>r*1.8: continue
            d=np.linalg.norm(co-co[j],axis=1)/r
            displacement+=h*np.exp(-d*d*1.27)
            falloff=np.maximum(falloff,np.exp(-d*d*.8))
        if falloff.max()<.02:continue
        dots=part.data.attributes.new("Pigment",'FLOAT','POINT')
        marks=np.clip(falloff*strength*np.random.default_rng(516).uniform(.53,1.27,size=len(co)),0.,1.)
        dots.data.foreach_set("value",marks.astype("float32"))
        movement=normal*displacement[:,None]/a["scale"]
        if part.data.shape_keys:
            for keyframe in part.data.shape_keys.key_blocks:
                for j in np.flatnonzero(displacement>.00001):
                    keyframe.data[j].co+=V(movement[j])
        else:
            for j in np.flatnonzero(displacement>.00001):
                part.data.vertices[j].co+=V(movement[j])
            if pulse:
                part.shape_key_add(name="Rest")
                t=part.shape_key_add(name="Throb")
                for j in np.flatnonzero(displacement>.00001):
                    t.data[j].co+=V(movement[j]*.26)
                key(t,"value",pulse)
        mat=part.data.materials[0].copy()
        part.data.materials[0]=mat
        nt=mat.node_tree
        bs=next(o for o in nt.nodes if o.type=="BSDF_PRINCIPLED")
        source=bs.inputs["Base Color"]
        mix=nt.nodes.new("ShaderNodeMixRGB")
        if source.links:
            nt.links.new(source.links[0].from_socket,mix.inputs[1])
        else:
            mix.inputs[1].default_value=source.default_value
        mix.inputs[2].default_value=colour
        attr=nt.nodes.new("ShaderNodeAttribute")
        attr.attribute_name="Pigment"
        nt.links.new(attr.outputs["Fac"],mix.inputs[0])
        nt.links.new(mix.outputs[0],source)
        part.data.update()



def collar_fit(a,bias=0.):
    """Take in the lowest row of the nape, where the source shoulder
    mesh used to project either side of the throat as it turned forward."""
    skin=portrait(a)
    if not skin:return
    keys=skin.data.shape_keys
    for block in (keys.key_blocks if keys else [None]):
        for p in block.data if block else skin.data.vertices:
            x,y,z=p.co*a["scale"]
            z+=bias
            if z>=1.529:continue
            t=min(1.,max(0.,(1.528-z)/.044))
            r=sqrt(x*x+(y-.005)**2)
            limit=.062+.016*min(1.,max(0.,(z-1.469)/.072))
            if r<limit or (y<-.066 and z>1.493):continue
            scale=1.-(1.-limit/r)*t
            p.co.x*=scale
            p.co.y=(.005+(y-.005)*scale)/a["scale"]
    skin.data.update()

