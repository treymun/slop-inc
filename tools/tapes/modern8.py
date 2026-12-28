"""Digital witnesses. Imported only by stage8 after the Blender CLI has loaded the shot."""
from importlib import import_module

FAMILIES = {
    "hill": ("hi_apophis",),
    "columns": ("hi_luxor",),
    "terrace": ("hi_eclipse",),
    "bowl": ("hi_losangeles",),
    "pitch": ("hi_kickoff",),
    "parade": ("hi_250",),
    "causeway": ("hi_liftoff",),
    "inlet": ("hi_redsky",),
    "dredge": ("hi_suez",),
    "flight": ("hi_mars",),
    "eht": ("hi_blackhole",),
    "last": ("ev_extinction",),
    "sash": ("ev_anarchy",),
    "bridge": ("ev_half_dead",),
    "arena": ("ev_graves",),
    "ministry": ("ev_collapse",),
    "shortwave": ("ev_all_infected",),
    "overflow": ("ev_hospitals",),
    "trial": ("ev_cure_half",),
    "watch": ("ev_first_death",),
    "port": ("ev_research",),
    "flaps": ("ev_lockdown",),
    "baggage": ("ev_spread",),
    "flash": ("ev_discovered",),
    "damp": ("ab_spore",),
    "terminal": ("ab_lab",),
    "coop": ("tx_barn",),
    "store": ("tx_rodent",),
    "apron": ("tx_air",),
    "frost": ("sy_necrosis","ab_cold"),
    "midnight": ("sy_insomnia","sy_fever","tx_insect"),
    "waiting": ("sy_vomiting","sy_sneezing","sy_organ_failure"),
    "office": ("sy_coughing","sy_insanity","sy_internal_haem"),
    "heat": ("ab_heat",),
    "parlour": ("sy_anaemia","sy_hypersens","sy_paralysis"),
    "tumbler": ("tx_water",),
    "breakfast": ("sy_nausea","sy_sweating","sy_haem_shock"),
    "glass": ("sy_rash","sy_haemophilia"),
    "medicine": ("ab_drug",),
    "clinic": ("ev_cure",),
    "observations": ("sy_cysts","sy_pulm_oedema","sy_immune_supp"),
    "inpatient": ("sy_pneumonia","sy_coma","tx_blood"),
    "exam": ("sy_skin_lesions","sy_abscesses","sy_systemic_inf","ab_prion"),
    "corridor": ("ab_hive","sy_paranoia","sy_seizures","sy_tumours","sy_pulm_fibrosis","sy_diarrhoea",
                 "ab_bite","ab_horde"),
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

