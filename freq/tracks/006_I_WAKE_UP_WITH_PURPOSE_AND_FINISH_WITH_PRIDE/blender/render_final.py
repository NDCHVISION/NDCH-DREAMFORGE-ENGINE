# FREQ 006 final render. One job = one shot in one shape. Resumable: finished shots are skipped, half-done shots continue.
import bpy,os,sys,time,math,shutil,glob
HERE=os.path.dirname(os.path.abspath(__file__)); J=int(sys.argv[sys.argv.index('--')+1]); T=os.environ.get('TINY'); FPS=24
os.environ['GLB']=os.path.join(HERE,'glb'); os.environ['FMT']='JPEG'
OUT=os.path.join(HERE,'shots'); os.makedirs(OUT,exist_ok=True); LOG=os.path.join(HERE,'render_log.txt')
def log(m):
    m=time.strftime('%b %d %H:%M:%S ')+m; print(m,flush=True); open(LOG,'a').write(m+'\n')
BEAT=[time.time()]; LIMIT=float(os.environ.get('LIMIT','600'))
def watch():  # a sleep can leave the graphics driver hung: quit, and START_RENDER.bat comes back to this shot
    while True:
        time.sleep(5)
        if time.time()-BEAT[0]>LIMIT:
            log(f'job {J+1}: no new frame for {LIMIT/60:.0f} minutes (sleep or a hang), restarting it'); os._exit(3)
def main():
    import threading; threading.Thread(target=watch,daemon=True).start()
    g={'__file__':os.path.join(HERE,'film.py'),'__name__':'film'}; sys.argv=['film.py']; exec(compile(open(os.path.join(HERE,'film.py')).read().split("if __name__=='__main__'")[0],'film.py','exec'),g)
    SH=g['SH']; jobs=[(sh,s) for sh in('vertical','wide') for s in SH]
    if J>=len(jobs): return
    shape,s=jobs[J]; SPP=2 if T else 10 if shape=='vertical' else 6; W,H=(1080,1920) if shape=='vertical' else (1920,1080)
    if T: W,H=W//10//2*2,H//10//2*2
    ks=list(range(math.ceil(s['a']*FPS-1e-6),math.ceil(s['b']*FPS-1e-6)))
    if T: ks=ks[:3]
    mp=os.path.join(OUT,f"{shape}_{ks[0]:05d}_{s['n']}.mp4"); fd=os.path.join(OUT,f"_frames_{shape}_{s['n']}"); P=lambda k:os.path.join(fd,f'f_{k:05d}.jpg')
    if os.path.exists(mp): return
    try:
        import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)  # stay awake while this window runs
    except Exception: pass
    os.makedirs(fd,exist_ok=True); w=g['w']; g['W'],g['H']=W,H; w.reset(); wd=s['w']; {'room':g['sn'].room,'street':g['sn'].street,'tunnel':g['sn'].tunnel}.get(wd,lambda:w.build(wd))(); g['CAST']=g['Cast'](); g['flat'](None,'Left')
    os.environ['CYDEV']='CPU'
    if wd not in('gold','night'):
        try:
            if 'cycles' not in bpy.context.preferences.addons: bpy.ops.preferences.addon_enable(module='cycles')
            p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='HIP'; p.get_devices(); d=[x for x in p.devices if x.type=='HIP']
            for x in p.devices: x.use=x.type=='HIP'
            if d: os.environ['CYDEV']='GPU'
        except Exception as e: log('using the processor: '+repr(e))
    d=s['b']-s['a']; V=g['V']; far=[o for o in w.sc.objects if o.name.startswith(('garden_trees','city','windows','hill.','hill','parthenon','chapel','mtn','plain')) and not o.name.startswith('hills')]; see=False
    for q in(0,.5,1): s['fn'](s['a']+(d-1e-3)*q,q); see|=(g['CAM'].rotation_euler.to_quaternion()@V((0,0,-1))).y<.05
    for o in far: o.hide_render=not see
    todo=[k for k in ks if not(os.path.exists(P(k)) and os.path.getsize(P(k))>2000)]; t0=time.time(); log(f"job {J+1}/{len(jobs)} {shape} {s['n']}: {len(todo)} of {len(ks)} frames to go")
    for i,k in enumerate(todo):
        while shutil.disk_usage(HERE).free<1.0e9: log('PAUSED: less than 1 GB free on this drive. Free some space and it carries on by itself.'); BEAT[0]=time.time(); time.sleep(60)
        t=k/FPS
        if g['RING']: g['RING'].hide_render=True
        done=g['blur'](s['fn'],t,(t-s['a'])/d,1/FPS/d,1/FPS); tmp=os.path.join(fd,'_tmp.jpg'); w.render(tmp,W,H,SPP,s['ev']); done(); os.replace(tmp,P(k)); BEAT[0]=time.time()
        if i%24==23: log(f"   {i+1}/{len(todo)} frames, {(time.time()-t0)/(i+1):.1f}s each")
    BEAT[0]=time.time()
    # pack the shot, check the count, then drop its frames
    sc=bpy.data.scenes.new('pack'); r=sc.render; r.resolution_x,r.resolution_y=W,H; r.resolution_percentage=100; r.fps=FPS; sc.frame_start=1; sc.frame_end=len(ks); sc.view_settings.view_transform='Standard'
    se=sc.sequence_editor_create(); st=(se.strips if hasattr(se,'strips') else se.sequences).new_image('s',P(ks[0]),1,1)
    for k in ks[1:]: st.elements.append(os.path.basename(P(k)))
    st.frame_final_duration=len(ks)
    if hasattr(r.image_settings,'media_type'): r.image_settings.media_type='VIDEO'
    r.image_settings.file_format='FFMPEG'; f=r.ffmpeg; f.format='MPEG4'; f.codec='H264'; f.constant_rate_factor='PERC_LOSSLESS'; f.ffmpeg_preset='GOOD'; f.gopsize=12; f.audio_codec='NONE'
    part=os.path.join(OUT,'_part.mp4'); os.path.exists(part) and os.remove(part); r.filepath=part; r.use_file_extension=False; bpy.ops.render.render(animation=True,scene='pack')
    c=bpy.data.movieclips.load(part); n=c.frame_duration
    if abs(n-len(ks))>1 or os.path.getsize(part)<1500: raise RuntimeError(f'packed video has {n} frames, wanted {len(ks)}')
    bpy.data.movieclips.remove(c); os.replace(part,mp); shutil.rmtree(fd,ignore_errors=True); log(f"   finished {os.path.basename(mp)} {os.path.getsize(mp)/1e6:.0f} MB")
try: main()
except Exception as e:
    import traceback; log('PROBLEM '+repr(e)); open(LOG,'a').write(traceback.format_exc())
