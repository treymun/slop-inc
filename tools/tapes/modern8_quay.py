"""15 April. Behind the people leaning on the parapet. Metres, Z up, 30 Hz."""
from math import sin, cos, radians, atan2, degrees, exp, sqrt, pi, tau
from random import Random
import os

import bpy
from mathutils import Matrix, Vector, Quaternion
import tape_lib as L
import tape_scene as T
import tape_sets_hist as H

# The operator has to stand on tiptoe and edge past another person taking video.
U = Vector((0, 0, 1))
C = Vector((95, -182, 0))
F = Vector((-C.x, -C.y, 0)).normalized()
R = F.cross(U)
yaw = degrees(atan2(F.x, -F.y))


def site(side=0, forward=0, high=0):
    return C + side * R + forward * F + high * U


def block(s):
    s["scan8"] = dict(medium="phone", note="Witness behind another phone. The sensor meters for its screen, loses the burning roof, then finds the spire. No tape counter.")
    s["sound8"] = [[1, "shallow breaths, distant engine across water, quiet fire"],
                   [17, "nylon cuff brushing recorder on left"],
                   [42, "single shoe scuff on stone"],
                   [78, "low timber crack, far bank"],
                   [94, "one small intake then neighbours gasping"],
                   [118, "grip shifts against recorder"],
                   [141, "low crash delayed across the river"]]
    s["fx"] = dict(events=[17, 78, 94, 118, 141])
    s["cam"] = dict(pos=list(site(high=1.585)), target=[-6, 0, 21], lens=39, shake=.002, seed=34)
    # The bodies are always rooted to the same stone surface. The centre-right witness
    # keeps watching while their neighbour records the collapse and then drops a wrist.
    places = [(-.408, .62, 3), (.46, 1.16, -6), (-.74, 1.83, 10), (-.21, 2.34, 2),
              (.82, 2.78, -5), (-1.29, 3.3, 4), (1.45, 3.3, -7), (.29, 3.28, -3)]
    for j, (a, (x, y, angle)) in enumerate(zip([s] + s["extras"], places)):
        a.pop("role", None)
        a.pop("reach", None)
        a.update(pos=list(site(x, y)), yaw=yaw + angle)
        a["char"] = "office" if j in (0, 2, 4, 7) else "home"
        a["glb"] = a["char"] + "_lib0.glb"
        a["clips"] = [dict(clip="Mirror_Viewing", src="gown_lib0.glb",
                           **{"from": [143,10,4,93,146,33,87,21][j], "to": 175},
                           speed=.145 if j in (0,4) else .217 + .044 * (j % 3))]
        start = 82 + (j * 11 % 17)
        a["pose_add"] = [
            dict(bones=["Head"], axis="x", keys=[[1, -11 - j], [start, -19 - .35*j],
                                                    [start + 16, -10], [144, -7]]),
            dict(bones=["Spine02"], axis="x", keys=[[1, 1], [start, 0], [start+12, -4], [148, 2]])]
        if j == 0:
            # Starts looking at the phone, follows it up, then tracks the tower.
            a["pose_add"][0]["keys"] = [[1,-15],[9,-16],[28,-39],[64,-28],[89,-25],[131,-17],[146,-9]]
            a["pose_add"].append(dict(bones=["Head"], axis="y",
                  keys=[[1,-9],[9,-12],[27,-21],[46,-20],[79,-8],[91,-2],[119,9],[144,6]]))
        a["acting"] = dict(identity=[7, 4, 3, 12, 6, 0, 17, 5][j],
                           expression=["dread", "gasp", "fear", "numb"][j % 4],
                           beats=[[1, .26], [start, .41], [start + 13, .97], [150, .82]],
                           gaze=[[1, .08, .51], [start, -.1, .65], [125, -.46, .15]],
                           blink=[36+j*2, start + 14], gripR=[[1, .74 if j in (0, 4) else .26]])
    def reach(a, right, keys, pole):
        a.setdefault("reach", []).append(dict(
            bone=("Right" if right else "Left") + "ForeArm",
            keys=[[f, list(site(x, y, z)), k] for f, x, y, z, k in keys],
            pole=list(site(*pole)), pole_angle=-90, jitter=.003))
    reach(s, True, [(1, -.217, 1.00, 1.375, 1), (8, -.205, .987, 1.38, 1),
                    (25, -.147, .935, 1.82, 1), (34, -.16, .944, 1.795, 1),
                    (84, -.15, .95, 1.83, 1), (109, -.189, .96, 1.778, 1),
                    (125, -.136, .97, 1.676, 1), (150, -.151, 1.022, 1.32, 1)], (.33, .39, 1.08))
    cheek = dict(bone="Head",off=list(F*.141 - R*.079 + U*.013))
    s["extras"][0]["reach"] = [dict(bone="LeftForeArm", pole=list(site(-.31,1.,1.12)), pole_angle=-90,
                                      keys=[[1,cheek,0],[85,cheek,0],[104,cheek,1],[147,cheek,1]])]
    reach(s["extras"][3], True, [(1, .94, 3.09, 1.765, 1), (87, .91, 3.11, 1.83, 1),
                                  (126, .98, 3.13, 1.738, 1)], (1.46, 2.69, 1.1))
    reach(s["extras"][6], False, [(1, .18, 3.58, 1.65, 0), (56, .18, 3.58, 1.65, 0),
                                   (74, -.05, 3.7, 1.81, 1), (103, -.09, 3.72, 1.76, 1),
                                   (130, -.09, 3.72, 1.76, 0)], (-.46, 3.13, 1.16))


def riverside(opts):
    evening_light()
    west_sky()
    _,char,light = stonefront()
    spire(char,light)
    streets()
    river_response()
    patina()
    fire_skin()
    smoke(L.FRAMES)
    return {"floor": 0.0}


def expose(scene, actors, n):
    H.open_camera(scene.camera, 1500, .035)
    hand_held(scene,n)
    costumes(actors)
    satchel(actors["extra6"])
    grip(actors["patient"],"8 Witness",True)
    grip(actors["extra3"],"8 Commuter",False)
    cinders(scene,n)


class Stonework:
    """Static geometry grouped by moving part to avoid thousands of EEVEE objects."""
    def __init__(self):
        self.v, self.faces, self.material, self.slots = [], [], [], {}

    def faces_at(self, m, points, faces):
        idx = len(self.v)
        self.v.extend(points)
        self.faces.extend(tuple(idx+i for i in f) for f in faces)
        self.material.extend([self.slots.setdefault(m, len(self.slots))]*len(faces))

    def rod(self, m, a, b, r, end=None, n=6):
        a, b = Vector(a), Vector(b)
        if (b-a).length < .000001:
            return
        t = (b-a).normalized()
        s = t.orthogonal().normalized()
        u = t.cross(s)
        p = [s*cos(i*tau/n) + u*sin(i*tau/n) for i in range(n)]
        self.faces_at(m, [a + r*q for q in p] + [b + (r if end is None else end)*q for q in p],
            [(k,(k+1)%n,n+(k+1)%n,k+n) for k in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))])

    def path(self, m, pts, r, sides=5):
        for a,b in zip(pts, pts[1:]):
            self.rod(m, a, b, r, n=sides)

    def block(self, m, origin, size):
        x,y,z = origin
        a,b,c = [v/2 for v in size]
        self.faces_at(m, [(x+i*a,y+j*b,z+k*c) for k in (-1,1)
                          for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],
             [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])

    def finish(self, name):
        ob = H.mesh_from(name, self.v, self.faces)
        for m in self.slots:
            ob.data.materials.append(m)
        ob.data.polygons.foreach_set("material_index",self.material)
        return ob


def stonefront():
    objs, rose, rose_mat = H._gothic_cathedral({})
    # The old flat disk obliterates the tracery. Preserve the supporting opening.
    rose.hide_render = True
    for ob in objs:
        if ob.name.startswith(("nd_flyer","nd_aflyer","nd_tlan","nd_lancet","nd_rose_frame","nd_apier")):
            ob.hide_render = True
    m = L.mat("8 limestone",(.39,.344,.30),rough=.88)
    pale = L.mat("8 parapet edge", (.55,.49,.40))
    shadow = L.mat("8 scarred stone",(.09,.084,.075))
    dark = L.mat("8 recess",(.013,.009,.01),spec=.08)
    tint = L.mat("8 bronze",(.058,.042,.027),metal=.52,rough=.42)
    char = L.mat("8 burnt",(.028,.016,.012))
    light = H.emit_mat("8 seam", (1,.10,.008),4.8)
    glass = H.emit_mat("8 glass", (.55,.086,.024),.5)
    warm = H.emit_mat("8 refraction", (.77,.28,.073),.68)
    b = Stonework()
    # Deep paired belfry recesses and the pierced gallery joining both towers.
    for ty in (-13, 13):
        # Shadowed secondary galleries below the belfries.
        for lower,upper in ((5.,13.),(14.,26.),(28.,38.3)):
            for normal in (Vector((1,0,0)),Vector((0,-1,0))):
                side=normal.cross(U)
                axis=Vector((-58,ty,0))+normal*7.17
                for j in (-4.,0.,4.):
                    p=axis+side*j
                    for d in (-1.,1.):
                        edge=p+side*d*1.35
                        top=edge+U*(upper-2.)
                        b.faces_at(dark,[p+U*lower,edge+U*lower,top,p+U*upper],[(0,1,2,3)])
                        b.path(m,[edge+U*lower,top,top-side*.36*d+U*1.09,p+U*upper],.22)
                    b.rod(m,p+U*lower,p+U*(upper-.45),.16)
                for j in (-5.99,-2.,2.,5.99):
                    p=axis+side*j
                    b.rod(m,p+U*lower,p+U*(upper+.3),.42)
                    b.rod(pale,p+U*(upper+.3),p+U*(upper+1.4),.42,.05)
                b.rod(shadow,axis-side*6.7+U*upper,axis+side*6.7+U*upper,.57)
                b.rod(m,axis-side*6.7+U*(lower-.4),axis+side*6.7+U*(lower-.4),.38)
        for z,w,h,mt in [(41,14.6,1.3,shadow),(43,15.6,.9,pale),
                         (63.9,14.4,.7,shadow),(68.2,15.2,.77,pale),(70,15.5,.48,m)]:
            b.block(mt,(-58,ty,z),(w,w,h))
        for dx in (-1,1):
            for dy in (-1,1):
                x,y = -58+dx*6.88,ty+dy*6.88
                for z,r in [(65,.9),(67,.7),(69,.51),(70,.35)]:
                    b.block(m,(x,y,z),(r*2,r*2,2))
                b.rod(tint,(x,y,71),(x,y,72.25),.15,.035)
        for off in (-2.73,2.73):
            for normal in (Vector((1,0,0)),Vector((0,-1,0))):
                side = normal.cross(U)
                base = Vector((-58,ty,0)) + normal*7.15 + side*off
                def pos(x,h,d=.0):
                    return base+x*side+U*h+normal*d
                for half in (-1,1):
                    w = half*2.0
                    pts = [pos(0,45),pos(w,45),pos(w,59),pos(w*.73,61.4),pos(0,63.1)]
                    b.faces_at(dark,pts,[(0,1,2,3,4)])
                    b.path(m,[p+normal*.21 for p in pts[1:]],.27,6)
                    b.path(pale,[pos(w*1.17,45),pos(w*1.17,59),pos(w*.8,62),pos(0,64)],.16)
                b.rod(shadow,pos(0,45,.05),pos(0,62,.05),.16)
                for j in range(9):
                    b.rod(shadow,pos(-1.8,46+j*1.43,.048),pos(1.8,46+j*1.43,.048),.1)
                for j in range(5):
                    b.rod(m,pos(j-2,65,.12),pos(j-2,67.9,.12),.15)
                b.rod(pale,pos(-2.78,48,.47),pos(-2.78,65,.47),.31)
                for k in range(3):
                    b.rod(m,pos(-1.4+k*1.4,69,.31),pos(-1.4+k*1.4,70,.31),.23)
    for j in range(11):
        b.rod(m,(-54.72,j-5,42),(-54.72,j-5,46),.2)
    b.block(m,(-55,0,46),(2,12,.52))

    # The plate seen from the left bank of the Seine, including the south rose.
    center = Vector((1.5,-24.56,24))
    def radial(theta,r,depth=.1):
        return center + Vector((r*cos(theta),-depth,r*sin(theta)))
    b.rod(glass,(1.5,-24.3,24),center,5.27,n=48)
    for r,w,mt in ((.8,.14,m),(2.47,.15,shadow),(3.04,.1,m),(4.8,.16,m),(5.28,.32,m),(5.7,.1,shadow)):
        b.path(mt,[radial(j*tau/48,r,.29) for j in range(49)],w)
    for j in range(24):
        a=j*tau/24
        if j%2==0:
            b.rod(shadow,radial(a,.24),radial(a,2.5),.095)
            b.rod(warm,radial(a+.23,1.1),radial(a+.23,2.32),.18)
        b.rod(m,radial(a,2.4),radial(a,4.96),.094)
        b.rod(warm if j%3 else glass,radial(a+.124,3),radial(a+.124,4.4),.16)
    for j in range(8):
        x=1.5+(j-3.5)*1.3
        b.block(dark,(x,-24.16,14.8),(.85,.34,5))
        b.rod(m,(x-.61,-24.57,12),(x-.61,-24.57,17.9),.19)
    for z in (11.8,17.9,30.28,32.55):
        b.block(pale,(1.5,-24.65,z),(14.1,.9,.51))
    for sign in (-1,1):
        x=1.5+sign*6.6
        b.block(m,(x,-24.2,17),(1.76,2.6,35))
        b.rod(m,(x,-24.46,34),(x,-24.46,40),1.03,.09,8)
        b.rod(pale,(x,-24.55,32.44),(1.5,-24.55,44.86),.34)
        for j in range(7):
            p=Vector((x-sign*j*.9,-24.55,32.7+j*1.68))
            b.rod(pale,p,p+U*1.2,.21,.05)
        for j in range(3):
            y=-21.4+j*4.7
            b.block(shadow,(x,y,23),(1.1,3.09,12.6))
            b.block(m,(x,y-1.8,23),(1.57,.83,14.66))
            b.rod(pale,(x+sign*.63,y,17),(x+sign*.63,y,29),.23)
        for k in range(5):
            x=1.5+sign*(.6+k*1.03)
            b.block(shadow,(x,-24.35,36.6-k*.77),(.5,.45,7.2-1.51*k))
    b.rod(tint,(1.5,-24.44,43),(1.5,-24.44,46.7),.13)
    b.rod(tint,(.58,-24.44,45.66),(2.42,-24.44,45.66),.14)

    # Curved stone flying buttresses, terminating in real bases. Preserve
    # the negative space between their spans at the small playback size.
    def span(c,d):
        for h,w in ((20,.57),(27.2,.41)):
            pts = [c+d*(6.3+11.*i/9.) + U*(h+2.-7.*(i/9.)**2) for i in range(10)]
            b.path(m,pts,w)
            b.rod(m,pts[0]+U*.44,pts[-1]+U*.4,.31)
            for k in (3,6):
                b.rod(shadow,pts[k]-U*(1.3+(k==3)*.18),pts[k],.17)
        p = c+d*17.24
        b.block(m,p+U*9.5,(2,2.62,22.5))
        p2=p+.97*d
        b.rod(shadow,p2-U*1.8,p2+U*20,.38)
        b.rod(m,p2-U*1.8,p2+U*14,.72,.43)
        for z in (8.,12.,16.,19.2):
            b.block(m,p+U*z,(2.78,3.55,.57))
        b.rod(pale,p+U*19.3,p+U*21.11,1.22,.95)
        b.rod(pale,p+U*20.75,p+U*26.5,1.2,.08,6)
        b.rod(tint,p+U*26.5,p+U*27.25,.095)
    for i in range(14):
        x=-45+i*6.6
        if abs(x-1.5) < 7:
            continue
        span(Vector((x,0,0)),Vector((0,-1,0)))
        for dx in (-1.27,1.27):
            b.block(dark,(x+dx,-6.68,26.88),(1.75,.45,7.12))
        b.block(m,(x,-7.12,26.14),(.52,1.53,14.))
    for i in range(8):
        angle = -pi/2 + (i+.3)*pi/8
        d = Vector((cos(angle),sin(angle),0))
        span(Vector((44,0,0)),d)
        b.rod(dark,Vector((44,0,22))+d*6.8,Vector((44,0,31))+d*6.8,1.)
        b.rod(m,Vector((44,0,21))+d*7.5,Vector((44,0,32.5))+d*7.46,.25)
        p=Vector((44,0,-1))+d*11.
        b.rod(m,p,p+U*15,4.,n=9)
        b.rod(shadow,p+U*15,p+U*21,4.25,.52,9)
        b.rod(dark,p+d*3.92+U*6,p+d*3.92+U*13,1.17,n=10)
    for i in range(65):
        x=-50.5+i*1.471
        b.rod(shadow,(x,-7.35,33),(x,0,43.21),.091)
        b.rod(tint,(x,-7.89,33),(x,-7.89,34.19),.12)
    b.rod(m,(-50.5,-7.89,34.19),(44,-7.89,34.19),.125)
    b.block(shadow,(-3,-6.91,32.7),(95,1.02,.6))
    b.block(m,(-3,-7.18,33.1),(95,1.37,.53))

    # Parts of the lead roof have already peeled back. Charred trusses and a
    # web of renovation scaffold break up the silhouettes against the fire.
    r=Random(4148)
    for i in range(53):
        x = -36+i*1.4
        z = 43.+r.uniform(-.7,2.8)
        for sy in (-1,1):
            b.rod(char,(x,7.57*sy,33.8),(x+r.uniform(-.65,.65),0,z),.26)
            if r.random()<.66:
                b.rod(light,(x,-4.*sy,39),(x,-2.*sy,z-.7),.101)
            if r.random()<.54:
                b.rod(char,(x,-4*sy,38),(x+r.uniform(-2.4,2.4),-3*sy,z+r.uniform(-2,2)),.26)
    for face in range(4):
        rot=Matrix.Rotation(face*pi/2,3,'Z')
        def pole(x,z):
            return Vector((1.5,0,0))+rot@Vector((x,-8.82,z))
        for j in range(9):
            x = (j-4)*2.2
            b.rod(tint,pole(x,35.5),pole(x,55),.101)
            if j<8:
                for k in range(6):
                    z = 36+k*3
                    b.rod(shadow,pole(x,z),pole(x+2.2,z+3),.087)
        for i in range(13):
            b.rod(char,pole(-8.82,36+1.5*i),pole(8.82,36+1.5*i),.21 if i%2==0 else .08)
    b.finish("8 South transept, walkways and scaffold")
    return m, char, light


def spire(char, light):
    # The masonry and renovation scaffold remain fixed. Behind the scaffold,
    # the lantern crushes first. The unbraced needle leans, slips and breaks.
    tower = Stonework()
    lead = L.mat("8 hammered lead",(.055,.045,.042),rough=.55,metal=.51)
    def pt(j,r,z):
        a=tau*(j+.5)/8
        return Vector((r*cos(a),r*sin(a),z))
    tower.rod(char,(0,0,1),(0,0,19.75),2.45,1.27,8)
    tower.rod(lead,(0,0,16),(0,0,51.7),3.86,.119,8)
    for j in range(8):
        tower.rod(lead,pt(j,4.5,0),pt(j,3.66,17.6),.5,.37,6)
        tower.rod(lead,pt(j,5.2,9),pt(j,5.2,20.8),1.08,.065,6)
        tower.rod(lead,pt(j,4.56,15),pt(j,.14,51.44),.16,.086,5)
        tower.rod(char,pt(j,4.6,10),pt(j+1,4,15),.17)
        tower.rod(char,pt(j+1,4.6,10),pt(j,4,15),.17)
        tower.rod(light,pt(j,4.56,4),pt(j,4.31,7.5+j*.63),.09)
        for z in (1,8,10,16):
            tower.rod(lead,pt(j,5,z),pt(j+1,5,z),.33)
        for z in range(19,44,4):
            tower.rod(lead,pt(j,(52-z)*.124,z),pt(j,(52-z)*.124+.36,z+.93),.14,.03)
    tower.rod(lead,(0,0,51.),(0,0,55.44),.145)
    tower.rod(lead,(-1.41,0,54),(1.41,0,54),.167)
    tower.rod(lead,(-.49,0,55.72),(.39,.13,55.8),.31,.15)
    ob = tower.finish("8 Lantern and fleche")
    for f in range(1,151):
        angle,dz,drift = fail(f)
        ob.location = (1.5-drift,drift*.15,41.3-dz)
        # The roof receives the blow well clear of the western towers.
        ob.rotation_euler = (0,-angle,-.287)
        ob.keyframe_insert("rotation_euler",frame=f)
        ob.keyframe_insert("location",frame=f)
    # Entirely below the ridge in the aftermath.
    return ob


def fail(f):
    t = max(0.,(f-44)/30.)
    angle = min(1.29,.019*t+.058*t*t+.021*t**3)
    fall = max(0.,(f-51)/30.)
    dz = min(53.,4.19*fall*fall)
    drift = min(2.3,.47*t*t)
    return angle,dz,drift


def smoke(n):
    import modern8_smoke
    start = modern8_smoke.bake(n)
    data = bpy.data.volumes.new("8 Convective smoke")
    data.filepath = str(start)
    data.is_sequence = True
    data.frame_start, data.frame_duration = 1, n
    data.frame_offset, data.sequence_mode = 0, 'EXTEND'
    ob = bpy.data.objects.new("8 Vents above the roof", data)
    L.col().objects.link(ob)
    # The spire sits 205 m from the camera. Concentrate the small EEVEE
    # volume budget around this site, not on the foreground paving stones.
    H.volume_range(332,137,"4",72)
    ee=bpy.context.scene.eevee
    ee.use_volume_custom_range=True
    ee.volumetric_sample_distribution=.34
    ee.use_volumetric_shadows=True
    ee.volumetric_shadow_samples=7
    m,nt,out = H.node_mat("8 Soot, glowing gases")
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (.197,.185,.171,1)
    pv.inputs["Anisotropy"].default_value = .24
    pv.inputs["Density Attribute"].default_value = ""
    def attr(name):
        a=nt.nodes.new("ShaderNodeAttribute")
        a.attribute_name=name
        return a.outputs["Fac"]
    # World-space turbulence breaks up both voxel grids without a swimming
    # screen-space texture. It travels with the flow up and across the nave.
    p = nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"]
    q=nt.nodes.new("ShaderNodeCombineXYZ")
    for i, speed in enumerate((-.11, -.022, -.39)):
        nt.links.new(H.time_node(nt,speed),q.inputs[i])
    xyz=nt.nodes.new("ShaderNodeVectorMath")
    xyz.operation = 'ADD'
    nt.links.new(p,xyz.inputs[0])
    nt.links.new(q.outputs[0],xyz.inputs[1])
    noise=nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value=.152
    noise.inputs["Detail"].default_value=3.
    noise.inputs["Roughness"].default_value=.6
    nt.links.new(xyz.outputs[0], noise.inputs["Vector"])
    contrast = H.math_node(nt,"MAXIMUM",0.,H.math_node(nt,"SUBTRACT",noise.outputs[0],.31))
    d = H.math_node(nt,"MULTIPLY",attr("density"),H.math_node(nt,"MULTIPLY",contrast,4.4))
    gas = H.math_node(nt,"MULTIPLY",attr("flame"),H.math_node(nt,"MULTIPLY",contrast,3.14))
    gas = H.math_node(nt,"MAXIMUM",0.,H.math_node(nt,"SUBTRACT",gas,.016))
    furnace = H.ramp_node(nt,gas,[
        (0.,(.36,.02,.001)),(.046,(1.,.046,.0007)),(.118,(1.,.142,.002)),
        (.29,(1.,.315,.021)), (.61,(1.,.81,.38))])
    nt.links.new(d,pv.inputs["Density"])
    nt.links.new(furnace.outputs[0],pv.inputs["Emission Color"])
    strength=H.math_node(nt,"MULTIPLY",gas,3.85)
    nt.links.new(strength,pv.inputs["Emission Strength"])
    nt.links.new(pv.outputs[0],out.inputs["Volume"])
    data.materials.append(m)


def fire_skin():
    # Real crumpled sheets of flame through the broken upper roof, desynchronised
    # with the cooling gas. Flame colour is a function of fuel and distance risen.
    m,nt,out = H.node_mat("8 Carburising flame","BLENDED")
    m.use_backface_culling = True
    def math(op,a,b):
        return H.math_node(nt,op,a,b)
    p = nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"]
    a = nt.nodes.new("ShaderNodeCombineXYZ")
    for j,v in enumerate((-.07,-.011,-.354)):
        nt.links.new(H.time_node(nt,v),a.inputs[j])
    wind=nt.nodes.new("ShaderNodeVectorMath")
    wind.operation="ADD"
    nt.links.new(a.outputs[0],wind.inputs[0])
    nt.links.new(p,wind.inputs[1])
    k=nt.nodes.new("ShaderNodeVectorMath")
    k.operation="MULTIPLY"
    nt.links.new(wind.outputs[0],k.inputs[0])
    k.inputs[1].default_value = (.45,.41,.18)
    q=nt.nodes.new("ShaderNodeTexNoise")
    q.inputs["Scale"].default_value=1.
    q.inputs["Detail"].default_value=4.
    q.inputs["Distortion"].default_value=.38
    nt.links.new(k.outputs[0],q.inputs[0])
    z = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(p,z.inputs[0])
    # A short tongue above the scaffold when the lantern drops.
    t=nt.nodes.new("ShaderNodeValue").outputs[0]
    for f,k in [(1,.0),(99,.0),(108,.057),(117,.0),(123,.052),(133,.02),(150,.009)]:
        t.default_value=k
        t.keyframe_insert("default_value",frame=f)
    h = math("SUBTRACT",math("MULTIPLY",math("SUBTRACT",z.outputs[2],38.),.0172),t)
    local=nt.nodes.new("ShaderNodeValue").outputs[0]
    for f,value in [(1,0.),(117,0.),(124,.041),(131,.14),(134,.126),(141,.07),(150,.047)]:
        local.default_value=value
        local.keyframe_insert("default_value",frame=f)
    impact=math("MAXIMUM",0.,math("SUBTRACT",1.,math("DIVIDE",math("ABSOLUTE",math("ADD",z.outputs[0],27.),None),14.)))
    h = math("SUBTRACT",h,math("MULTIPLY",local,impact))
    hot = math("MAXIMUM",0.,math("SUBTRACT",q.outputs[0],h))
    col=H.ramp_node(nt,hot,[(0.,(.21,.008,.0001)),(.25,(.62,.024,.0001)),
                            (.31,(1.,.074,.002)),(.42,(1.,.238,.004)),
                            (.5,(1.,.475,.041)),(.64,(1.,.82,.26))])
    em=nt.nodes.new("ShaderNodeEmission")
    nt.links.new(col.outputs[0],em.inputs[0])
    em.inputs[1].default_value=5.4
    mx=nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(math("MULTIPLY",math("SUBTRACT",hot,.273),6.28), mx.inputs[0])
    nt.links.new(nt.nodes.new("ShaderNodeBsdfTransparent").outputs[0],mx.inputs[1])
    nt.links.new(em.outputs[0],mx.inputs[2])
    nt.links.new(mx.outputs[0],out.inputs["Surface"])
    rng = Random(4942)
    flames=Stonework()
    for i in range(54):
        x = rng.uniform(-33,36)
        y = rng.uniform(-6.77,4.)
        radius = rng.uniform(.85,2.65)
        rows, sides = 17, 10
        points,faces=[],[]
        for j in range(rows):
            u=j/(rows-1)
            # The actual silhouette is cut through the sheet by the scaled fuel.
            for k in range(sides):
                phi=k*tau/sides
                r=radius*(1.-u*.72)*rng.uniform(.82,1.12)
                points.append((x+r*cos(phi)+sin(i+j*.61)*.71+4*u*u,
                               y+r*sin(phi)+cos(j*.74+i)*.53,
                               34+u*27+rng.uniform(-.37,.37)))
                if j>0:
                    v1,v2=(j-1)*sides+k,(j-1)*sides+(k+1)%sides
                    faces.append((v1,v2,v2+sides,v1+sides))
        flames.faces_at(m,points,faces)
    H.no_shadow(flames.finish("8 Torch front across the rafters"))


def evening_light():
    H.sky_world([(0.,(.785,.427,.301)),(.052,(.434,.31,.327)),(.16,(.194,.19,.239)),
                 (.42,(.048,.073,.134)),(1.,(.026,.043,.098))],
                light=(.207,.276,.431),light_strength=.31,
                glow_dir=(-.92,.4,.04),glow_col=(1.,.47,.18),glow_pow=12,glow_strength=.36)
    H.sun(-68, 9, (1.,.62,.34), 1.52, 2.3, name="8 Sidelight")
    H.glare("Bloom",threshold=1.4,strength=.214,size=.52,quality="Medium")
    for i,x in enumerate((-28,-13,4,17,31)):
        power = [12000,19500,30000,32800,21100][i]
        lamp=L.light("8 Roof vents","POINT",(x,-9.6,43.68),(1.,.214,.034),power,size=4.8,shadow=i in (1,3))
        for f in range(1,151):
            flare = 1.26*exp(-((f-122.)/8.)**2)+.63*exp(-((f-106.)/6.)**2)
            wave = .77+.14*sin(.54*f+i*6.7)+.083*sin(.37*f+.91*i)+.051*sin(1.4*f+i)
            added=2.3*exp(-((f-131.)/6.1)**2) if i==0 else 0.
            lamp.data.energy=power*wave*(1+flare*(1. if i in (1,2) else .17)+added)
            lamp.data.keyframe_insert("energy",frame=f)
    a=L.light("8 Fire on faces","AREA",site(.5,10,4.8),(1.,.225,.051),396,size=6.6,size_y=2.8,shadow=False)
    a.rotation_euler=(site(0,1,1)-a.location).to_track_quat("-Z","Y").to_euler()
    b=L.light("8 Passing engine","POINT",site(-1,-3.36,1.8),(.02,.19,1.),2.,size=.9,shadow=False)
    for f in range(1,151):
        b.location=site(-3.2+.049*f,-3.62,2.1)
        b.keyframe_insert("location",frame=f)
        b.data.energy=1.64+sum(34*exp(-((f-t)/3.9)**2) for t in (6,21,91,106,137))
        b.data.keyframe_insert("energy",frame=f)
        a.data.energy=336*(1+.12*sin(f*.45)+.049*sin(f*.77)+.73*exp(-((f-124)/10.)**2))
        a.data.keyframe_insert("energy",frame=f)


def streets():
    weathered = L.mat("8 Paving",(.24,.227,.194),tex="concrete.png",tile=2)
    black=L.mat("8 River wall",(.084,.072,.068))
    green=L.mat("8 Tree line",(.022,.033,.023),rough=.86)
    L.slab("8 Far bank",-340,340,-37.,38.,-14,-1.3,black)
    river_current()
    L.box("8 Quay",(42.,19.,2.),site(0,-5.53,-1),weathered,rot=(0,0,yaw+180))
    L.box("8 Parapet",(38.,.57,1.02),site(0,3.78,.51),weathered,rot=(0,0,yaw+180))
    L.box("8 Cap stone",(38.,.68,.16),site(0,3.78,1.02),black,rot=(0,0,yaw+180))
    lights=H.emit_mat("8 Warm rooms",(1.,.62,.27),1.62)
    soot = L.mat("8 Mansard",(.045,.053,.068))
    cream=L.mat("8 Limestone blocks",(.213,.187,.159))
    brick=L.mat("8 Brick",(.095,.073,.058))
    r=Random(1388)
    b=Stonework()
    for side in (-1,1):
        for j in range(11):
            x=side*(72+j*15)
            y=r.uniform(7,29)
            h=r.uniform(12,24)
            b.block(r.choice([cream,brick]),(x,y,h*.5-1),(15.2,19.,h))
            b.block(soot,(x,y,h),(15.6,18.,3.4))
            b.block(soot,(x,y,h+1.55),(14.,16.,1.7))
            b.block(cream,(x,y,h-1.),(15.7,19.74,.5))
            for k in range(6):
                b.block(soot,(x-6+k*2.39,y-9,h+r.uniform(.84,1.87)),(1.3,1.5,2.1))
                b.block(brick,(x+r.uniform(-6,6),y+r.uniform(-6,4),h+r.uniform(2,4)),(.9,1.56,3.))
                for level in range(1,int(h/3.8)):
                    b.block(lights if r.random()<.14 else soot,(x-6+k*2.39,y-9.57,level*3.8),(1.35,.16,2.31))
    # The south garden trees should have porous, uneven silhouettes behind which
    # it is possible to catch glimpses of the building and emergency lights.
    for j in range(42):
        x=-146+j*6.8+r.uniform(-2.2,2.2)
        y=r.uniform(-34.,-27.)
        z=r.uniform(4.7,10.5)
        b.rod(black,(x,y,-2.),(x,y,z),.54,.18)
        for k in range(14):
            a=r.random()*tau
            ax=x+r.uniform(.7,4.)*sin(a)
            ay=y+r.uniform(.7,4.)*cos(a)
            az=z+r.uniform(-.88,2.55)
            b.rod(black,(x,y,z*.61),(ax,ay,az),.19,.08)
            for d in range(3):
                w=r.uniform(.74,2.06)
                core=Vector((ax+r.gauss(0,.63),ay+r.gauss(0,.63),az+r.gauss(0,.66)))
                b.rod(green,core-U*w*.61,core+U*w*.44,w*.64,w*.34)
                for j_ in range(8):
                    center=core+Vector((r.gauss(0,.48),r.gauss(0,.33),r.gauss(0,.42)))*w
                    m=w*r.uniform(.18,.55)
                    pts=[center+Vector((r.gauss(0,.74),r.gauss(0,.63),r.gauss(0,.68)))*m for _ in range(7)]
                    b.faces_at(green,pts,[(0,1,2),(2,3,4),(4,5,6),(1,4,6)])
    b.finish("8 Mansard roofs and spring garden")


def hand_held(scene, n):
    """Bump into someone's raised arm, rack briefly, clear the sight line and
    punch in. Recover too late to follow the disappearing tip perfectly."""
    cam=scene.camera
    cam.animation_data_clear()
    cam.data.animation_data_clear()
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_blades=7
    prev=None
    for f in range(1,n+1):
        t = (f-1)/30.
        def keyed(keys):
            return H.keyed(keys,f)
        def wob(seed,rate):
            return T.smooth_noise(t,seed,rate)
        recoil=exp(-((f-119.)/7.3)**2)+.38*exp(-((f-39.)/5.)**2)
        x,y,z = keyed([(1,[.001,-.012,1.518]),(14,[-.031,.033,1.521]),
                       (27,[.002,.023,1.534]),(43,[.158,.074,1.693]),
                       (55,[.192,.094,1.719]),(79,[.148,.13,1.708]),
                       (98,[.17,.151,1.755]),(114,[.223,.181,1.729]),
                       (120,[.246,.157,1.644]),(128,[.163,.097,1.684]),
                       (143,[.098,.037,1.58]),(150,[.07,.031,1.587])])
        cam.location=site(x+.005*wob(10,2.6),y+.009*wob(13,1.7),z+.006*wob(5,2.6))
        tx,tz,roll=keyed([(1,[-8.,19.,-3.6]),(10,[-9.,25.,-2.26]),(27,[-2.,32.,-2.69]),
                          (37,[3.,35.,1.5]),(43,[-2.,43.,1.3]),(52,[-6.,41.,-.54]),
                          (58,[-2.4,44.,.3]),(69,[2.,54.,-.85]),(80,[-1.,54.4,-1.94]),
                          (97,[-4.8,56.,-.17]),(111,[-12.,52.,.42]),(116,[-14.,50.,1.18]),
                          (120,[-19.,37.,4.8]),(125,[-14.,46.,1.45]),(135,[-12.,36.,-1.24]),
                          (144,[-7.,27.,-3.2]),(150,[-5.,31.,-2.71])])
        lens=keyed([(1,35.),(32,35.),(45,38.),(53,38.),(66,56.),(72,57.),(83,57.),
                    (93,61.),(128,61.),(135,58.),(146,45.),(150,45.)])
        j=.33+recoil*1.68
        pitch=tz+.8*wob(99,1.4)+j*wob(89,5.65)
        pan=tx+1.*wob(75,1.7)+j*wob(82,4.91)
        slant=roll+.26*wob(72,2.11)+.29*j*wob(71,6.3)
        q=(Vector((pan,0,pitch))-cam.location).to_track_quat("-Z","Y")
        q=q@Quaternion(U,radians(slant))
        if prev and prev.dot(q)<0:
            q.negate()
        cam.rotation_quaternion=prev=q
        cam.data.lens = lens
        cam.keyframe_insert("location",frame=f)
        cam.keyframe_insert("rotation_quaternion",frame=f)
        cam.data.keyframe_insert("lens",frame=f)

        # Rack in optical power. Interpolating metre distances makes the
        # final jump into the foreground look like an edit at 30 Hz.
        diopters=keyed([(1,.304),(9,.077),(15,.068),(22,.67),(26,1.15),(31,1.03),
                        (38,.047),(42,.2),(49,.008),(61,.021),(70,.0054),
                        (113,.006),(121,.226),(127,.037),(138,.024),(150,.15)])
        cam.data.dof.focus_distance=1./diopters
        cam.data.dof.aperture_fstop=8.25*lens/36.
        cam.data.dof.keyframe_insert("focus_distance",frame=f)
        cam.data.dof.keyframe_insert("aperture_fstop",frame=f)
    for f,e in [(1,.38),(13,.22),(25,.42),(43,.087),(52,.19),(69,-.14),(79,.09),
                (100,.03),(109,-.24),(119,-.12),(129,-.36),(141,.09),(150,.16)]:
        scene.view_settings.exposure=e
        scene.keyframe_insert("view_settings.exposure",frame=f)


def cinders(scene, n):
    cm = H.cam_mats(scene.camera,n)
    bounds=((-25,23),(-7,5),(36,59))
    H.embers_post("8 Lift",n,cm,bounds,n=217,rise=(5,12),drift=(3.15,.71),
                  turb=1.5,size=.19,color=(1.,.253,.021),strength=5.4,seed=487)
    H.embers_post("8 Spall",n,cm,bounds,n=110,rise=(6,15),size=.26,
                  color=(1.,.39,.055),strength=7.,seed=63,burst=(104,(-8,1,43),21.))
    H.embers_post("8 Collapse",n,cm,bounds,n=240,rise=(3,9),size=.22,
                  color=(1.,.21,.008),strength=9.,seed=62,burst=(124,(-28,1,42),31.4))
    # Flecks of ash cross the line of sight. A single glowing one, carried
    # towards the parapet, intermittently flares as it tumbles.
    ember=H.emit_mat("8 Live ember",(1.,.198,.011),5.)
    black=L.mat("8 Spent flake",(.03,.027,.024))
    rng=Random(986)
    for j in range(21):
        d=rng.uniform(4.2,18.)
        x=rng.uniform(-.67,.06)*d
        z=rng.uniform(.24,.66)*d+1.68
        size=rng.uniform(.009,.033)
        if j==0:
            x,z,d,size=-5.74,5.63,7.65,.028
        flake=H.mesh_from("8 Carbon flake",[(x_*size,y_*size,z_*size) for x_,y_,z_ in
                           [(.1,.05,.04),(.44,.09,.34),(.27,.41,.85),(.72,.6,.74),(.49,.69,.27),
                            (.57,.34,-.11),(.17,.51,-.47),(.07,.58,.04)]],
                          [(0,1,2),(1,2,3,4),(0,1,4,5),(5,6,7,4),(7,4,3,2),(0,5,6,7)],
                          ember if j==0 else black)
        for f in range(1,n+1,3):
            t=(f-1)/30.
            flake.location=site(x+t*2.+.12*sin(t*5+j),d-.332*t,z-.63*t+.16*sin(3.66*t+j))
            flake.rotation_euler=(j+t*8.,t*5.9,sin(t*9.2+j))
            flake.keyframe_insert("location",frame=f)
            flake.keyframe_insert("rotation_euler",frame=f)
            if j==0:
                es=H.emit_sock(ember)
                es.default_value=(.48+4.6*abs(sin(t*7.)**3))*max(.021,min(1.,4.-t))
                es.keyframe_insert("default_value",frame=f)


def remove_palm(a, side):
    # The handset has its own specifically posed palm and opposed fingers.
    # Trim in undeformed mesh space, down to the seam inside the cuff.
    import bmesh
    arm=a["arm"]
    center=arm.data.bones[side+"Hand"].head_local
    axis=center-arm.data.bones[side+"ForeArm"].head_local
    unit=axis.normalized()
    for ob in a["meshes"]:
        if ob.vertex_groups.get(side+"Hand") is None:
            continue
        mesh=bmesh.new()
        mesh.from_mesh(ob.data)
        matrix=arm.matrix_world.inverted() @ ob.matrix_world
        bad=[]
        for v in mesh.verts:
            v0=matrix@v.co-center
            if v0.dot(unit)>-.045*axis.length and v0.length<.924*axis.length:
                bad.append(v)
        bmesh.ops.delete(mesh,geom=bad,context="VERTS")
        mesh.to_mesh(ob.data)
        mesh.free()
        ob.data.update()


def tube(name, material, rows, sides=12, subdiv=True):
    # Variable cross-section sweep used for continuous knuckles and finger pads.
    v,faces=[],[]
    for i,(x,y,z,a,b) in enumerate(rows):
        p = Vector(rows[min(i+1,len(rows)-1)][:3])
        q = Vector(rows[max(i-1,0)][:3])
        n = (p-q).normalized()
        if i==0:
            tangent=U if abs(n.z)<.85 else R
        tangent=(tangent - tangent.dot(n)*n).normalized()
        side=n.cross(tangent).normalized()
        for j in range(sides):
            theta = tau*j/sides
            v.append(Vector((x,y,z)) + a*cos(theta)*tangent + b*sin(theta)*side)
            if i:
                k=(i-1)*sides
                m,l=k+j,k+(j+1)%sides
                faces.append((m,l,l+sides,m+sides))
    faces.extend([tuple(reversed(range(sides))),tuple(range(len(v)-sides,len(v)))])
    ob=H.mesh_from(name, v, faces, material, smooth=True)
    if subdiv:
        sub=ob.modifiers.new("8 Curved skin",'SUBSURF')
        sub.levels=1
        sub.render_levels=2
    return ob


def grip(a, label, nearby):
    a["spec"]["acting"]["hands"]="L"
    remove_palm(a,"Right")
    wrist = bpy.data.objects.new(label+" grip", None)
    L.col().objects.link(wrist)
    skin=L.mat(label+" fingers",(.214,.081,.041) if nearby else (.416,.205,.124),rough=.59,spec=.29)
    nail=L.mat(label+" thumbnail",(.381,.204,.127) if nearby else (.566,.325,.22),rough=.39,spec=.38)
    metal=L.mat("8 Band",(.57,.313,.111),rough=.29,metal=.62)
    fabric=L.mat("8 Rib knit",(.025,.034,.048),rough=.82)
    def attach(ob):
        ob.parent=wrist
        return ob
    # Wrist width 56 mm, index pad to wrist 118 mm once folded around the glass.
    attach(tube(label+" palm",skin,[
        (-.001,-.031,-.028,.027,.024),(.001,-.014,-.013,.029,.028),
        (0,.002,.001,.028,.026),(.004,.016,.02,.028,.028),
        (.007,.02,.033,.024,.024),(.016,.029,.049,.024,.024),
        (.023,.036,.07,.019,.021),(.023,.038,.091,.014,.018),
        (.024,.042,.102,.003,.005)]))
    attach(L.ball(label+" thenar",.0232,(.003,.019,.043),skin,3,(.977,.68,1.35)))
    attach(tube(label+" opposed thumb",skin,[
        (.006,.018,.024,.018,.019),(.007,.016,.047,.016,.014),
        (.002,.018,.054,.012,.011),(-.007,.026,.062,.011,.011),
        (-.013,.029,.067,.01,.01),(-.022,.029,.072,.011,.009),
        (-.029,.029,.077,.008,.008),(-.033,.029,.079,.003,.003)]))
    tn=attach(L.ball(label+" nail",.0063,(-.024,.0206,.0736),nail,3,(1.19,.26,.85)))
    tn.rotation_euler.y=.64
    for j in range(4):
        z=.099-j*.0196
        x=-[.051,.056,.051,.035][j]
        radius=[.0097,.0101,.0093,.0081][j]
        attach(tube(label+" curled finger",skin,[
            (.023,.027,z-.009,radius,radius),(.03,.039,z,.011,.011),
            (.022,.052,z+.005,radius,radius),(.009,.059,z+.006,radius,radius),
            (-.006,.061,z+.003,.0088,.0091),(-.019,.057,z+.001,radius,radius),
            (x+.011,.056,z-.002,radius,radius-.001),
            (x,.057,z-.003,.008,.008),(x-.004,.058,z-.003,.003,.002)]))
        if j==2:
            attach(L.cyl(label+" brass ring",.0108,.0065,(.026,.047,z+.002),metal,16,rot=(67,42,-2)))
    # A ribbed cuff and a worn seam follow the actual forearm axis independently
    # of the wrist. The filament through it catches the light of the passing car.
    sleeve=tube(label+" wool cuff",fabric,[(0,0,z,r,r*.91) for z,r in
        [(-.125,.047),(-.097,.044),(-.087,.049),(-.074,.052),(-.065,.042),(-.048,.041),
         (-.027,.039),(-.019,.038),(-.014,.039),(-.006,.041),(.001,.041),(.006,.036)]])
    finish=L.mat("8 Cuff stitch",(.194,.156,.098),rough=.74)
    edge=L.cyl(label+" stitching",.0416,.0027,(0,0,-.008),finish,28)
    edge.parent=sleeve
    jacket=L.mat("8 Felt",(.022,.026,.036),rough=.79)
    arm=tube(label+" jacket",jacket,[(0,0,z,r,r*.97) for z,r in
        [(-.258,.049),(-.244,.059),(-.216,.056),(-.185,.067),(-.178,.063),
         (-.166,.057),(-.16,.06),(-.14,.059),(-.105,.048),(-.094,.051),(-.089,.044)]])
    arm.parent=sleeve
    # Authored local coordinates. The image plane tilts back above the eye.
    phone=bpy.data.objects.new(label+" phone",None)
    L.col().objects.link(phone)
    phone.parent=wrist
    phone.location=(-.027,.044,.093)
    case=L.mat("8 Soft black case",(.01,.014,.019),metal=.08,rough=.28)
    def panel(ob,w=0.):
        ob.parent=phone
        if w:
            bevel=ob.modifiers.new("8 Rounded edge","BEVEL")
            bevel.segments=4
            bevel.width=w
        return ob
    panel(L.box(label+" shell",(.078,.011,.155),(0,0,0),case),.0048)
    panel(L.box(label+" side key",(.0017,.004,.014),(.039,.0005,.014),metal),.00051)
    panel(L.box(label+" audio slot",(.012,.00051,.00146),(0,-.00551,.071),fabric),.00023)
    screen(phone,label,case)
    if nearby:
        panel(L.light(label+" shine","POINT",(0,-.034,.014),(.95,.43,.23),.039,size=.033,shadow=False))
    sleeve.rotation_mode=wrist.rotation_mode="QUATERNION"
    fore,wri=a["bp"]["RightForeArm"],a["bp"]["RightHand"]
    basis=Matrix((R,F,U)).transposed().to_quaternion()
    last=None
    for f,(elbow,end) in enumerate(zip(fore,wri),1):
        sleeve.location=wrist.location=end
        # The hand owns the pitch and the grip. The case stays in the palm
        # through every recoil. Keep the same side of the quaternion sphere.
        tilt = H.keyed([(1,-18),(13,-8),(24,12),(42,9),(106,13),(121,10),(150,-12)] if nearby
                       else [(1,8),(47,12),(86,14.5),(106,15),(133,11),(150,6)],f)
        roll = (4.41*sin(.049*f)+1.12*sin(.4*f)) if nearby else 2.17*sin(.12*f)+.45*cos(.51*f)
        wrist.rotation_quaternion=basis@Quaternion((1.,0,0),radians(tilt))@Quaternion((0,1.,0),radians(roll))
        rot=(end-elbow).to_track_quat('Z','Y')
        if last and last.dot(rot)<0:
            rot.negate()
        sleeve.rotation_quaternion=last=rot
        for ob in (sleeve,wrist):
            ob.keyframe_insert("location",frame=f)
            ob.keyframe_insert("rotation_quaternion",frame=f)


def screen(parent,label,case):
    """Optical inset. The camera roll contains the matching live 3D view for every frame."""
    from pathlib import Path
    def affix(ob):
        ob.parent=parent
        return ob
    roll=Path(T.SRC)/"modern8"/("commuter.png" if label=="8 Commuter" else "north_bank.png")
    if roll.is_file():
        m,nt,out=H.node_mat("8 Optical feed")
        tex=nt.nodes.new("ShaderNodeTexImage")
        tex.image=bpy.data.images.load(str(roll), check_existing=True)
        uv=nt.nodes.new("ShaderNodeTexCoord")
        advance=nt.nodes.new("ShaderNodeVectorMath")
        advance.operation="MULTIPLY_ADD"
        advance.inputs[1].default_value=(.964/15,.977/10,1.)
        nt.links.new(uv.outputs["UV"],advance.inputs[0])
        nt.links.new(advance.outputs[0],tex.inputs["Vector"])
        for i in range(150):
            advance.inputs[2].default_value=((i%15+.018)/15,(9-i//15+.0115)/10,0)
            advance.inputs[2].keyframe_insert("default_value",frame=i+1)
        H._interp(nt, "CONSTANT")
        em=nt.nodes.new("ShaderNodeEmission")
        em.inputs[1].default_value=1.76
        nt.links.new(tex.outputs["Color"],em.inputs[0])
        nt.links.new(em.outputs[0],out.inputs["Surface"])
        affix(L.quad(label+" feed",.069,.121,(0,-.0057,.0045),m))
    elif not os.environ.get("PLATE_INSPECT","").endswith("modern8_phoneplate.py"):
        raise FileNotFoundError(roll)
    white=H.emit_mat("8 Tiny REC",(1.,.77,.63),1.01)
    ui=H.emit_mat("8 Tiny stop",(1.,.012,.006),1.)
    strata=Stonework()
    strata.rod(white,(0,-.0061,-.053),(0,-.00638,-.053),.0072,n=20)
    strata.rod(case,(0,-.00641,-.053),(0,-.0066,-.053),.0063,n=20)
    strata.block(ui,(0,-.0069,-.053),(.0067,.00027,.0067))
    strata.block(ui,(0,-.00692,.055),(.018,.00028,.005))
    strata.block(white,(0,-.0071,.055),(.009,.0002,.0015))
    affix(strata.finish(label+" screen"))


def west_sky():
    # Cold banded sky above the smoke, lit low from the west.
    nt=bpy.context.scene.world.node_tree
    bg=next(n for n in nt.nodes if n.type=="BACKGROUND")
    old=bg.inputs[0].links[0].from_socket
    coords=next(n for n in nt.nodes if n.type=="TEX_COORD")
    stretch=nt.nodes.new("ShaderNodeVectorMath")
    stretch.operation="MULTIPLY"
    stretch.inputs[1].default_value=(1.4,1.4,6.5)
    nt.links.new(coords.outputs["Generated"],stretch.inputs[0])
    noise=nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value=4.1
    noise.inputs["Detail"].default_value=7.8
    noise.inputs["Roughness"].default_value=.625
    noise.inputs["Distortion"].default_value=.21
    nt.links.new(stretch.outputs[0],noise.inputs[0])
    # Only affect the camera background.
    thick=H.ramp_node(nt,noise.outputs[0],[(.25,(.018,.0,.0)),(.444,(.04,.04,.04)),(.726,(.438,.438,.438))])
    amount=H.math_node(nt,"MULTIPLY",thick.outputs[0],nt.nodes.new("ShaderNodeLightPath").outputs["Is Camera Ray"])
    mix=nt.nodes.new("ShaderNodeMixRGB")
    mix.inputs[2].default_value=(.42,.362,.32,1)
    nt.links.new(amount,mix.inputs[0])
    nt.links.new(old,mix.inputs[1])
    nt.links.new(mix.outputs[0],bg.inputs[0])


def river_response():
    # Parked appliances, emergency lamps and a narrow stripe of navigation light.
    # The bridge railing, branches and roofline periodically hide the blue lights.
    iron=L.mat("8 Black iron",(.026,.023,.027),metal=.23)
    red=L.mat("8 Engine red",(.245,.022,.009),rough=.41)
    steel=L.mat("8 Equipment hatch",(.284,.256,.223),metal=.39)
    gold=H.emit_mat("8 Sodium lamp",(1.,.452,.107),2.7)
    crimson=H.emit_mat("8 Tail lamps",(1.,.018,.003),1.88)
    b=Stonework()
    for i in range(11):
        x=-116+i*21.2
        b.rod(iron,(x,-36,-1.6),(x,-36,3.79),.121,.084)
        b.rod(iron,(x,-36,3.75),(x+1.9,-36,4.2),.104,.067)
        b.block(gold,(x+1.91,-36,4.21),(.67,.44,.17))
    for i,x in enumerate((-59.,-39.,8.3,26.6,35.77)):
        blue=H.emit_mat("8 Beacons "+str(i),(.031,.169,1.),2.)
        pulse=L.light("8 Beacon bounce","POINT",(x,-33,1.3),(.014,.139,1.),20.,size=1.,shadow=False)
        for f in range(1,151,2):
            strength=.14+abs(sin(.193*f+1.57*i))**7
            es=H.emit_sock(blue)
            es.default_value=6.8*strength
            es.keyframe_insert("default_value",frame=f)
            pulse.data.energy=243.*strength
            pulse.data.keyframe_insert("energy",frame=f)
        b.block(red,(x,-34.5,.13),(7.32,2.4,2.1))
        b.block(steel,(x-1.01,-34.5,.19),(5.39,2.49,1.46))
        b.block(iron,(x+2.65,-34.5,.56),(1.74,2.56,1.03))
        b.block(blue,(x+2.71,-34.55,1.33),(.52,2.24,.28))
        b.block(crimson,(x-3.57,-35.71,-.42),(.19,.21,.33))
        b.block(gold,(x+3.62,-35.71,-.35),(.18,.18,.21))
        for side in (-1,1):
            b.rod(iron,(x+2.47*side,-35.81,-.91),(x+2.47*side,-33.49,-.91),.513,n=12)
        for j in range(9):
            b.block(iron,(x-1,-35.774,-.49+j*.16),(5.41,.04,.021))
            b.block(steel,(x-2.93+j*.56,-34.5,1.41),(.13,1.2,.1))
        for y in (-1,1):
            b.block(steel,(x-1,-34.5+.52*y,1.5),(5.93,.093,.17))
    b.finish("8 Blue lights on the opposite bank")


def costumes(actors):
    # One operator is seen at arm's length. A weatherproof sleeve runs from
    # shoulder to wrist with a loose elbow and a contrasting repair seam.
    blue=L.mat("8 Felt",(.022,.026,.036),rough=.79)
    orange=L.mat("8 Repair",(.322,.113,.039),rough=.8)
    for name,actor in actors.items():
        if name in ("patient","extra0","extra2","extra3"):
            collar(actor,name)
        if name in ("patient","extra0","extra3","extra6"):
            for surface in actor["meshes"]:
                if len(surface.data.vertices)>1200:
                    sub=surface.modifiers.new("8 Soft shoulder","SUBSURF")
                    sub.levels=sub.render_levels=1
        if name in ("patient","extra3"):
            skin=tube(name+" upper shell",blue,[(0,0,z,r,r*1.11) for z,r in
                [(-.036,.04),(-.021,.067),(.03,.075),(.105,.065),(.146,.073),(.173,.087),
                 (.203,.083),(.22,.075),(.232,.082),(.254,.08),(.275,.072),(.298,.064),(.319,.029)]],16)
            seam=L.cyl(name+" tape",.0731,.008,(0,0,.13),orange,20)
            seam.parent=skin
            skin.rotation_mode="QUATERNION"
            prev=None
            for i,(joint,elbow) in enumerate(zip(actor["bp"]["RightArm"],actor["bp"]["RightForeArm"]),1):
                q=(joint-elbow).to_track_quat("Z","Y")
                if prev and prev.dot(q)<0:
                    q.negate()
                skin.location=elbow
                skin.rotation_quaternion=prev=q
                skin.keyframe_insert("location",frame=i)
                skin.keyframe_insert("rotation_quaternion",frame=i)
        # Restrict fabric tint changes to existing, pre-trimmed costume meshes.
        # Each armature import has a separate material. Do not tint the new cast.
        tint = {"patient": (.094,.117,.18), "extra0": (.61,.24,.128), "extra1": (.206,.339,.29),
                "extra2": (.27,.21,.166), "extra3": (.19,.223,.256), "extra4": (.115,.133,.123),
                "extra5": (.55,.43,.264), "extra6": (.118,.141,.232)}[name]
        seen=set()
        for obj in actor["meshes"]:
            for slot in obj.material_slots:
                m=slot.material
                if not m or m in seen or not m.node_tree:
                    continue
                seen.add(m)
                nt=m.node_tree
                bs=nt.nodes.get("Principled BSDF")
                if bs is None or not bs.inputs["Base Color"].links:
                    continue
                if name in ("patient","extra3"):
                    slot.material=blue
                    continue
                src=bs.inputs["Base Color"].links[0].from_socket
                mx=nt.nodes.new("ShaderNodeMixRGB")
                mx.blend_type="MULTIPLY"
                mx.inputs[0].default_value=.91
                mx.inputs[2].default_value=(*tint,1.)
                nt.links.new(src,mx.inputs[1])
                nt.links.new(mx.outputs[0],bs.inputs["Base Color"])


def collar(actor,name):
    # Narrow overlapping folds with a dropped point at the back of the neck.
    is_dark=name in ("patient","extra3")
    fabric=L.mat("8 Hood" if is_dark else "8 Scarf",
                 (.027,.031,.039) if is_dark else (.118,.074,.053),rough=.89)
    layers=[(-.13,.18),(-.109,.191),(-.082,.187),(-.075,.162),(-.058,.188),
            (-.029,.17),(-.022,.143),(-.02,.162),(.012,.151),(.029,.12),(.021,.077),
            (-.007,.052),(-.058,.06)]
    v,faces=[],[]
    for i,(z,w) in enumerate(layers):
        for j in range(32):
            a=tau*j/32
            r=(w+.011*sin(4*a+i*.3)+.007*cos(5*a-i*.08))
            v.append((r*cos(a),r*sin(a)*.924,z+.015*sin(3*a-.38*i) -.055*max(0,-sin(a))*(1-i/13)))
            if i:
                k=(i-1)*32
                u,t=k+j,k+(j+1)%32
                faces.append((u,t,t+32,u+32))
    hood=H.mesh_from("8 "+name+" collar",v,faces,fabric,smooth=True)
    sub=hood.modifiers.new("8 Fold","SUBSURF")
    sub.render_levels=1
    hood.rotation_euler.z=radians(yaw+180)
    for i,(a,b) in enumerate(zip(actor["bp"]["Head"],actor["bp"]["neck"]),1):
        hood.location=a.lerp(b,.51)-F*.012
        hood.keyframe_insert("location",frame=i)


def patina():
    for name in ("8 limestone","8 parapet edge","8 scarred stone","8 Tree line"):
        m=bpy.data.materials.get(name)
        if m is None:
            continue
        nt=m.node_tree
        bs=nt.nodes.get("Principled BSDF")
        xyz=nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"]
        long=nt.nodes.new("ShaderNodeVectorMath")
        long.operation="MULTIPLY"
        long.inputs[1].default_value=(1.,1.,.35)
        nt.links.new(xyz,long.inputs[0])
        noise=nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Detail"].default_value=6.
        noise.inputs["Scale"].default_value=.84
        noise.inputs["Roughness"].default_value=.79
        nt.links.new(long.outputs[0],noise.inputs[0])
        color=bs.inputs["Base Color"].default_value
        r=H.ramp_node(nt,noise.outputs[0],[(.275,tuple(c*.18 for c in color[:3])),
                                         (.68,tuple(c*1.1 for c in color[:3]))])
        nt.links.new(r.outputs[0],bs.inputs["Base Color"])
        bump=nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value=.48
        bump.inputs["Distance"].default_value=.118
        nt.links.new(noise.outputs[0],bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"],bs.inputs["Normal"])


def satchel(actor):
    # The commuter leaning over the parapet still has a bag on. Follow the
    # actual shoulder line and torso pitch through their attempt to point.
    cloth=L.mat("8 Rucksack",(.047,.042,.043),rough=.79)
    tape=L.mat("8 Webbing",(.019,.018,.017),rough=.754)
    buckle=L.mat("8 Brass pull",(.464,.28,.116),metal=.66,rough=.42)
    edge=L.mat("8 Piping",(.24,.165,.101),rough=.74)
    root=bpy.data.objects.new("8 Bag",None)
    L.col().objects.link(root)
    def padded(size,p,w,mat):
        bag=L.box("8 Soft bag panel",size,p,mat)
        bag.parent=root
        bevel=bag.modifiers.new("8 Padded edges","BEVEL")
        bevel.width=w
        bevel.segments=5
        return bag
    padded((.333,.2,.46),(0,-.185,-.221),.077,cloth)
    padded((.318,.18,.418),(0,-.215,-.221),.072,tape)
    padded((.288,.155,.36),(0,-.243,-.221),.065,cloth)
    padded((.226,.056,.147),(0,-.318,-.301),.027,tape)
    padded((.044,.007,.035),(0,-.324,-.142),.002,edge)
    padded((.017,.012,.054),(.083,-.35,-.255),.005,buckle)
    for side in (-1.,1.):
        strap=tube("8 Shoulder strap",tape,
                   [(x*side,y,z,.019,.029) for x,y,z in
                    [(.081,-.189,-.146),(.09,-.12,-.043),(.117,-.105,.012),(.122,-.014,.063),
                     (.126,.065,.043),(.133,.133,.001),(.152,.15,-.145),(.198,.081,-.33)]])
        strap.parent=root
    root.rotation_mode="QUATERNION"
    bones=actor["bp"]
    for f,(l,r,b) in enumerate(zip(bones["LeftArm"],bones["RightArm"],bones["Spine02"]),1):
        pos=l.lerp(r,.5)
        across=(r-l).normalized()
        up=(pos-b).normalized()
        if up.dot(U)<.55:
            up=U
        forward=up.cross(across).normalized()
        vertical=across.cross(forward)
        root.location=pos
        root.rotation_quaternion=Matrix((across,forward,vertical)).transposed().to_quaternion()
        root.keyframe_insert("location",frame=f)
        root.keyframe_insert("rotation_quaternion",frame=f)


def river_current():
    """Current, cross chop and reflected lights in the low angle below the towers.

    The camera sees the water at a grazing angle. Broad waves move the actual
    surface. Smaller wavelets scatter the reflected light of each source in its
    own sight line. A filtered distant ripple avoids sub-pixel flashes at the quay.
    """
    m,nt,out=H.node_mat("8 Seine after sunset")
    def node(kind):
        return nt.nodes.new("ShaderNode"+kind)
    def op(mode,x,y=None):
        return H.math_node(nt,mode,x,y)
    def mul(a,b):
        return op("MULTIPLY",a,b)
    def add(a,b):
        return op("ADD",a,b)
    def minus(a,b):
        return op("SUBTRACT",a,b)
    def vector(mode,x,y):
        k=node("VectorMath")
        k.operation=mode
        nt.links.new(x,k.inputs[0])
        if isinstance(y,(Vector,tuple)):
            k.inputs[1].default_value=y
        else:
            nt.links.new(y,k.inputs[1])
        return k.outputs["Value" if mode=="DOT_PRODUCT" else "Vector"]
    def tint(amount, color):
        k=node("VectorMath")
        k.operation="SCALE"
        k.inputs[0].default_value=color
        nt.links.new(amount,k.inputs["Scale"])
        return k.outputs[0]
    def pulse(keys):
        k=node("Value").outputs[0]
        for f,value in keys:
            k.default_value=value
            k.keyframe_insert("default_value",frame=f)
        return k
    def positive(x):
        return op("MAXIMUM",0.,x)
    def highlight(x,centre,span):
        d=mul(minus(x,centre),1./span)
        return op("DIVIDE",1.,add(1.,mul(d,d)))

    p=vector("SUBTRACT",node("NewGeometry").outputs["Position"],C)
    depth=op("MAXIMUM",8.,vector("DOT_PRODUCT",p,F))
    across=vector("DOT_PRODUCT",p,R)
    far=op("DIVIDE",1.,depth)
    slope=mul(across,far)
    seconds=H.time_node(nt,1/30)
    def ripple(x,y,u,v,drift):
        uv=node("CombineXYZ")
        nt.links.new(add(x,mul(u,seconds)),uv.inputs[0])
        nt.links.new(add(y,mul(v,seconds)),uv.inputs[1])
        nt.links.new(mul(seconds,drift),uv.inputs[2])
        noise=node("TexNoise")
        noise.inputs["Scale"].default_value=1.
        noise.inputs["Detail"].default_value=2.45
        noise.inputs["Roughness"].default_value=.574
        noise.inputs["Distortion"].default_value=.32
        nt.links.new(uv.outputs[0],noise.inputs[0])
        return minus(noise.outputs[0],.5)
    swell=ripple(mul(across,.16),mul(depth,.425),.32,-.17,.23)
    chop=ripple(mul(across,.426),mul(far,3260.),.68,.64,.42)
    glints=ripple(mul(across,1.46),mul(far,6790.),1.27,-1.09,.67)
    # Two components of the perturbed normal. The broad current bends the
    # reflection columns and wind ripples interrupt them horizontally.
    bank=add(slope,add(mul(swell,.131),mul(chop,.074)))
    mirror=add(chop,add(mul(swell,.38),mul(glints,.646)))
    water=H.ramp_node(nt,add(mirror,.5),[
        (.14,(.002,.005,.012)),(.399,(.005,.011,.021)),(.51,(.011,.018,.033)),
        (.572,(.022,.036,.058)),(.68,(.052,.072,.119)),(.883,(.128,.136,.173))])
    rgb=water.outputs[0]
    catch=positive(minus(mirror,.031))
    scattered=add(.021,add(mul(catch,1.31),mul(11.,mul(catch,catch))))
    def sight(x,y):
        q=Vector((x,y,0))-C
        return q.dot(R)/q.dot(F)

    # Fire over the two ends of the nave. The mast impact sends one last
    # bright broken column into the left reach. Leave dark water between.
    west=highlight(bank,sight(-22.,-7.),.035)
    east=highlight(bank,sight(20.,-4.),.044)
    centre=highlight(bank,sight(5.,-1.),.023)
    accent=pulse([(f,.6+.096*sin(f*.54)+.69*exp(-((f-130)/8.)**2)) for f in range(1,151,2)])
    load=add(mul(west,accent),add(mul(east,.992),mul(centre,.51)))
    load=mul(load,add(.52,mul(far,29.)))
    fire=mul(load,scattered)
    rgb=vector("ADD",rgb,tint(fire,(1.55,.282,.016)))
    pale=positive(minus(fire,.76))
    rgb=vector("ADD",rgb,tint(pale,(.72,.52,.16)))

    # The same timing and positions as the appliances and street lamps.
    blue=0.
    for i,x in enumerate((-59.,-39.,8.3,26.6,35.77)):
        power=pulse([(f,.14+abs(sin(.193*f+1.57*i))**7) for f in range(1,151,2)])
        image=highlight(bank,sight(x+2.71,-34.55),.0082)
        blue=add(blue,mul(image,power))
    gleam=positive(minus(mul(glints,.92),mul(chop,.661)))
    reflect=mul(blue,add(.044,mul(14.,mul(gleam,gleam))))
    rgb=vector("ADD",rgb,tint(reflect,(.053,.34,1.91)))
    sodium=0.
    for j in range(3,9):
        sodium=add(sodium,highlight(bank,sight(-114.09+j*21.2,-36.),.00335))
    rgb=vector("ADD",rgb,tint(mul(sodium,gleam),(1.16,.51,.132)))
    em=node("Emission")
    nt.links.new(rgb,em.inputs[0])
    nt.links.new(em.outputs[0],out.inputs["Surface"])

    # Two crossing wave trains represented by their sine and cosine phases.
    # Advance their phases at every exposure, leaving the ground and quay fixed.
    nx,ny=191,113
    v=[(-109.+i*1.56,-181.+j*1.3,-6.) for j in range(ny) for i in range(nx)]
    faces=[(k,k+1,k+nx+1,k+nx) for j in range(ny-1) for i in range(nx-1) for k in (j*nx+i,)]
    ob=H.mesh_from("8 Spring current",v,faces,m,smooth=True)
    ob.shape_key_add(name="Still water")
    for idx,(kx,ky,h,omega) in enumerate(((.32,1.05,.062,1.54),(-.77,.28,.031,1.09))):
        for j,fun in enumerate((sin,cos)):
            key=ob.shape_key_add(name="Wave %d %d"%(idx,j),from_mix=False)
            key.slider_min=-1.
            key.data.foreach_set("co",[val for x,y,z in v for val in (x,y,z+h*fun(x*kx+y*ky))])
            for f in range(1,151):
                key.value=(cos if not j else sin)(f*omega/30.)
                key.keyframe_insert("value",frame=f)

