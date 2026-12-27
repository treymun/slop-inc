"""Actor department • faces, eye lines and gestures on the existing costume rigs."""
import math
import zlib
import random
import os
import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector
import cast_geo8 as G

# Tension at rest is different from tension in action. Brow, lower lid,
# jaw, lip corner and glottal breath are separate facial units.
PALETTE = {
    "calm": {"mouth-open":.06,"eye-*-slit":.1},
    "weak": {"mouth-open":.18,"eye-*-slit":.52,"eyebrows-*-inner-up":.36},
    "dread": {"mouth-open":.22,"eye-*-opened-up":.33,"mouth-depression":.42,"eyebrows-*-inner-up":.57},
    "gasp": {"mouth-open":.77,"eye-*-opened-up":.46,"eyebrows-*-up":.55,"mouth-retraction":.16},
    "pain": {"mouth-open":.37,"eyebrows-*-down":.8,"eye-*-slit":.83,"mouth-retraction":.62,"nose-*-elevation":.21},
    "fear": {"mouth-open":.51,"eyebrows-*-inner-up":.82,"eye-*-opened-up":.46,"mouth-retraction":.44},
    "anger": {"eyebrows-*-down":.79,"eye-*-slit":.34,"mouth-open":.21,"mouth-compression":.17},
    "numb": {"mouth-open":.12,"eye-*-opened-up":.3,"eyebrows-*-inner-up":.16},
    "speak": {"mouth-open":.64,"eyebrows-*-inner-up":.32,"mouth-parling":.31},
    "dead": {"mouth-open":.13,"eye-*-closure":1.0},
    "still": {"mouth-open":.065},
}
MATERIALS = {}


def unit(name):
    if "*" not in name:
        return G.target(G.FACIAL+name)
    return G.target(G.FACIAL+name.replace("*","left")) + .94*G.target(G.FACIAL+name.replace("*","right"))


def surface(path, purpose, wash=(1,1,1), alpha=False):
    key = path, purpose, tuple(wash)
    if key in MATERIALS:
        return MATERIALS[key]
    mat = bpy.data.materials.new("Performer • "+purpose)
    mat.use_nodes = True
    node = mat.node_tree.nodes
    link = mat.node_tree.links.new
    bs = node.get("Principled BSDF")
    tex = node.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path,check_existing=True)
    tex.interpolation = "Linear"
    color = tex.outputs["Color"]
    if wash != (1,1,1):
        mix = node.new("ShaderNodeMixRGB")
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = 1
        mix.inputs[2].default_value = (*wash,1)
        link(color,mix.inputs[1])
        color = mix.outputs[0]
    link(color,bs.inputs["Base Color"])
    if alpha:
        mat.surface_render_method = "DITHERED"
        a = node.new("ShaderNodeMath")
        a.operation = "MULTIPLY"
        a.inputs[1].default_value = 1.33 if purpose=="hair" else 1.0
        a.use_clamp = True
        link(tex.outputs["Alpha"],a.inputs[0])
        link(a.outputs[0],bs.inputs["Alpha"])
    glossy = purpose == "iris"
    bs.inputs["Roughness"].default_value = .18 if glossy else (.59 if purpose == "skin" else (.70 if purpose=="hair" else .51))
    bs.inputs["Specular IOR Level"].default_value = .55 if glossy else (.30 if purpose=="skin" else .15)
    if purpose=="iris":
        mat.use_backface_culling=True
        link(color,bs.inputs["Emission Color"])
        bs.inputs["Emission Strength"].default_value=.022
    if purpose in ("hair","skin"):
        bump = node.new("ShaderNodeBump")
        bump.inputs["Distance"].default_value = .0011 if purpose == "skin" else .003
        bump.inputs["Strength"].default_value = .25 if purpose == "skin" else .63
        link(tex.outputs["Color"],bump.inputs["Height"])
        link(bump.outputs[0],bs.inputs["Normal"])
    MATERIALS[key] = mat
    return mat


def form(a, bone, name, v, faces, uv, material):
    """Input metres, in the performer's costume rest axes. Export weights to
    the original rest rig so the pose, moving stage and existing IK are shared."""
    arm = a["arm"]
    me = bpy.data.meshes.new(name)
    me.from_pydata((v / a["scale"]).tolist(), [], faces)
    me.update()
    me.polygons.foreach_set("use_smooth",np.ones(len(me.polygons),dtype=bool))
    me.materials.append(material)
    tex = me.uv_layers.new(name="UVMap")
    tex.data.foreach_set("uv",np.asarray(uv,dtype=np.float32).ravel())
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = arm
    group = ob.vertex_groups.new(name=bone)
    group.add(list(range(len(v))),1.,"REPLACE")
    ob.modifiers.new("Performance","ARMATURE").object = arm
    if a["spec"].get("show"):
        for f,value in [(0,1)] + [tuple(p) for p in a["spec"]["show"]]:
            ob.hide_render = not value
            ob.keyframe_insert("hide_render",frame=f)
    return ob


def keys(obj,base,delta,scale,name,beats):
    if not beats or np.abs(delta).max()<.00001:
        return
    if obj.data.shape_keys is None:
        obj.shape_key_add(name="Neutral")
    k = obj.shape_key_add(name=name, from_mix=False)
    k.data.foreach_set("co",np.asarray((base+delta)/scale,dtype=np.float32).ravel())
    k.slider_min = -1.0
    for f,x in sorted(beats,key=lambda item:item[0]):
        k.value = max(-1.,min(1.,x))
        k.keyframe_insert("value",frame=f)


def rest(a,name):
    return np.array(a["arm"].data.bones[name].head_local)*a["scale"]


def trim(a, hands, face):
    barm = a["arm"]
    h = rest(a,"Head")
    mounts = []
    for side in ("Left","Right"):
        if side[0] in hands:
            p = rest(a, side+"Hand")
            direction = p-rest(a,side+"ForeArm")
            mounts.append((p,direction/np.linalg.norm(direction)))
    for m in a["meshes"]:
        if not m.vertex_groups.get("Head") or len(m.data.vertices)<300:
            continue
        mesh = bmesh.new()
        mesh.from_mesh(m.data)
        matrix = barm.matrix_world.inverted() @ m.matrix_world
        coords = np.array([matrix@p.co for p in mesh.verts])*a["scale"]
        radius = np.linalg.norm(coords[:,:2] - h[:2],axis=1)
        upper = h[2] - {"home":.018, "office":.003, "gown":.048, "soldier":.003}.get(a["spec"]["char"],.004)
        mask = (coords[:,2] > upper) & (radius<.20) & face
        if face and a["spec"]["char"]=="home":
            mask |= (coords[:,2] > h[2]-.05) & (radius<.16) & (coords[:,1]>h[1]+.055)
        for center, vec in mounts:
            away = coords-center
            ax = away@vec
            mask |= (ax>-.001) & (np.linalg.norm(away,axis=1)<.238) & (np.linalg.norm(away-ax[:,None]*vec,axis=1)<.114)
        doomed = [p for p,remove in zip(mesh.verts, mask) if remove]
        bmesh.ops.delete(mesh,geom=doomed,context="VERTS")
        mesh.to_mesh(m.data)
        mesh.free()
        m.data.update()


def expression(act,rng,n,silent):
    mood = act.get("expression","calm")
    delta = sum(w*unit(name) for name,w in PALETTE.get(mood,PALETTE["calm"]).items())
    beats = act.get("beats")
    if beats is None:
        beats = [[1,.42],[n*.23,.63],[n*.33,.49],[n*.6,.84],[n*.76,.96],[n,.56]]
        if mood=="speak":
            beats = [[f,rng.uniform(.13,.97)] for f in range(1,n+4,4)]
        if silent:
            beats = [[1,1]]
    blinks = act.get("blink",[] if silent else list(range(rng.randint(12,80),n,rng.randint(68,130))))
    blink = []
    for f in blinks:
        blink.extend([(f-3,0),(f,1),(f+1,.98),(f+4,.12),(f+7,0)])
    return [("Action",delta,beats), ("Blink",unit("eye-*-closure"),act.get("lids",[])+blink),
            ("Breath",unit("mouth-open")*.085, [] if silent else [(f,.46-.45*math.cos(f*.071)) for f in range(1,n+8,8)])]


def face(a,n,actor,rng,skin,style):
    act = a["spec"]["acting"]
    ch = a["spec"]["char"]
    h = rest(a,"Head")
    raw, _, cut, iris = G.shape(actor,ch in ("gown","home"))
    size = {"office":1.00,"gown":1.04,"home":1.03,"soldier":1.02}.get(ch,1)
    neck = {"office":(0,-.055,.078),"gown":(0,-.018,.081),"home":(0,-.011,.074),"soldier":(0,-.051,.074)}
    joint = G.point(raw,"head")
    mount = h+np.array(neck.get(ch,neck["office"]))
    def to_rest(points):
        return G.xyz(points-joint)*size + mount
    neutral = to_rest(raw)
    delta = neutral-mount
    mask = (delta[:,2]>-.166) & (np.linalg.norm(delta[:,:2],axis=1)<.215)
    mask &= (delta[:,2]>-.10) | ((abs(delta[:,0])<.115) & (abs(delta[:,1])<.135))
    if act.get("tight_collar",ch in ("office","soldier")):
        mask &= (delta[:,2]>-.105) | ((abs(delta[:,0])<.075) & (abs(delta[:,1])<.080))
    body = np.zeros(len(raw),dtype=bool)
    body[G.GROUP["body"]] = True
    ids, faces, uv = G.subset(mask & body)
    still = act["expression"] in ("dead","still")
    expressions = expression(act,rng,n,still)
    face = form(a,"Head","Portrait",neutral[ids],faces,uv,skin)
    if act.get("outfit")=="ward":
        sleepless(face,delta[ids],skin)
    elif a["spec"].get("skin",{}).get("pattern"):
        mark_skin(face,skin,a["spec"]["skin"])
    # Blend the nape into the costume's shoulder joint through the neck.
    # The upper jaw stays on Head even when it drops under the chin.
    jaw_line = np.clip((-delta[ids,1]-.047)/.048,0,1)
    scalp = np.clip((delta[ids,2]+.138)/.096 + jaw_line*.72,0,1)
    distribute(face, ("Spine","neck","Head"), scalp)
    for label,dv,curve in expressions:
        keys(face,neutral[ids],G.xyz(dv[ids])*size,a["scale"],label,curve)
    def accessory(name, path, material):
        fit,fs,uv = G.piece(path)
        v = to_rest(fit(raw))
        ob = form(a,"Head",name,v,fs,uv,material)
        if name not in ("Hair","Eyes"):
            for label,dv,curve in expressions:
                keys(ob,v,to_rest(fit(raw+dv))-v,a["scale"],label,curve)
        return v,ob
    eye, irises = accessory("Eyes","eyes/high-poly/high-poly",surface(G.texture("eyes/materials/"+iris+"_eye.png"),"iris",(.58,.54,.53),True))
    gaze = act.get("gaze",[] if still else [[1,-.24,.04],[round(n*.31),-.23,.03],[round(n*.31)+3,.22,-.21],[round(n*.55),.24,-.26],[round(n*.55)+2,0,0],[n,-.04,-.04]])
    if act.get("outfit")=="ward":
        # She has been listening to the hall. Only as the second step
        # lands does she turn and recognise the person at the camera.
        gaze=[p for p in gaze if p[0]<288]
        gaze.extend([[292,-.52,-.09],[296,-.43,-.36],[301,-.42,-.38],[306,-.50,-.22],[314,-.43,-.19],[322,-.54,-.41],[330,-.65,-.45]])
    for axis,index,angle in (("Z",1,.39),("X",2,-.31)):
        rot = np.array(Matrix.Rotation(angle,3,axis))
        shape = eye.copy()
        for side in ("L","R"):
            center = to_rest(G.point(raw,"eye."+side))
            m = (eye[:,0]>mount[0]) if side=="L" else (eye[:,0]<mount[0])
            shape[m] = (eye[m]-center)@rot.T+center
        keys(irises,eye,shape-eye,a["scale"],"Look "+axis,[(row[0],row[index]) for row in gaze])
    # Lashes and brows are fitted against the animated surface, not glued to the forehead.
    tone = (.23,.18,.14) if actor%5!=1 else (.38,.29,.24)
    brow = "eyebrow%03d"%(1+(actor%4))
    accessory("Brow","eyebrows/"+brow+"/"+brow,surface(G.texture("eyebrows/"+brow),"brow",tone,True))
    accessory("Lashes","eyelashes/eyelashes01/eyelashes01",surface(G.texture("eyelashes/eyelashes01"),"lash",(.21,.15,.15),True))
    if not still:
        accessory("Teeth","teeth/teeth_base/teeth_base",surface(G.texture("teeth/teeth_base"),"enamel",(.74,.71,.69)))
    if act.get("hair",True):
        if ch in ("office","soldier"):
            cut = {0:"short01", 1:"short04", 2:"receding", 3:"short01", 4:"short04", 5:"receding", 6:"short01", 7:"short04", 8:"short01", 9:"short02", 10:"short04", 11:"receding", 12:"short04", 13:"short01", 14:"short02", 15:"short04", 16:"receding", 17:"short01"}[actor%18]
        elif cut=="long01":
            cut="ponytail01"
        cut = act.get("cut",cut)
        if os.getenv("PLATE_CUT"):cut=os.environ["PLATE_CUT"]
        if act.get("hat"):
            cut = "short04"
        receding = cut=="receding"
        if receding:
            cut="short04"
        tint = [(.22,.19,.18),(.33,.27,.24),(.45,.42,.4),(.32,.24,.18),(.55,.39,.28)][actor%5]
        v, hair = accessory("Hair","hair/"+cut+"/"+cut,surface(G.texture("hair/"+cut),"hair",tint,True))
        hair_physics(a, n, v, hair, mount, receding, rng)
        if act.get("outfit")=="ward":
            import wardrobe8
            wardrobe8.wisps(a,n,v,hair,mount)


def perform(tid,spec,scene,actors,n,film):
    MATERIALS.clear()
    for j,(name,a) in enumerate(actors.items()):
        cfg = a["spec"]
        act = cfg.setdefault("acting",{})
        if act.get("skip"):
            continue
        ch = cfg["char"]
        rng = random.Random(zlib.crc32((str(film)+tid+name).encode()))
        if os.getenv("PLATE_ID") and j == 0:
            act.update(identity=int(os.environ["PLATE_ID"]), expression="fear")
        actor = act.setdefault("identity",rng.randrange(len(G.CAST)))
        act.setdefault("expression", "weak" if tid.startswith("sy_") else "calm")
        act.setdefault("hat", ch=="soldier" and bool(cfg.get("brodie",film)))
        _, path, cut, eye = G.shape(actor,ch in ("gown","home"))
        tint = cfg.get("skin",{}).get("tint","")
        grade = {"pale":(.91,.99,1.),"grey":(.65,.82,.91),"flush":(1.,.70,.63),
                 "green":(.64,.93,.75),"jaundice":(1.,.86,.54)}.get(str(tint),tuple(tint) if isinstance(tint,list) else (1,1,1))
        skin = surface(path,"skin",grade)
        a["scale"] = np.linalg.norm(np.array(a["arm"].matrix_local)[:3,0])
        has_face = act.get("face",True)
        hands = act.get("hands","LR") or ""
        hands = "LR" if hands is True else hands
        if act.get("outfit")=="ward":
            import wardrobe8
            wardrobe8.orderly(a,scene,n,actor,skin)
        elif ch=="home" and act.get("outfit") in ("cardigan","pullover","zipper"):
            import knit8
            knit8.fix(a,n)
        else:
            trim(a,hands,has_face)
        if has_face:
            face(a,n,actor,rng,skin,cut)
        for side in ("Left","Right"):
            if side[0] in hands:
                hand(a,n,actor,side,rng,skin)
    background(actors)
    bpy.context.view_layer.update()


def background(actors):
    """Supporting turns below 256 px. Preserve all joints, eye direction,
    faces and costume contours. Reduce only samples unique to the back row.
    A source used anywhere in the foreground always stays full size.
    """
    small=set()
    for a in actors.values():
        if a["spec"].get("acting",{}).get("lod")=="support":
            small.update(a["arm"].children_recursive)
            small.update(a["meshes"])
    if not small:
        return
    foreground=set()
    back=set()
    for o in bpy.context.scene.objects:
        if o.type!="MESH":
            continue
        dest=back if o in small else foreground
        dest.update(m for m in o.data.materials if m)
        if o in small:
            if o.name.split(".")[0] in ("Lashes","Loose strands"):
                # Retain the brow and actual eyelids. Separate transparent
                # eyelash cards are now smaller than a single exposure sample.
                o.hide_render=True
            for mod in o.modifiers:
                if mod.type=="SUBSURF":
                    mod.render_levels=0
    def image_refs(materials):
        return {node.image for mat in materials if mat.node_tree
                for node in mat.node_tree.nodes if node.type=="TEX_IMAGE" and node.image}
    for tex in image_refs(back)-image_refs(foreground):
        w,h=tex.size
        s=512./max(w,h,1)
        if s<1.:
            tex.scale(max(1,round(w*s)),max(1,round(h*s)))
    for mat in back-foreground:
        if mat.node_tree and mat.name.startswith("Performer"):
            bs=mat.node_tree.nodes.get("Principled BSDF")
            if bs:
                for link in list(bs.inputs["Normal"].links):
                    mat.node_tree.links.remove(link)


def distribute(ob, names, coord):
    groups = [ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n) for n in names]
    ranks = np.rint(coord*64).astype(int)
    for i in np.unique(ranks):
        ids = np.flatnonzero(ranks==i).tolist()
        for j, g in enumerate(groups):
            g.add(ids, max(0.,1.-abs(float(i)*(len(names)-1)/64.-j)), "REPLACE")


def hair_physics(a,n,v,hair,mount,receding,rng):
    p = v - mount
    if receding:
        # Pull the hairline behind the temples. The skull below remains visible.
        clear = np.clip((-p[:,1]+.037)/.098,0.,1.) * np.clip((p[:,2]-.041)/.052,0.,1.)
        v[:,1] += .032*clear
        v[:,2] -= .014*clear
        hair.data.vertices.foreach_set("co", np.array(v/a["scale"],dtype=np.float32).ravel())
    if p[:,2].min()>-.063:
        return
    # Two lightly damped modes in the local space of the skull, driven by
    # linear acceleration of the root and changing direction of gravity.
    arm = a["arm"]
    mat = np.array(a["mats"]["Head"])
    inverse = np.array(arm.data.bones["Head"].matrix_local.inverted())
    rot = (mat @ inverse)[:,:3,:3]/a["scale"]
    pivot = np.array(a["bp"]["Head"])
    dv = np.gradient(np.gradient(pivot,axis=0),axis=0)*900
    tail = np.clip((.015-p[:,2])/.25,0.,1.)
    tail = tail**1.45
    bend = np.zeros(2)
    speed = np.zeros(2)
    drive=[]
    for j in range(n):
        felt = rot[j].T@(np.array([0,0,-9.81])-dv[j])
        force = np.clip(felt[:2]/14,-.92,.92)
        speed = (speed + (force-bend)*.18)*.79
        bend = np.clip(bend+speed,-1.,1.)
        if j%2==0:
            drive.append((j+1,bend.copy()))
    for i in range(2):
        shape = np.zeros_like(v)
        shape[:,i] = tail*.067
        keys(hair,v,shape,a["scale"],"Swing "+str(i),[(f,b[i]) for f,b in drive])



def hand(a,n,actor,side,rng,skin):
    b = side+"Hand"
    fore = side+"ForeArm"
    cfg = a["spec"]
    act = cfg["acting"]
    wrist = rest(a,b)
    elbow = rest(a,fore)
    local,faces,uv,poses = G.glove(actor,cfg["char"] in ("gown","home"),side)
    frame = G.basis(wrist-elbow, np.array((0,-1.,.13)))
    original=local
    if act.get("outfit")=="ward":
        # The short sleeve leaves the wrist fully exposed. Stop the extra
        # cuff normally hidden under the costume from breaking the outline.
        local=local.copy()
        cuff=np.clip((-local[:,0]-.012)/.038,0.,1.)
        local[:,1:]*=(1.-.48*cuff*cuff*(3.-2.*cuff))[:,None]
    base = local@frame.T + wrist
    glove = form(a,b,"Fingers • "+side,base,faces,uv,skin)
    influence = np.clip((local[:,0]+.052)/.075,0.,1.)
    if act.get("outfit")=="ward":
        glove.modifiers[0].use_deform_preserve_volume=True
        influence=np.clip((local[:,0]+.025)/.048,0.,1.)
    distribute(glove,(fore,b),influence)
    grip = act.get("grip"+side[0])
    if not grip:
        mood = act["expression"]
        pressure = dict(pain=.66,fear=.37,anger=.79,dead=.14,weak=.19,dread=.32).get(mood,.19)
        bias = rng.uniform(-.06,.06)
        grip = [(1,.09), (n*.26,pressure*.53+bias), (n*.43,pressure*.43),
                (n*.68,pressure+bias), (n*.79,pressure-.11), (n,.15)]
        if mood in ("still","dead"):
            grip = [(1,pressure)]
        for touch in cfg.get("reach",[]):
            if touch.get("bone","RightForeArm")==fore and touch.get("keys"):
                grip = [(f,.09+min(1.,float(s))*.27) for f,_,s in touch["keys"]]
    values = {int(f):min(1,max(0,w)) for f,w in grip}
    curve = []
    fs = sorted(values)
    # Add a sample while crossing each in-between so fingers hold volume.
    for i,f in enumerate(fs):
        if i:
            old = fs[i-1]
            da = values[f]-values[old]
            if abs(da)>.28:
                for j in range(old+1,f):
                    t = (j-old)/(f-old)
                    curve.append((j,values[old]+da*t*t*(3.-2.*t)))
        curve.append((f,values[f]))
    for i,pose in enumerate(poses):
        d = (pose-original)@frame.T
        weights = [(f,max(0.,1.-abs(g*3.-(i+1)))) for f,g in curve]
        if any(w>.001 for f,w in weights):
            keys(glove,base,d,a["scale"],"Curl %d"%(i+1),weights)



def sleepless(face,coords,skin):
    # Cold areas of the complexion, with separate colour below each eye.
    x,y,z = coords.T
    shadow = np.exp(-(((np.abs(x)-.032)/.024)**2+((z-.020)/.011)**2))
    temple = np.exp(-(((x+.055)/.014)**2+((z-.011)/.05)**2))
    mouth = np.exp(-((x/.029)**2+((z+.029)/.011)**2))
    w = (.84*shadow+.48*temple+.35*mouth)*np.clip(-y*18,0.,1.)
    attribute=face.data.attributes.new(name="Fatigue",type="FLOAT",domain="POINT")
    attribute.data.foreach_set("value",w.astype(np.float32))
    mat=skin.copy()
    face.data.materials[0]=mat
    nt=mat.node_tree
    bs=nt.nodes.get("Principled BSDF")
    mix=nt.nodes.new("ShaderNodeMixRGB")
    mix.blend_type="MULTIPLY"
    tag=nt.nodes.new("ShaderNodeAttribute")
    tag.attribute_name="Fatigue"
    nt.links.new(tag.outputs["Fac"],mix.inputs[0])
    nt.links.new(bs.inputs["Base Color"].links[0].from_socket,mix.inputs[1])
    mix.inputs[2].default_value=(.40,.24,.46,1)
    nt.links.new(mix.outputs[0],bs.inputs["Base Color"])


def mark_skin(face,skin,fx):
    # A replacement portrait still has to show the original dramatic cue.
    import tape_scene as T
    name=fx["pattern"]
    if name not in T.PATTERNS:
        return
    texture,col,tile = T.PATTERNS[name]
    mat=skin.copy()
    face.data.materials[0]=mat
    nt=mat.node_tree
    new=nt.nodes.new
    link=nt.links.new
    base=nt.nodes.get("Principled BSDF").inputs["Base Color"]
    tex=new("ShaderNodeTexImage")
    tex.image=T.L.image(texture,closest=False)
    tex.interpolation="Linear"
    uv=new("ShaderNodeUVMap")
    scale=new("ShaderNodeVectorMath")
    scale.operation="SCALE"
    scale.inputs["Scale"].default_value=tile*1.5
    link(uv.outputs["UV"],scale.inputs[0])
    link(scale.outputs["Vector"],tex.inputs[0])
    r=new("ShaderNodeMapRange")
    link(tex.outputs["Color"],r.inputs["Value"])
    e=fx.get("pattern_edge",[.5])
    for f,value in [(1,e[0])]+[(int(f),v) for f,v in e[1:]]:
        for bound,k in (("From Min",0.),("From Max",.17)):
            r.inputs[bound].default_value=value+k
            r.inputs[bound].keyframe_insert("default_value",frame=f)
    mix=new("ShaderNodeMixRGB")
    link(r.outputs["Result"],mix.inputs[0])
    link(base.links[0].from_socket,mix.inputs[1])
    mix.inputs[2].default_value=(*col,1.)
    link(mix.outputs[0],base)

