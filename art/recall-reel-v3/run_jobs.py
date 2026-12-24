# run inside a background Blender: blender -b -P run_jobs.py -- jobs.json
import json, os, sys, time
D = os.path.dirname(os.path.abspath(__file__))
jobs = json.load(open(sys.argv[sys.argv.index('--') + 1]))
os.makedirs(os.path.join(D, 'shots'), exist_ok=True)
src = open(os.path.join(D, 'blender_shot.py')).read()
log = open(os.path.join(D, 'shots', 'log.txt'), 'a')
for j in jobs:
    if os.path.exists(j['out']):
        continue
    t = time.time()
    try:
        exec(src, {'P': j, '__name__': '__main__'})
        log.write(f"OK {os.path.basename(j['out'])} {time.time() - t:.0f}s\n")
    except Exception as e:
        log.write(f"FAIL {os.path.basename(j['out'])} {e}\n")
    log.flush()
log.write('ALL DONE\n'); log.close()
