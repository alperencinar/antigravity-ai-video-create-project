# 🔬 The 5-Layer Video Reverse-Engineering Rubric

When deconstructing viral short-form marketing videos (TikTok, Instagram Reels, YouTube Shorts), evaluate across five forensic dimensions:

---

## 1. Temporal & Cadence Layer (Pacing)
* **Video Duration:** Peak algorithmic sweet spot is 14.0s – 18.5s for maximum completion rate.
* **Scene Cut Frequency:** Minimum 1 cut every 1.8s – 2.8s. Static shots exceeding 3.5s suffer massive swipe-away rates.
* **Speech Onset Latency:** Time from 00:00 to the first spoken phoneme. Must be `< 0.20s` (Zero dead air).

---

## 2. Audio & Acoustic Layer
* **Speech Cadence (WPM):**
  * `140 – 165 WPM`: High-energy conversational marketing (Optimal).
  * `< 125 WPM`: Too sluggish for short-form feed.
  * `> 180 WPM`: Causes cognitive overload and lower retention.
* **Acoustic Spikes (SFX):** Detection of sub-bass drops, whoosh transitions, and risers synchronized with visual changes.
* **EBU R128 Loudness:** Integrated loudness targeted at `-14.0 ± 1.0 LUFS` with True Peak `< -1.0 dBFS`.

---

## 3. Visual & Cinematic Layer
* **Aspect Ratio:** Strict 9:16 portrait orientation (1080x1920).
* **Safe-Zone Adherence:** No critical typography in top 15% (header/stories) or bottom 25% (subtitles, CTA button, comments).
* **Optical Flow Velocity:** First 3 seconds must exceed 10–12 px/frame average motion to break viewer scrolling hypnosis.

---

## 4. Typography & Overlay Hierarchy
* **Word-Wrapping:** Subtitles dynamic 2–3 words per line, centered horizontally at Y ≈ 1150–1250px.
* **Color Coding:** Dynamic high-contrast keyword highlighting (Yellow `#FFE600`, Cyan `#00E5FF`, Red `#FF2A55`).

---

## 5. Psychological Retention Archetype
* **Negative Framing Hook:** "Don't do X until you know Y", "The hidden trap of Z".
* **Curiosity Gap Hook:** "Why nobody is talking about this secret feature".
* **Visual Disruption Hook:** Instant action / high-impact motion before context is given.
