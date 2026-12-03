import bpy, sys, os
args = sys.argv[sys.argv.index("--") + 1:]
for path in args:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    print("==", os.path.basename(path), "bones", len(arm.data.bones))
    print("  actions:", [a.name for a in bpy.data.actions])
    for b in list(arm.data.bones)[:60]:
        q = b.matrix_local.to_quaternion()
        print("   ", b.name, "parent", b.parent.name if b.parent else None, "head", tuple(round(v, 3) for v in b.head_local), "q", tuple(round(v, 3) for v in q))
