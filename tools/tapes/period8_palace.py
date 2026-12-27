"""Period set dressing. Batch the gilt, joinery and other repeated ornaments by finish."""
import random
from math import pi, sin, cos
import bmesh
import bpy
from mathutils import Matrix as M, Vector as V
import tape_scene as T

L=T.L


def dress(o):
    rng=random.Random(26061919)
    j=Joiner()
    oak=L.mat("Castle doors",(.106,.03,.015),rough=.48)
    gilt=L.mat("V bright",(.78,.47,.21),metal=.7,rough=.28)
    ebony=L.mat("Bronze work",(.172,.094,.044),metal=.57,rough=.29)
    plaster=L.mat("Sash",(.59,.50,.35),rough=.67)
    cloth=L.mat("Rubbed velvet",(.081,.015,.008),rough=.87)
    light=L.mat("Cloud",(.52,.62,.66),emit=(1.,.956,.88),emit_strength=2.1)
    hedge=L.mat("Yew",(.18,.29,.144),emit=(.54,.63,.36),emit_strength=.53)
    trees=[L.mat('Tilleul'+str(k),(.18,.28,.17),emit=(.54,.65,.45),emit_strength=.48+.22*k) for k in range(4)]
    gem=L.mat("Glass drops",(.75,.79,.65),rough=.13,metal=.51,emit=(1.,.87,.7),emit_strength=.35)
    bulb=L.mat("Candle",(.89,.82,.7),emit=(1.,.78,.51),emit_strength=5)
    # Replace a luminous card with deep splayed window jambs, physically
    # modelled mullions and a full row of trees beyond the terrace.
    for ob in list(bpy.context.scene.objects):
        if ob.name.startswith('hall_winlight') and ob.type=='LIGHT':
            # Keep direct window shadows on the principals. Distant bays
            # provide atmospheric fill, conserving Eevee's shadow tiles.
            ob.data.use_shadow=0.<ob.location.y<11.
        if ob.name.startswith(('hall_wall1','hall_arch1')) or (ob.name.startswith('chand') and ob.type=='MESH' and 'chain' not in ob.name):
            ob.hide_render=True
    j.box(light,(16,33,4),(1,105,18))
    j.box(hedge,(9.6,33,1.2),(1,90,2.4))
    j.box(plaster,(5.27,27,.46),(.17,66,.92))
    j.box(plaster,(5.27,27,7.96),(.17,66,2.09))
    j.box(oak,(5.04,27,.95),(.46,66,.15))
    j.box(gilt,(4.84,27,.97),(.042,66,.041))
    for i in range(16):
        y=-6+i*4.3
        j.box(plaster,(5.27,y,3.95),(.18,1.61,6.1))
        for side in [-1,1]:
            j.box(ebony,(5.003,y+side*.361,4.1),(.043,.044,6.2))
            j.box(gilt,(5.003,y+side*.332,4.1),(.046,.018,6.2))
            for k in [-1,0,1]:
                j.box(ebony,(5.008,y+side*(.16+.06*k),4.08),(.021,.021,5.62))
            for z in [1.15,1.26,6.82,6.99]:
                j.box(gilt,(5.014,y,z),(.18,.95,.045))
        if i==15:
            break
        y+=2.15
        for k in [-1,1]:
            j.box(ebony,(5.2,y+k*1.34,3.28),(.23,.09,4.55))
            j.box(ebony,(5.2,y+k*.445,3.57),(.13,.044,5.17))
            j.box(gilt,(5.147,y+k*.44,3.57),(.04,.009,5.17))
        for k in range(9):
            j.box(ebony,(5.2,y,1+k*.569),(.113,2.7,.042 if k!=3 else .105))
        for k in range(16):
            a,b=k*pi/16,(k+1)*pi/16
            p=(5.19,y+1.33*cos(a),5.55+1.33*sin(a))
            q=(5.19,y+1.33*cos(b),5.55+1.33*sin(b))
            j.rod(ebony,p,q,.067)
            if k%2==0:
                j.rod(ebony,(5.2,y,5.55),p,.021)
        j.box(plaster,(5.143,y,1.079),(.44,2.8,.094))
        for post in range(12):
            v=y-1.33+.228*post
            j.rod(plaster,(5.8,v,1.05),(5.8,v,1.57),.047)
            j.add(2,plaster,(5.8,v,1.3),(.083,.083,.119))
    j.box(plaster,(5.8,25,1.66),(.25,68,.123))
    for i in range(29):
        y=-4+i*2.33
        h=rng.uniform(2.5,4.15)
        j.rod(hedge,(9.0,y,0),(9.0,y,h),.098)
        for k in range(26):
            p=(9.15+rng.uniform(-.58,.58),y+rng.uniform(-.91,.91),h+rng.uniform(-.66,.59))
            j.add(1,rng.choice(trees),p,(.64,.43,.61))
    # An enfilade of gilt doors at the end of the gallery.
    for x in [-3.24,0,3.24]:
        for s in [-1,1]:
            j.box(oak,(x+.569*s,59.68,2.62),(1.128,.34,5.24))
            j.rod(gilt,(x+1.28*s,59.31,0),(x+1.28*s,59.31,6.26),.114)
            for z in [1.32,3.91]:
                j.box(gilt,(x+.57*s,59.42,z),(.916,.12,2.24))
                j.box(ebony,(x+.57*s,59.32,z),(.794,.13,2.088))
                j.add(2,gilt,(x+.57*s,59.21,z),(.246,.11,.47))
        for z in [5.39,5.73,6.17]:
            j.box(gilt,(x,59.25,z),(3.04,.38,.14))
        j.add(2,gilt,(x,59.04,6.65),(.48,.19,.76))
    for sign in [-1,1]:
        j.box(cloth,(sign*2.78,24,.002),(1.43,37,.003))
        for d in [-.64,.64]:
            j.box(ebony,(sign*2.78+d,24,.004),(.036,37,.001))
    # Brass and cut-glass baskets. Each sconce has its own drop and flame.
    for y in o['chandeliers']:
        z=o['chand_z']
        j.rod(gilt,(0,y,z-.95),(0,y,z+1.03),.063)
        for r,h in [(.116,-.903),(.262,-.64),(.35,.12),(.26,.58),(.105,.99)]:
            j.add(2,gilt,(0,y,z+h),(r,r,.085))
        for i in range(16):
            a=i*pi/8
            def p(r,h,b=0):
                return (r*cos(a+b),y+r*sin(a+b),z+h)
            for r,h in [(.31,.36),(.61,-.319)]:
                j.rod(gilt,p(r,h),p(r,h,pi/8),.022)
            j.rod(gilt,p(.165,-.28),p(.54,-.462),.027)
            j.rod(gilt,p(.54,-.462),p(.83,-.297),.026)
            j.rod(gilt,p(.83,-.297),p(.901,-.055),.023)
            j.add(2,gilt,p(.901,-.1),(.072,.072,.04))
            j.rod(plaster,p(.901,-.07),p(.901,.206),.032)
            j.add(2,bulb,p(.901,.22),(.04,.04,.082))
            j.add(2,gem,p(.825,-.44),(.058,.058,.131))
            for k in range(8):
                t=k/7
                j.add(1,gem,p(.31+t*.31,.355-.677*t-.13*sin(pi*t)),(.053,.053,.069))
                j.add(1,gem,p(.61-.46*t,-.329-.49*t-.079*sin(pi*t)),(.05,.05,.056))
    j.finish()
    # Keep all foreground figures outside the volume.
    mist=bpy.data.materials.new('Suspended dust')
    mist.use_nodes=True
    nt=mist.node_tree
    nt.nodes.clear()
    output=nt.nodes.new('ShaderNodeOutputMaterial')
    volume=nt.nodes.new('ShaderNodeVolumePrincipled')
    volume.inputs['Density'].default_value=.009
    volume.inputs['Color'].default_value=(.73,.679,.561,1.)
    volume.inputs['Anisotropy'].default_value=.12
    nt.links.new(volume.outputs['Volume'],output.inputs['Volume'])
    L.box('Smoke',(10.4,52,9),(0,34,4.5),mist)



class Joiner:
    def __init__(self):
        self.forms={}
        self.stock={}

    def add(self,key,material,loc,scale,rotation=None):
        if key not in self.forms:
            bm=bmesh.new()
            if key=='cube':
                bmesh.ops.create_cube(bm,size=1.)
            elif key=='prism':
                bmesh.ops.create_cone(bm,cap_ends=True,segments=8,radius1=1.,radius2=1.,depth=1.)
            else:
                bmesh.ops.create_icosphere(bm,subdivisions=key,radius=1.)
            bm.verts.index_update()
            self.forms[key]=([v.co.copy() for v in bm.verts],[[v.index for v in f.verts] for f in bm.faces])
            bm.free()
        verts,faces=self.stock.setdefault(material,([],[]))
        tr=M.Translation(V(loc)) @ (rotation.to_4x4() if rotation else M.Identity(4)) @ M.Diagonal((*scale,1))
        v,f=self.forms[key]
        start=len(verts)
        verts.extend(tr@p for p in v)
        faces.extend(tuple(start+i for i in face) for face in f)

    def box(self,m,p,d):
        self.add('cube',m,p,d)

    def rod(self,m,p,q,r):
        v=V(q)-V(p)
        self.add('prism',m,V(p)+v*.5,(r,r,v.length),v.to_track_quat('Z','Y').to_matrix())

    def finish(self):
        for material,(v,f) in self.stock.items():
            mesh=bpy.data.meshes.new('Carving')
            mesh.from_pydata(v,[],f)
            mesh.materials.append(material)
            mesh.update()
            o=bpy.data.objects.new('Ornament '+material.name,mesh)
            bpy.context.scene.collection.objects.link(o)

