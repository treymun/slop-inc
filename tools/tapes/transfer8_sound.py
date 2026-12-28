"""Short, authored transfer noises. All source programme and foley come from the supplied WAV."""
import math
import wave
from pathlib import Path

import av
import numpy as np

RATE = 48000
LIMIT = 10**(-1.5/20.)
REFERENCE = 10**(-3.1/20.)


def dbfs(samples):
    return round(20*math.log10(max(1.e-7, float(np.abs(samples).max()))), 4)


def load(path, seconds, rate):
    parts = []
    with av.open(str(path)) as media:
        if not media.streams.audio:
            raise ValueError(f'Missing programme audio in {path}')
        stream = media.streams.audio[0]
        if stream.cctx.rate != RATE or stream.cctx.channels != 2:
            raise ValueError(f'Expected stereo 48 kHz WAV at {path}')
        rs = av.AudioResampler(format='fltp', layout='stereo', rate=RATE)
        for frame in media.decode(audio=0):
            parts.extend(f.to_ndarray() for f in rs.resample(frame))
        parts.extend(f.to_ndarray() for f in rs.resample(None))
    need = round(seconds*RATE)
    data = np.concatenate(parts, axis=1)
    if not np.isfinite(data).all() or abs(data.shape[1]-need) > RATE/rate+4:
        raise ValueError(f'Expected {need} finite samples in {path}, got {data.shape[1]}')
    if data.shape[1] < need:
        data = np.pad(data, ((0,0),(0,need-data.shape[1])))
    return data[:,:need]


def _rumble(s, n, rng):
    # Slow, irregular drive-belt and bearing motion.
    knots = rng.normal(size=math.ceil(n/432)+2)
    noise = np.interp(s/432., np.arange(len(knots)), knots).astype('f')
    return noise - float(noise.mean())


def _fir(signal, hz, width=25):
    i = np.arange(width) - (width-1)*.5
    h = np.sinc(2*hz*i/RATE)*np.hanning(width)
    h = (h/h.sum()).astype('f')
    return np.convolve(signal,h,mode='same')


def _transport(t, s, cfg, rng):
    n = t.size
    rate = cfg['rate']
    belt = _rumble(s,n,rng)
    sound = .0025 * belt
    drive = t * (math.tau*rate)
    sound += .0027 * np.sin(4*drive+.17*np.sin(1.46*t))
    sound += .0014 * np.sin(7*drive+.13*np.sin(1.46*t))
    # Shuttle engagement and spring return at each exposed frame, with a
    # short decay. Two gates on the same reel can sound slightly different.
    u = np.arange(int(.023*RATE),dtype='f') / RATE
    hit = np.sin(math.tau*465*u)*np.exp(-u*270)
    hit += .42*np.sin(math.tau*1730*u)*np.exp(-u*480)
    hit += .51*np.sin(math.tau*182*u)*np.exp(-u*132)
    for i in range(int(rate*t[-1])+2):
        onset = (i+.22)/rate + .0022*math.sin(i*.49) + rng.normal(0,.00042)
        # Slight pressure fluctuation from an eccentric supply reel.
        tension = 1+.14*math.cos(i*.27)+.085*math.sin(i*1.57)
        for offset, level in ((0, .018),(.018,.010)):
            start = round((onset+offset)*RATE)
            m = min(n-start,len(u))
            if m<=0:
                continue
            rasp = rng.normal(size=m) * np.exp(-u[:m]*395)
            contact = (1.2*rasp+hit[:m]) * rng.uniform(.81,1.17)
            sound[start:start+m] += level*contact*tension
    # Housing and two low-level reflections in the projection booth.
    sound = _fir(sound,5700)
    for delay,level in [(326,.18),(914,.15),(1251,-.084)]:
        if n>delay:
            sound[delay:] += sound[:-delay]*level
    return sound


def _hiss(n, rng):
    raw = rng.standard_normal(n,dtype='f')
    return raw - _fir(raw,2400)


def transfer(source, cfg):
    """No loudness normalisation. Mixes should peak near -4 dBFS before transfer."""
    signal = source.copy()
    mode = cfg['medium']
    rng = np.random.default_rng(cfg['seed']+509)
    n = source.shape[1]
    sample = np.arange(n,dtype='f')
    t = sample/RATE
    if mode == 'film':
        machine = _transport(t,sample,cfg,rng)
        # Keep principal foley intelligible while narrowing the optical track.
        for row in signal:
            row[:] = .31*row+.69*_fir(row,6700)
            row += machine + .0011*_hiss(n,rng)
        for k in range(3):
            start = int(rng.integers(0,n-80))
            signal[:,start:start+64] += rng.normal(size=64)*.009*np.exp(-np.arange(64)/19.)
    elif mode == 'vhs':
        pinch = np.exp(-((t-cfg.get('strain_at',-20))/.088)**2)
        grab = np.clip((t-cfg.get('grab_at',1.e4))/.33,0.,1.)
        strain = np.clip((t-cfg.get('unravel_at',1.e4))/.47,0.,1.)
        loss = np.clip((t-cfg.get('loss_at',1.e4))/.16,0.,1.)
        flutter = 2.*np.sin(math.tau*1.14*t)+.71*np.sin(math.tau*6.25*t)
        flutter += 7.*pinch*np.sin(81*t) + 17*grab*np.sin(60*t)
        hum = .0018*np.sin(math.tau*60*t+.15*flutter)
        hum += .001*np.sin(math.tau*120*t+.21*flutter)
        drag = _rumble(sample,n,rng)
        hum += .0013*drag + .0007*np.sin(math.tau*179.8*t+.5*drag)
        oxide = 1.+.10*drag+.08*np.sin(9.74*t+.20*np.sin(3.9*t))
        for row in signal:
            x = np.interp(sample+flutter, sample, row).astype('f')
            x = .19*x+.81*_fir(x,10400)
            # Soft tape saturation, preserving the low-level gain.
            x = np.tanh(.71*x)/.71
            row[:] = x * (1.-.10*pinch-.22*grab-.48*loss) + hum
            # Deteriorating contact reveals more low-mid rumble, keeping the
            # operator's latch impact distinct from a high-frequency chirp.
            bed = _fir(_hiss(n,rng),11500)
            row += bed*oxide*(.0027+.003*pinch+.015*grab+.005*strain)
            row += _fir(rng.standard_normal(n,dtype='f'),3600)*(.009*pinch+.021*grab)
    else:
        # Consumer handsets narrow stereo and lose some bass to wind filtering.
        mid = signal.mean(axis=0)
        low = _fir(mid,135,201)
        for row in signal:
            row[:] = row*.76+mid*.24-low*.29
            row += _hiss(n,rng)*.00030
        if mode in ('phone','stream'):
            force = np.exp(-((t-cfg.get('flare_at',-18)-.14)/.16)**2)
            signal *= 1.-.06*force
        if mode=='stream' and cfg.get('packet_sound') and 'packet_at' in cfg:
            # A lost 20 ms audio packet. Bridge the hole with a held,
            # fading syllable of the preceding programme, using the
            # same frame clock as the damaged macroblocks.
            start=round(RATE*cfg['packet_at'])
            step=RATE//50
            if step<=start and start+2*step<=n:
                previous=signal[:,start-step:start].copy()
                pos=sample[:step]/step
                mix=np.minimum(1.,np.minimum(pos,1.-pos)*7.5)
                signal[:,start:start+step]=signal[:,start:start+step]*(1.-mix)+previous*mix*(1.-pos)*.74
                signal[:,start+step:start+2*step]*=.66+.34*pos
    if 'mute_at' in cfg:
        # Silence includes the transport. The deck has disconnected its output.
        signal *= np.clip((cfg['mute_at']-t)/.009,0.,1.)
    # Guard against overmodulation without bringing quiet scenes up to the peaks.
    signal *= min(1., REFERENCE/max(1.e-8,float(np.max(np.abs(signal)))))
    fade = min(n//2, 430)
    ramp = np.sin(np.linspace(0,math.pi/2,fade))**2
    signal[:,:fade] *= ramp
    signal[:,-fade:] *= ramp[::-1]
    return signal


def save(path, data):
    with wave.open(str(path),'wb') as out:
        out.setparams((2,2,RATE,0,'NONE','not compressed'))
        out.writeframes(np.rint(data.T*32767.).astype('<i2').tobytes())

