"""The stores. Ration tins and the smaller inhabitants of the dugouts."""
import numpy as np
from field8 import SR, TAU, secs, edge
import sound_archive8_practical as p


def spin(m, frame, stop, db, pan, drift, size=1., send=.31):
    """An enamel cup strikes on its rim, loses energy, rattles flat.
    Acceleration of the contact point is distinct from pitch of the tin.
    There is a dent on one side. The seam hits that side a little harder.
    """
    duration=(stop-frame)/30.
    p.pick(m,"tins",frame,db-1.,pan,.595,.132,.258,.856*size,send)
    p.hit(m,frame,"plank",db-3.,pan,.963,damp=.72,sharp=.42,send=send)
    p.hit(m,frame,"tin",db-3.,pan,size*.93,damp=1.31,sharp=.61,send=send)
    t=secs(duration)
    phase=t/duration
    # Rainwater on the cup keeps it sliding through the first rebound.
    center=np.clip((pan+drift*phase)+.11*np.sin(phase*4.*TAU),-.87,.87)
    pos=0.
    strike=np.zeros((len(t),2))
    turn=0
    while pos<duration:
        q=pos/duration
        drive=(.82+.18*np.cos(turn*3.036))*m.rng.uniform(.75,1.11)
        drive*=.71-.26*q+.11*q**3
        loc=center[int(pos*SR)]
        strike[int(pos*SR)]=drive*np.sqrt([1.-loc,1.+loc])
        pos+=.013*m.rng.uniform(.64,1.41)+.144*(1-q)**1.441*m.rng.uniform(.74,1.21)
        turn+=1
    h=secs(.167)
    imp=np.zeros_like(h)
    for hz,body,decay in [(161,.51,81),(397,.92,47),(651,.4,53),(973,.53,35),
                          (1774,.57,52),(2528,.25,71),(4762,.34,43)]:
        imp+=body*np.sin(TAU*hz*size*h)*np.exp(-decay*h)
    imp+=m.noise(.167,139,7555)*3.2*np.exp(-345*h)
    n=1<<(len(t)+len(h)-1).bit_length()
    y=np.fft.irfft(np.fft.rfft(strike,n,axis=0)*np.fft.rfft(imp,n)[:,None],n,axis=0)[:len(t)]
    y+=m.noise(duration,150,3010)[:,None]*p.grain(m,t,.002)[:,None]*.32
    m.add(frame,edge(y,.054,.128),db-5.5,0.,send)
    # A short practical rotation, stretched to match the cup on screen.
    ratio=1.32/duration
    if .52<ratio<1.61:
        p.pick(m,"lid",frame+4.,db-5.,pan,.52,.19,1.26,ratio,send,137,5648)
    p.hit(m,stop,"tin",db-10.,pan+drift,size*.937,damp=.54,sharp=.43,send=send)
    p.pick(m,"enamel",stop+.46,db-6.,pan+drift,.09,.045,.203,size*.87,send)


def tx_water(m):
    p.booth(m,-23.,.807,.41,[(60,-24.),(136,-18.)],width=2296,focus=[(1,0),(51,-2),(120,0),(147,-6),(194,-4)])
    p.air(m,-24.,-.52,[(1,-2),(39,-6),(64,-3),(89,0),(134,-1),(154,-9),(189,-6)],top=239)
    p.fly(m,[(1,-.6,-41.,1.01),(9,-.16,-25.,1.099),(15,.19,-32.,.956),(31,.64,-48.,.931)],223.)
    p.hit(m,3,"tin",-20.,-.23,.971,damp=.53,sharp=.17)
    p.hit(m,7.4,"tin",-17.,-.31,.971,damp=.62,sharp=.14)
    p.droplet(m,6,-18.,-.38,.73,deep=.63)
    p.pick(m,"twill",12,-20.,.06,.185,.14,.55,.958)
    p.hit(m,14,"hide",-16.,-.39,.87,sharp=.38,damp=.82)
    p.hit(m,14.2,"panel",-15.,-.4,.807,sharp=.29,damp=.68)
    p.pick(m,"spigot",19,-14.,-.46,.915,.223,.284,.821,.34)
    p.pick(m,"splash",19,-16.,-.31,.495,.169,.719,.79,.21)
    p.hit(m,19.4,"tin",-18.,-.31,.928,damp=.54,sharp=.46)
    p.pick(m,"tea",33,-14.,-.33,.425,.275,.264,.831,.22,113,3338)
    p.spill(m,32.4,.326,44,-15.,-.23,311,1606,material="water",width=.19)
    p.pick(m,"chain",47,-17.,-.49,1.03,.219,.275,.765,.37)
    p.pick(m,"splash",46,-15.,-.34,7.76,.263,.191,.993,.31)
    p.spill(m,49,.527,27,-16.,-.26,288,1974,material="water")
    p.cloth(m,69,.78,-17.,.12,"wool")
    p.pick(m,"enamel",80,-19.,-.04,.09,.081,.117,1.081,.22,155,3190)
    p.pick(m,"splash",89,-20.,.01,.495,.14,.35,.627,.21,181,1651)
    p.droplet(m,90,-22.,-.18,.64,deep=.52)
    p.pick(m,"wearyworker",95,-17.,.03,3.265,.091,.136,1.17,.15,111,984)
    p.spill(m,94,.163,19,-22.,-.03,167,703,material="water",width=.04)
    p.pick(m,"winded",119,-13.,.03,.23,.194,.164,.932,.21,131,2584)
    p.pick(m,"coat",129,-15.,.17,2.54,.33,.31,.829,.19)
    p.hit(m,133,"tin",-20.,.24,.917,damp=.53,sharp=.18)
    p.cloth(m,134,.276,-19.,.38,"leather",fold=.31)
    p.pick(m,"passingsteps",139,-15.,.26,14.71,.157,.16,.77,.33)
    p.spill(m,146,.32,82,-17.,.08,430,2780,material="water",width=.39)
    spin(m,146,181,-11.,.135,-.21)
    p.hit(m,151,"tin",-14.,.03,.931,sharp=.54,damp=.83)
    p.pick(m,"wetclay",157,-12.5,.27,11.61,.14,.26,.743,.29,69,1790)
    p.cloth(m,157,.41,-15.,.28,"wool",fold=.17)
    p.pick(m,"twill",163,-17.,.15,.76,.19,.24,.734,.17)
    p.pick(m,"wearyworker",166,-16.,.28,4.52,.177,.241,.874,.29,117,1947)
    p.droplet(m,188,-18.,.02,.745,deep=.31)
    m.space(.534,.022,.43,3010)


def roost(m,frame,length,db,pan,pitch,send):
    """A soft pigeon call under the practical wing recordings."""
    t=secs(length)
    w=t/length
    q=np.interp(w,[0.,.083,.291,.431,.804,1.],[.68,.93,1.07,1.,.89,.73])
    flutter=.022*np.sin(TAU*t*24.)+.013*np.sin(TAU*t*37.81)
    cycle=TAU*np.cumsum(pitch*q*(1.+flutter))/SR
    y=np.sin(cycle)*.88+np.sin(2.03*cycle+.29)*.28+np.sin(3.067*cycle)*.12
    y+=m.noise(length,128,774)*.73
    y*=p.grain(m,t,.034,.53)*(.59+.41*np.sin(TAU*t*18.7)**2)
    y*=np.interp(w,[0.,.071,.33,.45,.488,.659,1.],[0.,.93,1.,.31,.68,.62,0.])
    m.add(frame,edge(y,.041,.106),db,pan,send)


def wing(m,f,span,db,az,tone=1.,send=.31):
    """Slip of air over the leading edge, then the feathers brushing."""
    t=secs(span)
    s=t/span
    pulse=np.sin(np.pi*s)**2.2
    strokes=m.noise(span,127,738)*p.grain(m,t,.013,.54)
    strokes+=m.noise(span,461,2498)*(.23+1.28*s**.72)
    vane=m.noise(span,tone*699,tone*1146)*(.47+.53*np.sin(t*TAU*45.)**2)
    m.add(f,edge((strokes+vane)*pulse,.006,.031),db,az,send,span*.41)


def tx_barn(m):
    p.booth(m,-28.,.916,.42,[(47,-25.),(88,-24.),(119,-25.)],width=2110)
    p.air(m,-23.,.43,[(1,-3),(21,-5),(43,-3),(80,-6),(105,0),(135,-4),(150,-2)],top=319)
    p.pick(m,"roost",5,-19.,-.17,1.36,.17,.413,1.11,.41,137,4138)
    roost(m,1,.513,-21.,-.28,368,.42)
    roost(m,7,.54,-27.,.39,395,.58)
    p.hit(m,8,"brass",-21.,.21,.823,sharp=.28,damp=.47)
    p.pick(m,"oldporter",14,-15.,-.31,11.54,.156,.29,1.048,.37,141,2855)
    p.pick(m,"coat",22,-17.,-.17,.34,.221,.267,1.21,.21)
    p.pick(m,"lock",29,-15.,.13,.275,.126,.136,.853,.36,126,3477)
    p.hit(m,29.2,"frame",-17.,.12,.746,damp=.68)
    p.pick(m,"croak",40,-13.,-.36,.85,.131,.293,1.015,.47,186,2750)
    # The lid bird moves first. Wings arrive from both sides.
    p.pick(m,"roost",43,-15.,.09,13.735,.217,.51,1.038,.33,82,6626)
    wing(m,46,.188,-16.,.37,1.16)
    p.pick(m,"roost",54,-17.,-.59,6.05,.223,.414,1.087,.67,98,4554)
    p.pick(m,"croak",61,-15.,-.47,1.195,.121,.24,.941,.63,135,2160)
    p.hit(m,65,"panel",-18.,.39,.819,sharp=.21)
    wing(m,65.4,.171,-15.5,.38,1.1)
    p.pick(m,"roost",68,-16.,.34,8.045,.391,.751,.918,.41,106,4130)
    p.spill(m,71,.432,54,-18.,.23,512,2031,width=.26,material="grit")
    p.cloth(m,72,.247,-19.,.21,"hemp",fold=.37)
    wing(m,78,.189,-18.,.53,.98)
    p.pick(m,"roost",83,-12.,.06,6.35,.49,.216,.862,.32,81,6410)
    wing(m,81,.189,-15.,.33,1.16)
    wing(m,85,.19,-14.,.39,.96)
    # Reverse at 88. Moving birds sweep past the left of the lens.
    p.pick(m,"roost",89,-16.,-.43,14.15,.216,.53,1.14,.42,133,4196)
    p.creak(m,94,.28,-17.,.13,364,237,grain_rate=.008,send=.31)
    p.pick(m,"membrane",96,-17.,.14,8.125,.144,.219,.846,.3,387,3902)
    wing(m,97,.166,-14.,-.34,.83)
    p.pick(m,"roost",102,-15.,-.31,7.805,.293,.614,1.17,.43,93,4312)
    wing(m,104,.189,-16.,-.31,1.24)
    wing(m,107.4,.19,-16.,.26,1.08)
    p.pick(m,"dry",113,-16.,.39,.275,.133,.316,.918,.62,162,1831)
    p.pick(m,"roost",124,-15.,-.18,9.81,.17,.228,1.23,.39,243,4421)
    roost(m,127,.34,-19.,-.13,342,.42)
    for mark,tick,loc,db in [(13.65,132.3,-.13,-14.),(13.735,135.9,-.08,-14.),
                              (13.85,139.7,.02,-15.),(14.05,143.7,.05,-18.)]:
        p.pick(m,"roost",tick,db,loc,mark,.042,.054,.884,.41,131,3960)
        wing(m,tick+.26,.142,db-2.,loc,1.1-loc*.31)
    m.space(.76,.022,.46,3048)


def skitter(m,f,stop,db,paths,rate,*,send=.28):
    """Uneven sets of small foot contacts, then the tail sorts itself out."""
    t=(stop-f)/30.
    secs_t=secs(t)
    position=np.interp(secs_t,np.linspace(0.,t,len(paths)),paths)
    y=np.zeros((len(secs_t),2))
    tick=0.
    while tick<t:
        q=tick/t
        force=.4+.41*np.sin(np.pi*q)**2
        limb=m.rng.uniform(.83,1.19)
        # Pairs of front paws followed by a much stronger push from behind.
        for when,weight in [(0.,.57),(.026,.4),(.057,.81),(.089,.92)]:
            start=round((tick+when*limb)*SR)
            count=min(len(y)-start,round(SR*m.rng.uniform(.026,.054)))
            if count<=0:continue
            u=np.arange(count)/SR
            pitch=m.rng.uniform(310.,610.)
            pad=np.sin(TAU*pitch*u)*.37+np.sin(TAU*2.37*pitch*u)*.26
            claw=.32*np.sin(TAU*5.64*pitch*u)+m.rng.normal(0,1.17,size=count)
            a=pad*np.exp(-264*u)+claw*np.exp(-361*u)
            a*=weight*force*m.rng.uniform(.7,1.1)*np.clip(u*3700.,0.,1.)
            loc=position[start]
            y[start:start+count]+=a[:,None]*np.sqrt([1.-loc,1.+loc])
        tick+=m.rng.uniform(.137,.212)/rate
    m.add(f,edge(y,.021,.063),db,0.,send)
    p.cloth(m,stop-1.,.239,db-7.,paths[-1],"sand",fold=.43,send=send)


def muzzle(m,f,db,az,pace):
    """Tiny bursts of air separated by rests, a few millimetres above the floor."""
    for shift,span,gain,k in [(0,.057,0,.96),(.068,.048,2.,1.04),
                              (.146,.054,-.5,.91),(.249,.071,-4.,.81)]:
        t=secs(span)
        nose=.16*m.noise(span,413,803)+.61*m.noise(span,1330*k,1730*k)
        nose+=m.noise(span,2730*k,4901*k)
        nose*=p.grain(m,t,.004,.83)*np.sin(t*np.pi/span)**.71
        m.add(f+30.*shift*pace,edge(nose,.027,.019),db+gain,az,.12)


def tx_rodent(m):
    # Three animals with different strides. One pauses at the man's wrist.
    # The second leaves the biscuit when he and the last one bolt.
    p.booth(m,-27.,.799,-.48,[(57,-26.),(125,-22.)],width=1964,focus=[(1,0),(24,-1),(52,-5),(81,-2),(115,-7),(150,-3)])
    p.air(m,-27.,.49,[(1,0),(30,-3),(62,-4),(89,-1),(120,-5),(143,-7),(165,-4)],top=286)
    p.pick(m,"twill",5,-21.,.46,.76,.151,.243,.758,.23)
    p.pick(m,"sleeping",19,-16.,-.11,3.531,.394,.536,.942,.34,132,2410)
    skitter(m,5,34,-14.,[.66,.33,.06],1.05,send=.34)
    p.pick(m,"roost",29,-19.,.27,1.36,.19,.223,1.36,.19,302,5040)
    muzzle(m,37,-17.,.04,.878)
    p.cloth(m,47,.21,-18.,.18,"linen",send=.09)
    skitter(m,53,71,-15.,[.08,.37,.53],1.24,send=.51)
    skitter(m,58,78,-17.,[-.47,-.29,-.02],1.03,send=.21)
    p.pick(m,"roost",57,-17.,-.12,9.67,.137,.223,1.47,.25,501,5610)
    # A single high chirp amid moving claws, close enough to be picked up.
    t=secs(.089)
    bend=np.interp(t,[0.,.019,.034,.055,.071,.089],[1340,2356,2532,2162,2321,1592])
    phase=TAU*np.cumsum(bend*(1.+.013*np.sin(t*TAU*102.)))/SR
    y=np.sin(phase)*.52+.23*np.sin(2.043*phase)+m.noise(.089,1560,4400)
    y*=p.grain(m,t,.006,.64)
    m.add(66.7,edge(y,.023,.047),-16.,-.18,.28)
    p.pick(m,"chain",75,-21.,-.4,3.155,.114,.177,.94,.47,413,4260)
    p.hit(m,76.2,"glaze",-25.,-.39,.716,damp=.58,sharp=.17,send=.46)
    p.pick(m,"wetclay",72,-18.,-.21,14.71,.104,.189,1.377,.23,431,5240)
    p.pick(m,"sleeping",77,-21.,.26,7.885,.305,.348,.929,.41,116,2044)
    muzzle(m,88,-18.,-.16,1.2)
    p.pick(m,"roost",93,-22.,-.04,9.81,.128,.233,1.41,.17,186,4615)
    p.hit(m,100,"frame",-19.,-.13,1.53,damp=.31,sharp=.57,send=.24)
    # Corner of the wrapper comes up. Biscuit directly against the board.
    p.paper(m,102,-15.,-.08,1.266,fold=3,send=.18)
    p.hit(m,103,"click",-16.,.03,.97,damp=.58,sharp=.65,send=.19)
    p.spill(m,109,.36,13,-16.,.13,942,2960,material="chips",width=.12)
    p.cloth(m,113,.441,-17.,.09,"sand",fold=.52,send=.17)
    skitter(m,109,125,-15.,[.01,.22,.36],1.05,send=.19)
    p.pick(m,"envelope",121,-16.,.36,1.9,.107,.179,1.26,.22,282,5781)
    p.pick(m,"soles",130,-15.,.18,4.545,.138,.263,.917,.29,72,1945)
    p.pick(m,"sleeping",135,-14.,.19,17.545,.41,.387,.931,.31,149,2485)
    p.creak(m,131,.23,-18.,.27,164,276,colour=1650)
    skitter(m,136,159,-12.,[-.12,.11,.28,.49],1.29,send=.28)
    skitter(m,142,161,-14.,[-.34,-.09,.18,.49],1.43,send=.34)
    p.hit(m,157,"frame",-16.,.39,1.616,damp=.31,sharp=.87)
    p.pick(m,"envelope",144,-19.,.25,1.455,.157,.21,1.31,.29,291,4831)
    p.spill(m,146,.275,23,-18.,-.16,620,2380,material="chips",width=.41)
    m.space(.54,.017,.33,3184)


SCENES={f.__name__:f for f in (tx_water,tx_barn,tx_rodent)}
