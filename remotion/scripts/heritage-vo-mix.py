import json, subprocess, sys
S=json.load(open("sents.json"))
BED={"legacy":"/tmp/beds/cut_legacy.wav","seeds":"/tmp/beds/cut_seeds.wav"}
plans={"legacy":("n_legacy_t2.wav",[0.3,3.6,5.7]),"seeds_a":("n_seeds_a_t2.wav",[0.3,3.6,5.7]),"seeds_b":("n_seeds_b_t1.wav",[0.3,5.7])}
for name,(f,at) in plans.items():
    sents=S[f[2:]]; parts=[]; inputs=["-i",f]
    for i,((s,e,_),t) in enumerate(zip(sents,at)):
        a=max(0,s-0.06); nxt=sents[i+1][0]-0.02 if i+1<len(sents) else e+0.35
        b=min(e+0.18,nxt)
        parts.append(f"[0:a]atrim={a:.2f}:{b:.2f},asetpts=PTS-STARTPTS,afade=t=out:st={b-a-0.05:.2f}:d=0.05,adelay={int(t*1000)}|{int(t*1000)}[v{i}]")
    n=len(parts); bed=BED["legacy" if name=="legacy" else "seeds"]
    fc=";".join(parts)+f";{''.join(f'[v{i}]' for i in range(n))}amix=inputs={n}:normalize=0,highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,apad=whole_dur=10,atrim=0:10,aformat=channel_layouts=stereo,asplit=2[vo][sc];"
    fc+=f"[1:a]volume={0.17 if name=="legacy" else 0.11}[bd];[bd][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[bdk];[bdk][vo]amix=inputs=2:normalize=0[mx]"
    fcb=fc.replace("[bdk][vo]amix=inputs=2:normalize=0[mx]","[vo]anullsink;[bdk]anull[mx]")
    fcv=fc.replace("[bdk][vo]amix=inputs=2:normalize=0[mx]","[bdk]anullsink;[vo]anull[mx]")
    for tag,g in (("bedstem",fcb),("vostem",fcv)): subprocess.run(["ffmpeg","-v","error","-y",*inputs,"-i",bed,"-filter_complex",g,"-map","[mx]","-ar","48000",tag+"_"+name+".wav"],check=True)
    subprocess.run(["ffmpeg","-v","error","-y",*inputs,"-i",bed,"-filter_complex",fc,"-map","[mx]","-ar","48000","raw_"+name+".wav"],check=True)
    j=subprocess.run(["ffmpeg","-i","raw_"+name+".wav","-af","loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json","-f","null","-"],capture_output=True,text=True).stderr
    d=json.loads(j[j.rfind("{"):j.rfind("}")+1])
    subprocess.run(["ffmpeg","-v","error","-y","-i","raw_"+name+".wav","-af",f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true","-ar","48000","final_"+name+".wav"],check=True)
    r=subprocess.run(["ffmpeg","-i","final_"+name+".wav","-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr
    print(name,[l.strip() for l in r.splitlines() if l.strip().startswith(("I:","Peak:"))][-2:])
