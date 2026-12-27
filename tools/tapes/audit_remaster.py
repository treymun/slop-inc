"""Decode the complete Windows collection, including the soundtrack.

Usage: python tools/tapes/audit_remaster.py --original ../old-assets
Provide an original assets tree to check every audio sample, rate and frame count.
"""
import argparse
import hashlib
import json
from pathlib import Path

import av
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]


def decode(path):
    frames = samples = 0
    sound = hashlib.sha256()
    with av.open(str(path)) as clip:
        assert len(clip.streams.video) == len(clip.streams.audio) == 1, path
        stream = clip.streams.video[0]
        size = (stream.codec_context.width, stream.codec_context.height)
        rate = float(stream.average_rate)
        for frame in clip.decode(video=0, audio=0):
            if isinstance(frame, av.VideoFrame):
                frames += 1
            else:
                samples += frame.samples
                sound.update(frame.to_ndarray().tobytes())
        sr = clip.streams.audio[0].codec_context.sample_rate
    assert frames and samples, path
    return dict(dimensions=size, frames=frames, rate=rate, samples=samples, sample_rate=sr, audio=sound.hexdigest())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--original', type=Path)
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    clips = {}
    for era, directory, stem, rate in [('vhs', 'tapes', '', 30), ('film', 'tapes_1919', '_1919', 18)]:
        folder = ROOT / 'assets' / directory
        expected = set()
        for base in ['tapes', 'tapes_hist']:
            spec = Path(__file__).with_name(base + stem + '.json')
            expected.update(json.loads(spec.read_text(encoding='utf8'))['tapes'])
        actual = {f.stem for f in folder.glob('*.ogv')}
        assert actual == expected, (directory, sorted(actual ^ expected))
        for name in sorted(actual):
            thumb = ROOT / 'assets' / 'tape_thumbs' / era / (name + '.jpg')
            with Image.open(thumb) as poster:
                assert poster.size == (320, 240), thumb
                poster.load()
            key = directory + '/' + name + '.ogv'
            new = decode(ROOT / 'assets' / key)
            assert new['dimensions'] == (640, 480) and new['rate'] == rate, (key, new)
            if args.original:
                old = decode(args.original / key)
                for k in ('frames', 'rate', 'samples', 'sample_rate', 'audio'):
                    assert old[k] == new[k], (key, k, old[k], new[k])
            clips[key] = new
        print(directory, len(expected), 'verified', flush=True)
    print(len(clips), 'tapes,', sum(c['frames'] for c in clips.values()), 'frames,',
          sum(c['samples'] for c in clips.values()), 'samples')
    if args.report:
        args.report.write_text(json.dumps(clips, indent=2), encoding='utf8')


if __name__ == '__main__':
    main()
