#!/usr/bin/env python3
"""
video-script-architect (v1.2.0): Autonomous High-Converting Viral Video Script Generator & Hook Copy Linter.
Specialized for Short-Form Creators, SaaS, Marketing Education, and Hook Breakdowns.
Employs the 8-Step Cascading Value-Loop Architecture, The 10 Attention Psychology Principles (@thebranding.ai),
and the 7 Battle-Tested Hook & Copy Quality Laws (Zero-Jargon First-2s, Preemptive Truth, Desire-Anchored CTA,
18-20w Clip Word-Budget Parity, Semantic Loop Grammar).
"""

import os
import re
import sys
import json
import argparse
from datetime import datetime
from pathlib import Path

ORCH_SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "video-create-orchestrator" / "scripts"
if str(ORCH_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(ORCH_SCRIPTS_DIR))

from edit_style_registry import get_edit_style_profile, normalize_edit_style, parse_edit_style_arg
from self_learning import (
    lint_and_sanitize_flow_dialogue,
    load_calibrated_weights,
    load_guardrails,
)

# Built-in archetype blueprints tailored for viral topics
ARCHETYPE_HOOKS = {
    "barrier_removal": {
        "name": "Sıfır Jargon Maliyet & Sürtünme Bariyeri Kaldırıcı (Zero-Jargon Barrier Removal)",
        "p1_hook": "Tek kuruş ekstra para harcamadan, kamera açmadan kendi {topic} sistemini kurabilirsin!",
        "p1_cue": "[Kadraj: 1.24x->1.03x Dinamik Açılış | Metrik: $0 Ekstra | SFX: 00:00 sessiz loop açılışı]"
    },
    "time_compression": {
        "name": "Zaman Sıkıştırmalı Otorite Kancası (Authority / Time-Compression)",
        "p1_hook": "Bunu öğrenmem tam {years} yılımı aldı ama sana {seconds} saniyede öğreteceğim!",
        "p1_cue": "[Kadraj: 1.18x Punch-In | Rozet: ⚡ OTORİTE KANCASI | SFX: -50ms whoosh + pop]"
    },
    "excuse_busting": {
        "name": "Önleyici Savunma Kırıcı Kanca (Excuse-Busting)",
        "p1_hook": "Bana {topic} yapmanın çok zor veya pahalı olduğunu sakın söylemeyin!",
        "p1_cue": "[Kadraj: 1.18x Punch-In | Rozet: ⚠️ SAVUNMA KIRICI | SFX: -50ms whoosh + pop]"
    },
    "controversial": {
        "name": "Ezber Bozan Mit Yıkımı (Pattern Interrupt / Contrarian)",
        "p1_hook": "{topic} hakkında herkesin doğru bildiği bu taktik aslında tüm sonucunu öldürüyor!",
        "p1_cue": "[Kadraj: 1.18x Smash Zoom | Rozet: 🛑 EZBER BOZAN MİT | SFX: glitch_zap]"
    },
    "paradox_question": {
        "name": "Ultra-Spesifik Çelişki Kancası (Curiosity Paradox)",
        "p1_hook": "Hem {topic} konusunda başarılı olup hem de bu hatadan 10 günde kurtulmak mümkün mü?",
        "p1_cue": "[Kadraj: 1.18x Punch-In | Rozet: ❓ BİLİŞSEL ÇELİŞKİ | SFX: clean_snap]"
    },
    "generational_gap": {
        "name": "Kültürel / Bilgi Boşluğu Kancası (Generational Gap)",
        "p1_hook": "Zamanında sana {topic} hakkında öğretilmesi gereken şey tam olarak buydu!",
        "p1_cue": "[Kadraj: 1.18x Punch-In | Rozet: 🔑 GİZLİ BİLGİ | SFX: tactile_pop]"
    },
    "identity_first": {
        "name": "Hedef Persona & Kimlik Çıpası (Identity-First Anchor)",
        "p1_hook": "Eğer {identity} biriysen, bunu kesin dinle!",
        "p1_cue": "[Odak Sütunu: Üst-Orta Kanıt + 'Tam Senin İçin 🎯' Başlık | SFX: hook_sub_hit + neffex_free_me]"
    },
    "stop_do_instead": {
        "name": "Dur + Yerine Bunu Yap (280M+ Şablon #2)",
        "p1_hook": "{topic} için eski yöntemi bırak, yerine bunu yap!",
        "p1_cue": "[Odak Sütunu: Kırmızı X vs Yeşil Çözüm Üst-Orta + 'Bunu Bırak ❌' Başlık | SFX: hook_sub_hit + tonal_riser_short]"
    },
    "doing_it_wrong": {
        "name": "Yanlış Yapıyorsun Kancası (280M+ Şablon #4)",
        "p1_hook": "{topic} işini başından beri yanlış yapıyorsun!",
        "p1_cue": "[Odak Sütunu: Çöken Grafik Üst-Orta + 'Yanlış Yapıyorsun 🛑' Başlık | SFX: hook_sub_hit + mystery_suspense]"
    },
    "industry_secret": {
        "name": "Sektör Sırrı İfşası (280M+ Şablon #9)",
        "p1_hook": "Ajanslar bu {topic} sırrını açığa çıkardığım için benden nefret edecek!",
        "p1_cue": "[Odak Sütunu: Canlı Ekran Kanıtı Üst-Orta + 'Sektör Sırrı 🤫' Başlık | SFX: hook_sub_hit + mystery_suspense]"
    },
    "illegal_to_know": {
        "name": "Haksız Avantaj / Yasak Hissi (280M+ Şablon #10)",
        "p1_hook": "Bilmesi neredeyse haksız avantaj sayılan 3 {topic} taktiği!",
        "p1_cue": "[Odak Sütunu: 3 Kart Önizleme Üst-Orta + 'Haksız Avantaj ⚡' Başlık | SFX: hook_sub_hit + neffex_free_me]"
    },
    "negative_hook": {
        "name": "Negatif İtiraz Kırıcı (Hooksvault 1.8M+)",
        "p1_hook": "Sakın bana {topic} için kamera veya ekip lazım deme!",
        "p1_cue": "[Odak Sütunu: 0 Çekim Kanıtı Üst-Orta + 'Sakın Bunu Deme 🛑' Başlık | SFX: hook_sub_hit + neffex_free_me]"
    }
}

# Patterns that kill first-2s mass scroll-stop OR trigger AI voice mispronunciation at Frame 0
FIRST_2S_JARGON_PATTERNS = [
    (r"(?:^|\s)/[a-z0-9][a-z0-9_-]{2,}", "slash_command"),
    (r"\b(?:api|cli|sdk|json|yaml|mcp|ssh|sql|ffmpeg|pytest|git|npm|pip)\b", "dev_acronym_or_tool"),
    (r"\b(?:repo|repoyu|reponun|github|localhost|endpoint|webhook|pipeline|script|terminal)\b", "developer_jargon"),
    (r"https?://\S+", "raw_url"),
]

MECHANISM_CTA_WORDS = {"REPO", "FLOW", "CLI", "API", "JSON", "GIT", "SDK", "SCRIPT", "MCP", "CODE", "GITHUB"}

TECH_CALQUE_PATTERNS = [
    (r"kodlar[ıi]\s+(?:bugün\s+)?bedava\s+a[çc]t[ıi]m", "Use natural Turkish 'bedava yayınladım' instead of calque 'bedava açtım'."),
    (r"kurulum\s+komutunu\s+[çc]al[ıi][şs]t[ıi]r", "High perceived technical friction — describe the effortless user action instead of running setup commands."),
]

# Policy-safe comment CTA learned in Video 46 (#61): "aşağıya <X> yazman yeterli" instead of "yoruma <X> yaz".
COMMENT_BELOW_CTA_PATTERN = re.compile(
    r"\başağıya\s+['\"]?([A-Za-zÇĞİÖŞÜçğıöşü0-9_-]{2,15})[^.!?\n]{0,40}?\byaz",
    re.IGNORECASE,
)

LOOP_BRIDGE_PATTERN = re.compile(
    r"(?:böylece|bu\s+sayede|çünkü|işte\s+bu\s+yüzden|peki\s+nasıl\s+mı|peki\s+neden\s+mi)\s*(?:--|\.\.\.)?\s*$",
    re.IGNORECASE,
)

_DIRECT_ADDRESS_RE = re.compile(
    r"(?:şimdi\s+bak|bak\s+şuna|buraya\s+kadar|sence\b|dikkat\s+et|hangisi|duydun\s+mu|yoruma\b|senin\b|sana\b|look\s+at|which\s+one|listen\b)",
    re.IGNORECASE,
)


def _classify_delivery_beat(text: str, idx: int, total: int) -> str:
    """Assigns a deterministic interactive performance cue for a spoken beat/part."""
    low = (text or "").lower()
    if idx == total and (LOOP_BRIDGE_PATTERN.search(text.strip()) or "yoruma" in low or "comment" in low):
        return "warm_open_palm_invite_then_rising_loop_settle"
    if ":" in text and any(k in low for k in ("şimdi bak", "bak", "adım", "kural", "sıfırdan", "look")):
        return "colon_micro_pause_finger_hold_then_two_hand_build"
    if "?" in text or any(k in low for k in ("sence", "yoksa", "hangisi", "which")):
        return "direct_eye_question_then_two_palm_weighing_contrast"
    if idx == 1:
        return "fast_reject_hand_beat_then_confident_emphasis"
    return "steady_eye_lock_beat_then_open_hand_emphasis"


def detect_interactive_prosody(parts: list) -> dict:
    """Audits whole-speech conversational prosody (pauses, direct address, question/contrast marks) across parts."""
    clean_parts = [str(p or "").strip() for p in parts if str(p or "").strip()]
    total = len(clean_parts)
    if not total:
        return {"score": 0, "direct_address_hits": 0, "pause_markers": 0, "question_or_contrast_marks": 0, "part_beats": []}

    pause_markers = 0
    q_or_ex_marks = 0
    direct_hits = 0
    part_beats = []
    for idx, p in enumerate(clean_parts, 1):
        pauses = len(re.findall(r"[:;—]|\.\.\.", p))
        qex = len(re.findall(r"[?!]", p))
        dir_m = len(_DIRECT_ADDRESS_RE.findall(p))
        pause_markers += pauses
        q_or_ex_marks += qex
        direct_hits += dir_m
        part_beats.append({
            "part": idx,
            "delivery_cue": _classify_delivery_beat(p, idx, total),
            "pause_markers": pauses,
            "question_or_contrast_marks": qex,
            "direct_address_hits": dir_m,
        })

    # Calibrated 0..100 score rewarding multi-part rhythmic variety across all parts
    active_parts = sum(1 for b in part_beats if (b["pause_markers"] + b["question_or_contrast_marks"] + b["direct_address_hits"]) > 0)
    coverage = active_parts / max(1, total)
    raw_pts = min(40, int(round(coverage * 40))) + min(25, pause_markers * 12) + min(20, q_or_ex_marks * 10) + min(15, direct_hits * 8)
    return {
        "score": max(0, min(100, raw_pts)),
        "direct_address_hits": direct_hits,
        "pause_markers": pause_markers,
        "question_or_contrast_marks": q_or_ex_marks,
        "active_parts_ratio": round(coverage, 2),
        "part_beats": part_beats,
    }


def audit_script_copy(
    script_text: str,
    max_words_per_part: int = 21,
    closing_mode: str = "loop",
    clip_mode: str = "auto",
) -> dict:
    """Audits a 1-to-N-part viral script against the Hook & Copy Quality Laws + guardrails.json."""
    raw = (script_text or "").strip()
    if not raw:
        return {"passed": False, "score": 0, "warnings": ["Empty script provided."], "parts": []}

    gr = load_guardrails()
    sc = gr.get("script_copy", {})
    if max_words_per_part == 21 and sc.get("max_words_per_part"):
        max_words_per_part = int(sc["max_words_per_part"])

    # Merge built-in + guardrails.json patterns (deduplicated)
    jargon_patterns = list(FIRST_2S_JARGON_PATTERNS)
    seen_jargon = {p for p, _ in jargon_patterns}
    for rule in sc.get("first_2s_jargon_patterns", []):
        pat = rule.get("pattern", "")
        if pat and pat not in seen_jargon:
            jargon_patterns.append((pat, rule.get("label", "custom_jargon")))
            seen_jargon.add(pat)

    mech_cta_words = set(MECHANISM_CTA_WORDS) | {str(w).upper() for w in sc.get("mechanism_cta_words", [])}

    calque_patterns = list(TECH_CALQUE_PATTERNS)
    seen_calque = {p for p, _ in calque_patterns}
    for rule in sc.get("tech_calque_patterns", []):
        pat = rule.get("pattern", "")
        if pat and pat not in seen_calque:
            calque_patterns.append((pat, rule.get("message") or rule.get("reason") or "Avoid unnatural tech calque."))
            seen_calque.add(pat)

    # Detect explicit Part lines (e.g. "Part 1: ..." or paragraph splits)
    part_matches = re.findall(r"(?:^|\n)\s*Part\s*\d+[^\n:]*:\s*(.+)", raw, flags=re.IGNORECASE)
    if part_matches:
        parts = [p.strip().strip('"').strip("'") for p in part_matches if p.strip()]
    else:
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", raw) if p.strip()]
        parts = paragraphs if len(paragraphs) > 1 else [raw]

    warnings = []
    score = 100

    # Law 1: First-2s (first 8 words of Part 1) Zero-Jargon Guard
    p1_words = re.findall(r"\S+", parts[0])
    window_n = int(sc.get("first_2s_window_words", 8))
    opening_window = " ".join(p1_words[:window_n])
    jargon_hits = []
    for pat, label in jargon_patterns:
        try:
            for m in re.finditer(pat, opening_window, flags=re.IGNORECASE):
                jargon_hits.append({"token": m.group(0).strip(), "type": label})
        except re.error:
            continue
    if jargon_hits:
        score -= 25
        tokens = ", ".join(h["token"] for h in jargon_hits)
        warnings.append(
            f"[Law 1 - First-2s Jargon] Opening {window_n} words contain technical jargon/commands ({tokens}). "
            "Lead with universal outcome + barrier removal and move tool names to Part 2-4."
        )

    # Law 2: Preemptive Truth Check (claims absolute zero cost while mentioning a paid plan later)
    full_text = " ".join(parts)
    mentions_paid_sub = bool(re.search(r"\b(?:gemini\s+pro|chatgpt\s+plus|claude\s+pro|pro\s+abonelik)\b", full_text, re.IGNORECASE))
    has_absolute_free = bool(re.search(r"\b(?:sıfır\s+tl|hiç\s+para\s+ödemeden|tamamen\s+ücretsiz)\b", parts[0], re.IGNORECASE))
    has_ekstra_qualifier = bool(re.search(r"\b(?:ekstra\s+para|ek\s+bütçe|ek\s+ücret|ek\s+maliyet)\b", parts[0], re.IGNORECASE))
    if mentions_paid_sub and has_absolute_free and not has_ekstra_qualifier:
        score -= 10
        warnings.append(
            "[Law 2 - Preemptive Truth] Part 1 claims absolute zero cost while a paid subscription is mentioned later. "
            "Qualify Part 1 with 'ekstra para harcamadan' to preempt skeptical comments."
        )

    # Law 3: Natural Spoken Language / Tech Calque Check
    for pat, msg in calque_patterns:
        try:
            if re.search(pat, full_text, flags=re.IGNORECASE):
                score -= 8
                warnings.append(f"[Law 3 - Natural Speech] {msg}")
        except re.error:
            continue

    # Law 4: Desire-Anchored CTA Keyword Check
    # Comment-keyword CTA: "yorumlara X yaz" or the Flow policy-safe form "aşağıya X yazman yeterli" (#61).
    cta_match = (
        re.search(r"(?:yoruma|yorumlara|comment)\s+['\"]?([A-Za-zÇĞİÖŞÜçğıöşü0-9_-]{2,15})['\"]?", full_text, flags=re.IGNORECASE)
        or COMMENT_BELOW_CTA_PATTERN.search(full_text)
    )
    cta_keyword = cta_match.group(1).upper() if cta_match else None
    if cta_keyword and cta_keyword in mech_cta_words:
        score -= 12
        warnings.append(
            f"[Law 4 - Mechanism CTA] CTA keyword '{cta_keyword}' is a developer/tool mechanism word. "
            "Switch to a short Desire-Word matching what the viewer wants (e.g., REELS, SİSTEM, FORMÜL)."
        )

    # Law 5: Per-Part Word Budget Parity (18-20 words target for 8.04s Omni clips; relaxed for real_camera single takes)
    part_stats = []
    is_real_camera = (clip_mode == "real_camera")
    for idx, p in enumerate(parts, 1):
        wc = len(re.findall(r"\S+", p))
        if is_real_camera:
            status = "REAL_CAMERA_CONTINUOUS" if wc > max_words_per_part else "OPTIMAL"
        else:
            status = "OPTIMAL" if 16 <= wc <= 20 else ("TIGHT_OK" if wc == max_words_per_part else ("TOO_LONG" if wc > max_words_per_part else "SHORT"))
        part_stats.append({"part": idx, "word_count": wc, "status": status})
        if wc > max_words_per_part and not is_real_camera:
            score -= 10
            warnings.append(
                f"[Law 5 - Word Budget] Part {idx} has {wc} words (hard max {max_words_per_part} for 8.04s Omni 1.2 Flash clips). Trim to 18-20 words."
            )

    # Law 7: Infinite Loop Bridge Presence (mandatory for 'loop' mode; advisory when 'clean_cta' has explicit CTA)
    has_loop_bridge = bool(LOOP_BRIDGE_PATTERN.search(parts[-1].strip()))
    has_explicit_cta = bool(
        cta_match
        or COMMENT_BELOW_CTA_PATTERN.search(parts[-1])
        or re.search(
            r"\b(?:takip\s+et|kaydet|yorum|profil|follow|subscribe|comment|link|dm)\b",
            parts[-1],
            re.IGNORECASE,
        )
    )
    if not has_loop_bridge:
        if closing_mode == "clean_cta" and has_explicit_cta:
            pass
        else:
            score -= 8
            warnings.append(
                "[Law 7 - Loop Bridge] Final part does not end with a suspended loop bridge ('Böylece--', 'Çünkü--', 'Peki nasıl mı?--')."
            )

    # Law 8: Advisory Early Post-Hook Curiosity Escalation & Mid-Roll Engagement Interrupt (v1.3 watch-time booster)
    early_window = " ".join(parts[:2]) if len(parts) > 1 else parts[0]
    has_post_hook_curiosity = bool(re.search(
        r"(?:asıl\s+(?:sürpriz|olay|güzel\s+kısım)|devreye\s+giriyor|yarın\s+sabah|sabah\s+(?:saat\s+)?\d+|the\s+real\s+(?:magic|surprise)|kicks\s+in\s+at)",
        early_window,
        re.IGNORECASE,
    ))
    has_midroll_engagement = bool(re.search(
        r"(?:buraya\s+kadar\s+geldiysen|videoyu\s+beğenmişsindir|tekrar\s+izle|if\s+you\s+made\s+it\s+this\s+far)",
        full_text,
        re.IGNORECASE,
    ))
    advisory_tips = []
    if not has_post_hook_curiosity:
        advisory_tips.append(
            "[Law 8 - Post-Hook Curiosity] Consider adding a 2-5s curiosity open-loop right after the hook (e.g. 'Üstelik asıl sürpriz...') to prevent 3s drop-offs."
        )
    if not has_midroll_engagement:
        advisory_tips.append(
            "[Law 8 - Mid-Roll Engagement] Consider a friendly mid-video engagement cue (e.g. 'Buraya kadar geldiysen videoyu beğenmişsindir bile!') + interactive visual density for re-watches."
        )

    # Law 10: First-clause verbal hook compression (<= 12 words so core trigger lands within <= 2.2s)
    first_para_clean = re.sub(r"\s+", " ", parts[0]).strip()
    first_sentence = re.split(r"[.!?;—]", first_para_clean, maxsplit=1)[0].strip()
    first_sent_words = len(re.findall(r"\S+", first_sentence))
    if first_sent_words > 12:
        score -= 6
        warnings.append(
            f"[Law 10 - Slow Verbal Hook] Opening sentence has {first_sent_words} words ('{first_sentence[:60]}...'). "
            "Compress the core question/shock to <= 11 words (<= 2.2s) to cut >50% Instagram skip rate."
        )

    # Law 11: Sawtooth Re-Hook Cadence (bilingual EN/TR curiosity resets across multi-part scripts)
    rehook_hits = re.findall(
        r"(?:ama\s+(?:asıl|bir\s+şey|dur)|üstelik|peki\s+(?:nasıl|neden|çözüm|ne)|asıl\s+(?:sürpriz|olay|tuzak|fark)|bekle|şimdi\s+bak|ikinci\s+kural|üçüncü|istersen|bir\s+de\s+şu|bunun\s+yerine|işte\s+tam\s+burada|tekrar\s+tekrar|zıtlık|aslında\s+(?:sıfırdan|tam\s+tersi)|but\s+(?:here|wait|on\s+social|instead)|instead\b|here'?s\s+(?:the\s+catch|the\s+secret|why)|then[,\s]+very\s+soon|boom\b|over\s+and\s+over|number\s+(?:two|three))",
        full_text,
        re.IGNORECASE,
    )
    rehook_count = len(rehook_hits)
    if len(parts) >= 3 and rehook_count < 2:
        advisory_tips.append(
            f"[Law 11 - Sawtooth Re-Hooks] Only {rehook_count} mid-video re-hook transition(s) detected across {len(parts)} parts. "
            "Inject a fresh curiosity trigger every 4-7s (20 Re-Hook Playbook)."
        )

    # Flow Guardrails advisory notes (phonetic/hallucination/policy preview)
    _, flow_notes, flow_findings = lint_and_sanitize_flow_dialogue(full_text, apply_safe_rewrites=False, guardrails=gr)

    # Law 13: Whole-Speech Interactive Prosody audit (non-blocking advisory when multi-part script lacks rhythm cues)
    prosody_audit = detect_interactive_prosody(parts)
    if len(parts) >= 2 and prosody_audit["score"] < 40:
        advisory_tips.append(
            "[Law 13 - Interactive Prosody] Script reads flat without direct-address pauses or vocal inflections. "
            "Add conversational break cues (':', '—', 'Şimdi bak:', 'Sence A mı, yoksa B mi?') across parts for face-to-face delivery."
        )

    score = max(0, min(100, score))
    return {
        "passed": len(warnings) == 0,
        "score": score,
        "first_2s_window": opening_window,
        "first_sentence_words": first_sent_words,
        "first_2s_jargon_hits": jargon_hits,
        "cta_keyword": cta_keyword,
        "has_loop_bridge": has_loop_bridge,
        "has_post_hook_curiosity": has_post_hook_curiosity,
        "has_midroll_engagement": has_midroll_engagement,
        "rehook_count": rehook_count,
        "prosody_audit": prosody_audit,
        "parts": part_stats,
        "warnings": warnings,
        "advisory_tips": advisory_tips,
        "flow_guardrail_notes": flow_notes,
        "flow_guardrail_findings": flow_findings,
    }

def _fmt_ts(sec: float) -> str:
    """Formats seconds as MM:SS or MM:SS.d matching Cascading Value-Loop timeline labels."""
    s = max(0.0, round(float(sec), 1))
    mins = int(s // 60)
    rem = round(s - mins * 60, 1)
    if abs(rem - round(rem)) < 1e-6 and s == 0.0:
        return f"{mins:02d}:00"
    return f"{mins:02d}:{rem:04.1f}"


def _load_blueprint_for_script(blueprint_path: str) -> dict:
    """Loads optional blueprint.json metadata (duration, WPM, visual_dna, narrative_arc) for script pacing & style inheritance."""
    if not blueprint_path:
        return {}
    p = Path(blueprint_path)
    if not p.exists():
        raise FileNotFoundError(f"Blueprint JSON bulunamadı: {p}")
    bp = json.loads(p.read_text(encoding="utf-8"))
    meta = bp.get("metadata", {}) if isinstance(bp.get("metadata"), dict) else {}
    cloning = bp.get("cloning_template", {}) if isinstance(bp.get("cloning_template"), dict) else {}
    kpi = bp.get("kpi_metrics", {}) if isinstance(bp.get("kpi_metrics"), dict) else {}
    vdna = bp.get("visual_dna", {}) if isinstance(bp.get("visual_dna"), dict) else {}
    narc = bp.get("narrative_arc_analysis", {}) if isinstance(bp.get("narrative_arc_analysis"), dict) else {}

    target_dur = cloning.get("target_duration_sec") or meta.get("duration")
    avg_shot = kpi.get("avg_shot_duration_sec")

    detected_style = ""
    if vdna.get("status") == "ANALYZED":
        matched = (vdna.get("matched_style") or "").strip()
        conf = int(vdna.get("match_confidence") or 0)
        is_novel = bool(vdna.get("is_novel_format", False))
        if matched and matched != "none":
            if matched == "threejs_diorama" and conf >= 70:
                detected_style = matched
            elif not is_novel and conf >= 75:
                detected_style = matched
    if not detected_style and isinstance(avg_shot, (int, float)) and avg_shot <= 1.85:
        detected_style = "hybrid_talking_head_motion"

    cand_slug = str((vdna.get("novel_style_candidate") or {}).get("slug", "")).strip()
    recommended_preset = None
    if cand_slug in ("story_arc_dark_split", "split_graphic_talking_head") or vdna.get("visual_medium") == "mixed_hybrid" and vdna.get("has_screen_ui_overlay") and not vdna.get("has_diegetic_screen"):
        recommended_preset = "split_graphic_talking_head"

    return {
        "source_blueprint": str(p),
        "target_duration_sec": int(round(float(target_dur))) if isinstance(target_dur, (int, float)) and target_dur > 0 else None,
        "avg_shot_duration_sec": avg_shot,
        "detected_edit_style": detected_style,
        "arc_pattern": narc.get("arc_pattern"),
        "recommended_visual_preset": recommended_preset,
        "recommended_source_mode": cloning.get("recommended_source_mode"),
        "recommended_ai_parts": cloning.get("recommended_ai_parts"),
        "visual_dna": vdna,
    }


def _build_modern_story_arc_blocks(
    *,
    topic: str,
    hook_text: str,
    target_duration: int,
    cta_keyword: str,
    loop_mode: str,
    closing_mode: str,
    identity_target: str | None,
    proof_anchor: str | None,
    novelty_interrupt: str | None,
    series_episode: str | None,
    curiosity_tease: str | None,
) -> list[dict]:
    """
    Generates a Modern Story Arc production timeline (70/100 Instant Context Hook -> 90/100 First Contrarian Spike
    -> alternating Sawtooth Peak/Release re-hook cycles -> Payoff & single-word CTA in final ~20%).
    Calibrated to ~150 WPM across 45-90s runtimes.
    """
    dur = max(35, float(target_duration))
    first_hook_clause = re.split(r"[.!?;—]", re.sub(r"\s+", " ", hook_text).strip(), maxsplit=1)[0].strip()
    if len(first_hook_clause.split()) > 12:
        first_hook_clause = " ".join(first_hook_clause.split()[:11]).rstrip(",;:")
    if first_hook_clause and not first_hook_clause.endswith((".", "!", "?")):
        first_hook_clause += "."

    tease = curiosity_tease.strip() if curiosity_tease else "Üstelik asıl sürpriz birazdan devreye giriyor!"
    contrast_note = novelty_interrupt.strip() if novelty_interrupt else "Eski uzun girişler izleyiciyi ilk beş saniyede kaybettirir."
    proof_note = f"({proof_anchor}) " if proof_anchor else ""

    n_cycles = 2 if dur < 60 else (3 if dur < 92 else 4)

    cycle_templates = [
        (
            f"Peki nasıl mı? {contrast_note} Bunun yerine doğrudan ilk dört saniyede 70 üzerinden 70 bağlam kur.",
            f"Şimdi nefes al: izleyici konuyu anladıysa dikkati korumak için somut ilk adımı göster ve görseli böl.",
            "Split Graphic: Eğri 70->90 Spike",
            "A-Roll Tam Ekran: Konuşmacı Vurgusu",
        ),
        (
            f"Ama asıl fark tam burada başlıyor: beşinci saniyeden sonra sert bir zıtlıkla nabzı 90'a fırlat {proof_note}ve şaşırt.",
            "Ardından kısa bir nefes payı ver. Yoğun bilgi sonrasında 10 saniyelik rahatlama bloğu yorgunluğu sıfırlar.",
            "Split Graphic: Zıtlık / Şok Verisi",
            "A-Roll Tam Ekran: Doğal Jest & Release",
        ),
        (
            "İşte kritik kırılma noktası: izleyici tam sıkılacakken üçüncü bir karşı argüman açıp yeniden merak kur.",
            "Üstelik her inişten sonra gelen yeni görsel şema tekrar tekrar dopamin tetikler, çıkış oranını %35 altında tutar.",
            "Split Graphic: Sawtooth Testere Dişi",
            "A-Roll + Özet Tablo: Mini Release",
        ),
        (
            "Son zirvede büyük resmi birleştir: tek seferlik final yerine küçük dorukları art arda diz.",
            "Böylece izleyici tek bir saniye bile ekrandan kopmadan videonun son yüzde 20'lik finaline taşınır.",
            "Split Graphic: Final Peak + Renkli Çizgi",
            "A-Roll Tam Ekran: Yakın Plan Geçiş",
        ),
    ]

    if loop_mode == "profile_binge":
        cta_base = "Bu yapının tüm şablonunu profildeki sabitlenen 2. videoda açtım. Hemen profile gir."
    elif loop_mode == "series_chain" and series_episode:
        cta_base = "Bu serinin sonraki bölümünde görsel kurgu detaylarını parçalayacağız. Takipte kal."
    else:
        cta_base = f"{topic} sistemini adım adım uygulamak için yorumlara '{cta_keyword.upper()}' yaz, rehberi hemen DM'den göndereyim."

    if closing_mode == "clean_cta":
        cta_dialogue = cta_base
        cta_phase = "Clean Desire-Word CTA (Non-Loop)"
    else:
        cta_dialogue = cta_base.rstrip(".") + ". Peki nasıl mı?--"
        cta_phase = "CTA & 10 Loops / Flywheel"

    raw_stages = [
        {
            "phase": "01 Context Start (70/100 Hook)",
            "weight": 0.08,
            "dialogue": f"{first_hook_clause} İnsanların {topic} videolarında saniyeler içinde çıkmasının tek sebebi yanlış kurgu eğrisi.",
            "visual_cue": "[Kadraj: Üst %68 Koyu Split Grafik + Alt Konuşmacı | Grafik: 70/100 Başlangıç Çizgisi | SFX: sub_hit]",
            "framing": "1.05x Split Graphic Bottom",
            "card_overlay": "story_arc_start_70",
            "sfx": "whoosh_pop",
            "psychology": "01 Rapid Context (70/100 Start)" + (f" + 07 Identity ({identity_target})" if identity_target else ""),
        },
        {
            "phase": "02 First Spike (90/100 Contrast)",
            "weight": 0.14,
            "dialogue": f"Okulda öğrendiğimiz klasik beş perdelik eğri sosyal medyada çalışmıyor. {tease} İlk beş saniyede 90'a sıçramalısın.",
            "visual_cue": "[Kadraj: Üst Grafik Klasik vs Modern Karşılaştırma + Alt Konuşmacı | Rozet: 90/100 İLK ZİRVE | SFX: clean_snap]",
            "framing": "1.12x Punch-In",
            "card_overlay": "story_arc_first_peak_90",
            "sfx": "clean_snap",
            "psychology": "04 Contrast Spike (70 -> 90/100)",
        },
    ]

    cycle_total_weight = 0.58
    per_block_weight = cycle_total_weight / (n_cycles * 2)
    for c_idx in range(n_cycles):
        p_txt, r_txt, p_layer, r_layer = cycle_templates[c_idx % len(cycle_templates)]
        raw_stages.append({
            "phase": f"03.{c_idx + 1} Sawtooth Peak #{c_idx + 2} (90/100 Re-Hook)",
            "weight": per_block_weight,
            "dialogue": p_txt,
            "visual_cue": f"[{p_layer} | Alt Konuşmacı Kutusu | Grafik: Doruk Noktası #{c_idx + 2} | SFX: whoosh_pop]",
            "framing": "1.15x Split Graphic Spike",
            "card_overlay": f"sawtooth_peak_{c_idx + 2}",
            "sfx": "whoosh_pop",
            "psychology": f"06 Novelty + Re-Hook Cadence (Peak #{c_idx + 2})",
        })
        raw_stages.append({
            "phase": f"04.{c_idx + 1} Tension Release #{c_idx + 1} (60/100 Reset)",
            "weight": per_block_weight,
            "dialogue": r_txt,
            "visual_cue": f"[{r_layer} | Alt Konuşmacı Kutusu / Tam Ekran Kesme | SFX: sub_click]",
            "framing": "1.00x Wide Breathing",
            "card_overlay": f"sawtooth_release_{c_idx + 1}",
            "sfx": "sub_click",
            "psychology": "04 Cognitive Release & Micro-Payoff",
        })

    raw_stages.extend([
        {
            "phase": "05 Final Payoff (Core Thesis)",
            "weight": 0.11,
            "dialogue": f"İşte modern anlatımın bütün sırrı bu: doruğu ortada değil, video boyunca üst üste küçük zirvelerle kur. {topic} böyle tutar.",
            "visual_cue": "[Kadraj: 1.00x Tam Ekran Konuşmacı + Alt Sarı/Gri İlerleme Çubuğu | SFX: success_chime]",
            "framing": "1.08x Fullscreen Warm",
            "card_overlay": "story_arc_payoff",
            "sfx": "success_chime",
            "psychology": "05 Final Payoff (Value-First %80 Completion)",
        },
        {
            "phase": cta_phase,
            "weight": 0.09,
            "dialogue": cta_dialogue,
            "visual_cue": f"[Kadraj: 1.15x Samimi Yakın Plan | Rozet: YORUMA '{cta_keyword.upper()}' YAZ | SFX: cash_chime]",
            "framing": "1.15x Clean Close-Up",
            "card_overlay": f"cta_{loop_mode}_{closing_mode}",
            "sfx": "cash_chime",
            "psychology": f"Single-Word Desire CTA ({cta_keyword.upper()}) | Mode={closing_mode}",
        },
    ])

    cursor = 0.0
    blocks = []
    for idx, stg in enumerate(raw_stages, 1):
        span = round(dur * stg["weight"], 1)
        end_t = float(target_duration) if idx == len(raw_stages) else min(float(target_duration), round(cursor + span, 1))
        blocks.append({
            "step": idx,
            "phase": stg["phase"],
            "time_range": f"{_fmt_ts(cursor)} - {_fmt_ts(end_t)}",
            "seconds": [round(cursor, 1), round(end_t, 1)],
            "dialogue": stg["dialogue"],
            "visual_cue": stg["visual_cue"],
            "framing": stg["framing"],
            "card_overlay": stg["card_overlay"],
            "sfx": stg["sfx"],
            "psychology": stg["psychology"],
        })
        cursor = end_t
    return blocks


def generate_cascading_script(topic, niche, hook_type, cta_keyword, target_duration=30,
                              identity_target=None, proof_anchor=None, novelty_interrupt=None,
                              loop_mode="dm", series_episode=None, edit_style="auto",
                              curiosity_tease=None, blueprint_context=None,
                              arc_mode="auto", closing_mode="loop", clip_mode="auto",
                              visual_preset=None):
    bp_ctx = blueprint_context if isinstance(blueprint_context, dict) else {}
    cal = load_calibrated_weights()
    winners = cal.get("channel_winners", {}) or {}

    resolved_preset = visual_preset or bp_ctx.get("recommended_visual_preset")
    if not edit_style or edit_style == "auto":
        if bp_ctx.get("detected_edit_style"):
            edit_style = bp_ctx["detected_edit_style"]
        elif resolved_preset == "split_graphic_talking_head":
            edit_style = "hybrid_talking_head_motion"
    resolved_style = normalize_edit_style(edit_style)
    style_profile = get_edit_style_profile(resolved_style)
    resolved_clip_mode = clip_mode if clip_mode != "auto" else (bp_ctx.get("recommended_source_mode") or "auto")

    effective_arc_mode = arc_mode
    if effective_arc_mode == "auto":
        if (
            bp_ctx.get("arc_pattern") == "modern_story_arc"
            or resolved_preset == "split_graphic_talking_head"
            or int(target_duration or 30) >= 50
        ):
            effective_arc_mode = "modern_story_arc"
        else:
            effective_arc_mode = "cascading_8step"

    effective_hook_type = hook_type
    if effective_hook_type == "auto":
        top_hook = winners.get("top_hook_archetype") if cal.get("active") else None
        effective_hook_type = top_hook if top_hook in ARCHETYPE_HOOKS else "time_compression"
    hook_data = ARCHETYPE_HOOKS.get(effective_hook_type, ARCHETYPE_HOOKS["time_compression"])

    # 07 IDENTITY - Personalize opening hook if identity target provided
    if identity_target and effective_hook_type == "identity_first":
        hook_text = hook_data["p1_hook"].format(identity=identity_target)
    elif "{years}" in hook_data["p1_hook"]:
        hook_text = hook_data["p1_hook"].format(years="10", seconds="60")
    elif "{topic}" in hook_data["p1_hook"]:
        hook_text = hook_data["p1_hook"].format(topic=topic)
    else:
        hook_text = hook_data["p1_hook"]

    # 03 EXPECTATION - Episodic series tag prefix
    series_prefix = f"[{series_episode}] " if series_episode else ""
    if series_episode:
        hook_text = f"{series_prefix}{hook_text}"

    # Step 2: Promise + Early Post-Hook Curiosity Escalation (2-5s Law 8) + 08 Authority Proof
    tease_suffix = f" Üstelik {curiosity_tease}." if curiosity_tease else " Üstelik asıl sürpriz birazdan devreye giriyor!"
    if proof_anchor:
        promise_text = f"Eğer {topic} konusunda zirveye çıkmak istiyorsan, bu sistemi kopyala.{tease_suffix} İşte canlı sonuç!"
        promise_cue = f"[Kadraj: 1.00x Geniş | B-Roll: 0.8s Canlı Kanıt ({proof_anchor}) | Rozet: 🏆 KANITLANMIŞ VERİ | SFX: clean_snap]"
    elif identity_target and effective_hook_type != "identity_first":
        promise_text = f"Eğer {identity_target} biriysen ve {topic} konusunda zirveye çıkmak istiyorsan, bu 3 adımı kopyala!{tease_suffix}"
        promise_cue = "[Kadraj: 1.00x Geniş | Kart: 🎯 HEDEF PERSONA + 3 ADIM | SFX: clean_snap]"
    else:
        promise_text = f"Eğer {topic} konusunda zirveye çıkmak istiyorsan, bu 3 adımlı sistemi kopyala!{tease_suffix}"
        promise_cue = "[Kadraj: 1.00x Geniş | Kart: 3 AŞAMALI FORMÜL + ⚡ ERKEN MERAK | SFX: clean_snap]"

    # Pacing calibration based on target duration
    is_short = target_duration <= 35

    if is_short:
        if novelty_interrupt:
            v1_text = f"İlk kural: {novelty_interrupt}. Başparmağı durduran bu ezber bozan kırılmadır."
            v1_cue = "[Kadraj: 1.12x Hafif | Rozet: ⚡ PATTERN INTERRUPT | SFX: sub_click]"
        else:
            v1_text = "İlk kural: Başparmağı 800 milisaniyede durdurmak. Monoton akışı kır."
            v1_cue = "[Kadraj: 1.12x Hafif | Metrik: 800ms KRİTİK EŞİK | SFX: sub_click]"
        
        v2_text = "Şimdi bak: görsel imzanı korursan izleyici adını görmeden seni tanır."
        final_val_text = "Sence kopya kalıp mı, yoksa bu özgün imza stil mi? Enerjiyi koru."
    else:
        if novelty_interrupt:
            v1_text = f"İlk kural ezber bozmak: {novelty_interrupt} Başparmağı durduran şey sıradan tavsiyeler değil, bu beklenmedik kırılmadır."
            v1_cue = "[Kadraj: 1.12x Hafif | Rozet: ⚡ PATTERN INTERRUPT (KALIP BOZMA) | SFX: sub_click]"
        else:
            v1_text = "İlk kural: Başparmağı 800 milisaniyede durdurmak. İnsanlar videonu kaydırırken beyni otomatik pilottadır, önce o monotonluğu kır."
            v1_cue = "[Kadraj: 1.12x Hafif | Metrik: 800ms KRİTİK EŞİK | B-Roll: Hızlı ekran geçişi | SFX: sub_click]"
        
        v2_text = "Şimdi bak: izleyici ilk bilgiyi aldığında çıkacakken görsel imzanı ve ikinci değeri devreye sokup algıyı tazelemelisin."
        final_val_text = "Sence kopya akış mı, yoksa özgün döngü mü? Videonun sonunda enerjiyi düşürme ve cümleyi havada bırak."

    # Step 8: Loop Mode selection (03 Expectation & 10 Binge Loops)
    if closing_mode == "clean_cta":
        if loop_mode == "profile_binge":
            cta_text = "Bu formülün ikinci kritik ayağını profildeki sabitlenen 2. videoda anlattım. Hemen profile gir ve izle."
            cta_cue = "[Kadraj: 1.18x Punch-In | Buton: 📌 PROFİLDEKİ 2. VİDEOYA GEÇ | SFX: cash_chime]"
        elif loop_mode == "series_chain" and series_episode:
            cta_text = "Bu serinin sonraki bölümünde en kritik adımı çözeceğiz. Takip et ve seriyi kaçırma."
            cta_cue = "[Kadraj: 1.18x Punch-In | Rozet: ⏳ BİR SONRAKİ BÖLÜM | SFX: cash_chime]"
        else:
            cta_text = f"Yorumlara '{cta_keyword.upper()}' yaz, bu sistemin tam şablonunu DM'den göndereyim."
            cta_cue = f"[Kadraj: 1.18x Punch-In | Buton: YORUMA '{cta_keyword.upper()}' YAZ | SFX: cash_chime]"
    elif loop_mode == "profile_binge":
        cta_text = "Bu formülün ikinci kritik ayağını profildeki sabitlenen 2. videoda anlattım. Hemen profile gir, asıl sır orada! Çünkü--"
        cta_cue = "[Kadraj: 1.18x Punch-In | Buton: 📌 PROFİLDEKİ 2. VİDEOYA GEÇ | Rozet: 🔄 BINGE LOOP | SFX: cash_chime]"
    elif loop_mode == "series_chain" and series_episode:
        cta_text = f"Bu serinin sonraki bölümünde en kritik adımı çözeceğiz. Takip et ve seriyi kaçırma. Çünkü...--"
        cta_cue = "[Kadraj: 1.18x Punch-In | Rozet: ⏳ BİR SONRAKİ BÖLÜM | SFX: cash_chime]"
    else: # Default DM
        cta_text = f"Yorumlara '{cta_keyword.upper()}' yaz, bu sistemin tam şablonunu DM'den göndereyim. Peki asıl soru ne mi? Çünkü...--"
        cta_cue = f"[Kadraj: 1.18x Punch-In | Buton: YORUMA '{cta_keyword.upper()}' YAZ | SFX: cash_chime]"

    if effective_arc_mode == "modern_story_arc":
        blocks = _build_modern_story_arc_blocks(
            topic=topic,
            hook_text=hook_text,
            target_duration=target_duration,
            cta_keyword=cta_keyword,
            loop_mode=loop_mode,
            closing_mode=closing_mode,
            identity_target=identity_target,
            proof_anchor=proof_anchor,
            novelty_interrupt=novelty_interrupt,
            series_episode=series_episode,
            curiosity_tease=curiosity_tease,
        )
    else:
        blocks = [
        {
            "step": 1,
            "phase": "01 The Hook & Curiosity",
            "time_range": "00:00 - 00:01.5",
            "seconds": [0.0, 1.5],
            "dialogue": hook_text,
            "visual_cue": hook_data["p1_cue"],
            "framing": "1.18x Punch-In",
            "card_overlay": "badge_hook_type",
            "sfx": "whoosh_pop",
            "psychology": "01 Curiosity / Bilgi Boşluğu" + (f" + 07 Identity ({identity_target})" if identity_target else "")
        },
        {
            "step": 2,
            "phase": "The Promise & 08 Authority",
            "time_range": "00:01.5 - 00:03.5",
            "seconds": [1.5, 3.5],
            "dialogue": promise_text,
            "visual_cue": promise_cue,
            "framing": "1.00x Wide",
            "card_overlay": "formula_overview",
            "sfx": "clean_snap",
            "psychology": "08 Authority Proof & Trust" if proof_anchor else "07 Identity & Value Promise"
        },
        {
            "step": 3,
            "phase": "Value 1 & 06 Novelty",
            "time_range": "00:03.5 - 00:08.5",
            "seconds": [3.5, 8.5],
            "dialogue": v1_text,
            "visual_cue": v1_cue,
            "framing": "1.12x Medium",
            "card_overlay": "metric_800ms",
            "sfx": "sub_click",
            "psychology": "06 Novelty / Pattern Interrupt" if novelty_interrupt else "Bilişsel Eşik Eğitimi"
        },
        {
            "step": 4,
            "phase": "04 Pre-Drop Open Loop 1",
            "time_range": "00:08.5 - 00:10.5",
            "seconds": [8.5, 10.5],
            "dialogue": "İlk adımı uyguladın harika... Ama bir şey daha var!",
            "visual_cue": "[Kadraj: 1.15x Punch-In | Uyarı Rozeti: BEKLE! BİR ŞEY DAHA VAR | SFX: tactile_pop]",
            "framing": "1.15x Punch-In",
            "card_overlay": "warning_wait_loop",
            "sfx": "tactile_pop",
            "psychology": "04 Tension: 1. Çıkış Bariyeri (Zeigarnik)"
        },
        {
            "step": 5,
            "phase": "Value 2 & 02 Recognition",
            "time_range": "00:10.5 - 00:18.0",
            "seconds": [10.5, 18.0],
            "dialogue": v2_text,
            "visual_cue": "[Kadraj: 1.00x Geniş | Şema: SAME STYLE -> INSTANT RECOGNITION | SFX: sub_bass]",
            "framing": "1.00x Wide",
            "card_overlay": "cascading_diagram",
            "sfx": "sub_bass",
            "psychology": "02 Recognition & 09 Consistency"
        },
        {
            "step": 6,
            "phase": "04 Pre-Drop Open Loop 2 (Tuzak)",
            "time_range": "00:18.0 - 00:20.5",
            "seconds": [18.0, 20.5],
            "dialogue": "Ama üreticilerin %90'ının çuvalladığı en büyük tuzak tam olarak burada başlıyor!",
            "visual_cue": "[Kadraj: 1.18x Smash Zoom | Kırmızı Kart: %90 BU TUZAĞA DÜŞÜYOR | SFX: glitch_zap]",
            "framing": "1.18x Smash Zoom",
            "card_overlay": "danger_trap_card",
            "sfx": "glitch_zap",
            "psychology": "04 Tension: 2. Doruk Gerilim Noktası"
        },
        {
            "step": 7,
            "phase": "05 Final Value (Büyük Payoff)",
            "time_range": "00:20.5 - 00:27.0",
            "seconds": [20.5, 27.0],
            "dialogue": final_val_text,
            "visual_cue": "[Kadraj: 1.15x | Yeşil Rozet: KUSURSUZ DÖNGÜ MİMARİSİ | SFX: success_chime]",
            "framing": "1.15x Punch-In",
            "card_overlay": "loop_architecture",
            "sfx": "success_chime",
            "psychology": "05 Payoff / Somut Değer Teslimi"
        },
        {
            "step": 8,
            "phase": "CTA & 10 Loops / Flywheel",
            "time_range": "00:27.0 - 00:30.0",
            "seconds": [27.0, 30.0],
            "dialogue": cta_text,
            "visual_cue": cta_cue,
            "framing": "1.18x Punch-In",
            "card_overlay": f"cta_{loop_mode}",
            "sfx": "cash_chime",
            "psychology": f"10 Loops ({loop_mode})" + (f" + 03 Expectation ({series_episode})" if series_episode else "")
        }
    ]

    step_layer_map = {
        "talking_head_hud": [f"A-ROLL + Broadcast HUD"] * len(blocks),
        "talking_head_pip": ["A-ROLL + HUD", "A-ROLL + Sol PiP Kanıt", "A-ROLL + Sol PiP Kanıt", "A-ROLL + Uyarı", "A-ROLL + Sol PiP Kanıt", "A-ROLL + Hata", "A-ROLL + Özet", "A-ROLL + CTA"],
        "faceless_motion": [
            "Faceless Motion Sahne 1: Dergi Kapağı + Prop",
            "Faceless Motion Sahne 2: Bantlı Post-it Kolajı",
            "Faceless Motion Sahne 3: 3D Prop + Sayaç",
            "Faceless Motion Sahne 3b: Mekanik Damga",
            "Faceless Motion Sahne 4: Eğimli iPhone + Polaroid",
            "Faceless Motion Sahne 5: Koyu Masa + Bézier Uçuş",
            "Faceless Motion Sahne 5b: Gazete Kupürü + Çarpan",
            "Faceless Motion Sahne 6: macOS Terminal + Sticker CTA",
        ],
        "hybrid_talking_head_motion": [
            "Hybrid A-ROLL: Kamera Hook + Omuz Sticker",
            "Hybrid B-ROLL: Tam Ekran Kağıt Kilit",
            "Hybrid A-ROLL: Kamera Jest + Mini Kapsül",
            "Hybrid B-ROLL: Megafon/Kronometre Kesmesi",
            "Hybrid A-ROLL: Sıfır Boşluk Waveform",
            "Hybrid B-ROLL: Eğimli iPhone + Polaroid",
            "Hybrid A-ROLL: Canlı ZOOM 1.24x + Uçak B-Roll",
            "Hybrid A-ROLL: Temiz Kadraj CTA + Loop",
        ],
    }

    if effective_arc_mode == "modern_story_arc":
        for idx_b, blk in enumerate(blocks):
            if resolved_preset == "split_graphic_talking_head" or resolved_style == "hybrid_talking_head_motion":
                if idx_b == len(blocks) - 1:
                    blk["render_layer"] = "Split/Fullscreen CTA + Temiz Kadraj"
                elif idx_b % 2 == 0:
                    blk["render_layer"] = "Split Graphic (Üst %68 Eğri + Alt Konuşmacı)"
                else:
                    blk["render_layer"] = "A-Roll Tam Ekran + Merkez Altyazı"
            else:
                blk["render_layer"] = f"{resolved_style} Layer"
    else:
        # Scale block timestamps proportionally when target_duration != 30 (exact 0..30 preserved when target_duration == 30)
        if target_duration and target_duration != 30:
            scale = float(target_duration) / 30.0
            for blk in blocks:
                st = round(blk["seconds"][0] * scale, 1)
                en = round(blk["seconds"][1] * scale, 1)
                blk["seconds"] = [st, en]
                blk["time_range"] = f"{_fmt_ts(st)} - {_fmt_ts(en)}"
            blocks[-1]["seconds"][1] = float(target_duration)
            blocks[-1]["time_range"] = f"{_fmt_ts(blocks[-1]['seconds'][0])} - {_fmt_ts(float(target_duration))}"

        layer_tags = style_profile.get("script_layer_tags") or step_layer_map.get(resolved_style, step_layer_map["talking_head_hud"])
        for idx_b, blk in enumerate(blocks):
            tag = layer_tags[min(idx_b, len(layer_tags) - 1)]
            blk["render_layer"] = tag
            if resolved_style != "talking_head_hud":
                blk["visual_cue"] = f"[{tag}] {blk['visual_cue']}"

    teleprompter_text = " ".join([b["dialogue"] for b in blocks])
    for idx_d, blk in enumerate(blocks, 1):
        blk["delivery_cue"] = _classify_delivery_beat(blk["dialogue"], idx_d, len(blocks))
    word_count = len(teleprompter_text.split())
    estimated_wpm = int((word_count / (target_duration / 60.0)))

    # Audit compliance with the 10 Principles
    psychology_audit = {
        "01_curiosity": True,
        "02_recognition": True,
        "03_expectation": bool(series_episode or loop_mode in ["profile_binge", "series_chain"]),
        "04_tension": True,
        "05_payoff": True,
        "06_novelty": bool(novelty_interrupt or effective_hook_type == "controversial"),
        "07_identity": bool(identity_target or effective_hook_type == "identity_first"),
        "08_authority": bool(proof_anchor or effective_hook_type == "time_compression"),
        "09_consistency": True,
        "10_loops": True
    }
    score = sum(1 for v in psychology_audit.values() if v) * 10

    channel_insights = None
    if cal.get("active") and (winners.get("top_hook_archetype") or winners.get("top_edit_style")):
        channel_insights = {
            "sample_count": cal.get("sample_count", 0),
            "top_hook_archetype": winners.get("top_hook_archetype"),
            "top_edit_style": winners.get("top_edit_style"),
            "by_hook_archetype": winners.get("by_hook_archetype", [])[:3],
            "by_edit_style": winners.get("by_edit_style", [])[:3],
        }

    return {
        "title": f"{topic} - {'Modern Story Arc Sawtooth Senaryo (v1.4)' if effective_arc_mode == 'modern_story_arc' else '8-Adımlı Bilişsel Kademeli Viral Senaryo (v1.4)'}",
        "topic": topic,
        "niche": niche,
        "arc_mode": effective_arc_mode,
        "closing_mode": closing_mode,
        "clip_mode": resolved_clip_mode,
        "visual_preset": resolved_preset,
        "edit_style": resolved_style,
        "edit_style_title": style_profile.get("route_label", resolved_style),
        "recommended_engine": style_profile.get("engine", "viral_engine"),
        "hook_type": effective_hook_type,
        "hook_archetype": hook_data["name"],
        "target_duration_sec": target_duration,
        "total_word_count": word_count,
        "estimated_wpm": estimated_wpm,
        "wpm_status": "OPTIMAL (140-160 WPM)" if 140 <= estimated_wpm <= 165 else "ADJUST_SPEED",
        "loop_mode": loop_mode,
        "identity_target": identity_target,
        "proof_anchor": proof_anchor,
        "series_episode": series_episode,
        "blueprint_context": bp_ctx or None,
        "psychology_audit": psychology_audit,
        "psychology_score": f"{score}/100",
        "channel_insights": channel_insights,
        "teleprompter_script": teleprompter_text,
        "production_blocks": blocks
    }

def main():
    parser = argparse.ArgumentParser(description="AI Video Script Architect (v1.4.0 - Modern Story Arc, Blueprint Inheritance & Hook Copy Linter)")
    parser.add_argument("--topic", default="Viral Video Kancaları ve Tutundurma Formülü", help="Video konusu veya ana tema")
    parser.add_argument("--niche", default="creator_marketing", choices=["creator_marketing", "saas_dev", "finance_money", "fitness_health", "ecommerce", "general"], help="Sektörel niş")
    parser.add_argument("--hook-type", default="time_compression", choices=["auto"] + list(ARCHETYPE_HOOKS.keys()), help="Kanca arketipi (auto = aktif kalibrasyon varsa kanal kazananı; 280M+ arketipler dahil)")
    parser.add_argument("--cta-keyword", default="REELS", help="DM otomasyonu için yoruma yazılacak arzu odaklı anahtar kelime")
    parser.add_argument("--duration", type=int, default=None, help="Hedef süre (saniye; blueprint varsa ondan miras alır, yoksa 30s)")
    parser.add_argument("--arc-mode", default="auto", choices=["auto", "cascading_8step", "modern_story_arc"], help="Anlatım eğrisi modu (auto = >=50s/blueprint ise modern_story_arc)")
    parser.add_argument("--closing-mode", default="loop", choices=["loop", "clean_cta"], help="Kapanış modu: loop (söz dizimsel sonsuz döngü) veya clean_cta (temiz arzu CTA)")
    parser.add_argument("--clip-mode", default="auto", choices=["auto", "ai_clips", "real_camera", "voiceover_tts"], help="Çekim modu (real_camera uzun tek çekim denetiminde 21 kelime AI sınırını zorlamaz)")
    parser.add_argument("--visual-preset", default=None, help="Opsiyonel görsel preset (örn: split_graphic_talking_head)")
    parser.add_argument("--identity-target", default=None, help="07 Identity: Hedef persona/kabile çağrısı (Örn: 'tek başına kod yazan kurucu')")
    parser.add_argument("--proof-anchor", default=None, help="08 Authority: Canlı kanıt direktifi (Örn: '325K Takipçi Analitiği' veya 'Stripe Dashboard')")
    parser.add_argument("--novelty-interrupt", default=None, help="06 Novelty: Ezber bozan zıt argüman veya kalıp kırma")
    parser.add_argument("--curiosity-tease", default=None, help="Yasa 8 (2-5s): Kancadan hemen sonra gelen erken merak tırmandırma cümlesi")
    parser.add_argument("--blueprint", default=None, help="Opsiyonel video-analyze blueprint.json yolu (süre ve edit_style mirası için)")
    parser.add_argument("--loop-mode", default="dm", choices=["dm", "profile_binge", "series_chain"], help="10 Loops: Çıkış döngü stratejisi")
    parser.add_argument("--series-episode", default=None, help="03 Expectation: Seri bölüm numarası (Örn: 'Bölüm 1/3')")
    parser.add_argument("--edit-style", type=parse_edit_style_arg, default="auto", help="Kurgu edit tipi (auto, talking_head_hud, talking_head_pip, faceless_motion, hybrid_talking_head_motion, threejs_diorama)")
    parser.add_argument("--audit-script", default=None, help="Mevcut senaryo dosyasını veya ham metni 8 Altın Kanca & Metin Yasasına göre denetle")
    parser.add_argument("--output", default=None, help="Çıktının kaydedileceği dosya yolu (.md veya .json)")
    parser.add_argument("--json", action="store_true", help="JSON formatında çıktı ver")
    args = parser.parse_args()

    if args.audit_script:
        raw_text = args.audit_script
        if os.path.exists(args.audit_script):
            with open(args.audit_script, "r", encoding="utf-8") as sf:
                raw_text = sf.read()
        audit_res = audit_script_copy(raw_text, closing_mode=args.closing_mode, clip_mode=args.clip_mode)
        if args.json:
            print(json.dumps(audit_res, indent=2, ensure_ascii=False))
        else:
            status = "PASS" if audit_res["passed"] else "WARN"
            print(f"[Hook & Copy Linter] {status} | Score: {audit_res['score']}/100 | CTA: {audit_res['cta_keyword']} | Loop: {audit_res['has_loop_bridge']}")
            for ps in audit_res["parts"]:
                print(f"  - Part {ps['part']}: {ps['word_count']} words ({ps['status']})")
            for w in audit_res["warnings"]:
                print(f"  ⚠️  {w}")
            for tip in audit_res.get("advisory_tips", []):
                print(f"  💡 {tip}")
        sys.exit(0 if audit_res["passed"] else 2)

    bp_ctx = _load_blueprint_for_script(args.blueprint) if args.blueprint else {}
    resolved_duration = args.duration if args.duration is not None else (bp_ctx.get("target_duration_sec") or 30)

    script_pkg = generate_cascading_script(
        topic=args.topic,
        niche=args.niche,
        hook_type=args.hook_type,
        cta_keyword=args.cta_keyword,
        target_duration=resolved_duration,
        identity_target=args.identity_target,
        proof_anchor=args.proof_anchor,
        novelty_interrupt=args.novelty_interrupt,
        loop_mode=args.loop_mode,
        series_episode=args.series_episode,
        edit_style=args.edit_style,
        curiosity_tease=args.curiosity_tease,
        blueprint_context=bp_ctx or None,
        arc_mode=args.arc_mode,
        closing_mode=args.closing_mode,
        clip_mode=args.clip_mode,
        visual_preset=args.visual_preset,
    )

    if args.json:
        out_str = json.dumps(script_pkg, indent=2, ensure_ascii=False)
        print(out_str)
    else:
        # Markdown formatında estetik çıktı
        lines = []
        lines.append(f"# 🎬 {script_pkg['title']}")
        lines.append(f"**Konu:** {script_pkg['topic']} | **Niş:** {script_pkg['niche']} | **Hedef Süre:** {script_pkg['target_duration_sec']}s")
        lines.append(f"**Kurgu Rotası:** `{script_pkg['edit_style']}` (`{script_pkg['recommended_engine']}`) — *{script_pkg['edit_style_title']}*")
        lines.append(f"**Kanca Modeli:** {script_pkg['hook_archetype']} | **Kelime Sayısı:** {script_pkg['total_word_count']} ({script_pkg['estimated_wpm']} WPM - {script_pkg['wpm_status']})")
        lines.append(f"**Bilişsel Psikoloji Skoru:** `{script_pkg['psychology_score']}` | **Döngü Modu:** `{script_pkg['loop_mode']}`")
        if script_pkg['identity_target']:
            lines.append(f"**Hedef Kimlik (Identity):** `{script_pkg['identity_target']}`")
        if script_pkg['proof_anchor']:
            lines.append(f"**Kanıt Çıpası (Authority Proof):** `{script_pkg['proof_anchor']}`")
        if script_pkg['series_episode']:
            lines.append(f"**Seri/Bölüm (Expectation):** `{script_pkg['series_episode']}`")
        if script_pkg.get("channel_insights"):
            ci = script_pkg["channel_insights"]
            lines.append(
                f"**Kanal Performans İçgörüsü (n={ci.get('sample_count', 0)}):** "
                f"En iyi format=`{ci.get('top_edit_style')}` | En iyi kanca=`{ci.get('top_hook_archetype')}`"
            )
        lines.append("\n---\n")
        lines.append("## 📜 1. Teleprompter / Okuma Metni (Sadece Seslendirme)")
        lines.append(f"> \"{script_pkg['teleprompter_script']}\"")
        lines.append("\n---\n")
        lines.append("## ⏱️ 2. Kurgu & Prodüksiyon Zaman Çizelgesi (Edit-Ready Blueprint)")
        lines.append("| Zaman Aralığı | Aşama / Nöro-Faz | Bilişsel İlke | Konuşma Repliği | Kadraj & Görsel Direktif | Ses (SFX) |")
        lines.append("| :--- | :--- | :--- | :--- | :--- | :--- |")
        for b in script_pkg["production_blocks"]:
            lines.append(f"| **{b['time_range']}** | `{b['phase']}` | *{b['psychology']}* | {b['dialogue']} | `{b['visual_cue']}` | `{b['sfx']}` |")
        lines.append("\n---\n")
        lines.append("## 🧠 3. @thebranding.ai 10 Dikkat İlkesi Uyumluluk Tablosu")
        lines.append("| İlke | Durum | İlke | Durum |")
        lines.append("| :--- | :--- | :--- | :--- |")
        audit = script_pkg["psychology_audit"]
        lines.append(f"| 01. Curiosity | {'✅ Aktif' if audit['01_curiosity'] else '⚪ Pasif'} | 06. Novelty | {'✅ Aktif' if audit['06_novelty'] else '⚪ Pasif'} |")
        lines.append(f"| 02. Recognition | {'✅ Aktif' if audit['02_recognition'] else '⚪ Pasif'} | 07. Identity | {'✅ Aktif' if audit['07_identity'] else '⚪ Pasif'} |")
        lines.append(f"| 03. Expectation | {'✅ Aktif' if audit['03_expectation'] else '⚪ Pasif'} | 08. Authority | {'✅ Aktif' if audit['08_authority'] else '⚪ Pasif'} |")
        lines.append(f"| 04. Tension | {'✅ Aktif' if audit['04_tension'] else '⚪ Pasif'} | 09. Consistency | {'✅ Aktif' if audit['09_consistency'] else '⚪ Pasif'} |")
        lines.append(f"| 05. Payoff | {'✅ Aktif' if audit['05_payoff'] else '⚪ Pasif'} | 10. Loops | {'✅ Aktif' if audit['10_loops'] else '⚪ Pasif'} |")
        lines.append("\n---\n")
        lines.append("## 💡 Kurgu Motoru Uyumluluğu")
        lines.append("- Bu senaryo doğrudan `/video-edit` (Universal Viral Engine) veya `/talking-head-recut` tarafından okunabilir formatta hazırlanmıştır.")
        lines.append("- Her bloğun `visual_cue` direktifi, kurguda ekrana gelecek rozet, kanıt kartları ve animasyonları tanımlar.")
        out_str = "\n".join(lines)
        print(out_str)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(out_str)
        print(f"\n[OK] Senaryo kaydedildi: {args.output}", file=sys.stderr)

if __name__ == "__main__":
    main()
