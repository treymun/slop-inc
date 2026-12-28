"""Additional surviving recordings, 8.0. Stage dispatch and slate."""
import importlib

DIRECTORS = {
    "ns_berlin": "morgue8",
    "ns_kitchen": "kitchen8",
    "ns_ward": "ward8",
    "ns_prague": "prague8",
    "ns_relay": "vienna8",
    "ns_phone": "porter8",
    "gr_berth": "case8_gr_berth",
    "ea_window": "case8_ea_window",
    "md_hold": "case8_md_hold",
    "br_claim": "case8_br_claim",
    "ly_gate": "case8_ly_gate",
    "sf_proof": "case8_sf_proof",
    "hb_bag": "case8_hb_bag",
}


# These are visible from the case shelf before the player opens the file.
# Keep late reveals, punched tickets and underlying writing out of previews.
COVERS = {
    "ns_phone": 36, "gr_berth": 31, "ea_window": 1, "md_hold": 45,
    "br_claim": 27, "ly_gate": 235, "sf_proof": 231, "hb_bag": 1,
}


def module(tid):
    return importlib.import_module(DIRECTORS[tid])


def prepare(tid,spec):
    module(tid).prepare(tid,spec)
    if tid in COVERS:
        spec["scan8"]["poster_frame"] = COVERS[tid]


def direct(tid,spec,scene,actors,n):
    module(tid).direct(tid,spec,scene,actors,n)


def postcast(tid,spec,scene,actors,n):
    last=getattr(module(tid),"postcast",None)
    if last:
        last(tid,spec,scene,actors,n)
