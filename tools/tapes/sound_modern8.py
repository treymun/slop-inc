"""Domestic, street and broadcast recordings. Cue positions are one-based."""
from field8 import secs, edge, band, take, SR, TAU
import numpy as np


def bath(m,air,pipe,fan=-25.,pitch=.88):
    t=m.clock
    # The blade is missing a tooth. A second shadow pulley turns at 50 Hz.
    rot=49.63*t+np.sin(t*1.16)*.157
    motor=.66*np.sin(TAU*rot)+.28*np.sin(TAU*rot*4.)+.16*np.sin(TAU*rot*7.04)
    hiss=m.noise(m.duration,100,321)*(.61+.35*np.sin(t*3.75))
    m.add(1,motor+.23*hiss,-33.,.51,.166)
    m.add(1,(.8*m.noise(m.duration,65,490)+.26*m.noise(m.duration,509,1160))*air,-21.+18.*np.log10(np.max(air)), -.16,.26)
    m.add(1,m.noise(m.duration,260,2820)*pipe,-23.+20.*np.log10(max(.01,np.max(pipe))),-.56,.49)
    m.fx("extractor",1,fan,.68,.74,7.26,pitch,.01,.34,49,3369)


def bowl(m,f,pan,k=1.,level=-14.):
    # Short pulse with a descending ceramic ring. Avoid turning a real
    # droplet into the rhythmic plink of a UI notification.
    m.fx("splash",f,level,pan,6.91,7.8,k,.394,.47,140,9231)
    m.modal(f,1227.*k,.105,level-8.,pan,.31,(1.,1.51,2.45,3.113))
    m.modal(f,514.*k,.38,level-12.,pan,.52,(1.,1.37,3.573),.68)


def sy_rash(m):
    t=m.clock
    pulse=np.interp(t,[0,1.65,1.73,1.94,2.38,4.99],[1.,.91,.18,.51,.11,.035])
    bath(m,.86-.39*pulse,pulse,-23.,1.1)
    m.fx("splash",1,-21.,-.59,1.49,3.17,.87,0.,.43,314,4700)
    m.fx("gown",16,-16.,.14,.67,1.67,1.04,.27,.42)
    for f,k,pan in [(24,1.,-.17),(28,.78,-.14),(37,.86,-.15),(99,.79,.28),(113,1.12,.31)]:
        m.scuff(f,.151*k,-18.5 if f<70 else -24.,pan,251,4570,.041,.24)
    m.fx("spigot",52,-12.,-.45,.45,1.47,.82,.47,.53)
    m.modal(55,211.,.46,-15.,-.51,.72,(1.,1.76,4.34,5.74))
    m.fx("strap",82,-20.,.13,.22,1.23,1.27,.38,.28,210,4100)
    m.fx("inhale",105,-10.5,.06,.03,.947,1.08,.27,.49,119,6700)
    m.fx("gown",112,-16.,.02,1.75,3.51,1.16,.37,.26)
    bowl(m,131,-.32,.83,-12.)
    m.space(.67,.009,.68,4930)


def sy_haemophilia(m):
    t=m.clock
    bath(m,.57+.37*np.cos(t*1.23),.22,-23.,.78)
    m.fx("street",1,-29.,-.64,.02,1.61,.62,.32,.17,70,569)
    m.fx("envelope",10,-16.,-.22,.53,1.63,1.18,.25,.33,330,6430)
    bowl(m,17,.08,1.31,-17.)
    m.fx("intake",27,-17.,-.02,.024,.759,.89,.31,.29,141,3391)
    m.fx("writing",37,-21.,-.15,.14,.87,.68,.19,.24,499,3800)
    m.scuff(49,.49,-18.,.29,414,3400,.041,.39)
    m.fx("gown",56,-14.,-.17,.58,2.35,.92,.19,.23,81,5345)
    m.fx("spigot",92,-18.,.48,3.05,3.74,.861,.299,.32,123,4370)
    m.modal(94,466.,.42,-21.,.5,.74)
    m.fx("catch",104,-12.,.07,.03,1.34,.982,.24,.39,116,4631)
    m.fx("envelope",117,-19.,-.24,2.13,2.925,1.22,.11,.16,260,3600)
    m.fx("inhale",134,-15.,-.13,.98,2.19,1.16,.26,.5)
    bowl(m,134,-.16,1.03,-18.)
    m.space(.72,.011,.59,4645)


def ab_drug(m):
    t=m.clock
    bath(m,1.+.28*np.sin(t*.86),.19,-22.,.92)
    m.fx("envelope",13,-13.,-.45,.73,1.98,1.4,.31,.16,420,7600)
    m.fx("writing",21,-22.,-.27,6.07,6.75,1.14,.21,.18,410,5201)
    for at,db,pan in [(36,-20.,-.32),(39,-17.,-.19),(41,-23.,-.17),(63,-24.,-.11),(67,-19.,.09),(71,-17.,.11)]:
        for i in range(3):
            m.modal(at+i*.38,865.*m.rng.uniform(.88,1.17),.076,db-i*2.,pan,.88,(1.,1.67,3.348),.33)
    m.fx("catch",50,-12.,-.24,.56,1.18,.84,.16,.44,96,1300)
    m.fx("splash",50,-16.,-.24,.17,.88,.51,.32,.33,71,1040)
    m.fx("stopper",76,-9.,.07,.04,.89,1.19,.195,.55)
    m.modal(76,313,.19,-11.,.12,.9)
    m.fx("spigot",80,-13.,.38,2.99,4.12,1.11,.354,.56)
    for i in range(17):
        m.modal(80+1.79*i-.045*i*i,340+2.5*i,.055,-20.-.74*i,.3+.024*i,.62,(1.,1.9,4.62))
    m.fx("gown",95,-16.,-.18,.06,.94,1.04,.09,.3)
    m.fx("hack",102,-9.,-.2,.79,1.524,.78,.235,.48,69,3990)
    m.fx("pant",118,-14.,-.09,.21,1.47,1.07,.17,.57)
    m.fx("croak",136,-7.,-.29,.29,1.615,.874,.217,.53,89,3920)
    m.fx("splash",174,-17.,.39,6.06,7.86,.64,.75,.72,128,2250)
    m.space(.55,.012,.58,3620)


def perform(m):
    scenes={"sy_rash":sy_rash,"sy_haemophilia":sy_haemophilia,"ab_drug":ab_drug,
            "ns_prague":ns_prague}
    scenes[m.tid](m)



def pulse(m,at,d,hz,level,pan,attack=.003,release=.03,send=.24):
    x=secs(d)
    y=np.sin(TAU*hz*x)+.14*np.sin(TAU*hz*2.*x)+.18*np.sin(TAU*hz*3.01*x)
    m.add(at,edge(y,attack,release),level,pan,send)


def ns_prague(m):
    t=m.clock
    vent=(.22*np.sin(TAU*97.47*t)+.82*m.noise(m.duration,68,393)+.19*m.noise(m.duration,701,1880))
    m.add(1,vent*np.interp(t,[0.,2.6,3.1,3.6,4.8,5.6,6.4,7.2],[.63,.69,.41,.59,.38,.45,.94,1.]),-20.,.12,.41)
    m.fx("extractor",1,-24.,.27,.166,6.99,.833,.131,.34,99,1790)
    m.fx("writing",12,-19.,-.37,.029,.891,.64,.17,.32,371,5310)
    m.fx("twill",21,-23.,-.37,.05,.85,.82,.36,.41,191,4700)
    def receiver(start,length,rate):
        # A coin-sized motor on a resilient foot. The case briefly
        # lifts off the desk and its different resonances beat together.
        x=secs(length)
        curve=np.clip(np.minimum(x/.051,(length-x)/.069),0.,1.)
        turns=np.cumsum((73+rate*curve+1.71*np.sin(63*x)))/SR
        a=TAU*turns
        jitter=m.noise(length,384,2900)
        edge_burst=(np.cos(a)**23)*jitter
        buzz=.37*np.sin(a)+.45*np.sin(2*a)+.11*np.sin(3*a)+.045*np.sin(7*a)+.54*edge_burst
        m.add(start,edge(buzz*curve,.022,.037),-14.,-.36,.57)
        m.modal(start+.37,178.,.16,-21.,-.31,.68,(1.,1.39,3.53,5.17))
        m.modal(start+length*30-.38,146.,.149,-21.,-.36,.61)
    receiver(26,.418,51.)
    receiver(48,.946,46.)
    m.fx("gown",45,-26.,-.18,1.49,2.66,.92,.41,.37,129,4210)
    m.fx("dial",68,-12.,-.36,.036,.493,1.19,.17,.38,131,5220)
    pulse(m,78,.075,1662.,-22.,-.34)
    m.fx("leather",82,-22.,-.35,.22,1.27,.836,.29,.26,230,3770)
    # Behind a locked door and again in the monitor speaker, too soon.
    for f,db,pan,speed_ in ((91,-13.,.66,.66),(100,-19.,.21,1.16)):
        m.fx("knock",f,db,pan,.0,1.31,speed_,.306,.89,76,1540)
        m.modal(f,107.*speed_,.61,db-3.,pan,.69,(1.,1.82,3.2),.84)
    m.fx("hinge",117,-14.,.68,.0,1.51,.76,.71,.69,100,3650)
    m.fx("soles",116,-19.,-.13,2.45,3.35,.79,.31,.63)
    m.fx("spring",126,-17.,.55,.027,1.,.92,.231,.31)
    m.fx("sleeve",133,-19.,-.14,1.43,2.51,.88,.19,.27)
    m.fx("lock",139,-17.,.46,.015,.747,.83,.261,.39)
    m.fx("envelope",150,-16.,.47,2.78,3.689,.87,.34,.36)
    m.fx("stamp",161,-8.,.51,4.27,5.1,.86,.12,.52,81,4910)
    m.modal(161,146.,.13,-16.,.43,.83,(1.,1.93,3.71))
    m.fx("writing",166,-18.,.41,.32,1.07,.72,.29,.58,379,6800)
    m.fx("envelope",168,-18.,.44,.45,1.56,1.24,.32,.46,128,6800)
    m.fx("china",178,-14.,.48,.04,.94,.53,.325,.46,42,7100)
    m.modal(178,263.,.17,-16.,.39,.63)
    m.fx("strap",194,-21.,.11,.41,1.17,1.19,.32,.32)
    m.fx("intake",195,-16.,-.04,.03,.88,1.15,.34,.59,187,3291)
    m.fx("dial",202,-18.,.26,.02,.61,.82,.18,.41)
    pulse(m,205,.44,439.,-24.,.21)
    m.modal(214,577.,.079,-15.,.32,.73)
    m.space(.66,.009,.61,3080)

