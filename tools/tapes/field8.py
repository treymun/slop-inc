"""Slop Inc 8 • field and projection audio.
Original foreground performances, recorded effects and physical models.
Coordinates are one-based on the actual 30 Hz acting timeline, before
print sampling. Deliver stereo at 48 kHz. Mechanical transfer is separate.
"""
import argparse
import json
import math
import wave
import zlib
import functools
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
DIR=ROOT/"art_src/tapes/foley8"
SR=48000
TAU=2.*np.pi


def secs(d):
    return np.arange(round(d*SR))/SR


def gain(db):
    return 10.**(db/20.)


def mono(x):
    return x if x.ndim==1 else x.mean(axis=1)


def scale(x):
    return x/max(.000001,np.max(np.abs(x)))


def band(x,low=0.,high=0.,n=2.):
    if x.ndim>1:
        return np.array([band(ch,low,high,n) for ch in x.T]).T
    f=np.fft.rfftfreq(len(x),1./SR)
    transform=np.fft.rfft(x)
    if high:
        transform*=1./np.sqrt(1.+(f/high)**(2.*n))
    if low:
        transform*=1./np.sqrt(1.+(low/np.maximum(.001,f))**(2.*n))
    return np.fft.irfft(transform,n=len(x))


def edge(x,attack=.008,release=.05):
    p=np.arange(len(x))/SR
    env=np.minimum(np.clip(p/attack,0.,1.),np.clip(p[::-1]/release,0.,1.))
    return x*(env[:,None] if x.ndim==2 else env)


@functools.lru_cache(maxsize=24)
def take(name):
    with wave.open(str(DIR/(name+".wav")),"rb") as src:
        assert src.getframerate()==SR and src.getsampwidth()==2
        y=np.frombuffer(src.readframes(src.getnframes()),"<i2").reshape(-1,src.getnchannels())
        return y.astype(np.float64)/32768.


def speed(x,ratio):
    if ratio==1.:
        return x
    if x.ndim>1:
        return np.array([speed(ch,ratio) for ch in x.T]).T
    idx=np.arange(0.,len(x)-1,ratio)
    return np.interp(idx,np.arange(len(x)),x)


class Stage:
    def __init__(self,slate):
        self.sl=slate
        self.tid=slate["id"]
        self.seed=zlib.crc32((self.tid+slate["source"]).encode())
        self.rng=np.random.default_rng(self.seed)
        self.duration=len(slate["indices"])/slate["rate"]
        self.clock=secs(self.duration)
        self.track=np.zeros((len(self.clock),2))
        self.send=np.zeros(len(self.clock))

    def noise(self,d,lo=66,hi=4200):
        return scale(band(self.rng.normal(size=max(1,round(SR*d))),lo,hi))

    def add(self,f,y,db,pan=0.,send=.36,peak=None):
        # Peak is an optional time offset inside the recording. It places
        # the exact impact on the animation frame and preserves its lead-in.
        start=round(SR*((f-1)/30-(0. if peak is None else peak)))
        off=max(0,-start)
        pos=max(0,start)
        size=min(len(self.clock)-pos,len(y)-off)
        if size<1:
            return
        s=scale(y)[off:off+size]*gain(db)
        if s.ndim==1:
            s=s[:,None].repeat(2,1)
        dry=np.sqrt([1.-pan,1.+pan])
        self.track[pos:pos+size]+=s*dry[None,:]
        self.send[pos:pos+size]+=mono(s)*send

    def fx(self,name,at,db,pan=0.,begin=0.,end=0.,pitch=1.,peak=0.,send=.4,lo=0.,hi=0.,channel=None):
        buf=take(name)[round(begin*SR):round(end*SR) if end else None]
        if channel is not None:
            # Select a single mic on close effects with opposed polarity.
            buf=buf[:,channel]
        if lo or hi:
            buf=band(buf,lo,hi)
        self.add(at,edge(speed(buf,pitch),.003,.028),db,pan,send,peak/pitch)

    def modal(self,at,hz,life,db,pan=0.,hard=1.,modes=(1.,1.68,2.14,3.37),send=.5):
        d=life*1.58
        t=secs(d)
        y=0.
        for i,q in enumerate(modes):
            k=self.rng.uniform(.996,1.004)
            y+=np.sin(t*TAU*hz*q*k)*(1.+i)**(-.64)*np.exp((-4.-1.7*i)*t/life)
        y+=self.noise(d,max(85.,hz*.85),3500+hard*3900)*np.exp(-t*(172.+hz*.054))*hard*4.7
        self.add(at,edge(y,.00057,.04),db,pan,send)

    def scuff(self,at,d,db,pan,lo,hi,attack=.04,send=.24):
        z=self.noise(d,lo,hi)
        t=secs(d)
        z*=.38+.62*np.interp(t,np.arange(0,d+.033,.033),self.rng.uniform(.06,1.,len(np.arange(0,d+.033,.033))))
        self.add(at,edge(z,attack,d*.62),db,pan,send)

    def space(self,tail=.53,early=.017,wet=.57,colour=3900):
        # An off-centre listener. First arrivals reflect the dimensions of
        # the room, then diffuse taps decay into the recording noise floor.
        for i in (0,1):
            t=secs(tail)
            ir=np.zeros_like(t)
            for j,level in enumerate([.73,.40,.39,.24,.26,.33,.18,.21]):
                delay=early*((1.+.39*j)+(.02*i if j%2 else .14*(1-i)))+self.rng.uniform(-.001,.002)
                if delay<tail:
                    ir[round(delay*SR)]=level*(1.-2.*(j%2))
            z=self.noise(tail,99,colour)
            z*=np.exp(-t*6.6/tail)*np.clip((t-early)*52.,0.,1.)
            ir+=z*.74/max(.0001,np.linalg.norm(z))
            ir=band(ir,71,colour)
            n=1<<(len(ir)+len(self.send)-1).bit_length()
            wet_signal=np.fft.irfft(np.fft.rfft(ir,n)*np.fft.rfft(self.send,n),n)
            self.track[:,i]+=wet*wet_signal[:len(self.clock)]

    def finish(self,dest,target=-22.,crest=-4.):
        y=band(self.track,34,16500)
        y=edge(y,.012,.058)
        y*=gain(target)/max(1e-6,np.sqrt((y*y).mean()))
        y=np.tanh(y/.83)*.83
        y*=min(1.,gain(crest)/np.max(np.abs(y)))
        dest.parent.mkdir(parents=True,exist_ok=True)
        with wave.open(str(dest),"wb") as dst:
            dst.setnchannels(2)
            dst.setsampwidth(2)
            dst.setframerate(SR)
            dst.writeframes(np.rint(y*32767).astype("<i2").tobytes())
        print(self.tid,"dBFS peak %.2f, RMS %.2f"%(20*np.log10(np.max(np.abs(y))),20*np.log10(np.sqrt(np.mean(y*y)))),flush=True)


def morgue(m):
    relay=m.tid=="ns_relay"
    t=m.clock
    # A motor at the end of the room is almost out of step with the strip
    # above the drawer. Leave a hole after the second pair of knocks.
    rotor=50.*t+.033*np.sin(TAU*t*.53)
    hum=np.sin(TAU*rotor)+.46*np.sin(TAU*rotor*2.019)+.19*np.sin(TAU*rotor*4.)
    fan=.65*m.noise(m.duration,56,447)+.17*m.noise(m.duration,580,2540)
    mod=np.interp(t,[0.,.88,1.81,4.2,6.28,7.89,8.05,9.76,10.43,11.],
                  [.67,.62,.99,.86,.84,.78,.19,.21,.42,.11])
    m.add(1,hum*mod,-22.,.24,.01)
    m.add(1,fan*mod,-17.,.17,.06)
    m.add(1,m.noise(m.duration,56,144)*(.68+.22*np.sin(.84*t)),-21.,-.25,.26)
    for f,k in ((19,1.),(122,.78),(191,1.13)):
        m.modal(f,1074*k,.21,-28.,.65,.4,(1.,1.89,2.07),.77)
    # Tape operator brushes the keys twice. Later, somebody just outside
    # the room answers at the same interval, this time behind the right ear.
    m.scuff(19,.407,-19.,-.52,450,3200)
    m.fx("strap",24,-25.,-.32,.11,.97,.83,.23,.17)
    m.fx("keychain",32,-22.,-.42,.62,1.38,.76,.16,.41)
    knocks=[(39,-8.,1.,-.35),(47,-10.,1.016,-.51),(241,-16.,.83,.79),(249,-17.,.85,.76)]
    if relay:
        # The reply comes first on the Vienna copy. Foreground brass and
        # the distant response occupy opposite sides of the monitoring head.
        knocks=[(15,-13.,.83,.79),(23,-14.,.85,.76),(39,-10.,1.,-.19),(47,-12.,1.016,-.16)]
    for f,db,k,pan in knocks:
        m.fx("keychain",f,db,pan,2.36 if f in (15,39,241) else 2.82,2.79 if f in (15,39,241) else 3.36,
             k,.223 if f in (15,39,241) else .203,.44 if 30<f<60 else .93,82,11800 if 30<f<60 else 5100)
        m.modal(f,732*k,.33,db-18.,pan,.91,(1.,1.356,2.70,3.71,5.08),.71)
        m.modal(f+.31,1690*k,.21,db-17.,pan,.86,(1.,1.43,2.026),.54)
        m.modal(f,.16*732*k,.26,db-9.,pan,.64,(1.,1.515,5.16),.78)
    m.fx("keychain",54,-24.,-.53,.22,.62,.69,.07)
    m.modal(58,486,.25,-20.,-.15,.43)
    m.fx("inhale",67,-15.,-.29,0.,.94,.93,.24,.46,116,4600)
    m.fx("gown",82,-22.,-.24,.04,2.03,.89,.32)
    m.scuff(86,.73,-17.,-.16,328,2731,.13)
    m.fx("soles",104,-14.,.53,.72,1.32,.79,.33,.65)
    m.modal(106,155,.47,-15.,.22,.8,(1.,1.7,2.79,5.01))
    m.fx("keychain",113,-19.,-.2,4.11,5.2,.68,.2,.44,72,1347)
    m.modal(118,87,.63,-14.,-.05,.49,(1.,1.86,5.21))
    m.fx("wheel",119,-24.,.21,0.,.78,.59,.26,.67,85,4600)
    m.fx("gown",137,-25.,-.17,1.58,3.66,.77,.54,.28)
    m.fx("soles",145,-16.,.41,1.37,2.12,1.18,.45)
    m.fx("soles",166,-22.,.24,2.55,3.22,.91,.17)
    if relay:
        m.fx("spigot",79,-17.,-.55,.47,1.61,.68,.45,.58,56,4240)
        m.modal(79,213,.33,-18.,-.45,.79,(1.,1.85,4.44))
        m.fx("drawer",95,-17.,-.42,0.,1.4,.72,.31,.81,44,2753)
        m.scuff(94,.56,-17.,-.51,151,1428,.12,.78)
        m.fx("inhale",131,-17.,-.63,1.03,3.66,.89,.3,.86,120,3590)
        m.fx("wheel",181,-19.,-.43,.17,1.06,.94,.21,.57,78,2861)
        m.fx("stopper",196,-12.,-.56,.02,.98,.52,.215,.72,55,3120)
        m.modal(196,126.,.83,-12.,-.53,.98,(1.,1.722,2.201,5.72))
        m.modal(199,393.,.31,-24.,-.57,.73)
        m.fx("keychain",201,-23.,-.35,1.53,2.09,.86,.138,.83)
        m.fx("keychain",231,-24.,-.33,.63,1.42,1.11,.18,.43,150,5500)
    else:
        m.fx("inhale",154,-21.,.44,1.03,3.66,.91,.3,.61,165,2200)
    m.modal(186,227,.42,-19.,-.26,.65,(1.,2.3,3.5,6.5))
    m.fx("wheel",188,-24.,-.18,0.,.72,.82,.25,.6)
    for f,a,p in [(200,.77,-.24),(206,.9,.23),(273,.81,-.18),(289,1.01,.21)]:
        m.fx("soles",f,-12.5,p,3.48,4.32,a,.18,.67)
        m.modal(f+.18,82*a,.27,-11.,p,.31,(1.,1.32,3.6),.77)
        m.scuff(f+.31,.19,-22.,p,151,2200,.024)
    m.scuff(222,.33,-25.,.06,470,2540,.061)
    m.modal(229,594,.13,-20.,.11,.67,(1.,2.73))
    m.fx("catch",295,-14.,-.04,.0,.88,.86,.27,.21,78,7410)
    m.fx("strap",309,-15.,-.24,.61,1.68,1.,.18,.03)
    m.fx("land",316,-7.,-.14,.23,1.96,.97,.34,.17,50,4180)
    m.modal(316,72,.26,-7.,-.03,.94,(1.,1.18,4.72),.29)
    m.modal(322,163,.12,-13.,-.18,1.)
    m.scuff(317,.37,-12.,-.28,29,690,.008)
    m.space(.79,.012,.62,3860)


def newsreel(m):
    # These are sounds from the projector box and the archivist's table.
    # The image itself is a silent newsreel.
    m.add(1,m.noise(m.duration,169,771)*.7+m.noise(m.duration,49,113),-25.,.1,.03)
    m.fx("running",1,-15.,-.37,1.37,8.93,.79,.12,.13,64.,2670.)
    m.fx("booth",1,-24.,.32,2.58,9.19,1.023,.024,.31,84.,2230.)
    m.fx("crank",1,-33.,-.46,0.,3.29,1.16,.11,.29,126.,2944.)
    m.fx("crank",115,-34.,-.42,.7,3.18,.94,.13,.29,139.,2237.)
    # The operator switches to his insert on the first upstroke. Each
    # pass of the pen begins and releases on its own exposed frame.
    m.fx("envelope",23,-26.,-.07,.47,1.32,.96,.17,.39,146.,2524.)
    m.modal(31,329,.08,-25.,.04,.8,(1.,1.61,2.2))
    m.fx("writing",31,-22.,-.19,.045,.975,1.08,.01,.23,180.,4650.)
    m.fx("writing",63,-16.,-.06,5.1,6.81,1.121,.014,.16,260.,4920.)
    m.fx("writing",118,-16.,.09,7.07,7.579,1.13,.022,.19,175.,3900.)
    m.scuff(118,.392,-27.,.07,1100,2700,.013,.24)
    m.fx("pen",128,-27.,.067,.972,1.39,1.21,.024,.24,77.,2810.)
    m.fx("bulb",137,-12.,-.54,0.,1.86,1.17,.63,.65)
    m.modal(142,142,.24,-14.,.42,.73,(1.,1.81,3.4),.53)
    m.fx("stamp",142,-11.,.42,4.29,5.17,1.23,.096,.52)
    m.fx("bulb",149,-14.,.41,.15,1.63,.795,.49,.39)
    m.fx("case",149,-19.,.35,.03,.98,.76,.15,.42)
    m.fx("gown",161,-23.,.29,2.31,3.71,.923,.31,.45)
    m.fx("catch",164,-27.,.30,.49,1.69,.64,.21,.45,137,2680)
    m.space(1.31,.026,.76,3800)


def cathedral(m):
    m.fx("sirens",1,-12.,-.19,.54,5.65,1.,.04,.31)
    m.add(1,m.noise(m.duration,188,815)+.47*m.noise(m.duration,54,220),-20.,.27,.10)
    m.fx("strap",17,-24.,-.49,.11,.9,1.2,.21,.07)
    m.fx("soles",42,-21.,.41,1.6,2.27,.83,.21,.37)
    m.scuff(41,.18,-22.,.41,135,2500,.014)
    m.fx("fracture",78,-10.,-.21,0.,3.92,1.13,1.4,.44)
    m.modal(78,104,.718,-14.,.13,1.1,(1.,1.46,4.7,8.86),.84)
    m.fx("crowd",1,-20.,.12,0.,2.71,.93,.08,.23,156,3950)
    m.fx("crowd",94,-16.,-.28,2.78,6.56,.88,.27,.36,274,3350)
    m.fx("crowd",98,-18.,.49,2.95,7.62,1.16,.04,.34,192,4300)
    m.fx("street",94,-22.,.26,0.,.54,.73,.30,.23,145,4961)
    m.fx("catch",99,-18.,-.48,1.11,1.91,.8,.28,.18)
    m.fx("land",118,-14.,-.22,.04,.58,1.28,.18,.04)
    m.fx("roof",141,-10.,-.24,.26,3.33,.92,1.04,.42)
    m.scuff(123,1.07,-16.,.02,41,281,.33)
    m.modal(140,57,1.26,-10.,.03,1.,(1.,1.75,5.71),.59)
    m.space(1.35,.043,.67,2570)


def develop(plate,out=None):
    plate=Path(plate)
    sl=json.loads((plate/("ready.json" if (plate/"ready.json").exists() else "slate.json")).read_text(encoding="utf-8"))
    mix=Stage(sl)
    name=sl["id"]
    film="1919" in sl["source"]
    if (name in ("ns_berlin","ns_relay") or (name=="ab_risen" and sl["frames"]==330)) and not film:
        morgue(mix)
    elif name in ("ns_phone","gr_berth","ea_window","md_hold","br_claim","ly_gate","sf_proof","hb_bag"):
        import case8_sound
        case8_sound.perform(mix)
    elif name=="enclosure":
        import sound_bell8
        sound_bell8.perform(mix)
    elif name=="hi_versailles" and film:
        newsreel(mix)
    elif name=="hi_notredame" and not film:
        cathedral(mix)
    else:
        if film:
            import sound_archive8 as session
        else:
            import sound_modern8 as session
        session.perform(mix)
    dest=Path(out) if out else plate/"field.wav"
    mix.finish(dest)
    return dest


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("plate",nargs="+",type=Path)
    args=parser.parse_args()
    for p in args.plate:
        develop(p)

