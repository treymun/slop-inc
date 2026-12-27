"""Digital witnesses. Imported only by stage8 after the Blender CLI has loaded the shot."""


def prepare(tid, spec):
    if tid == "hi_notredame":
        import tape_scene as T
        import modern8_quay as quay
        T.S.SETS["hi_notredame"] = quay.riverside
        quay.block(spec)


def direct(tid, spec, scene, actors, n):
    if tid == "hi_notredame":
        import modern8_quay as quay
        quay.expose(scene, actors, n)

