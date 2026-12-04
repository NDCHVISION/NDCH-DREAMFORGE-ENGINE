"""Free generation, local lane: open music models run on the GitHub Actions CPU runner.

Engines: "ace" = ACE-Step v1 3.5B (Apache-2.0, not gated, bf16 on CPU);
"sao" = Stable Audio Open 1.0 (gated, see below).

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

req_path = sys.argv[1] if len(sys.argv) > 1 else "free-gen/local-request.json"
out_dir = sys.argv[2] if len(sys.argv) > 2 else "free-gen-out"
os.makedirs(out_dir, exist_ok=True)
req = json.load(open(req_path))
torch.set_num_threads(os.cpu_count() or 4)

_models = {}


def sao():
    """Stable Audio Open 1.0 (gated: the HF account must accept its licence). Up to 47 s."""
    if "sao" not in _models:
        from stable_audio_tools import get_pretrained_model
        t0 = time.time()
        model, cfg = get_pretrained_model("stabilityai/stable-audio-open-1.0")
        _models["sao"] = (model.to("cpu").eval(), cfg)
        print(f"sao loaded in {time.time() - t0:.0f}s", flush=True)
    return _models["sao"]


def ace():
    """ACE-Step v1 3.5B (Apache-2.0, not gated), bf16 on CPU."""
    if "ace" not in _models:
        from acestep.pipeline_ace_step import ACEStepPipeline
        t0 = time.time()
        _models["ace"] = ACEStepPipeline(checkpoint_dir=None, dtype="bfloat16", torch_compile=False)
        print(f"ace pipeline ready in {time.time() - t0:.0f}s", flush=True)
    return _models["ace"]


def run_sao(job, seed, seconds, path):
    from einops import rearrange
    from stable_audio_tools.inference.generation import generate_diffusion_cond
    model, cfg = sao()
    sr = cfg["sample_rate"]
    with torch.inference_mode():
        out = generate_diffusion_cond(
            model, steps=int(job.get("steps", 100)), cfg_scale=float(job.get("cfg", 7)),
            conditioning=[{"prompt": job["prompt"], "seconds_start": 0, "seconds_total": seconds}],
            negative_conditioning=[{"prompt": job["negative"], "seconds_start": 0, "seconds_total": seconds}] if job.get("negative") else None,
            sample_size=cfg["sample_size"], sigma_min=0.3, sigma_max=500,
            sampler_type="dpmpp-3m-sde", device="cpu", seed=seed,
        )
    audio = rearrange(out, "b d n -> d (b n)").to(torch.float32)[:, : int(seconds * sr)]
    audio = audio / audio.abs().max().clamp(min=1e-6) * 0.89
    torchaudio.save(path, audio.cpu(), sr)


def run_ace(job, seed, seconds, path):
    ace()(
        audio_duration=seconds, prompt=job["prompt"], lyrics=job.get("lyrics", "[instrumental]"),
        infer_step=int(job.get("steps", 60)), guidance_scale=15, scheduler_type="euler", cfg_type="apg",
        omega_scale=10, manual_seeds=str(seed), guidance_interval=0.5, guidance_interval_decay=0.0,
        min_guidance_scale=3, use_erg_tag=True, use_erg_lyric=False, use_erg_diffusion=True, oss_steps="",
        guidance_scale_text=0.0, guidance_scale_lyric=0.0, save_path=path,
    )


results = []
for job in req["jobs"]:
    for take in range(1, int(job.get("takes", 1)) + 1):
        label = f"{job['name']}_take{take}"
        seed = int(job.get("seed", 1000)) + take
        engine = job.get("engine", "sao")
        seconds = float(job.get("seconds", 47))
        if engine == "sao":
            seconds = min(seconds, 47.0)
        entry = {"name": label, "engine": engine, "prompt": job["prompt"], "seed": seed, "seconds": seconds}
        t = time.time()
        try:
            path = os.path.join(out_dir, label + ".wav")
            (run_ace if engine == "ace" else run_sao)(job, seed, seconds, path)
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
