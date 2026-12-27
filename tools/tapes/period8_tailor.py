"""Hand-cut period coats for the fictional press pool and correspondence desk."""
from math import sin, cos, pi, sqrt
import bmesh
import bpy
from mathutils import Vector as V
import tape_scene as T

L=T.L


def _cut(a, clerk):
    for o in a['meshes']:
        bm=bmesh.new()
        bm.from_mesh(o.data)
        tr=a['root'].matrix_world.inverted() @ o.matrix_world
        doomed=[]
        for v in bm.verts:
            x,y,z=tr@v.co
            if (.69 if clerk else .835)<z<1.522 and (abs(x)<.29 or z>.932 or x<-.36 and z>.882):
                doomed.append(v)
            elif clerk and x>.32 and .60<z<1:
                doomed.append(v)
        bmesh.ops.delete(bm,geom=doomed,context="VERTS")
        bm.to_mesh(o.data)
        bm.free()


def _cloth(name, rgb, roughness, nap):
    material=L.mat(name,rgb,rough=roughness)
    nt=material.node_tree
    shader=nt.nodes.get("Principled BSDF")
    if not shader or nt.nodes.get("Woollen yarn"):
        return material
    yarn=nt.nodes.new('ShaderNodeTexNoise')
    yarn.name="Woollen yarn"
    yarn.inputs['Scale'].default_value=124
    yarn.inputs['Roughness'].default_value=.68
    bump=nt.nodes.new('ShaderNodeBump')
    bump.inputs["Strength"].default_value=nap
    bump.inputs["Distance"].default_value=.0016
    nt.links.new(yarn.outputs['Fac'],bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'],shader.inputs["Normal"])
    shader.inputs['Sheen Weight'].default_value=.065
    return material


def fit(a,shade,number):
    arm=a['arm']
    clerk=number==1
    lead=number==0
    _cut(a,clerk)
    bright=L.mat('V ivory',(.84,.812,.71),rough=.72)
    silk=L.mat('V tie'+str(number),(.064,.028,.023) if lead else (.019,.024,.03),rough=.34)
    stripe=L.mat('V stripe',(.429,.286,.148),rough=.49)
    base=(.175,.15,.113) if clerk else (.023,.024,.032) if lead else (shade*.98,shade,shade*1.13)
    wool=_cloth('V worsted'+str(number),base,.79,.25)
    lapel_rgb=(.118,.088,.069) if clerk else (.079,.075,.079) if lead else (.054,.047,.038)
    satin=_cloth('V lapel'+str(number),lapel_rgb,.41,.115)
    edge=L.mat("V binding"+str(number),tuple(v*.62 for v in lapel_rgb),rough=.58)
    vest_rgb=(.244,.192,.143) if lead else (.047,.036,.026) if clerk else (.118,.111,.098)
    vest=_cloth("V twill"+str(number),vest_rgb,.72,.19)
    brass=L.mat('V bright',(.78,.47,.21),metal=.7,rough=.28)
    button=L.mat('V horn',(.018,.011,.008),rough=.29)
    local=arm.parent.matrix_world.inverted() @ arm.matrix_world
    def joint(b):
        return local @ arm.data.bones[b].head_local
    def layer(name,material):
        mesh=bpy.data.meshes.new(name)
        obj=bpy.data.objects.new(name,mesh)
        bpy.context.scene.collection.objects.link(obj)
        mesh.materials.append(material)
        obj.parent=arm.parent
        vertices,faces,weights=[],[],[]
        def pt(p,w=None):
            vertices.append(p)
            if not w:
                # Keep the front of the waistcoat taut as the chest folds.
                # Its lapels share the same continuous blend at every height.
                for lower,upper,x,y in [('Hips','Spine02',1.,1.12),('Spine02','Spine01',1.12,1.246),
                                        ('Spine01','Spine',1.246,1.477),('Spine','neck',1.477,1.527)]:
                    if p[2]<y:
                        t=min(1,max(0,(p[2]-x)/(y-x)))
                        w={lower:1.-t,upper:t}
                        break
                else:
                    w={'neck':1.}
            weights.append(w)
            return len(vertices)-1
        def grid(rows,loop=False):
            for r,s in zip(rows,rows[1:]):
                for j in range(0 if loop else 1,len(r)):
                    faces.append((r[j-1],r[j],s[j],s[j-1]))
        def finish(thickness=0):
            mesh.from_pydata(vertices,[],faces)
            mesh.update()
            mesh.polygons.foreach_set('use_smooth',[True]*len(faces))
            groups={}
            for j,w in enumerate(weights):
                for b,f in w.items():
                    if b not in groups:
                        groups[b]=obj.vertex_groups.new(name=b)
                    groups[b].add([j],f,'REPLACE')
            mod=obj.modifiers.new('Tailored','ARMATURE')
            mod.object=arm
            mod.use_deform_preserve_volume=True
            if thickness:
                hem=obj.modifiers.new("Interlining","SOLIDIFY")
                hem.thickness=thickness
                hem.offset=0
                bound=obj.modifiers.new("Pressed edge","BEVEL")
                bound.width=.001
                bound.segments=2
        return pt,grid,finish

    # Elliptical slices. First fit the actual body and coat. The cutaway skirt
    # has a shorter front than back. The clerk wears a longer, squared sack coat.
    rings=[(.765,.206,.022,.158),(.814,.203,.02,.157),(.912,.191,.016,.155),
           (1.022,.172,.013,.142),(1.063,.163,.009,.137),(1.095,.161,.009,.137),
           (1.121,.161,.009,.137),(1.162,.165,.01,.139),(1.218,.172,.014,.142),
           (1.244,.178,.015,.142),(1.29,.187,.016,.144),(1.345,.204,.018,.135),
           (1.389,.211,.021,.112),(1.408,.213,.019,.108),(1.427,.184,.016,.104),
           (1.448,.133,.015,.092),(1.462,.105,.014,.084)]
    def front(x,z,depth=.002):
        for a0,b0 in zip(rings,rings[1:]):
            if z<=b0[0]:
                t=max(0,(z-a0[0])/(b0[0]-a0[0]))
                w,c,r=[u*(1-t)+v*t for u,v in zip(a0[1:],b0[1:])]
                return V((x,c-r*sqrt(max(0.,1.-(x/w)**2))-depth,z))
        return V((x,-.05-depth,z))

    pt,grid,finish=layer('Worsted frock',wool)
    rows=[]
    for z,w,c,r in rings:
        row=[]
        for i in range(64):
            t=pi*i/32
            fold=.0028*cos(t*18+.8*sin(55*z))*min(1,max(0,(1.19-z)*8))
            skirt=min(1,max(0,(.918-z)/.153))**2
            hem=skirt*((.08+.078*cos(t)) if lead else (-.082-.028*cos(t)) if clerk else .054*cos(t))
            row.append(pt(((w+fold)*sin(t),c-(r+fold)*cos(t),z+hem)))
        rows.append(row)
    grid(rows,True)
    # Trim the sleeves independently at the cross-cut. Radial pleats in
    # the elbow seam twist through the bend, clear of the custom pen hand.
    sleeves={}
    for side,sign in [('Left',1),('Right',-1)]:
        aa,ab=side+'Arm',side+'ForeArm'
        a0,a1,a2=joint(aa),joint(ab),joint(side+'Hand')
        rows=[]
        for t,rad,blend in [(-.185,.0001,0),(-.178,.012,0),(-.149,.037,0),(-.105,.053,0),(0,.061,0),(.115,.064,0),
                            (.23,.066,0),(.37,.064,0),(.48,.06,0),(.65,.058,0),(.72,.059,0),
                            (.76,.057,.018),(.81,.061,.07),(.854,.058,.14),(.9,.063,.235),
                            (.94,.061,.33),(1.,.063,.5),(1.055,.056,.65),(1.106,.064,.81),
                            (1.17,.057,.926),(1.22,.061,.98),(1.29,.059,1),(1.435,.056,1),
                            (1.53,.055,1),(1.69,.052,1),(1.855,.049,1),(1.864,.051,1),
                            (1.883,.05,1),(1.884,.026,1)]:
            p=a0.lerp(a1,t) if t<1 else a1.lerp(a2,t-1)
            tangent=(a1-a0).normalized().lerp((a2-a1).normalized(),blend)
            x=tangent.cross(V((0,1,0))).normalized()
            y=tangent.cross(x).normalized()
            sleeves[side]=(a2,tangent,x,y)
            row=[]
            for i in range(28):
                angle=i*pi/14
                wrinkle=max(0,1-abs(1-t)*2.34)
                r=rad*(1.06 if clerk else 1.)+.0032*wrinkle*sin(5*angle+t*12)
                p2=p+(x*cos(angle)+y*sin(angle))*r
                p2+=tangent*(.007*wrinkle*cos(angle*2+3*t))
                cap=min(.24,max(0.,.18-.82*t))
                row.append(pt(p2,{aa:1-blend-cap,ab:blend,'Spine':cap}))
            rows.append(row)
        grid(rows,True)
    finish()

    def patch(sections,depth,roll=0):
        rows=[]
        for z,x0,x1 in sections:
            rows.append([pt(front(x0+(x1-x0)*i/12,z,depth+roll*sin(pi*i/12))) for i in range(13)])
        grid(rows)
    # The shirt, lapels and silk are all cut from explicit panel edges in
    # rest metres. Topology follows the roll line through the entire collar.
    # Carry the upper buttons and cloth on the same smooth torso blend.
    def fold(edges,bow=0.0):
        rows=[]
        for z,x0,y0,x1,y1 in edges:
            row=[]
            for j in range(13):
                u=j/12.
                x=x0+(x1-x0)*u
                y=y0+(y1-y0)*u-bow*sin(pi*u)
                row.append(pt((x,y,z)))
            rows.append(row)
        grid(rows)
    def pair(edges,bow=0.0):
        for s in [1,-1]:
            fold([(z,x0*s,y0,x1*s,y1) for z,x0,y0,x1,y1 in edges],bow)

    def neckband(levels):
        # The neck changes section quickly between 1.48 and 1.51 metres.
        # Above the shoulder seam the collar follows the same neck and
        # head blend as the skin. Return the final lip inside the neck.
        rows=[]
        for z,w,d,centre,k,drop in levels:
            row=[]
            for i in range(64):
                t=i*pi/32
                h=z-drop*max(0,cos(t))**3
                mix=k*min(1,max(.25,(h-1.385)/.11))
                weight={'Spine':1-mix,'neck':mix} if mix<=1 else {'neck':2-mix,'Head':mix-1}
                row.append(pt((w*sin(t),centre-d*cos(t),h),weight))
            rows.append(row)
        grid(rows,True)
    pt,grid,finish=layer('Collar backing',wool)
    neckband([(1.356,.159,.129,.014,0,.04),(1.411,.157,.105,.015,.28,.058),
              (1.46,.129,.094,.016,.54,.071),(1.484,.116,.089,.017,.77,.066),
              (1.499,.087,.074,.015,.99,.052),(1.507,.074,.067,.013,1.14,.048),
              (1.5,.056,.047,.014,.97,.038),(1.453,.063,.044,.015,.46,.02)])
    finish()
    pt,grid,finish=layer('Shirt cut to placket',bright)
    pair([(1.174,0,-.139,.022,-.138),(1.218,0,-.144,.048,-.139),
          (1.26,0,-.15,.069,-.141),(1.327,0,-.144,.077,-.137),
          (1.381,0,-.125,.081,-.12),(1.417,0,-.113,.079,-.097),
          (1.452,0,-.089,.071,-.074),(1.466,0,-.074,.062,-.052)],.005)
    neckband([(1.409,.091,.109,.017,.28,.031),(1.45,.087,.103,.016,.49,.027),
              (1.483,.089,.094,.015,.81,.021),(1.498,.078,.079,.013,1.02,.018),
              (1.505,.068,.066,.012,1.1,.019),(1.498,.054,.043,.012,1.,.018),
              (1.44,.061,.054,.013,.5,.029)])
    for side in sleeves:
        if lead:
            continue
        wrist,tangent,x,y=sleeves[side]
        grid([[pt(wrist+tangent*d+.042*(x*cos(i*pi/12)+y*sin(i*pi/12)),{side+'ForeArm':1})
               for i in range(24)] for d in [-.047,-.004]],True)
    finish(.002)
    pt,grid,finish=layer('Two points',bright)
    # The forward points are square cut at the edges and reach down along
    # each side of the knot. The back of the stand is under the jacket collar.
    pair([(1.36,.045,-.176,.048,-.174),(1.388,.03,-.166,.061,-.146),
          (1.420,.021,-.15,.075,-.126),(1.448,.009,-.13,.08,-.097),
          (1.465,.004,-.107,.077,-.08),(1.482,.024,-.081,.067,-.045),
          (1.495,.045,-.056,.057,-.025)],.007)
    if not clerk:
        patch([(1.263,.115,.152),(1.299,.122,.15),(1.312,.135,.143)],.036)
    finish(.003)
    pt,grid,finish=layer('Satin blade',silk)
    w=.017 if clerk else .027
    pair([(1.186,0,-.154,.012,-.148),(1.25,0,-.162,w,-.151),
          (1.299,0,-.17,w,-.158),(1.34,0,-.171,.017,-.163),
          (1.385,0,-.159,.013,-.151),(1.415,0,-.149,.012,-.144),
          (1.434,0,-.136,.012,-.129)],.002)
    finish(.004)
    pt,grid,finish=layer('Four in hand knot',silk)
    rows=[]
    for z,w,d,y in [(1.414,.008,.003,-.151),(1.421,.015,.012,-.152),
                    (1.44,.022,.018,-.144),(1.458,.027,.018,-.129),
                    (1.471,.024,.012,-.115),(1.478,.006,.001,-.102)]:
        rows.append([pt((w*sin(i*pi/16),y-d*cos(i*pi/16),z)) for i in range(32)])
    grid(rows,True)
    finish()
    if clerk:
        pt,grid,finish=layer('Regimental silk',stripe)
        for z in [1.265,1.294,1.323]:
            grid([[pt((-.013+.026*i/10,-.168-.006*sin(i*pi/10),z+d+.016*i/10))
                   for i in range(11)] for d in [0,.004]])
        finish()
    # Waistcoat, actual open V and a centre overlap. Keep all stitching
    # on the same deformation hierarchy as the garment beneath.
    pt,grid,finish=layer('Waistcoat',vest)
    for s in [-1,1]:
        patch([(.974,.005*s,.061*s),(1.033,-.004*s,.136*s),(1.093,-.004*s,.136*s),
               (1.162,-.005*s,.126*s),(1.215,.004*s,.115*s),(1.251,.031*s,.114*s),
               (1.315,.056*s,.1*s),(1.363,.079*s,.098*s)],.018,.002)
    finish(.004)
    pt,grid,finish=layer('Frock fronts',wool)
    for s in (-1,1):
        patch([(.825,.13*s,.176*s),(.918,.112*s,.166*s),(1.024,.086*s,.149*s),
               (1.066,.062*s,.142*s),(1.155,.042*s,.151*s),(1.21,.053*s,.156*s),
               (1.263,.065*s,.163*s),(1.327,.081*s,.161*s),(1.38,.085*s,.154*s)],.027,.004)
    finish(.005)
    # Structured notch and peak lapels. The outer blade curls away from
    # the breast, its upper and lower portions parted by a real notch.
    pt,grid,finish=layer('Rolled lower lapel',satin)
    toe=.035 if lead else .047
    pair([(1.068,toe,-.16,toe+.003,-.16),(1.133,toe,-.17,.08,-.145),
          (1.213,.044,-.176,.11,-.135),(1.282,.062,-.17,.133,-.118),
          (1.328,.068,-.158,.149,-.107),(1.358,.069,-.148,.144,-.106),
          (1.371,.071,-.139,.105,-.117)],.009)
    finish(.005)
    pt,grid,finish=layer('Jacket collar',satin)
    pair([(1.363,.072,-.142,.095,-.124),(1.394,.066,-.132,.133,-.094),
          (1.421,.066,-.113,.115,-.077),(1.449,.068,-.089,.099,-.049),
          (1.466,.067,-.062,.082,-.03),(1.481,.064,-.041,.073,-.013)],.007)
    finish(.004)
    pt,grid,finish=layer("Bound pockets",edge)
    for s in (-1,1):
        patch([(1.01,.082*s,.146*s),(1.026,.081*s,.144*s)],.038,.004)
    patch([(1.264,.112,.161),(1.276,.113,.162)],.051)
    finish(.002)
    def button_row(center,normal,r,bone=None):
        n=normal.normalized()
        u=n.orthogonal().normalized()
        v=n.cross(u).normalized()
        rows=[]
        for h,radius in [(-.003,r*.88),(0,r),(r*.4,r*.91),(r*.45,r*.51),(r*.27,.0005)]:
            rows.append([pt(center+n*h+(u*cos(i*pi/10)+v*sin(i*pi/10))*radius,bone) for i in range(20)])
        grid(rows,True)

    pt,grid,finish=layer('Horn buttons',brass if clerk else button)
    for z in [1.009,1.056,1.103,1.15,1.197]:
        for x in ([-.022,.022] if clerk else [0.]):
            button_row(front(x,z,.025),V((0,-1,0)),.009)
    for side in sleeves:
        wrist,tangent,x,y=sleeves[side]
        bone=side+'ForeArm'
        rot=(a['mats'][bone][50]@(local@arm.data.bones[bone].matrix_local).inverted()).to_quaternion()
        normal=rot.inverted()@V((-.28,-.85,.62))
        normal=(normal-tangent*normal.dot(tangent)).normalized()
        for j in range(4 if lead else 3):
            p=wrist-tangent*(.047+j*.018)+normal*(.051+.001*j+(.003 if clerk else 0))
            button_row(p,normal,.007,{bone:1})
    finish()

    if lead or clerk:
        pt,grid,finish=layer('Watch fob',brass)
        rows=[]
        for j in range(47):
            t=j/46
            s=-1 if lead else 1
            p=front(s*(.102*t+(.021 if clerk else 0)),1.102-.054*sin(t*pi)-.079*t,.04)
            rows.append([pt(p+V((0,.00225*sin(i*pi/5),.00225*cos(i*pi/5)))) for i in range(10)])
        grid(rows,True)
        if lead:
            button_row(V((.0,-.174,1.318)),V((0,-1,0)),.008)
        finish()

