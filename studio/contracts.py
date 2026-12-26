"""Versioned typed contracts (pydantic v2). Validate at every boundary; unknown fields are rejected on core models.
Export JSON Schemas with `python -m studio.contracts schemas/` (written to schemas/*.schema.json).
"""
from __future__ import annotations
import json, re
from pathlib import Path
from typing import Any, Literal, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from .env import ROOT

SCHEMA_VERSION = 1
ID = r"^[a-z0-9][a-z0-9_.-]{0,80}$"
CHANNELS = ("history", "roblox", "business", "mystery", "engineering", "horror")


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


def engine_layer_types() -> set[str]:
    """Capability manifest read from the motion engine source (single source of truth)."""
    src = (ROOT / "engines" / "motion" / "layers.js").read_text(encoding="utf-8")
    body = src.split("export const LAYERS = {", 1)[1]
    return set(re.findall(r"^  (\w+)\(c, L, X\)", body, re.M))


# ---------------------------------------------------------------- editorial
class Source(Strict):
    id: str
    title: str
    publisher: str
    url: Optional[str] = None
    accessed: str
    tier: Literal["primary", "primary data", "secondary", "tertiary"] = "secondary"
    note: Optional[str] = None


class Claim(Strict):
    id: str
    text: str
    type: Literal["fact", "data", "hypothesis", "analysis", "forecast", "fiction"] = "fact"
    sources: list[str] = []
    status: str
    note: Optional[str] = None
    unit: Optional[str] = None
    geo: Optional[str] = None
    as_of: Optional[str] = None


Mood = Literal["conversational", "hook", "reveal", "horror", "mystery", "thriller", "emotional", "comedy", "adventure", "tragedy", "whisper",
               "neutral", "calm", "suspense", "excited", "sad", "playful"]  # see studio/voice.py MOODS + docs/VOICE_DIRECTION.md


class Segment(Strict):
    id: str = Field(pattern=r"^[A-Za-z0-9_]+$")
    text: str = Field(min_length=1, max_length=600)
    pause: float = Field(0.3, ge=0, le=5)
    speed: Optional[float] = Field(None, ge=.5, le=2)   # per-line pacing override (e.g. slower on suspense beats)
    mood: Optional[Mood] = None  # delivery for this line (chatterbox); omitted = narrative director decides
    speaker: Optional[str] = None  # who speaks the quoted dialogue in this line (key of voice.characters)
    claims: list[str] = []
    scene: Optional[dict[str, Any]] = None
    beat: bool = False             # deliberate suspense pause: `pause` is not capped by the profile or changed by the tuner (D-025)
    music: Optional[str] = None    # per-segment music control: "cut" | "main" | a music style name (studio/sound.py:segment_music)


class Voice(Strict):
    id: str = "am_michael"
    speed: float = Field(1.0, ge=.5, le=2)
    lang: str = "en-us"
    sentence_pause: Optional[float] = Field(None, ge=0, le=2)  # breath between sentences inside a segment (None = profile value, else .22)
    fx: Literal["none", "studio", "warm", "suspense", "documentary"] = "none"  # studio = clean, clear, no bass boost (default)  # post-processing character of the narration
    provider: Literal["kokoro", "chatterbox"] = "kokoro"   # chatterbox = expressive, situation-aware (slower, CPU ~8-12x realtime)
    ref: Optional[str] = None                               # chatterbox voice reference wav (repo-relative)
    default_mood: Mood = "conversational"   # the GENRE of the video (horror/mystery/thriller/emotional/comedy/adventure/tragedy/conversational)
    fallback_id: str = "am_michael"                         # kokoro voice used if a chatterbox sentence fails verification
    characters: Optional[dict[str, dict[str, float]]] = None  # dialogue shading per speaker, e.g. {"mayor": {"pitch": -1.2, "ex": .05}}
    language: Optional[str] = None                          # narration language (ISO 639-1, e.g. "hi"); None/"en" = English pipeline (normally set by the profile)
    profile: Optional[str] = None                           # category narrator profile (channels/voice_profiles.json) or "auto"; None = legacy single narrator


class Music(Strict):
    mood: Literal["mystery", "warm", "tense", "bright", "epic"]
    db: float = Field(-22, ge=-40, le=-6)
    seed: int = 1


class Script(Strict):
    """Production script: narration segments (timing master) + scene intents + claims/sources."""
    schema_version: int = SCHEMA_VERSION
    id: str = Field(pattern=ID)
    channel: Literal[CHANNELS]  # type: ignore[valid-type]
    format: Literal["short", "documentary", "what_if"] = "short"
    engine: Literal["motion", "blocky"] = "motion"
    authored_by: str
    title: str
    voice: Voice = Voice()
    music: Optional[Music] = None
    audio: Optional[dict[str, Any]] = None   # studio/sound.py overrides: engine (auto|legacy), category, style, music_db, amb_db, sfx_db, seed, asr_check
    duration_range: tuple[float, float] = (0, 1e9)
    max_static: float = 4
    audience: str = "general"
    fiction: bool = False                     # original fiction (horror channel): no claims needed, labelled as fiction
    freshness_deadline: Optional[str] = None
    output: Optional[dict[str, int]] = None
    story: dict[str, Any]
    segments: list[Segment] = Field(min_length=1)
    claims: list[Claim] = []
    sources: list[Source] = []
    assets: list[dict[str, Any]] = []
    metadata: dict[str, Any] = {}
    seed: int = 0

    @model_validator(mode="after")
    def _links(self):
        ids = [s.id for s in self.segments]
        if len(set(ids)) != len(ids): raise ValueError(f"duplicate segment ids: {sorted({i for i in ids if ids.count(i) > 1})}")
        cids = {c.id for c in self.claims}; sids = {s.id for s in self.sources}
        for s in self.segments:
            for c in s.claims:
                if c not in cids: raise ValueError(f"segment {s.id}: unknown claim {c!r}")
        for c in self.claims:
            for s in c.sources:
                if s not in sids: raise ValueError(f"claim {c.id}: unknown source {s!r}")
        if self.engine == "motion":
            if self.segments[0].scene is None: raise ValueError("motion script: first segment must define a scene")
            known = engine_layer_types()
            for s in self.segments:
                for i, L in enumerate((s.scene or {}).get("layers", [])):
                    if L.get("type") not in known: raise ValueError(f"segment {s.id} layer {i}: unsupported layer type {L.get('type')!r}; supported: {sorted(known)}")
        else:
            if "shots" not in self.story: raise ValueError("blocky script: story.shots required (legacy story.json shape)")
        if self.voice.provider == "chatterbox" and not (self.voice.ref or self.voice.profile): raise ValueError("voice.provider chatterbox requires voice.ref or voice.profile (\"auto\" = category narrator)")
        lo, hi = self.duration_range
        if lo > hi: raise ValueError("duration_range min > max")
        return self


# ---------------------------------------------------------------- channel + strategy
class ChannelConfig(Strict):
    schema_version: int = SCHEMA_VERSION
    id: Literal[CHANNELS]  # type: ignore[valid-type]
    name: str
    status: Literal["provisional", "approved"] = "provisional"
    language: str = "en"
    timezone: str = "Asia/Kolkata"
    cadence: dict[str, Any]
    formats: dict[str, dict[str, Any]]
    engine: Literal["motion", "blocky"]
    voice: Voice
    theme: dict[str, Any]
    brand: str
    audience: str
    pillars: list[str]
    source_rules: list[str]
    prohibited: list[str]
    label_rules: list[str] = []
    music_mood: Optional[str] = None
    story_bible: Optional[str] = None
    research: dict[str, Any] = {}
    ranking_weights: dict[str, float] = {"relevance": .25, "demand": .25, "originality": .20, "feasibility": .15, "evidence": .15}

    @field_validator("ranking_weights")
    @classmethod
    def _w(cls, v):
        if abs(sum(v.values()) - 1) > 1e-6: raise ValueError(f"ranking weights must sum to 1 (got {sum(v.values()):.3f})")
        return v


class StrategyVersion(Strict):
    channel: str
    version: int
    parent: Optional[int] = None
    created: str
    rules: dict[str, Any]
    rationale: str
    risk: Literal["low", "major"] = "low"
    approved_by: Optional[str] = None


class Experiment(Strict):
    id: str
    channel: str
    hypothesis: str
    variable: str
    primary_metric: str
    guardrails: list[str]
    cohort: str
    min_sample: int = Field(ge=2)
    arms: dict[str, dict[str, Any]]
    status: Literal["registered", "running", "concluded", "abandoned"] = "registered"


class AnalyticsObservation(Strict):
    platform: Literal["youtube", "instagram", "manual"]
    platform_video_id: str
    video_id: Optional[str] = None
    observed_at: str
    window: Optional[str] = None  # e.g. '24h', '7d', 'lifetime'
    views: Optional[int] = None
    impressions: Optional[int] = None
    ctr: Optional[float] = None
    avg_view_duration_s: Optional[float] = None
    avg_pct_viewed: Optional[float] = None
    likes: Optional[int] = None
    comments: Optional[int] = None
    shares: Optional[int] = None
    subscribers: Optional[int] = None
    revenue: Optional[float] = None
    retention: Optional[list[tuple[float, float]]] = None  # (fraction of video, audience ratio)


class QAReport(BaseModel):
    pass_: bool = Field(alias="pass")
    editorial: dict
    narration: dict
    video: dict
    visual_review: str


class DeliveryManifest(BaseModel):
    schema_: int = Field(alias="schema")
    video_id: str
    created: str
    engine: str
    outputs: dict[str, str]
    inputs: dict[str, str]
    qa_pass: bool
    paid_api_calls: int


def load_script(p: Path) -> Script:
    return Script.model_validate_json(Path(p).read_text(encoding="utf-8"))


def export_schemas(out: Path) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True); paths = []
    for m in (Script, ChannelConfig, StrategyVersion, Experiment, AnalyticsObservation, Source, Claim, Segment):
        p = out / f"{m.__name__}.schema.json"; p.write_text(json.dumps(m.model_json_schema(), indent=1), encoding="utf-8"); paths.append(p)
    return paths


if __name__ == "__main__":
    import sys
    print("\n".join(map(str, export_schemas(Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "schemas")))))
