"""Conform 640x480 Blender frames to the game's original Ogg Theora timebase.

Run with Python 3.12, av, opencv-python-headless, imageio-ffmpeg, numpy and Pillow.
From repo root:
    python tools/tapes/finish_remaster.py builds/negatives --watch
By default original audio is stream-copied from assets. Use --audio-root PATH to
read original tapes/ and tapes_1919/ in a different directory. Files are replaced
only after successful decode verification. Delete the clip's .conformed file to retry.
"""
import argparse, json, math, subprocess, time, zlib
from pathlib import Path
from functools import lru_cache
import numpy as np
import av, cv2 as cv
import imageio_ffmpeg as ff
from PIL import Image,ImageDraw,ImageFont

cv.setNumThreads(1)
ROOT=Path(__file__).resolve().parents[2]
W,H=640,480
Y,X=np.mgrid[0:H,0:W].astype('float32')
GRID=np.dstack([X,Y])
R2=((X-W/2)/(W/2))**2+((Y-H/2)/(H/2))**2
VIG=np.clip(1.025-.117*R2,.75,1.)[:,:,None]
FLOW=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_FAST)
FFMPEG=ff.get_ffmpeg_exe()
FONT=ImageFont.truetype(str(ROOT/'assets/fonts/IBMPlexMono-SemiBold.ttf'),19)
OLD_TINTS={'sepia':(.78,.965,1.09),'amber':(.66,.942,1.13),'night':(1.11,.95,.806),
           'gas':(.819,1.05,.976),'rose':(.85,.923,1.124),'fire':(.595,.92,1.18)}

def stock(spec):
    name=spec['set']
    opt=spec.get('set_opts',{})
    if 'tint' in spec['film']: return spec['film']['tint']
    mist=opt.get('mist')
    if isinstance(mist,dict) and mist.get('c',[1,1,1])[2]<.7: return 'gas'
    if name in ('dugout','aidpost'): return 'amber'
    if opt.get('time')=='night': return 'night'
    if opt.get('time')=='dusk' or name=='nomansland': return 'rose'
    return 'sepia'

def read(p):
    frame=cv.imread(str(p))
    if frame is None or frame.shape!=(H,W,3): raise ValueError(str(p))
    # Suppress isolated shadow dither without blurring costume seams or set text.
    median=cv.medianBlur(frame,3)
    delta=cv.cvtColor(cv.absdiff(frame,median),cv.COLOR_BGR2GRAY)
    return cv.copyTo(median,cv.threshold(delta,34,255,cv.THRESH_BINARY)[1],frame)

def between(a,b,t):
    if t<.04: return a
    if t>.96: return b
    ga,gb=(cv.pyrDown(cv.cvtColor(m,cv.COLOR_BGR2GRAY)) for m in (a,b))
    d=cv.mean(cv.absdiff(ga,gb))[0]
    if d>28: return a if t<.5 else b
    if d<.7: return cv.addWeighted(a,1-t,b,t,0)
    # Bidirectional interpolation is used only between neighbouring 3D exposures.
    # Handle disocclusion and don't mix across a hard cut.
    u,v=(cv.resize(FLOW.calc(m,n,None),(W,H))*2 for m,n in ((ga,gb),(gb,ga)))
    l=cv.remap(a,GRID-t*u,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    r=cv.remap(b,GRID-(1-t)*v,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    blend=cv.addWeighted(l,1-t,r,t,0)
    disagree=cv.threshold(cv.cvtColor(cv.absdiff(l,r),cv.COLOR_BGR2GRAY),42,255,cv.THRESH_BINARY)[1]
    return cv.copyTo(l if t<.5 else r,disagree,blend)

def tone_curve(frames,tid,film):
    # One exposure per shot. No pulsing auto gain on cuts, flashes or silhouettes.
    samples=np.stack([cv.resize(cv.cvtColor(read(f),cv.COLOR_BGR2GRAY),(96,72)) for f in frames[::max(1,len(frames)//10)]])
    p3,p50,p90=np.percentile(samples,[3,50,90])
    low=max(0,min(34,p3*.75))
    high=max(90,min(247,p90*1.11))
    target=186 if film else 197
    boost={'hi_apophis':1.02,'hi_blackhole':1.05,'hi_mars':1.04,'hi_tutankhamun':1.06,'hi_eclipse':1.12,
           'ev_extinction':1.18,'sy_fever':1.42,'sy_paralysis':1.46,'sy_rash':1.31,'sy_insomnia':1.46}
    gain=boost.get(tid,np.clip((target-9)/(high-low),.89,1.68))
    # These shots use the same event IDs but have very different practical
    # lighting. Hold detail in the bunkhouse and white shower tiles.
    if film and tid=='sy_insomnia': gain=.91
    if not film and tid=='sy_rash': gain=.93
    if film and tid=='ev_spread': gain*=1.24
    x=np.arange(256,dtype='float32')
    y=np.maximum(0,x-low)*gain
    # Soft shoulder to retain the detail in white shirts and practical lights.
    y=np.where(y>174,174+73*(1-np.exp(-(y-174)/73)),y)
    y=6+246*np.power(y/246,.926 if film or p50<65 else .98)
    return np.clip(y,0,255).astype('uint8')

def time_label(tape,idx):
    hh,mm,ss=map(int,tape['time'].split()[0].split(':'))
    offset=sum(s for n,s in tape.get('cuts',[]) if idx>=n)
    t=((hh%12)*3600+mm*60+ss+(43200 if 'PM' in tape['time'] else 0)+idx//30+offset)%86400
    return '%d:%02d:%02d %s'%((t//3600)%12 or 12,(t//60)%60,t%60,'PM' if t>=43200 else 'AM')

@lru_cache(20)
def burn(date,clock,night):
    im=Image.new('RGBA',(W,H))
    p=ImageDraw.Draw(im)
    def word(x,y,s):
        p.text((x+1,y+2),s,font=FONT,fill=(3,5,7,215),stroke_width=1)
        p.text((x,y),s,font=FONT,fill=(246,247,235,231),stroke_width=0)
    p.ellipse((28,31,38,41),fill=(240,44,36,255))
    word(46,23,'REC')
    word(518,23,'SP')
    p.rectangle((565,29,600,43),outline=(240,243,235,201),width=2)
    p.rectangle((600,33,603,39),fill=(240,243,235,201))
    for i in range(3): p.rectangle((569+i*8,33,574+i*8,39),fill=(240,243,235,201))
    if night: word(28,50,'NIGHTSHOT')
    if date:
        word(28,399,date)
        word(28,425,clock)
    px=np.asarray(im)
    mask=px[:,:,3]>0
    alpha=(px[mask,3:4]/255).astype('float32')
    return mask,px[mask,:3][:,::-1]*alpha,1-alpha

def develop(im,spec,idx,curve,rng,film):
    b=cv.LUT(im,curve)
    # A small halo made only from specular highlights, in scene coordinates.
    tiny=cv.resize(b,(W//8,H//8),interpolation=cv.INTER_AREA)
    glow=cv.resize(cv.GaussianBlur(cv.subtract(tiny,(166,166,166)),(9,9),2.8),(W,H))
    if film or spec.get('night'):
        grey=cv.cvtColor(b,cv.COLOR_BGR2GRAY).astype('float32')[:,:,None]
        tint=np.array(OLD_TINTS[stock(spec)] if film else (.815,1.14,.701),dtype='float32')
        # A split-tone silver print keeps neutral blacks and pearly highlights.
        dyes=1+(tint-1)*np.minimum(1.,(276-grey)/79)
        y=grey*dyes+glow*.34
    else:
        y=b.astype('float32')
        luma=cv.cvtColor(b,cv.COLOR_BGR2GRAY).astype('float32')[:,:,None]/255.
        y+=(1-luma)*np.array([4.8,2.2,-2.8],dtype='float32')+luma*np.array([-4.,0.,4.],dtype='float32')
        y+=glow*.21
    y*=VIG
    if film:
        y*=1+.008*math.sin(.35*idx)
        if rng.random()<.14:
            x=int(rng.integers(8,W-8))
            y[:,x]*=.88
        y+=rng.standard_normal((H,W,1),dtype=np.float32)*2.55
    else:
        tape=spec['vhs']
        clock=tape.get('clock',True)
        mask,overlay,alpha=burn(tape['date'] if clock else '',time_label(tape,idx) if clock else '',spec.get('night',False))
        y[mask]=y[mask]*alpha+overlay
        y+=rng.standard_normal((H,1,1),dtype=np.float32)*.73
    return np.clip(y,0,255).astype('uint8')

def conform(marker, audio_root):
    folder=marker.parent
    meta=json.loads(marker.read_text())
    spec=json.loads((Path(__file__).parent/meta['source']).read_text(encoding='utf8'))['tapes'][meta['id']]
    film='1919' in meta['source']
    series='tapes_1919' if film else 'tapes'
    tid=meta['id']
    src=audio_root/series/(tid+'.ogv')
    dst=ROOT/'assets'/series/src.name
    tmp=folder/(tid+'.ogv')
    thumbs=ROOT/'assets/tape_thumbs'/('film' if film else 'vhs')
    with av.open(str(src)) as container:
        stream=container.streams.video[0]
        rate=round(float(stream.average_rate))
        frames=sum(1 for _ in container.decode(stream))
    rng=np.random.default_rng(zlib.crc32((series+tid).encode()))
    files=sorted(folder.glob('[0-9][0-9][0-9][0-9].jpg'))
    curve=tone_curve(files,tid,film)
    cmd=[FFMPEG,'-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','640x480','-r',str(rate),'-i','pipe:0','-i',str(src),
         '-map','0:v:0','-map','1:a:0','-c:a','copy','-c:v','libtheora','-q:v','8','-pix_fmt','yuv420p','-g','45','-threads','2',str(tmp)]
    @lru_cache(3)
    def get(j): return read(files[min(len(files)-1,j)])
    start=time.monotonic()
    best=0
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as pipe:
        for f in range(frames):
            framepos=f*meta['fps']/rate
            pos=framepos/meta['step']
            lo=math.floor(pos)
            img=between(get(lo),get(lo+1),pos-lo)
            img=develop(img,spec,round(framepos),curve,rng,film)
            if .20*frames<f<.78*frames and f%6==0:
                sample=cv.cvtColor(cv.resize(img,(160,120)),cv.COLOR_BGR2GRAY)
                score=sample.std()*(1-abs(f/frames-.5)*.5)
                if tid=='sy_insomnia' and not film and f<72: score*=2.5
                if score>best:
                    best,poster=score,img.copy()
            pipe.stdin.write(img.tobytes())
        pipe.stdin.close()
        if pipe.wait()!=0: raise ValueError('encoder failed')
    with av.open(str(tmp)) as c:
        assert c.streams.audio and sum(1 for _ in c.decode(video=0))==frames,(series,tid,frames)
    thumb=thumbs/(tid+'.jpg')
    assert cv.imwrite(str(thumb),cv.resize(poster,(320,240),interpolation=cv.INTER_AREA),[cv.IMWRITE_JPEG_QUALITY,94])
    import shutil,os
    shutil.copyfile(tmp,dst.with_suffix('.tmp'))
    os.replace(dst.with_suffix('.tmp'),dst)
    (folder/'.conformed').write_text(str(frames))
    print(series,tid,frames,round(time.monotonic()-start,1),dst.stat().st_size,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('negatives',type=Path)
    p.add_argument('--audio-root',type=Path,default=ROOT/'assets')
    p.add_argument('--watch',action='store_true')
    opts=p.parse_args()
    while True:
        markers=sorted(opts.negatives.glob('*/*/ready.json'))
        for m in markers:
            if not (m.parent/'.conformed').exists(): conform(m,opts.audio_root)
        if not opts.watch or len(markers)>=139: break
        time.sleep(6)
