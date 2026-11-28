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
        "p1_hook": "Eğer {identity} biriysen, bu videoyu geçme! Çünkü tam senin için tasarlandı.",
        "p1_cue": "[Kadraj: 1.18x Punch-In | Rozet: 🎯 KİMLİK ÇIPASI | SFX: whoosh_pop]"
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

LOOP_BRIDGE_PATTERN = re.compile(
    r"(?:böylece|bu\s+sayede|çünkü|işte\s+bu\s+yüzden|peki\s+nasıl\s+mı|peki\s+neden\s+mi)\s*(?:--|\.\.\.)?\s*$",
    re.IGNORECASE,
)


def audit_script_copy(script_text: str, max_words_per_part: int = 21) -> dict:
    """Audits a 1-to-4-part viral script against the 7 Battle-Tested Hook & Copy Quality Laws."""
    raw = (script_text or "").strip()
    if not raw:
        return {"passed": False, "score": 0, "warnings": ["Empty script provided."], "parts": []}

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
    opening_window = " ".join(p1_words[:8])
    jargon_hits = []
    for pat, label in FIRST_2S_JARGON_PATTERNS:
        for m in re.finditer(pat, opening_window, flags=re.IGNORECASE):
            jargon_hits.append({"token": m.group(0).strip(), "type": label})
    if jargon_hits:
        score -= 25
        tokens = ", ".join(h["token"] for h in jargon_hits)
        warnings.append(
            f"[Law 1 - First-2s Jargon] Opening 8 words contain technical jargon/commands ({tokens}). "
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
    for pat, msg in TECH_CALQUE_PATTERNS:
        if re.search(pat, full_text, flags=re.IGNORECASE):
            score -= 8
            warnings.append(f"[Law 3 - Natural Speech] {msg}")

    # Law 4: Desire-Anchored CTA Keyword Check
    cta_match = re.search(r"(?:yoruma|yorumlara|comment)\s+['\"]?([A-Za-zÇĞİÖŞÜçğıöşü0-9_-]{2,15})['\"]?", full_text, flags=re.IGNORECASE)
    cta_keyword = cta_match.group(1).upper() if cta_match else None
    if cta_keyword and cta_keyword in MECHANISM_CTA_WORDS:
        score -= 12
        warnings.append(
            f"[Law 4 - Mechanism CTA] CTA keyword '{cta_keyword}' is a developer/tool mechanism word. "
            "Switch to a short Desire-Word matching what the viewer wants (e.g., REELS, SİSTEM, FORMÜL)."
        )

    # Law 5: Per-Part Word Budget Parity (18-20 words target for 8.04s Omni clips)
    part_stats = []
    for idx, p in enumerate(parts, 1):
        wc = len(re.findall(r"\S+", p))
        status = "OPTIMAL" if 16 <= wc <= 20 else ("TIGHT_OK" if wc == max_words_per_part else ("TOO_LONG" if wc > max_words_per_part else "SHORT"))
        part_stats.append({"part": idx, "word_count": wc, "status": status})
        if wc > max_words_per_part:
            score -= 10
            warnings.append(
                f"[Law 5 - Word Budget] Part {idx} has {wc} words (hard max {max_words_per_part} for 8.04s Omni 1.2 Flash clips). Trim to 18-20 words."
            )

    # Law 7: Infinite Loop Bridge Presence
    has_loop_bridge = bool(LOOP_BRIDGE_PATTERN.search(parts[-1].strip()))
    if not has_loop_bridge:
        score -= 8
        warnings.append(
            "[Law 7 - Loop Bridge] Final part does not end with a suspended loop bridge ('Böylece--', 'Çünkü--', 'Peki nasıl mı?--')."
        )

    score = max(0, min(100, score))
    return {
        "passed": len(warnings) == 0,
        "score": score,
        "first_2s_window": opening_window,
        "first_2s_jargon_hits": jargon_hits,
        "cta_keyword": cta_keyword,
        "has_loop_bridge": has_loop_bridge,
        "parts": part_stats,
        "warnings": warnings,
    }

def generate_cascading_script(topic, niche, hook_type, cta_keyword, target_duration=30, 
                              identity_target=None, proof_anchor=None, novelty_interrupt=None,
                              loop_mode="dm", series_episode=None):
    hook_data = ARCHETYPE_HOOKS.get(hook_type, ARCHETYPE_HOOKS["time_compression"])
    
    # 07 IDENTITY - Personalize opening hook if identity target provided
    if identity_target and hook_type == "identity_first":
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

    # Step 2: Promise + 08 Authority Proof
    if proof_anchor:
        promise_text = f"Eğer {topic} konusunda zirveye çıkmak istiyorsan, bu sistemi kopyala. İşte bunu kanıtlayan canlı sonuç!"
        promise_cue = f"[Kadraj: 1.00x Geniş | B-Roll: 0.8s Canlı Kanıt ({proof_anchor}) | Rozet: 🏆 KANITLANMIŞ VERİ | SFX: clean_snap]"
    elif identity_target and hook_type != "identity_first":
        promise_text = f"Eğer {identity_target} biriysen ve {topic} konusunda zirveye çıkmak istiyorsan, bu 3 adımı derhal kopyala!"
        promise_cue = "[Kadraj: 1.00x Geniş | Kart: 🎯 HEDEF PERSONA + 3 ADIM | SFX: clean_snap]"
    else:
        promise_text = f"Eğer {topic} konusunda zirveye çıkmak istiyorsan, bu 3 adımlı sistemi derhal kopyala!"
        promise_cue = "[Kadraj: 1.00x Geniş | Kart: 3 AŞAMALI FORMÜL | SFX: clean_snap]"

    # Pacing calibration based on target duration
    is_short = target_duration <= 35

    if is_short:
        if novelty_interrupt:
            v1_text = f"İlk kural: {novelty_interrupt}. Başparmağı durduran bu ezber bozan kırılmadır."
            v1_cue = "[Kadraj: 1.12x Hafif | Rozet: ⚡ PATTERN INTERRUPT | SFX: sub_click]"
        else:
            v1_text = "İlk kural: Başparmağı 800 milisaniyede durdurmak. Monoton akışı kır."
            v1_cue = "[Kadraj: 1.12x Hafif | Metrik: 800ms KRİTİK EŞİK | SFX: sub_click]"
        
        v2_text = "İkinci kural: Görsel imzanı koru. Kullanıcı adını görmeden seni tanımalılar."
        final_val_text = "Son kural: Enerjiyi düşürme, cümlenin sonunu Frame-0'a kesintisiz dikişle."
    else:
        if novelty_interrupt:
            v1_text = f"İlk kural ezber bozmak: {novelty_interrupt} Başparmağı durduran şey sıradan tavsiyeler değil, bu beklenmedik kırılmadır."
            v1_cue = "[Kadraj: 1.12x Hafif | Rozet: ⚡ PATTERN INTERRUPT (KALIP BOZMA) | SFX: sub_click]"
        else:
            v1_text = "İlk kural: Başparmağı 800 milisaniyede durdurmak. İnsanlar videonu kaydırırken beyni otomatik pilottadır, önce o monotonluğu kır."
            v1_cue = "[Kadraj: 1.12x Hafif | Metrik: 800ms KRİTİK EŞİK | B-Roll: Hızlı ekran geçişi | SFX: sub_click]"
        
        v2_text = "İzleyici ilk bilgiyi aldığında videodan çıkmak ister. Tam bu saniyede görsel imzanı ve ikinci değeri devreye sokarak algıyı tazelemelisin."
        final_val_text = "Videonun sonunda enerjiyi düşürme. Cümlenin sonunu havada bırak ve Frame 0'daki açılış kancasına kesintisiz döngü at."

    # Step 8: Loop Mode selection (03 Expectation & 10 Binge Loops)
    if loop_mode == "profile_binge":
        cta_text = "Bu formülün ikinci kritik ayağını profildeki sabitlenen 2. videoda anlattım. Hemen profile gir, asıl sır orada!--"
        cta_cue = "[Kadraj: 1.18x Punch-In | Buton: 📌 PROFİLDEKİ 2. VİDEOYA GEÇ | Rozet: 🔄 BINGE LOOP | SFX: cash_chime]"
    elif loop_mode == "series_chain" and series_episode:
        cta_text = f"Bu serinin sonraki bölümünde en kritik adımı çözeceğiz. Takip et ve seriyi kaçırma. Çünkü...--"
        cta_cue = "[Kadraj: 1.18x Punch-In | Rozet: ⏳ BİR SONRAKİ BÖLÜM | SFX: cash_chime]"
    else: # Default DM
        cta_text = f"Yorumlara '{cta_keyword.upper()}' yaz, bu sistemin tam şablonunu DM'den göndereyim. Peki asıl soru ne mi? Çünkü...--"
        cta_cue = f"[Kadraj: 1.18x Punch-In | Buton: YORUMA '{cta_keyword.upper()}' YAZ | SFX: cash_chime]"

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

    teleprompter_text = " ".join([b["dialogue"] for b in blocks])
    word_count = len(teleprompter_text.split())
    estimated_wpm = int((word_count / (target_duration / 60.0)))

    # Audit compliance with the 10 Principles
    psychology_audit = {
        "01_curiosity": True,
        "02_recognition": True,
        "03_expectation": bool(series_episode or loop_mode in ["profile_binge", "series_chain"]),
        "04_tension": True,
        "05_payoff": True,
        "06_novelty": bool(novelty_interrupt or hook_type == "controversial"),
        "07_identity": bool(identity_target or hook_type == "identity_first"),
        "08_authority": bool(proof_anchor or hook_type == "time_compression"),
        "09_consistency": True,
        "10_loops": True
    }
    score = sum(1 for v in psychology_audit.values() if v) * 10

    return {
        "title": f"{topic} - 8-Adımlı Bilişsel Kademeli Viral Senaryo (v1.1)",
        "topic": topic,
        "niche": niche,
        "hook_archetype": hook_data["name"],
        "target_duration_sec": target_duration,
        "total_word_count": word_count,
        "estimated_wpm": estimated_wpm,
        "wpm_status": "OPTIMAL (140-160 WPM)" if 140 <= estimated_wpm <= 165 else "ADJUST_SPEED",
        "loop_mode": loop_mode,
        "identity_target": identity_target,
        "proof_anchor": proof_anchor,
        "series_episode": series_episode,
        "psychology_audit": psychology_audit,
        "psychology_score": f"{score}/100",
        "teleprompter_script": teleprompter_text,
        "production_blocks": blocks
    }

def main():
    parser = argparse.ArgumentParser(description="AI Video Script Architect (v1.2.0 - Attention Psychology & Hook Copy Linter)")
    parser.add_argument("--topic", default="Viral Video Kancaları ve Tutundurma Formülü", help="Video konusu veya ana tema")
    parser.add_argument("--niche", default="creator_marketing", choices=["creator_marketing", "saas_dev", "finance_money", "fitness_health", "ecommerce", "general"], help="Sektörel niş")
    parser.add_argument("--hook-type", default="time_compression", choices=["barrier_removal", "time_compression", "excuse_busting", "controversial", "paradox_question", "generational_gap", "identity_first"], help="Kanca arketipi")
    parser.add_argument("--cta-keyword", default="REELS", help="DM otomasyonu için yoruma yazılacak arzu odaklı anahtar kelime")
    parser.add_argument("--duration", type=int, default=30, help="Hedef süre (saniye)")
    parser.add_argument("--identity-target", default=None, help="07 Identity: Hedef persona/kabile çağrısı (Örn: 'tek başına kod yazan kurucu')")
    parser.add_argument("--proof-anchor", default=None, help="08 Authority: Canlı kanıt direktifi (Örn: '325K Takipçi Analitiği' veya 'Stripe Dashboard')")
    parser.add_argument("--novelty-interrupt", default=None, help="06 Novelty: Ezber bozan zıt argüman veya kalıp kırma")
    parser.add_argument("--loop-mode", default="dm", choices=["dm", "profile_binge", "series_chain"], help="10 Loops: Çıkış döngü stratejisi")
    parser.add_argument("--series-episode", default=None, help="03 Expectation: Seri bölüm numarası (Örn: 'Bölüm 1/3')")
    parser.add_argument("--audit-script", default=None, help="Mevcut senaryo dosyasını veya ham metni 7 Altın Kanca & Metin Yasasına göre denetle")
    parser.add_argument("--output", default=None, help="Çıktının kaydedileceği dosya yolu (.md veya .json)")
    parser.add_argument("--json", action="store_true", help="JSON formatında çıktı ver")
    args = parser.parse_args()

    if args.audit_script:
        raw_text = args.audit_script
        if os.path.exists(args.audit_script):
            with open(args.audit_script, "r", encoding="utf-8") as sf:
                raw_text = sf.read()
        audit_res = audit_script_copy(raw_text)
        if args.json:
            print(json.dumps(audit_res, indent=2, ensure_ascii=False))
        else:
            status = "PASS" if audit_res["passed"] else "WARN"
            print(f"[Hook & Copy Linter] {status} | Score: {audit_res['score']}/100 | CTA: {audit_res['cta_keyword']} | Loop: {audit_res['has_loop_bridge']}")
            for ps in audit_res["parts"]:
                print(f"  - Part {ps['part']}: {ps['word_count']} words ({ps['status']})")
            for w in audit_res["warnings"]:
                print(f"  ⚠️  {w}")
        sys.exit(0 if audit_res["passed"] else 2)

    script_pkg = generate_cascading_script(
        topic=args.topic,
        niche=args.niche,
        hook_type=args.hook_type,
        cta_keyword=args.cta_keyword,
        target_duration=args.duration,
        identity_target=args.identity_target,
        proof_anchor=args.proof_anchor,
        novelty_interrupt=args.novelty_interrupt,
        loop_mode=args.loop_mode,
        series_episode=args.series_episode
    )

    if args.json:
        out_str = json.dumps(script_pkg, indent=2, ensure_ascii=False)
        print(out_str)
    else:
        # Markdown formatında estetik çıktı
        lines = []
        lines.append(f"# 🎬 {script_pkg['title']}")
        lines.append(f"**Konu:** {script_pkg['topic']} | **Niş:** {script_pkg['niche']} | **Hedef Süre:** {script_pkg['target_duration_sec']}s")
        lines.append(f"**Kanca Modeli:** {script_pkg['hook_archetype']} | **Kelime Sayısı:** {script_pkg['total_word_count']} ({script_pkg['estimated_wpm']} WPM - {script_pkg['wpm_status']})")
        lines.append(f"**Bilişsel Psikoloji Skoru:** `{script_pkg['psychology_score']}` | **Döngü Modu:** `{script_pkg['loop_mode']}`")
        if script_pkg['identity_target']:
            lines.append(f"**Hedef Kimlik (Identity):** `{script_pkg['identity_target']}`")
        if script_pkg['proof_anchor']:
            lines.append(f"**Kanıt Çıpası (Authority Proof):** `{script_pkg['proof_anchor']}`")
        if script_pkg['series_episode']:
            lines.append(f"**Seri/Bölüm (Expectation):** `{script_pkg['series_episode']}`")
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
