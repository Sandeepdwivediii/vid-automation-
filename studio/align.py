"""Word alignment (faster-whisper, local) mapped onto the authoritative script words + narration-integrity WER.

Script text is always what is displayed; ASR only supplies timestamps. Alignment source is recorded honestly:
'whisper-word' when matched, 'interpolated' for words ASR did not match.
"""
from __future__ import annotations
import difflib, re
from pathlib import Path
from .env import MODELS

_ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
_TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def num_words(n: int) -> list[str]:
    if n < 20: return [_ONES[n]]
    if n < 100: return [_TENS[n // 10]] + ([_ONES[n % 10]] if n % 10 else [])
    if n < 1000: return [_ONES[n // 100], "hundred"] + (num_words(n % 100) if n % 100 else [])
    if 1100 <= n <= 2099 and n % 100 and not (2000 <= n <= 2009):  # years read as pairs: 1872 -> eighteen seventy two
        return num_words(n // 100) + num_words(n % 100)
    if n < 1_000_000: return num_words(n // 1000) + ["thousand"] + (num_words(n % 1000) if n % 1000 else [])
    return [str(n)]


def norm_tokens(text: str) -> list[str]:
    """Normalise for comparison: lowercase, strip punctuation, spell out integers (both script and ASR)."""
    out = []
    text = re.sub(r"([a-z])\.([a-z])\.?", r"", text.lower().replace("’", "'"))  # u.s. -> us
    text = re.sub(r"(\d) \.(\d)", r"\1.\2", text)  # ASR spacing artefact: "6 .18%" -> "6.18%"
    for tok in re.findall(r"[\w'%$.,-]+", text):
        tok = tok.strip(".,-'")
        if not tok: continue
        m = re.fullmatch(r"\$?([\d,]+)(\.\d+)?(%?)", tok)
        if m and m.group(1).replace(",", "").isdigit():
            out += num_words(int(m.group(1).replace(",", ""))) + (["point"] + [_ONES[int(d)] for d in m.group(2)[1:]] if m.group(2) else []) + (["percent"] if m.group(3) else [])
        else:
            out += [w for w in re.split(r"[-]", re.sub(r"[^\w'-]", "", tok)) if w]
    return out


def wer(ref: list[str], hyp: list[str]) -> float:
    if not ref: return 0.0
    if "".join(ref) == "".join(hyp): return 0.0  # compounds: "goodnight" vs "good night"
    sm = difflib.SequenceMatcher(a=ref, b=hyp, autojunk=False); match = sum(b.size for b in sm.get_matching_blocks())
    return round(1 - match / max(len(ref), 1), 3)


class _W:
    def __init__(self, word, start, end): self.word, self.start, self.end = word, start, end


def merge_asr(words):
    """Whisper splits '3.7%' into '3' '.7' '%' and 'U.S.' into 'U' '.S.' — rejoin fragments onto the previous word."""
    out = []
    for w in words:
        t = w.word.strip()
        prev = out[-1].word.strip() if out else ""
        digit_frag = re.fullmatch(r"[.,]\d+%?|%", t) and re.search(r"\d$", prev)
        abbr_frag = re.fullmatch(r"\.[A-Za-z]\.?", t) and re.fullmatch(r"[A-Za-z]", prev)
        if out and (digit_frag or abbr_frag):
            p = out[-1]; out[-1] = _W(p.word.rstrip() + t, p.start, w.end)
        else: out.append(_W(w.word, w.start, w.end))
    return out


_MODEL = None
def _model():
    global _MODEL
    if _MODEL is None:
        from faster_whisper import WhisperModel
        _MODEL = WhisperModel("base.en", device="cpu", compute_type="int8", download_root=str(MODELS / "whisper"))
    return _MODEL


def align_segments(proj: Path, seg_timing: dict) -> dict:
    """Returns {words:[{w,start,end,seg,src}], segments:[{id, wer, matched}]} in global time."""
    words_out, seg_out = [], []
    for s in seg_timing["segments"]:
        script_words = s["text"].split()
        segs, _ = _model().transcribe(str(proj / s["audio"]), word_timestamps=True, language="en", vad_filter=False, beam_size=5)
        asr = merge_asr([w for sg in segs for w in (sg.words or [])])
        hyp_tokens, hyp_owner = [], []  # normalised ASR tokens and their word index
        for i, w in enumerate(asr):
            for t in norm_tokens(w.word): hyp_tokens.append(t); hyp_owner.append(i)
        ref_tokens, ref_owner = [], []
        for i, w in enumerate(script_words):
            for t in norm_tokens(w): ref_tokens.append(t); ref_owner.append(i)
        sm = difflib.SequenceMatcher(a=ref_tokens, b=hyp_tokens, autojunk=False)
        times: dict[int, list[float]] = {}
        for blk in sm.get_matching_blocks():
            for k in range(blk.size):
                wi, aw = ref_owner[blk.a + k], asr[hyp_owner[blk.b + k]]
                lo, hi = times.get(wi, [aw.start, aw.end]); times[wi] = [min(lo, aw.start), max(hi, aw.end)]
        dur = s["end"] - s["start"]; n = len(script_words); res = []
        for i, w in enumerate(script_words):
            if i in times: a, b = times[i]; src = "whisper-word"
            else:  # interpolate between neighbouring matched words, by character share
                prev = max((j for j in times if j < i), default=None); nxt = min((j for j in times if j > i), default=None)
                a0 = times[prev][1] if prev is not None else 0.0; b0 = times[nxt][0] if nxt is not None else dur
                span = list(range((prev + 1) if prev is not None else 0, nxt if nxt is not None else n)); chars = [len(script_words[j]) for j in span]; tot = sum(chars) or 1
                off = sum(chars[:span.index(i)]); a = a0 + (b0 - a0) * off / tot; b = a0 + (b0 - a0) * (off + chars[span.index(i)]) / tot; src = "interpolated"
            a, b = max(0, min(a, dur)), max(0, min(b, dur))
            res.append({"w": w, "start": round(s["start"] + a, 3), "end": round(s["start"] + max(b, a + .05), 3), "seg": s["id"], "src": src})
        for i in range(1, len(res)):  # monotonic
            if res[i]["start"] < res[i - 1]["start"]: res[i]["start"] = res[i - 1]["start"]
        words_out += res
        asr_text = " ".join(w.word.strip() for w in asr)  # WER on the joined text so split tokens ("6" ".18%") normalise together
        seg_out.append({"id": s["id"], "wer": wer(ref_tokens, norm_tokens(asr_text)), "matched": f"{len(times)}/{n}", "asr": " ".join(w.word.strip() for w in asr)})
    return {"words": words_out, "segments": seg_out, "aligner": "faster-whisper base.en int8"}
