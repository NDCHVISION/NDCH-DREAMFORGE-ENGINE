import base64,asyncio
from playwright.async_api import async_playwright
b=lambda p:base64.b64encode(open(p,'rb').read()).decode()
R,B,L=b('CormorantGaramond-Regular.ttf'),b('CormorantGaramond-Bold.ttf'),b('ndch_emblem_gold_rgba.png')
def page(w,h,bg,v):
  box='left:0;right:0;top:5.2%;text-align:center' if v else 'left:92px;width:1000px;top:50%;transform:translateY(-50%);text-align:center'
  return f'''<style>@font-face{{font-family:CG;src:url(data:font/ttf;base64,{R});font-weight:400}}@font-face{{font-family:CG;src:url(data:font/ttf;base64,{B});font-weight:700}}
html,body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;background:#000}}.bg{{position:absolute;inset:0;background:url(data:image/jpeg;base64,{b(bg)}) center/cover}}
.box{{position:absolute;{box};font-family:CG;color:#f6f1e7;text-shadow:0 3px 20px rgba(0,0,0,.85),0 0 3px rgba(0,0,0,.7)}}
.logo{{width:{150 if v else 150}px;filter:drop-shadow(0 4px 14px rgba(0,0,0,.6))}}.series{{margin-top:12px;font-size:{40 if v else 38}px;letter-spacing:.42em;padding-left:.42em;color:#dfbd74;font-weight:700}}
.title{{margin-top:4px;font-size:{172 if v else 172}px;font-weight:700;line-height:.93;letter-spacing:.015em}}.rule{{width:380px;height:3px;margin:24px auto 16px;background:linear-gradient(90deg,rgba(215,181,109,0),#d7b56d,rgba(215,181,109,0))}}
.realm{{font-size:{36 if v else 34}px;letter-spacing:.20em;padding-left:.20em;color:#efe8da;font-weight:700}}.bin{{margin-top:12px;font-size:{27 if v else 26}px;color:#dfbd74;font-weight:700;line-height:1.4;letter-spacing:.02em}}</style>
<div class=bg></div><div class=box><img class=logo src="data:image/png;base64,{L}"><div class=series>NDCH REALMS · 002</div><div class=title>I AM<br>SOVEREIGN</div><div class=rule></div><div class=realm>HOLD THE LAMP AND LET IT BURN</div>
<div class=bin>Binaural: Core Reboot · L 246.942 Hz / R 254.772 Hz<br>7.83 Hz beat (theta) · 🎧 best with headphones</div></div>'''
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch()
    for n,w,h,bg,v in(('vertical',1080,1920,'bg_v.jpg',1),('horizontal',1920,1080,'bg_h.jpg',0)):
      pg=await br.new_page(viewport=dict(width=w,height=h)); await pg.set_content(page(w,h,bg,v)); await pg.wait_for_timeout(500); await pg.screenshot(path=f'REALMS_002_SOVEREIGN_lamp_{n}.jpg',type='jpeg',quality=94)
    await br.close()
asyncio.run(main())
