"""Adds music to the LEDGER hook Reels: picks the window of an unused NDCH library take (suno-archive release, library__<name>.mp3)
whose hits land nearest the text cuts, then levels to -14 LUFS. Record of the Jan 1, 2027 runs (011 to 015, then 016 to 020); the paths are that session's.
Instagram-only Reels have no audio step in Meta's scheduler, so the sound has to be in the file. One take per Reel, never reused.
"""
import sys; sys.path.insert(0,'/home/claude/ndch-dreamforge-engine/docs/ndch-ledger/kit'); from hook_reels import hold
import librosa,numpy as np,json,re,subprocess,glob,soundfile as sf
B=json.load(open('/home/claude/ndch-dreamforge-engine/docs/ndch-ledger/kit/reel_beats.json'))
# 011 to 015: silent-protocol, glass-ledger, silent-protocol-1, gold-ledger-1, laws-in-glass
T={'016':'three-note-pressure','017':'gold-glass-hours','018':'subterranean-architecture','019':'gold-glass-hours-1','020':'subterranean-architecture-1'}
out={}
for n,t in T.items():
  v=glob.glob(f'/home/claude/r6/v/{n}_*.mp4')[0]
  D=float(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=duration','-of','csv=p=0',v]))
  cuts=[3.0];
  for b in B[n]: cuts.append(cuts[-1]+round(hold(b)*30)/30)
  y,sr=librosa.load(t+'.mp3',sr=22050); hop=256; fps=sr/hop
  o=librosa.onset.onset_strength(y=y,sr=sr,hop_length=hop); o=o/np.percentile(o,99)
  o=np.array([o[max(0,i-3):i+5].max() for i in range(len(o))]); r=librosa.feature.rms(y=y,hop_length=hop)[0]; db=librosa.amplitude_to_db(r,ref=np.median(r))
  best=None
  for i in range(int(10*fps),len(o)-int((D+2)*fps),2):
    w=db[i:i+int(D*fps)]
    if w.min()<-22 or db[i:i+int(.8*fps)].mean()<-6: continue
    s=1.5*min(o[i],1)+sum(min(o[i+int(c*fps)],1) for c in cuts)-.03*w.std()-.04*abs(db[i+int(.2*fps)]-db[i+int((D-.3)*fps)])
    if best is None or s>best[0]: best=(s,i/fps)
  st=best[1]-.02; f0=f'atrim={st:.3f}:{st+D:.3f},asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.012,afade=t=out:st={D-.35:.3f}:d=0.35'
  p=subprocess.run(['ffmpeg','-hide_banner','-i',t+'.mp3','-af',f0+',loudnorm=I=-14:TP=-1.8:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
  m=json.loads(p[p.rindex('{'):]); g=-14-float(m['input_i'])
  lim=.76
  for k in range(6):
    af=f0+f',volume={g:.2f}dB,aresample=192000,alimiter=limit={lim:.3f}:level=false:attack=3:release=80,aresample=48000'
    o_=f'/home/claude/up6/{v.split("/")[-1]}'
    subprocess.run(['ffmpeg','-v','error','-y','-i',v,'-i',t+'.mp3','-filter_complex',f'[1:a]{af}[a]','-map','0:v','-map','[a]','-c:v','libx264','-crf','18','-preset','veryslow','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','192k','-t',f'{D:.3f}','-movflags','+faststart',o_],check=True)
    e=subprocess.run(['ffmpeg','-hide_banner','-i',o_,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr[-700:]
    I=float(re.search(r'I:\s+(-?[\d.]+) LUFS',e)[1]);P=float(re.search(r'Peak:\s+(-?[\d.]+)',e)[1])
    if abs(I+14)<.4 and P<=-1.5: break
    if P>-1.5: lim*=.88
    g+=-14-I
  import os
  print(n,t,'start',round(st,2),'D',round(D,2),'cuts',[round(c,2) for c in cuts],'hit',[round(float(o[int((st+.02+c)*fps)]),2) for c in [0]+cuts],'LUFS',I,'TP',P,round(os.path.getsize(o_)/1e6,2),'MB',flush=True)
