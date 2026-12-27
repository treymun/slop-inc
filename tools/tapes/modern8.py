"""Digital witnesses. Imported only by stage8 after the Blender CLI has loaded the shot."""
from importlib import import_module

FAMILIES = {
    "glass": ("sy_rash","sy_haemophilia"),
    "medicine": ("ab_drug",),
    "clinic": ("ev_cure",),
    "corridor": ("ab_hive","sy_paranoia","sy_seizures","sy_tumours","sy_pulm_fibrosis","sy_diarrhoea"),
}


def _studio(tid):
    for family,names in FAMILIES.items():
        if tid in names:
            return import_module("modern8_"+family)


def prepare(tid, spec):
    if tid == "hi_notredame":
        import tape_scene as T
        import modern8_quay as quay
        T.S.SETS["hi_notredame"] = quay.riverside
        quay.block(spec)
    elif family := _studio(tid):
        family.prepare(tid,spec)


def direct(tid, spec, scene, actors, n):
    if tid == "hi_notredame":
        import modern8_quay as quay
        quay.expose(scene, actors, n)
    elif family := _studio(tid):
        family.direct(tid,spec,scene,actors,n)


def postcast(tid,spec,scene,actors,n):
    for a in actors.values():
        if a["spec"].get("acting",{}).get("standing"):
            from modern8_costume import day_shift
            day_shift(a)
        if a["spec"].get("acting",{}).get("shirt") and a["spec"].get("char")=="office":
            from modern8_costume import office
            office(a)
    if any(a["spec"].get("acting",{}).get("footfall") for a in actors.values()):
        from modern8_costume import shoe_contact
        shoe_contact(scene,actors,n)
    family=_studio(tid)
    if family and hasattr(family,"postcast"):
        family.postcast(tid,spec,scene,actors,n)

