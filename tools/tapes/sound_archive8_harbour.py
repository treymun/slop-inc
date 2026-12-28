"""Period maritime effects. The last harbour, the hold and the quay."""
import numpy as np
from field8 import SR, TAU, secs, edge, scale, band
import sound_archive8_practical as p


def whistle(m, f, db, pan, bore, length, pressure=1., send=.39):
    """A single steam hooter, heard across water. Pressure comes up late.

    A turbulent air jet tips a long column of air into vibration. The steam
    is audible before the body of the warning, and a thinner, unstable
    resonance is left as the valve shuts. Distant return from the cliffs.
    """
    t=secs(length)
    valve=np.interp(t/length,[0.,.062,.145,.29,.78,.90,1.],[0.,.36,.94,1.,.91,.08,0.])
    tension=.913+.087*valve
    flutter=.66*np.sin(TAU*3.23*t)+.38*np.sin(TAU*6.43*t+.16)
    pressure_jitter=p.grain(m,t,.0039,.04)*p.grain(m,t,.153,.033)
    air=m.noise(length,52,1206)
    jet=np.clip(.29*air+.71*scale(band(air,132,453)), -1.,1.)
    cycle=TAU*np.cumsum(bore*tension*pressure_jitter+flutter+1.3*jet)/SR
    reed=np.sin(cycle)+.76*np.sin(2.*cycle+.4)+.47*np.sin(3*cycle-.8)
    reed+=.26*np.sin(4.*cycle+.1)+.15*np.sin(6.*cycle)+.089*np.sin(7.*cycle+.8)
    over=np.sin(2.047*cycle+.16)+np.sin(3.12*cycle+.5)*.48
    surge=p.grain(m,t,.067,.27)
    y=reed*surge*valve**1.6+.21*over*valve
    y+=jet*.8*valve**.76+air*(1.3-.8*valve)*valve**.42
    y=band(np.tanh(y*pressure),93,1125)
    # The hiss at the valve is what cuts through first.
    p.draught(m,f-1.34,length*.36,db-7,pan,820,413,send=send)
    m.add(f,edge(y,.019,length*.26),db,pan,send)
    for delay,offset,az in [(.093,-10.,pan*.92),(.201,-8.,-pan*.77),(.339,-13.,-pan*.16)]:
        m.add(f+delay*30.,band(y,50,731),db+offset,az,send*.49)


def handbell(m,f,db,pan,rim,decay=1.,send=.42):
    """A cast bell with a slightly out-of-round lip on an iron bracket."""
    t=secs(decay)
    shape=((.473,.17,.76),(.993,.54,.79),(1.003,.71,.94),(1.313,.26,.74),
           (1.69,.33,.68),(2.14,.34,.32),(2.556,.17,.11),(3.354,.073,.14),(4.801,.11,.08))
    bell=np.zeros_like(t)
    for ratio,amp,life in shape:
        angle=TAU*rim*ratio*t
        beat=.78+.22*np.sin(TAU*t*m.rng.uniform(3.,12.)+.23)
        bell+=amp*np.cos(angle+m.rng.uniform(-2.7,2.1))*np.exp(-4.6*t/(life*decay))*beat
    bell+=1.48*m.noise(decay,219,6142)*np.exp(-251*t)
    bell+=.43*m.noise(decay,130,416)*np.exp(-72*t)
    m.add(f,edge(bell,.00057,.01),db,pan,send)
    p.hit(m,f-.21,"frame",db-7.,pan,.78,sharp=.32,send=send*.62)
    p.hit(m,f+.48,"click",db-9.,pan,.928,damp=.56,sharp=.32,send=send)


def ev_all_infected(m):
    # Keep the light silent. Each time its drive passes the old bearing
    # there is a small hesitation and a double touch of metal on metal.
    p.booth(m,-24.,.793,-.33,[(59,-17.),(111,-19.)],width=2160,
            focus=[(1,0),(48,-1),(61,-4),(84,-2),(111,0),(145,-2),(163,0)])
    p.hall(m,1,m.duration,-19.,-.23,.21,pickup="shipquay",tone=.79,send=.42,
           bounds=(61,1732),focus=[(1,-7),(19,-10),(38,-7),(57,-6),(60,0),(81,-1),(96,-10),(114,-13),(147,-8),(164,-6)])
    p.air(m,-19.,.37,[(1,-8),(28,-7),(54,-9),(60,0),(76,-3),(87,-1),(96,-9),(112,-14),(129,-11),(160,-7)],
          top=242,wash=1678)
    p.hall(m,59,1.69,-17.5,.42,2.9,pickup="shipquay",tone=1.14,send=.19,
           bounds=(443,3837),focus=[(59,0),(83,-1),(95,-13),(110,-8)],rise=.053,fall=.249)
    for f in [8,15.3,22.6,30,37.3,44.7,52,113,120.3,127.6,135,142.3,149.6,157]:
        p.hit(m,f,"click",-23. if f%2 else -26.,.52 if f<59 else .59,.61,damp=.741,sharp=.21,send=.38)
    for f,loc in [(38,.56),(143,.57)]:
        p.pick(m,"crank",f-2.,-25.,loc,1.325,.247,.33,.87,.39,156,2130)
        p.pick(m,"dial",f+.72,-22.,loc*.89,.566,.113,.169,.631,.39,72,1802)
    # His coughing gradually fades, so the answering click stays audible.
    for f,at,lead,trail,db,colour,az in [
            (19,.49,.13,.143,-11.,2087,.18),(48,.85,.115,.154,-11.,3391,.19),
            (72,1.195,.128,.267,-15.,1836,.38)]:
        p.pick(m,"croak",f,db,az,at,lead,trail,.863,.45,131,colour)
    p.draught(m,24,.41,-20.,.19,1205,615,send=.28)
    p.pick(m,"twill",44,-18.,.28,.185,.178,.36,.88,.29)
    p.pick(m,"wearyworker",63,-17.,.21,6.73,.191,.212,.975,.25,82,2187)
    p.pick(m,"sleeve",76,-17.,.11,1.035,.34,.37,.91,.29)
    whistle(m,98.5,-14.,-.18,109.,.897,pressure=1.13)
    p.pick(m,"coat",120,-16.5,.19,2.54,.37,.32,1.07,.22)
    p.cloth(m,126,.43,-15.,-.27,"hemp",send=.24)
    p.creak(m,126,.25,-18.,-.29,350,771,colour=1912)
    p.pick(m,"chain",131,-15.,-.21,.46,.174,.287,1.16,.37)
    handbell(m,134,-9.5,-.29,814.,1.56,.45)
    p.hit(m,135.4,"brass",-19.,-.18,.783,damp=1.21,sharp=.31,send=.42)
    p.pick(m,"hack",135,-11.5,.16,1.505,.122,.147,.937,.25,159,1541)
    handbell(m,153,-16.,-.24,814.,.79,.53)
    m.space(.79,.014,.49,3210)


def hanging_lamp(m,db,pan,period=6.2,phase=.35,lag=7):
    # Oil and glass moving with a short delay behind the ship. The
    # small brass pin on the bail complains just before each reversal.
    t=m.clock
    angle=TAU*(t-lag/30.)/period+phase
    roll=np.sin(angle)
    jet=m.noise(m.duration,341,3491)*p.grain(m,t,.037,.51)
    jet+=.79*m.noise(m.duration,181,479)*p.grain(m,t,.007,.68)
    light=(.47+.53*np.maximum(0.,-roll)**1.7)*jet
    steering=np.clip(pan+.471*roll,-.83,.83)
    image=light[:,None]*np.sqrt(np.array([1.-steering,1.+steering]).T)
    m.add(1,edge(image,.053,.128),db,0.,.22)
    reversals=np.where(np.cos(angle[1:])*np.cos(angle[:-1])<0.)[0]
    for i in reversals:
        f=1.+i*30./SR
        x=steering[i]
        p.creak(m,f-3.51,.164,-23.,x,671,529,grain_rate=.011,send=.39,colour=2143)
        p.hit(m,f+.14,"rail",-23.,x,.956,damp=.34,sharp=.31,send=.33)
        p.hit(m,f+1.17,"brass",-26.,x,.779,damp=.19,sharp=.21,send=.29)


def ev_spread(m):
    # The deck goes over as one, the slings take up independently. Water
    # reaches the plates below us a fraction before the frame groans.
    from sound_archive8_front import cord
    p.booth(m,-26.,.823,.39,width=2057)
    p.hall(m,1,m.duration,-21.,-.41,.12,pickup="wheelhouse",tone=.689,send=.63,bounds=(49,552),
           focus=[(1,-4),(18,-1),(41,-4),(81,-3),(94,0),(115,-2),(141,-6)])
    p.hall(m,1,m.duration,-23.,.53,6.22,pickup="shipquay",tone=.691,send=.41,bounds=(61,1228),
           focus=[(1,-5),(22,-1),(40,0),(61,-5),(91,-9),(116,-3),(137,-5)])
    p.hall(m,1,m.duration,-24.,-.14,10.61,tone=.864,send=.61,bounds=(123,1338),
           focus=[(1,0),(40,-3),(75,-1),(99,-4),(123,-3),(150,-1)],rise=.045)
    # Uneven pressure from the reciprocating engine transmitted up the ribs.
    t=m.clock
    turn=.27+TAU*(1.899*t-.021*np.sin(3.147*t))
    rocking=(.31+.69*np.maximum(0.,np.sin(turn))**2+.29*np.maximum(0.,-np.cos(turn+.9))**4)
    block=m.noise(m.duration,54,154)+.32*m.noise(m.duration,127,409)
    m.add(1,edge(block*rocking*p.grain(m,t,.177,.29),.02,.07),-24.,.22,.56)
    p.hit(m,8,"rail",-20.,.13,.678,damp=.54,sharp=.27)
    p.pick(m,"buckles",11,-19.,.13,.61,.143,.214,.811,.38,173,2730)
    p.creak(m,15,.764,-17.,-.52,223,145,grain_rate=.033,colour=1416,send=.59)
    p.pick(m,"chair",20,-15.,-.39,1.131,.305,.351,.51,.47,41,1710)
    cord(m,22,-17.,-.28,.54,.716,.72,.35)
    p.pick(m,"sleeve",36,-15.,-.31,1.035,.21,.391,.864,.24)
    p.pick(m,"croak",49,-12.,-.21,.85,.151,.16,1.147,.56,148,2929)
    p.pick(m,"sugarcube",58,-19.,.57,1.925,.11,.14,.644,.67,276,2577)
    p.cloth(m,69,.67,-15.,.46,"canvas",fold=.54)
    p.pick(m,"buckles",79,-17.,.24,.38,.139,.44,.899,.43)
    p.hit(m,84,"frame",-14.,.34,.946,damp=1.4,sharp=.26,send=.59)
    p.pick(m,"throat",97,-13.,-.24,.47,.102,.312,.874,.53,127,2714)
    cord(m,102,-16.,.51,.47,.794,.641,.41)
    p.pick(m,"chain",111,-16.,.11,3.155,.18,.44,.724,.46)
    p.creak(m,112,.681,-14.,.32,155,273,grain_rate=.019,colour=1185,send=.68)
    p.hit(m,119,"panel",-14.,.35,.716,damp=1.54,sharp=.11,send=.58)
    p.pick(m,"winded",131,-18.,-.22,3.27,.286,.257,.917,.26)
    p.pick(m,"croak",143,-13.,-.23,1.195,.15,.213,1.113,.37,175,2429)
    hanging_lamp(m,-24.,-.19)
    m.space(.877,.029,.52,2341)


def taut(m,loose,snap,db,from_pan,to_pan):
    # The links follow each other as the slack comes out. The sound
    # travels towards the catch and dies when all of the weight is on it.
    for i in range(9):
        u=i/8.
        f=loose+(snap-loose)*(1.-(1.-u)**1.67)
        pan=from_pan+(to_pan-from_pan)*u
        gauge=1.19+.117*(i%2)+m.rng.uniform(-.05,.05)
        p.hit(m,f,"rail",db-6.+5.*u,pan,gauge,damp=.343-.173*u,sharp=.53,send=.43)
        p.hit(m,f+.137,"click",db-8.+6.*u,pan,1.12+.349*u,damp=.917,sharp=.37,send=.33)
    p.string(m,snap,.246,db-5.,to_pan,124,49,send=.51)
    p.hit(m,snap+.09,"rail",db-.5,to_pan,.814,damp=.478,sharp=.37,send=.49)


def ev_lockdown(m):
    # A patrol walking the quay. The chain is loose, pulled taut, then
    # the second man takes it in his hand and the rattle dies immediately.
    p.booth(m,-24.,1.003,-.29,width=2147)
    p.hall(m,1,m.duration,-19.,.46,1.31,pickup="shipquay",tone=.937,send=.51,bounds=(72,1454),
           focus=[(1,-3),(29,0),(43,-4),(78,-6),(119,-5),(159,-1)],rise=.069,fall=.19)
    p.air(m,-21.,-.43,[(1,-2),(28,0),(60,-6),(81,-8),(99,-4),(119,-7),(138,-1),(157,-3)],
          top=261,wash=1247)
    p.cloth(m,13,.474,-18.,-.43,"canvas",send=.39)
    for f,loc,k,mark,db in [(15,-.39,.82,7.625,-15.),(40,-.24,.94,8.915,-14.),(57,-.07,1.052,9.715,-13.),
                            (82,.06,.817,10.525,-12.),(99,.13,.911,11.505,-12.),
                            (123,.22,.821,12.275,-14.),(140,.34,.874,13.215,-15.)]:
        p.pick(m,"passingsteps",f,db,loc,mark,.211,.41,k,.39,83,3154)
        p.hit(m,f-.36,"heel",db-.76,loc,k,damp=.72,sharp=.41,send=.47)
    p.pick(m,"strap",24,-17.,-.23,1.185,.238,.284,.974,.37)
    p.pick(m,"buckles",49,-18.,-.14,.38,.141,.322,.934,.33)
    whistle(m,63,-19.,-.54,155.,.833,pressure=.85,send=.73)
    p.pick(m,"hinge",59,-18.,.48,.705,.213,.54,.681,.49,124,2610)
    p.pick(m,"chain",77,-16.,.41,1.03,.151,.367,.678,.37,189,2638)
    p.hit(m,91,"panel",-12.,.37,.921,damp=.89,sharp=.54,send=.61)
    p.pick(m,"slam",91,-14.,.33,.375,.158,.392,.724,.52,73,1718)
    p.hit(m,91.43,"rail",-18.,.36,.811,damp=1.33,sharp=.41,send=.46)
    p.pick(m,"chain",94,-13.,.31,.46,.148,.568,.931,.36)
    taut(m,88,101,-16.,.41,.22)
    p.pick(m,"coat",107,-15.,.08,2.54,.315,.299,.949,.26)
    p.pick(m,"leather",119,-13.,.34,.345,.21,.449,.822,.24)
    p.hit(m,120,"rail",-17.,.33,.81,damp=.29,sharp=.17)
    p.cloth(m,130,.391,-19.,.43,"wool",send=.41)
    p.pick(m,"wearyworker",151,-18.,.41,6.73,.219,.206,.935,.37,198,2145)
    m.space(.962,.044,.38,2381)


SCENES={f.__name__:f for f in (ev_all_infected,ev_spread,ev_lockdown)}
