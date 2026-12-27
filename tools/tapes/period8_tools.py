"""Small camera, stage and costume tools for period productions. Metres and 30 Hz."""
from math import radians, sin, cos, exp, pi
import bpy
from mathutils import Matrix, Quaternion, Vector as V
import tape_scene as T
from period8 import _bar as rod, _empty as pivot, _curve as rope, _soft as rolled, _pose as pose

L=T.L
value=T._keyed
tau=2*pi


def prop(ob,root=None):
    if root:
        ob.parent=root
    return ob


def box(name,size,loc,mat,root=None,rot=(0,0,0),edge=.0025):
    ob=L.box(name,size,loc,mat,rot=rot)
    if edge:
        rolled(ob,min(min(size)*.48,edge))
    return prop(ob,root)


def skin(name,grid,mat,root=None,loop=False,smooth=True):
    rows,cols=len(grid),len(grid[0])
    faces=[]
    for i in range(1,rows):
        for j in range(cols if loop else cols-1):
            k=(i-1)*cols+j
            h=(i-1)*cols+(j+1)%cols
            faces.append((k,h,h+cols,k+cols))
    me=bpy.data.meshes.new(name)
    me.from_pydata([p for row in grid for p in row],[],faces)
    me.materials.append(mat)
    me.update()
    me.polygons.foreach_set("use_smooth",[smooth]*len(me.polygons))
    obj=bpy.data.objects.new(name,me)
    bpy.context.scene.collection.objects.link(obj)
    return prop(obj,root)


def rings(name,profile,mat,root=None,seg=56,draw=None):
    grid=[]
    for i,(x,y,z) in enumerate(profile):
        row=[]
        for j in range(seg):
            phi=tau*j/seg
            p=(x*cos(phi),y*sin(phi),z)
            row.append(draw(p,phi,i) if draw else p)
        grid.append(row)
    return skin(name,grid,mat,root,True)


def bind(actor,bone,name,origin=(0,0,0)):
    """Locate an object by its rest-space position. Follow the bone after IK."""
    arm=actor['arm']
    b=arm.data.bones[bone]
    scale=arm.matrix_local.to_scale().x
    o=pivot(name,(0,0,0))
    o.parent=arm
    o.parent_type='BONE'
    o.parent_bone=bone
    o.matrix_basis=(Matrix.Translation((0,-b.length,0)) @ b.matrix_local.inverted() @
                    Matrix.Scale(1/scale,4) @ Matrix.Translation(origin))
    return o


def key(o,f,xyz=None,angles=None,scale=None):
    if xyz is not None:
        o.location=xyz
        o.keyframe_insert("location",frame=f)
    if angles is not None:
        o.rotation_euler=[radians(x) for x in angles]
        o.keyframe_insert("rotation_euler",frame=f)
    if scale is not None:
        o.scale=scale if isinstance(scale,(list,tuple,V)) else (scale,)*3
        o.keyframe_insert("scale",frame=f)


def key_power(lamp,keys):
    for f,energy in keys:
        lamp.data.energy=energy
        lamp.data.keyframe_insert("energy",frame=f)
    return lamp


def panel(loc,target,power,size=.9,colour=(1,.9,.76),shadow=True,height=None,label="Sky reflected"):
    ob=L.light(label,"AREA",loc,colour,power,size=size,size_y=height,shadow=shadow)
    ob.rotation_euler=(V(target)-V(loc)).to_track_quat("-Z","Y").to_euler()
    return ob


def focus(src,dst,t):
    return V(src).lerp(V(dst),t)


def damp(f,at,period,decay):
    if f<=at:
        return 0
    return sin((f-at)*tau/period)*exp(-(f-at)/decay)


def operate(scene,n,track,aperture=4.2,shake=.65):
    """track(f) returns camera, sightline, prime, optional roll and focus (distance or point)."""
    c=scene.camera
    c.animation_data_clear()
    c.data.animation_data_clear()
    c.data.dof.use_dof=bool(aperture)
    if aperture:
        c.data.dof.aperture_fstop=aperture
        c.data.dof.aperture_blades=7
    c.rotation_mode='QUATERNION'
    for f in range(1,n+1):
        loc,aim,lens,*opt=track(f)
        roll=opt[0] if opt else 0.
        at=opt[1] if len(opt)>1 else aim
        a,b=V(loc),V(aim)
        distance=(b-a).length
        if shake:
            a+=.004*shake*V((sin(f*.29),sin(f*.06),sin(.134*f)))
            b+=distance*shake*V((.0015*sin(.125*f)+.0007*sin(.437*f),0,.0017*sin(.19*f)-.00037*sin(.41*f)))
            roll+=.078*shake*sin(.087*f)
        c.location=a
        c.rotation_quaternion=(b-a).to_track_quat("-Z","Y") @ Quaternion((0,0,1),radians(roll))
        c.keyframe_insert("location",frame=f)
        c.keyframe_insert("rotation_quaternion",frame=f)
        c.data.lens=lens
        c.data.keyframe_insert("lens",frame=f)
        if aperture:
            c.data.dof.focus_distance=max(.14,at if isinstance(at,(int,float)) else (V(at)-a).length)
            c.data.dof.keyframe_insert("focus_distance",frame=f)


def directions(s,note,cues,**stock):
    s['scan8']=dict(medium='film',note=note,**stock)
    s['sound8']=list(cues)


def actor(s,identity,mood,beats,eyes,blinks=(),**extra):
    s['acting']=dict(identity=identity,expression=mood,beats=beats,gaze=eyes,blink=list(blinks),**extra)


def bend(s,*layers):
    s.setdefault('pose_add',[]).extend(layers)


def layered(name,colour,tint,scale=6,fibre=.006,rough=.7,metal=0.,sheen=0.):
    m=L.mat(name,colour,rough=rough,metal=metal,spec=.25)
    tree=m.node_tree
    if tree.nodes.get("Patch"):
        return m
    new=tree.nodes.new
    link=tree.links.new
    bs=tree.nodes.get("Principled BSDF")
    bs.inputs["Sheen Weight"].default_value=sheen
    p=new("ShaderNodeTexCoord").outputs["Generated"]
    mix=new("ShaderNodeMixRGB")
    mix.name="Patch"
    mix.inputs[1].default_value=(*colour,1.)
    mix.inputs[2].default_value=(*tint,1.)
    for freq,sink,detail in [(scale,mix.inputs[0],4.),(1/fibre,None,1.7)]:
        noise=new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value=freq
        noise.inputs["Detail"].default_value=detail
        noise.inputs["Roughness"].default_value=.68
        link(p,noise.inputs[0])
        if sink is not None:
            link(noise.outputs[0],sink)
            link(mix.outputs[0],bs.inputs["Base Color"])
        else:
            bump=new("ShaderNodeBump")
            bump.inputs["Distance"].default_value=.0014
            bump.inputs["Strength"].default_value=.43
            link(noise.outputs[0],bump.inputs["Height"])
            link(bump.outputs[0],bs.inputs["Normal"])
    return m

