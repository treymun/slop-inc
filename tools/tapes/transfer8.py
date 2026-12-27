"""Finish the exposed frames from tools/tapes/stage8.py, with a fresh stereo 48k WAV.

    python tools/tapes/transfer8.py PLATE MIX.wav OUTPUT.ogv
    python tools/tapes/transfer8.py PLATE MIX.wav SCREENING.mp4 --preview

Requires av, imageio-ffmpeg, numpy and opencv-python-headless. No optical flow,
frame blending, resynthesis, automatic release installation or external assets.
Keep parent mixes near -4 dBFS peak. The decoded delivery must stay under -1.5.
"""
import argparse
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile
import time

import av
import cv2 as cv
import imageio_ffmpeg
import numpy as np

if __package__:
    from . import transfer8_sound as sound, transfer8_stock as stock
else:
    import transfer8_sound as sound
    import transfer8_stock as stock

HERE = Path(__file__).resolve().parent
W, H = stock.W, stock.H
# 791.4 s in the original catalogue. Reserve space for added shots and audio.
BYTES_PER_SECOND = 1.21*1024**2


def _inputs(plate):
    meta = json.loads((plate/'ready.json').read_text(encoding='utf8'))
    tid = meta['id']
    source = HERE / Path(meta['source']).name
    spec = json.loads(source.read_text(encoding='utf8'))['tapes'][tid]
    # The completed stage manifest carries authoritative in-scene changes,
    # including on-set camera time, issue stock, night mode and grab cues.
    for field in ('film','vhs'):
        if field in meta:
            spec[field] = dict(spec.get(field,{}), **meta[field])
    if 'night' in meta:
        spec['night'] = meta['night']
    sequence = meta['indices']
    if not sequence or sequence != sorted(set(sequence)) or sequence[0] < 1 or sequence[-1] > meta['frames']:
        raise ValueError(f'Shot {tid} has invalid negative frame order')
    cfg = stock.plan(meta,spec)
    expected = 18 if cfg['medium']=='film' else 30
    if not meta.get('calibration',False):
        if meta['fps'] != 30 or meta['rate'] != expected:
            raise ValueError(f'Shot {tid} must use native {expected} Hz delivery')
        frames = meta['frames']
        expected_sequence = [min(frames, 1+round(i * 30 / expected)) for i in range(round(frames * expected / 30))]
        if sequence != expected_sequence:
            raise ValueError(f'Shot {tid} is missing or has mistimed exposures')
    files = [plate / f'{int(i):04d}.jpg' for i in sequence]
    missing = next((f for f in files if not f.is_file()),None)
    if missing:
        raise FileNotFoundError(missing)
    return meta, spec, cfg, files


def _encoder(audio, output, rate, preview, quality):
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), '-nostdin','-y','-loglevel','error',
           '-threads','1','-filter_threads','1','-filter_complex_threads','1',
           '-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(rate),'-i','pipe:0',
           '-threads','1','-i',str(audio),'-map','0:v:0','-map','1:a:0']
    if preview:
        cmd += ['-c:v','libx264','-preset','veryfast','-crf','16','-c:a','aac','-b:a','192k',
                '-movflags','+faststart','-f','mp4']
    else:
        cmd += ['-c:v','libtheora','-q:v',f'{quality:.2f}','-c:a','libvorbis','-q:a','5','-f','ogg']
    cmd += ['-ar','48000','-ac','2','-pix_fmt','yuv420p','-g', str(int(rate*1.5)),
            '-threads:v','2','-threads:a','1',str(output)]
    return cmd


def _verify(path, rate, count, preview):
    peak, samples, frames = 0.,0,0
    with av.open(str(path)) as movie:
        if not movie.streams.video or not movie.streams.audio:
            raise ValueError('Incomplete encoded stream')
        v = movie.streams.video[0]
        v.cctx.thread_count = 1
        a = movie.streams.audio[0]
        if (v.cctx.width,v.cctx.height) != (W,H) or abs(float(v.average_rate)-rate)>.001:
            raise ValueError('Unexpected video dimensions or playback rate')
        if v.cctx.name != ('h264' if preview else 'theora') or a.cctx.rate!=48000 or a.cctx.channels!=2:
            raise ValueError('Unexpected stream format')
        for frame in movie.decode(video=0,audio=0):
            if isinstance(frame,av.VideoFrame):
                frames += 1
            else:
                samples += frame.samples
                peak = max(peak,float(np.max(np.abs(frame.to_ndarray()))))
    seconds = samples / sound.RATE
    if frames!=count or abs(seconds-count/rate)>max(1./rate,1024/sound.RATE)+.001:
        raise ValueError(f'Conform failure: {frames}/{count} frames, audio duration {seconds:.6f} s')
    return peak, seconds


def _render(cmd, files, transfer, cfg, preview):
    best, poster, poster_index = -1.,None,0
    wanted = cfg.get('poster_frame',-1)
    projector = stock.Projector(cfg) if preview else None
    with subprocess.Popen(cmd, stdin=subprocess.PIPE, creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)) as proc:
        try:
            for k,path in enumerate(files):
                image = transfer.expose(cv.imread(str(path)),k)
                if projector:
                    image = projector.project(image,k/cfg['rate'])
                # Prefer stable exposures near mid-shot. A director can request
                # a specific source-frame number, even on the 18 Hz film grid.
                if wanted >= 1 or (.16 <= k/len(files) <= .83 and k%3==0) or poster is None:
                    if wanted >= 1:
                        score = 1./(1.+abs(transfer.meta['indices'][k]-wanted))
                    else:
                        thumb = cv.resize(image,(160,120),interpolation=cv.INTER_AREA)
                        luma = cv.cvtColor(thumb,cv.COLOR_BGR2GRAY)[20:98,22:138]
                        score = (1.+luma.std())*(1.-.78*abs(k/len(files)-.49))
                    if score>best:
                        best, poster_index = score,k
                        poster = cv.resize(image,(320,240),interpolation=cv.INTER_AREA)
                proc.stdin.write(memoryview(np.ascontiguousarray(image)))
        finally:
            proc.stdin.close()
        if proc.wait()!=0:
            raise RuntimeError('Video encoder did not finish')
    return poster, poster_index


def finish(plate, audio, target, preview=False):
    """Return a JSON-safe delivery report. Install only after full decode checks.

    The OGV carries source-specific physical damage. A preview MP4 also shows
    the default live projection. No other transfer is applied to that MP4.
    The shared index entry should receive the returned scan8 object.
    """
    cv.setNumThreads(1)
    start = time.monotonic()
    plate, audio, target = map(Path,(plate,audio,target))
    meta, spec, cfg, files = _inputs(plate)
    seconds = len(files)/cfg['rate']
    budget = math.ceil(BYTES_PER_SECOND*seconds)
    source = sound.load(audio,seconds,cfg['rate'])
    mixed = sound.transfer(source,cfg)
    target.parent.mkdir(parents=True,exist_ok=True)
    quality = 8.0
    prefix = 'proof' if preview else 'transfer8'
    poster_path = plate/('poster-preview.jpg' if preview else 'poster.jpg')
    with tempfile.TemporaryDirectory(prefix='.transfer-',dir=target.parent) as work:
        movie = Path(work)/('temp.mp4' if preview else 'temp.ogv')
        mix = Path(work)/'track.wav'
        for attempt in range(4):
            sound.save(mix,mixed)
            tr = stock.Transfer(meta,spec,cfg,files)
            cmd = _encoder(mix,movie,cfg['rate'],preview,quality)
            poster,poster_index = _render(cmd,files,tr,cfg,preview)
            size = movie.stat().st_size
            if not preview and size>budget and quality>5.5 and attempt<2:
                quality = max(5.5,quality-.45-1.8*math.log2(size/budget))
                continue
            peak, duration = _verify(movie,cfg['rate'],len(files),preview)
            if peak > sound.LIMIT:
                mixed *= (.93*sound.LIMIT)/peak
                continue
            break
        else:
            raise ValueError('Could not keep decoded audio below -1.5 dBFS')
        if not cv.imwrite(str(poster_path),poster,[cv.IMWRITE_JPEG_QUALITY,95]):
            raise OSError(f'Cannot write {poster_path}')
        os.replace(movie,target)
    report = dict(id=meta['id'], source=meta['source'], medium=cfg['medium'], scan8=cfg,
                  frames=len(files), rate=cfg['rate'], width=W, height=H,
                  seconds=round(seconds,6), audio_seconds=round(duration,6),
                  bytes=size, budget_bytes=budget, over_budget=bool(size>budget and not preview),
                  quality=None if preview else round(quality,2), preview=bool(preview),
                  peak_dbfs=round(20*math.log10(max(1.e-7,peak)),4),
                  input_peak_dbfs=sound.dbfs(source), poster=str(poster_path),
                  poster_frame=meta['indices'][poster_index],
                  elapsed_s=round(time.monotonic()-start,3))
    if meta.get('calibration'):
        report['calibration']=True
    (plate/(prefix+'.json')).write_text(json.dumps(report,indent=2),encoding='utf8')
    return report


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plate', type=Path)
    parser.add_argument('audio', type=Path)
    parser.add_argument('target', type=Path)
    parser.add_argument('--preview', action='store_true')
    print(json.dumps(finish(**vars(parser.parse_args())),indent=2))

