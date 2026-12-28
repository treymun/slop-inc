"""Restoration on the 30 Hz performance track, before hand and face work."""
from period8_tools import *


def turn(a,n,joins,before=4,after=5,only=None):
    """A closed walking pass can still jump at the repeat. Replace the
    short angular discontinuity with a turn through the surrounding poses.
    Root travel stays on the original, separately accumulated path.
    """
    curves=T.channel_map(a["arm"].animation_data.action)
    handled=set()
    for path,_ in curves:
        if not path.endswith("rotation_quaternion") or path in handled:
            continue
        if only and not any('["'+b+'"]' in path for b in only):
            continue
        handled.add(path)
        channels=[curves.get((path,j)) for j in range(4)]
        if not all(channels):
            continue
        for f0 in joins:
            lo=max(1,f0-before)
            hi=min(n,f0+after)
            if hi<=lo:
                continue
            q,r=[Quaternion(tuple(c.evaluate(i) for c in channels)).normalized()
                 for i in (lo,hi)]
            if q.dot(r)<0:
                r.negate()
            for i in range(lo+1,hi):
                t=(i-lo)/(hi-lo)
                u=.731*t+.269*t*t*(3.-2*t)
                step=q.slerp(r,u)
                for j,c in enumerate(channels):
                    slot=c.keyframe_points.insert(i,step[j],options={"FAST"})
                    slot.interpolation="LINEAR"
        for c in channels:
            c.update()
    a["bp"],a["mats"]=T.sample_bones(a["arm"],n)

