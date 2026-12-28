"""Splits farm.json into runner jobs. The last job also makes the lead-in frames its loop dissolve needs."""
import json,os,sys
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]; out=[]
for j in json.load(open(H+'/farm.json')):
    n=j.get('jobs',8); lo,hi=j.get('range',[0,900]); st=j.get('step',1); e=[lo+round((hi-lo)*i/n/st)*st for i in range(n)]+[hi]
    for a,b in zip(e,e[1:]): out.append(dict(film=j['film'],a=a,b=b,w=j.get('w',1080),h=j.get('h',1920),spp=j.get('spp',12),step=st,from_run=str(j.get('from_run','')),keep=j.get('keep',True)))
print('m='+json.dumps(out))
