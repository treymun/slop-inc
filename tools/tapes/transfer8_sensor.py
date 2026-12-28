"""Individual camera electronics and collection-specific signal faults."""
import datetime as dt
from functools import lru_cache
import cv2 as cv
import numpy as np

MONTHS='JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split()


@lru_cache(128)
def calendar(date,time):
    mo,day,year=date.split()
    hhmmss,period=time.upper().split()
    hh,mi,ss=map(int,hhmmss.split(':'))
    return dt.datetime(int(year),MONTHS.index(mo)+1,int(day),hh%12+12*(period=='PM'),mi,ss)


def time_of_day(v,frame,count=0):
    stamp=calendar(v.get('date','MAR 14 1997'),v.get('time','9:00:00 AM'))
    if count and v.get('mode')=='coma':
        # One short visit per shot. Keep the tape counter running across
        # visits while the date skips days as it did in the original.
        visit=min(3,frame*4//count)
        # The family arrives before dawn, in daylight rain, after
        # closing time and at the beginning of the last morning round.
        visit_clock=((stamp.hour,stamp.minute,stamp.second),(11,43,52),(21,56,14),(5,37,19))
        h,m,s=visit_clock[visit]
        return stamp.replace(hour=h,minute=m,second=s)+dt.timedelta(
            days=(0,7,19,41)[visit],seconds=(frame-visit*count//4)//30)
    # The slate calls the first exposed field 1. The converter starts at 0.
    cuts=sum(int(jump) for f,jump in v.get('cuts',[]) if frame+1>=int(f))
    return stamp+dt.timedelta(seconds=frame//30+cuts)


def camera_cast(tape,frame,cfg):
    if tape.night:
        return frame
    origin=cfg.get('origin')
    if not origin:
        return frame
    # Locked sensor balance. Tungsten living rooms retain warmth while
    # green fluorescent practicals give cold stores a colder negative.
    bgr={'home':(.941,.992,1.041),'bedside':(.98,1.,1.013),
         'kitchen':(.941,1.005,1.026),'mirror':(.963,1.,1.016),
         'ward':(1.012,1.018,.973),'corridor':(1.008,1.021,.978),
         'office':(.997,1.012,.99),'loft':(.964,1.012,1.023),
         'cold':(1.041,1.011,.943),'terminal':(1.012,1.004,.974)}
    if origin in bgr:
        cv.multiply(frame,bgr[origin],dst=frame)
    return frame


def restart(y,cfg,f,t,rng):
    # Short loss of control track after a physical camera stop. Static
    # marks move only within the bottom of the field, below the imprint.
    times=cfg.get('restarts')
    if not times:return
    since=min((t-a for a in times if t+.000001>=a),default=5.)
    if since<.17:
        off=1.-since/.17
        dst=y[-44:-9]
        roll=np.roll(dst,round(17.*off),axis=1)
        dust=rng.integers(11,208,dst.shape,np.uint8)
        cv.addWeighted(roll,1.-.31*off,dust,.31*off,0.,dst)


def surveillance(image,state,f):
    if not state.v.get('clock',True) or 'date' not in state.v:return
    stamp=time_of_day(state.v,f,state.meta['frames'])
    # Only source clocks appear here. Event clocks are left to the player.
    text=stamp.strftime('%Y-%m-%d   %H:%M:%S')
    for width,value in [(4,11),(1,234)]:
        cv.putText(image,text,(42,97),cv.FONT_HERSHEY_DUPLEX,.76,(value,)*3,width,cv.LINE_AA)


def packets(image,state,f,t):
    # Small predictive islands linger two or three frames after one
    # physical event. A stalled digital picture must never replace an
    # entire exposure or hide a hand in the centre of the composition.
    cfg=state.cfg
    if state.past is None:return
    start=cfg.get('packet_at',-20)
    if -.0001<=t-start<.15:
        seed=cfg['seed']
        if state.medium=='stream':
            anchor=(6 if seed%2==0 else 37,7+seed%10)
            pattern=[(0,0,9),(4,1,11),(2,2,4),(7,3,3)]
        elif state.medium=='cctv':
            anchor=(2 if seed%2==0 else 39,14+seed%14)
            pattern=[(0,0,6),(2,1,9),(-1,2,6)]
        else:
            anchor=(1 if seed%2==0 else 42,8+seed%26)
            pattern=[(0,0,5),(1,1,6)]
        for dx,dy,length in pattern:
            x,y=(anchor[0]+dx)*16,(anchor[1]+dy)*16
            src=state.past[y:y+16,x:x+length*16]
            image[y:y+16,x:x+length*16]=(src//16)*16
    if state.medium=='cctv':
        # A fixed camera's coarse, low-bit-depth codec leaves a moving
        # edge briefly visible. Keep every actual acting frame present.
        cv.addWeighted(image,.907,state.past,.093,0.,image)
        if cfg.get('loss_at') is not None and t>=cfg['loss_at']:
            cv.convertScaleAbs(image,dst=image,alpha=max(.065,1.-(t-cfg['loss_at'])*2.8))

