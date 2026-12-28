"""Field notes and off-air sound for the public broadcasts."""
import numpy as np
from field8 import edge,secs,TAU,SR,band
from sound_modern8 import pulse,rubber,shoes,backwards,switch,phone,ceiling
from sound_modern8_ward import circulation,metronome
from sound_modern8_home import neighbour,compressor,crt


def hi_blackhole(m):
    # The small black-box preview has a little mechanical iris, within
    # inches of our mic. Voices and flashbulbs are beyond Camera B.
    t=m.clock
    f=1.+30*t
    gain=np.interp(f,[1,14,22,26,42,53,71,120,150],[.88,.64,.312,.248,.321,.39,.81,.73,.63])
    amp=np.sin(t*TAU*49.78)+.61*np.sin(t*TAU*99.56)
    m.add(1,(amp+1.6*m.noise(m.duration,114,625))*gain,-23.,.473,.654)
    m.fx("sleeve",1,-17.,-.62,.126,.882,1.137,.257,.326)
    m.fx("chair",7,-16.,.58,.712,1.664,.784,.361,.478)
    m.fx("gallery",14,-17.,-.492,3.637,4.392,.917,.43,.582,211,2572)
    m.fx("pen",28,-14.,.196,.533,1.429,.754,.2,.773,213,4497)
    m.modal(28.41,713.,.174,-20.,.171,.246,(1.,1.97,2.194),.795)
    m.fx("intake",43,-20.,.143,.083,.837,.712,.273,.657,257,3186)
    m.fx("dial",45,-13.,-.187,.026,.613,.918,.184,.604)
    m.fx("photocall",48,-15.,-.471,4.977,5.513,1.39,.171,.177)
    m.fx("photocall",54,-14.,-.421,.042,.927,.87,.331,.482,197,3671)
    m.fx("gallery",62,-13.,-.26,5.521,7.476,1.097,.724,.554)
    m.fx("photocall",69,-11.,-.641,2.629,3.454,1.116,.258,.233)
    m.fx("gallery",74,-17.,.368,8.514,10.714,1.019,.192,.631,174,4227)
    m.fx("photocall",83,-19.,-.372,5.483,6.528,.907,.312,.34,324,3441)
    m.fx("photocall",98,-12.,.531,9.344,11.869,1.026,.561,.654,171,3881)
    m.fx("gallery",113,-13.,-.237,12.26,14.334,1.032,.241,.594)
    m.fx("photocall",116,-16.,-.37,11.7,13.327,.787,.553,.659,233,4501)
    m.fx("gallery",134,-18.,-.521,12.928,13.921,.914,.276,.521,222,3114)
    m.fx("photocall",149,-13.,.419,.067,.71,.946,.306,.517)
    m.space(.862,.029,.476,4031)


def hi_mars(m):
    # The count is audible over the controller's shoulder. The reply
    # comes back on the wired PA over a hot, very narrow desk channel.
    t=m.clock
    f=t*30.+1.
    hum=.4*np.cos(t*TAU*119.27)+.626*m.noise(m.duration,148,640)
    m.add(1,hum+.426*m.noise(m.duration,737,3543),-25.,-.442,.563)
    for frame,lo,hi,db in ((2,.243,.707,-14.),(19,.741,1.256,-15.),(36,1.237,1.911,-14.)):
        m.fx("lander",frame,db,.378,lo,hi,.953,.035,.23,101,4513)
    m.fx("shudder",12,-19.,-.12,.317,.737,.813,.038,.192,197,2867)
    hiss=m.noise(m.duration,517,2561)
    carrier=np.interp(f,[1,21,22,26,33,44,48,50,81,85,87,145,152,160],
                         [0.,0.,1.,.436,.176,.074,.84,.297,.437,.68,0.,0.,.74,.426])
    m.add(1,hiss*carrier,-20.,-.233,.419)
    for at,k in ((26.,931.),(30.,935.),(112.,1372.)):
        pulse(m,at,.068 if at<60. else .139,k,-18.,-.458,.006,.018,.438)
    m.fx("chair",42,-15.,.614,.713,1.722,.656,.36,.496)
    m.fx("lander",50,-7.,-.197,2.296,4.183,1.041,.228,.496,312,3694)
    m.fx("lander",52.29,-19.,.319,2.296,4.183,1.041,.228,.536,433,1980)
    switch(m,54,-20.,-.423,1.18)
    m.fx("gallery",60,-19.,.656,8.491,12.819,.95,.27,.681,311,2487)
    m.fx("bleachers",61,-24.,-.287,5.564,6.913,.892,.347,.821,293,2674)
    m.fx("strapfall",65,-15.,-.33,.109,.79,1.214,.192,.212)
    m.modal(65.21,237.,.132,-19.,-.28,.427,(1.,1.193,2.21),.478)
    m.fx("plastic",69,-20.,-.187,.191,.76,1.279,.24,.33)
    m.fx("bleachers",79,-26.,.531,3.163,3.94,1.016,.289,.641,821,4302)
    m.fx("bleachers",87,-7.,.021,2.439,2.95,1.091,.263,.42,117,6931)
    m.scuff(86.35,.082,-17.,.021,91,2401,.023,.26)
    m.fx("exhale",91,-13.,-.37,4.011,5.766,.937,.449,.214,131,3175)
    m.fx("bleachers",97,-20.,.341,8.063,10.614,.816,.153,.684,228,2543)
    m.fx("dial",120,-17.,.353,.094,.493,1.154,.116,.373)
    m.fx("gallery",123,-13.,-.39,5.618,7.556,.841,.41,.461,111,3662)
    m.fx("stamp",137,-12.,.19,3.172,3.76,.69,.18,.436,79,1593)
    m.fx("gallery",138,-11.,.417,12.694,14.672,1.17,.631,.524)
    m.space(.518,.018,.419,4146)


def hi_suez(m):
    t=m.clock
    f=t*30.+1.
    # A long zoom on the nearest shovel. A close pass on the mic as
    # the operator uncaps it from the shoulder of a heavy work shirt.
    wind=m.noise(m.duration,54,241)+.29*m.noise(m.duration,279,1387)
    env=np.interp(f,[1,22,41,68,96,112,120,126,132,150],[.56,.317,.47,.339,.48,.58,.61,1.,.946,.511])
    m.add(1,wind*env,-14.,-.36,.193)
    m.fx("dredger",1,-14.,-.23,.32,5.278,.863,.03,.461,63,2307)
    m.fx("shipquay",1,-21.,.453,5.362,9.841,.808,.035,.498,52,1813)
    m.fx("dredger",12,-16.,-.143,6.294,7.942,.796,.513,.431,149,2847)
    m.fx("scoop",23,-16.,-.364,.132,.982,.638,.319,.518,147,2302)
    m.fx("wetclay",31,-14.,-.442,9.421,10.046,.714,.262,.413,88,2446)
    m.modal(31.19,133.,.367,-15.,-.34,.574,(1.,1.618,2.103),.68)
    m.fx("dredger",41,-14.,-.271,11.381,13.322,.883,.813,.382,89,2901)
    m.scuff(54,.348,-19.,-.321,183,2493,.11,.571)
    m.fx("dredger",61,-16.,-.143,.063,1.832,1.053,.32,.481,81,2101)
    m.fx("yardcalls",71,-14.,.48,.967,1.846,.902,.388,.643,173,3036)
    m.fx("yardcalls",80,-15.,.31,5.239,6.046,.89,.356,.735,229,1982)
    m.scuff(84,.321,-18.,-.063,193,3877,.029,.476)
    m.fx("dredger",90,-11.,-.166,13.673,16.342,.784,.498,.47,71,2831)
    m.fx("scoop",98,-18.,-.289,.153,.871,.94,.298,.51)
    m.fx("photocall",107,-17.,.136,5.944,6.54,1.274,.16,.283,173,2437)
    m.fx("railpane",116,-14.,.418,4.752,6.401,.492,.277,.696,53,1817)
    m.modal(116.71,101.,1.163,-16.,.356,.204,(1.,1.125,2.163,2.973),.727)
    m.scuff(126,.346,-17.,.133,52,191,.127,.117)
    u=secs(.723)
    q=TAU*(157.74*u+.118*np.sin(9.37*u)-.142*np.sin(24.*u)*np.exp(-u*6.36))
    horns=np.cos(q)+.49*np.sin(2*q)+.247*np.sin(3.*q)+.13*np.sin(5.*q)
    m.add(141.78,edge(np.tanh(horns*1.673),.082,.307),-15.,-.674,.738)
    m.space(.734,.031,.403,3112)


def hi_redsky(m):
    # The close rustle comes from hot scraps of paper. Across the
    # inlet the bass travels further than the high crackle.
    t=m.clock
    f=t*30+1.
    wind=m.noise(m.duration,39,181)+.213*m.noise(m.duration,198,937)
    gust=np.interp(f,[1,14,22,27,41,52,68,97,111,124,137,148],[.84,.62,1.,.89,.477,.41,.54,.68,.54,.69,1.,.72])
    m.add(1,wind*gust,-17.,.077,.311)
    m.fx("landfall",2,-18.,-.69,.467,3.484,1.094,.228,.368,93,4065)
    m.fx("curtainzip",2,-17.,-.172,.064,1.394,.974,.466,.29,236,4782)
    m.fx("envelope",6,-16.,-.34,.736,1.523,1.19,.472,.396)
    m.fx("courtyard",15,-18.,.579,1.193,6.436,.811,.581,.652,59,873)
    m.fx("hack",15,-15.,-.217,.83,1.417,.872,.207,.427,168,1781)
    m.fx("twill",23,-12.,.37,.144,.923,.931,.364,.257)
    m.fx("shudder",34,-16.,-.233,.041,.613,.917,.231,.293,128,2513)
    m.fx("intake",40,-16.,-.172,.113,.754,.764,.243,.306,214,1768)
    # Two words catch in the cloth. Her second appeal carries out
    # to the phone when she turns toward the boats.
    m.fx("inlet",47,-12.,-.218,.112,.833,.99,.376,.314,157,2142)
    m.fx("envelope",54,-19.,.421,.991,1.617,1.38,.271,.286)
    m.fx("inlet",59,-9.,-.269,.89,1.927,1.023,.213,.393,197,2924)
    m.fx("passingsteps",73,-16.,.627,8.37,9.826,.791,.277,.444,157,1812)
    m.fx("chain",84,-17.,-.633,2.769,4.276,.889,.386,.571,158,3812)
    m.fx("landfall",94,-17.,-.481,8.12,11.557,.881,.684,.622,89,1826)
    m.modal(111,1486.,.143,-22.,.371,.36,(1.,1.017,1.147),.274)
    m.scuff(111,.189,-18.,.347,866,2716,.051,.491)
    m.fx("landfall",123,-15.,.287,13.692,16.959,.841,1.054,.434,101,4813)
    m.fx("wetclay",136,-14.,.561,10.017,10.468,.713,.194,.677,84,2251)
    m.modal(136.41,117.,.618,-17.,.47,.47,(1.,1.443,2.41),.721)
    m.scuff(137,.594,-13.,-.392,63,682,.041,.217)
    m.space(.684,.023,.38,3195)


def hi_liftoff(m):
    # Start at the far end of the seawall after the rest of the count.
    # It takes several more seconds to hear the launch across the water.
    t=m.clock
    f=t*30+1.
    m.fx("bleachers",1,-17.,.28,.281,3.917,1.122,.25,.362,188,3747)
    m.fx("landfall",1,-21.,-.418,2.367,6.912,1.206,.211,.373,77,2651)
    m.fx("lander",5,-11.,-.627,1.326,1.99,.838,.172,.614,398,2496)
    m.fx("lander",9.2,-17.,.466,1.326,1.99,.838,.172,.618,512,1830)
    m.scuff(6,.472,-16.,-.63,597,3439,.058,.31)
    switch(m,12,-14.,.614,.87)
    m.scuff(19,.071,-16.,-.631,171,1926,.006,.62)
    m.fx("bleachers",30,-12.,-.367,3.236,3.963,.96,.218,.743)
    m.fx("plastic",36,-9.,.507,.136,.817,.944,.241,.271)
    m.fx("strap",39,-14.,.418,.074,.72,1.2,.229,.328)
    m.fx("gallery",40,-17.,.321,8.539,12.617,.842,.371,.618,272,2862)
    m.fx("railpane",47,-14.,-.284,4.682,5.895,1.031,.307,.513,112,3917)
    m.modal(47.13,216.,.314,-14.,-.325,.42,(1.,1.292,3.13,3.237),.426)
    m.fx("photocall",58,-15.,.351,5.712,6.578,1.119,.311,.131,182,3265)
    m.fx("causeway",74,-9.,-.372,.018,1.795,.97,.129,.431,156,4777)
    m.fx("apron",94,-17.,.123,.463,4.041,.821,.174,.43,54,1104)
    m.fx("bleachers",110,-15.,.34,5.641,9.746,1.031,.38,.624,217,3347)
    m.fx("gallery",118,-16.,-.312,12.596,14.486,.973,.593,.583,301,4128)
    m.fx("intake",128,-12.,.187,.039,.917,.931,.246,.246)
    m.fx("dial",143,-13.,-.048,.114,.731,.838,.276,.167)
    m.fx("strapfall",144,-18.,-.064,.071,.626,1.273,.278,.173)
    # Sub-bass arrives last, a slowly rising shock front. The automatic
    # limiter below it spits as the phone loses the nearby conversations.
    env=np.interp(f,[1,92,99,110,124,137,141,155,160,169,180],
                    [0.,0.,.117,.17,.213,.254,.34,.42,.621,.961,1.])
    low=m.noise(m.duration,34,152)
    hiss=m.noise(m.duration,131,534)
    grit=m.noise(m.duration,436,2177)
    flutter=np.interp(t,np.arange(0,m.duration+.04,.04),
                       m.rng.uniform(.34,1.,len(np.arange(0,m.duration+.04,.04))))
    core=(low+.42*hiss+.23*grit*flutter)*env
    m.add(1,np.tanh(core*2.137),-6.,.137,.443)
    m.add(1,np.diff(np.r_[0.,np.tanh(6.71*core)])*flutter*env,-16.,-.381,.237)
    m.space(.661,.042,.36,2954)


def _report(m,at,direction,size,db,hard=False):
    # Each pressure wave has a sharp near reflection from the water
    # and a more diffuse reflection from the buildings behind us.
    name="display"
    if hard:
        m.fx(name,at,db,direction,15.791,16.921,size,.226,.519,61,4671)
    else:
        m.fx(name,at,db,direction,.346,1.327,size,.17,.574,121,3577)
    t=secs(1.133/size)
    r=m.noise(len(t)/SR,54*size,164*size)
    r+=.48*m.noise(len(t)/SR,157,669)*np.exp(-t*7.73)
    r*=np.exp(-t*6.387*size)
    m.add(at+.102,edge(r,.003,.134),db-1.5,.797*direction,.638)
    m.add(at+4.483/size,edge(r,.023,.258),db-11.,-.747*direction,.397)


def hi_250(m):
    # The bursts are visible a little under a second before the wave
    # reaches the boardwalk. The first shell at 210 m is a clean sync.
    m.fx("landfall",1,-18.,-.521,8.141,10.337,.911,.528,.658,61,1787)
    m.fx("bleachers",1,-17.,.631,.581,3.944,.773,.432,.668,232,2776)
    m.fx("gallery",8,-15.,-.219,12.84,14.766,1.133,.354,.447)
    m.fx("display",9,-23.,.18,4.693,5.953,1.732,.29,.638,401,2791)
    m.fx("inlet",18,-12.,.423,.177,.889,1.183,.311,.258,247,4372)
    m.fx("strapfall",28,-13.,.217,.204,.943,.875,.171,.358)
    m.fx("landfall",41,-17.,-.678,14.183,16.882,1.338,.561,.451)
    m.fx("shipquay",44,-19.,-.517,3.663,6.831,1.149,.547,.523,81,1933)
    m.fx("display",55,-18.,.371,11.232,13.437,1.291,.39,.64)
    m.fx("bleachers",66,-20.,.28,6.731,11.832,1.031,.642,.424,163,3312)
    m.fx("gallery",82,-14.,-.57,12.797,14.564,.862,.421,.367)
    m.fx("passingsteps",91,-16.,.37,.442,1.519,.827,.417,.248)
    m.fx("gallery",99,-16.,.266,5.831,7.266,1.14,.319,.451,216,3952)
    m.fx("knock",108,-11.,-.487,.172,.778,.733,.133,.323)
    m.modal(108.37,163.,.243,-15.,-.413,.497,(1.,1.432,2.127),.53)
    m.fx("display",118,-16.,-.035,12.166,14.05,1.237,.246,.359)
    m.fx("railpane",135,-16.,.26,4.864,5.73,1.214,.217,.614)
    # The small shells are mostly invisible in the rolling pressure
    # of the last three salutes. Phone overload is local to the end.
    for r in [(30,-.336,.91,-11.),(46,.462,1.137,-13.),(56,-.159,1.119,-15.),
              (74,-.593,.947,-12.,True),(81,.61,.928,-13.),(94,.241,.887,-14.),
              (97,-.153,1.316,-15.),(107,-.659,.82,-12.,True),(118,.631,1.381,-13.),
              (122,.37,.829,-10.),(135,-.446,.779,-10.,True),(138,.146,1.138,-15.),
              (141,.441,1.312,-14.),(143,-.52,1.45,-15.),(146,.4,.918,-7.,True)]:
        _report(m,*r)
    m.space(.954,.054,.477,2843)
    start=round(4.469*SR)
    clip=m.track[start:]
    a=np.minimum(1.,secs(len(clip)/SR)*15.)[:,None]
    clip[:]=clip*(1.-a)+.217*np.tanh(6.15*clip)*a


cues={
    'hi_blackhole': hi_blackhole,
    'hi_mars': hi_mars,
    'hi_suez': hi_suez,
    'hi_redsky': hi_redsky,
    'hi_liftoff': hi_liftoff,
    'hi_250': hi_250,
}
