"""Chatterbox batch worker — runs inside .venv-tts (torch). Loads the model once, synthesizes every item in a job file.
Job JSON: {"ref": <reference wav>, "items": [{"text", "exaggeration", "cfg", "temperature"?, "seed", "out"}]} (temperature defaults to Chatterbox's own .8)
Output keeps Chatterbox's built-in Perth watermark (synthetic-media marker) — do not remove it.
Usage: .venv-tts/Scripts/python.exe studio/tts_chatterbox_worker.py job.json
"""
import json, sys, time
import torch, torchaudio as ta
from chatterbox.tts import ChatterboxTTS

job = json.load(open(sys.argv[1], encoding="utf-8"))
t0 = time.time(); m = ChatterboxTTS.from_pretrained(device="cuda" if torch.cuda.is_available() else "cpu")
print(json.dumps({"event": "loaded", "s": round(time.time() - t0, 1)}), flush=True)
for it in job["items"]:
    torch.manual_seed(int(it.get("seed", 0)))
    t = time.time()
    w = m.generate(it["text"], audio_prompt_path=job["ref"], exaggeration=float(it.get("exaggeration", .5)), cfg_weight=float(it.get("cfg", .5)), temperature=float(it.get("temperature", .8)))
    ta.save(it["out"], w, m.sr)
    print(json.dumps({"event": "done", "out": it["out"], "audio_s": round(w.shape[-1] / m.sr, 2), "synth_s": round(time.time() - t, 1)}), flush=True)
