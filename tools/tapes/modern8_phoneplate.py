"""Secondary live angle inside the witness phone, for hi_notredame only.

To expose the inset before a new take, pass this file as PLATE_INSPECT in stage8
with a separate PLATES directory. Tile the 150 exposures left to right into the
15 by 10 camera-roll texture. The handset uses the matching frame at all times.
"""
from mathutils import Matrix, Vector
from os import environ


def inspect(scene, actors, n):
    camera = scene.camera
    camera.animation_data_clear()
    camera.data.animation_data_clear()
    camera.data.dof.use_dof = False
    camera.data.sensor_fit = 'VERTICAL'
    camera.data.sensor_height = 36.
    camera.data.lens = 44.
    camera.data.clip_start = 2.4
    scene.render.resolution_x, scene.render.resolution_y = 112, 196
    scene.eevee.taa_render_samples = 2
    scene.eevee.volumetric_tile_size = '2'
    scene.eevee.volumetric_samples = 44
    # Stagger exposure and colour response from the main recording.
    if scene.animation_data:
        scene.animation_data_clear()
    scene.view_settings.exposure = -.61
    device = scene.objects['8 Commuter shell' if environ.get("QUAY_COMMUTER") else '8 Witness shell']
    previous = None
    for f in range(1,n+1):
        scene.frame_set(f)
        mat = device.matrix_world
        camera.location = mat @ Vector((-.025,.0058,.063))
        q = mat.to_quaternion()
        right, up, backward = (q @ v for v in [Vector((1,0,0)),Vector((0,0,1)),Vector((0,-1,0))])
        orient = Matrix((right,up,backward)).transposed().to_quaternion()
        if previous and previous.dot(orient)<0:
            orient.negate()
        previous = orient
        camera.rotation_quaternion = orient
        camera.keyframe_insert("rotation_quaternion",frame=f)
        camera.keyframe_insert("location",frame=f)

