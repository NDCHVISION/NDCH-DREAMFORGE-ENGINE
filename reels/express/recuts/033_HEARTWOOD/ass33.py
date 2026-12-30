import json
from tl import W,t2n,L
w=[(x,t2n(s),s,e) for x,s,e in W]
G=[("You've heard it *for years.*",5),("Same verdict,",2),("*different voices.*",2),("Repeat anything enough",3),("and it sounds like *fact.*",5),("It isn't *proof.*",3),("It's *volume.*",2),("An echo is loud",4),("because it has *no source.*",5),("You are *not* an echo.",5),("You are the *rings* in the tree.",7),("Every year you kept growing",5),("is *still in there.*",4),("To change that,",3),("they'd have to *fence you in.*",6),("A tree doesn't argue",4),("with a fence.",3),("It *grows around it.*",4),("Stay *rooted.*",2),("Keep adding *rings.*",3),("Let them keep saying it...",5)]
def ts(t):return f"0:{int(t//60):02d}:{t%60:05.2f}"
i=0;R=[]
for s,n in G:
    ws=w[i:i+n];i+=n;a=ws[0][1];b=ws[-1][1]+(ws[-1][3]-ws[-1][2])
    a={'Same verdict,':1.55,'A tree doesn':23.55}.get(s[:12] if s[0]=='A' else s,a);R.append([s,a,b])
assert i==len(w),(i,len(w))
out=open('/home/claude/hub/reels/express/recuts/034_ANECHOIC/c34.ass').read().split('Dialogue:')[0]
print(out[-60:])
for k,(s,a,b) in enumerate(R):
    a=max(.03,a-.05);e=min(b+.30,34.32)
    if k+1<len(R):e=min(e,R[k+1][1]-.05)
    y=r'{\pos(360,1022)}'
    c=s;o=True
    while '*' in c:c=c.replace('*',r'{\1c&H6AC4E9&}' if o else r'{\1c&HEBF2F5&}',1);o=not o
    p=s.replace('*','');f=r'\fad(0,0)' if s in('It isn\'t *proof.*','It\'s *volume.*','You are *not* an echo.','Stay *rooted.*') else (r'\fad(60,60)' if k else r'\fad(0,60)')
    if s.startswith('It *grows'):e=27.95
    out+=f"Dialogue: 0,{ts(a)},{ts(e)},Reel,,0,0,0,,{y}{{{f}\\blur14\\bord10\\1a&HFF&\\3c&H000000&\\3a&H40&\\shad0}}{p}\nDialogue: 1,{ts(a)},{ts(e)},Reel,,0,0,0,,{y}{{{f}\\blur1.5}}{c}\n";print(f'{a:6.2f} {e:6.2f} {p}')
out+=f"Dialogue: 1,{ts(28.74)},{ts(30.08)},Reel,,0,0,0,,{{\\pos(360,980)\\fad(260,60)\\fs74\\fsp14\\blur1.5}}HEARTWOOD\n"
open('c33.ass','w').write(out.replace('Garamond,72,','Garamond,86,'))
