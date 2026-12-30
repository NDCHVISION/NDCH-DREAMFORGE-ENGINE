"""farm.json -> runner matrix. {"w":900,"spp":24,"chunk":14,"shots":{"h1":[0,70],...}}"""
import json,os
j=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'farm.json'))); out=[]
for n,(a,b) in j['shots'].items():
    k=max(1,round((b-a)/j.get('chunk',14))); e=[a+round((b-a)*i/k) for i in range(k+1)]
    out+=[dict(shot=n,a=x,b=y,w=j.get('w',900) if n in j['full'] else 720,spp=j.get('spp',24) if n in j['full'] else 14) for x,y in zip(e,e[1:])]
print('m='+json.dumps(out)); print(f'{len(out)} jobs',file=__import__('sys').stderr)
