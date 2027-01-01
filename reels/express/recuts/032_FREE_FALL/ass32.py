import json
from tl import W,t2n,L
w=[(x,t2n(s),s,e) for x,s,e in W]
G=[("Faith feels exactly",3),("like *falling.*",2),("Nobody warns you.",3),("The old plan is *gone.*",5),("The ground is a *rumor.*",5),("Every instinct says",3),("*grab something.*",2),("But you packed this",4),("in the *dark.*",3),("Every early alarm.",3),("Every promise kept",3),("with *no one* counting.",4),("Free fall isn't failure.",4),("It's the sky between",4),("who you *were*",3),("and who you're *becoming.*",4),("Heart loud.",2),("Nothing to hold.",3),("Wondering if it was enough.",5),("*It was.*",2),("Stop clawing at the air.",5),("You packed it.",3),("Now *pull...*",2)]
fix={'Free':18.68,'But':11.0,'It':30.78,'The':None}
def ts(t):return f"0:{int(t//60):02d}:{t%60:05.2f}"
i=0;R=[]
for s,n in G:
    ws=w[i:i+n];i+=n;a=ws[0][1];b=ws[-1][1]+(ws[-1][3]-ws[-1][2])
    if s.startswith(('But','*It was','Free')):a=fix[s.strip('*').split()[0]]
    R.append([s,a,b])
assert i==len(w),(i,len(w))
R[-1][1]=35.95;R[-1][2]=36.78
out=open('/home/claude/hub/reels/express/recuts/034_ANECHOIC/c34.ass').read().split('Dialogue:')[0]
print(out[-60:])
for k,(s,a,b) in enumerate(R):
    a=max(.03,a-.05);e=b+.30
    if k+1<len(R):e=min(e,R[k+1][1]-.05)
    if s.startswith('You packed'):e=min(e,35.48)
    y=r'{\pos(360,1022)}' if not s.startswith('Now') else r'{\pos(360,770)\fs104}'
    c=s;o=True
    while '*' in c:c=c.replace('*',r'{\1c&H6AC4E9&}' if o else r'{\1c&HEBF2F5&}',1);o=not o
    p=s.replace('*','');f=r'\fad(60,60)' if k else r'\fad(0,60)'
    out+=f"Dialogue: 0,{ts(a)},{ts(e)},Reel,,0,0,0,,{y}{{{f}\\blur14\\bord10\\1a&HFF&\\3c&H000000&\\3a&H40&\\shad0}}{p}\nDialogue: 1,{ts(a)},{ts(e)},Reel,,0,0,0,,{y}{{{f}\\blur1.5}}{c}\n";print(f'{a:6.2f} {e:6.2f} {p}')
out+=f"Dialogue: 1,{ts(37.15)},{ts(38.36)},Reel,,0,0,0,,{{\\pos(360,770)\\fad(180,60)\\fs58\\fsp14\\blur1.5}}FREE FALL\n"
open('c32.ass','w').write(out.replace('Garamond,72,','Garamond,86,'))
