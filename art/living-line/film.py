"""film.py <page.html> still "0,.3,.8" out.jpg [nocap] | film.py <page.html> film out.mp4"""
import sys,subprocess,base64,os
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files']); g=b.new_page(viewport=dict(width=540,height=960)); g.on('pageerror',lambda e:print('ERR',e)); g.on('console',lambda m:print(m.text)); g.goto('file://'+os.path.abspath(sys.argv[1])+'#x'); g.evaluate("document.fonts.load('700 104px CG')")
    shot=lambda u,cap,ty,q:base64.b64decode(g.evaluate("([u,k,t,q])=>{show(u,k);return document.querySelector('canvas').toDataURL(t,q).split(',')[1]}",[u,cap,ty,q]))
    if sys.argv[2]=='still':
        import cv2,numpy as np
        I=[cv2.imdecode(np.frombuffer(shot(float(u),0 if 'nocap' in sys.argv else 1,'image/png',1),'u1'),1) for u in sys.argv[3].split(',')]; cv2.imwrite(sys.argv[4],np.hstack(I) if len(I)<2 else np.hstack([cv2.resize(i,(720,1280),interpolation=3) for i in I]),[1,93])
    else:
        D=g.evaluate('DUR'); n=int(D*30); f=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','14','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',sys.argv[3]],stdin=subprocess.PIPE)
        for i in range(n): f.stdin.write(shot(i/n,1,'image/jpeg',.97))
        f.stdin.close(); print(f.wait(),n)
    b.close()
