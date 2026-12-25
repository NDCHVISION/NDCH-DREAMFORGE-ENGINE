# Free generation lane

Music beds and stills made on public Hugging Face Spaces, so trials and spec ads don't spend Runway or Suno credits.

| Engine | Space | Good for | License (commercial use) |
|---|---|---|---|
| `music-ace` | victor/ace-step-jam (ACE-Step v1) | Full instrumental beds, genre and tempo control | Apache-2.0: yes |
| `music-sao` | artificialguybr/Stable-Audio-Open-Zero, falling back to ameerazam08/stableaudio-open-1.0 | Short beds, textures, sound effects | Stability AI Community License: yes while revenue is under $1M/yr |
| `image-flux` | black-forest-labs/FLUX.1-schnell | Concept and storyboard stills, 768x1344 by default | Apache-2.0: yes |
| `image-outpaint` | fffiloni/diffusers-image-outpaint | Masked outpainting: extends approved art to a new aspect ratio (4:5 to 9:16) without redrawing it. Give `image` (a repo path); target size up to 1536 px a side, so 864x1536 for 9:16. Put the approved original back over the middle afterwards (`art/ascent/composite.py`) | RealVisXL V5 (CreativeML OpenRAIL++-M) + ControlNet Union SDXL (Apache-2.0): yes |
| `video-wan` | zerogpu-aoti/wan2-2-fp8da-aoti-faster (Wan 2.2 I2V A14B + Lightning LoRA) | Image-to-video from an approved still: 5 s, up to 832 px, 16 fps. Give `image` (a repo path) and `prompt` | Apache-2.0: yes |

Both Stable Audio Spaces errored inside the Space on 2026-12-03 (RuntimeError / TypeError); ACE-Step is the working music engine for now.

| `video-wan21` | multimodalart/wan2-1-fast (Wan 2.1 I2V) | Fallback for `video-wan` (runs automatically when that Space errors) | Apache-2.0: yes |
| `video-ltx` | Lightricks/ltx-video-distilled | Second video fallback; up to 8 s | LTXV open weights: yes under $10M annual revenue |
| `image-zimage` | Tongyi-MAI/Z-Image-Turbo | Stills, 9:16 up to 1152x2048, about 12 s an image; fallback after `image-flux-api` | Apache-2.0: yes |
| `image-qwen` | Qwen/Qwen-Image | Stills with legible text in the image; last image fallback | Apache-2.0: yes |
| `tts-chatterbox` | ResembleAI/Chatterbox | Narration in the voice of a short reference clip (`ref`, a repo path); one call per sentence, long passages break down | MIT: yes |

Narration: run one job per sentence, then `python3 scripts/assemble-free-voice.py <seed> <takes_dir> reels/express/voice/<ID>` and point the seed's `voice.file` / `voice.timings` at the output; the render then skips ElevenLabs (first used on 037 MAYBE, Dec 2026).

Not used: Meta MusicGen (weights are non-commercial) and YuE (no working public Space at the time of writing).

Out of Runway credits? `docs/OUT_OF_CREDITS.md` lists every free route; `scripts/stills-to-free-gen.ts` turns a reel's stills plan into a request for this lane.

## Run it

1. Edit `free-gen/request.json`: an `id` and a list of `jobs` (`name`, `engine`, `prompt`, optional `seconds`, `takes`, `seed`, `width`, `height`).
2. Push it on a branch named `free-gen/<anything>`, or run **Actions → Free gen → Run workflow**.
3. Takes land on the prerelease `free-<id>` with `results.json` (prompt, Space, time taken, any error).

Locally: `pip install gradio_client && HF_TOKEN=... python3 scripts/free_gen.py`.

## Quota

The Spaces run on ZeroGPU. Anonymous calls share a tiny quota that runs out after a call or two. A free Hugging Face account gets only a few minutes of ZeroGPU a day, and ace-step-jam reserves 180 s per call, so plan on about 1 to 2 takes a day (PRO: 40 min a day); the repo secret `HF_TOKEN` (a read token from huggingface.co/settings/tokens) is what the workflow uses. A job that runs out is logged as failed and the others still run.

## Quality bar

Free output still goes through the same checks as everything else: −14 ±1 LUFS, true peak ≤ −1 dBTP, listened to before it's used. Suno stays the main source for FREQ and REALMS; this lane is for spec ads, trials and drafts.
