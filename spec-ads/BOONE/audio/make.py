"""request.json: {"cap":N, "design":[{name,desc,text}], "keep":[{name,desc,generated}], "lines":[{name,voice,text,model,settings}], "sfx":[{name,text,dur,infl}]}"""
import json,os,urllib.request,urllib.error,base64,sys
K=os.environ['ELEVENLABS_API_KEY']; B='https://api.elevenlabs.io'; O='audio-out'; os.makedirs(O,exist_ok=True); log=open(O+'/log.txt','w')
def say(*a): s=' '.join(map(str,a)); print(s,flush=True); log.write(s+'\n'); log.flush()
def call(p,b=None):
    r=urllib.request.Request(B+p,data=json.dumps(b).encode() if b is not None else None,headers={'xi-api-key':K,'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(r,timeout=180) as q: return q.read()
    except urllib.error.HTTPError as e: say('HTTP',e.code,p,e.read()[:400].decode('utf8','replace')); return None
def used():
    s=call('/v1/user/subscription')
    if not s: return None
    s=json.loads(s); return s['character_count'],s['character_limit']
q=json.load(open('spec-ads/BOONE/audio/request.json')); u0=used(); say('used/limit before',u0)
def ok():
    if u0 is None: return True
    u=used(); d=u[0]-u0[0]
    if d>=q['cap']: say('cap reached',d); return False
    return True
V={}
if q.get('list'):
    r=call('/v1/voices')
    if r:
        for v in json.loads(r)['voices']: say('VOICE',v['voice_id'],v['name'],v.get('category'),json.dumps(v.get('labels')),(v.get('description') or '')[:90])
for v in q.get('keep',[]):
    r=call('/v1/text-to-voice',dict(voice_name=v['name'],voice_description=v['desc'],generated_voice_id=v['generated']))
    if r: V[v['name']]=json.loads(r)['voice_id']; say('voice',v['name'],V[v['name']])
for d in q.get('design',[]):
    if not ok(): break
    r=call('/v1/text-to-voice/design',dict(voice_description=d['desc'],text=d['text'],model_id=d.get('model','eleven_ttv_v3'),**d.get('x',{})))
    if r:
        for i,p in enumerate(json.loads(r)['previews']): open(f"{O}/design_{d['name']}_{i}.mp3",'wb').write(base64.b64decode(p['audio_base_64'])); say('design',d['name'],i,p['generated_voice_id'])
for l in q.get('lines',[]):
    if not ok(): break
    v=V.get(l['voice'],l['voice']); r=call(f'/v1/text-to-speech/{v}?output_format=mp3_44100_192',dict(text=l['text'],model_id=l.get('model','eleven_v3'),voice_settings=l.get('settings',dict(stability=.5,similarity_boost=.8)),**({'seed':l['seed']} if 'seed' in l else {})))
    if r: open(f"{O}/{l['name']}.mp3",'wb').write(r); say('line',l['name'],len(r))
for x in q.get('sfx',[]):
    if not ok(): break
    r=call('/v1/sound-generation?output_format=mp3_44100_192',dict(text=x['text'],duration_seconds=x.get('dur'),prompt_influence=x.get('infl',.5)))
    if r: open(f"{O}/sfx_{x['name']}.mp3",'wb').write(r); say('sfx',x['name'],len(r))
say('used/limit after',used())
