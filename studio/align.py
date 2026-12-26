"""Word alignment (faster-whisper, local) mapped onto the authoritative script words + narration-integrity WER.

Script text is always what is displayed; ASR only supplies timestamps. Alignment source is recorded honestly:
'whisper-word' when matched, 'interpolated' for words ASR did not match.
"""
from __future__ import annotations
import difflib, re, unicodedata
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


HI_MAX_WER = .3   # Hindi ASR (whisper small) is less exact than English base.en; measured on the hindi_storyteller sample


def _norm_hi(text: str) -> list[str]:
    """Hindi: drop nukta and chandrabindu/anusvara differences and danda punctuation (ASR spells these inconsistently)."""
    t = unicodedata.normalize("NFD", text.lower()).replace("़", "")
    t = unicodedata.normalize("NFC", t).replace("ँ", "ं")
    return re.findall(r"[ऀ-ॣ०-ॿ]+|[a-z0-9']+", t)


# Hindi ASR (whisper small) spells inconsistently: aspiration, retroflex/dental, vowel length, nasalisation, digits.
# Folding those away and comparing characters separates good takes (CER .04-.25) from wrong or babbling ones (>= .49)
# on the hindi_storyteller sample (2026-12-26).
_HI_FOLD = str.maketrans({"ख": "क", "घ": "ग", "छ": "च", "झ": "ज", "ठ": "ट", "ढ": "ड", "थ": "त", "ध": "द", "फ": "प", "भ": "ब", "ट": "त", "ड": "द",
                          "ण": "न", "श": "स", "ष": "स", "ी": "ि", "ू": "ु", "ई": "इ", "ऊ": "उ", "ं": "", "ँ": "", "ः": "", "ौ": "ो", "ै": "े",
                          "व": "ब", "ङ": "न", "ञ": "न", "़": "", "ऋ": "र", "्": ""})
_HI_DIGITS = {"0": "शून्य", "1": "एक", "2": "दो", "3": "तीन", "4": "चार", "5": "पांच", "6": "छह", "7": "सात", "8": "आठ", "9": "नौ", "10": "दस"}


def _fold_hi(text: str) -> str:
    t = unicodedata.normalize("NFD", text.lower()); t = re.sub(r"\d+", lambda m: _HI_DIGITS.get(m.group(), m.group()), t)
    return re.sub(r"\s+", "", re.sub(r"[^ऀ-ॿ ]", " ", t).translate(_HI_FOLD))


def hi_cer(ref_text: str, hyp_text: str) -> float:
    """Character error rate on folded Hindi; extra (hallucinated) characters count half."""
    a, b = _fold_hi(ref_text), _fold_hi(hyp_text)
    if not a: return 0.0
    m = sum(x.size for x in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_matching_blocks())
    return round(1 - m / len(a) + max(0, len(b) - len(a)) / len(a) * .5, 3)


def error_rate(ref_text: str, hyp_text: str, lang: str = "en") -> float:
    """Narration-integrity score: English = WER on normalised words (unchanged); Hindi = folded CER."""
    if lang and lang.startswith("hi"): return hi_cer(ref_text, hyp_text)
    return wer(norm_tokens(ref_text, lang), norm_tokens(hyp_text, lang))


def norm_tokens(text: str, lang: str = "en") -> list[str]:
    """Normalise for comparison: lowercase, strip punctuation, spell out integers (both script and ASR)."""
    if lang and lang.startswith("hi"): return _norm_hi(text)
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
_ML = {}
def _model(lang: str | None = "en"):
    """English: base.en (unchanged). Other languages: multilingual whisper small (models/whisper)."""
    global _MODEL
    from faster_whisper import WhisperModel
    if lang and not lang.startswith("en"):
        if "small" not in _ML: _ML["small"] = WhisperModel("small", device="cpu", compute_type="int8", download_root=str(MODELS / "whisper"))
        return _ML["small"]
    if _MODEL is None:
        _MODEL = WhisperModel("base.en", device="cpu", compute_type="int8", download_root=str(MODELS / "whisper"))
    return _MODEL


def align_segments(proj: Path, seg_timing: dict) -> dict:
    """Returns {words:[{w,start,end,seg,src}], segments:[{id, wer, matched}]} in global time."""
    words_out, seg_out = [], []; lang = seg_timing.get("language") or "en"
    for s in seg_timing["segments"]:
        script_words = s["text"].split()
        segs, _ = _model(lang).transcribe(str(proj / s["audio"]), word_timestamps=True, language=lang[:2], vad_filter=False, beam_size=5)
        asr = merge_asr([w for sg in segs for w in (sg.words or [])])
        hyp_tokens, hyp_owner = [], []  # normalised ASR tokens and their word index
        for i, w in enumerate(asr):
            for t in norm_tokens(w.word, lang): hyp_tokens.append(t); hyp_owner.append(i)
        ref_tokens, ref_owner = [], []
        for i, w in enumerate(script_words):
            for t in norm_tokens(w, lang): ref_tokens.append(t); ref_owner.append(i)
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
        seg_out.append({"id": s["id"], "wer": wer(ref_tokens, norm_tokens(asr_text, lang)) if lang.startswith("en") else error_rate(s["text"], asr_text, lang), "matched": f"{len(times)}/{n}", "asr": " ".join(w.word.strip() for w in asr)})
    if lang.startswith("en"): return {"words": words_out, "segments": seg_out, "aligner": "faster-whisper base.en int8"}
    return {"words": words_out, "segments": seg_out, "aligner": "faster-whisper small int8", "language": lang, "max_wer": HI_MAX_WER if lang.startswith("hi") else .2}
