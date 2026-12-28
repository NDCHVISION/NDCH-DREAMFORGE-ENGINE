"""Splits art/farm2027.json into runner jobs. {"still":"fitting","view":"final","w":4000,"h":5000,"spp":96,"jobs":10} or {"film":"clearance","w":1080,"h":1920,"spp":14,"jobs":16,"range":[0,900],"step":1}"""
import json,os
out=[]
for j in json.load(open(os.path.dirname(os.path.abspath(__file__))+'/farm2027.json')):
    n=j.get('jobs',8)
    if 'still' in j:
        for i in range(n): out.append(dict(kind='still',name=j['still'],view=j['view'],a=i,b=n,w=j['w'],h=j['h'],spp=j['spp'],step=1))
    else:
        lo,hi=j.get('range',[0,900]); st=j.get('step',1); e=[lo+round((hi-lo)*i/n/st)*st for i in range(n)]+[hi]
        for a,b in zip(e,e[1:]):
            if b>a: out.append(dict(kind='film',name=j['film'],view='-',a=a,b=b,w=j.get('w',1080),h=j.get('h',1920),spp=j.get('spp',12),step=st))
print('m='+json.dumps(out))
