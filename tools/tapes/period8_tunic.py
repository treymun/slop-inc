"""Postwar field kit. The shell, soft cap, silk, cuffs and watch share the actor's bones."""
from period8_tools import *
import random


def _shell(root,who,tilt):
    steel=layered("Repainted shell",(.042,.047,.033),(.19,.157,.086),12,.007,.72,.22)
    edge=layered("Nickel bound",(.026,.026,.019),(.24,.195,.121),16,.016,.48,.64)
    liner=L.mat("Shell lining",(.021,.016,.011),rough=.92)
    strap=L.mat("Chin leather",(.073,.037,.016),rough=.56)
    hat=prop(pivot("Helmet balance",(0,0,0)),root)
    hat.rotation_euler=(radians(tilt),radians(who%5-2),radians(who%7-3))
    profile=[(.001,.002,.160),(.032,.037,.157),(.059,.068,.146),(.08,.093,.128),
             (.096,.114,.106),(.102,.121,.087),(.109,.128,.070),(.115,.131,.064),
             (.13,.145,.058),(.147,.157,.053),(.149,.159,.051)]
    def form(p,r,i):
        x,y,z=p
        return x,y,z+.0045*sin(2*r+.6)*max(0,i-5)/5.+.00094*sin(9*r)*min(i/6,1)
    ob=rings("Pressed M16",profile[::-1],steel,hat,72,lambda p,r,i:form(p,r,10-i))
    ob.data.materials.append(liner)
    m=ob.modifiers.new("Folded steel","SOLIDIFY")
    m.thickness=.003
    m.material_offset=1
    prop(rope("Rolled shell rim",[form((.149*cos(i*tau/72),.159*sin(i*tau/72),.051),i*tau/72,10)
             for i in range(73)],edge,.00224),hat)
    prop(L.cyl("Crown stud",.006,.004,(0,0,.161),edge,24),hat)
    rings("Sweatband",[(.094,.111,.04),(.096,.115,.044),(.101,.119,.069)],liner,hat)
    for side in (-1,1):
        prop(L.ball("Liner rivet",.006,(side*.112,-.012,.068),edge,2,(1,1,.5)),hat)
        # Buckle resting against the temple. Some men stow the strap over the brim.
        if who%3==2:
            continue
        line=[(.105,.012,.056),(.095,-.026,.024),(.084,-.042,-.012),(.071,-.05,-.034),
              (.062,-.061,-.05),(.046,-.072,-.062),(.031,-.076,-.071),(-.003,-.076,-.073)]
        tape=skin("Buckle strap",[[(x*side,y+dy,z) for dy in (-.008,.008)] for x,y,z in line],strap,root)
        tape.modifiers.new("Leather","SOLIDIFY").thickness=.0027
        box("Chin buckle",(.005,.02,.015),(.085*side,-.042,-.012),edge,root,(22,0,0))
    if who%3==2:
        line=[[(.114*cos(t),-.134*sin(t),.077+.004*sin(t)+z) for z in (0,.014)]
              for t in (k*pi/44 for k in range(45))]
        skin("Raised strap",line,strap,hat)
    return hat


def _cap(root,who,wool):
    dark=L.mat("Peak blacking",(.025,.019,.014),rough=.79,spec=.13)
    gilt=L.mat("Worn cap brass",(.26,.155,.061),rough=.51,metal=.57)
    flap=prop(pivot("Officer's cap",(0,0,0)),root)
    flap.rotation_euler.y=radians(who%8-4)
    flap.rotation_euler.x=radians(-5)
    flap.location.z=.019
    rings("Worsted band",[(.092,.109,.044),(.095,.112,.049),(.097,.114,.088),(.105,.121,.095)],wool,flap)
    rings("Slouched crown",[(.102,.118,.086),(.115,.137,.108),(.124,.139,.132),(.119,.135,.144),
          (.097,.112,.151),(.06,.069,.156),(.001,.001,.157)],wool,flap,
          draw=lambda p,r,i:(p[0]+.005*i/6,p[1]-.003*i,p[2]+.004*cos(r*4+.5)*sin(pi*i/6)))
    brim=skin("Gloss peak",[[(.084*cos(t),-.018-.07*sin(t),.061),
            (.097*cos(t),-.053-.103*sin(t),.041),
            (.093*cos(t),-.063-.112*sin(t),.034)] for t in (i*pi/44 for i in range(45))],dark,flap)
    brim.modifiers.new("Leather core","SOLIDIFY").thickness=.004
    prop(rope("Bound edge",[(.096*cos(t),-.114*sin(t),.063) for t in (i*pi/44 for i in range(45))],dark,.0054),flap)
    for x in (-.092,.092):
        prop(L.ball("Button",.007,(x,-.036,.064),gilt,2),flap)
    prop(L.cyl("Badge",.014,.004,(0,-.12,.094),gilt,24,(90,0,0)),flap)
    for d in [-1,1]:
        prop(rod("Badge leaf",(0,-.123,.081),(d*.019,-.13,.104),.0027,gilt),flap)
    return flap


def _neck(a,scarf,wool,brass,ease=0.):
    b=bind(a,a["spec"].get("collar_bone","neck"),"Worsted collar",(-.004,-.002,1.377))
    if ease:
        short=prop(pivot("Turned down",(0,-.011*ease,-.012*ease)),b)
        short.scale=(1.-.106*ease,1.-.147*ease,1.-.416*ease)
        b=short
    rings("Upright collar",[(.119,.12,-.108),(.147,.134,-.075),(.139,.133,-.045),(.134,.123,-.01),(.116,.119,.027),
        (.097,.1,.064),(.089,.091,.073),(.078,.078,.073),(.069,.067,.019)],wool,b,
        draw=lambda p,r,i:(p[0],p[1]-.006*min(3,i),p[2]+.014*sin(r)))
    if scarf:
        wool2=layered("Faded knitted muffler",(.142,.085,.062),(.32,.27,.174),6,.009,.89,0,.18)
        def knit(p,r,i):
            d=.004*cos(3*r-.4*i)+.002*sin(8*r)
            return p[0]+d*cos(r),p[1]+d*sin(r)-.015,p[2]+.022*sin(r)+.007*cos(2*r+.44*i)
        rings("Field muffler",[(.133,.126,-.03),(.138,.131,-.021),(.141,.128,.008),
            (.123,.124,.016),(.131,.127,.021),(.128,.119,.033),(.115,.12,.045),
            (.12,.121,.054),(.11,.108,.066),(.099,.103,.071),(.086,.092,.074),
            (.071,.069,.08),(.058,.051,.081),(.05,.042,.025)],wool2,b,64,knit)
    else:
        for s in [-1,1]:
            ob=skin("Fold", [[(s*x,y,z) for x,y,z in pair] for pair in [
                ((.055,-.141,-.052),(.06,-.139,-.052)),((.032,-.143,-.026),(.096,-.102,-.018)),
                ((.009,-.139,.021),(.103,-.085,.03)),((.016,-.111,.049),(.087,-.065,.061))]],wool,b)
            ob.modifiers.new("Turned edge","SOLIDIFY").thickness=.005
            prop(L.cyl("Tab stud",.006,.004,(s*.056,-.139,-.019),brass,16,(80,0,0)),b)


def _cuff(a,side,wool,brass,watch):
    rig=a["arm"]
    s=rig.matrix_local.to_scale().x
    p=rig.data.bones[side+"Hand"].head_local*s
    tangent=(p-rig.data.bones[side+"ForeArm"].head_local*s).normalized()
    b=bind(a,side+"ForeArm",side+" cuff ground",p)
    local=prop(pivot("Puttee",(0,0,0)),b)
    local.rotation_euler=tangent.to_track_quat("Z","Y").to_euler()
    local.scale=(.88,.88,1.)
    rings("Surgeon cuff",[(.055,.054,-.101),(.058,.059,-.086),(.058,.057,-.059),(.055,.054,-.043),
           (.051,.049,-.01),(.05,.049,.003),(.038,.037,.004),(.034,.035,-.008)],wool,local,
           draw=lambda p,r,i:(p[0],p[1],p[2]+.003*cos(3*r+i)))
    for d in (-.029,-.057):
        prop(L.cyl("Horn button",.007,.006,(0,.055,d),brass,20,(90,0,0)),local)
    if watch:
        leather=L.mat("Watch strap",(.055,.031,.016),rough=.56)
        rings("Leather band",[(.055,.055,-.041),(.057,.056,-.04),(.055,.055,-.02),
                (.051,.052,-.019)],leather,local)
        prop(L.cyl("Watch bezel",.021,.012,(-.055,0,-.03),brass,36,(0,90,0)),local)
        prop(L.cyl("Watch dial",.018,.002,(-.061,0,-.03),L.mat("Enamel",(.43,.44,.36)),36,(0,90,0)),local)
        for y,z in ((.013,.006),(-.005,-.008)):
            prop(rod("Watch hand",(-.063,0,-.03),(-.063,y,z-.03),.0011,leather),local)


def _pocket(a,wool,web,brass,who):
    root=bind(a,"Spine","Breast")
    for side in (-1,1):
        section=prop(pivot("Pocket pleat",(side*.079,-.121,1.239),side*18),root)
        box("Patch pocket",(.102,.022,.123),(0,0,-.006),wool,section,edge=.009)
        box("Pleat",(.026,.006,.099),(0,-.014,-.013),wool,section)
        box("Flap",(.105,.009,.04),(0,-.017,.036),wool,section,(9,0,0))
        prop(L.cyl("Stamped brass",.007,.006,(0,-.024,.03),brass,24,(90,0,0)),section)
        # Additional kit sits on the existing harness. Upper buckle and doubled tongue.
        box("Web tongue",(.04,.008,.11),(.044*side,-.026,.069),web,section,(9,side*7,0))
        box("Slide",(.047,.008,.018),(.044*side,-.034,.04),brass,section)
        box("Loop",(.039,.01,.009),(.044*side,-.036,.04),web,section)
        loose=prop(pivot("Strap tip",(side*.044,-.04,.037)),section)
        box("Canvas",(.036,.006,.075),(0,0,-.0375),web,loose)
        box("Ferrule",(.037,.006,.008),(0,0,-.075),brass,loose)
        bones=a['bp'][("Left" if side==1 else "Right")+"Arm"]
        for f in range(1,len(bones)+1,3):
            k=f-1
            t=bones[k]-bones[max(k-4,0)]
            key(loose,f,angles=(min(-5,max(-40,-9+117*t.y+2*sin(f*.23+side))),side*2+106*t.x,0))
    for z,y in [(1.169,-.144),(1.234,-.147),(1.30,-.142)]:
        prop(L.cyl("Fly button",.009,.008,(0,y,z),brass,24,(90,0,0)),root)


def dress(a,hat="steel",scarf=False,watch=False,tilt=-4,webbing=False,tailored=True,brace=False,collar=0.):
    if a['spec'].get("acting",{}).get("skip"):
        return
    before=set(bpy.context.scene.objects) if a["spec"].get("show") else None
    who=a['spec']['acting']['identity']
    # Restore the shared seam vertices of the low-resolution donor. The
    # old collar and jaw stop inside the stand of the new field shirt.
    import bmesh
    for m in a["meshes"]:
        if len(m.data.vertices)<1000:
            continue
        bm=bmesh.new()
        bm.from_mesh(m.data)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00004)
        matrix=Matrix.Scale(a["arm"].matrix_local.to_scale().x,4) @ a["arm"].matrix_world.inverted() @ m.matrix_world
        old=[]
        vg=bm.verts.layers.deform.active
        # Segment the separated arms under a plane through the two
        # armpits. At the elbow the sleeve and belt overlap in X.
        pos={v:matrix@v.co for v in bm.verts}
        pending=[v for v,q in pos.items() if q.z<1.194 and abs(q.x)>.285]
        sleeve=set(pending)
        while pending:
            v=pending.pop()
            for e in v.link_edges:
                u=e.other_vert(v)
                if u not in sleeve and pos[u].z<1.194:
                    pending.append(u)
                    sleeve.add(u)
        for v in bm.verts:
            x,y,z=pos[v]
            if collar and x*x+(y+.017)**2<.022 and z>1.35:
                # Tuck the donor neckline underneath the shorter stand.
                # A dropped jaw can then clear it even at full extension.
                radius=max(.044,((x+.004)**2+(y+.02)**2)**.5)
                eased=max(0.,min(1.,(z-1.35)*21))
                sq=1.-max(.0,1.-.056/radius)*eased
                v.co=matrix.inverted()@V((-.004+(x+.004)*sq,-.02+(y+.02)*sq,
                                      z-.021*eased))
            if x*x+(y+.017)**2 <.022 and z>1.42:
                old.append(v)
            if tailored and vg and v in sleeve and z>.944:
                w=v[vg]
                side="Left" if x>0 else "Right"
                ids=[m.vertex_groups.find(side+part) for part in ["Arm","ForeArm","Hand"]]
                weight=sum(w.get(i,0.) for i in ids)
                if weight>.02:
                    parts=[(i,w.get(i,0.)/weight) for i in ids]
                    w.clear()
                    for i,s in parts:
                        if s>0:
                            w[i]=s
            elif brace and vg and v not in sleeve and .907<z<1.22:
                # A heavily torqued gait can put the shoulder and pelvis a
                # full quarter turn apart. Let the solid belt pivot as a unit.
                w=v[vg]
                w.clear()
                t=max(0.,min(2.,(z-1.068)*13.078))
                for k,b in enumerate(("Hips","Spine02","Spine01")):
                    weight=1.-abs(t-k)
                    if weight>0.:
                        w[m.vertex_groups.find(b)]=weight
            elif tailored and vg and .931<z<1.273 and v not in sleeve and (
                z<1.194 or (z<1.24 and abs(x)<.151) or (y<-.06 and abs(x)<.167)):
                w=v[vg]
                w.clear()
                t=min(2.89,max(0,(z-.962)*7.6))
                for k,b in enumerate(("Hips","Spine02","Spine01","Spine")):
                    weight=1.-abs(t-k)
                    if weight>0.:
                        w[m.vertex_groups.find(b)]=weight
            elif not tailored and vg and y<-.061 and .935<z<1.152 and abs(x)<.191:
                # The thick webbing pouches sit on the belt. The original
                # uniform allowed an elbow to stretch the leather into a spike.
                w=v[vg]
                w.clear()
                t=min(.55,max(0,(z-.94)*3.4))
                w[m.vertex_groups.find("Hips")]=1-t
                w[m.vertex_groups.find("Spine02")]=t
        if brace and vg:
            # Feather from torso to sleeve along the measured seam, not
            # across open space where the arm folds against the chest.
            armholes=[v for v in bm.verts if 1.104<pos[v].z<1.346 and abs(pos[v].x)>.072]
            weights={v:dict(v[vg].items()) for v in bm.verts}
            adj={v:[(e.other_vert(v),1/(.009+(pos[v]-pos[e.other_vert(v)]).length))
                    for e in v.link_edges] for v in armholes if v.link_edges}
            for _ in range(8):
                new={}
                for v,group in adj.items():
                    den=sum(w for _,w in group)
                    out={}
                    for u,c in group+[(v,den*.433)]:
                        for i,t in weights[u].items():
                            out[i]=out.get(i,0)+c*t/(den*1.433)
                    new[v]=out
                weights.update(new)
            for v in armholes:
                w=v[vg]
                w.clear()
                for idx,amount in weights[v].items():
                    if amount>.00001:
                        w[idx]=amount
        bmesh.ops.delete(bm,geom=old,context="VERTS")
        bm.to_mesh(m.data)
        bm.free()
        m.data.update()
        # Damp wool in patches. Keep the woven pack and buckle texture.
        for slot in m.material_slots:
            if not slot.material or not slot.material.node_tree:
                continue
            mat=slot.material=slot.material.copy()
            nodes=mat.node_tree.nodes
            link=mat.node_tree.links.new
            bs=nodes.get("Principled BSDF")
            if not bs or not bs.inputs["Base Color"].links:
                continue
            raw=bs.inputs["Base Color"].links[0].from_socket
            wear=nodes.new("ShaderNodeTexNoise")
            wear.inputs["Scale"].default_value=9.2
            wear.inputs["Detail"].default_value=5
            wear.inputs["Roughness"].default_value=.79
            levels=nodes.new("ShaderNodeMapRange")
            levels.inputs["From Min"].default_value=.33
            levels.inputs["From Max"].default_value=.64
            levels.inputs["To Min"].default_value=.14
            levels.inputs["To Max"].default_value=.77
            link(wear.outputs[0],levels.inputs[0])
            tint=nodes.new("ShaderNodeMixRGB")
            tint.blend_type="MULTIPLY"
            link(levels.outputs[0],tint.inputs[0])
            link(raw,tint.inputs[1])
            tint.inputs[2].default_value=(.26,.315,.285,1)
            link(tint.outputs[0],bs.inputs["Base Color"])
            bump=nodes.new("ShaderNodeBump")
            bump.inputs["Distance"].default_value=.0034
            bump.inputs["Strength"].default_value=.63
            link(wear.outputs[0],bump.inputs["Height"])
            link(bump.outputs[0],bs.inputs["Normal"])
    wool=layered("Faded serge",(.049,.047,.029),(.22,.20,.121),6,.007,.86,0,.09)
    web=layered("Washed canvas",(.089,.07,.039),(.31,.252,.168),7,.01,.8)
    brass=layered("Blackened brass",(.031,.018,.012),(.297,.17,.07),9,.025,.4,.68)
    if hat:
        anchor=bind(a,'Head','Field headgear',(-.004,-.034,1.534))
        if hat=='steel':
            _shell(anchor,who,tilt)
        elif hat=='cap':
            _cap(anchor,who,wool)
    _neck(a,scarf,wool,brass,collar)
    if webbing:
        _pocket(a,wool,web,brass,who)
    for side in ("Left","Right"):
        _cuff(a,side,wool,brass,watch and side=="Left")
    if before is not None:
        for ob in set(bpy.context.scene.objects)-before:
            for f,v in a["spec"]["show"]:
                ob.hide_render=not v
                ob.keyframe_insert("hide_render",frame=f)

