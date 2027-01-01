"""How page.rgba.gz and trimmings.json were made: the printed page and the strips already on the table, both straight from margin.py.
Needs the branch claude/mechanica-art-2027 (margin.py is not on main yet) and its Python setup. Only needed again if the film changes.
  python3 export.py <that branch>/art/mechanica <folder holding CG7.ttf>"""
import sys,json,gzip,numpy as np
import os; out_dir=os.path.dirname(os.path.abspath(__file__)); M_=os.path.abspath(sys.argv[1]); os.chdir(sys.argv[2]); sys.path[:0]=[M_,M_+'/films']
import margin as M
from math import *
im=M.pageimg(v=0)
a=np.dstack([im[::-1],np.full(im.shape[:2],255,'u1')]); gzip.open(out_dir+'/page.rgba.gz','wb',6).write(a.tobytes()); print(im.shape)
r=np.random.default_rng(66); PH=M.PH; out=[]
for k in range(9):
    a=r.uniform(-.9,.9)+ (0 if k%2 else pi/2); L=np.linspace(-.5,.5,41)[:,None]*PH; c=np.array([r.uniform(.75,1.9),r.uniform(-1.2,1.3),.012+.010*k]) if k<6 else np.array([r.uniform(2.6,3.6),r.uniform(.70,1.35),.012+.008*k]); dr=np.array([cos(a),sin(a),0]); P=c+L*dr+np.c_[np.zeros((41,2)),(.05+.10*r.random())*(np.abs(L[:,0])*1.0)**2.2]
    out.append(dict(P=P.round(4).tolist(),W=[round(-sin(a),4),round(cos(a),4),0]))
json.dump(out,open(out_dir+'/trimmings.json','w'),separators=(',',':'))
