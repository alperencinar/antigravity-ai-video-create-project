---
name: video-analyze
version: 1.2.0
description: |
  Reverse-engineer and clone viral short-form marketing videos (TikTok, Instagram Reels, YouTube Shorts). Extracts shot cuts, Whisper word cadence, audio SFX spikes, and generates 1-click cloning blueprints and product reskins.
  Use when: "video analyze", "analyze reference video", "deconstruct video", "rakip video analizi", "video klonla", "viral video dna", "reverse engineer video", "clone video", "video blueprint", "extract video cadence", "run video analyze", "videoyu analiz et".
argument-hint: "[--input <path/to/video.mp4>] [--folder <path/to/dir>] [--output <path>] [--reskin <product_name>]"
allowed-tools: Bash, view_file, write_to_file
tags:
  - video-reverse-engineering
  - video-analysis
  - retention-blueprint
  - video-cloning
  - scene-detection
  - speech-cadence
user-invocable: true
---

# 🧬 `video-analyze`: Autonomous Video Reverse-Engineering & Cloning Engine

`video-analyze` is an autonomous agent skill for Google Antigravity that deconstructs winning competitor videos into structured, persistent DNA blueprints (`blueprint.md` & `blueprint.json`). It solves LLM context degradation by freezing detailed video metrics on disk, enabling seamless multi-turn brainstorming and 1-click product adaptation/reskinning.

---

## 🎯 Primary Capabilities

1. **Shot-by-Shot Timeline Extraction:** Uses FFmpeg scene detection (`select='gt(scene,0.25)'`) to capture exact jump-cut points and pacing.
2. **Whisper Word-Level Cadence:** Quantifies exact speaking speed (WPM), speech onset latency, and word-by-word timestamps.
3. **Acoustic SFX Mapping:** Discovers audio RMS peaks and whoosh/hit/bass drop triggers using 100ms energy analysis.
4. **Visual Keyframe Archiving:** Extracts scaled vertical frames at each shot transition (`frames/shot_XX.jpg`).
5. **Batch Processing & Meta-Synthesis:** Analyzes entire folders of reference videos and distills a single `META_SYNTHESIS.md` winning formula.
6. **1-Click Product Reskinning:** Clones the reference video's proven retention pacing for a new SaaS or e-commerce product.

---

## 📂 Standard Directory Workflow

* **Ingestion Directory:** Place single or multiple `.mp4` / `.mov` files in `reference-videos/`.
* **Persistent Blueprints:** Stored under `blueprints/<video_slug>/` (`blueprint.md`, `blueprint.json`, `frames/`).
* **Batch Meta-Synthesis:** Aggregated under `blueprints/META_SYNTHESIS.md`.

---

## 🚀 CLI Entrypoints

### 1. Deconstruct a Single Video
```bash
python3 skills/video-analyze/scripts/deconstruct_video.py \
  --input reference-videos/competitor_reel.mp4 \
  --output blueprints/competitor_reel
```

### 2. Batch Deconstruct & Synthesize Folder
```bash
python3 skills/video-analyze/scripts/deconstruct_video.py \
  --batch reference-videos/ \
  --output blueprints
```

### 3. Adapt / Clone Blueprint for a New Product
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

### Pattern A: Deep Single Video Deconstruction
> *"Antigravity, please analyze the reference video at `reference-videos/competitor_reel.mp4`. Extract the hook mechanism, shot cadence, and speech transcript to blueprints/."*

### Pattern B: Batch Competitor Analysis
> *"Analyze all videos in `reference-videos/`. Find the common hook patterns, average speaking speed, and compile `blueprints/META_SYNTHESIS.md`."*

### Pattern C: Reskinning / Concept Cloning
> *"Read the blueprint in `blueprints/competitor_reel/blueprint.md` and adapt it for our used car app 'Arabal'. Match the exact 15-second pacing, zoom cuts, and audio drops."*

---

## 📚 References & Standards
* [Reverse Engineering Rubric](references/reverse-engineering-rubric.md) — 5-layer video forensic taxonomy.
* [Cloning & Reskin Guide](references/cloning-and-reskin-guide.md) — Step-by-step adaptation instructions.
