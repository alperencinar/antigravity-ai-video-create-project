# 🔄 Structure Adaptation Guide

*(The file keeps its historical name `cloning-and-reskin-guide.md` so existing links keep working.)*

How to turn a structural blueprint into an **original** marketing video for your product while keeping
the retention mechanics that made the reference work.

> **Principle (SEC-7): analyze the structure, do not copy the content.**
> Reuse timing, pacing, part roles, hook mechanics and visual grammar. Never reuse the reference
> creator's script, face, voice, footage or music. Copying those infringes copyright and personality
> rights; adapting a format does not.

---

## 🛠️ The 4-Step Adaptation Protocol

### Step 1: Keep the Temporal Framework
Keep the reference's segment boundaries as your starting point. If the blueprint shows:
* Shot 1: 0.0s – 1.8s (Hook)
* Shot 2: 1.8s – 4.2s (Agitation)
* Shot 3: 4.2s – 10.0s (Demo)
* Shot 4: 10.0s – 15.0s (CTA)

plan your own segments on the same rhythm. Small timing changes are fine when your message needs them;
the virality audit (`orchestrate.py audit`) checks the result.

### Step 2: Match the Word Budget, Not the Words
* Use `speech_analysis.words_per_shot`, `wpm` and `cloning_template.part_targets` from `blueprint.json`
  to size each part (for example ~18–22 words per 8–9s clip).
* Write a new script about your product. The blueprint stores only a hook excerpt of at most 8 words,
  to identify the hook archetype (question, contrarian claim, number, POV); do not reuse it as your hook.

### Step 3: Write Your Own Generative Prompts
* **Part 1 (Veo / Omni):** Describe your own scene, character and lighting. Use the reference keyframes
  (`frames/shot_01.jpg`) only to understand camera distance and movement, never as an image input for a
  real person's face.
* **Part 2+ (Veo / Omni):** Keep continuity with your Part 1 and reveal your product or value proposition.
* If your own face or someone else's appears through `scene_ref`, reference images or `@Me`, record the
  likeness consent first (`orchestrate.py consent`, SEC-8).

### Step 4: Plan and Assemble Through the Orchestrator
```bash
python3 skills/video-create-orchestrator/scripts/orchestrate.py plan \
  --product-name "<product>" --value-prop "<value proposition>" \
  --blueprint blueprints/<slug>/blueprint.json --dir projects/<brand>/<video>
```
Then continue with `orchestrate.py next --dir projects/<brand>/<video>`; after the clips exist,
`orchestrate.py run` assembles and audits the video (`skills/video-edit/scripts/edit_reels.sh` remains
available for manual editing).

---

## ✅ Checklist Before Production
- [ ] The script is original; no sentence comes from the reference video.
- [ ] No footage, music or voice from the reference is used.
- [ ] Any real person shown has a likeness consent record (`orchestrate.py consent --status`).
- [ ] The reference was obtained lawfully (own video, licensed, or downloaded with `--rights-confirmed`).
