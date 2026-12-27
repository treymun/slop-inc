"""Bounded Blender batches and automatic retries. Use from the repository root.

python tools/tapes/batch_remaster.py --blender <path> --negatives builds/negatives
"""
import argparse, json, os, subprocess, time
from pathlib import Path

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--blender', default='blender')
    p.add_argument('--negatives', type=Path, default=Path('builds/negatives'))
    args = p.parse_args()
    out = args.negatives.resolve()
    out.mkdir(parents=True,exist_ok=True)
    env = dict(os.environ,NEGATIVES=str(out),PYTHONPATH='')
    shots = []
    for basename in ('tapes','tapes_1919','tapes_hist','tapes_hist_1919'):
        spec = Path('tools/tapes') / (basename+'.json')
        era = 'film' if '1919' in basename else 'vhs'
        for key in sorted(json.loads(spec.read_text(encoding='utf8'))['tapes']):
            folder = out/era/key
            shots.append((spec,key,folder))
    def pending(): return [s for s in shots if not (s[2]/'ready.json').is_file()]
    for attempt in range(3):
        todo = pending()
        while todo:
            spec = todo[0][0]
            batch = []
            # A fresh process isolates large casts and bounds native GPU memory.
            limit = 1 if attempt or 'hist' in spec.name or todo[0][1].startswith('ev_') else 5
            while todo and todo[0][0]==spec and len(batch)<limit:
                batch.append(todo.pop(0)[1])
            stamp = time.strftime('%H%M%S')
            log = out / (stamp+'-'+spec.stem+'-'+batch[0]+'.log')
            print(stamp,len(shots)-len(pending()),'/',len(shots),spec.name,','.join(batch),flush=True)
            with log.open('wb') as f:
                try:
                    subprocess.run([args.blender,'-b','-t','8','-P','tools/tapes/remaster.py','--',str(spec),','.join(batch)],
                                   env=env,stdout=f,stderr=subprocess.STDOUT,timeout=900*len(batch))
                except subprocess.TimeoutExpired:
                    print('Timed out',batch,flush=True)
        if not pending(): break
    if pending(): raise SystemExit('Incomplete: '+str(pending()))
    print('All',len(shots),'negatives complete',flush=True)

if __name__=='__main__': main()
