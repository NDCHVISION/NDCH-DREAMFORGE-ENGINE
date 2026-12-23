import voice,numpy as np,json,re,subprocess
from faster_whisper import WhisperModel
CUES={'hook_00':["Clarity doesn't come first."],'hook_01':["*Movement* does."],'build_00':["You've been standing","in the dark,","waiting for a light","to come on."],'build_01':["It doesn't come that way."],
'pivot_00':["Some people cross caves","with no light at all."],'pivot_01':["They make a sound,","and the walls *answer.*"],'resolution_00':["Every step is a question."],'resolution_01':["The map draws itself","behind the one who moves."],
'mobius_close_00':["So make a sound."],'mobius_close_01':["Take the next step."],'mobius_close_02':["You'll learn what","everyone in the dark learns..."]}
m=WhisperModel('small.en',device='cpu',compute_type='int8');o=[]
import cv2
for n,at,a in voice.lines():
    x=cv2.resize(a.reshape(1,-1),(len(a)//3,1),interpolation=cv2.INTER_AREA)[0];w=[q for s in m.transcribe(x,word_timestamps=True)[0] for q in s.words];i=0;tot=sum(len(c.split()) for c in CUES[n]);assert len(w)==tot,(n,len(w),tot)
    on=np.where(np.abs(a)>.02)[0][0]/48000;s=[max(on,q.start) if k==0 else q.start for k,q in enumerate(w)];end=len(a)/48000-.08
    for c in CUES[n]:
        k=len(c.split());j=i+k;o.append([at+s[i],at+(s[j] if j<tot else end),c]);i=j
for p,q in zip(o,o[1:]):p[1]=min(max(p[1],p[0]+.7),q[0]) if q[0]-p[1]<.3 or p[1]-p[0]<.7 else p[1]+.12
o[-1][1]=28.92;o[0][0]=0
f=lambda t:f'{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}'
A='''[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
ScaledBorderAndShadow: yes
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Reel,Cormorant Garamond,72,&H00EBF2F5,&H000000FF,&H30000000,&H401A1B1C,-1,0,0,0,100,100,0,0,1,4,2,2,48,48,358,1
Style: T,Cormorant Garamond,74,&H006AC4E9,&H000000FF,&H60000000,&H00000000,-1,0,0,0,100,100,7,0,1,2,0,5,0,0,0,1
Style: U,Cormorant Garamond,29,&H00EBF2F5,&H000000FF,&H60000000,&H00000000,-1,0,0,0,100,100,5,0,1,1.5,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
for a,b,c in o:
    A+=f'Dialogue: 0,{f(a)},{f(b)},Reel,,0,0,0,,{{\\blur14\\bord10\\1a&HFF&\\3c&H000000&\\3a&H50&\\shad0}}{c.replace("*","")}\n'
    A+=f'Dialogue: 1,{f(a)},{f(b)},Reel,,0,0,0,,{{\\blur2}}'+re.sub(r'\*(.+?)\*',r'{\\1c&H6AC4E9&}\1{\\1c&HEBF2F5&}',c)+'\n'
    print(round(a,2),round(b,2),c)
E0='0:00:29.08,0:00:30.30'
fa='\\fad(260,200)\\blur1'
A+=f'Dialogue: 2,{E0},U,,0,0,0,,{{\\pos(360,332){fa}}}036\nDialogue: 2,{E0},T,,0,0,0,,{{\\pos(360,392){fa}}}SOUNDING\nDialogue: 2,{E0},U,,0,0,0,,{{\\pos(360,484){fa}}}MOVE. THEN SEE.\nDialogue: 2,{E0},U,,0,0,0,,{{\\pos(240,440)\\an7\\fad(260,200)\\bord0\\1c&H4FA9C6&\\p1}}m 0 0 l 240 0 240 2 0 2{{\\p0}}\n'
open('c36.ass','w').write(A)
