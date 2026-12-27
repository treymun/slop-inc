"""Additional surviving recordings, 8.0. Stage dispatch and slate."""
import importlib

DIRECTORS = {
    "ns_ward": "ward8",
    "ns_prague": "prague8",
    "ns_relay": "vienna8",
}


def module(tid):
    return importlib.import_module(DIRECTORS[tid])


def prepare(tid,spec):
    module(tid).prepare(tid,spec)


def direct(tid,spec,scene,actors,n):
    module(tid).direct(tid,spec,scene,actors,n)


def postcast(tid,spec,scene,actors,n):
    last=getattr(module(tid),"postcast",None)
    if last:
        last(tid,spec,scene,actors,n)
