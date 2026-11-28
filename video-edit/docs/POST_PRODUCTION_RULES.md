# 14 Hard Rules of Video Post-Production & Viral Pacing (v5.0)

Derived from [Browser-Use Video-Use](https://github.com/browser-use/video-use) and [HeyGen HyperFrames](https://github.com/heygen-com/hyperframes).

---

## 1. Complete Visual Verification (Timeline Check)
Before finalizing any render, generate `timeline_view.png` with visual waveforms and scene boundaries. Verify every shot alignment visually.

## 2. Pacing Trimming Thresholds
Trim leading audio silence of $\ge 0.2\text{s}$ and internal pauses $\ge 0.4\text{s}$. Video dynamic pacing must average $1.5\text{s} - 2.2\text{s}$ per visual shot.

## 3. 30ms Audio Click Protection (afade)
Every audio segment cut MUST include:
- `afade=t=in:ss=0:d=0.03`
- `afade=t=out:st=D-0.03:d=0.03`
Zero audio pops or clicks are permitted across scene cuts.

## 4. Word-Level Rhythm Alignment
Subtitles and captions must follow natural Turkish speech cadences (word chunks of 2-4 words). Static single-line subtitles without kinetic emphasis are prohibited.

## 5. Histogram Color Normalization
Multi-source segments (Part 1 vs Part 2 or B-Roll) must undergo color grading check with safe bounds ($\pm 8\%$) to prevent exposure shifts.

## 6. Strict 9:16 Safe-Zone Enforcement
All text, badges, cards, and interactive UI must respect the vertical 9:16 safe area:
- Top Margin: $Y \ge 250\text{px}$ (clear of search bars and status bars).
- Bottom Margin: $Y \le 1440\text{px}$ (clear of TikTok caption/audio titles and Instagram action buttons).
- Horizontal Width: $\le 780\text{px}$ centered.

## 7. Deterministic Frame-by-Frame Rendering
All motion graphics and transitions must be paused and deterministic (`window.__timelines["main"]`). No `Math.random()` or non-deterministic frame skipping.

## 8. Aspect Ratio Integrity
Absolute $1080 \times 1920$ Ultra-HD. Letterboxing (black horizontal or vertical bars) is strictly forbidden.

## 9. Dynamic Pacing Limit
No single camera shot or static visual framing may persist on screen for more than $2.4\text{s}$ without an angle change, punch-in, or kinetic overlay.

## 10. Kinetic Transition Signature (No Naked Jump-Cuts)
Abrupt 1-frame binary camera zooms without motion blur, easing, or optical response are strictly forbidden. Every camera switch must use:
- **180ms Directional Whip-Pan** (`smoothleft` / `wipetl`)
- **150ms Eased Push-Zoom** with sub-pixel interpolation
- **80ms Flash-White Impact Bloom** for high-energy hooks
- **120ms Glitch / Chromatic Burst** for danger/warning alerts

## 11. Audio Hierarchy & Loudness Standards
- Voice (Native Gemini Omni): Mastered at $-14.0\text{ LUFS}$ ($\pm 0.5\text{ LUFS}$), $-1.5\text{ dBTP}$.
- SFX (Whoosh, Riser, Impact, Slam): Ducked at $-18.0\text{ LUFS}$.
- Background Music: Ducked to $-24.0\text{ LUFS}$ under speech.

## 12. Quality Assurance Gate
Every exported video must be inspected by `analyze_video.py` and achieve a Neural Virality Score of $\ge 90/100$ before public deployment.

## 13. Mandatory Auto-VAD Gate (Zero Dead Air & Click Elimination - v6.1)
Raw AI diffusion clips (Veo, Omni) produce pre-speech mechanical clicks, notification bells, intake breaths, or ambient rumble ($80\text{ms} - 400\text{ms}$). All trimming MUST pass through `AutoVocalOnsetDetector`:
- Whisper frequently hallucinates an initial timestamp of `0.00s` for word 0. Therefore, physical bandpass acoustic energy ($150\text{Hz} - 3500\text{Hz}$) is the primary physical ground truth.
- 3 consecutive $20\text{ms}$ windows ($60\text{ms}$) above threshold are required to filter out isolated clicks and pops ($10-30\text{ms}$).
- **Consonant Offset Compensation:** If acoustic onset $\ge 0.20\text{s}$ (vowel burst behind leading nasal/stop consonants like N, M, K, P), `p1_trim_start` is set to $\max(0.0, T_{\text{vocal}} - 0.115\text{s})$, safely cutting the pre-speech click ($80-120\text{ms}$) while placing speech onset at $25\text{ms} - 35\text{ms}$ from frame 0.

## 14. Autonomous Dynamic Subtitle & Pacing Lock
Subtitles and jump-cuts must be dynamically locked to the vocal waveform:
- Whisper word timestamps are automatically chunked into $2-4$ word capsules and styled with two-tone keyword highlights (`green`, `yellow`, `red`, `gold`, `cyan`).
- Pacing engine automatically deploys alternating $1.0\times \leftrightarrow 1.22\times$ jump-cuts locked to Whisper word boundaries ($w_{\text{start}}$ / $w_{\text{end}}$), with $1.25\times$ hook snap at $00:00$ and $180\text{ms}$ whip-pan at Part 1 $\to$ Part 2 transition. Mid-word cutting is strictly forbidden.

## 15. Zero Hardcoding Law (Mutlak Sıfır Hardcoded Kurgu İlkesi)
**KURGU KARARLARI ASLA STATİK ZAMAN DAMGALARIYLA HARDCODE EDİLEMEZ:**
- Hiçbir ajan veya geliştirici kurgu scriptlerine `p1_trim_start = 0.0`, `p1_trim_end = 7.86`, `jump_cuts = [1.8, 3.6]`, veya sabit altyazı zamanları yazamaz.
- Her video çekiminin ses onset'i, nefes boşluğu, konuşma hızı ve kelime sınırları benzersizdir.
- Tüm kurgu kodları doğrudan `UniversalViralEngine.from_folder()` veya `UniversalViralEngine.from_input()` factory metodlarını kullanarak motorun konuşma dalgasına (`whisper_words` + `AutoVocalOnsetDetector`) göre otonom kurgu yapmasına izin vermelidir.

## 16. Universal Dual-Part SmartGapCompressor (Çift Taraflı Boşluk & Nefes Sıkıştırıcı)
- Hem Part 1 hem Part 2 konuşma içi kelime aralıkları ($w_{i+1}.\text{start} - w_{i}.\text{end}$) otonom taranır.
- Konuşma içinde $\ge 380\text{ms}$ süren tüm gereksiz duraklamalar ve derin nefesler otomatik olarak $180\text{ms} - 220\text{ms}$ aralığına sıkıştırılarak jump-cut segmentlerine (`p1_segments` / `p2_segments`) dönüştürülür ve 20ms `afade` yumuşatmasıyla birleştirilir.

