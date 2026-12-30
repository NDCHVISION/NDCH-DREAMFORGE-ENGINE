G=[("You know exactly",.05,.92),("how to *hurt them.*",1.60,2.45),("You learned it",2.75,3.44),("from *someone who did.*",3.60,4.55),("The *chain*",5.02,5.62),("and the *key*",5.72,6.48),("come from the *same iron.*",6.85,8.20),("Iron has no *loyalty.*",8.78,10.55),("Neither does a *voice.*",11.0,12.45),("The same words",13.08,13.80),("that *wound* a child",13.86,14.92),("can *raise* one.",15.0,16.05),("The metal was",16.76,17.34),("*never guilty.*",17.38,18.30),("The *hand*",18.90,19.36),("that chose the *mold* was.",19.40,21.40),("Look at what",22.2,22.62),("you're *holding.*",22.66,23.35),("Your *anger.*",23.76,24.45),("Your *silence.*",24.96,25.85),("*Raw iron.*",26.40,27.45),("You are not the metal.",28.1,29.2),("You are the *hand.*",29.6,30.6),("So cast the *key.*",31.30,32.55),("Because you know...",33.85,34.73)]
def ts(t):return f"0:{int(t//60):02d}:{t%60:05.2f}"
out=open('/home/claude/ndch-dreamforge-engine/reels/express/recuts/032_FREE_FALL/c32.ass').read().split('Dialogue:')[0]
for k,(s,a,b) in enumerate(G):
    a=.0 if k==0 else a-.04;e=b+(.28 if not s.startswith('So cast') else .25)
    if k+1<len(G):e=min(e,G[k+1][1]-.05)
    else:e=34.91
    if s=='You are the *hand.*':e=30.58
    y=r'{\pos(360,1036)}';c=s;o=True
    while '*' in c:c=c.replace('*',r'{\1c&H6AC4E9&}' if o else r'{\1c&HEBF2F5&}',1);o=not o
    p=s.replace('*','');f=r'\fad(60,60)' if k else r'\fad(0,60)'
    out+=f"Dialogue: 0,{ts(a)},{ts(e)},Reel,,0,0,0,,{y}{{{f}\\blur14\\bord11\\1a&HFF&\\3c&H000000&\\3a&H30&\\shad0}}{p}\nDialogue: 1,{ts(a)},{ts(e)},Reel,,0,0,0,,{y}{{{f}\\blur1.2\\bord3}}{c}\n"
out+=f"Dialogue: 1,{ts(32.98)},{ts(33.76)},Reel,,0,0,0,,{{\\pos(360,1036)\\fad(120,60)\\fs58\\fsp14\\blur1.5}}SAME IRON\n"
open('c31.ass','w').write(out)
