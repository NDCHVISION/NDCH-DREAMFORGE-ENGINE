import re, json, subprocess, cv2, numpy as np, math
OUT='/home/claude/ndch-dreamforge-engine/remotion/public/sonnara'
import os; os.makedirs(OUT,exist_ok=True)
def split(name, groups):
    s=open(f'/home/claude/apparel/out/{name}_art.svg').read()
    head=s[:s.index('>')+1]
    inner=s[s.index('<g transform="translate(',0):s.rindex('</svg>')]
    tr=re.match(r'<g transform="([^"]+)">',inner).group(1)
    body=inner[inner.index('>')+1:inner.rindex('</g>')]
    tops=re.findall(r'<path fill="[^"]+"[^>]*?/>',body)
    wm=body[body.index('<g transform="translate('):]
    for gname,idxs,incl_wm in groups:
        content=''.join(tops[i] for i in idxs)+(wm if incl_wm else '')
        open(f'{OUT}/{name}_{gname}.svg','w').write(f'{head}<g transform="{tr}">{content}</g></svg>')
    return len(tops)
print(split('floorplan',[('cream',[0],False),('rust',[1],False),('text',[2],True),('all',[0,1,2],True)]))
print(split('filmstrip',[('olive',[0],False),('terra',[1],False),('cream',[2],False),('text',[3],True),('all',[0,1,2,3],True)]))
# route from rust layer
subprocess.run(['rsvg-convert','-w','1097',f'{OUT}/floorplan_rust.svg','-o','/tmp/rust.png'],check=True)
im=cv2.imread('/tmp/rust.png',cv2.IMREAD_UNCHANGED); a=im[:,:,3]
n,lab,st,cen=cv2.connectedComponentsWithStats((a>128).astype(np.uint8))
comps=[(st[i,4],cen[i],st[i,:4]) for i in range(1,n)]
comps.sort(key=lambda c:-c[0])
print([(c[0],c[1].round(1)) for c in comps[:4]], len(comps))
json.dump([[float(c[1][0]),float(c[1][1]),int(c[0]),c[2].tolist()] for c in comps],open('comps.json','w'))
