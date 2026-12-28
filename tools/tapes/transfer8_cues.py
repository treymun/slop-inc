"""Recording provenance for the Slop Inc. collection.

Read the slate before handling a specimen. The acting clock always starts
on frame 1 at 30 Hz, including for a print pulled down at 18 Hz. Explicit
stage cues override the prior edition and laboratory notes below.
"""
from bisect import bisect_left
import re
import zlib

import numpy as np

# Recovered start positions of the original cassettes. The remaining tapes
# had no tracking rolls before recording and use the original camera seed.
COUNTERS = dict(ab_bite=1765, ab_drug=1273, ab_lab=502, ab_prion=2801,
    ab_risen=2005, ev_anarchy=743, sy_abscesses=2503, sy_coughing=3383,
    sy_haem_shock=3148, sy_insanity=2809, sy_internal_haem=1236,
    sy_organ_failure=1290, sy_pulm_oedema=1525, sy_seizures=1625,
    sy_sneezing=2428, sy_systemic_inf=3005, sy_vomiting=3204,
    tx_air=1305, tx_barn=397)

# Origin, condition of its recording head and condition of the same subject's
# surviving print (100 = approved pilot stock). Contact words are matched
# only to actual timed production cues. A quiet room stays quiet.
SHEETS = """
sy_nausea           kitchen   93 108 kettle|lid|porcelain|rope
sy_coughing         office   103 115 chair|desk|boot|scrape
sy_rash             mirror    79  93 tap|glass|canvas
sy_insomnia         bedside  112 126 clock|lamp|plastic|wood
sy_cysts            bedside   81 102 mattress|spring|flame
sy_anaemia          home      85 112 wood|clink|flue
sy_vomiting         hall     114 122 cup|bowl|knock
sy_pneumonia        ward      95  98 rail|tin|creak
sy_sneezing         hall     103 113 seat|flex|impact
sy_sweating         kitchen   91 110 motor|fan|strap
sy_skin_lesions     ward      76  83 clock|table|metal
sy_paranoia         corridor 121 128 latch|door|snap
sy_seizures         corridor 117 129 trolley|cart|impact
sy_hypersens        home      86 108 bulb|filament|light|wire
sy_abscesses        bedside   87  94 paper|envelope
sy_haemophilia      mirror    76 101 tap|basin|button
sy_tumours          corridor  94 108 phone|receiver|fabric
sy_fever            bedside   89 109 ice|glass|earth
sy_pulm_fibrosis    corridor 103 112 wheel|trolley|wire
sy_pulm_oedema      ward     103  90 ring|curtain|rope
sy_diarrhoea        corridor 113 120 bang|door|thud
sy_immune_supp      ward      70  91 fan|vent|cloth
sy_insanity         office   119 132 desk|drawer|strike|camera
sy_paralysis        home     109 105 television|switch|buzz
sy_internal_haem    office   116 118 folder|knock|drop
sy_systemic_inf     ward     113 130 camera|latch|snap|snag
sy_necrosis         cold      94  81 tag|metal|lamp
sy_haem_shock       kitchen  112 131 spoon|shell|impact
sy_coma             ward      83 119 cable|knock|roller
sy_organ_failure    hall     127 134 machine|power|stop|cut
tx_air              terminal  87 111 bell|turbine|door
tx_water            kitchen  100 102 glass|cup|tile
tx_rodent           loft     114 124 scuff|paper|scratch
tx_insect           bedside  103 114 insect|wing|nail
tx_barn             loft     122 117 latch|wing|knock
tx_blood            bedside   76  85 tray|metal|clink
ab_cold             cold      89 116 compressor|motor|wind
ab_heat             home      90 112 fan|motor|board
ab_lab              ward      82  96 relay|instrument|chime
ab_drug             mirror    87  93 foil|cork|bottle
ab_spore            loft     122 119 pipe|wood|crack
ab_hive             corridor 112  97 breaker|switch|buckle
ab_prion            ward     102 118 spring|pendulum
ab_risen            cold     100 131 case|camera|impact
ab_bite             corridor 119 114 receiver|buckle|phone
ab_horde            corridor 129 132 wheel|scrape|split
ev_spread           terminal  90 114 belt|bell|hull
ev_discovered       home     113  78 click|remote|book
ev_lockdown         terminal  94  98 board|clack|chain
ev_research         ward      73  81 vent|hiss|china
ev_hospitals        ward     105 110 trolley|wheel|nave
ev_anarchy          street   124 127 glass|shutter|slam
ev_collapse         office   108  86 phone|quill|ring
ev_graves           hall      93 105 rink|plank
ev_cure             hall      74  90 ticket|counter|boot
ev_extinction       street   125 133 stop|motor|last
ev_first_death      bedside   83 100 clock|tick|cot
ev_all_infected     office   128 121 radio|squelch|horn
ev_cure_half        office    85  86 disk|chalk|tap
ev_half_dead        street   107 114 car|bus|gas
hi_blackhole        pool      69 100 shutter|flash
hi_redsky           handset   94 100 ash|coat|hand
hi_liftoff          outside   92 100 rumble|launch|roar
hi_mars             pool      76 100 headset|chair|desk
hi_suez             outside   91 100 rope|winch|cable
hi_kickoff          stadium   91 100 stomp|crowd|foot
hi_250              handset  104 100 shell|flare|report
hi_eclipse          handset   83 100 wind|breath|sun
hi_luxor            handset  102 100 sand|wind|dust
hi_losangeles       stadium   87 100 flare|crowd
hi_apophis          handset  105 100 tripod|knock
hi_transatlantic    street   100 120 grass|rigging|wire
hi_peace_day        street   100  96 march|drum|cheer
hi_prohibition      street   100 113 wood|stave|split
hi_suffrage         street   100  89 paper|banner|cloth
hi_wireless         home     100 107 valve|switch|click
hi_tutankhamun      loft     100 123 stone|dust|brick
"""
NOTES = {key:(place,int(a)*.01,int(b)*.01,pattern)
         for key,place,a,b,pattern in (line.split() for line in SHEETS.strip().splitlines())}


def stock_tint(spec):
    """Dyes from the original release. Keep dusk and interior lamps distinct."""
    film = spec.get('film',{})
    if film.get('tint'):
        return film['tint']
    place, setup = spec.get('set'), spec.get('set_opts',{})
    mist = setup.get('mist')
    if isinstance(mist,dict) and mist.get('c') and mist['c'][2]<.7:
        return 'gas'
    if place in ('dugout','aidpost'):
        return 'amber'
    if setup.get('time')=='night':
        return 'night'
    if setup.get('time')=='dusk' or place=='nomansland':
        return 'rose'
    return 'sepia'


# Direction of travel on the first intact field. The same terminal
# machine loses hold low down, while recordings from the service desk
# often exhibit upper skew. Keep the date burn and item marks legible.
# Each profile describes centre, rows/s, half-width and locking time.
THREAD = {
    "mirror": (.04,.473,.064,.125), "home": (.767,-.225,.041,.175),
    "office": (.111,-.38,.085,.241), "hall": (.591,.62,.039,.137),
    "kitchen": (.088,.13,.049,.114), "loft": (.657,-.48,.061,.189),
    "corridor": (.062,.438,.091,.176), "bedside": (.76,-.68,.049,.115),
    "terminal": (.695,.542,.059,.147), "cold": (.104,.32,.107,.184),
    "ward": (.165,-.717,.033,.184), "street": (.563,.706,.083,.228),
    "sy_seizures": (.672,-.412,.057,.177),
    "sy_paranoia": (.122,.25,.11,.181),
    "sy_tumours": (.75,-.42,.025,.137),
    "ev_discovered": (.066,-.37,.035,.121),
    "ev_lockdown": (.786,-.33,.031,.217),
    "ab_horde": (.124,-.454,.107,.245),
    "ab_spore": (.069,.522,.043,.12),
}


def thread_map(tid):
    place=NOTES[tid][0]
    return list(THREAD.get(tid,THREAD.get(place,(.104,.32,.107,.184))))


def editing(cfg, meta, spec):
    """Resolve each transfer independently. Both editions can share the same ID."""
    tid, medium = meta['id'], cfg['medium']
    if (medium,tid) in [('film','hi_versailles'),('vhs','ns_berlin'),('phone','hi_notredame')]:
        return cfg
    if medium=='vhs' and tid=='ab_risen' and meta['frames']==330:
        return cfg
    film = medium=='film'
    physical = spec.get('film' if film else 'vhs',{})
    place,tape_grade,film_grade,words = NOTES.get(tid,('field',1.,1.,'click|impact|latch|switch'))
    mode = physical.get('mode','normal')
    damage = float(physical.get('violence',.2))
    cues = [(int(frame),str(text).lower()) for frame,text in meta.get('sound8',[])
            if 0<int(frame)<=meta['frames']]
    end = float(cfg['duration'])
    def at(frame):
        return round((int(frame)-1)/30.,6)
    def choose(key,default=None):
        frame=cfg.get(key,default)
        if frame and 1<=int(frame)<=meta['frames']:
            cfg.setdefault(key+'_at',at(frame))
    def look_for(expression):
        return [n for n,text in cues if re.search(expression,text)]
    recorded = look_for(words)
    hit = next((n for n in recorded if 12<n<meta['frames']-10), None)
    cfg.setdefault('wear',round(min(1.34,film_grade if film else tape_grade),3))
    cfg.setdefault('origin',place)
    cfg.setdefault('mode',mode)
    cfg.setdefault('source_edits',len(physical.get('cuts',[])))
    # An edit in the negative is a physical cut. Do not infer one from
    # instructions such as "the light cuts out" or from a character's action.
    cuts = sorted(set(int(n) for n in cfg.get('cuts',[]) if 1<int(n)<=meta['frames']))
    if film:
        cfg.setdefault('dye',stock_tint(spec))
        cfg.setdefault('joins',[min(len(meta['indices'])-1,bisect_left(meta['indices'],n)) for n in cuts])
        if physical.get('event_date'):
            cfg.setdefault('print_date',str(physical['event_date']))
        cfg.setdefault('edge_flare',round(max(.34,min(1.92,.80+2.5*(film_grade-1.))),2))
        cfg.setdefault('splice_strength',round(min(1.65,film_grade**2),2))
        flashes=cfg.get('shutters',look_for('magnesium|plate shutter|flashbulb|camera flash'))
        if flashes:
            cfg.setdefault('press_at',[at(i) for i in flashes[:2]])
        choose('grab',physical.get('grab'))
        choose('burn',physical.get('burnout',max(1,meta['frames']-11) if physical.get('end_burn') else None))
        if damage>=.4 and hit and 'grab_at' not in cfg:
            choose('kick',hit)
        if physical.get('dark') or spec.get('night'):
            cfg.setdefault('dark_stock',True)
        if mode=='coma' and not cfg['joins']:
            cfg['joins']=[round(len(meta['indices'])*frac) for frac in (.25,.5,.75)]
        return cfg

    for key in ('grab','strain','unravel','loss','flare','handset','packet'):
        choose(key)
    cfg.setdefault('counter',COUNTERS.get(tid,int(np.random.default_rng(
        zlib.crc32(tid.encode())).integers(60,3400))))
    if physical.get('clock',True) and physical.get('date'):
        cfg.setdefault('clock_date',physical['date'])
        cfg.setdefault('clock_start',physical.get('time','9:00:00 AM'))
    # The V6 clock advances at recording time, including the overnight
    # camera stops. Campaign clocks are added independently in the player.
    stop_frames=[int(x[0])+1 for x in physical.get('cuts',[])]
    cuts=sorted(set(cuts+stop_frames))
    if mode=='coma' and not cuts:
        cuts=[round(meta['frames']*i/4)+1 for i in [1,2,3]]
    if cuts:
        cfg.setdefault('restarts',[at(i) for i in cuts])
    if medium=='vhs':
        if tid=='ev_extinction':
            # The empty breakfast ends with a blue field, then a muted deck.
            cfg.setdefault('mute_at',cfg.get('loss_at',at(184)))
        if tid in NOTES:
            cfg.setdefault('thread_map',thread_map(tid))
        cfg.setdefault('pickup',round(min(1.20,.15+.54*tape_grade**2+.20*damage),2))
        if hit and (damage>=.30 or place in ('loft','street') or mode=='flash'):
            choose('strain',hit)
        elif cuts:
            choose('strain',cuts[0])
        choose('grab',physical.get('grab'))
        # A live operator can recover from a knock. Only lose vertical
        # hold through the end for an explicit signal loss, the original
        # terminal grabs or a grab in the last half second of footage.
        if 'grab' in cfg and 'grab_at' in cfg and cfg['grab_at'] < end-.50:
            # A rail impact and a later power cut are two events. Keeping
            # the vertical field unlocked between them hides the struggle
            # at the telephone. Recover, then lose sync at the last cut.
            loss=cfg.get('loss_at')
            if loss is None or loss-cfg['grab_at']>.48:
                cfg.setdefault('kick_at',cfg.pop('grab_at'))
                if loss is not None:
                    cfg['grab_at']=max(0.,loss-.236)
        stop=physical.get('signal_loss')
        if stop:
            choose('loss',stop)
            cfg.setdefault('unravel_at',max(0.,at(stop)-.40))
        if physical.get('end_glitch'):
            cfg.setdefault('grab_at',max(0.,end-.43))
            cfg.setdefault('loss_at',max(0.,end-.155))
        if 'grab_at' in cfg:
            cfg.setdefault('unravel_at',max(0.,cfg['grab_at']-.34))
        return cfg

    if medium=='cctv':
        station={'cold':'COLD ROOM','hall':'LOBBY','ward':'WARD','corridor':'HALL',
                 'terminal':'GATE','office':'OFFICE','loft':'STORE'}
        cfg.setdefault('camera',f"{station.get(place,'CAM')} {cfg['seed']%12+1:02}")
    if medium=='phone':
        photons=look_for('flash|sunlight|flame|rocket|flare|ignit|glare|glint')
        choose('flare',photons[0] if photons else None)
        choose('handset',hit)
    if medium=='stream':
        # Timed after the landing call, during the sports pan or when
        # a full press bank fires. The studio inserts survive the fault.
        loss={'hi_blackhole':98,'hi_mars':119,'hi_kickoff':82,'hi_losangeles':109}
        if tid in loss:
            choose('packet',loss[tid])
            if tid in ('hi_mars','hi_kickoff'):
                cfg['packet_sound']=True
    if medium in ('stream','cctv') or tape_grade>=.90:
        choose('packet',hit if hit else (cuts[0] if cuts else None))
    if physical.get('signal_loss'):
        choose('loss',physical['signal_loss'])
    return cfg

