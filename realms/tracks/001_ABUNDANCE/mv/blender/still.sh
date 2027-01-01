#!/bin/bash
# still.sh BEAT "frames" OUT : small finished stills
cd /home/claude/abn; rm -rf st/s_$1; python3 mstage.py render $1 $2 ${W:-540} 4 st/s_$1 2>&1 | grep -E "^F|Error|error" ; python3 - $1 $3 <<'P'
import comp2 as C,json,glob,cv2,numpy as np,sys
b,o=sys.argv[1:]; I=[]
for p in sorted(glob.glob(f'st/s_{b}/0*.exr')):
    x,z=C.exr(p); m=json.load(open(p[:-3]+'json')); m['ex']+=dict(walk=.75,rope=.15).get(b,0.); I.append(C.finish(x,z,m,540,960,grain=.5))
cv2.imwrite(o,np.hstack(I),[1,90])
P
