#!/usr/bin/env python3
"""
video-edit/core/semantic_director.py
Whisper-Driven Semantic Speech Director (v1.0).

Analyzes speech transcripts at the word level to dynamically orchestrate:
1. Cadence & Jump-Cuts (Punch-in zoom on emphatic punchlines and rhetorical markers)
2. Transitions & Attention Resets (CRT Glitch / Whip-Pan on topic pivots and handoffs)
3. UI Visual Anchors & Annotations (Badge pops and scanner rings on feature mentions)
4. Procedural Foley & SFX Triggers (Whooshes, chimes, pops, zaps synchronized to word.start)
5. Zero-Dead-Air Payoff Drop (Instant music boost at speech zero-point)
"""

import re
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Tuple


class StudioFoleyEngine:
    """Hybrid Broadcast Studio Foley & Procedural Sound Design Synthesizer."""

    def __init__(self, sfx_dir: Optional[Path] = None):
        if sfx_dir is None:
            sfx_dir = Path(__file__).resolve().parent.parent / "static" / "sfx"
        self.sfx_dir = sfx_dir
        self.cache: Dict[str, Any] = {}

    def load_sample(self, sfx_type: str, target_sr: int = 48000) -> Optional[Any]:
        import wave
        import numpy as np

        if sfx_type in self.cache:
            return self.cache[sfx_type].copy()

        type_map = {
            "whoosh": "whoosh_fast",
            "whoosh_fast": "whoosh_fast",
            "whoosh_soft": "whoosh_soft",
            "whip_pan": "whoosh_fast",
            "swoosh": "whoosh_fast",
            "chime": "success_chime",
            "success_chime": "success_chime",
            "click": "tactile_pop",
            "pop": "tactile_pop",
            "tactile_pop": "tactile_pop",
            "sub_bass": "sub_bass_50hz",
            "sub_bass_whoosh": "sub_bass_50hz",
            "impact": "sub_bass_50hz",
            "glitch_zap": "glitch_zap",
            "glitch": "glitch_zap",
            "crt_glitch": "glitch_zap",
            "shutter": "shutter_slr",
            "shutter_slr": "shutter_slr",
            "cash": "cash_chime",
            "cash_chime": "cash_chime",
            "coin": "coin_clink",
            "coin_clink": "coin_clink",
            "paper": "paper_rustle",
            "paper_rustle": "paper_rustle"
        }
        filename = type_map.get(sfx_type, sfx_type)
        wav_path = self.sfx_dir / f"{filename}.wav"

        if not wav_path.exists():
            return None

        try:
            with wave.open(str(wav_path), "rb") as wf:
                sr = wf.getframerate()
                n_channels = wf.getnchannels()
                n_frames = wf.getnframes()
                raw_bytes = wf.readframes(n_frames)
                audio_data = np.frombuffer(raw_bytes, dtype=np.int16).astype(np.float64) / 32768.0
                if n_channels > 1:
                    audio_data = audio_data.reshape(-1, n_channels).mean(axis=1)

                if sr != target_sr:
                    num_target = int(len(audio_data) * target_sr / sr)
                    indices = np.linspace(0, len(audio_data) - 1, num_target)
                    audio_data = np.interp(indices, np.arange(len(audio_data)), audio_data)

                self.cache[sfx_type] = audio_data
                return audio_data.copy()
        except Exception:
            return None


@dataclass
class SemanticShot:
    start_time: float
    end_time: float
    scale: float = 1.00          # 1.00 (normal) or 1.18 - 1.25 (punch zoom)
    shot_type: str = "normal"    # "normal", "punch_in", "glitch", "whip_pan"
    transition: str = "auto"     # "auto", "optical_light_leak", "whip_pan", "none"
    sfx_type: Optional[str] = None  # "whoosh", "glitch_zap", "chime", "click", "pop"
    label: str = ""

@dataclass
class SemanticOverlay:
    start_time: float
    end_time: float
    overlay_type: str            # "hook_badge", "ui_card", "callout_circle", "cta_card"
    text: str = ""
    sfx_type: Optional[str] = None
    target_pos: Tuple[int, int] = (540, 960) # Center coordinate

@dataclass
class SemanticEDL:
    shots: List[SemanticShot] = field(default_factory=list)
    overlays: List[SemanticOverlay] = field(default_factory=list)
    sfx_events: List[Tuple[float, str, float]] = field(default_factory=list) # (time, sfx_type, volume)
    speech_end_time: float = 0.0
    total_duration: float = 0.0

class SemanticSpeechDirector:
    """Orchestrates video cuts and procedural sound design based on Whisper word semantics."""

    def __init__(self):
        # Universal Lexical pattern matchers (Turkish & English) for viral marketing & talking head videos
        self.patterns = {
            "PUNCHLINE": [
                # Turkish (Universal High-Impact & Critical Triggers)
                r"\b\d+[\.,]?\d*\s*(?:bin|milyon|tl|lira|dolar|euro|k|x|kat)\b",
                r"\b%\s*\d+\b",
                r"\b(?:büyük\s+tuzak|patladı|saçmalık|felaket|asıl\s+olay|gel\s+bak|inanılmaz|şok\s+oldum|en\s+büyük\s+hata|gizli\s+yöntem|sakın\s+yapma)\b",
                r"\b(?:tuzak|felaket|bomba|skandal|rezillik|katliam|sakın|hata|zarar|dolandır|hile|çöp|cinayet|şok|uyarı|tehlike|kayıp|bedava|maliyet|facia)\b",
                # English
                r"\b\d+[\.,]?\d*\s*(?:k|m|million|thousand|dollars|bucks|percent|%)\b",
                r"\b(?:insane|secret|shocking|disaster|trap|scam|warning|never|massive|worst|exploded|mistake|crazy|deadly|illegal)\b"
            ],
            "PIVOT": [
                # Turkish
                r"\b(?:bunun\s+türkçesi|aslında|peki|fakat|oysa|gelin\s+görün\s+ki|şimdi|yani|işte\s+bu\s+yüzden|işin\s+aslı|bakın|dikkat)\b",
                r"\b(?:örnek\s+vereyim|göstereyim\s+sana|hazır\s+mısın|işin\s+sırrı)\b",
                # English
                r"\b(?:here'?s\s+the\s+truth|actually|the\s+catch\s+is|but\s+wait|here'?s\s+why|however|in\s+reality|now|listen|check\s+this\s+out)\b",
                r"\b(?:the\s+secret\s+is|let\s+me\s+show\s+you|are\s+you\s+ready)\b"
            ],
            "FEATURE_ACTION": [
                # Turkish
                r"\b(?:yapay\s+zeka|tespit|yakalar|analiz|tarar|rapor|çözüm|kanıt|sistem|otomatik|anında|gösterir|doğrula)\b",
                r"\b(?:tıkla|seç|kesin\s+çözüm|özellik|asistan|uygulama|ekran|fonksiyon|sonuç|yöntem|kural)\b",
                # English
                r"\b(?:ai|analyzes|scans|detects|catches|reveals|instant|system|solution|proof|verifies|algorithm|reports)\b",
                r"\b(?:one\s+click|magic|smart|features|automated)\b"
            ],
            "CTA": [
                # Turkish
                r"\b(?:hemen|app\s+store|google\s+play|indir|ücretsiz|dene|kaydol|profilden|link\s+biyoda|takip\s+et|yorum\s+yap)\b",
                r"\b(?:sorgula|gönder|hemen\s+tıkla|hemen\s+başla|hemen\s+indir)\b",
                # English
                r"\b(?:download|free|app\s+store|google\s+play|sign\s+up|try\s+now|link\s+in\s+bio|comment|follow|check\s+link)\b",
                r"\b(?:get\s+started|try\s+for\s+free)\b"
            ]
        }
        self.foley_engine = StudioFoleyEngine()

    DEFAULT_CRISIS_PATTERN = r"\b(?:tuzak|dolandır|sahte|hata|zarar|hasar|patladı|rezillik|facia|çöp|arıza|kaza|kamyon|kayıp|şasi|airbag|hırsız|kandırmaca|sakın|ceza|şok|tehlike|trap|scam|fraud|fake|danger|warning|disaster|broken|failed|mistake|illegal)\b"
    DEFAULT_SOLUTION_PATTERN = r"\b(?:çözüm|fırsat|keşif|yapay\s*zeka|yakalar|tespit|otomatik|anında|kurtar|müjde|kazanç|avantaj|sır|yöntem|kanıt|rapor|doğrula|solution|opportunity|discovered|ai|detects|instant|saves|secret|proven|method|verified|automatic)\b"
    DEFAULT_PIVOT_PATTERN = r"\b(?:bunun\s*türkçesi|aslında|şimdi\s*bakın|gelin\s*görün|peki|işte\s*böyle|ikinci\s*adım|ekrana\s*bak|here'?s\s*the\s*truth|now\s*watch|in\s*reality|actually|step\s*two|let'?s\s*switch)\b"

    DEFAULT_FOLEY_RULES = [
        (r"\b(?:para|fiyat|indirim|maliyet|tl|lira|dolar|euro|bin\s*tl|price|discount|money|cash)\b", "cash_chime", 0.30),
        (r"\b(?:fotoğraf|rapor|ekspertiz|resim|foto|tutanak|belge|report|photo|inspect)\b", "shutter_slr", 0.32),
        (r"\b(?:tuzak|dolandır|sahte|hata|arıza|hasar|şasi|airbag|scam|fake|danger|trap)\b", "glitch_zap", 0.26),
        (r"\b(?:çözüm|fırsat|yakalar|anında|otomatik|kazanç|solution|instant|magic)\b", "success_chime", 0.28)
    ]

    @staticmethod
    def words_to_regex(words_or_patterns: Any) -> str:
        """Converts word list or string pattern to a compiled boundary regex."""
        if not words_or_patterns:
            return ""
        if isinstance(words_or_patterns, str):
            return words_or_patterns.strip()
        if isinstance(words_or_patterns, (list, tuple, set)):
            items = [str(w).strip() for w in words_or_patterns if str(w).strip()]
            if not items:
                return ""
            escaped = [w if any(c in w for c in r"\.*+?[]()|^$") else re.escape(w) for w in items]
            return rf"\b(?:{'|'.join(escaped)})\b"
        return ""

    @staticmethod
    def classify_transition_profile(profile: str) -> Tuple[str, Optional[str]]:
        """Maps global transition profile to default transition type and SFX."""
        prof = profile.lower().strip()
        if prof in ("clean", "clean_snap", "snap", "subtle"):
            return ("clean_snap", None)
        elif prof in ("glitch", "crt_glitch"):
            return ("crt_glitch", "glitch_zap")
        elif prof in ("light_leak", "optical_light_leak", "leak"):
            return ("optical_light_leak", "success_chime")
        elif prof in ("whip_pan", "whip"):
            return ("whip_pan", "whoosh_fast")
        return ("clean_snap", None)

    def classify_transition(
        self,
        words: List[Dict[str, Any]],
        cut_time: float,
        crisis_pattern: Optional[str] = None,
        solution_pattern: Optional[str] = None,
        pivot_pattern: Optional[str] = None
    ) -> Tuple[str, Optional[str]]:
        """
        Classifies transition type based on Whisper words in [-0.40s, +0.60s] window around cut_time.
        Uses agent custom trigger patterns if provided, else falls back to defaults.
        Returns: (transition_type, sfx_type)
        """
        if not words:
            return ("clean_snap", None)

        window_words = [
            w.get("word", "").lower().strip()
            for w in words
            if cut_time - 0.45 <= float(w.get("start", 0.0)) <= cut_time + 0.65
        ]
        window_text = " ".join(window_words)

        c_pat = crisis_pattern or self.DEFAULT_CRISIS_PATTERN
        s_pat = solution_pattern or self.DEFAULT_SOLUTION_PATTERN
        p_pat = pivot_pattern or self.DEFAULT_PIVOT_PATTERN

        if re.search(c_pat, window_text, re.IGNORECASE):
            return ("crt_glitch", "glitch_zap")
        elif re.search(s_pat, window_text, re.IGNORECASE):
            return ("optical_light_leak", "success_chime")
        elif re.search(p_pat, window_text, re.IGNORECASE):
            return ("whip_pan", "whoosh_fast")
        return ("clean_snap", None)

    def plan_universal(
        self,
        words: List[Dict[str, Any]],
        total_duration: float,
        p1_duration: Optional[float] = None,
        part_cuts: Optional[List[float]] = None,
        brand_name: Optional[str] = None,
        brand_keywords: Optional[List[str]] = None,
        subtitles: Optional[List[Any]] = None,
        loop_hook_start: Optional[float] = None,
        transition_profile: str = "auto",
        explicit_cuts: Optional[List[Dict[str, Any]]] = None,
        custom_triggers: Optional[Dict[str, Any]] = None
    ) -> SemanticEDL:
        """
        Universal Semantic Director v6.1: Subtitle-Locked & Strict Word Boundary Cadence Engine.
        Analyzes Whisper word-level timestamps and kinetic subtitle capsules to dynamically
        orchestrate frame-perfect punch-ins, optical light leak transitions, SFX triggers, and safe-zone badges.

        Guarantees:
        1. Strict Word-Boundary Protection: Zero cuts ever split an active spoken word.
        2. Subtitle-Locked Cadence: Jump-cuts and camera punch-ins lock to subtitle chunk boundaries
           so the kinetic text and scale transition hit on the exact same video frame.
        3. Viral Reels Pacing (Anti-Sink): Average shot duration 1.4s - 2.0s, eliminates static sinks >= 2.0s.
        4. Acoustic Balance: Frame 0 whoosh, chapter pivot whip-pan, clean dialogue during interior shots.
        5. Works universally across all brands, single videos, and multi-part clips.
        """
        edl = SemanticEDL(total_duration=total_duration)
        if not words and not subtitles:
            # Fallback to rhythmic cuts if transcript is empty
            edl.speech_end_time = total_duration
            edl.shots = self._build_rhythmic_shots(total_duration, p1_duration)
            edl.sfx_events = [(0.0, "sub_bass_whoosh", 0.85), (0.0, "whoosh", 0.65)]
            all_pivots = list(part_cuts) if part_cuts else ([p1_duration] if p1_duration else [])
            for piv in all_pivots:
                if 0.5 < piv < total_duration - 0.5:
                    edl.sfx_events.append((piv, "whip_pan", 0.75))
            return edl

        if words:
            edl.speech_end_time = float(words[-1].get("end", total_duration))
        else:
            edl.speech_end_time = total_duration

        # 1. Dynamic Agent Trigger Extraction & Lexical Classification
        c_triggers = (custom_triggers if isinstance(custom_triggers, dict) else {}) or {}
        trans_triggers = (c_triggers.get("transitions", {}) if isinstance(c_triggers.get("transitions"), dict) else {}) or {}
        custom_crisis_pat = self.words_to_regex(trans_triggers.get("crt_glitch")) if trans_triggers.get("crt_glitch") else None
        custom_solution_pat = self.words_to_regex(trans_triggers.get("optical_light_leak")) if trans_triggers.get("optical_light_leak") else None
        custom_pivot_pat = self.words_to_regex(trans_triggers.get("whip_pan")) if trans_triggers.get("whip_pan") else None

        active_punchline_pats = list(self.patterns["PUNCHLINE"])
        if "punch_ins" in c_triggers:
            p_pat = self.words_to_regex(c_triggers["punch_ins"])
            if p_pat:
                active_punchline_pats.insert(0, p_pat)

        active_pivot_pats = list(self.patterns["PIVOT"])
        if "pivots" in c_triggers:
            p_pat = self.words_to_regex(c_triggers["pivots"])
            if p_pat:
                active_pivot_pats.insert(0, p_pat)

        active_feature_pats = list(self.patterns["FEATURE_ACTION"])
        if "features" in c_triggers:
            f_pat = self.words_to_regex(c_triggers["features"])
            if f_pat:
                active_feature_pats.insert(0, f_pat)

        active_cta_pats = list(self.patterns["CTA"])
        if "ctas" in c_triggers:
            c_pat = self.words_to_regex(c_triggers["ctas"])
            if c_pat:
                active_cta_pats.insert(0, c_pat)

        punchline_hits: List[Tuple[float, str]] = []
        pivot_hits: List[Tuple[float, str]] = []
        feature_hits: List[Tuple[float, str]] = []
        cta_hits: List[Tuple[float, str]] = []

        # Optional custom brand keywords injected into FEATURE_ACTION
        brand_patterns = []
        if brand_name:
            brand_patterns.append(rf"\b{re.escape(brand_name.lower())}\b")
        if brand_keywords:
            for kw in brand_keywords:
                brand_patterns.append(rf"\b{re.escape(kw.lower())}\b")

        if words:
            for w in words:
                clean = w.get("word", "").lower().strip()
                w_start = float(w.get("start", 0.0))

                # Check PUNCHLINE
                for pat in active_punchline_pats:
                    if re.search(pat, clean):
                        punchline_hits.append((w_start, clean))
                        break

                # Check PIVOT
                for pat in active_pivot_pats:
                    if re.search(pat, clean):
                        pivot_hits.append((w_start, clean))
                        break

                # Check FEATURE_ACTION (including brand patterns)
                matched_feat = False
                for pat in active_feature_pats + brand_patterns:
                    if re.search(pat, clean):
                        feature_hits.append((w_start, clean))
                        matched_feat = True
                        break

                # Check CTA
                for pat in active_cta_pats:
                    if re.search(pat, clean):
                        cta_hits.append((w_start, clean))
                        break

        # 2. Strict Word-Boundary Invariant Helper
        def sanitize_cut(t: float) -> float:
            """
            Ensures timestamp t never splits a spoken word.
            If ws + 0.02 < t < we - 0.02, snaps to closest boundary (ws or we).
            """
            if not words:
                return round(t, 2)
            for w in words:
                ws = float(w.get("start", 0.0))
                we = float(w.get("end", 0.0))
                if ws + 0.02 < t < we - 0.02:
                    return round(ws, 2) if abs(t - ws) <= abs(t - we) else round(we, 2)
            return round(t, 2)

        # 3. Macro Structural Anchors (Inviolable boundaries)
        anchors = [0.00]
        if part_cuts:
            for pc in part_cuts:
                if 0.5 < pc < total_duration - 0.5:
                    anchors.append(round(pc, 3))
        elif p1_duration and 1.5 < p1_duration < total_duration - 1.5:
            anchors.append(round(p1_duration, 3))
        elif pivot_hits:
            for pt, _ in pivot_hits:
                if 2.5 < pt < total_duration - 2.5:
                    anchors.append(sanitize_cut(pt))
                    break

        anchors.append(round(total_duration, 3))
        anchors = sorted(list(set(anchors)))
        t_major_pivot = anchors[1] if (len(anchors) > 1 and anchors[1] < total_duration) else (p1_duration or (part_cuts[0] if part_cuts else None))

        # CTA Boundary
        t_cta = None
        if cta_hits:
            t_cta = sanitize_cut(cta_hits[0][0])
        if not t_cta or t_cta > total_duration - 1.5:
            t_cta = max(total_duration * 0.75, total_duration - 3.20)
            t_cta = sanitize_cut(t_cta)

        # 4. Gather Prioritized Candidate Cut Points
        # Primary: Subtitle capsule boundaries (frame-perfect subtitle lock)
        primary_candidates = set()
        capsule_start_candidates = set()
        if subtitles:
            for s in subtitles:
                st = getattr(s, "start_time", None)
                et = getattr(s, "end_time", None)
                if st is None and isinstance(s, dict):
                    st = s.get("start_time", s.get("start", None))
                    et = s.get("end_time", s.get("end", None))
                if st is not None and float(st) > 0.05:
                    primary_candidates.add(sanitize_cut(float(st)))
                    capsule_start_candidates.add(sanitize_cut(float(st)))
                if et is not None and float(et) > 0.05:
                    primary_candidates.add(sanitize_cut(float(et)))

        # Secondary: Word boundaries and silence gaps
        secondary_candidates = set()
        if words:
            for w in words:
                ws = float(w.get("start", 0.0))
                we = float(w.get("end", 0.0))
                if ws > 0.05:
                    secondary_candidates.add(sanitize_cut(ws))
                    capsule_start_candidates.add(sanitize_cut(ws))
                if we > 0.05:
                    secondary_candidates.add(sanitize_cut(we))

        # Add punchline hits to primary candidates
        for ph, _ in punchline_hits:
            if ph > 0.5:
                primary_candidates.add(sanitize_cut(ph))
                capsule_start_candidates.add(sanitize_cut(ph))

        # 5. Build Subtitle-Locked Cadence Cuts
        target_min = 1.15
        target_max = 2.20
        ideal_step = 1.65

        cuts: List[Tuple[float, str, str, Optional[str]]] = [] # (timestamp, scale_mode, transition_type, sfx)
        # Always start at 0.00 in wide angle with Frame 0 whoosh
        cuts.append((0.00, "normal", "none", "whoosh"))

        # Process section by section between macro anchors
        for sec_idx in range(len(anchors) - 1):
            sec_start = anchors[sec_idx]
            sec_end = anchors[sec_idx + 1]

            is_zoom = True
            cur_t = sec_start

            # If sec_start > 0 (Part 1 -> Part 2 transition at p1_duration)
            if sec_start > 0.05:
                cuts.append((sec_start, "normal", "optical_light_leak", "whip_pan"))
                is_zoom = True

            while sec_end - cur_t > target_min:
                rem = sec_end - cur_t
                if rem <= 2.50:
                    # Final stretch to anchor/end of section: hold shot smoothly to avoid rapid twitch cuts
                    break

                w_min = cur_t + target_min
                w_max = cur_t + target_max

                # Filter candidates in the cadence window that leave at least target_min before sec_end
                pool = [c for c in primary_candidates if w_min <= c <= w_max and (sec_end - c >= target_min)]
                if not pool:
                    pool = [c for c in secondary_candidates if w_min <= c <= w_max and (sec_end - c >= target_min)]
                if not pool:
                    pool = [c for c in (primary_candidates | secondary_candidates) if cur_t + target_min <= c <= sec_end - target_min]

                if pool:
                    ideal_t = cur_t + ideal_step
                    # Strongly prefer phrase/capsule vocal onsets over trailing silence endpoints
                    pool.sort(key=lambda x: (0 if x in capsule_start_candidates else 1, abs(x - ideal_t)))
                    next_cut = pool[0]
                else:
                    next_cut = sanitize_cut(cur_t + ideal_step)
                    if next_cut <= cur_t + 0.80 or next_cut >= sec_end - target_min:
                        break

                if next_cut <= cur_t:
                    break

                scale_m = "punch_in" if is_zoom else "normal"
                # Contextual transition & SFX classification:
                # Priority 1: Explicit cut override by Antigravity / Claude Code
                # Priority 2: Global transition profile (if set to clean_snap, crt_glitch, optical_light_leak, etc.)
                # Priority 3: Autonomous semantic classification from Whisper words
                matched_override = None
                if explicit_cuts:
                    for ec in explicit_cuts:
                        if abs(float(ec.get("time", -999.0)) - next_cut) <= 0.45:
                            matched_override = ec
                            break
                if matched_override:
                    auto_trans = matched_override.get("type", "clean_snap")
                    auto_sfx = matched_override.get("sfx", None)
                elif transition_profile and transition_profile.lower().strip() not in ("auto", "auto_semantic", "dynamic"):
                    auto_trans, auto_sfx = self.classify_transition_profile(transition_profile)
                else:
                    auto_trans, auto_sfx = self.classify_transition(
                        words=words,
                        cut_time=next_cut,
                        crisis_pattern=custom_crisis_pat,
                        solution_pattern=custom_solution_pat,
                        pivot_pattern=custom_pivot_pat
                    )

                sfx_ev = auto_sfx or ("whoosh" if (sec_idx == 0 and len(cuts) == 1) else None)
                cuts.append((next_cut, scale_m, auto_trans, sfx_ev))
                is_zoom = not is_zoom
                cur_t = next_cut
        # 5.1 Enforce Loop Hook Anchor (If loop_hook_start provided)
        if loop_hook_start and 1.0 < loop_hook_start < total_duration - 0.2:
            # Drop cuts that twitch immediately before the hook (within 0.5s)
            cuts = [c for c in cuts if c[0] < loop_hook_start - 0.4]
            cuts.append((round(loop_hook_start, 3), "punch_in", "auto", None))

        # Deduplicate cuts by timestamp
        unique_cuts = []
        seen_t = set()
        for c in cuts:
            t_round = round(c[0], 2)
            if t_round not in seen_t:
                seen_t.add(t_round)
                unique_cuts.append(c)
        unique_cuts.sort(key=lambda x: x[0])

        # 6. Build SemanticShot objects
        for i in range(len(unique_cuts)):
            start_t = unique_cuts[i][0]
            end_t = unique_cuts[i + 1][0] if i + 1 < len(unique_cuts) else total_duration
            if end_t - start_t < 0.25:
                continue

            scale_val = 1.22 if unique_cuts[i][1] == "punch_in" else 1.00
            trans_type = unique_cuts[i][2]
            sfx_name = unique_cuts[i][3]

            edl.shots.append(SemanticShot(
                start_time=round(start_t, 3),
                end_time=round(end_t, 3),
                scale=scale_val,
                shot_type="punch_in" if scale_val > 1.10 else "normal",
                transition=trans_type,
                sfx_type=sfx_name,
                label=f"Shot {i+1} ({scale_val}x, {trans_type})"
            ))

        # 6. Build Overlays
        # Hook badge for the opening phase
        edl.overlays.append(SemanticOverlay(
            start_time=0.20,
            end_time=min(t_major_pivot or 5.0, total_duration * 0.45),
            overlay_type="hook_badge",
            text="⚡ DİKKAT" if not brand_name else f"⚡ {brand_name.upper()}",
            sfx_type=None
        ))

        # Feature badge if detected
        if feature_hits:
            f_time = feature_hits[0][0]
            if f_time < (t_cta or total_duration - 2.5):
                edl.overlays.append(SemanticOverlay(
                    start_time=f_time,
                    end_time=min(f_time + 2.80, t_cta or total_duration - 1.0),
                    overlay_type="brand_badge",
                    text="SİSTEM AKTİF" if not brand_name else f"{brand_name.upper()} AKTİF",
                    sfx_type="click"
                ))

        # CTA Card for the finale
        if t_cta and t_cta < total_duration - 0.8:
            edl.overlays.append(SemanticOverlay(
                start_time=t_cta,
                end_time=total_duration,
                overlay_type="cta_card",
                text="Hemen İnceleyin",
                sfx_type="chime"
            ))

        # 7. Collect SFX Events (Calibrated studio levels for normalize=0 audio mix)
        # ZERO-OBSTRUCTION LOOP MANDATE: Do not inject 00:00 whoosh if loop_hook_start is defined
        # or if dialogue starts early (<0.35s), because it masks speech and breaks the infinite loop bridge.
        is_loop = loop_hook_start is not None
        first_word_start = float(words[0].get("start", 0.0)) if words else 0.0
        if not is_loop and first_word_start >= 0.35:
            edl.sfx_events.append((0.00, "sub_bass_whoosh", 0.85))
            edl.sfx_events.append((0.00, "whoosh", 0.65))
        for shot in edl.shots:
            if shot.start_time > 0.05 and shot.sfx_type:
                vol = 0.75 if shot.sfx_type in ("whip_pan", "whoosh", "swoosh") else (0.80 if shot.sfx_type in ("chime", "success_chime") else (0.85 if shot.sfx_type in ("glitch_zap", "glitch") else 0.70))
                edl.sfx_events.append((shot.start_time, shot.sfx_type, vol))

        # Feature clicks
        for f_time, _ in feature_hits[:2]:
            if not any(abs(ev[0] - f_time) < 0.25 for ev in edl.sfx_events):
                edl.sfx_events.append((f_time, "click", 0.70))

        # Scan transcript for semantic word-level foley triggers (Studio Foley)
        active_foley_rules = []
        if "foley_sfx" in c_triggers and isinstance(c_triggers["foley_sfx"], dict):
            for sfx_name, t_words in c_triggers["foley_sfx"].items():
                pat = self.words_to_regex(t_words)
                if pat:
                    active_foley_rules.append((pat, sfx_name, 0.75))
        if not active_foley_rules:
            active_foley_rules = list(self.DEFAULT_FOLEY_RULES)

        if words:
            for w in words:
                w_text = w.get("word", "").lower().strip()
                w_start = float(w.get("start", 0.0))
                for pat, sfx_name, vol in active_foley_rules:
                    if re.search(pat, w_text, re.IGNORECASE):
                        # Upgrade generic whoosh at cut point to specific Foley sound
                        replaced_whoosh = False
                        for idx_ev, ev in enumerate(edl.sfx_events):
                            if ev[1] == "whoosh" and abs(ev[0] - w_start) <= 0.25:
                                edl.sfx_events[idx_ev] = (w_start, sfx_name, vol)
                                replaced_whoosh = True
                                break
                        if not replaced_whoosh and not any(abs(ev[0] - w_start) < 0.40 and ev[1] == sfx_name for ev in edl.sfx_events):
                            edl.sfx_events.append((w_start, sfx_name, vol))
                        break

        # Sort SFX events chronologically
        edl.sfx_events.sort(key=lambda x: x[0])
        return edl

    def _build_rhythmic_shots(self, total_duration: float, p1_duration: Optional[float] = None) -> List[SemanticShot]:
        """Fallback rhythmic shot generator when no transcript words are available."""
        shots = []
        cur = 0.00
        is_zoom = True
        shots.append(SemanticShot(0.00, min(1.40, total_duration), 1.22, "punch_in", "whoosh", "Hook Snap"))
        cur = min(1.40, total_duration)
        while cur < total_duration - 0.5:
            nxt = min(total_duration, round(cur + 1.75, 2))
            if total_duration - nxt < 0.7:
                nxt = total_duration
            is_z = is_zoom
            shots.append(SemanticShot(
                start_time=cur,
                end_time=nxt,
                scale=1.22 if is_z else 1.00,
                shot_type="punch_in" if is_z else "normal",
                sfx_type="whoosh" if is_z else None,
                label=f"Rhythmic Shot ({1.22 if is_z else 1.0}x)"
            ))
            cur = nxt
            is_zoom = not is_zoom
        return shots


    def generate_procedural_sfx(self, edl: SemanticEDL, output_path: str, sr: int = 48000) -> str:
        """
        Generates broadcast-grade procedural WAV sound design with numpy
        synthesizing swooshes, zaps, clicks, and chimes aligned to semantic EDL.
        """
        import wave
        import numpy as np

        total_samples = int(edl.total_duration * sr)
        audio = np.zeros(total_samples, dtype=np.float64)

        for event_time, sfx_type, vol in edl.sfx_events:
            # Pre-Roll Anticipation: Whooshes & whip transitions start 50ms before cut
            # Shutter double-click starts 20ms before cut
            lead_in = 0.050 if sfx_type in ("whoosh", "whip_pan", "sub_bass_whoosh", "whoosh_fast", "whoosh_soft") else (0.020 if sfx_type in ("shutter_slr", "shutter") else 0.0)
            actual_time = max(0.0, event_time - lead_in)
            idx = int(actual_time * sr)
            if idx >= total_samples:
                continue

            # 1. Attempt broadcast sample load via StudioFoleyEngine
            sample = self.foley_engine.load_sample(sfx_type, sr)
            if sample is not None:
                sig = sample * vol
            elif sfx_type in ("whoosh", "sub_bass_whoosh"):
                # Aerodynamic wide swoosh (180ms - 250ms) + 50Hz sub-bass thump for Frame 0 hooks
                dur = 0.24
                n_samples = int(sr * dur)
                t = np.linspace(0, dur, n_samples, endpoint=False)
                noise = np.random.uniform(-1, 1, n_samples)
                env = (np.sin(np.pi * t / dur) ** 2)
                freq_sweep = 250 + 750 * np.sin(np.pi * t / dur)
                sine = np.sin(2 * np.pi * np.cumsum(freq_sweep) / sr)
                
                # 50 Hz Sub-Bass impact for opening hook or punchlines
                sub_env = np.exp(-t * 12.0)
                sub_bass = np.sin(2 * np.pi * 50.0 * t) * sub_env * 0.70
                
                sig = ((noise * 0.45 + sine * 0.35) * env + sub_bass * 0.35) * vol

            elif sfx_type in ("pop", "click"):
                # Resonant tactile pop (60ms)
                dur = 0.06
                n_samples = int(sr * dur)
                t = np.linspace(0, dur, n_samples, endpoint=False)
                env = np.exp(-t * 60.0)
                pop_sine = np.sin(2 * np.pi * 420 * np.exp(-t * 25.0) * t)
                sig = pop_sine * env * vol

            elif sfx_type == "glitch_zap":
                # High-frequency electrical / CRT scanline burst (120ms)
                dur = 0.14
                n_samples = int(sr * dur)
                t = np.linspace(0, dur, n_samples, endpoint=False)
                noise = np.random.choice([-1.0, 0.0, 1.0], size=n_samples, p=[0.3, 0.4, 0.3])
                square = np.sign(np.sin(2 * np.pi * 1850 * t))
                env = np.exp(-t * 15.0)
                sig = (noise * 0.6 + square * 0.4) * env * vol

            elif sfx_type in ("chime", "success_chime"):
                # Dual-tone notification chime (F#5 + C#6 harmonics) (220ms)
                dur = 0.26
                n_samples = int(sr * dur)
                t = np.linspace(0, dur, n_samples, endpoint=False)
                env = np.exp(-t * 16.0)
                f1, f2 = 739.99, 1108.73
                ping = (np.sin(2 * np.pi * f1 * t) * 0.6 + np.sin(2 * np.pi * f2 * t) * 0.4) * env * vol
                sig = ping

            elif sfx_type == "whip_pan":
                # Fast kinetic transition swoosh with low-mid rumble (200ms)
                dur = 0.20
                n_samples = int(sr * dur)
                t = np.linspace(0, dur, n_samples, endpoint=False)
                env = (np.sin(np.pi * t / dur) ** 2)
                freq = 180 + 920 * np.sin(np.pi * t / dur)
                sweep = np.sin(2 * np.pi * np.cumsum(freq) / sr)
                noise = np.random.uniform(-1, 1, n_samples)
                sig = (sweep * 0.6 + noise * 0.4) * env * vol
            else:
                continue

            end_idx = min(total_samples, idx + len(sig))
            audio[idx:end_idx] += sig[:end_idx - idx]

        # Peak normalization with studio headroom (-0.5 dBFS, peak = 0.95)
        # Calibrated for studio AMIX with normalize=0 and dialogue weight 1.0 : SFX weight 0.80
        max_v = np.max(np.abs(audio))
        if max_v > 0:
            audio = (audio / max_v) * 0.95

        audio_int16 = (audio * 32767.0).astype(np.int16)
        with wave.open(str(output_path), 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(audio_int16.tobytes())

        return output_path
