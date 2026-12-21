import sys, torch, torchaudio as ta
from chatterbox.tts import ChatterboxTTS
torch.set_num_threads(2)
m = ChatterboxTTS.from_pretrained(device="cpu")
lines = {
 "legacy": "That name carries weight. Every letter holds a story. Every generation gets to decide what comes next.",
 "seeds_a": "Some never saw the harvest. They planted anyway. You carry their memory close to your heart.",
 "seeds_b": "They gave tomorrow something they would never live to see. You carry that sacrifice on your chest.",
}
for k, t in lines.items():
    for ex, cfg, tag in [(0.45, 0.3, "t1"), (0.6, 0.25, "t2")]:
        torch.manual_seed(7)
        w = m.generate(t, audio_prompt_path="ref.wav", exaggeration=ex, cfg_weight=cfg)
        ta.save(f"{k}_{tag}.wav", w, m.sr); print(k, tag, w.shape[-1]/m.sr, flush=True)
