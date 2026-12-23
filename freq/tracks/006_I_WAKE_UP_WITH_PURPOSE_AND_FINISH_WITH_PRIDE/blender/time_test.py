# times two real frames from each FREQ 006 scene at full size; writes time_result.txt
import bpy,os,sys,time
HERE=os.path.dirname(os.path.abspath(__file__)); LOG=os.path.join(HERE,'time_result.txt'); os.environ['GLB']=os.path.join(HERE,'glb')
def log(m):
    print(m,flush=True); open(LOG,'a').write(m+'\n')
open(LOG,'w').close(); log('v2 with motion blur and fabric. Blender '+bpy.app.version_string)
def gpu():
    try:
        if 'cycles' not in bpy.context.preferences.addons: bpy.ops.preferences.addon_enable(module='cycles')
        p=bpy.context.preferences.addons['cycles'].preferences
        for t in('HIP','OPTIX','CUDA','ONEAPI'):
            try: p.compute_device_type=t
            except TypeError: continue
            p.get_devices(); d=[x for x in p.devices if x.type==t]
            if d:
                for x in p.devices: x.use=x.type==t
                return t
    except Exception as e: log('graphics check: '+repr(e))
SIZE=os.environ.get('SZ','1080x1920'); src=open(os.path.join(HERE,'film.py')).read().split("if __name__=='__main__'")[0]
for wd,ts in(('room',(2.5,)),('street',(20.5,)),('dawn',(55.0,72.0)),('noon',(91.0,)),('gold',(100.0,)),('night',(150.6,)),('tunnel',(182.0,))):
    try:
        g={'__file__':os.path.join(HERE,'film.py'),'__name__':'film'}; sys.argv=['film.py']; exec(compile(src,'film.py','exec'),g); g['W'],g['H']=map(int,SIZE.split('x')); w=g['w']; w.reset(); g['CAM']=None; g['RING']=None
        {'room':g['sn'].room,'street':g['sn'].street,'tunnel':g['sn'].tunnel}.get(wd,lambda:w.build(wd))(); g['CAST']=g['Cast'](); g['flat'](None,'Left')
        for dev in('GPU','CPU'):
            if dev=='GPU' and not gpu(): continue
            os.environ['CYDEV']=dev
            for t in ts:
                s=next(s for s in g['SH'] if s['w']==wd and s['a']<=t<s['b']); r=[]
                for k in range(3):
                    q=t+k/24; a=time.time(); d=s['b']-s['a']; done=g['blur'](s['fn'],q,(q-s['a'])/d,1/24/d,1/24); w.render(os.path.join(HERE,f'test_{wd}_{dev}.png'),g['W'],g['H'],6,s['ev']); done(); r.append(time.time()-a)
                log(f"{wd} {s['n']} {dev}: first {r[0]:.1f}s, then {(r[1]+r[2])/2:.1f}s a frame")
    except Exception as e: log(f'{wd}: FAILED {e!r}')
log('DONE')
