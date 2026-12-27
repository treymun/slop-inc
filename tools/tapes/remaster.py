"""Blender 5.3 • negative generation. Run in background from project root.
blender -b -P tools/tapes/remaster.py -- tools/tapes/tapes.json all
Also run for tapes_hist.json, tapes_1919.json, tapes_hist_1919.json.
The output preserves the animation's 30 Hz source timebase and frame numbers.
"""
import os, sys, time, json, math
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tape_scene as T

FILM = '1919' in T.SPEC_PATH
OUT = Path(os.getenv('NEGATIVES', 'builds/negatives')) / ('film' if FILM else 'vhs')
T.SPEC['eevee'] = {}
T.SPEC.pop('lowpoly',None)
native_texture=T.crunch_texture

def restore(meshes, size=256):
    # Costume recolouring on a crowd creates one separate image per extra.
    # Reserve the largest maps for the close-up portraits.
    images=native_texture(meshes, 768 if 'hist' in T.SPEC_PATH else 2048)
    for mesh in meshes:
        for p in mesh.data.polygons:
            p.use_smooth=True
    for material,tex in images:
        tex.interpolation='Linear'
        bs=material.node_tree.nodes.get('Principled BSDF')
        if bs:
            bs.inputs['Roughness'].default_value=.55
            bs.inputs['Specular IOR Level'].default_value=.32
    return images

T.crunch_texture=restore
T.lowpoly_char=lambda *args:None

def softbox(name, pos, target, power, color, width):
    data=bpy.data.lights.new(name, 'AREA')
    data.energy=power
    data.color=color
    data.shape='DISK'
    data.size=width
    data.use_shadow=False
    light=bpy.data.objects.new(name,data)
    bpy.context.scene.collection.objects.link(light)
    light.location=pos
    light.rotation_euler=(target-pos).to_track_quat('-Z','Y').to_euler()
    return light

def expose(sc,spec,tid,n):
    # Fix the lights in set space. Never chase a moving actor with a camera flash.
    sc.frame_set(max(1,n//2))
    if tid.startswith(('ab_', 'sy_', 'tx_')) and not spec.get('night'):
        lead=bpy.data.objects.get('patient_root')
        arm=next((o for o in sc.objects if o.type=='ARMATURE' and o.parent==lead), None)
        if arm and 'Head' in arm.pose.bones:
            head=arm.matrix_world @ arm.pose.bones['Head'].head
            away=head-sc.camera.matrix_world.translation
            away.z=0
            away.normalize()
            side=Vector((away.y,-away.x,0))
            # Edge separation in institutional interiors. Warm late-afternoon key on the older negative.
            warm=FILM or spec['set'] in ('bedroom','kitchen','hall','bathroom','lounge')
            key=(1,.82,.60) if warm else (.83,.93,1)
            edge=(.65,.79,1) if warm else (.40,.81,1)
            softbox('Book light',head-away*1.35-side*1.14+Vector((0,0,.63)),head,27 if FILM else 18,key,1.5)
            softbox('Kicker',head+away*.93+side*1.23+Vector((0,0,.48)),head,54 if FILM else 45,edge,.72)
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=.7 if not tid.startswith('hi_') else .4
    sc.render.resolution_x=640
    sc.render.resolution_y=480
    sc.render.use_motion_blur=False
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.quality=98
    sc.render.use_persistent_data=True
    sc.eevee.taa_render_samples=int(os.getenv('TAPE_SAMPLES','5'))
    sc.eevee.shadow_ray_count=1
    sc.eevee.shadow_step_count=6
    sc.eevee.use_raytracing=False
    sc.eevee.use_fast_gi=False
    sc.render.filter_size=1.25
    sc.frame_set(1)

def develop(tid,spec):
    folder=OUT/tid
    folder.mkdir(exist_ok=True,parents=True)
    if (folder/'ready.json').exists(): return
    # Scene resets destroy Blender image pointers. Clear the crowd variant cache
    # before any actor can reuse a mask belonging to the previous negative.
    if 'hist_people' in sys.modules:
        sys.modules['hist_people']._MASKS.clear()
    start=time.monotonic()
    # Preserve authored flinches, cut timing and dolly paths, suppress small distracting jitter.
    cs=spec['cam']
    if tid=='sy_insomnia' and not FILM:
        # Cut to the occupied pillow when the sleeper turns, then keep the
        # seated actor in the left third before the whip pan to the clock.
        spec['ir_power']=33
        # The second actor is invisible until frame 81. The original animation
        # ended while hidden, leaving a frozen pose for this entire shot.
        turn=spec['extras'][1]
        turn['clips'][0]['hold']=80
        turn['pos'][2]=.407
        cs['target_keys']=[[0,[.05,1.35,.55]],[2.63,[.05,1.35,.55]],
            [2.66,[.05,1.65,.73]],[4.98,[.17,1.64,.73]],
            [5.04,[-.04,.28,.85]],[6.4,[.12,.2,.87]],[6.85,[1.66,-.08,.93]]]
        cs['lens']=[[0,30],[2.63,30],[2.66,78],[4.98,84],[5.04,25],[6.3,25],[6.8,60]]
    cs['shake']=cs.get('shake',.010)*.51
    cs['rshake']=cs.get('rshake',.025)*.53
    n,energy,events,hs=T.build_tape(tid,spec)
    sc=bpy.context.scene
    expose(sc,spec,tid,n)
    sc.render.filepath=str(folder.resolve())+os.sep
    sc.render.use_file_extension=True
    sc.render.use_overwrite=False
    sc.frame_step=int(os.environ.get('TAPE_STEP',2))
    bpy.ops.render.render(animation=True)
    assert len(list(folder.glob('*.jpg'))) >= math.ceil(n/sc.frame_step), tid
    meta={'id':tid,'source':Path(T.SPEC_PATH).name,'frames':n,'step':sc.frame_step,'fps':T.FPS,'events':events,'head':hs}
    (folder/'ready.json').write_text(json.dumps(meta))
    print('DEVELOPED',tid,n,round(time.monotonic()-start,2),flush=True)

for tid in (sorted(T.SPEC['tapes']) if T.WHICH=='all' else T.WHICH.split(',')):
    try:
        develop(tid,T.SPEC['tapes'][tid])
    except Exception:
        import traceback
        traceback.print_exc()
        print('FAILED',tid,flush=True)
