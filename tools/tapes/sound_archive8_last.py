"""Places after closing. Things still moving in the absence of their owners."""
import numpy as np
from field8 import SR, TAU, secs, band, scale, gain, edge
import sound_archive8_practical as p


def groove(m, f, full_until, stop, db, pan):
    """Run-out groove of a worn shellac disc. No music is present.

    The gouge repeats at the same angular position on each revolution.
    Surface velocity falls to zero when the clockwork governor gives up.
    """
    t=secs((stop-f)/30.)
    free=(full_until-f)/30.
    drive=np.clip(1.-(t-free)/(t[-1]-free),0.,1.)**1.32
    revolutions=np.cumsum(78./60./SR*drive*(1.+.004*np.sin(t*7.21)))
    frac=revolutions%1.
    size=round(SR*60./78.)
    fixed=m.noise(size/SR,156,5190)
    continuous=m.noise(len(t)/SR,167,4391)
    # The tip travels over three visible marks of differing widths.
    fixed*=p.grain(m,np.arange(size)/SR,.018,.68)
    for pos,w in [(.379,.009),(.423,.003),(.669,.007)]:
        start=int(pos*size); n=round(w*SR)
        fixed[start:start+n]+=m.noise(w,216,5220)*np.exp(-np.arange(n)/n*3.17)*5.4
    y=np.interp(frac*size,np.arange(size),fixed)
    hiss=continuous*(.32+.22*np.sin(TAU*frac+.45)**2)
    y=band((y+hiss)*drive**.389,85,4846)
    # We only hear the whole arm up close. Camera lands on the white
    # label as the spring begins to let go, with one turn left.
    approach=p.level(t,[(1,-9),(57,-8),(96,-5),(118,-3),(123,0),(162,-1),(171,-4)])
    m.add(f,edge(y*approach,.014,.153),db-2.,pan,.23)
    # The spindle leans on a dry washer once per revolution.
    bump=scale(band(y,129,423))
    shape=np.exp(-((frac-.43)/.068)**2)
    z=np.sin(TAU*revolutions*47.52)*shape*.76+shape*bump*.76
    m.add(f,edge(z*drive**.57*approach,.094,.283),db-9.,pan,.27)
    # The concentric scoring of the brake pad can be heard under the dust.
    rasp=m.noise(t.size/SR,281,1965)
    r=np.interp(revolutions*(SR*60./78.),np.arange(len(rasp)),rasp)
    pull=np.clip((t-free)*1.2,0.,1.)*drive**.42
    m.add(f,edge(r*pull,.021,.19),db-12.,pan,.11)
    # Whisker of a steel tip skating the paper. Slow enough to hear a
    # few individual fibres. The oak under the spring twists slightly.
    fibres=m.noise(t.size/SR,1139,4132)*p.grain(m,t,.004,.91)
    whisper=np.interp(revolutions*(SR*60./78.),np.arange(len(fibres)),fibres)
    m.add(f,edge(whisper*pull,.019,.135),db-11.,pan,.16)
    p.creak(m,full_until+13.,.531,db-9.,pan-.17,157,101,grain_rate=.021,
            colour=831,send=.32)
    p.pick(m,"crank",stop-11.,db-7.,pan,2.255,.26,.251,.697,.23,113,1627)
    p.pick(m,"lock",stop,db-1.,pan,.285,.192,.223,.691,.34,94,2842)
    p.hit(m,stop+.43,"panel",db-5.,pan,.98,sharp=.31,send=.29)


def ev_extinction(m):
    from sound_archive8_stores import skitter
    # The record slows down. The projection shutter almost disappears.
    p.booth(m,-22.,.937,-.39,[(179,-24.)],lamp=-31.,
            focus=[(1,-1),(67,-6),(123,-6),(163,-9),(175,-9),(182,-12),(188,-16)])
    p.air(m,-23.,-.23,[(1,0),(34,-2),(71,-5),(96,-7),(127,-4),(170,-5),(190,-9)],
          top=335,wash=1133)
    groove(m,1,121,176,-13.,.37)
    p.paper(m,21,-17.,.04,.747,fold=1)
    p.pick(m,"envelope",27,-16.,.02,1.455,.31,.363,.65,.33,151,3639)
    skitter(m,64,91,-15.,[-.47,-.16,.28],1.14,send=.29)
    p.cloth(m,81,.47,-21.,.28,"sand",fold=.56)
    p.hit(m,101,"frame",-18.,.25,.91,damp=.63)
    p.paper(m,106,-19.,.24,.79,fold=0)
    p.cloth(m,112,.38,-22.,.23,"linen",fold=.473)
    m.space(.58,.016,.38,2619)
    # Strip out of the guides, leaving the room behind the image.
    m.track*=p.level(m.clock,[(1,0),(177,0),(179,-7),(181,-19),(184,-32),(190,-41)])[:,None]


def line_bell(m, begin, end, db, pan):
    """Electromechanical telephone ringer. A small unequal pair of gongs."""
    d=(end-begin)/30.
    t=secs(d+.31)
    y=np.zeros_like(t)
    hits=0
    when=0.
    while when<d:
        q=round(when*SR)
        other_arm=hits%2
        hz=982. if not other_arm else 1191.
        body=secs(.29)
        strength=m.rng.uniform(.59,1.)*(1.-.16*other_arm)
        response=(np.sin(TAU*body*hz)*np.exp(-18*body)
                 +np.sin(TAU*body*hz*1.63)*np.exp(-33*body)*.66
                 +np.sin(TAU*body*hz*2.87)*np.exp(-54*body)*.46)
        response+=m.noise(.29,481,4631)*1.53*np.exp(-167*body)
        y[q:q+len(body)]+=strength*response
        hits+=1
        when+=.0437+(.0031 if other_arm else -.0042)+.013*np.exp(-8*when)
    y=band(y,541,3639)
    m.add(begin,edge(y,.001,.094),db,pan,.39)
    p.pick(m,"lock",begin-.27,db-3.,pan,.285,.101,.116,.693,.31)
    p.hit(m,end+.18,"frame",db-4.,pan,.742,damp=.63,sharp=.49)


def pencil(m, begin, stop, db, start_pan, finish_pan):
    """A hexagonal pencil. The grain of the desk catches the worn ferrule."""
    frames=stop-begin
    f=begin
    while f<stop:
        q=(f-begin)/frames
        az=start_pan+(finish_pan-start_pan)*q
        p.hit(m,f,"click",db-4.*q,az,.63,damp=.49,sharp=.26,send=.17)
        p.hit(m,f+.21,"frame",db-3.-q,az,1.51,damp=.29,sharp=.36,send=.19)
        f+=m.rng.uniform(.53,1.)+.54*q
    p.pick(m,"pen",begin+frames*.52,db-2.,(start_pan+finish_pan)*.5,1.37,.24,.32,
           np.clip(15./frames,.64,1.64),.26,302,4102)
    p.pick(m,"pen",stop,db+2.,finish_pan,.73,.086,.14,.741,.29,130,3361)
    p.hit(m,stop-.17,"hide",db-2.,finish_pan,1.231,damp=.58,sharp=.37)


def ev_collapse(m):
    # A complete CQ, then C and the first contact of another Q.
    # The return is missing. Leave room after the last click.
    p.booth(m,-23.,1.019,-.38,focus=[(1,-1),(45,-3),(118,0),(134,-2),
            (144,-7),(151,-14),(165,-15),(181,-12),(185,-14)],lamp=-31.)
    p.air(m,-25.,-.31,[(1,-2),(45,0),(84,-3),(112,-7),(131,-5),(144,-9),
          (158,-17),(181,-15)],top=225,wash=914)
    line_bell(m,6,52,-19.,-.48)
    p.cloth(m,25,.47,-19.,.39,"wool")
    p.pick(m,"passingsteps",42,-16.,.38,6.61,.171,.234,.891,.55,97,1946)
    taps=[(52,58),(60,62),(64,70),(72,74),(82,88),(90,96),(98,100),(102,108),
          (122,128),(130,132),(134,140),(142,144)]
    for f,up in taps:
        travel=(f-52)/120.
        az=.41-.29*travel
        depth=-17.+travel*2.+m.rng.uniform(-.7,.6)
        p.hit(m,f,"frame",depth,az,1.134,damp=.33,sharp=.68,send=.34)
        p.hit(m,f+.19,"brass",depth-1.5,az,.941,damp=.52,sharp=.47,send=.31)
        p.pick(m,"dial",up,depth,az,.205,.035,.073,1.107,.24,180,4618)
        p.hit(m,up+.18,"click",depth-1.,az,1.071,damp=.67,sharp=.41,send=.32)
    p.pick(m,"writing",75,-23.,-.05,2.775,.194,.384,.596,.14,147,1942)
    p.hit(m,111,"plank",-16.,-.19,1.038,damp=.52,sharp=.28)
    p.cloth(m,114,.527,-17.,-.35,"wool")
    p.hit(m,166,"frame",-16.,.11,1.134,damp=.32,sharp=.67,send=.54)
    p.hit(m,166.12,"brass",-19.,.11,.941,damp=.32,sharp=.64,send=.63)
    p.hit(m,166.17,"click",-15.,.12,1.071,damp=.42,sharp=.67,send=.67)
    m.space(.736,.019,.48,3207)


def ev_first_death(m):
    # A moving sheet and the sound of a narrow room full of people doing
    # their best to stand very still. Leave the unclaimed pair of boots quiet.
    p.booth(m,-20.,.803,.29,width=1530,
            focus=[(1,-4),(29,-1),(56,-6),(90,-2),(114,-1),(159,-2),(178,0)])
    p.air(m,-26.,-.39,[(1,-2),(31,-4),(44,0),(85,-4),(107,-7),(147,-3),(180,-8)],top=196,wash=869)
    p.arc(m,1,5.79,-32.,.36,240,2133,14,send=.36,shade=.37)
    p.pick(m,"chair",16,-19.,.42,.83,.138,.352,.667,.31,63,1652)
    p.cloth(m,32,.39,-18.,.23,"wool",send=.34,fold=.44)
    p.pick(m,"twill",37,-18.,.09,.185,.163,.642,.787,.24,117,3037)
    p.hit(m,40,"frame",-17.,-.18,.759,damp=.71,sharp=.23)
    p.creak(m,41,.527,-21.,-.16,169,257,send=.32,colour=1414)
    p.cloth(m,49,1.09,-18.5,-.14,"linen",send=.36,fold=.61)
    p.pick(m,"coat",62,-16.,-.16,2.54,.416,.323,.63,.29,111,2146)
    p.pick(m,"twill",73,-17.,-.31,.76,.19,.296,.899,.24)
    p.cloth(m,84,.536,-19.,-.24,"linen",fold=.31)
    p.pick(m,"wearyworker",98,-20.,.45,3.94,.28,.23,1.052,.15,156,1810)
    p.pick(m,"sleeve",108,-19.,.12,1.79,.212,.293,.941,.29,117,2618)
    p.pick(m,"leather",119,-17.,.13,.345,.192,.292,.792,.32,117,2922)
    p.hit(m,119.16,"brass",-22.,.13,.76,damp=.37,sharp=.13)
    p.cloth(m,132,.913,-20.,.1,"wool",fold=.43)
    p.pick(m,"coat",148,-22.,.17,.34,.212,.328,.783,.26)
    m.space(.79,.017,.48,2372)


def toll(m,f,db,pan,tone,life,send):
    """One blow far up the street. Uneven iron casting and two lateral returns."""
    t=secs(life)
    y=np.zeros_like(t)
    for partial,energy,decay in [
        (.492,.26,1.1),(.996,.69,.91),(1.002,.23,.83),(1.191,.53,.71),
        (1.543,.37,.82),(2.114,.41,.63),(2.667,.29,.49),(3.267,.24,.37),
        (3.793,.13,.24),(5.439,.19,.23),(7.12,.09,.17)
    ]:
        y+=energy*np.sin(TAU*tone*partial*t)*np.exp(-t*4.2/(life*decay))
    y+=m.noise(life,118,1863)*3.72*np.exp(-71*t)
    y+=np.sin(TAU*tone*4.33*t)*.72*np.exp(-2.8*t)+np.sin(TAU*tone*6.231*t)*.39*np.exp(-6.31*t)
    y=band(y,189,1543)
    y*=p.grain(m,t,.29,.12)
    m.add(f,edge(y,.009,.291),db,pan,send)
    m.add(f+3.14,edge(y,.037,.18),db-6.5,-.31*pan,send*.39)
    m.add(f+7.29,edge(y,.052,.24),db-8.3,-.89*pan,send*.54)


def mantle(m,db,pan):
    # The gas line breathes with each gust. One brief spit of soot in the
    # glass, above the echo from the distant end of the street.
    t=m.clock
    pressure=p.level(t,[(1,-5),(29,-2),(43,-6),(68,-1),(81,0),(97,-7),
                         (109,-9),(124,-2),(143,0),(156,-2),(169,-1)])
    jet=m.noise(m.duration,339,4773)*p.grain(m,t,.054,.51)
    jet+=.54*m.noise(m.duration,541,1077)
    outer=m.noise(m.duration,1121,1776)*p.grain(m,t,.008,.68)
    m.add(1,edge((jet+outer*.64)*pressure,.132,.088),db,pan,.37)
    p.arc(m,143,.31,db+2.5,pan,857,2973,27,send=.38,shade=.43)
    p.hit(m,149,"rail",db-4.,pan,.87,damp=.23,sharp=.36,send=.47)


def ev_half_dead(m):
    # Wind turns the street notice over before the operator can finish
    # reading it. The only answer from the empty street is the echo.
    p.booth(m,-25.,.986,.49,width=2020,focus=[(1,0),(42,-1),(87,-3),(111,-2),(155,0)])
    p.air(m,-19.,-.34,[(1,-7),(22,-4),(47,0),(64,-3),(73,-6),(111,-2),(148,-3),(166,-5)],
          top=334,wash=1765,send=.27)
    toll(m,4,-16.5,.37,291.,4.52,.52)
    p.arc(m,1,3.16,-27.,-.46,317,2855,118,send=.19,shade=.45)
    p.draught(m,8,1.87,-30.,-.48,2119,1760,drag=.64,send=.27)
    p.pick(m,"envelope",29,-18.,-.27,1.455,.35,.33,1.083,.18)
    p.paper(m,37,-14.,-.21,1.048,fold=1)
    p.cloth(m,49,.287,-16.,-.13,"linen")
    p.arc(m,51,.46,-17.,-.11,686,4512,291,send=.23,shade=.31)
    p.cloth(m,55,.463,-16.,-.05,"linen",send=.14)
    for f,pos,d,k in [(67,.19,-16.5,.939),(76,.24,-18.5,1.248),
                      (92,.35,-19.,1.217),(118,.13,-21.,1.074),(139,-.08,-23.,.79)]:
        p.cloth(m,f,.247/k,d,pos,"linen",fold=.43,send=.29)
        p.arc(m,f-.19,.134/k,d-1.,pos,711,4641,173,send=.28,shade=.71)
        p.hit(m,f+.63,"hide",d-3.,pos,k,damp=.54,sharp=.28,send=.29)
    p.pick(m,"passingsteps",81,-17.,-.51,8.915,.187,.31,.873,.52,71,2452)
    p.pick(m,"passingsteps",105,-19.,.43,10.525,.193,.252,.96,.63,94,2248)
    p.spill(m,114,.863,56,-20.,.34,241,1765,material="grit",width=.49,send=.52)
    p.pick(m,"hinge",142,-21.,-.57,.705,.417,.281,.539,.69,93,1523)
    p.hit(m,151,"panel",-20.,-.62,.762,damp=1.56,sharp=.28,send=.86)
    mantle(m,-24.,-.19)
    m.space(1.367,.051,.57,2228)


SCENES={f.__name__:f for f in (ev_extinction,ev_collapse,ev_first_death,ev_half_dead)}
