# 🔄 Concept Cloning & Product Reskinning Guide

How to adapt a reverse-engineered video blueprint into a new viral marketing video for your specific product while preserving 100% of the retention mechanics.

---

## 🛠️ The 4-Step Adaptation Protocol

### Step 1: Lock the Temporal Framework
Do not alter the timing of the original video. If the reference video has:
* Shot 1: 0.0s – 1.8s (Hook)
* Shot 2: 1.8s – 4.2s (Agitation)
* Shot 3: 4.2s – 10.0s (Demo)
* Shot 4: 10.0s – 15.0s (CTA)

Maintain these exact boundaries. Changing shot lengths disrupts the algorithmic retention curve.

### Step 2: Mirror Word Counts and Cadence
* Compute target word counts per segment using the reference WPM.
* Replace competitor vocabulary with your product terminology while preserving exact syllable counts.

### Step 3: Match Generative Prompts (Part 1 vs Part 2)
* **Part 1 (Veo / Omni):** Replicate lighting, camera movement, and character expression from the reference keyframe `frames/shot_01.jpg`.
* **Part 2 (Veo / Omni):** Ensure continuity anchor matches Part 1, revealing your product interface or value proposition.

### Step 4: Execute Headless Assembly
Feed the resulting prompts and `edl.json` to `@skills/video-edit`:
```bash
python3 skills/video-edit/scripts/edit_reels.sh ...
```
