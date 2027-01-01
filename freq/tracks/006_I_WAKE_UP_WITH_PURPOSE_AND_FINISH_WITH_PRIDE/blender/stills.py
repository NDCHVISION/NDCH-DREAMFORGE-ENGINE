import sys,time,math; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); import world as w
name,sz,S=sys.argv[1],sys.argv[2],int(sys.argv[3]); W,H=map(int,sz.split('x')); V=H>W; G=__import__('os').environ['GLB']; t=time.time(); w.reset(); D=math.radians
if name=='wide':  # over the turn, looking to Athens
    w.build('dawn'); w.camera((3,w.C+52,24.5),(0,-45,2),62 if V else 74,W,H); ev=.45
if name=='laps':
    w.build('dawn'); w.Hero('run',G).pose(.18,(11.05,30,0),0) ; w.camera((10.0,26.0,.36),(10.75,30,1.12),58 if V else 50,W,H,4.1,5.6); ev=.25
if name=='gate':
    w.build('dawn'); w.Hero('run',G).pose(.62,(2.2,-108,0),D(180)); w.camera((3.5,-112.9,1.25),(1.5,-70,2.6),56 if V else 62,W,H,5.1,5.6); ev=.25
if name=='finish':
    w.build('night'); h=w.Hero('sprint',G).pose(float(sys.argv[4]) if len(sys.argv)>4 else .02,(11.0,5.2,0),0); w.camera((10.2,0.55,.34),(10.85,5.2,1.10),52 if V else 50,W,H,4.7,4); ev=.35
if name=='city':
    w.build('gold'); r,z=w.seat(45); x,y=-(r+1.25),14.; q=w.Vector((798-x,-1148-y,0)).normalized(); sd=w.Vector((-q.y,q.x,0)); w.Hero('idle',G).pose(.3,(x,y,z),math.atan2(q.y,q.x)+D(90))
    p=w.Vector((x,y,z))-q*2.5+sd*(-.62)+w.Vector((0,0,2.05)); w.camera(p,p+q*20+w.Vector((0,0,-1.0))+sd*(1.6),46 if V else 58,W,H,2.7,11); ev=.0
print('BUILD',round(time.time()-t,1)); t=time.time(); w.render(f'out/{name}_{W}.png',W,H,S,ev); print('RENDER',round(time.time()-t,1))
