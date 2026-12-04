"""Free generation lane: music and stills from public Hugging Face Spaces (no Runway or Suno credits).

Reads a request JSON (default free-gen/request.json) and writes every result to an output folder
(default free-gen-out/), plus results.json recording what was asked for and what came back.

Engines (all open weights, all allow commercial use; see free-gen/README.md):
  music-ace    ACE-Music/ACE-Step                    (Apache-2.0)
  music-sao    artificialguybr/Stable-Audio-Open-Zero (Stability AI Community License: free under $1M revenue)
  image-flux   black-forest-labs/FLUX.1-schnell       (Apache-2.0)

Spaces run on ZeroGPU. Anonymous callers share a tiny quota, so set HF_TOKEN (a free Hugging Face
account's read token) for a usable daily quota. A job that runs out of quota is recorded as failed
and the rest still run.

Usage: python3 scripts/free_gen.py [request.json] [out_dir]
"""
import json
import os
import shutil
import sys
import time

from gradio_client import Client

SPACES = {
    "music-ace": "ACE-Music/ACE-Step",
    "music-sao": "artificialguybr/Stable-Audio-Open-Zero",
    "image-flux": "black-forest-labs/FLUX.1-schnell",
}


def first_path(result):
    if isinstance(result, (list, tuple)):
        result = result[0]
    if isinstance(result, dict):
        result = result.get("path") or result.get("name")
    return result


def run_job(client, job):
    engine = job["engine"]
    seconds = float(job.get("seconds", 30))
    seed = job.get("seed")
    if engine == "music-ace":
        res = client.predict(
            audio_duration=seconds, prompt=job["prompt"], lyrics=job.get("lyrics", "[instrumental]"),
            infer_step=job.get("steps", 60), guidance_scale=15, scheduler_type="euler", cfg_type="apg",
            omega_scale=10, manual_seeds="" if seed is None else str(seed), guidance_interval=0.5,
            guidance_interval_decay=0, min_guidance_scale=3, use_erg_tag=True, use_erg_lyric=False,
            use_erg_diffusion=True, oss_steps="", guidance_scale_text=0, guidance_scale_lyric=0,
            audio2audio_enable=False, ref_audio_strength=0.5, ref_audio_input=None, lora_name_or_path="none",
            api_name="/__call__",
        )
    elif engine == "music-sao":
        res = client.predict(prompt=job["prompt"], seconds_total=seconds, steps=job.get("steps", 100),
                             cfg_scale=job.get("cfg", 7), api_name="/predict")
    elif engine == "image-flux":
        res = client.predict(prompt=job["prompt"], seed=seed or 0, randomize_seed=seed is None,
                             width=job.get("width", 768), height=job.get("height", 1344),
                             num_inference_steps=job.get("steps", 4), api_name="/infer")
    else:
        raise ValueError(f"unknown engine {engine}")
    return first_path(res)


def main():
    req_path = sys.argv[1] if len(sys.argv) > 1 else "free-gen/request.json"
    out_dir = sys.argv[2] if len(sys.argv) > 2 else "free-gen-out"
    os.makedirs(out_dir, exist_ok=True)
    req = json.load(open(req_path))
    token = os.environ.get("HF_TOKEN") or None
    clients, results = {}, []
    for job in req["jobs"]:
        name, engine = job["name"], job["engine"]
        for take in range(1, int(job.get("takes", 1)) + 1):
            label = f"{name}_take{take}"
            entry = {"name": label, "engine": engine, "space": SPACES[engine], "prompt": job["prompt"]}
            t0 = time.time()
            try:
                if engine not in clients:
                    clients[engine] = Client(SPACES[engine], token=token, verbose=False)
                src = run_job(clients[engine], job)
                dest = os.path.join(out_dir, label + os.path.splitext(src)[1])
                shutil.copy(src, dest)
                entry.update(ok=True, file=os.path.basename(dest))
            except Exception as e:  # quota or Space errors: record and keep going
                entry.update(ok=False, error=(type(e).__name__ + ": " + str(e))[:400])
            entry["seconds_taken"] = round(time.time() - t0, 1)
            print(json.dumps(entry), flush=True)
            results.append(entry)
    json.dump({"request": req, "results": results}, open(os.path.join(out_dir, "results.json"), "w"), indent=2)
    ok = sum(r["ok"] for r in results)
    print(f"{ok}/{len(results)} generated")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
