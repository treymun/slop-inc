"""Hand-synchronised post scores for the silent reels. Sound sources are the
projection box, the 1930s covering track, and effects reconstructed from the
photographed action. No original synchronous location recording is implied.
"""
from field8 import secs, edge, band, take, SR, TAU
import numpy as np
import sound_archive8_practical as props


def projection(m,db=-18.,k=.85,pan=-.37):
    # Different spool diameters and distances from the projection box.
    leader=m.rng.uniform(.62,2.34)
    m.fx("running",1,db,pan,leader,11.74,k,.058,.19,83,3480)
    m.fx("booth",1,db-7.,-.77*pan,.58,9.22,k*1.07,.19,.34,83,2385)
    for f in m.sl.get("scan8",{}).get("cuts",[]):
        m.modal(f,428.,.063,db-1.,pan,.74,(1.,1.48,3.13))
        m.fx("case",f,db+1.,pan,.26,.64,1.31,.066,.19,93,6460)


def trench(m,db,k,pan):
    t=m.clock
    wind=m.noise(m.duration,41,294)+.24*m.noise(m.duration,405,1900)
    breath=np.clip(.8+.28*np.cos(2.17*k*t)-.11*np.cos(.89*t),.61,1.)
    m.add(1,wind*breath,db,pan,.16)
    # An uneasy fluctuating note from wind in a length of wire.
    phase=TAU*np.cumsum(k*189.7+2.4*np.cos(3.1*t)+2.*np.sin(1.76*t))/SR
    whine=np.sin(phase)+.54*np.sin(phase*2.066)+.09*np.sin(phase*4.326)
    m.add(1,whine*np.maximum(0.,breath-.701)**1.6,db-7.,-pan,.29)


def board(m,at,db,pan,k):
    m.fx("soles",at,db-1.,pan,.76,1.44,k,.29,.56,34,2200)
    m.modal(at,124*k,.39,db-1.,pan,.96,(1.,1.3,2.61,4.98),.63)
    m.scuff(at-.8,.163,db-6.,pan,97,2851,.019,.46)


def sy_coughing(m):
    projection(m,-16.,.89)
    trench(m,-21.,1.13,.49)
    board(m,10,-17.,-.46,.81)
    m.fx("intake",17,-15.,-.16,.06,.806,.87,.26,.36,140,3257)
    m.fx("gown",23,-20.,-.19,.52,1.38,.82,.24,.28)
    m.fx("dry",41,-7.,.05,.0,.72,.94,.275,.29,162,3390)
    m.fx("throat",63,-8.,.04,.0,.95,.93,.433,.33,144,3180)
    m.fx("strap",84,-18.,-.12,.38,1.29,.94,.28,.33,215,4100)
    m.modal(88,391.,1.,-18.,.32,.91,(1.,1.99,3.11,4.31),.45)
    m.fx("shudder",98,-17.,-.07,1.24,1.88,.91,.132,.21,104,3000)
    m.fx("hack",115,-9.,.13,.61,1.384,.86,1.04-.61,.44,149,2413)
    m.modal(122,533.,1.84,-14.,.49,.74,(1.,2.05,2.64,3.017,5.371),.64)
    m.modal(122.34,247.,1.2,-13.,.39,.33,(1.,2.161,4.69),.79)
    m.fx("winded",142,-15.,.18,2.69,4.38,.97,.25,.27,128,2670)
    m.space(.48,.023,.38,2880)


def ab_hive(m):
    projection(m,-18.,.822,.51)
    trench(m,-18.,.72,-.48)
    m.fx("extractor",1,-23.,.42,.46,7.29,.87,.1,.21,248,3910)
    m.fx("keychain",23,-13.,-.54,2.36,2.81,.59,.223,.32,150,4380)
    # The same pivot in three places. Give each some play before the
    # three sole strikes begin to line up to the millisecond.
    for p,lag,k in [(-.63,-1.5,.88),(.04,.07,1.),(.61,.91,.93)]:
        m.fx("strap",46+lag,-20.,p,.24,1.16,k,.31,.29,126,4200)
        m.modal(54+lag*.27,489*k,.34,-16.,p,.88,(1,1.86,3.12))
        m.fx("keychain",54+lag*.3,-17.,p,2.84,3.27,k,.19,.41,127,3500)
        m.fx("gown",115+lag*.11,-16.,p,.31,1.49,k*1.07,.51,.26,109,4310)
    for j,at in enumerate([68,96,138,157,178,198]):
        db=-19.+j*1.2
        for p,lag,k in [(-.46,-.76,.94),(.07,0,.85),(.43,.92,.98)]:
            board(m,at+lag*max(.045,1-j*.21),db,p,k)
        if j>=4:
            m.modal(at+.3,65.+j,.52,-11.,-.04,.54,(1.,1.56,2.13),.34)
            m.scuff(at,.33,-16.,.27,154,3970,.12,.28)
    m.space(.81,.024,.49,3260)


def ab_bite(m):
    projection(m,-20.,.98)
    trench(m,-22.,.94,.64)
    m.fx("splash",1,-28.,.47,.84,5.81,.53,.31,.48,184,1609)
    m.scuff(12,.453,-15.,-.52,415,4729,.023,.19)
    m.fx("strap",29,-14.,-.41,.01,1.215,.831,.32,.19)
    m.fx("gown",41,-22.,-.29,1.49,2.87,.82,.28,.54)
    m.fx("case",51,-12.,-.21,.03,.83,1.06,.13,.43,117,3470)
    m.fx("keychain",51,-11.,-.24,2.88,3.33,.81,.156,.45)
    m.modal(51,292,.34,-15.,-.19,.89)
    m.fx("winded",69,-15.,-.31,1.77,3.11,1.12,.28,.53,113,2590)
    board(m,93,-23.,.53,.821)
    m.fx("splash",96,-22.,.41,6.26,7.89,.77,.61,.51,141,2870)
    m.fx("soles",146,-16.,.61,.36,2.12,.78,.51,.63,104,3100)
    m.fx("intake",166,-14.,.22,.064,.672,.77,.21,.52,122,2560)
    board(m,171,-12.,-.32,.74)
    m.fx("gown",187,-19.,-.22,2.72,3.59,.716,.35,.44)
    board(m,193,-11.,.38,.95)
    m.space(.736,.017,.52,2820)


def perform(m):
    scenes={"sy_coughing":sy_coughing,"ab_hive":ab_hive,"ab_bite":ab_bite,
           "sy_anaemia":sy_anaemia,"sy_paranoia":sy_paranoia,"ab_heat":ab_heat,
           "ab_prion":ab_prion,"ab_cold":ab_cold}
    if m.tid in scenes:
        return scenes[m.tid](m)
    import sound_archive8_outpost as outpost
    if m.tid in outpost.SCENES:
        return outpost.SCENES[m.tid](m)
    import sound_archive8_history as history
    if m.tid in history.SCENES:
        return history.SCENES[m.tid](m)
    import sound_archive8_front as front
    if m.tid in front.SCENES:
        return front.SCENES[m.tid](m)
    import sound_archive8_harbour as harbour
    if m.tid in harbour.SCENES:
        return harbour.SCENES[m.tid](m)
    import sound_archive8_stores as stores
    if m.tid in stores.SCENES:
        return stores.SCENES[m.tid](m)
    import sound_archive8_ground as ground
    if m.tid in ground.SCENES:
        return ground.SCENES[m.tid](m)
    import sound_archive8_last as last
    if m.tid in last.SCENES:
        return last.SCENES[m.tid](m)
    import sound_archive8_office as office
    if m.tid in office.SCENES:
        return office.SCENES[m.tid](m)
    import sound_archive8_dugout as dugout
    if m.tid in dugout.SCENES:
        return dugout.SCENES[m.tid](m)
    import sound_archive8_ward as ward
    if m.tid in ward.SCENES:
        return ward.SCENES[m.tid](m)
    raise KeyError("Unscored period performance: "+m.tid)



def sy_anaemia(m):
    props.booth(m,-24.,1.027,-.25,focus=[(1,0),(32,-2),(77,-6),(124,-5),(178,-1)])
    props.air(m,-22.5,.47,[(1,-2),(42,0),(59,-1.6),(96,-8),(141,-6),(171,-3)],top=311)
    props.cloth(m,27,1.07,-16.,-.18,"wool",fold=.47)
    m.fx("hinge",31,-25.,-.43,.11,1.38,.71,.54,.38,52,1910)
    m.fx("leather",56,-16.,.22,.007,1.09,1.037,.22,.22)
    m.fx("twill",71,-13.,.17,0.,.40,.914,.174,.21,214,5270)
    m.fx("satchel",81,-8.,.31,.008,1.35,.79,.247,.37,73,5500)
    m.modal(81,113.,.41,-11.,.36,.7,(1.,1.48,3.66),.44)
    m.fx("buckles",85,-12.,.33,.21,.97,1.21,.18,.46,350,6300)
    m.modal(87,727.,.17,-23.,.39,.8,(1.,1.71,3.17))
    for f in [108,136,165]:
        m.modal(f,810.,.118,-22.,.36,.88,(1.,1.84,2.11),.27)
        m.modal(f+2.25,346.,.066,-26.,.32,.68,(1.,2.73),.14)
    props.creak(m,115,.51,-24.,-.27,261,138,send=.3)
    # A last release of air through the scarf, without a hard vocal onset.
    props.pick(m,"quiet",142,-14.,.075,1.28,.53,1.31,.79,.23,103,2270)
    props.cloth(m,157,.48,-22.,.04,"twill",fold=.36)
    m.space(.53,.013,.42,2960)


def sy_paranoia(m):
    props.booth(m,-25.,.847,.31,[(172,-20.)],width=2370)
    trench(m,-23.,.82,-.54)
    m.fx("splash",1,-23.,-.3,.41,2.25,.74,.25,.54,91,980)
    for i,(f,db,pan,k) in enumerate([(2,-18.,-.22,1.),(16,-15.,-.24,.94),(63,-15.,-.21,1.11),
                   (77,-13.,.19,1.08),(130,-15.,-.13,.83),(139,-12.,-.14,.89),(151,-11.,.28,.95)]):
        props.step(m,f,db,pan,k,"wet" if i<2 or i==5 else "plank",depth=.46 if i in (2,3) else .22,sole=i+1)
    m.scuff(26,.65,-16.,-.59,53,4340,.008,.77)
    m.fx("spring",26,-15.,-.17,.006,1.4,1.28,.258,.62,207,6200)
    m.fx("gate",43,-13.,-.08,.35,1.39,.84,.491,.57)
    m.fx("dial",89,-15.,-.12,.012,.791,.89,.19,.39)
    m.fx("coat",112,-14.,-.17,.19,1.466,.94,.34,.29,119,3660)
    m.fx("leather",133,-17.,.44,.01,1.58,.87,.22,.17)
    props.pick(m,"land",162,-11.,.04,.655,.18,.60,.86,.33,70,3200)
    props.hit(m,162,"panel",-9.2,.09,.94,sharp=.74,send=.52)
    props.creak(m,163,.25,-17.,.14,268,147,send=.3)
    m.fx("pant",171,-12.,.16,.11,.95,.89,.26,.2,160,3830)
    m.space(.56,.018,.48,3220)


def ab_heat(m):
    props.booth(m,-25.5,.929,.41,width=1970)
    t=m.clock
    gust=m.noise(m.duration,59,211)*(.54+.38*np.sin(2.5*t+1.))
    m.add(1,gust,-19.5,-.54,.16)
    m.fx("coat",6,-15.,-.35,.08,2.75,.78,.23,.18,186,3300)
    props.step(m,23,-11.,.06,.81,"plank",sole=3,depth=.21)
    m.fx("sleeve",47,-13.,.23,.43,1.361,.84,.35,.28,56,2851)
    # A passing bluebottle near the operator.
    x=secs(1.73)
    pitch=178.+25*np.sin(4.8*x)+16*np.sin(x*8.175)+2*np.sin(x*69.)
    phase=np.cumsum(pitch)*TAU/SR
    buzz=np.sin(phase)+.67*np.sin(2*phase)+.44*np.sin(3*phase)
    buzz+=np.sin(5*phase)*.35+.14*np.sin(7*phase)
    flight=np.tanh((x-.51)*5.)*.83
    buzz=(buzz*np.exp(-((x-.61)/.39)**2))[:,None]*np.sqrt(np.array([1.+flight,1.-flight]).T)
    m.add(47,edge(buzz,.14,.54),-28.,0.,.075)
    m.fx("keychain",82,-15.,-.19,2.14,2.811,.95,.436,.21)
    m.fx("sleeve",83,-18.,-.57,1.16,2.79,.78,.51,.13)
    props.step(m,101,-16.,.36,.98,"soil",sole=2,depth=.21,toe=.081)
    props.cloth(m,102,.62,-16.,.31,"sand",fold=.29)
    props.spill(m,102,.47,140,-19.,.27,120,2410,send=.13)
    m.fx("leather",119,-14.,.15,0,1.27,.88,.34,.24)
    props.hit(m,119,"hide",-13.,.19,.89,damp=.78,sharp=.35,send=.13)
    props.pick(m,"shudder",145,-14.,.06,2.475,.51,.69,1.08,.18,165,2840)
    m.space(.32,.018,.29,2770)


def ab_prion(m):
    projection(m,-22.,.794,-.43)
    trench(m,-22.,.74,.54)
    m.fx("sleeve",8,-20.,.48,.11,2.81,.83,.22,.28,133,3970)
    m.fx("tea",28,-12.,-.28,.0,1.04,.84,.407,.36,230,5800)
    m.fx("china",46,-15.,-.13,.07,.82,.68,.287,.57,210,6140)
    m.modal(46,823.,.29,-18.,-.11,.57,(1.,2.41,3.2),.63)
    m.fx("tea",63,-13.,-.14,.06,.985,1.02,.41,.54,67,3421)
    m.fx("twill",86,-17.,.23,.085,.96,.88,.29,.24)
    m.fx("hollow",101,-12.,.17,.037,1.182,.831,.389,.55)
    m.modal(101,158.,.4,-10.,.12,.51,(1.,1.66,2.87,5.19))
    m.fx("enamel",106,-13.,.22,.006,.744,.89,.079,.62)
    m.fx("hollow",110,-23.,.31,2.17,3.63,1.056,.247,.32,127,2202)
    board(m,116,-15.,-.44,.81)
    props.pick(m,"tins",127,-11.,.36,.595,.33,.96,.94,.56)
    m.fx("rattle",139,-12.,.31,.57,2.374,1.1,.32,.37,126,4870)
    m.fx("strapfall",163,-11.,-.24,.0,.935,.79,.298,.32,103,4210)
    m.modal(163,176.,.34,-12.,-.03,.68)
    m.space(.73,.015,.44,3260)


def ab_cold(m):
    props.booth(m,-25.,.748,-.37,width=2030)
    props.air(m,-18.,.56,[(1,-4),(20,-8),(52,-6),(69,-3),(79,0),(89,-3),(99,-8),(136,-6),(150,-8)],top=326)
    props.pick(m,"wearyworker",16,-18.,-.18,3.968,.26,.242,1.052,.11,141,2543)
    for j,f in enumerate([15,16.6,22.8,26.7,30.4,52.,54.1,56.1]):
        props.hit(m,f,"click",-20.+j%3,-.26,.67+m.rng.uniform(-.055,.055),sharp=.25,send=.14)
    props.pick(m,"shiver",52,-18.,-.16,1.55,.302,.32,1.126,.12,144,2351)
    m.scuff(65,1.28,-17.,.34,71,870,.4,.38)
    props.pick(m,"knock",86,-10.,.46,.305,.155,.362,.831,.47,59,4210)
    m.modal(86,158.,.4,-13.,.46,.79)
    props.spill(m,89,.672,142,-19.,.49,641,3715,width=.44,send=.09)
    props.cloth(m,96,.45,-17.,.24,"sand",send=.16)
    props.pick(m,"sleeve",92,-19.,.31,1.035,.26,.31,1.33,.27,590,3710)
    props.pick(m,"shudder",115,-12.,-.21,2.475,.41,.71,.906,.24,148,3300)
    props.pick(m,"soles",134,-14.,-.03,2.73,.17,.53,.79,.36)
    props.creak(m,134,.35,-18.,-.24,414,641,grain_rate=.014)
    props.spill(m,134,.285,42,-20.,-.21,655,2533,material="chips")
    # His hand slowly clasps the opposite sleeve. Only the shutter
    # startles him into letting it go.
    props.pick(m,"twill",12,-18.,-.18,.76,.29,.26,.777,.18,161,2683)
    props.cloth(m,35,.581,-20.,-.09,"wool",fold=.61,send=.11)
    props.pick(m,"coat",96,-17.,-.14,1.26,.229,.48,.913,.14,128,2678)
    m.space(.55,.026,.41,2500)
