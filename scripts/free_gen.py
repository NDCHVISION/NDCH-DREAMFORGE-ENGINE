"""Free generation lane: music and stills from public Hugging Face Spaces (no Runway or Suno credits).

Reads a request JSON (default free-gen/request.json) and writes every result to an output folder
(default free-gen-out/), plus results.json recording what was asked for and what came back.

Engines (all open weights, all allow commercial use; see free-gen/README.md):
  music-ace    victor/ace-step-jam (ACE-Step v1)     (Apache-2.0)
  music-sao    artificialguybr/Stable-Audio-Open-Zero (Stability AI Community License: free under $1M revenue)
  image-flux   black-forest-labs/FLUX.1-schnell       (Apache-2.0)

Spaces run on ZeroGPU. Anonymous callers share a tiny quota, so set HF_TOKEN (a free Hugging Face
account's read token) for a usable daily quota. A job that runs out of quota is recorded as failed
and the rest still run.

Usage: python3 scripts/free_gen.py [request.json] [out_dir]
"""
import base64
import json
import os
import shutil
import sys
import time
import urllib.request

from gradio_client import Client

SPACES = {
    # ACE-Music/ACE-Step fails inside the Space (RepositoryNotFoundError) since the model repo moved orgs;
    # victor/ace-step-jam runs the same ACE-Step v1 model with a simpler API.
    "music-ace": "victor/ace-step-jam",
    "music-sao": "artificialguybr/Stable-Audio-Open-Zero",
    "music-sao2": "ameerazam08/stableaudio-open-1.0",
    "image-flux": "black-forest-labs/FLUX.1-schnell",
    # Slower, far more realistic skin and texture than schnell; free on ZeroGPU (HF PRO).
    "image-flux-dev": "black-forest-labs/FLUX.1-dev",
    # Same model through Hugging Face Inference Providers: billed against the account's free monthly
    # inference credits, not the ZeroGPU daily quota, so it still works after the Spaces quota runs out.
    "image-flux-api": "black-forest-labs/FLUX.1-schnell (Inference Providers)",
    # Not free: OpenAI gpt-image-2 (same key as the FREQ covers), for realism FLUX can't reach. Cents per image.
    "image-openai": "openai/gpt-image-2",
    # Image to video, free on ZeroGPU (HF PRO quota). Wan 2.1 I2V 14B, 4-step fast version.
    "video-wan": "multimodalart/wan2-1-fast",
    "video-ltx": "Lightricks/ltx-video-distilled",
}
# If an engine's Space errors, try the next engine in this map before giving up.
FALLBACK = {"music-sao": "music-sao2", "image-flux": "image-flux-api"}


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
        res = client.predict(prompt=job["prompt"], lyrics=job.get("lyrics", "[instrumental]"),
                             audio_duration=seconds, infer_step=job.get("steps", 27), guidance_scale=7.0,
                             seed=-1 if seed is None else int(seed), lora_name_or_path="", lora_weight=0.8,
                             api_name="/generate")
    elif engine == "music-sao":
        res = client.predict(prompt=job["prompt"], seconds_total=seconds, steps=job.get("steps", 100),
                             cfg_scale=job.get("cfg", 7), api_name="/predict")
    elif engine == "music-sao2":
        res = client.predict(prompt=job["prompt"], sampler_type_dropdown="dpmpp-3m-sde", seconds_total=seconds,
                             steps=job.get("steps", 100), cfg_scale=job.get("cfg", 7), sigma_min_slider=0.3,
                             sigma_max_slider=500, api_name="/generate_audio")
    elif engine == "video-wan":
        from gradio_client import handle_file
        res = client.predict(input_image=handle_file(job["image"]), prompt=job["prompt"],
                             height=job.get("height", 896), width=job.get("width", 512),
                             negative_prompt=job.get("negative", "talking, mouth moving, extra fingers, deformed hands, distorted face, face changing, morphing, flicker, walking backwards, static, still picture, text, watermark, blurry"),
                             duration_seconds=job.get("seconds", 4), guidance_scale=job.get("guidance", 1.0),
                             steps=job.get("steps", 6), seed=seed or 0, randomize_seed=seed is None, api_name="/generate_video")
        if isinstance(res, (list, tuple)) and isinstance(res[0], dict) and "video" in res[0]:
            return res[0]["video"]
    elif engine == "video-ltx":
        from gradio_client import handle_file
        res = client.predict(prompt=job["prompt"], negative_prompt=job.get("negative", "worst quality, inconsistent motion, blurry, jittery, distorted"),
                             input_image_filepath=handle_file(job["image"]), input_video_filepath=None,
                             height_ui=job.get("height", 1216), width_ui=job.get("width", 704), mode="image-to-video",
                             duration_ui=job.get("seconds", 4), ui_frames_to_use=9, seed_ui=seed or 42, randomize_seed=seed is None,
                             ui_guidance_scale=job.get("guidance", 1.0), improve_texture_flag=True, api_name="/image_to_video")
        if isinstance(res, (list, tuple)) and isinstance(res[0], dict) and "video" in res[0]:
            return res[0]["video"]
    elif engine == "image-flux":
        res = client.predict(prompt=job["prompt"], seed=seed or 0, randomize_seed=seed is None,
                             width=job.get("width", 768), height=job.get("height", 1344),
                             num_inference_steps=job.get("steps", 4), api_name="/infer")
    elif engine == "image-flux-dev":
        res = client.predict(prompt=job["prompt"], seed=seed or 0, randomize_seed=seed is None,
                             width=job.get("width", 768), height=job.get("height", 1344),
                             guidance_scale=job.get("guidance", 3.0), num_inference_steps=job.get("steps", 28), api_name="/infer")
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
            errors, eng = [], engine
            while eng:
                try:
                    if eng == "image-openai":
                        import subprocess, tempfile
                        key = os.environ["OPENAI_API_KEY"]
                        hdr = tempfile.NamedTemporaryFile("w", delete=False, suffix=".hdr")
                        hdr.write(f"Authorization: Bearer {key}\n"); hdr.close()
                        body = json.dumps({"model": job.get("model", "gpt-image-2"), "prompt": job["prompt"],
                                           "size": job.get("size", "1024x1536"), "quality": job.get("quality", "high"), "n": 1})
                        out = subprocess.run(["curl", "-sS", "https://api.openai.com/v1/images/generations", "-H", f"@{hdr.name}",
                                              "-H", "Content-Type: application/json", "--data-binary", "@-"],
                                             input=body, capture_output=True, text=True, timeout=300)
                        os.unlink(hdr.name)
                        data = json.loads(out.stdout)
                        if "data" not in data:
                            raise RuntimeError(str(data.get("error", data))[:300])
                        dest = os.path.join(out_dir, label + ".png")
                        open(dest, "wb").write(base64.b64decode(data["data"][0]["b64_json"]))
                        entry.update(ok=True, file=os.path.basename(dest), space=SPACES[eng])
                        break
                    if eng == "image-flux-api":
                        from huggingface_hub import InferenceClient
                        img = InferenceClient(provider="auto", api_key=token).text_to_image(
                            job["prompt"], model="black-forest-labs/FLUX.1-schnell",
                            width=job.get("width", 768), height=job.get("height", 1344),
                            num_inference_steps=job.get("steps", 4), seed=job.get("seed"))
                        dest = os.path.join(out_dir, label + ".png")
                        img.save(dest)
                        entry.update(ok=True, file=os.path.basename(dest), space=SPACES[eng])
                        break
                    if eng not in clients:
                        clients[eng] = Client(SPACES[eng], token=token, verbose=False)
                    src = run_job(clients[eng], dict(job, engine=eng))
                    if src.startswith("data:"):  # some Spaces return the audio inline as a data URI
                        head, b64 = src.split(",", 1)
                        ext = "." + head.split("/")[1].split(";")[0]
                        dest = os.path.join(out_dir, label + ext)
                        open(dest, "wb").write(base64.b64decode(b64))
                        entry.update(ok=True, file=os.path.basename(dest), space=SPACES[eng])
                        break
                    ext = os.path.splitext(src.split("?")[0])[1] or ".wav"
                    dest = os.path.join(out_dir, label + ext)
                    if src.startswith("http"):
                        urllib.request.urlretrieve(src, dest)
                    else:
                        shutil.copy(src, dest)
                    entry.update(ok=True, file=os.path.basename(dest), space=SPACES[eng])
                    break
                except Exception as e:  # quota or Space errors: record, try the fallback, keep going
                    errors.append(f"{SPACES[eng]}: {type(e).__name__}: {e}"[:400])
                    eng = FALLBACK.get(eng)
            if not entry.get("ok"):
                entry.update(ok=False)
            if errors:
                entry["errors"] = errors
            entry["seconds_taken"] = round(time.time() - t0, 1)
            print(json.dumps(entry), flush=True)
            results.append(entry)
    json.dump({"request": req, "results": results}, open(os.path.join(out_dir, "results.json"), "w"), indent=2)
    ok = sum(r["ok"] for r in results)
    print(f"{ok}/{len(results)} generated")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
