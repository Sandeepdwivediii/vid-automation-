# Baseline report — Phase 0 (2026-12-25)

## Host (target hardware)
| Item | Value |
|---|---|
| OS | Windows 11 Home 10.0.26300 |
| CPU | AMD Ryzen 5 5600H (6C/12T) |
| RAM | 15.4 GB |
| GPU | AMD Radeon integrated (512 MB reported), no CUDA |
| Disk | ~44 GB free on C: |
| Node | v26.13.0 (built-in WebSocket; render.mjs zero-dep) |
| Python | 3.11.0 + numpy 2.2.6; `uv` available |
| Browser | Chrome (C:/Program Files/Google/Chrome), Edge |
| FFmpeg | 9.1 gyan.dev full build — **installed this session via winget** (`Gyan.FFmpeg`), not on bash PATH by default; studio resolves it |
| Local LLM | none installed (UNMEASURED) |
| Local TTS | none installed (UNMEASURED) |
| Blender / Manim | not installed |

## clap-town reproduction (VERIFIED)
Project `work/baseline` (copy of `examples/clap-town/story.json`), estimated timing (no VO exists for this example).

| Stage | Command | Result |
|---|---|---|
| estimate | `bs.py estimate` | 24 lines, 14.2 s speech |
| check | `render.mjs check` | OK, 14.80 s, 9 shots, 64 sound events, 0 warnings, 9.4 s wall |
| preview | `render.mjs preview` | 27-frame contact sheet `work/baseline/build/preview/sheet.jpg` |
| frames | `render.mjs frames --workers 4` (SwiftShader) | 444/444 frames 720×1280, ~575 s render (0.77 fps), 65 MB JPEG |
| mix | `bs.py mix` | 64 SFX placed, loudnorm −14 LUFS, no VO, no music |
| encode | `bs.py encode` | `work/baseline/out/clap_town.mp4` H.264 720×1280@30 + AAC, 14.800 s, 11.4 MB, sha256 `aaffd23b…b433` |

## Renderer throughput (150-frame or 90-frame slices of clap-town; noisy, thermal-sensitive)
| Backend | Res | Workers | fps (incl. browser startup) |
|---|---|---|---|
| SwiftShader (default) | 720×1280 | 4 | 0.77 (full run), 1.5 (90 f slice) |
| GPU (`--gpu`, ANGLE D3D11) | 720×1280 | 1 | ~10.2 |
| GPU | 720×1280 | 2 | ~9.1 |
| GPU | 720×1280 | 4 | ~7.4 |
| GPU | 1080×1920 | 1 | ~1.5 |
| GPU | 1080×1920 | 2 | ~3.1 |
| GPU | 1080×1920 | 3–4 | ~1.3–1.4 (contention) |

Implication: 60 s short = 1800 frames ≈ 3 min (720p GPU) or ≈ 10 min (1080p GPU, 2 workers). Software path ≈ 39 min at 720p.

## Determinism (VERIFIED, same environment)
- SwiftShader: frame 45 byte-identical across two independent runs.
- GPU: 90/90 frames byte-identical across two independent runs.
- GPU vs SwiftShader frames differ (expected; determinism is per-backend, recorded in cache key requirement).

## Visual inspection of baseline (contact sheet)
Classification per spec vocabulary:
- Confirmed defect (framing): shot 8 "Nobody" (11.74 s) opens on a foreground streetlamp; crowd only enters by 12.1 s.
- Confirmed limitation (lighting): classroom night shots (5.87 s, 6.74 s) dark, faces low-contrast; teacher head cropped.
- Confirmed defect (framing): final crash zoom (14.72 s) crops hat and arms awkwardly.
- Confirmed limitation (motion): walk/run use fixed cadence (foot sliding risk) — see ARCHITECTURE_MAP.
- OK: captions legible and inside safe area; mood transitions; stamps/signs; crowd density; bloom.

## Measurements not available
Token usage of original workflow: UNMEASURED (no telemetry). Peak RAM per worker: UNMEASURED (to add in benchmark). Temperature: UNMEASURED (no sensor access).
