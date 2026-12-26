"""Chatterbox batch worker — runs inside .venv-tts (torch). Loads the model once, synthesizes every item in a job file.
Job JSON: {"ref": <reference wav>, "language"?: "hi", "items": [{"text", "exaggeration", "cfg", "temperature"?, "seed", "out"}]} (temperature defaults to Chatterbox's own .8)
"language" set = Chatterbox Multilingual (23 languages incl. Hindi, MIT); absent = the original English model (unchanged).
Output keeps Chatterbox's built-in Perth watermark (synthetic-media marker) — do not remove it.
Usage: .venv-tts/Scripts/python.exe studio/tts_chatterbox_worker.py job.json
"""
import json, sys, time
import torch, torchaudio as ta
from chatterbox.tts import ChatterboxTTS

job = json.load(open(sys.argv[1], encoding="utf-8"))
lang = job.get("language"); dev = "cuda" if torch.cuda.is_available() else "cpu"
t0 = time.time()
if lang:
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    if lang != "zh":   # the Chinese word segmenter (pkuseg) downloads a model at init; it is only used for Chinese
        from chatterbox.models.tokenizers import tokenizer as _tok
        if hasattr(_tok, "ChineseCangjieConverter"): _tok.ChineseCangjieConverter._init_segmenter = lambda self: setattr(self, "segmenter", None)
    from pathlib import Path   # local copy (models/chatterbox_mtl, see REVISION): keeps the shared HF cache of the English model untouched
    mtl_dir = Path(__file__).resolve().parent.parent / "models" / "chatterbox_mtl"
    m = ChatterboxMultilingualTTS.from_local(mtl_dir, dev) if (mtl_dir / "t3_mtl23ls_v2.safetensors").exists() else ChatterboxMultilingualTTS.from_pretrained(device=dev)
else: m = ChatterboxTTS.from_pretrained(device=dev)
print(json.dumps({"event": "loaded", "s": round(time.time() - t0, 1)}), flush=True)
for it in job["items"]:
    torch.manual_seed(int(it.get("seed", 0)))
    t = time.time()
    kw = dict(audio_prompt_path=job["ref"], exaggeration=float(it.get("exaggeration", .5)), cfg_weight=float(it.get("cfg", .5)), temperature=float(it.get("temperature", .8)))
    w = m.generate(it["text"], language_id=lang, **kw) if lang else m.generate(it["text"], **kw)
    ta.save(it["out"], w, m.sr)
    print(json.dumps({"event": "done", "out": it["out"], "audio_s": round(w.shape[-1] / m.sr, 2), "synth_s": round(time.time() - t, 1)}), flush=True)
