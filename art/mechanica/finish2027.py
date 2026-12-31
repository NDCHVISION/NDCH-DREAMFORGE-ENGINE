"""finish2027.py <film> <folder of farm parts> <outdir> : one film from its rendered pieces to everything that ships with it.
Joins the clean pieces, lays the captions over them (so wording can change without a render), adds the score, then writes captions, transcript, stems, contact sheet, a small review copy and manifest.json, and stops if the count, length, size or loudness is wrong."""
import sys,glob,subprocess as sp,os,json,re,importlib,hashlib,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/films',H+'/../resonance-blender']
NAMES=dict(night_press='THE_NIGHT_PRESS',fitting='THE_FITTING',clearance='CLEARANCE',carbon='CARBON',last_row='THE_LAST_ROW',backstop='BACKSTOP',second_hand='SECOND_HAND',margin='THE_MARGIN',overburden='OVERBURDEN',the_take='THE_TAKE',night_shift='NIGHT_SHIFT',negative='THE_NEGATIVE')
f,d,O=sys.argv[1:4]; T=NAMES[f]; o=f'{O}/{T}'; os.makedirs(o,exist_ok=True); W,HH=1080,1920
run=lambda *c:sp.run(c,capture_output=True,text=True)
def probe(p): return json.loads(run('ffprobe','-v','error','-count_frames','-show_entries','stream=codec_name,width,height,r_frame_rate,nb_read_frames,bit_rate,pix_fmt,sample_rate,duration','-show_entries','format=duration,size','-of','json',p).stdout)
def loud(p): q=re.findall(r'(I|Peak): +(\S+) ',run('ffmpeg','-hide_banner','-i',p,'-af','ebur128=peak=true','-f','null','-').stderr); return {a:float(b) for a,b in q[-2:]}
parts=sorted(glob.glob(f'{d}/clean_{f}_*.mp4')); lst=f'{o}/.l.txt'; open(lst,'w').write(''.join(f"file '{os.path.abspath(x)}'\n" for x in parts)); raw=f'{o}/.clean.mp4'; print(run('ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',lst,'-c','copy',raw).stderr[-300:],end='')
n=int(probe(raw)['streams'][0]['nb_read_frames']); assert n==900,f'{f}: {n} frames, expected 900'
import comp; comp.W,comp.H=W,HH; F=importlib.import_module(f); assert all(c[3].get('y',1385)<=1562 for c in F.CAPS if len(c)>3),'caption under the platform buttons (CAPTIONS.md: 358 px up)'; ENC=['-c:v','libx264','-preset','fast','-crf','16','-maxrate','40M','-bufsize','80M','-pix_fmt','yuv420p','-g','30','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','320k','-ar','48000','-movflags','+faststart','-t','30']
if getattr(F,'LOOPX',0):   # the last frames melt into the first, for films whose end pose already lies on top of the opening
    k=F.LOOPX; r2=f'{o}/.loop.mp4'; run('ffmpeg','-y','-loglevel','error','-i',raw,'-frames:v','1',f'{o}/.f0.png'); q=run('ffmpeg','-y','-loglevel','error','-i',raw,'-loop','1','-r','30','-i',f'{o}/.f0.png','-filter_complex',f'[1]format=yuva420p,fade=in:st={(900-k)/30:.4f}:d={k/30:.4f}:alpha=1[v];[0][v]overlay=shortest=1','-frames:v','900','-c:v','libx264','-preset','fast','-crf','8','-pix_fmt','yuv420p','-r','30',r2); assert q.returncode==0,q.stderr; raw=r2
clean,cap=f'{o}/{T}_NDCH_film_clean.mp4',f'{o}/{T}_NDCH_film_captioned.mp4'
r=run('ffmpeg','-y','-loglevel','error','-i',raw,'-i',f'{f}.wav','-map','0:v','-map','1:a',*ENC,clean); assert r.returncode==0,r.stderr
R=sp.Popen(['ffmpeg','-loglevel','error','-i',raw,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE); E=sp.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{HH}','-r','30','-i','-','-i',f'{f}.wav','-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv',*ENC,cap],stdin=sp.PIPE)
for i in range(900):
    b=R.stdout.read(W*HH*3); c,a=comp.caption(F,i)
    if c is not None and a>0:
        p=np.frombuffer(b,'u1').reshape(HH,W,3).copy(); ys=np.where(c[...,3].max(1)>0)[0]; y0,y1=ys[0],ys[-1]+1; q=c[y0:y1].astype('f4'); al=q[...,3:]/255*a; p[y0:y1]=np.clip(p[y0:y1]*(1-al)+q[...,:3]*a+.5,0,255).astype('u1'); b=p.tobytes()
    E.stdin.write(b)
E.stdin.close(); assert E.wait()==0; os.remove(raw); os.remove(lst)
for s in('hits','music','bed'): run('ffmpeg','-y','-loglevel','error','-i',f'{f}_stem_{s}.wav','-c:a','flac',f'{o}/{T}_stem_{s}.flac')
run('cp',f'{f}.wav',f'{o}/{T}_mix.wav'); t=lambda x:'%02d:%02d:%02d,%03d'%(0,0,x//30,round(x%30/30*1000)); L=[' '.join(c[0]).replace('*','') for c in F.CAPS]
open(f'{o}/{T}_captions.srt','w').write('\n'.join(f"{i+1}\n{t(c[1])} --> {t(c[2])}\n{l}\n" for i,(c,l) in enumerate(zip(F.CAPS,L)))); open(f'{o}/{T}_transcript.txt','w').write('No spoken words. On-screen lines:\n'+'\n'.join(L)+'\n')
run('ffmpeg','-y','-loglevel','error','-i',cap,'-vf',"select='not(mod(n,38))',scale=270:480,tile=8x3",'-frames:v','1','-q:v','3',f'{o}/{T}_contact_sheet.jpg'); run('ffmpeg','-y','-loglevel','error','-i',cap,'-vf','scale=540:960','-c:v','libx264','-preset','slow','-b:v','860k','-maxrate','1100k','-bufsize','2M','-c:a','aac','-b:a','96k','-movflags','+faststart',f'{o}/{T}_review_540p.mp4')
M=dict(film=T,seconds=30,frames=900,fps=30,size=[W,HH],source=f'art/mechanica/films/{f}.py',score=f'art/mechanica/films/{f}.py score()',captions=L,commit=run('git','-C',H,'rev-parse','HEAD').stdout.strip(),files={})
for p in(clean,cap):
    q=probe(p); v,a=q['streams'][:2]; l=loud(p); assert v['nb_read_frames']=='900' and float(v['duration'])==30. and (v['width'],v['height'])==(W,HH) and abs(l['I']+14)<=1 and l['Peak']<=-1,(p,v,l); M['files'][os.path.basename(p)]=dict(video=v['codec_name'],mbps=round(int(v['bit_rate'])/1e6,1),crf=16,audio=a['codec_name'],lufs=l['I'],true_peak_dbtp=l['Peak'],bytes=int(q['format']['size']),sha256=hashlib.sha256(open(p,'rb').read()).hexdigest())
json.dump(M,open(f'{o}/manifest.json','w'),indent=1); print(T,'ok',json.dumps({k:{a:b for a,b in v.items() if a!='sha256'} for k,v in M['files'].items()}))
