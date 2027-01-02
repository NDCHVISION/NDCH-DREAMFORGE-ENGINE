import re,sys
t=lambda s:(lambda h,m,x:f"{int(h):02d}:{int(m):02d}:{float(x):06.3f}".replace('.',','))(*s.split(':'))
o=[];
for l in open(sys.argv[1]):
    if l.startswith('Dialogue: 1'):
        p=l.split(',',9);o.append(f"{len(o)+1}\n{t(p[1])} --> {t(p[2])}\n{re.sub(r'{[^}]*}','',p[9]).strip()}\n")
open(sys.argv[2],'w').write('\n'.join(o))
