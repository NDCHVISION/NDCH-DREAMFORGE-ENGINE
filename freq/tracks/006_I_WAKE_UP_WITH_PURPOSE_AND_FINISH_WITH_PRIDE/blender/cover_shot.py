# a clean hero still for the 006 covers: he faces the Acropolis at sunrise. cover_shot.py <WxH> <spp> <out.png> <side> <back> <up> <aimleft> <aimup> <fov>
import sys; sys.argv,A=['film.py'],sys.argv[1:]; exec(compile(open('/home/claude/f6b/film.py').read().split("if __name__=='__main__'")[0],'film.py','exec'))
W,H=map(int,A[0].split('x')); spp=int(A[1]); side,back,up,al,au,fov=map(float,A[3:9]); w.reset(); w.build('gold'); CAST=Cast(); flat(None,'Left')
x,y,z,q,s=ov(); CAST.pose('idle',.12,(x,y,z),math.atan2(q.y,q.x)+D(90)); p=V((x,y,z))-q*back+s*side+V((0,0,up)); cam(p,p+q*20+V((0,0,au))+s*al,fov,back,11)
if RING: RING.hide_render=True
w.render(A[2],W,H,spp,next(k for k in SH if k['n']=='G1')['ev'])
