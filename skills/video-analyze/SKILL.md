---
name: video-analyze
version: 1.4.0
description: |
  Structural analysis of reference short-form marketing videos (TikTok, Instagram Reels, YouTube Shorts): analyze the structure, do not copy the content. Extracts shot cuts, speech cadence metrics (WPM, onset, words per shot), audio SFX spikes, Vision-based Visual Format DNA (`visual_dna` -> edit style & novel format discovery) and part-by-part production targets, then helps adapt that structure to an original script for your own product.
  Use when: "video analyze", "analyze reference video", "deconstruct video", "rakip video analizi", "yapı analizi", "format analizi", "viral video dna", "reverse engineer video structure", "video blueprint", "extract video cadence", "run video analyze", "videoyu analiz et".
argument-hint: "[--input <path/to/video.mp4>] [--batch <path/to/dir>] [--output <path>] [--vision auto|on|off] [--keep-transcript]"
allowed-tools: Bash, view_file, write_to_file
tags:
  - video-structure-analysis
  - video-analysis
  - retention-blueprint
  - format-adaptation
  - scene-detection
  - speech-cadence
user-invocable: true
---

# 🧬 `video-analyze`: Structural Video Analysis Engine

`video-analyze` is an agent skill for Google Antigravity that turns a reference video into a structural blueprint (`blueprint.md` & `blueprint.json`): cut rhythm, speech cadence, hook mechanics, sound-design timing and visual format. The blueprint is stored on disk so later turns can plan an **original** video on the same structure without re-reading the reference.

---

## ⚖️ Content & Rights Policy (SEC-7): analyze the structure, do not copy the content

* **Legitimate:** reusing a viral video's hook mechanics, cut rhythm, pacing, part structure and visual grammar for your own original video. This is format adaptation.
* **Not allowed:** copying a creator's script word for word, or reusing their face, voice, footage or music. That infringes copyright and personality rights. (Source: the project's architecture guide, `viral_reels_i_kodlayan_ajanlarla_yeniden_retmek_u_tan_uca_mimari_rehber.html`, ethics note.)
* **What the blueprint stores by default (`content_policy.mode = "structure_only"`):** speech metrics (total words, WPM, onset/offset, words per shot, CTA share) and a hook excerpt of at most 8 words for archetype analysis. The full transcript and per-shot dialogue are **not** written to disk.
* **`--keep-transcript`:** stores the full transcript and per-shot dialogue. Use it only for videos you own or have licensed; the blueprint records that basis in `content_policy`.
* **Downloading from a URL** (`orchestrate.py analyze --url`) requires `--rights-confirmed`: the user must state that they own the video or have permission to download it. The source URL and that confirmation are recorded in `content_policy`. Without it the command stops with exit code 2.
* Real people's faces and voices in **your own** production are covered by the likeness consent gate (`orchestrate.py consent`, SEC-8) and the voice-clone consent in `video-edit/tools/voiceover.py`.

---

## 🎯 Primary Capabilities

1. **Shot-by-Shot Timeline Extraction:** Uses FFmpeg scene detection (`select='gt(scene,0.25)'`) to capture cut points and pacing.
2. **Speech Cadence Metrics (Whisper):** Measures speaking speed (WPM), speech onset latency, words per shot and the hook/CTA word balance. Word timestamps are used for the metrics and then discarded unless `--keep-transcript` is given.
3. **Acoustic SFX Mapping:** Finds audio RMS peaks and whoosh/hit/bass-drop timing with 100ms energy analysis.
4. **Visual Keyframe Archiving & Visual Format DNA (`--vision auto|on|off`):** Extracts scaled vertical frames at each shot transition (`frames/shot_XX.jpg`), builds a 6-frame `visual_dna_sheet.jpg`, loads all registered edit styles from `edit_styles.json`, and runs OpenCV heuristics + `gemini-3.8-flash` Vision analysis to classify `visual_dna` (`visual_medium`, `is_3d_cgi`, `has_live_human_face`, `mascot_count`, `has_diegetic_screen`, `estimated_speakers`, `matched_style`, `match_confidence`, `is_novel_format`, `novel_style_candidate.slug`, `novel_style_candidate.feasibility_score`) inside `blueprint.json` and `blueprint.md` for open-set edit style routing.
5. **Batch Processing & Meta-Synthesis:** Analyzes a folder of reference videos and distills a single `META_SYNTHESIS.md` structural formula.
6. **Structure Adaptation:** `adapt_concept.py` maps the reference's part/duration structure onto your product brief; the script itself is written fresh for your product.

---

## 📂 Standard Directory Workflow

* **Ingestion Directory:** Place `.mp4` / `.mov` files you are allowed to analyze in `reference-videos/` (git-ignored).
* **Persistent Blueprints:** Stored under `blueprints/<video_slug>/` (`blueprint.md`, `blueprint.json`, `frames/`; git-ignored).
* **Batch Meta-Synthesis:** Aggregated under `blueprints/META_SYNTHESIS.md`.

---

## 🚀 CLI Entrypoints

### 1. Analyze a Single Video
```bash
python3 skills/video-analyze/scripts/deconstruct_video.py \
  --input reference-videos/competitor_reel.mp4 \
  --output blueprints/competitor_reel
```

Your own or licensed video, keeping the full transcript:
```bash
python3 skills/video-analyze/scripts/deconstruct_video.py \
  --input reference-videos/my_own_reel.mp4 \
  --output blueprints/my_own_reel --keep-transcript
```

### 2. Batch Analysis & Meta-Synthesis
```bash
python3 skills/video-analyze/scripts/deconstruct_video.py \
  --batch reference-videos/ \
  --output blueprints
```

### 3. Analyze from a URL (rights confirmation required)
```bash
python3 skills/video-create-orchestrator/scripts/orchestrate.py analyze \
  --url "https://..." --rights-confirmed --output blueprints/ref
```
Pass `--rights-confirmed` only after the user has said in the chat that they own the video or have permission to download it.

### 4. Adapt the Structure for a New Product
```bash
python3 skills/video-analyze/scripts/adapt_concept.py \
  --blueprint blueprints/competitor_reel/blueprint.json \
  --product "ZenithFit" \
  --pain "Struggling with inconsistent morning fitness routines" \
  --solution "AI habit autopilot and personalized morning workouts" \
  --audience "Busy tech professionals" \
  --output workspace/zenithfit_campaign
```

---

## 🤖 Antigravity Interaction Patterns

### Pattern A: Single Video Structural Analysis
> *"Antigravity, analyze the structure of `reference-videos/competitor_reel.mp4`: hook mechanism, cut rhythm and speech cadence. Save the blueprint to blueprints/."*

### Pattern B: Batch Competitor Format Analysis
> *"Analyze all videos in `reference-videos/`. Find the common hook patterns, average speaking speed and cut rhythm, and compile `blueprints/META_SYNTHESIS.md`."*

### Pattern C: Structure Adaptation
> *"Read `blueprints/competitor_reel/blueprint.md` and plan an original video for our product with the same 15-second structure: cut rhythm, zoom timing and audio-drop timing. Write a new script; do not reuse the reference's words, footage or music."*

---

## 📚 References & Standards
* [Reverse Engineering Rubric](references/reverse-engineering-rubric.md) — 5-layer structural taxonomy.
* [Structure Adaptation Guide](references/cloning-and-reskin-guide.md) — step-by-step adaptation instructions (the file keeps its historical name).

## 🆕 Alt Kutu Yüz Tespiti, Story-Arc Süre Katmanları & N-Sahneli Adaptasyon
- **`_build_even_contact_sheet` Yükseltmesi:** `haarcascade_frontalface_default.xml` + `alt2.xml` + `equalizeHist` ve bölünmüş düzenler (`split_graphic_talking_head`) için alt yarıya 2x yakınlaştırılmış ROI taraması yapar.
- **`narrative_arc_analysis` & `cloning_template` (1–12 Parça):** Videoyu `micro_loop` / `standard_ad_30s` / `story_arc_long` sınıflarına ayırır; `recommended_source_mode` (`real_camera_or_multipart` | `ai_clips`), `recommended_ai_parts` (`1..12`) ve her parça için ~16–22 kelimelik `part_targets` üretir. `cloning_template` anahtar adı geriye dönük uyumluluk için korunur; içinde yalnızca yapısal hedefler (süre, WPM, parça sayısı, kelime bütçesi) bulunur, referansın sözleri bulunmaz.
- **`adapt_concept.py`:** Sabit 2-3 sahne yerine blueprint parça/süre yapısına göre `1..12` sahneli uyarlama çıktısı verir.
