"""Free generation, local lane: Stable Audio Open 1.0 run on the GitHub Actions CPU runner.

No Hugging Face ZeroGPU quota and no Runway or Suno credits: the model runs on the runner itself.
Needs HF_TOKEN from an account that has accepted the model's licence on huggingface.co
(stabilityai/stable-audio-open-1.0; Stability AI Community License, commercial use allowed under
$1M revenue a year). Up to 47 s per take.

Usage: python3 scripts/free_gen_local.py [request.json] [out_dir]
Request: {"id": ..., "jobs": [{"name", "prompt", "seconds" (<=47), "takes", "seed", "steps", "cfg"}]}
"""
import json, os, sys, time

import torch
import torchaudio
from einops import rearrange
from stable_audio_tools import get_pretrained_model
from stable_audio_tools.inference.generation import generate_diffusion_cond

req_path = sys.argv[1] if len(sys.argv) > 1 else "free-gen/local-request.json"
out_dir = sys.argv[2] if len(sys.argv) > 2 else "free-gen-out"
os.makedirs(out_dir, exist_ok=True)
req = json.load(open(req_path))
torch.set_num_threads(os.cpu_count() or 4)

t0 = time.time()
model, cfg = get_pretrained_model("stabilityai/stable-audio-open-1.0")
model = model.to("cpu").eval()
sr, sample_size = cfg["sample_rate"], cfg["sample_size"]
print(f"model loaded in {time.time() - t0:.0f}s; sample rate {sr}", flush=True)

results = []
for job in req["jobs"]:
    for take in range(1, int(job.get("takes", 1)) + 1):
        label = f"{job['name']}_take{take}"
        seed = int(job.get("seed", 1000)) + take
        seconds = min(float(job.get("seconds", 47)), 47.0)
        entry = {"name": label, "prompt": job["prompt"], "seed": seed, "seconds": seconds}
        t = time.time()
        try:
            with torch.inference_mode():
                out = generate_diffusion_cond(
                    model, steps=int(job.get("steps", 100)), cfg_scale=float(job.get("cfg", 7)),
                    conditioning=[{"prompt": job["prompt"], "seconds_start": 0, "seconds_total": seconds}],
                    negative_conditioning=[{"prompt": job.get("negative", ""), "seconds_start": 0, "seconds_total": seconds}] if job.get("negative") else None,
                    sample_size=sample_size, sigma_min=0.3, sigma_max=500,
                    sampler_type="dpmpp-3m-sde", device="cpu", seed=seed,
                )
            audio = rearrange(out, "b d n -> d (b n)").to(torch.float32)
            audio = audio[:, : int(seconds * sr)]
            audio = audio / audio.abs().max().clamp(min=1e-6) * 0.89
            path = os.path.join(out_dir, label + ".wav")
            torchaudio.save(path, audio.cpu(), sr)
            entry.update(ok=True, file=os.path.basename(path))
        except Exception as e:
            entry.update(ok=False, error=f"{type(e).__name__}: {e}"[:400])
        entry["seconds_taken"] = round(time.time() - t, 1)
        print(json.dumps(entry), flush=True)
        results.append(entry)

json.dump({"request": req, "results": results}, open(os.path.join(out_dir, "results.json"), "w"), indent=2)
ok = sum(r["ok"] for r in results)
print(f"{ok}/{len(results)} generated")
sys.exit(0 if ok else 1)
