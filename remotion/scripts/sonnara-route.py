import json, math, numpy as np
c=json.load(open('comps.json'))
dot=c[0]; arrow=c[1]; dashes=c[2:]
order=[]; cur=np.array(dot[:2]); rem=dashes[:]
while rem:
    j=min(range(len(rem)),key=lambda i:np.hypot(*(np.array(rem[i][:2])-cur)))
    order.append(rem.pop(j)); cur=np.array(order[-1][:2])
pts=[dot[:2]]+[d[:2] for d in order]+[arrow[:2]]
print([ (round(p[0]),round(p[1])) for p in pts])
print('dash bboxes', [d[3] for d in order[:5]])
print('dot bbox',dot[3],'arrow bbox',arrow[3])
# catmull-rom sampling
P=np.array(pts)
def cr(p0,p1,p2,p3,t):
    return 0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3)
Q=[P[0]-(P[1]-P[0])]+list(P)+[P[-1]+(P[-1]-P[-2])]
S=[]
for i in range(1,len(Q)-2):
    for t in np.linspace(0,1,20,endpoint=False): S.append(cr(Q[i-1],Q[i],Q[i+1],Q[i+2],t))
S.append(P[-1]); S=np.array(S)
seg=np.hypot(*np.diff(S,axis=0).T); L=np.concatenate([[0],np.cumsum(seg)])
# resample 400 even
u=np.linspace(0,L[-1],400); X=np.interp(u,L,S[:,0]); Y=np.interp(u,L,S[:,1])
d='M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in zip(X,Y))
# where dashes end (arrow start) as fraction
la=np.hypot(*(P[-1]-P[-2])); 
json.dump({'d':d,'len':float(L[-1]),'pts':[[round(float(x),1),round(float(y),1)] for x,y in zip(X,Y)],'arrowFrac':float((L[-1]-la*0.6)/L[-1])},open('/home/claude/ndch-dreamforge-engine/remotion/src/sonnara/route.json','w') if False else open('route.json','w'))
print('len',L[-1])
