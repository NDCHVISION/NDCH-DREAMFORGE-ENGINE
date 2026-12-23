import sys; sys.argv=['film.py','dawn','180x320','6','24','out/x']
exec(open('film.py').read().split("if __name__=='__main__'")[0].replace("os.path.abspath(__file__)","'film.py'"))
W,H=180,320; w.reset(); CAST=Cast(); flat(None,'Left'); bad=0;n=0;mj=0;prev=None;gap=[]
def ground(x,y):
    best=w.Z1
    for i in range(23):
        r,z=w.seat(i)
        if x>=r: best=z
        if abs(y-AY)<=.55 and r-.35<=x<=r+.01: best=max(best,z-w.RISE/2)
    return best
for k in range(24*4):
    t=66+k/24; climb(t,66,5); h=CAST.get('sprint'); cur=[]
    for s in('Left','Right'):
        for b in('ToeBase','Foot'):
            q=hd(h,s+b); g=ground(q.x,q.y); d=q.z-(.02 if b=='ToeBase' else .10)-g; gap.append(d); n+=1
            if d<-.02: bad+=1
        cur+=[hd(h,s+'Foot'),hd(h,s+'Leg')]
    if prev: mj=max(mj,max((a-b).length for a,b in zip(cur,prev)))
    prev=cur
print('QC climb samples',n,'inside marble',bad,'deepest',round(min(gap),3),'max joint step m/frame',round(mj,3))
