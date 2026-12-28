"""Camera transfer for Slop Inc. The physical negative survives in the Ogg.
Projector motion and signal loss are applied by crt_tape.gdshader at playback.
Preview uses a CPU counterpart of the projector, never an extra baked pass.
"""
import ast
import math
import zlib
from functools import lru_cache
from pathlib import Path

import cv2 as cv
import numpy as np

if __package__:
    from .transfer8_print import PrintWear
    from .transfer8_cues import editing
    from . import transfer8_sensor as sensor
    from . import transfer8_signal as signal
else:
    import transfer8_signal as signal
    from transfer8_print import PrintWear
    from transfer8_cues import editing
    import transfer8_sensor as sensor

W, H = 960, 720
HERE = Path(__file__).resolve().parent
DYES = {  # BGR, shadows retain silver, highlights approach paper white.
    'sepia': (.735, .947, 1.09), 'amber': (.61, .931, 1.155),
    'night': (1.09, .879, .735), 'rose': (.812, .893, 1.109),
    'gas': (.83, 1.024, .925), 'fire': (.54, .88, 1.164),
}
MONTHS = 'JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split()


def _unit(x):
    return min(1., max(0., x))


def _bell(x):
    return math.exp(-x * x)


def _scene_luma(img, film):
    if film:
        # Blue-sensitive stock, restrained sensitivity to reds.
        return cv.transform(img, np.asarray([[.274, .514, .212]], dtype=np.float32))
    return cv.cvtColor(img, cv.COLOR_BGR2GRAY)


def _grade(samples, medium):
    """Preserve the lighting ratio inside a take. Bound the metering correction
    so neither night nor a point light can drive an entire room to white.
    """
    low, mid, high = np.percentile(samples, [4, 50, 95])
    x = np.arange(256, dtype=np.float32)
    if medium == 'film':
        # Print for the faces while retaining writing on sunlit paper.
        # Orthochromatic response already separates blue daylight from
        # warmer interiors. Avoid a second hard toe on black wool and hair.
        gain = np.clip(97 / max(46, mid), .82, 1.24)
        track = [6, 26, 54, 86, 122, 161, 189, 214, 230]
        tint = None
    elif medium == 'vhs':
        # Cool fluorescent practicals must not drive broad highlights
        # into cyan clipping or swallow incident detail in the low mids.
        gain = np.clip(92 / max(55, mid), .82, 1.25)
        track = [7, 19, 40, 68, 98, 137, 173, 204, 224]
        tint = (1.01, 1.024, .984)
    else:
        # The witness keeps the sky exposed while the display at the left
        # edge comes up. Let only the centre of the flame saturate.
        gain = np.clip(98 / max(48, mid), .9, 1.10)
        track = [6, 30, 55, 90, 125, 167, 202, 220, 233]
        tint = (.99, 1., 1.018)
    # A wide negative gets a soft shoulder. Keep hot practicals separated from skin.
    toe = min(12., max(0., low - 8) * .24)
    scale = (x - toe) * gain
    at = [0, 35, 64, 96, 128, 165, 200, 230, 255]
    lifted = np.interp(scale, at, track)
    if high * gain < 152:
        lifted += .16 * np.minimum(lifted, 255 - lifted)
    if tint is not None:
        lifted = lifted.reshape(256, 1, 1) * np.array(tint)
    return np.clip(lifted, 0, 255).astype(np.uint8)


@lru_cache(1)
def _glyphs():
    # Read the original camera ROM without importing the v6 rendering stack.
    tree = ast.parse((HERE / 'vhs.py').read_text(encoding='utf8'))
    table = next(ast.literal_eval(s.value) for s in tree.body if
                 isinstance(s, ast.Assign) and getattr(s.targets[0], 'id', None) == 'GLYPHS')
    return {k: np.asarray([[255 if b == '1' else 0 for b in row] for row in pattern.split()],
                          dtype=np.uint8) for k, pattern in table.items()}


def _stamp(mask, x, y, text):
    # 2x the original 480x360 ROM, with exactly the same offsets and glyph gaps.
    for letter in text:
        glyph = _glyphs().get(letter, _glyphs()[' '])
        mask[2*y:2*y+28, 2*x:2*x+20] = cv.resize(glyph, (20, 28), interpolation=cv.INTER_NEAREST)
        x += 12


@lru_cache(8)
def _cam_mask(date, clock, counter, bars, night):
    mask = np.zeros((H, W), np.uint8)
    _stamp(mask, 40, 21, 'REC')
    _stamp(mask, W//2 - 116, 21, 'SP')
    if night:
        _stamp(mask, 22, 44, 'NIGHTSHOT')
    if date:
        _stamp(mask, 24, H//2-64, date)
        _stamp(mask, 24, H//2-42, clock)
    _stamp(mask, W//2-24-12*len(counter), H//2-42, counter)
    cv.rectangle(mask, (808, 42), (888, 70), 255, 4)
    cv.rectangle(mask, (890, 50), (896, 62), 255, -1)
    for i in range(bars):
        cv.rectangle(mask, (816+i*24, 50), (834+i*24, 62), 255, -1)
    shadow = cv.dilate(mask, np.ones((4, 4), np.uint8), anchor=(3, 3))
    return shadow, mask


def _vhs_marks(image, v, source_frame, counter_start, night, count=0):
    seconds = source_frame // 30
    tc = int(counter_start) + seconds
    counter = f'{tc//3600}:{tc//60%60:02}:{tc%60:02}'
    date, clock = '', ''
    if v.get('clock', True):
        stamp = sensor.time_of_day(v, source_frame, count)
        date = f'{MONTHS[stamp.month-1]} {stamp.day:02} {stamp.year}'
        clock = f'{stamp.hour%12 or 12}:{stamp.minute:02}:{stamp.second:02} ' + ('AM' if stamp.hour < 12 else 'PM')
    bars = (1 if (source_frame//20)%2 else 2) if v.get('violence',0.)>=.5 else 3
    shadow, ink = _cam_mask(date, clock, counter, bars, night)
    # Slightly warm phosphor, outlined before it passes through tape chroma.
    cv.add(image, (-161., -161., -161.), dst=image, mask=shadow)
    cv.add(image, (237., 237., 235.), dst=image, mask=ink)
    cx, cy = 56, 56
    cv.circle(image, (cx+1, cy+2), 13, (14, 8, 8), -1, cv.LINE_AA)
    red = 199 + round(24 * math.cos(math.tau*source_frame/30))
    cv.circle(image, (cx, cy), 12, (44, 36, red), -1, cv.LINE_AA)


def _digital_marks(image, medium, t, frame, v, camera, tid):
    if medium == 'phone':
        signal.handset(image,tid,frame)
        if tid=='hi_luxor' and frame>=83:
            t=(frame-83)/30.
        # Draw an understated, rounded built-in handset counter.
        chip = image[32:77,38:185]
        chip_bg = chip.copy()
        cv.line(chip_bg, (23, 22), (124, 22), (11, 10, 14), 38, cv.LINE_AA)
        cv.addWeighted(chip, .15, chip_bg, .85, 0., chip)
        cv.circle(image, (62, 54), 9, (48, 51, 226), -1, cv.LINE_AA)
        clock = f'{int(t)//60:02}:{int(t)%60:02}'
        for letter,x in zip(clock,(89,106,119,132,149)):
            if letter=='0':
                cv.ellipse(image,(x,54),(5,9),0,0,360,(242,243,248),2,cv.LINE_AA)
            elif letter==':':
                for y in (50,58):
                    cv.circle(image,(x,y),1,(242,243,248),1,cv.LINE_AA)
            else:
                cv.putText(image, letter, (x-8, 63), cv.FONT_HERSHEY_SIMPLEX,
                           .9, (242, 243, 248), 2, cv.LINE_AA)
    elif medium == 'stream':
        signal.place(image,tid,frame)
    elif medium == 'cctv':
        text = camera.upper()[:18]
        for width, value in [(4, 17), (1, 229)]:
            cv.putText(image, text, (42, 64), cv.FONT_HERSHEY_DUPLEX,
                       .83, (value,)*3, width, cv.LINE_AA)


def _halation(image, threshold, gain, sigma):
    # Sheen travels with the emulsion or lens. Blacks never emit light.
    small = cv.resize(image, (W//8, H//8), interpolation=cv.INTER_AREA)
    glow = cv.GaussianBlur(cv.subtract(small, (float(threshold),)*3), (0, 0), sigma)
    return cv.addWeighted(image, 1., cv.resize(glow, (W, H)), gain, 0.)


@lru_cache(3)
def _mask(medium):
    # Uneven physical aperture and corner falloff in frame coordinates.
    y, x = np.ogrid[-1.:1.:complex(H), -1.:1.:complex(W)]
    radius = x*x + y*y
    if medium == 'film':
        edge = np.maximum(np.abs(x)-.884, 0)**2 + np.maximum(np.abs(y)-.864, 0)**2 * .57
        edge += .00026*np.sin(y*65+x*11) + .00016*np.sin(y*211+x*61)
        aperture = np.clip((.01296-edge)/.002, 0, 1)
        base = np.clip(1.038-.128*radius-.05*radius**2, .5, 1.) * aperture
    else:
        base = np.clip(1.02 - (.122 if medium == 'vhs' else .071) * radius, .7, 1.)
    return np.round(255 * base).astype(np.uint8)


def _dropout(y, rng, count, lower, upper, extent):
    """Narrow oxide voids with a bright leading edge and a soft dark tail."""
    for _ in range(count):
        row = int(rng.integers(lower, upper))
        x = int(rng.integers(0, W-8))
        w = int(rng.integers(4, extent))
        val = int(rng.integers(116, 223))
        y[row, x:x+w] = val
        y[row+1, x+3:x+w+4] //= 2


def _film_lut(dye):
    x = np.arange(256, dtype=np.float32)[:, None]
    mask = np.minimum(1., x/30.) * np.minimum(1., (275.-x)/68.)
    return np.clip(x * (1 + mask * (np.array(dye)-1)), 0, 255).astype(np.uint8)


def plan(meta, spec):
    """Metadata shared by the physical transfer, sound and in-game projector."""
    cfg = dict(meta.get('scan8', {}))
    period = '1919' in meta['source']
    tid = meta['id']
    if tid=='ns_berlin':
        # The first Ward B negative kept its original cassette seed.
        tid='ab_risen'
    medium = cfg.get('medium') or ('film' if period else 'phone' if tid == 'hi_notredame' else 'vhs')
    if period != (medium == 'film') or medium not in {'vhs','film','phone','stream','cctv'}:
        raise ValueError(f'{tid} has incompatible medium {medium}')
    cfg['medium'] = medium
    cfg['duration'] = round(len(meta['indices']) / meta['rate'], 5)
    cfg['rate'] = meta['rate']
    cfg['seed'] = zlib.crc32((medium+'/'+tid).encode('utf8')) & 0xffff
    cfg['revision'] = 8
    # The visitor walking through live searchlight should still have
    # eyes. Print his cheek at zone VII, leave the lantern hotter.
    if medium == 'film' and tid == 'sy_paranoia':
        cfg.setdefault('printing_light', 'sentry')
    if medium=='vhs' and tid=='sy_coma':
        cfg.setdefault('printing_light','bedside')
    # Specific witnesses in the three pilot exposures.
    if medium == 'vhs' and tid == 'ab_risen' and meta['frames']==330:
        cfg.setdefault('strain_at', 46/30.)
        grab_frame = int(spec.get('vhs',{}).get('grab',316))
        if grab_frame > meta['frames']:
            grab_frame = max(1,meta['frames']-14)
        cfg.setdefault('grab_at', (grab_frame-1)/30.)
        cfg.setdefault('unravel_at', max(0., cfg['grab_at']-14/30.))
        cfg.setdefault('loss_at', cfg['grab_at']+10/30.)
        cfg.setdefault('counter', 33*60+25)
        cfg.setdefault('pickup', 1.0)
    if medium == 'phone' and tid == 'hi_notredame':
        cfg.setdefault('flare_at', 76/30.)
        cfg.setdefault('handset_at', 35/30.)
    if medium == 'film' and tid == 'hi_versailles':
        cfg.setdefault('dye','sepia')
        # Two genuine joins, at the cut to the nib and back to the hall.
        # Numbers address the 18 Hz physical print, starting at zero.
        cfg.setdefault('joins',[31,79])
        # Two magnesium plate cameras behind the press rail. Date and
        # shutter times come from the stage, not the campaign clock.
        shutter_frames = [int(f) for f, label in meta.get('sound8',[]) if 'plate shutter' in label]
        if shutter_frames:
            cfg.setdefault('press_at',[(f-1)/30. for f in shutter_frames[:2]])
        event = spec.get('film',{}).get('event_date')
        if event:
            cfg.setdefault('print_date', str(event))
    return editing(cfg, meta, spec)


class Transfer:
    """Frame-local damage. Fast motion-sensitive behaviour belongs to projection()."""
    def __init__(self, meta, spec, cfg, files):
        self.meta, self.spec, self.cfg = meta, spec, cfg
        self.medium = cfg['medium']
        self.v = spec.get('vhs', {})
        self.rng = np.random.default_rng(cfg['seed'])
        self.rate = cfg['rate']
        self.duration = cfg['duration']
        self.mask = _mask(self.medium)
        self.past = None
        self.bars = 0.0
        self.total = len(files)
        self.counter = int(cfg.get('counter', 60 + cfg['seed'] % 3100))
        self.night = spec.get('night',False) or self.v.get('mode') == 'nightshot'
        self.camera = str(cfg.get('camera', f'CAM {cfg["seed"]%40+1:02}'))
        if self.medium == 'film':
            dye = cfg.get('dye',spec.get('film',{}).get('tint','sepia'))
            self.dye = _film_lut(DYES.get(dye, DYES['sepia']))
            self.wear = PrintWear(W,H,len(files),cfg)
        samples = []
        for path in files[::max(1, self.total//11)]:
            img = cv.imread(str(path), cv.IMREAD_REDUCED_COLOR_4)
            if img is None:
                raise ValueError(f'Missing exposure {path}')
            mono = _scene_luma(img, self.medium=='film')
            samples.append(cv.resize(mono, (72,54), interpolation=cv.INTER_AREA))
        self.curve = _grade(np.array(samples), self.medium)
        if cfg.get('printing_light')=='sentry':
            self.curve=np.interp(np.arange(256), [0,12,28,49,75,114,157,191,218,255],
                [6,16,29,55,88,123,152,181,201,231]).astype(np.uint8)
        if cfg.get('printing_light')=='bedside':
            # The white pillow fills much of the meter. Open the toe for
            # facial detail in the two bedside visits before sunrise.
            low=np.array([0,8,16,29,49,74,115,165,207,255])
            self.room_curve=np.interp(self.curve,low,[1,10,21,37,59,84,121,167,207,255]).astype(np.uint8)
            self.curve=np.interp(self.curve,low,[1,11,24,42,66,94,129,171,209,255]).astype(np.uint8)
        self.mid = float(np.median(samples))
        self.iris = {}
        if self.medium=='film' and cfg.get('press_at'):
            self._meter_shutters(files)

    def _meter_shutters(self, files):
        # Limit short bursts while printing, including on the accessibility
        # path. Meter only broad light levels in 20x15 cells. Every exposed
        # image retains its own action, grain and edges.
        def meter(path):
            img = cv.imread(str(path),cv.IMREAD_REDUCED_COLOR_4)
            level = cv.LUT(_scene_luma(img,True),self.curve)
            small = cv.resize(level,(20,15),interpolation=cv.INTER_AREA)
            return cv.GaussianBlur(small.astype('f'), (5,5), 1.15)
        for onset in self.cfg['press_at']:
            center = round(onset*self.rate)
            if center<2 or center+2>=len(files):
                continue
            window = [meter(path) for path in files[center-2:center+3]]
            index = int(np.argmax([v.mean() for v in window]))
            if index in (0,4):
                continue
            reading = window[index]
            baseline = np.maximum(window[index-1],window[index+1])
            if reading.mean()-baseline.mean()<7:
                continue
            # Retain a little natural modelling where the shutter is seen.
            self.iris[center-2+index] = np.clip((baseline+16.)/(reading+14.),.44,1.)

    def expose(self, src, k):
        if src is None or abs(src.shape[1]/src.shape[0]-4/3) > .01:
            raise ValueError(f'Expected one 4:3 negative for exposure {k+1}')
        f = int(self.meta['indices'][k])-1
        t = k/self.rate
        img = cv.resize(src, (W,H), interpolation=cv.INTER_AREA if src.shape[1] > W else cv.INTER_LINEAR)
        if self.medium == 'film':
            return self._print(img, k, f)
        curve=self.room_curve if self.cfg.get('printing_light')=='bedside' and 45<=f<90 else self.curve
        image = cv.LUT(img, curve)
        if self.medium == 'vhs':
            return self._tape(image, f, t)
        return self._digital(image, f, t)

    def _print(self, img, k, f):
        mono = cv.LUT(_scene_luma(img, True), self.curve)
        if k in self.iris:
            mono = cv.multiply(mono, cv.resize(self.iris[k],(W,H)),dtype=cv.CV_8U)
        # Fine detail carries the scene. Halation blooms only at true highlights.
        mono = cv.addWeighted(mono, .7, cv.GaussianBlur(mono, (3,3), .78), .3, 0)
        mono = _halation(mono, 162., .34, 1.75)
        self.wear.expose(mono,k)
        y = cv.multiply(mono, self.mask, scale=1./255.)
        return cv.merge([cv.LUT(y, self.dye[:,i]) for i in range(3)])

    def _tape(self, image, f, t):
        v = self.v
        # Voltage sag around the latch. A slow recovery leaves the action legible.
        pinch = _bell((t-self.cfg.get('strain_at',-8))/.24)
        grab = _unit((t-self.cfg.get('grab_at',1e4))/.30)
        # The hand over the sensor pings the gain control. Keep the impact
        # readable without a camera-sized white step on the unprojected tape.
        hand = _bell((t-self.cfg.get('grab_at',1e4)-.023)/.054)
        strain = _unit((t-self.cfg.get('unravel_at',1e4))/.47)
        image = _halation(image, 142., .23, 1.45)
        if self.night:
            l = cv.cvtColor(image, cv.COLOR_BGR2GRAY)
            image = cv.merge([cv.convertScaleAbs(l, alpha=a) for a in (.8,1.15,.68)])
        sensor.camera_cast(self,image,self.cfg)
        _vhs_marks(image, v, f, self.counter, self.night, self.meta['frames'])
        y, cr, cb = cv.split(cv.cvtColor(image, cv.COLOR_BGR2YCrCb))
        y = cv.GaussianBlur(y, (5,1), .89)
        y = cv.multiply(y,self.mask,scale=(1.-.04*pinch-.13*grab-.19*hand)/255.)
        # Chroma-under recording has much less horizontal bandwidth than luma.
        # The two colour differences also arrive slightly later than luminance.
        for component, lag in ((cr, 2), (cb, 3)):
            small = cv.resize(component, (W//5,H//2), interpolation=cv.INTER_AREA)
            chroma = cv.GaussianBlur(small, (3,3), .61, sigmaY=.48)
            chroma = cv.convertScaleAbs(chroma, alpha=.88, beta=15.36)
            wide = cv.resize(chroma, (W,H))
            component[:, lag:] = wide[:, :-lag]
        rng = self.rng
        rows = rng.normal(0, 1.5, H).astype('f')[:,None]
        y = cv.add(y, cv.repeat(rows,1,W), dtype=cv.CV_8U)
        _dropout(y, rng, int(rng.poisson(1.1+pinch*6+grab*17)), 4, H-16, 74)
        if strain:
            _dropout(y, rng, int(strain*18), H-135, H-12, 115)
        sensor.restart(y,self.cfg,f,t,rng)
        if self.cfg.get('pickup') and t<.42:
            # The first few inches of oxide have a crease. It runs out
            # above the inventory number, before the operator shifts focus.
            _dropout(y, rng, int(46.*_bell((t-.083)/.172)), 20, 177, 171)
        # One small strip where the rotary head changes, below the counter.
        lines = 6 + int(rng.integers(0,3))
        band = y[-lines:]
        band[:] = cv.addWeighted(np.roll(band, 10, axis=1), .69,
                                 rng.integers(0, 134, band.shape, np.uint8), .31, 0)
        return cv.cvtColor(cv.merge((y,cr,cb)), cv.COLOR_YCrCb2BGR)

    def _digital(self, image, f, t):
        # Lens flare prompts refocus. Preserve every true exposure, with a small
        # packet loss zone in the encoder's lower field during the plume.
        center = self.cfg.get('flare_at', -10)
        flare = _bell((t-center)/.29)
        handset = _bell((t-self.cfg.get('handset_at',-10))/.24)
        focus = _bell((t-center-.16)/.119) + .84*handset
        image = _halation(image, 170., .34 + .18*flare, 2.25)
        if focus>.02:
            image = cv.addWeighted(image, 1.-.66*focus, cv.GaussianBlur(image,(11,11),2.6), .66*focus, 0.)
        if flare>.02 or handset>.02:
            image = cv.convertScaleAbs(image, alpha=1.-flare*.068+.078*handset)
        # Thin edge enhancement from the phone's ISP, with blue-channel shadow noise.
        base = cv.GaussianBlur(image,(3,3),.75)
        image = cv.addWeighted(image, 1.30, base, -.30, 0)
        y, cr, cb = cv.split(cv.cvtColor(image, cv.COLOR_BGR2YCrCb))
        y = cv.multiply(y,self.mask,scale=1./255.)
        noise = self.rng.normal(0,2.64,(H//4,W//4)).astype('f')
        cb = cv.add(cb, cv.resize(noise, (W,H)), dtype=cv.CV_8U)
        image = cv.cvtColor(cv.merge((y,cr,cb)), cv.COLOR_YCrCb2BGR)
        sensor.packets(image,self,f,t)
        if self.meta['id']=='hi_notredame' and self.past is not None and center+.03 < t < center+.17:
            # A small stale prediction block at the moving edge of the
            # smoke and another over a spectator's shoulder. It clears on
            # the next refresh. No analogue interference on a handset.
            for x,y0,n in [(48,496,5),(128,512,9),(304,544,3),(624,112,6),(688,128,5)]:
                piece = self.past[y0:y0+16,x:x+16*n]
                image[y0:y0+16,x:x+16*n] = (piece//16)*16
        self.past = image.copy() if self.medium=='cctv' else image
        _digital_marks(image, self.medium, t, f, self.v, self.camera,self.meta['id'])
        if self.medium=='cctv':
            sensor.surveillance(image,self,f)
        return image

class Projector:
    """Offline proof of the dynamic projection pass in crt_tape.gdshader.
    The transfer and projector deliberately run on two independent RNG streams.
    """
    def __init__(self, cfg):
        self.cfg = cfg
        self.medium = cfg['medium']
        self.mode = cfg.get('mode','normal')
        self.seed = cfg['seed'] / 512.
        self.rng = np.random.default_rng(cfg['seed']+71)
        self.y, self.x = np.mgrid[:H,:W].astype('f')
        self.y = (self.y+.5)/H - .5
        self.x = (self.x+.5)/W - .5
        crv = .034 if self.medium == 'vhs' else 0.
        self.fx = .5 + self.x*(1.+crv*(self.x**2+self.y**2))
        self.fy = .5 + self.y*(1.+crv*(self.x**2+self.y**2))
        self.leak = np.exp(-((self.x-.49)*10)**2-((self.y-.22)*3.25)**2)
        self.phase = np.arange(H, dtype='f')[:,None]
        self.join_times = cfg.get('joins',[])
        self.corners = np.clip(1.-2.23*(self.x**2+self.y**2)**2,.6,1.)
        if self.medium == 'vhs':
            edge = np.clip((.50-np.maximum(np.abs(self.x),np.abs(self.y)))*100.,0.,1.)
            self.edge = np.rint(255.*edge*edge*(3.-2.*edge)).astype('B')

    def project(self, image, t):
        k = int(t*self.cfg['rate']+.02)
        if self.mode in ['heat','nausea','insanity','flash']:
            # Motion belongs to the projection, so safety settings can
            # stop the emulsion and gate without changing any source action.
            x,y=self.x+.5,self.y+.5
            if self.mode=='heat':
                x=x+(1.08*np.sin(y*61.+t*6.1)+.57*np.sin(y*119.-t*3.7))/W
            elif self.mode=='nausea':
                x=x+3.75*np.sin(y*8.4+t*2.7)*(.57+.33*np.sin(1.71*t))/W
            elif self.mode=='insanity':
                pulse=1.-.031*math.sin(t*5.4)**8
                x=.5+self.x*pulse
                y=.5+self.y*pulse
            if self.mode=='flash':
                image=cv.convertScaleAbs(image,alpha=1.+.06*_bell((t-.47*self.cfg['duration'])/.20))
            else:
                image=cv.remap(image,(x*W-.5).astype('f'),(y*H-.5).astype('f'),
                               cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
        if self.medium == 'film':
            return self._lamp(image, t, k)
        if self.medium == 'vhs':
            return self._heads(image, t, k)
        # No scanlines on a phone. A little row skew under fast shutter motion.
        if self.medium == 'phone':
            force = _bell((t-self.cfg.get('flare_at',-12))/.17)
            if force > .01:
                m = np.array([[1,.005*force,-1.8*force],[0,1,0]],'f')
                return cv.warpAffine(image, m, (W,H), borderMode=cv.BORDER_REFLECT_101)
        return image

    def _lamp(self, image, t, k):
        drift = np.sin(.39*k+self.seed)
        # A rough cement join briefly kicks the film out of registration,
        # then the pressure pad catches and settles. No invented frames.
        seat = sum(_bell((k-c)/.75)-.30*_bell((k-c-1.)/.90) for c in self.join_times)
        seat += .70*_bell((t-self.cfg.get('kick_at',-10))/.087)
        seat += 1.52*_bell((t-self.cfg.get('grab_at',-10))/.11)
        dx = 1.31*drift + self.rng.uniform(-1.,1.) + 1.67*seat
        dy = 1.47*np.sin(.26*k)+self.rng.uniform(-1.14,1.14) + 4.84*seat
        tail = _bell((t-self.cfg['duration']+.16)/.19)
        opening = _bell(t/.14)
        dx *= self.cfg.get('wear',1.)
        dy *= self.cfg.get('wear',1.)
        m = np.array([[1.,0.,dx],[0.,1.,dy+tail*2.25]],'f')
        out = cv.warpAffine(image, m, (W,H))
        flicker = 1.+.013*math.sin(.79*k) + self.rng.uniform(-.02,.02)
        flash = sum(_bell((t-onset)/.064) for onset in self.cfg.get('press_at',[]))
        flicker += .055*flash
        grain = self.rng.normal(0,7.35,(H,W)).astype('f')
        coarse = self.rng.normal(0,6.25,(H//2,W//2)).astype('f')
        grain += cv.resize(coarse, (W,H))
        grain += cv.resize(self.rng.normal(0,3.4,(H//5,W//5)).astype('f'),(W,H))
        grain *= np.clip(cv.cvtColor(out,cv.COLOR_BGR2GRAY).astype('f')/38., 0., 1.)
        grain *= (.68+.32*self.cfg.get('wear',1.))
        flare = min(2., max(0.,self.cfg.get('edge_flare',.85)))
        light = self.leak*(opening*flare+tail+.23*flash)
        exposure = flicker*self.corners
        veil = opening*11.5 + max(0.,seat)*3.75
        for j, layer in enumerate(cv.split(out)):
            delta = grain + (10,39,77)[j]*light + veil*self.corners
            cv.insertChannel(cv.add(layer*exposure,delta,dtype=cv.CV_8U),out,j)
        return out

    def _heads(self, image, t, k):
        rng = self.rng
        wear = self.cfg.get('wear',1.)
        pickup = self.cfg.get('pickup',0.)
        row,slew,width,lock = self.cfg.get('thread_map',(.104,.32,.107,.184))
        opening = _bell((t-.086)/lock)*pickup
        pinch = _bell((t-self.cfg.get('strain_at',-10))/.10)
        kick = _bell((t-self.cfg.get('kick_at',-10))/.093)
        exit_time = self.cfg.get('grab_at',self.cfg['duration']+.28)
        grab = _unit((t-exit_time)/.31)
        phase = self.phase/H
        unwind = _unit((t-self.cfg.get('unravel_at',1e4))/.47)
        loss = _unit((t-self.cfg.get('loss_at',1e4)+1/30.)/.16)
        # Match the projector, including protection for the camera burn.
        pickup_band = np.exp(-((phase-row-slew*t)/width)**2)*opening
        if row < .5:
            pickup_band *= np.clip((.344-phase)/.071,0.,1.)
        else:
            pickup_band *= np.clip((.831-phase)/.052,0.,1.)
        band = 1.37*pickup_band
        band += np.exp(-((phase-.66+.56*(t-self.cfg.get('strain_at',0)))/.052)**2)*.57*pinch
        if kick>.001:
            band += .41*kick*np.exp(-((phase-.34-.63*(t-self.cfg['kick_at']))/.069)**2)
        tab = .43*unwind*(1.-grab)
        if tab:
            band += tab*np.exp(-((phase-1.+.218*unwind)/.043)**2)
        if grab:
            band += (.95*grab-.48*loss)*np.exp(-((phase-.795+.51*grab)/.085)**2)
        bottom = np.clip((phase-.978)/.022,0.,1.)
        jitter = rng.normal(0,.43,(H,1)).astype('f') + .84*np.sin(phase*11+t*1.7)
        jitter += band*(rng.normal(0,7.25,(H,1)).astype('f') + 9.3)
        jitter += 10.*bottom*np.sin(k*.4+phase*112)
        jitter += grab*12.5*np.sin(phase*5+k)
        if kick>.001:
            jitter += kick*(5.2+3.4*np.sin(phase*5.+k*.31))
        shift = (.257*grab*grab+.041*loss)
        uvx = (self.fx*W-.5+jitter*wear).astype('f')
        uvy = (self.fy*H-.5+H*shift).astype('f')
        np.clip(uvx,0.,W-1.,out=uvx)
        raw = cv.remap(image, uvx, uvy, cv.INTER_LINEAR,
                       borderMode=cv.BORDER_WRAP if grab else cv.BORDER_REPLICATE)
        lines = .979+.03*np.sin(self.phase*math.pi*.5)
        hum = 1.-.052*np.exp(-((np.mod(phase-t*.115,1.)-.51)/.092)**2)
        amp = lines*hum*(1.-.156*grab)*(1.-.98*loss)
        luma = cv.cvtColor(raw,cv.COLOR_BGR2GRAY).astype('f')
        hash_noise = rng.normal(0,4.1,(H,W)).astype('f')
        if opening+pinch+grab+tab+kick>.01:
            # Runs of missing oxide have unequal lengths. Let static
            # interrupt the picture in clumps rather than a regular grid.
            coarse = cv.resize(rng.random((H,W//32),dtype='f'),(W,H))
            fine = cv.resize(rng.random((H,W//11),dtype='f'),(W,H))
            specks = coarse*.72 + fine*.28
            threshold = .655-.09*opening-.07*grab
            dashes = np.clip((specks-threshold)*5.,0.,1.)
            hash_noise += band*(dashes*207.-14.)
        if grab:
            # A last contact bar finds no picture behind it. The field
            # goes dark with the deck still trying to read the missing sync.
            hash_noise += (rng.normal(0,33.,(H,W)).astype('f')+12.)*grab
            hash_noise[np.abs(uvy-H)<4] -= 153*grab
            hash_noise *= (1.-.58*loss*loss)
        drift = np.sin(31.4*phase+t*.77) + .45*np.sin(57.6*phase-t*1.44)
        shadow = np.clip((140.-luma)/104.,0.,1.)
        lanes = drift*shadow*shadow*(3.-2.*shadow)*(1.-.98*loss)
        for i, layer in enumerate(cv.split(raw)):
            # Saturation begins to run out just before vertical hold.
            base = layer if not unwind else cv.addWeighted(layer,1.-.65*unwind,luma,.65*unwind,0.,dtype=cv.CV_32F)
            delta = wear*(hash_noise + lanes*(5.6,-1.75,3.35)[i])
            output = cv.add(base*amp,delta,dtype=cv.CV_8U)
            cv.insertChannel(cv.multiply(output,self.edge,scale=1/255.),raw,i)
        return raw


