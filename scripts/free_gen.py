"""Free generation lane: music and stills from public Hugging Face Spaces (no Runway or Suno credits).

Reads a request JSON (default free-gen/request.json) and writes every result to an output folder
(default free-gen-out/), plus results.json recording what was asked for and what came back.

Engines (all open weights, all allow commercial use; see free-gen/README.md):
  music-ace    victor/ace-step-jam (ACE-Step v1)     (Apache-2.0)
  tts-chatterbox ResembleAI/Chatterbox (MIT): narration from a reference voice clip
  music-sao    artificialguybr/Stable-Audio-Open-Zero (Stability AI Community License: free under $1M revenue)
  image-flux   black-forest-labs/FLUX.1-schnell       (Apache-2.0)
  image-outpaint fffiloni/diffusers-image-outpaint     (RealVisXL V5 Lightning + ControlNet Union SDXL: masked outpainting,
                                                        the source pixels are kept; use it to extend 4:5 art to 9:16)
  video-wan    zerogpu-aoti/wan2-2-fp8da-aoti-faster   (Wan 2.2 I2V A14B + Lightning LoRA, Apache-2.0: image-to-video,
                                                        up to 832 px, 16 fps, 5 s; give `image` and `prompt`)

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

from gradio_client import Client, handle_file

SPACES = {
    # ACE-Music/ACE-Step fails inside the Space (RepositoryNotFoundError) since the model repo moved orgs;
    # victor/ace-step-jam runs the same ACE-Step v1 model with a simpler API.
    "music-ace": "victor/ace-step-jam",
    "music-sao": "artificialguybr/Stable-Audio-Open-Zero",
    "music-sao2": "ameerazam08/stableaudio-open-1.0",
    "image-flux": "black-forest-labs/FLUX.1-schnell",
    "image-outpaint": "fffiloni/diffusers-image-outpaint",
    "video-wan": "zerogpu-aoti/wan2-2-fp8da-aoti-faster",
    # Backups (Dec 24, 2026). They share the account's ZeroGPU quota, so they cover a broken Space, not a spent quota.
    "video-wan21": "multimodalart/wan2-1-fast",          # Wan 2.1 I2V 480p, Apache-2.0
    "video-ltx": "Lightricks/ltx-video-distilled",       # LTX-Video distilled, LTXV open weights (free under $10M revenue)
    "image-zimage": "Tongyi-MAI/Z-Image-Turbo",          # Z-Image-Turbo 6B, Apache-2.0
    "image-qwen": "Qwen/Qwen-Image",                     # Qwen-Image, Apache-2.0
    # Chatterbox TTS (Resemble AI, MIT): narration in the voice of a short reference clip (`ref`, a repo path).
    "tts-chatterbox": "ResembleAI/Chatterbox",
    # Same model through Hugging Face Inference Providers: billed against the account's free monthly
    # inference credits, not the ZeroGPU daily quota, so it still works after the Spaces quota runs out.
    "image-flux-api": "black-forest-labs/FLUX.1-schnell (Inference Providers)",
}
# If an engine's Space errors, try the next engine in this map before giving up.
FALLBACK = {"music-sao": "music-sao2", "image-flux": "image-flux-api", "image-flux-api": "image-zimage",
            "image-zimage": "image-qwen", "video-wan": "video-wan21", "video-wan21": "video-ltx"}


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
    elif engine == "tts-chatterbox":
        res = client.predict(job["prompt"], handle_file(job["ref"]), float(job.get("exaggeration", 0.4)),
                             float(job.get("temperature", 0.7)), int(seed if seed is not None else job["_take"]),
                             float(job.get("cfg", 0.4)), False, api_name="/generate_tts_audio")
    elif engine == "music-sao":
        res = client.predict(prompt=job["prompt"], seconds_total=seconds, steps=job.get("steps", 100),
                             cfg_scale=job.get("cfg", 7), api_name="/predict")
    elif engine == "music-sao2":
        res = client.predict(prompt=job["prompt"], sampler_type_dropdown="dpmpp-3m-sde", seconds_total=seconds,
                             steps=job.get("steps", 100), cfg_scale=job.get("cfg", 7), sigma_min_slider=0.3,
                             sigma_max_slider=500, api_name="/generate_audio")
    elif engine == "image-flux":
        res = client.predict(prompt=job["prompt"], seed=seed or 0, randomize_seed=seed is None,
                             width=job.get("width", 768), height=job.get("height", 1344),
                             num_inference_steps=job.get("steps", 4), api_name="/infer")
    elif engine == "image-outpaint":
        # job["image"]: repo path of the source; it is fitted at full width and kept, only the new area is generated
        res = client.predict(image=handle_file(job["image"]), width=job.get("width", 864), height=job.get("height", 1536),
                             overlap_percentage=job.get("overlap", 5), num_inference_steps=job.get("steps", 12),
                             resize_option="Custom" if job.get("resize") else "Full",
                             custom_resize_percentage=job.get("resize", 100), prompt_input=job["prompt"],
                             alignment=job.get("alignment", "Middle"), overlap_left=bool(job.get("sides", False)),
                             overlap_right=bool(job.get("sides", False)), overlap_top=True, overlap_bottom=True,
                             api_name="/infer")
        return first_path(res[1] if isinstance(res, (list, tuple)) and len(res) > 1 else res)
    elif engine == "video-wan":
        # job["image"]: repo path of the still to animate (480x832 is native for 9:16)
        res = client.predict(input_image=handle_file(job["image"]), prompt=job["prompt"], steps=job.get("steps", 6),
                             negative_prompt=job.get("negative", "camera movement, zoom, pan, dancing, posing, warping, "
                                                     "morphing, extra limbs, text, watermark, blurry, low quality"),
                             duration_seconds=job.get("seconds", 5.0), guidance_scale=1, guidance_scale_2=1,
                             seed=int(seed or 42) + 1000 * (int(job.get('_take', 1)) - 1), randomize_seed=False, api_name="/generate_video")
    elif engine == "video-wan21":
        res = client.predict(input_image=handle_file(job["image"]), prompt=job["prompt"], height=job.get("height", 832),
                             width=job.get("width", 480), negative_prompt=job.get("negative", "camera movement, zoom, dancing, "
                             "warping, morphing, extra limbs, text, watermark, blurry"), duration_seconds=job.get("seconds", 5.0),
                             guidance_scale=1, steps=job.get("steps", 4), seed=int(seed or 42) + 1000 * (int(job.get('_take', 1)) - 1),
                             randomize_seed=False, api_name="/generate_video")
    elif engine == "video-ltx":
        res = client.predict(prompt=job["prompt"], negative_prompt=job.get("negative", "worst quality, inconsistent motion, blurry, "
                             "jittery, distorted, extra limbs, morphing"), input_image_filepath=handle_file(job["image"]),
                             input_video_filepath=None, height_ui=job.get("height", 1024), width_ui=job.get("width", 576),
                             mode="image-to-video", duration_ui=min(float(job.get("seconds", 5.0)), 8.0), ui_frames_to_use=9,
                             seed_ui=int(seed or 42) + 1000 * (int(job.get('_take', 1)) - 1), randomize_seed=False,
                             ui_guidance_scale=1, improve_texture_flag=True, api_name="/image_to_video")
    elif engine == "image-zimage":
        res = client.predict(prompt=job["prompt"], resolution=job.get("resolution", "864x1536 ( 9:16 )"), seed=int(seed or 42),
                             steps=job.get("steps", 8), shift=3.0, random_seed=False, gallery_images=[], api_name="/generate")
        g = res[0] if isinstance(res, (list, tuple)) else res
        return first_path(g[0]["image"] if isinstance(g, list) and g and isinstance(g[0], dict) and "image" in g[0] else g)
    elif engine == "image-qwen":
        res = client.predict(prompt=job["prompt"], seed=int(seed or 42), randomize_seed=False, aspect_ratio=job.get("aspect", "9:16"),
                             guidance_scale=job.get("guidance", 4.0), num_inference_steps=job.get("steps", 30),
                             prompt_enhance=False, api_name="/infer")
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
                    src = run_job(clients[eng], dict(job, engine=eng, _take=take))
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
