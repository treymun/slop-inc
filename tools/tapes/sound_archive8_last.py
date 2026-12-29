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
    p.draught(m,23,.819,-19.,.37,263,542,drag=.41,send=.31)
    p.hit(m,29,"frame",-16.,.48,.854,damp=.78,sharp=.41,send=.55)
    p.pick(m,"railpane",29.21,-20.,.44,8.473,.122,.471,.977,.47,103,2135)
    p.paper(m,32,-16.,-.09,1.03,fold=1)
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
    # The feed is free of the armature. The drum turns through the gap
    # between the two calls. The only other movement is the guttering wick.
    p.hall(m,50,3.183,-24.,.14,1.613,pickup="writing",tone=.761,send=.09,
           bounds=(224,2743),focus=[(50,-5),(67,0),(107,0),(136,-4),(144,-11)])
    p.hit(m,111,"click",-22.,-.07,.961,damp=.46,sharp=.42)
    p.arc(m,147,.216,-21.,-.24,437,3149,121,send=.19)
    p.arc(m,149,.246,-24.,-.24,1843,4767,268,send=.14)
    p.hit(m,166,"frame",-16.,.11,1.134,damp=.32,sharp=.67,send=.54)
    p.hit(m,166.12,"brass",-19.,.11,.941,damp=.32,sharp=.64,send=.63)
    p.hit(m,166.17,"click",-15.,.12,1.071,damp=.42,sharp=.67,send=.67)
    p.hit(m,49,"click",-20.,.15,1.161,damp=.73,sharp=.36,send=.41)
    p.pick(m,"dial",49.31,-21.,.12,.205,.056,.061,.937,.33,121,2452)
    p.cloth(m,1,.561,-22.,-.44,"linen",fold=.53,send=.41)
    p.hall(m,147,.847,-42.,.15,3.733,pickup="writing",tone=.681,send=.08,
           bounds=(293,2442),focus=[(147,0),(165,-3),(173,-10)],fall=.11)
    m.space(.563,.019,.31,3486)


def ev_first_death(m):
    # The Borrowed Boots. One buckle settling near the floor. Do not
    # break the quiet over the cot after the blanket settles.
    cuts=m.sl.get("scan8",{}).get("cuts",[24,81,133])
    p.booth(m,-29.,.803,.29,[(f,-31.) for f in cuts],width=1290,
            focus=[(1,-4),(29,-1),(56,-6),(90,-8),(114,-2),(159,-2),(178,0)])
    p.air(m,-24.,-.39,[(1,-2),(31,-5),(44,-3),(85,-6),(107,-12),(147,-3),(180,-8)],top=196,wash=754)
    p.hall(m,1,m.duration,-23.,-.173,.416,pickup="brazier",tone=.666,send=.43,bounds=(116,2883),
           focus=[(1,-2),(13,0),(29,-2),(58,-6),(82,-5),(96,-11),(119,-6),(159,-3),(172,-1)],rise=.031)
    p.arc(m,1,5.926,-25.,.078,341,2721,64,send=.32,shade=.33)
    p.pick(m,"leather",10,-21.,.04,.545,.157,.114,.836,.23,127,1990)
    p.pick(m,"buckles",13,-15.,.051,.38,.08,.165,.729,.33,124,2311)
    p.hit(m,13.42,"brass",-19.,.063,.91,damp=.437,sharp=.42,send=.39)
    p.hit(m,14.57,"hide",-20.,.057,.911,damp=.37,sharp=.26,send=.26)
    p.hit(m,26,"frame",-18.,-.15,1.104,damp=.713,sharp=.34,send=.28)
    p.hit(m,26.18,"brass",-22.,-.145,.827,damp=.368,sharp=.451)
    p.pick(m,"sleeve",29,-19.,.194,2.115,.207,.275,.713,.23,110,1491)
    p.cloth(m,34,.302,-20.,.23,"wool",send=.34,fold=.341)
    p.pick(m,"twill",37,-22.,.127,.185,.146,.612,.681,.24,162,2237)
    p.creak(m,41,.527,-23.,-.16,169,257,send=.32,colour=1414)
    p.cloth(m,45,.903,-20.,-.07,"wool",send=.34,fold=.72)
    p.pick(m,"coat",62,-19.,-.16,2.54,.388,.321,.674,.24,126,1663)
    p.pick(m,"twill",71,-21.,-.31,.76,.163,.234,.776,.24,146,2491)
    p.hit(m,74,"hide",-18.,-.24,1.114,damp=.54,sharp=.316)
    p.hit(m,74.15,"frame",-21.,-.234,.77,damp=.331,sharp=.167)
    p.pick(m,"oldporter",85,-21.5,-.027,14.941,.169,.56,1.112,.18,211,2258)
    p.pick(m,"sleeve",106,-20.,.12,1.79,.212,.26,.837,.29,117,2218)
    p.hit(m,110,"hide",-20.,-.156,1.289,damp=.279,sharp=.251)
    p.pick(m,"leather",118,-17.,-.151,.345,.192,.17,.792,.32,117,2492)
    p.hit(m,118.16,"brass",-24.,-.15,.76,damp=.37,sharp=.13)
    p.cloth(m,133,.415,-24.,.1,"wool",fold=.43)
    p.hit(m,148,"hide",-17.,.08,.819,damp=.896,sharp=.24,send=.32)
    p.pick(m,"coat",148,-20.,.083,.34,.212,.328,.783,.26)
    # One hollow coal cracks open in the grate.
    p.arc(m,159,.476,-24.,.438,392,3488,49,send=.37,shade=.31)
    u=secs(.103)
    crack=m.noise(.103,317,3392)*np.exp(-119.*u)+m.noise(.103,99,381)*np.exp(-69.*u)
    m.add(164,edge(crack,.001,.022),-18.,.431,.387)
    p.spill(m,164.15,.261,21,-22.,.421,366,2264,width=.061)
    p.arc(m,164.431,.118,-19.,.427,1297,3981,133,send=.28)
    m.space(.641,.021,.479,2164)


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
    p.booth(m,-25.,.986,.49,[(93,-24.),(138,-27.)],width=2020,focus=[(1,0),(42,-1),(87,-3),(111,-2),(155,0)])
    p.air(m,-19.,-.34,[(1,-7),(22,-4),(47,0),(64,-3),(73,-6),(111,-2),(148,-3),(166,-5)],
          top=334,wash=1765,send=.27)
    toll(m,4,-16.5,.37,291.,4.52,.52)
    p.arc(m,1,3.16,-27.,-.46,317,2855,118,send=.19,shade=.45)
    p.draught(m,8,1.87,-30.,-.48,2119,1760,drag=.64,send=.27)
    p.pick(m,"envelope",14,-20.,-.27,1.455,.35,.33,1.083,.18)
    p.paper(m,24,-14.,-.21,1.048,fold=1)
    p.arc(m,24,.193,-19.,-.24,616,4751,231,send=.21,shade=.41)
    p.cloth(m,39,.287,-17.,-.13,"linen")
    p.cloth(m,53,.463,-18.,-.05,"canvas",send=.34)
    p.pick(m,"hinge",58,-18.,-.37,.705,.247,.243,.541,.57,126,2183)
    p.hit(m,59,"rail",-18.,-.35,.817,damp=.27,sharp=.52,send=.67)
    p.hit(m,61.3,"frame",-20.,-.35,.846,damp=.74,sharp=.41,send=.7)
    p.hit(m,71,"glaze",-23.,.51,1.073,damp=.25,sharp=.43,send=.67)
    p.hit(m,71.32,"frame",-18.,.51,.851,sharp=.31,send=.71)
    # A second notice tumbles out from the cart. Leave the street empty.
    p.creak(m,92.3,.346,-15.,.43,182,111,send=.55)
    for f,pos,d,k in [(78,-.23,-22.,.939),(89,-.29,-21.,1.248),
                      (104,-.25,-19.,1.217),(119,-.09,-16.,1.074),(139,-.36,-15.,.79),
                      (154,-.43,-22.,.93)]:
        p.cloth(m,f,.247/k,d,pos,"linen",fold=.43,send=.29)
        p.arc(m,f-.19,.134/k,d-1.,pos,711,4641,173,send=.28,shade=.71)
        p.hit(m,f+.63,"hide",d-3.,pos,k,damp=.54,sharp=.28,send=.29)
    p.paper(m,112,-15.,-.18,.821,fold=0,send=.34)
    p.spill(m,112,.238,28,-18.,-.19,447,1546,material="water",width=.13,send=.27)
    p.draught(m,124,.564,-17.,.11,183,581,drag=.59,send=.186)
    p.paper(m,134,-12.,.09,1.087,fold=1,send=.11)
    p.arc(m,134,.151,-15.,-.05,640,4654,312,send=.11,shade=.29)
    mantle(m,-22.,.39)
    m.space(1.367,.051,.57,2228)


SCENES={f.__name__:f for f in (ev_extinction,ev_collapse,ev_first_death,ev_half_dead)}
