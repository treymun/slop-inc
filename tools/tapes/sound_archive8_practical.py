"""Objects, surfaces and optical joins for the period covering track.

All frame references are one-based on the 30 Hz performance, *including*
the 18 Hz release prints. No backing music or source dialogue is mixed in.
A fixed Stage seed gives the same irregular contacts on every remaster.
"""
import numpy as np

from field8 import SR, TAU, band, edge, gain, mono, scale, secs, speed, take


def pick(m, name, frame, db, pan, mark, before, after, pitch=1., send=.34, low=68, high=5200):
    """Mark is the exact contact in seconds from the head of the source take."""
    start = max(0., mark-before)
    m.fx(name, frame, db, pan, start, mark+after, pitch, mark-start, send, low, high)


def capsule(m, name, frame, db, pan, mark, before, after, pitch=1., send=.34, low=68, high=5200, *, channel):
    """Keep one capsule when the two sides of a close take fight in mono.
    The pan and room are still calculated from the camera's position.
    """
    start=max(0.,mark-before)
    sound=take(name)[round(start*SR):round((mark+after)*SR),channel]
    body=band(sound,low,high)
    m.add(frame,edge(speed(body,pitch),.003,.028),db,pan,send,(mark-start)/pitch)


def level(t, points):
    f, db = np.asarray(points).T
    return gain(np.interp(t, (f-1)/30., db))


def grain(m, axis, spacing, depth=1.):
    t = np.arange(0., axis[-1]+spacing*1.2, spacing)
    return np.interp(axis, t, m.rng.uniform(1-depth, 1., size=len(t)))


def booth(m, db, speed_ratio, pan, joins=(), *, width=2550, focus=None, lamp=None):
    """Offset rattling supply spool. Transfer adds its own properly timed gate."""
    start = m.rng.uniform(.78, max(.79, 10.75-m.duration*speed_ratio))
    stop = start+m.duration*speed_ratio+.01
    sound = mono(take("running"))[round(SR*start):round(SR*stop)]
    sound = speed(sound, speed_ratio)[:len(m.clock)]
    sound = band(sound, 96, width, 3.)
    curve = level(m.clock, focus) if focus else np.ones_like(m.clock)
    m.add(1, edge(sound*curve[:len(sound)], .03, .065), db, pan, .055)
    if lamp is not None:
        pick(m, "booth", 1, lamp, -.73*pan, .44, 0., 8.7, .898, .04, 64, 880)
    for frame, loudness in joins:
        # Crimp in the strip. Splice flickers are not automatically gunshots!
        noise = m.noise(.025, 164, 6090)
        t = secs(.025)
        pop = noise*np.exp(-235*t)+.24*np.exp(-118*t)*np.sin(TAU*326*t)
        m.add(frame, edge(pop,.0005,.004), loudness, pan*.60, .09)
        if loudness > -24:
            m.scuff(frame+.58,.061,loudness-6,pan,.5*width,6700,.002,.09)


def air(m, db, pan, pressure, *, bass=48, top=428, wash=1880, send=.14):
    """Wind pressure and more distant diffusion vary separately."""
    t=m.clock
    levels=level(t, pressure)
    gust=m.noise(m.duration,bass,top)*grain(m,t,.43,.43)
    leaves=m.noise(m.duration,top*.76,wash)*grain(m,t,.135,.61)
    m.add(1,edge(gust*levels,.036,.081),db,pan,send)
    m.add(1,edge(leaves*levels**1.4,.041,.094),db-8.8,-pan*.48,send*.9)


# Resonance frequencies, approximate decay times and weights. Short, broad
# impacts on board and earth. Longer partials on thin metal and china.
SURFACES={
    "plank": ((95,.31,1),(144,.21,.88),(206,.12,.52),(417,.14,.46),(736,.088,.28),(1830,.046,.18)),
    "frame": ((183,.24,.8),(279,.19,1),(477,.19,.49),(764,.102,.24),(1940,.066,.17),(2942,.079,.18)),
    "panel": ((75,.43,1),(116,.35,.82),(180,.18,.8),(321,.28,.37),(430,.15,.41),(921,.115,.26)),
    "rail": ((271,.52,.85),(607,.53,1),(893,.21,.48),(1437,.42,.24),(2411,.22,.42),(3794,.092,.24)),
    "brass": ((596,.15,.63),(1130,.24,1),(1879,.12,.41),(2781,.21,.21),(3738,.18,.27),(5189,.16,.23)),
    "tin": ((349,.45,.63),(704,.38,1),(855,.23,.54),(1712,.36,.62),(2257,.24,.41),(4193,.127,.28)),
    "glaze": ((782,.39,.4),(1384,.83,1),(1552,.62,.6),(2870,.45,.29),(4172,.25,.3),(5388,.17,.13)),
    "stone": ((256,.071,.44),(428,.092,.61),(913,.048,.9),(1427,.085,.7),(2399,.068,.5),(3262,.046,.72)),
    "sole": ((73,.17,1),(135,.12,.9),(212,.079,.47),(387,.069,.4),(578,.042,.32),(1123,.035,.36)),
    "heel": ((104,.12,.83),(230,.18,1),(388,.097,.74),(608,.093,.54),(1441,.049,.46),(2750,.038,.21)),
    "click": ((518,.048,.53),(938,.038,1),(1362,.033,.54),(2261,.027,.47),(3295,.034,.32)),
    "hide": ((169,.101,.95),(336,.079,.46),(492,.048,.59),(753,.054,.43),(1392,.032,.49))
}


def hit(m, f, surface, db, pan=0., k=1., *, damp=1., sharp=.58, send=.29):
    parts=SURFACES[surface]
    life=max(s for _,s,_ in parts)*damp
    t=secs(life)
    y=np.zeros_like(t)
    for hz,rel,amount in parts:
        j=m.rng.uniform(.986,1.014)
        y+=np.sin(TAU*hz*k*j*t)*np.exp((-5./(rel*damp))*t)*amount*m.rng.uniform(.62,1.12)
    # Fast initial displacement and mildly delayed rasp from the join.
    high=min(11000.,(1260.+6460.*sharp)*min(1.4,k))
    rough=m.noise(life,62,high)
    y+=rough*np.exp(-t*(134.+38.*sharp))*sharp*3.1
    y*=.81+.19*grain(m,t,.004)
    m.add(f,edge(y,.00042,.006),db,pan,send)


def spill(m, f, seconds, count, db, pan, lo, hi, *, width=.16, send=.27, peak=.07,
          material="grit"):
    """Unevenly sized bodies hit and settle. No metronome or tiled samples."""
    size=round(seconds*SR)
    sides=np.zeros((size,2))
    for i in range(count):
        q=m.rng.beta(1.04+peak*3.1,3.1)
        pos=int(q*size)
        freq=m.rng.uniform(lo,hi)
        k=m.rng.uniform(.81,1.12)
        length=min(round(SR*m.rng.uniform(.007,.049)*k),size-pos)
        if length<8:continue
        t=np.arange(length)/SR
        if material=="water":
            wave=np.sin(TAU*freq*(1.+2.4*t)*t)+.29*np.sin(TAU*2.26*freq*t)
            r=.25
        elif material=="chips":
            wave=np.sin(TAU*freq*t)+.86*np.sin(TAU*1.73*freq*t)+.31*np.sin(TAU*2.94*freq*t)
            r=.48
        else:
            wave=np.sin(TAU*freq*t)*.61+.38*np.sin(TAU*1.29*freq*t)
            r=.72
        wave+=m.rng.standard_normal(length)*r
        wave*=np.exp(-t*SR/length*6.1)*np.minimum(1.,t*4100.)
        wave*=m.rng.uniform(.16,1.)*(1.-q*.76)
        loc=m.rng.uniform(-width,width)
        sides[pos:pos+length]+=wave[:,None]*np.sqrt([1.-loc,1.+loc])
    sides=band(sides,max(25,lo*.4),min(9600,hi*2.26))
    m.add(f,edge(sides,.0018,.034),db,pan,send)


def cloth(m, f, duration, db, pan, kind="wool", *, send=.19, fold=.3):
    """Pressure in a sleeve or canvas. Peak of the fold rather than its start."""
    low,body,top,weight={
        "wool": (126,804,2860,.36), "twill": (112,1370,4270,.54),
        "canvas": (93,548,2516,.44), "linen": (222,1460,5080,.69),
        "leather": (114,484,2455,.30), "sand": (240,1028,4630,.53),
        "hemp": (106,796,3620,.34)
    }[kind]
    t=secs(duration)
    noise=m.noise(duration,low,body)
    noise+=weight*m.noise(duration,body*.86,top)
    u=t/duration
    pressure=np.interp(u,[0.,fold*.31,fold,.63+.28*fold,.975,1.],[0.,.22,1.,.24,.052,0.])
    vib=grain(m,t,.008,.62)*grain(m,t,.065,.88)
    y=noise*pressure*vib
    m.add(f,edge(y,.003,.013),db,pan,send,fold*duration)


def step(m, f, db, pan, k=1., surface="plank", *, depth=.28, sole=0, toe=.062):
    """Heel, weight, then slide off the ball of one boot. Toe in seconds."""
    wet=surface=="wet"
    base={"wet":"plank","soil":"sole","wood":"plank","cobbles":"heel"}.get(surface,surface)
    heel=(.17,1.055,1.845,2.73,3.655,4.545)[sole%6]
    pick(m,"soles",f,db-2.6,pan,heel,.116,.266,k,depth,55,1650 if wet else 2890)
    hit(m,f,base,db,pan,k,sharp=.38 if wet else .52,send=depth)
    hit(m,f+toe*30.,"sole",db-3.5,pan,k*.744,damp=1.1,sharp=.16,send=depth*.8)
    if surface=="soil":
        spill(m,f-.49,.262,65,db-5.6,pan,311,2140,peak=.156,send=depth)
    elif wet:
        spill(m,f-.16,.19,19,db-6.7,pan,504,1875,peak=.04,send=depth,material="water")
    else:
        cloth(m,f-.31,.116,db-9.,pan,"sand",send=.24,fold=.59)


def droplet(m, f, db, pan, k=1., *, send=.31, deep=.23):
    """A short wet tick with an upward-moving air pocket underneath."""
    t=secs(.105)
    y=np.sin(TAU*(629.+2230*t)*k*t)*np.exp(-t*84.)*deep
    y+=np.sin(TAU*(2030.+5400*t)*k*t)*np.exp(-t*186.)*.4
    y+=m.noise(.105,301,5600)*np.exp(-t*273.)
    m.add(f,edge(y,.00045,.009),db,pan,send)


def creak(m,f,duration,db,pan,low,high,*,grain_rate=.021,send=.36,colour=2270):
    """Uneven stick-slip releases under a gradually changing load."""
    t=secs(duration)
    hz=low+(high-low)*(t/duration)
    hz*=.91+.14*grain(m,t,.045)
    pulses=np.zeros_like(t)
    off=0
    while off+30<len(t):
        size=min(len(t)-off,int(SR*.049))
        x=np.arange(size)/SR
        hz1=hz[off]*m.rng.uniform(.953,1.046)
        resp=np.sin(TAU*x*hz1)+.71*np.sin(TAU*x*1.42*hz1)+.32*np.sin(TAU*x*3.85*hz1)
        pulses[off:off+size]+=resp*np.exp(-168.*x)*m.rng.uniform(.2,1.1)
        off+=max(12,int(m.rng.uniform(.32,1.63)*grain_rate*SR))
    y=pulses+.64*m.noise(duration,75,colour)
    y=band(y,71,colour)*grain(m,t,.032)
    m.add(f,edge(y,duration*.18,duration*.46),db,pan,send)


def spray(m,db,pan,pressure,rate,pitch=1.,*,send=.2):
    """Raindrops on loose screens and sheets of standing water."""
    dur=m.duration
    t=m.clock
    dyn=level(t,pressure)
    n=m.noise(dur,382,3256)
    n+=.47*m.noise(dur,5500,7140)
    y=np.zeros((len(t),2))
    for i in range(int(rate*dur)):
        start=int(m.rng.integers(len(t)))
        if m.rng.uniform() > .32+.68*dyn[start]:
            continue
        k=m.rng.uniform(.52,1.41)*pitch
        size=min(len(t)-start,int(SR*m.rng.uniform(.018,.057)))
        u=np.arange(size)/SR
        a=m.rng.uniform(.15,.86)*m.rng.uniform(.24,1.)
        cell=np.sin(TAU*804*k*(1.+u*2.05)*u)+.36*np.sin(TAU*2731*k*u)
        cell+=m.rng.normal(0.,1.,size)*np.exp(-81*u)
        loc=m.rng.uniform(-.85,.85)
        y[start:start+size]+=cell[:,None]*np.sqrt([1.-loc,1.+loc])*a*np.exp(-235.*u)[:,None]
    m.add(1, edge(dyn*n*grain(m,t,.16,.38),.041,.06),db,pan,send)
    m.add(1, edge(band(y,280,5500)*dyn[:,None],.019,.047),db+1.9,-.31*pan,send)


def grit(m,f,duration,db,pan,k=1.,*,send=.28):
    cloth(m,f+duration*6,duration,db,pan,"sand",send=send,fold=.20)
    spill(m,f,duration*.81,round(duration*315),db-1.5,pan,148*k,2756*k,peak=.35,send=send)
    spill(m,f+.7,duration*1.19,round(duration*42),db-5.,pan*.96,212*k,1095*k,peak=.48,send=send,material="chips")


def string(m, frame, seconds, db, pan, pitch, bend, *, send=.37):
    """Rasp and cantilever rebound at a cable, with a fast pitch settle."""
    t=secs(seconds)
    curve=pitch+bend*np.exp(-21*t)+.8*np.sin(t*8.06)
    partial=TAU*np.cumsum(curve)/SR
    wire=np.sin(partial)*.72+np.sin(2.018*partial)*np.exp(-t*5.3)*.44
    wire+=np.sin(3.117*partial)*np.exp(-9.3*t)*.41+np.sin(4.21*partial)*np.exp(-13*t)*.34
    wire+=m.noise(seconds,pitch,2441)*np.exp(-t*78)*2.
    env=np.exp(-t*4.46/seconds)
    m.add(frame,edge(wire*env,.0007,.021),db,pan,send)


def draught(m, f,duration,db,pan,open_hz,shut_hz,*,drag=.54,send=.2):
    """Unvoiced air filtered by a throat, scarf, bottle lip or pinched gap."""
    t=secs(duration)
    p=np.clip(t/(duration*drag),0,1)
    rough=m.noise(duration,210,3884)
    total=np.zeros_like(t)
    for hz,a in [(open_hz,1-p),(shut_hz,p)]:
        y=band(rough,hz*.7,hz*1.35,n=5)
        total+=(scale(y)+.28*scale(band(rough,hz*1.8,hz*2.37,n=4)))*a
    total*=grain(m,t,.014,.43)*grain(m,t,.093,.39)
    m.add(f,edge(total,.018+.041*drag,duration*.62),db,pan,send)


def knockdown(m,f,db,pan,seconds=1.62,*,send=.49):
    """Distant pressure front, high grit and slower return from the walls."""
    t=secs(seconds)
    wave=m.noise(seconds,52,238)*np.exp(-4.6*t/seconds)
    wave+=m.noise(seconds,131,561)*.59*np.exp(-14.*t)
    wave+=.5*m.noise(seconds,260,1530)*np.exp(-44.*t)
    wave+=.53*np.sin(TAU*(76.-67.*t)*t)*np.exp(-21*t)
    m.add(f,edge(wave,.002,.022),db,pan,send)
    t=secs(seconds*.87)
    echo=m.noise(seconds*.87,39,143)*np.exp(-2.43*t/seconds)
    echo*=grain(m,t,.083,.55)
    m.add(f+3.75,edge(echo,.092,.26),db-4.5,-pan*.57,send*.55)


def hall(m,f,duration,db,pan,start,*,pickup="coatqueue",tone=1.,send=.51,bounds=(158,2220),focus=None,rise=.186,fall=.383):
    """A single cut from a recorded location. Envelope keys in absolute frames."""
    a=round(start*SR)
    b=a+round(duration*tone*SR)+2
    y=mono(speed(take(pickup)[a:b],tone))[:round(duration*SR)]
    y=band(y,bounds[0],bounds[1],n=3.)
    t=np.arange(len(y))/SR+(f-1)/30.
    if focus:
        y*=level(t,focus)
    m.add(f,edge(y,rise,fall),db,pan,send)


def paper(m,frame,db,pan,pitch=1.,*,fold=0,send=.26):
    marker=(1.455,1.9,3.325,.762)[fold%4]
    pick(m,"envelope",frame,db,pan,marker,.186,.237,pitch,send,260,6540)
    t=secs(.204)
    flutter=m.noise(.204,365,4526)*grain(m,t,.003)
    env=np.exp(-19*t)*(np.abs(np.sin(t*143.))**6)
    m.add(frame+.41,edge(flutter*env,.002,.035),db-6.,pan,send)


def street(m,frame,span,db,pan,speed_ratio=1.,*,send=.57):
    """Uneven wheels on setts, with a loose side pin. No engine."""
    t=secs(span)
    x=frame
    i=0
    while (x-frame)/30.<span:
        distance=abs((x-frame)/30./span-.43)
        k=m.rng.uniform(.89,1.15)
        now=pan+(.4*(x-frame)/(span*30.)-.2)
        hit(m,x,"heel",db-8.*distance,now,k*.633,damp=.75,sharp=.31,send=send)
        if i%3 in (0,1):
            hit(m,x+.82,"sole",db-8.*distance-5,now,k*.901,damp=.67,sharp=.47,send=send)
        if i%6==0:
            pick(m,"chain",x+.26,db-7.,now,3.155,.086,.18,k*1.09,send,143,1470)
        x+=m.rng.uniform(2.63,4.59)/speed_ratio
        i+=1
    y=m.noise(span,56,323)*grain(m,t,.066,.6)
    m.add(frame,edge(y,span*.27,span*.54),db+1.,pan,send)


def arc(m,frame,duration,db,pan,low,high,density,*,send=.22,shade=.64):
    """A short contact discharge, crackle from coal, a wick or bad reception."""
    n=round(duration*SR)
    pulses=np.zeros(n)
    count=max(1,int(duration*density))
    pos=m.rng.integers(0,n,count)
    pulses[pos]=m.rng.normal(size=count)*m.rng.uniform(.18,1.,count)
    kernel=secs(.016)
    ring=m.noise(.016,low,high)*np.exp(-kernel*m.rng.uniform(360,792))
    ring[0]=.64
    y=np.convolve(pulses,ring,mode='full')[:n]
    y=band(y,low,high)
    m.add(frame,edge(y,min(.018,duration*.08),duration*shade),db,pan,send)


def fly(m, path, pitch=212., *, send=.071):
    """A short pass near the camera. Path keys are frame, azimuth, dB, rate.
    Body orientation colours the quieter upper partials independently.
    """
    marks,az,db,rates=np.asarray(path,dtype='float64').T
    f=marks[0]
    dur=(marks[-1]-f)/30.
    t=secs(dur)
    x=t*30.+f
    beating=np.interp(x,marks,rates)
    beating*=1.+.037*np.sin(29.7*t)+.016*np.cos(76.9*t)
    phase=TAU*np.cumsum(beating*pitch)/SR
    tilt=.79+.18*np.sin(18.6*t+.1)
    y=m.noise(dur,263,3159)*.18
    for k,amplitude in [(1,.09),(2,.4),(3,.62),(4,.69),(5,.47),(6,.36),(7,.19),(8,.16),(11,.06),(13,.06)]:
        y+=amplitude*np.sin(k*phase+m.rng.random()*TAU)*tilt**(.342*k)
    speed_curve=grain(m,t,.015,.39)*grain(m,t,.052,.51)
    loc=np.interp(x,marks,az)
    y*=speed_curve*gain(np.interp(x,marks,db))
    stereo=y[:,None]*np.sqrt(np.stack((1-loc,1+loc),axis=1))
    m.add(f,edge(stereo,.091,.147),max(db),0.,send)
