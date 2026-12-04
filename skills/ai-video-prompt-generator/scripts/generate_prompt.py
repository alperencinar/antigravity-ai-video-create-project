#!/usr/bin/env python3
"""
ai-video-prompt-generator: Multi-Part Production Prompt Compiler for AI Video Ads (v2.5.0)
Specialized for Gemini Omni Video / Google Veo 3.1 & Higgsfield AI

Key Constraints & Guardrails:
- Gemini Omni Video Clip Duration: STRICTLY 8 - 10 seconds per generation call.
- Parts System: Generates discrete Part 1, Part 2 (and Part 3) prompts for stitching.
- Voiceover Calibration: Exactly 18 - 24 spoken words per 8-10s part (~150 WPM, 2.5 words/sec).
- Continuity Anchors: Character face seed, clothing, environment, lighting locked across all parts.
- Action Handoffs: Match-cut transitions between part endings and beginnings.
- Seamless Infinite Loop (v2.5): Syntactic Question/Dilemma Bridges + Optical SSIM >= 0.85 Posture Reset + 30ms Audio Ramp.
"""

import os
import re
import sys
import json
import math
import argparse
from pathlib import Path
from datetime import datetime

ORCH_SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "video-create-orchestrator" / "scripts"
if str(ORCH_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(ORCH_SCRIPTS_DIR))

from edit_style_registry import get_edit_style_profile, normalize_edit_style, parse_edit_style_arg
from self_learning import (
    lint_and_sanitize_flow_dialogue,
    lint_flow_prompt,
    load_guardrails,
    sanitize_action_summary,
)

ARCHETYPES = {
    "mobile_app": {
        "camera_rig": "Over-the-shoulder extreme close-up, 45-degree angle with smooth macro tracking",
        "lens": "Shot on 50mm macro lens with CPL circular polarizing filter, ultra-sharp edge-to-edge optical resolution",
        "hardware_screen": "Borderless 2000-nit Super Retina OLED display, true OLED emissive luminescence, deep zero-nit blacks",
        "gesture": "Thumb executes a firm, deliberate tap on the primary glowing CTA button, realistic soft-tissue compression against glass",
        "lighting": "High-contrast chiaroscuro, dynamic screen emission casting soft cyan and violet bounce light onto user's fingers and face",
        "metaphor": "Tap on screen triggers an instantaneous holographic light grid sweeping outward into physical space, transforming clutter into order",
        "audio": "Crisp tactile Taptic Engine mechanical click on tap, followed by an elegant crystal UI confirmation chime and rising whoosh",
        "start_frame_desc": "4K pixel-perfect Figma UI screenshot of {name} centered on a titanium smartphone held naturally in hand, zero glass glare",
        "end_frame_desc": "Cinematic wide shot of the serene, transformed physical environment with {name} UI glowing cleanly on phone in foreground",
        "default_character": "30-33 yaşlarında modern teknoloji meraklısı, minimalist koyu renk tişört, samimi ve güven veren ifade"
    },
    "automotive": {
        "camera_rig": "Low-angle tracking dolly push-in toward vehicle, eye-level handheld vlog transition",
        "lens": "Shot on 35mm anamorphic cinema lens, signature horizontal blue streak lens flares, rich shadow detail",
        "hardware_screen": "Modern smartphone displaying {name} vehicle valuation and live report, high contrast dark theme",
        "gesture": "Expert points index finger at vehicle fender and then taps vehicle scan button on {name} app",
        "lighting": "Bright lit modern auto detail garage / clean showroom, warm 3200K key light with subtle electric cyan rim backlight",
        "metaphor": "Phone camera sweeps over car body as holographic telemetry wireframe and green laser scan lines verify paint and parts",
        "audio": "Deep guttural engine rumble revving up, sharp electronic scanner chirp, tires gripping clean concrete",
        "start_frame_desc": "Medium portrait of auto expert standing beside a sleek dark metallic sedan in modern garage, holding smartphone with {name} logo",
        "end_frame_desc": "Expert smiling confidently at camera while showing approved valuation badge on {name} app screen",
        "default_character": "32-35 yaşlarında güvenilir Türk oto ekspertiz uzmanı, bakımlı kirli sakallı, koyu füme polo tişört, zeki ve otoriter bakış"
    },
    "ecommerce_physical": {
        "camera_rig": "Low-angle slow 360-degree orbital arc with continuous push-in toward product center",
        "lens": "Shot on 85mm anamorphic prime lens, f/2.0 aperture, creamy circular bokeh and subtle horizontal flare streaks",
        "hardware_screen": "Hero product packshot resting on black polished marble pedestal with sharp reflections",
        "gesture": "Delicate floating motion, zero human hands obscuring brand typography",
        "lighting": "Commercial studio lighting, high-contrast rim kicker light separating product from dark backdrop, specular highlights",
        "metaphor": "Microscopic liquid droplets and crystalline vapor burst outward in slow motion around the product base",
        "audio": "Deep acoustic sub-bass drop at 0.5s, crisp tactile click/spritz foley sound, ambient luxury pad resonance",
        "start_frame_desc": "Pristine commercial 4K macro packshot of {name} on black reflective pedestal with water droplets, studio lighting",
        "end_frame_desc": "Wide hero pedestal shot of {name} surrounded by soft glowing mist, matching exact angle and lighting of start frame",
        "default_character": "25-28 yaşlarında şık ve zarif ürün inceleyicisi, nötr krem tonlarında kıyafet, estetik odaklı mimikler"
    },
    "fashion_apparel": {
        "camera_rig": "Frontal locked tracking camera with instantaneous snap-cut dolly zoom vertigo effect",
        "lens": "Shot on 85mm portrait telephoto lens, f/1.8 aperture, compressed background with sunlit urban bokeh",
        "hardware_screen": "Subject in casual baseline attire standing centered on street platform",
        "gesture": "Subject executes a sharp micro-snap with fingers, confident eye contact with lens",
        "lighting": "Golden hour 3200K warm directional sunlight, volumetric sunbeams, rim lighting across fabric silhouette",
        "metaphor": "Casual clothes instantaneously dissolve into high-fashion layered streetwear with textured stop-motion clay physics",
        "audio": "Loud energetic finger snap sound (foley), rising pitch sweep, followed by rhythmic footsteps on pavement",
        "start_frame_desc": "High-resolution portrait of model in casual clothes looking into camera on Milan street, golden hour light",
        "end_frame_desc": "Model in stunning luxury outfit from {name} executing matching posture, seamless lighting match cut to start frame",
        "default_character": "24-27 yaşlarında dinamik stil ikonu, modern saç kesimi, kendinden emin duruş"
    },
    "saas_web": {
        "camera_rig": "Isometric 3D axonometric floating projection with smooth 20-degree orbital drift",
        "lens": "Shot on 50mm prime macro lens, f/2.8, zero perspective distortion, crystal edge bevel reflections",
        "hardware_screen": "Translucent glassmorphic dashboard cards hovering suspended along the Z-axis in 3D parallax space",
        "gesture": "Digital cursor or glowing pointer interacts with analytics node, triggering real-time data cascade",
        "lighting": "Dark-mode cyberpunk aesthetics, electric violet and emerald green emissive neon glow, dark glass backdrop",
        "metaphor": "Complex disorganized spreadsheet rows physically collapse into a clean, glowing 3D holographic chart",
        "audio": "Satisfying mechanical keyboard click, high-frequency digital data whoosh, deep confirmation tone",
        "start_frame_desc": "Clean 4K dark-mode dashboard mockup of {name} with glassmorphic cards and glowing metrics, isometric angle",
        "end_frame_desc": "Suspended isometric data graph resolving with complete metrics, matching camera pitch of initial frame",
        "default_character": "28-32 yaşlarında SaaS kurucusu, minimalist siyah bisiklet yaka triko, profesyonel ve odaklanmış bakış"
    },
    "health_longevity": {
        "camera_rig": "Slow macro dolly-in toward subject, rack focusing through glowing biometric curve into serene human eye",
        "lens": "Shot on 85mm macro portrait lens, f/2.0, razor-thin depth of field, creamy morning bokeh",
        "hardware_screen": "Minimalist biometric wearable / glowing circadian rhythm ring resting near window",
        "gesture": "Subject takes a deep, restorative breath; natural shoulder relaxation and chest expansion",
        "lighting": "Crisp morning 5500K daylight transitioning into soft 3000K golden warmth, volumetric sunbeams and dust motes",
        "metaphor": "Microscopic glowing energy particles circulate peacefully into the bloodstream, dissipating fatigue clouds",
        "audio": "Calming rhythmic heartbeat sub-bass, soft glass wind-chime resonance, peaceful morning birdsong",
        "start_frame_desc": "Macro close-up of tired subject face in dim room, biometric data glowing softly on phone beside them",
        "end_frame_desc": "Radiant energized subject in sunlit bedroom taking deep breath, seamless transition back to tired face loop",
        "default_character": "29-33 yaşlarında dinç ve sağlıklı birey, doğal keten giyim, duru ve aydınlık cilt tonu"
    },
    "influencer_creator": {
        "camera_rig": "First-person handheld vlog camera with natural human micro-tremor, eye-level intimate framing with fast punch-in zoom on revelations",
        "lens": "Shot on 35mm f/1.8 cinema lens, shallow depth of field, creamy background bokeh",
        "hardware_screen": "Aesthetic creator studio / clean modern workspace with warm acoustic wood slat panels, zero distracting props",
        "gesture": "Passionate conversational gestures, expressive hand movements emphasizing points, direct unwavering eye contact with camera lens",
        "lighting": "Warm 3200K key light, subtle colored kicker rim light separating creator from background, cinematic high-retention contrast",
        "metaphor": "Sudden sharp realization triggers an energetic camera punch-in framing the speaker's epiphany",
        "audio": "Broadcast quality lavalier microphone, warm vocal presence, crisp room acoustics, zero echo or ambient hiss",
        "start_frame_desc": "Engaging portrait of content creator in modern studio looking directly into lens with urgent, scroll-stopping expression",
        "end_frame_desc": "Creator delivering final insight with confident smile, posture resetting smoothly to opening frame",
        "default_character": "25-32 yaşlarında enerjik ve karizmatik içerik üreticisi, şık minimalist günlük kıyafet, samimi ve güven veren bakış"
    },
    "education_course": {
        "camera_rig": "Frontal 45-degree angle medium close-up with subtle slow dolly-in",
        "lens": "Shot on 50mm portrait lens, f/2.0 aperture, clean home study or studio bokeh",
        "hardware_screen": "Tablet or notebook with clean minimalist learning notes",
        "gesture": "Subject explains with clarity, tapping a key insight or pointing toward viewer",
        "lighting": "Bright soft daylight from side window, balanced 4500K natural fill",
        "metaphor": "Complex concepts clarify into structured, glowing knowledge hierarchy",
        "audio": "Crisp instructional voiceover, gentle acoustic piano/ambient pad underneath",
        "start_frame_desc": "Instructor sitting at clean desk looking at camera with clarity and focus",
        "end_frame_desc": "Instructor smiling warmly as lesson concludes, seamless posture reset",
        "default_character": "28-35 yaşlarında bilgili eğitmen veya uzman, modern gözlük, profesyonel gömlek veya triko"
    }
}

LOOP_BRIDGES = {
    "syntactic_question": {
        "automotive": "Peki satıcı sorun yok derse?",
        "mobile_app": "Peki siz hâlâ eski yöntemlerle mi uğraşıyorsunuz?",
        "ecommerce_physical": "Peki siz hâlâ denemediniz mi?",
        "fashion_apparel": "Peki dolabınızda buna yer var mı?",
        "saas_web": "Peki siz haftada kaç saat kaybediyorsunuz?",
        "health_longevity": "Peki yarın sabah enerjik uyanmak ister misiniz?",
        "influencer_creator": "Peki siz bu konuda ne düşünüyorsunuz?",
        "education_course": "Peki siz nereden başlayacaksınız?"
    },
    "dilemma_choice": {
        "automotive": "Peki siz hangisini seçerdiniz?",
        "mobile_app": "Peki siz hangi seçeneği seçerdiniz?",
        "ecommerce_physical": "Peki sizin favoriniz hangisi?",
        "fashion_apparel": "Peki siz hangi kombini giyerdiniz?",
        "saas_web": "Peki siz hangisini tercih ederdiniz?",
        "health_longevity": "Peki sizce hangisi daha etkili?",
        "influencer_creator": "Peki siz olsanız hangisini yapardınız?",
        "education_course": "Peki siz hangi yöntemi tercih edersiniz?"
    },
    "conjunction_bridge": {
        "automotive": "Çünkü ikinci elde gerçek fırsat...",
        "mobile_app": "Çünkü zaman kazanmanın en kolay yolu...",
        "ecommerce_physical": "Çünkü stoklar tükenmeden önce...",
        "fashion_apparel": "Çünkü stil sahibi olmanın ilk kuralı...",
        "saas_web": "Çünkü işinizi büyütmenin en hızlı yolu...",
        "health_longevity": "Çünkü sağlığınızı korumanın en kolay yolu...",
        "influencer_creator": "Çünkü başarılı olmanın asıl sırrı...",
        "education_course": "Çünkü öğrenmenin en kalıcı yolu..."
    }
}

FORMAT_TEMPLATES = {
    "fake_podcast": {
        "name": "Fake Podcast / Studio Interview Clip",
        "mic_anchor": "Dark matte Shure SM7B dynamic microphone on heavy boom arm with foam windscreen anchored 5cm in front of speaker's mouth",
        "lighting": "Dark moody studio with vertical acoustic wood slat panels, warm 3200K key light, subtle cyan edge kicker light",
        "lens": "85mm f/1.8 cinema prime, ultra-shallow depth of field, creamy background bokeh",
        "camera_rig": "Alternating between Host 45-degree medium shot (35mm) and Guest tight portrait close-up (85mm) with digital punch-in zoom on revelations",
        "audio_specs": "Conversational podcast delivery, broadcast mastering, low-end proximity boost at 100Hz",
        "psychology": "Borrowed Authority & Eavesdropping heuristic. Bypasses ad blindness by appearing as third-party expert testimony."
    },
    "ugc_confession": {
        "name": "Authentic UGC / Creator Confession",
        "mic_anchor": "Casual wired earbud lavalier mic clipped to collar or held close to mouth",
        "lighting": "Natural bright indoor light, authentic garage, studio or home setting, unretouched texture",
        "lens": "28mm wide-angle smartphone selfie camera, natural handheld movement with subtle human micro-tremor",
        "camera_rig": "First-person handheld selfie angle, intimate direct eye-contact with camera lens",
        "audio_specs": "Raw mobile microphone presence, conversational pace (150 WPM), zero background music in opening 2 seconds",
        "psychology": "Radical vulnerability and peer trust. Highest direct-response ROAS for TikTok & Reels."
    },
    "street_interview": {
        "name": "Street Interview / Vox Pop",
        "mic_anchor": "Handheld interview microphone with foam cube thrust dynamically toward subject",
        "lighting": "Bright outdoor urban daylight, bustling pedestrian background",
        "lens": "35mm spherical street lens, deep focus capturing authentic pedestrian background reactions",
        "camera_rig": "Dynamic over-the-shoulder handheld tracking interviewer and surprised subject",
        "audio_specs": "Street ambiance, pedestrian gasp/laughter, fast-paced dialogue cuts",
        "psychology": "Curiosity gap and social proof polemics. Triggers massive comment wars and viral shares."
    },
    "fooh_surreal": {
        "name": "CGI / FOOH Surreal 3D Spectacle",
        "mic_anchor": "None (Atmospheric city audio)",
        "lighting": "Golden hour sunlight matching real-world sun angle with dynamic soft penumbra cast shadows",
        "lens": "24mm wide architectural lens, deep depth of field, natural phone sensor grain",
        "camera_rig": "Handheld smartphone shot looking up at iconic landmark or street setting",
        "audio_specs": "Realistic urban ambient hum, distant traffic, sub-bass rumble of giant object",
        "psychology": "Uncanny reality gap ('Is this real or fake?'). Highest organic share rate."
    },
    "asmr_unboxing": {
        "name": "ASMR / Tactile Unboxing Demo",
        "mic_anchor": "Binaural stereo microphones placed 10cm from packaging",
        "lighting": "High-key clean tabletop studio lighting with sharp specular highlights on product box",
        "lens": "100mm macro prime lens, razor-sharp focus on textured paper, embossing, and seal peel",
        "camera_rig": "Top-down 9:16 flat-lay overhead rig, transitioning into 45-degree macro push-in",
        "audio_specs": "High-fidelity tactile Foley (box tearing, magnetic lid snap, fluid spray)",
        "psychology": "Mirror neuron activation and sensory satisfaction. Dominates impulse buy conversions."
    },
    "green_screen": {
        "name": "Green Screen Reaction / News Breakdown",
        "mic_anchor": "Wireless clip-on mic on creator chest",
        "lighting": "Soft ring light on creator, background displaying high-contrast screenshot or article",
        "lens": "35mm vlog camera, creator positioned in bottom-left third",
        "camera_rig": "Locked tripod with creator actively pointing gestures at background headlines and stats",
        "audio_specs": "Energetic, urgent conversational delivery with subtle tape-stop audio drops",
        "psychology": "Receipt validation and objective proof. Supreme objection-handling asset."
    }
}

HOOK_ARCHETYPES = {
    "contrarian": {
        "hook_title": "Contrarian / Threat Hook",
        "visual_cue": "Extreme crash zoom into stressed subject face, shaking head with intense conviction.",
        "audio_cue": "Loud muffled sub-bass impact (sub-hit) + dramatic pitch riser."
    },
    "numerical_outcome": {
        "hook_title": "Specific Metric / Outcome Hook",
        "visual_cue": "Bold kinetic typography bursting on screen with 3D counter spinning up to exact number.",
        "audio_cue": "Rapid high-frequency whoosh + mechanical cash register / notification ping."
    },
    "curiosity_gap": {
        "hook_title": "Curiosity Loophole Hook",
        "visual_cue": "Subject leans into handheld phone camera with conspiratorial whisper posture, eyes engaged.",
        "audio_cue": "Subtle tape-stop audio glitch, intimate room tone."
    },
    "pov_realism": {
        "hook_title": "Organic POV Hook",
        "visual_cue": "Organic first-person POV shot, natural hand gestures with ambient backdrop.",
        "audio_cue": "Ambient room tone, subtle incoming message chime, lo-fi beat swell."
    }
}

PRODUCT_TYPE_ALIASES = {
    "saas": "saas_web",
    "web": "saas_web",
    "app": "mobile_app",
    "mobile": "mobile_app",
    "ecommerce": "ecommerce_physical",
    "ecom": "ecommerce_physical",
    "physical": "ecommerce_physical",
    "auto": "automotive",
    "car": "automotive",
    "fashion": "fashion_apparel",
    "apparel": "fashion_apparel",
    "health": "health_longevity",
    "fitness": "health_longevity",
    "creator": "influencer_creator",
    "influencer": "influencer_creator",
    "personal": "influencer_creator",
    "education": "education_course",
    "course": "education_course",
}


def parse_product_type_arg(raw_type: str) -> str:
    """Normalizes product type aliases (matching orchestrate.py) and validates against ARCHETYPES."""
    key = (raw_type or "mobile_app").strip().lower()
    norm = PRODUCT_TYPE_ALIASES.get(key, key)
    if norm in ARCHETYPES:
        return norm
    raise argparse.ArgumentTypeError(f"Bilinmeyen ürün tipi: '{raw_type}'. Geçerliler: {', '.join(ARCHETYPES.keys())}")


# Cross-skill bridge: maps video-script-architect's 7 hook archetypes onto prompt generator's 4 canonical cue templates
HOOK_TYPE_ALIASES = {
    "barrier_removal": "numerical_outcome",
    "time_compression": "numerical_outcome",
    "excuse_busting": "contrarian",
    "controversial": "contrarian",
    "paradox_question": "curiosity_gap",
    "generational_gap": "curiosity_gap",
    "identity_first": "pov_realism",
}


def normalize_hook_type(raw_hook: str) -> str:
    """Maps either canonical prompt hook types or video-script-architect archetypes to a valid HOOK_ARCHETYPES key."""
    key = (raw_hook or "contrarian").strip().lower()
    if key in HOOK_ARCHETYPES:
        return key
    if key in HOOK_TYPE_ALIASES:
        return HOOK_TYPE_ALIASES[key]
    return "contrarian"


def parse_hook_type_arg(raw_hook: str) -> str:
    """Argparse validator accepting both 4 prompt archetypes and 7 video-script-architect archetypes."""
    key = (raw_hook or "contrarian").strip().lower()
    if key in HOOK_ARCHETYPES or key in HOOK_TYPE_ALIASES:
        return key
    valid = sorted(set(HOOK_ARCHETYPES.keys()) | set(HOOK_TYPE_ALIASES.keys()))
    raise argparse.ArgumentTypeError(f"Bilinmeyen kanca tipi: '{raw_hook}'. Geçerliler: {', '.join(valid)}")

BANNED_WORDS = [
    "photorealistic", "ultra realistic", "hyperrealistic", "4k", "8k", "trending on artstation",
    "unreal engine 5", "octane render", "cinematic lighting", "beautiful", "amazing", "cool",
    "masterpiece", "award winning", "stunning"
]

NEGATIVE_PROMPTS = {
    "google_flow_veo": "cartoon, low resolution, blurry screen, melted text, fake gibberish typography, warped buttons, deformed fingers, extra thumbs, ceiling glare, whitewash reflections, digital noise, jerky camera, jitter, plastic skin, robotic voice, voice pitch drift, foreign accent in Turkish, garbled syllables, voice synthesizer glitch, alien vocal pitch, stuttering, vocal distortion",
    "higgsfield": "face distortion, eye wandering, prompt crowding, logo melting, morphing geometry, text hallucinations, deformed hands, duplicate limbs, frame flicker, low quality compression artifacts, robotic voice, voice drifting, synthetic pitch glitch, garbled Turkish words",
    "kling_seedance": "static frame, flickering pixels, unnatural anatomy, missing fingers, floating limbs, blurred brand name, washed out colors, chaotic camera motion, stutter, unnatural robotic voice, pitch changes, robotic syllables, voice drifting"
}

def count_words(text: str) -> int:
    return len([w for w in text.strip().split() if w])


_TR_VOWELS = set("aeıioöuüAEIİOÖUÜâîûÂÎÛ")


def count_turkish_syllables(text: str) -> int:
    """Estimate Turkish/English spoken syllable count for clip duration budgeting."""
    cleaned = re.sub(r"https?://\S+", "", text or "")
    syl = sum(1 for ch in cleaned if ch in _TR_VOWELS)
    # Count digits/acronyms that have no Turkish vowels (e.g. '2', '100', 'CTA')
    digits = re.findall(r"\d+", cleaned)
    syl += sum(max(1, min(3, len(d))) for d in digits)
    return max(syl, count_words(cleaned))


def estimate_clip_duration_sec(
    script_line: str,
    is_final_loop: bool = False,
    min_sec: int = 6,
    max_sec: int = 9,
) -> tuple[int, float]:
    """
    Dynamically calculate optimal Google Flow Omni 1.2 Flash target clip duration (seconds)
    from spoken word & Turkish syllable count so Flow neither defaults to 15s/60cr nor clips tail words.
    Live-calibrated from Video 36 (41 syl -> 7s / 6.74s; 44-45 syl -> 8s / 7.44-7.48s).
    Returns: (target_clip_sec: int, finish_before_sec: float)
    """
    words = count_words(script_line)
    syllables = count_turkish_syllables(script_line)
    # Punctuation stop pauses (., !, ?, ;, :) add natural ~0.09s breaths
    stops = len(re.findall(r"[.!?;:]", script_line or ""))
    # Empirical Omni 1.2 Flash speech rate (Video 36 5/5 calibration): ~6.75 syl/s + 0.35s onset/breath margin
    raw_sec = (syllables / 6.75) + 0.35 + min(0.36, stops * 0.09)
    if is_final_loop:
        raw_sec += 0.35
    target = int(math.ceil(raw_sec))
    target = max(min_sec, min(max_sec, target))
    finish_before = round(max(target - 0.5, target * 0.92), 1)
    return target, finish_before

def get_dynamic_hook_script(hook_type: str, name: str, p_type: str, value_prop: str, custom_hook: str = None) -> str:
    """Dynamically generates a high-retention Turkish hook script tailored to the niche."""
    if custom_hook and custom_hook.strip():
        return custom_hook.strip()

    clean_vp = value_prop.strip().rstrip(".")

    if hook_type == "contrarian":
        if p_type == "automotive":
            return f"İkinci el araç alırken satıcının lafına güvenmeyi derhal bırakın! 2026'da {clean_vp} için tek bir yol var."
        elif p_type == "influencer_creator":
            return f"Sosyal medyada duyduğunuz o klasik tavsiyeleri derhal unutun! {clean_vp} konusunda kimse bu gerçeği söylemiyor."
        elif p_type in ("saas_web", "mobile_app"):
            return f"Hâlâ saatlerinizi alan eski yöntemlerle mi uğraşıyorsunuz? 2026'da {clean_vp} için tek bir kestirme yol var."
        elif p_type == "health_longevity":
            return f"Yorgun uyanmayı ve verimsiz günleri kader sanmayı derhal bırakın! {clean_vp} için bu kuralı bilmeniz şart."
        elif p_type == "education_course":
            return f"Ezbere dayalı eski çalışma tekniklerini derhal bırakın! 2026'da {clean_vp} başarmanın tek bir kanıtlanmış yolu var."
        else:
            return f"Eski ve zaman kaybettiren yöntemlere güvenmeyi derhal bırakın! 2026'da {clean_vp} sağlamanın tek bir yolu var."

    elif hook_type == "numerical_outcome":
        if p_type == "influencer_creator":
            return f"Sadece 7 gün içinde {clean_vp} sonucuna nasıl ulaştık? Kimse bu pratik yöntemi açıkça anlatmıyor."
        elif p_type == "automotive":
            return f"Sadece 30 saniye içinde 120 bin liralık gizli masraftan nasıl kurtulduk? Kimse bu yöntemi anlatmıyor."
        elif p_type == "saas_web":
            return f"Haftada tam 15 saat tasarruf ederek {clean_vp} sonucuna nasıl ulaştık? İşte kimsenin anlatmadığı yöntem."
        else:
            return f"Sadece saniyeler içinde {clean_vp} etkisine nasıl ulaştık? Kimse bu pratik yöntemi anlatmıyor."

    elif hook_type == "curiosity_gap":
        if p_type == "influencer_creator":
            return f"İçerik üreticilerinin ve uzmanların sizden sakladığı çok önemli bir sır var: {clean_vp}."
        elif p_type == "automotive":
            return f"Oto galericilerin ve ekspertizlerin sizden sakladığı bir yapay zeka sırrı var ve bunu bilmek şart."
        else:
            return f"Sektördeki çoğu uzmanın sizden sakladığı çok önemli bir yapay zeka sırrı var: {clean_vp}."

    elif hook_type == "pov_realism":
        if p_type == "influencer_creator":
            return f"POV: {clean_vp} için her yolu denedin ama nihayet işe yarayan tek formülü keşfettin..."
        elif p_type == "automotive":
            return f"POV: Beğendiğin arabayı almaya gittin ama satıcıya sormadan önce cebinden {name}'ı çıkardın..."
        else:
            return f"POV: {name} ile tanıştın ve {clean_vp} artık tek dokunuşla çözülüyor..."

    return f"Dikkat! {clean_vp} konusunda bildiğiniz her şeyi unutun."

def load_blueprint_context(blueprint_path) -> dict:
    """Loads reverse-engineered video DNA from video-analyze blueprint.json."""
    if not blueprint_path:
        return {}
    p = Path(blueprint_path)
    if not p.exists():
        raise FileNotFoundError(f"Blueprint JSON bulunamadı: {p}")
    with open(p, "r", encoding="utf-8") as f:
        bp = json.load(f)

    meta = bp.get("metadata", {})
    speech = bp.get("speech_analysis", {})
    cloning = bp.get("cloning_template", {})
    shots = bp.get("shots", [])

    target_dur = float(cloning.get("target_duration_sec") or meta.get("duration") or 18.0)
    target_wpm = float(cloning.get("target_wpm") or speech.get("wpm") or 150.0)
    if target_wpm <= 0:
        target_wpm = 150.0
    recommended_parts = max(1, min(12, int(math.ceil(target_dur / 9.5))))

    vdna = bp.get("visual_dna", {}) if isinstance(bp.get("visual_dna"), dict) else {}
    kpi = bp.get("kpi_metrics", {}) if isinstance(bp.get("kpi_metrics"), dict) else {}
    narc = bp.get("narrative_arc_analysis", {}) if isinstance(bp.get("narrative_arc_analysis"), dict) else {}
    avg_shot = kpi.get("avg_shot_duration_sec")

    # Align detected_edit_style threshold with decide_edit_style.py:
    # - requires status == "ANALYZED" and not is_novel_format
    # - >= 70% for threejs_diorama, >= 75% for all other registered styles
    detected_style = ""
    vdna_status = vdna.get("status")
    vdna_matched = (vdna.get("matched_style") or "").strip()
    vdna_conf = int(vdna.get("match_confidence") or 0)
    vdna_novel = bool(vdna.get("is_novel_format", False))
    if vdna_status == "ANALYZED" and vdna_matched and vdna_matched != "none":
        if vdna_matched == "threejs_diorama" and vdna_conf >= 70:
            detected_style = vdna_matched
        elif not vdna_novel and vdna_conf >= 75:
            detected_style = vdna_matched

    cand_slug = str((vdna.get("novel_style_candidate") or {}).get("slug", "")).strip()
    recommended_preset = None
    if cand_slug in ("story_arc_dark_split", "split_graphic_talking_head") or (
        vdna.get("visual_medium") == "mixed_hybrid"
        and vdna.get("has_screen_ui_overlay")
        and not vdna.get("has_diegetic_screen")
    ):
        recommended_preset = "split_graphic_talking_head"

    return {
        "source_blueprint": str(p),
        "reference_file": meta.get("file_name", p.stem),
        "target_duration_sec": round(target_dur, 2),
        "target_wpm": round(target_wpm, 1),
        "recommended_parts": recommended_parts,
        "shot_count": len(shots),
        "avg_shot_duration_sec": avg_shot,
        "hook_transcript_excerpt": (speech.get("full_text") or "")[:180].strip(),
        "speech_onset_latency": speech.get("speech_onset_latency", 0.0),
        "visual_dna": vdna,
        "arc_pattern": narc.get("arc_pattern"),
        "recommended_visual_preset": recommended_preset,
        "recommended_source_mode": cloning.get("recommended_source_mode"),
        "detected_edit_style": detected_style,
    }


def sanitize_flow_dialogue_for_safety(script_line: str, apply_safe_rewrites: bool = False) -> tuple[str, list[str]]:
    """
    Runs machine-readable `guardrails.json` phonetic rewrites (e.g. 'Skill' -> 'Skil'),
    policy-risk warnings, and room-hallucination trigger checks ONLY inside Flow prompts.
    Keep original `script_line` intact for subtitles/HUD.
    """
    rewritten, notes, _ = lint_and_sanitize_flow_dialogue(
        script_line, apply_safe_rewrites=apply_safe_rewrites
    )
    return rewritten, notes


_GENERIC_ACTION_PREFIXES = (
    "engaging expressive gestures",
    "clear analytical hand gestures",
    "natural conversational hand gestures",
    "confident expressive explanatory gestures",
)


def infer_camera_framing(scene_hint: str = "", scene_ref: str = "") -> str:
    """Infers whether framing is high-angle elevated studio vs standard eye-level."""
    combined = f"{scene_hint or ''} {scene_ref or ''}".lower()
    if any(tok in combined for tok in ("high-angle", "high_angle", "elevated", "piano", "overhead", "üstten")):
        return "high_angle"
    return "eye_level"


def build_interactive_performance_cues(
    part_num: int,
    total_parts: int,
    script_line: str,
    is_final_loop: bool = False,
    camera_framing: str = "auto",
    scene_ref: str = "",
    scene_hint: str = "",
) -> dict:
    """Builds whole-speech 2-beat chest-level choreography, framing-safe eye lock, and @Me-safe vocal emotion (#55)."""
    framing = camera_framing if camera_framing in ("high_angle", "eye_level") else infer_camera_framing(scene_hint, scene_ref)
    eye_lock = (
        "glancing up toward high camera, natural eye blinks"
        if framing == "high_angle"
        else "direct camera eye contact, natural eye blinks"
    )

    txt = (script_line or "").strip()
    low = txt.lower()
    is_final = bool(is_final_loop or part_num == total_parts)

    if ":" in txt and any(k in low for k in ("şimdi bak", "bak", "adım", "kural", "sıfırdan", "katman", "kart", "look")):
        gesture_beats = "seated chest-level gestures: raised index-finger micro-pause on cue, then two-hand layered shaping"
        vocal_emotion = "brief pause on colon cue, then genuine enthusiastic discovery"
    elif "?" in txt or any(k in low for k in ("sence", "yoksa", "hangisi", "which")):
        gesture_beats = "seated chest-level gestures: crisp one-hand question beat, then balanced two-palm contrast"
        vocal_emotion = "curious engaging inflection contrasting both options"
    elif part_num == 1:
        gesture_beats = "seated chest-level gestures: quick open-hand contrast rejecting old habit, then confident emphasis"
        vocal_emotion = "crisp energetic contrast turning into focused conviction"
    elif is_final or any(k in low for k in ("yoruma", "yorum", "yaz", "aşağıya", "kaydet", "comment")):
        gesture_beats = "seated chest-level gestures: open-hand step-by-step shaping, calm neutral ending posture"
        vocal_emotion = "conversational cadence shifts stressing key emphasis smoothly"
    else:
        gesture_beats = "seated chest-level gestures: steady eye-lock beat, then two-hand step-by-step shaping"
        vocal_emotion = "conversational cadence shifts stressing key action verbs"

    return {
        "camera_framing": framing,
        "eye_lock": eye_lock,
        "gesture_beats": gesture_beats,
        "vocal_emotion": vocal_emotion,
        "compact_choreography": f"{eye_lock}, {gesture_beats}",
    }


def build_clean_scene_ref_flow_prompt(
    part_num: int,
    total_parts: int,
    scene_ref: str,
    voice_clone: str,
    action_summary: str,
    script_line: str,
    is_final_loop: bool = False,
    p1_lead_in: str = "",
    camera_framing: str = "auto",
    scene_hint: str = "",
) -> str:
    """
    Anti-Hallucination Dual-Tag Google Flow prompt builder (Omni 1.2 Flash 6-8s, compact <=1030 chars).
    - Uses `generate_video_with_references` (combines @scene_ref + @Me voice clone).
    - Adds whole-speech framing-safe eye lock, 2-beat chest-level gestures, and @Me-safe vocal emotion (#55).
    - Strictly bans on-screen text/captions and preserves exact verbatim dialogue under policy guardrails.
    """
    ref_tag = scene_ref.strip()
    voice_tag = (voice_clone or "@Me").strip()
    safe_line, _ = sanitize_flow_dialogue_for_safety(script_line)
    raw_action = (action_summary or "").strip()
    perf = build_interactive_performance_cues(
        part_num=part_num,
        total_parts=total_parts,
        script_line=safe_line,
        is_final_loop=is_final_loop,
        camera_framing=camera_framing,
        scene_ref=ref_tag,
        scene_hint=scene_hint,
    )
    use_upgraded = (not raw_action) or any(raw_action.lower().startswith(px) for px in _GENERIC_ACTION_PREFIXES)
    chosen_action = perf["gesture_beats"] if use_upgraded else raw_action
    safe_action, _ = sanitize_action_summary(chosen_action)
    target_sec, finish_before = estimate_clip_duration_sec(safe_line, is_final_loop=is_final_loop)
    loop_cue = " Rising unfinished pitch on final word for seamless loop." if is_final_loop else ""
    no_opening_sfx = " NO opening 00:00 SFX." if part_num == 1 else ""
    if perf["camera_framing"] == "high_angle":
        return (
            f"STATIC HIGH-ANGLE ELEVATED CAMERA SHOT looking down from above at the seated speaker, matching 100% of the FIRST attached photo's elevated camera position, generous empty top-third headroom above hair, lighting, outfit, and non-mirrored background layout; "
            f"NEVER level camera to eye-level, NEVER zoom tighter, NEVER crop top headroom, NEVER mirror sides, NEVER invent extra items; STRICTLY NO on-screen text, NO subtitles, NO captions.\n"
            f"Speaker: {voice_tag} seated in that exact elevated high-angle frame and outfit from the FIRST photo (natural voice: {perf['vocal_emotion']}), speaking at 00:00.00 zero delay ({target_sec}s, 155 WPM finishing before 0{finish_before:.1f}s), no music.\n"
            f"Choreography: {perf['eye_lock']}, {safe_action}.{no_opening_sfx}{loop_cue}\n"
            f"Turkish dialogue: \"{safe_line}\""
        )
    return (
        f"Generate 1 vertical 9:16 video ({target_sec}s) using Omni 1.2 Flash via Reference-to-Video (generate_video_with_references) "
        f"with {ref_tag} FIRST (exact framing, scale, lighting, outfit, non-mirrored room layout) "
        f"and {voice_tag} SECOND (speaker in his natural voice: {perf['vocal_emotion']}). "
        f"SCENE LOCK: Match 100% of FIRST photo's framing, lighting, outfit, and non-mirrored room; "
        f"NEVER drop to eye-level, NEVER zoom tighter, NEVER pan up, NEVER mirror sides, NEVER invent extra items; "
        f"STRICTLY NO on-screen text, NO subtitles, NO captions. "
        f"Action: Start speaking immediately at 00:00.00 zero delay ({target_sec}s clip, 155 WPM finishing cleanly before 0{finish_before:.1f}s), "
        f"{perf['eye_lock']}, {safe_action}.{no_opening_sfx}{loop_cue} No background music. "
        f"Exact verbatim Turkish dialogue: \"{safe_line}\""
    )


def build_prompts_manifest(
    data: dict,
    provider: str = "google_flow_browser",
    flow_model: str = "Omni 1.2 Flash",
    higgsfield_model: str = "seedance_2_0",
    flow_ingredient: str = "",
    scene_ref: str = "",
    reference_images=None,
    editing_engine: str = "auto",
    edit_style: str = "auto",
    blueprint_context=None,
    source_mode: str = "auto",
    visual_preset: str = "",
) -> dict:
    """Builds the machine-readable prompts.json v4.0 manifest for autonomous orchestration."""
    refs = [str(r) for r in (reference_images or []) if str(r).strip()]
    p_type = data.get("product_type", "mobile_app")
    resolved_style = normalize_edit_style(edit_style or data.get("edit_style", "auto"))
    style_profile = get_edit_style_profile(resolved_style)
    bp_ctx = blueprint_context if isinstance(blueprint_context, dict) else {}
    resolved_preset = (visual_preset or data.get("visual_preset") or bp_ctx.get("recommended_visual_preset") or "").strip()
    resolved_source_mode = (source_mode if source_mode and source_mode != "auto" else data.get("source_mode") or bp_ctx.get("recommended_source_mode") or "ai_clips")
    if resolved_source_mode == "real_camera_or_multipart":
        resolved_source_mode = "ai_clips"

    if editing_engine == "auto":
        if resolved_style != "talking_head_hud" or (edit_style and edit_style != "auto"):
            recommended_engine = style_profile.get("engine", "viral_engine")
        elif p_type in ("saas_web",) and data.get("video_format") in ("green_screen", "fooh_surreal"):
            recommended_engine = "hyperframes"
        else:
            recommended_engine = style_profile.get("engine", "viral_engine")
    else:
        recommended_engine = editing_engine

    manifest_parts = []
    flow_safety_notes = []
    guardrails = load_guardrails()
    for p in data.get("parts", []):
        p_num = int(p["part_number"])
        _, part_notes = sanitize_flow_dialogue_for_safety(p["script_line"])
        prompt_lint = lint_flow_prompt(
            p["google_flow_veo_prompt"],
            has_scene_ref=bool(scene_ref and scene_ref.strip()),
            guardrails=guardrails,
        )
        for note in part_notes:
            flow_safety_notes.append(f"Part {p_num}: {note}")
        for viol in prompt_lint.get("violations", []):
            flow_safety_notes.append(f"Part {p_num} [VIOLATION:{viol.get('rule_id')}]: {viol.get('message')}")
        manifest_parts.append({
            "part_number": p_num,
            "target_file": f"part{p_num}.mp4",
            "phase_name": p["phase_name"],
            "goal": p["goal"],
            "target_duration": p["target_duration"],
            "script_line": p["script_line"],
            "word_count": p["word_count"],
            "google_flow_prompt": p["google_flow_veo_prompt"],
            "higgsfield_prompt": p["higgsfield_mcsl_prompt"],
            "reference_images": refs,
            "flow_ingredient": flow_ingredient.strip() if flow_ingredient else "",
            "scene_ref": scene_ref.strip() if scene_ref else "",
            "continuity_anchors": p.get("continuity_anchors", {}),
            "action_handoff": p.get("action_handoff", {}),
            "flow_safety_notes": part_notes,
            "guardrail_lint": prompt_lint,
            "status": "pending",
        })

    return {
        "schema_version": "4.0",
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "project": {
            "product_name": data["product_name"],
            "product_type": p_type,
            "video_format": data["video_format"],
            "edit_style": resolved_style,
            "edit_style_title": style_profile.get("route_label", resolved_style),
            "visual_preset": resolved_preset or None,
            "source_mode": resolved_source_mode,
            "closing_mode": data.get("closing_mode", "loop"),
            "value_proposition": data["value_proposition"],
            "hook_archetype": data["hook_archetype"],
            "aspect_ratio": data["aspect_ratio"],
            "parts_count": data["parts_count"],
            "total_estimated_duration": data["total_estimated_duration"],
            "infinite_loop": data["infinite_loop"],
            "loop_archetype": data["loop_archetype"],
            "loop_bridge_phrase": data["loop_bridge_phrase"],
            "character_profile": data["character_profile"],
        },
        "blueprint": blueprint_context or {},
        "generation": {
            "default_provider": provider,
            "source_mode": resolved_source_mode,
            "max_clips_per_browser_turn": 1,
            "strict_part_continuity_gate": resolved_source_mode != "real_camera",
            "aroll_clips_required": bool(style_profile.get("aroll_clips_required", True)),
            "google_flow": {
                "url": "https://flow.google.com",
                "model": flow_model,
                "fallback_model": "Veo 3.1 - Lite",
                "aspect_ratio": data["aspect_ratio"],
                "outputs_per_prompt": 1,
                "flow_ingredient": flow_ingredient.strip() if flow_ingredient else "",
                "scene_ref": scene_ref.strip() if scene_ref else "",
                "recommended_backdrop": style_profile.get("recommended_backdrop", "studio_room"),
                "reference_images": refs,
                "confirm_before_generating": "Always",
                "safety_notes": flow_safety_notes,
            },
            "higgsfield": {
                "model": higgsfield_model,
                "aspect_ratio": data["aspect_ratio"],
                "reference_images": refs,
            },
            "hero_keyframe_prompt": data["hero_keyframe_image_prompt_flux_midjourney"],
        },
        "editing": {
            "engine": editing_engine,
            "recommended_engine": recommended_engine,
            "edit_style": resolved_style,
            "edit_style_title": style_profile.get("route_label", resolved_style),
            "visual_preset": resolved_preset or None,
            "motion_block": (
                "video-edit/motion/blocks/story-arc-chart/story-arc-chart.html"
                if resolved_preset == "split_graphic_talking_head"
                else None
            ),
            "aroll_clips_required": bool(style_profile.get("aroll_clips_required", True)),
            "requires_composition": bool(style_profile.get("requires_composition", False) or resolved_preset == "split_graphic_talking_head"),
            "voice_source": "real_camera_single_take" if resolved_source_mode == "real_camera" else style_profile.get("voice_source", "aroll_lip_sync"),
            "default_crf": int(style_profile.get("default_crf", 14)),
            "config_file": "video_config.json",
            "min_virality_score": 90,
        },
        "parts": manifest_parts,
    }


def _parse_parts_arg(raw_parts: str) -> int:
    """Validates --parts between 1 and 12 (up to ~120s story arc multi-part production)."""
    try:
        val = int(raw_parts)
    except (TypeError, ValueError):
        raise argparse.ArgumentTypeError(f"Geçersiz parça sayısı: '{raw_parts}' (1-12 tam sayı beklenir).")
    if not (1 <= val <= 12):
        raise argparse.ArgumentTypeError(f"Parça sayısı 1 ile 12 arasında olmalı (verilen: {val}).")
    return val


def _build_extension_part_entry(
    *,
    p_num: int,
    total_parts: int,
    name: str,
    clean_vp: str,
    p_type: str,
    fmt: dict,
    char_desc: str,
    clothing_anchor: str,
    env_anchor: str,
    hero_env: str,
    p1_script: str,
    custom_script: str,
    infinite_loop: bool,
    loop_bridge_phrase: str,
    scene_ref: str,
    voice_clone: str,
    resolved_source_mode: str,
) -> dict:
    """Builds Part 3..N entries uniformly: intermediate sawtooth Peak/Release beats and final Payoff+CTA closing."""
    is_final = (p_num == total_parts)
    is_peak = (p_num % 2 == 1)

    if custom_script and custom_script.strip():
        part_script = custom_script.strip()
    elif is_final:
        if infinite_loop:
            if p_type == "influencer_creator":
                part_script = f"Daha fazla tüyo ve ücretsiz rehber için videoyu hemen kaydedin ve takipte kalın! {loop_bridge_phrase}"
            elif p_type == "saas_web":
                part_script = f"Ekibinizi hızlandırmak ve verimliliği artırmak için {name}'ı hemen deneyin! {loop_bridge_phrase}"
            elif p_type == "automotive":
                part_script = f"Sürpriz masraflara veda etmek için {name}'ı hemen App Store ve Google Play'den indirin! {loop_bridge_phrase}"
            else:
                part_script = f"Siz de hemen {clean_vp} avantajından yararlanmak için {name}'ı ücretsiz deneyin! {loop_bridge_phrase}"
        else:
            if p_type == "influencer_creator":
                part_script = "Tüm bu sistemi kendi içeriklerinde uygulamak için videoyu kaydet ve yorumlara KATIL yaz, linki hemen göndereyim."
            elif p_type == "automotive":
                part_script = f"Sürpriz masraflara veda etmek için {name}'ı hemen App Store ve Google Play'den ücretsiz indir ve dene."
            else:
                part_script = f"Zaman kaybetmeden {name}'ı hemen dene, yorumlara REHBER yaz, bağlantı sana doğrudan gelsin."
    else:
        if is_peak:
            beat_templates = [
                f"Ama asıl fark tam burada başlıyor: ilk beş saniyeden sonra gelen sert zıtlık {name} ile dikkati tekrar 90'a fırlatır.",
                f"Peki asıl kritik kırılma ne mi? İzleyici tam çıkacakken yeni bir kanıt ve beklenmedik bakış açısıyla merakı tazelersin.",
                f"İşte pek çok kişinin atladığı üçüncü zirve: büyük sonucu tek seferde değil, küçük sarsıcı darbelerle peş peşe vermektir.",
            ]
        else:
            beat_templates = [
                f"Şimdi nefes payı ver: gerilimi kısa süre düşürüp {name} ile somut çıktıyı sade bir grafikle gözler önüne ser.",
                "Ardından kısa bir çözüm nefesi gelir; çünkü aralıksız yükleme izleyiciyi yorar, ritimli iniş çıkışsa sonuna kadar tutar.",
                "Tam bu aşamada görsel sahneyi bölüp net adım göstererek karmaşık fikri herkesin uygulayabileceği sadeliğe indirirsin.",
            ]
        part_script = beat_templates[((p_num - 3) // 2) % len(beat_templates)]

    loop_audio_context = ""
    if infinite_loop and is_final:
        if part_script.endswith("."):
            part_script = part_script[:-1] + "--"
        elif not (part_script.endswith("--") or part_script.endswith("?") or part_script.endswith("...")):
            part_script = part_script + "--"
        p1_lead_in = p1_script.split(".")[0].strip() if "." in p1_script else p1_script[:60].strip()
        last_words = " ".join(part_script.replace("--", "").split()[-3:]).rstrip(".,?!")
        loop_audio_context = (
            f"CRITICAL AUDIO CONTEXT & INTONATION RULE: This clip forms an INFINITE LOOP. "
            f"The final words \"{last_words}--\" DO NOT END THE SENTENCE. They connect directly to Part 1 opening line: \"{p1_lead_in}\". "
            f"Maintain a rising, suspended comma intonation without dropping pitch. "
        )

    safe_speech, _ = sanitize_flow_dialogue_for_safety(part_script)
    if voice_clone and voice_clone.strip():
        voice_directive = f"Voice Source (STRICT RULE): MANDATORY USE of {voice_clone.strip()} avatar voice clone. Dialogue by {voice_clone.strip()}: '{safe_speech}'."
    elif is_final:
        voice_directive = f"Native audio: Soft ambient synth riser + crystal confirmation ping. 30ms anti-pop audio ramp. Speech delivery: '{safe_speech}'."
    else:
        voice_directive = f"Native audio: Clean studio room acoustics, steady conversational pacing. Speech delivery: '{safe_speech}'."

    word_cnt = count_words(part_script)
    is_final_loop = bool(is_final and infinite_loop)

    if scene_ref and scene_ref.strip():
        p1_lead_for_loop = p1_script.split(".")[0].strip() if "." in p1_script else p1_script[:60].strip()
        veo_prompt = build_clean_scene_ref_flow_prompt(
            part_num=p_num,
            total_parts=total_parts,
            scene_ref=scene_ref,
            voice_clone=voice_clone or "@Me",
            action_summary="",
            script_line=part_script,
            is_final_loop=is_final_loop,
            p1_lead_in=p1_lead_for_loop,
            scene_hint=hero_env,
        )
    else:
        loop_action = (
            " In the final 1.5 seconds, subject posture smoothly resets to neutral listening pose matching Part 1 Frame 0 to create an infinite loop."
            if is_final_loop
            else ""
        )
        cam_line = (
            "Medium-wide frontal camera pull-out, smooth stabilization."
            if is_final
            else ("Subtle 1.12x gimbal push-in holding steady eye contact." if is_peak else "1.00x balanced medium chest-up framing, smooth gimbal lock.")
        )
        veo_prompt = (
            f"Format: {fmt['name']}. Clip Duration: 8 to 10 seconds. 9:16 Vertical. "
            f"Subject Anchor: EXACT MATCH {char_desc}. Same clothing and posture as Part {p_num - 1}. "
            f"Environment: EXACT MATCH {hero_env}. "
            f"Camera: {cam_line} "
            f"Action: ACTION STARTS AT 00:00.00 WITH ZERO DELAY. Continues seamlessly from Part {p_num - 1}. "
            f"STRICTLY NO on-screen text, NO subtitles, NO captions. Subject delivers message with total authenticity and clarity."
            f"{loop_action} {loop_audio_context}{voice_directive}"
        )

    higgs_prompt = (
        f"[Model: Gemini Omni / Veo 3.1 / Higgsfield Seedance] "
        f"[Part: {p_num} of {total_parts} (8-10s)] "
        f"[Format: {fmt['name']}] "
        f"[Subject: Locked character from Part 1..{p_num - 1} ({char_desc})] "
        f"[Action: {'Direct CTA' + (', resets posture in last 1.5s for seamless infinite loop' if is_final_loop else '') if is_final else ('Sawtooth peak contrast delivery' if is_peak else 'Calm visual release delivery')}]."
    )

    if is_final:
        phase_name = "Final CTA & Sonsuz Döngü (Infinite Loop)" if infinite_loop else "Final Payoff & Clean Desire CTA"
        goal = (
            "Aksiyon çağrısını tetiklemek ve videoyu başa bağlamak."
            if infinite_loop
            else "Ana çıktıyı netleştirip tek kelimelik yorum/kayıt CTA aksiyonunu almak."
        )
        end_action = (
            "Son 1.5 saniyede Part 1'in ilk karesindeki bakış ve baş pozisyonuna döner (SSIM >= 0.85 Loop Match)."
            if infinite_loop
            else "Sıcak ve kendinden emin ifadeyle CTA'yı tamamlar."
        )
        match_note = (
            f"Cümlenin sonundaki '{loop_bridge_phrase}', Part 1 kancasına kesintisiz bağlanır."
            if infinite_loop
            else "Temiz CTA kapanışı; zorunlu döngü dikişi yok."
        )
    else:
        cycle_idx = (p_num - 2)
        phase_name = f"Sawtooth {'Peak' if is_peak else 'Release'} #{cycle_idx} (Story Arc Re-Hook)"
        goal = (
            f"Parça {p_num}: Dikkati tekrar 90/100 seviyesine zıplatan zıtlık/kanıt tepesi."
            if is_peak
            else f"Parça {p_num}: İzleyiciyi yormadan somut değer ve nefes payı sunan Release bloğu."
        )
        end_action = f"Part {p_num + 1} geçişi için kesintisiz bakış ve eller açık vücut dili devri yapar."
        match_note = f"Part {p_num + 1} ile ~30ms akustik miks ve sıfır ölü hava üzerinden bağlanır."

    dur_label = (
        "~8 - 9s konuşma dilimi (real_camera tek çekim beat)"
        if resolved_source_mode == "real_camera"
        else "8 - 10 saniye (Gemini Omni 1.2 Flash Kısıtı: Max 10s)"
    )

    return {
        "part_number": p_num,
        "target_duration": dur_label,
        "phase_name": phase_name,
        "goal": goal,
        "recording_mode": resolved_source_mode,
        "script_line": part_script,
        "word_count": word_cnt,
        "recommended_pace": "150 WPM (~8.5 saniye konuşma süresi)",
        "google_flow_veo_prompt": veo_prompt,
        "higgsfield_mcsl_prompt": higgs_prompt,
        "continuity_anchors": {
            "character": char_desc,
            "clothing": clothing_anchor,
            "environment": env_anchor,
            "lighting": "Aynı stüdyo aydınlatması",
            "lens": "35mm geniş açı",
        },
        "action_handoff": {
            "start_frame_action": f"Part {p_num - 1} kapanış duruşundan kesintisiz devam eder.",
            "end_frame_action": end_action,
            "match_cut_note": match_note,
        },
    }


def compile_multipart_package(
    name, p_type, value_prop, engine, hook_type, aspect_ratio,
    video_format="auto", parts=2, character_profile="",
    infinite_loop=True, loop_archetype="syntactic_question",
    custom_p1="", custom_p2="", custom_p3="", custom_p4="", hook_text="",
    scene_desc="", motion_track=True, voice_desc="", voice_clone="",
    scene_ref="", blueprint_context=None, edit_style="auto",
    source_mode="auto", visual_preset="", closing_mode="loop",
    custom_parts=None,
):
    archetype = ARCHETYPES.get(p_type, ARCHETYPES["mobile_app"])
    requested_hook_type = (hook_type or "contrarian").strip().lower()
    resolved_hook_type = normalize_hook_type(requested_hook_type)
    hook = HOOK_ARCHETYPES.get(resolved_hook_type, HOOK_ARCHETYPES["contrarian"])
    bp_ctx = blueprint_context if isinstance(blueprint_context, dict) else {}
    resolved_preset = (visual_preset or bp_ctx.get("recommended_visual_preset") or "").strip()
    if (not edit_style or edit_style == "auto") and resolved_preset == "split_graphic_talking_head":
        edit_style = "hybrid_talking_head_motion"
    resolved_edit_style = normalize_edit_style(edit_style)
    edit_profile = get_edit_style_profile(resolved_edit_style)
    resolved_source_mode = source_mode if source_mode and source_mode != "auto" else (bp_ctx.get("recommended_source_mode") or "ai_clips")
    if resolved_source_mode == "real_camera_or_multipart":
        resolved_source_mode = "ai_clips"
    effective_infinite_loop = False if closing_mode == "clean_cta" else bool(infinite_loop)
    infinite_loop = effective_infinite_loop

    if video_format == "auto":
        if p_type == "influencer_creator":
            chosen_format = "fake_podcast" if resolved_hook_type in ("contrarian", "curiosity_gap") else "ugc_confession"
        elif p_type == "education_course":
            chosen_format = "green_screen" if resolved_hook_type == "contrarian" else "ugc_confession"
        elif p_type == "mobile_app":
            chosen_format = "fake_podcast" if resolved_hook_type == "contrarian" else "ugc_confession"
        elif p_type == "automotive":
            chosen_format = "ugc_confession"
        elif p_type == "ecommerce_physical":
            chosen_format = "asmr_unboxing"
        elif p_type == "fashion_apparel":
            chosen_format = "street_interview"
        else:
            chosen_format = "ugc_confession"
    else:
        chosen_format = video_format

    fmt = FORMAT_TEMPLATES.get(chosen_format, FORMAT_TEMPLATES["ugc_confession"])
    char_desc = character_profile.strip() if character_profile.strip() else archetype.get("default_character", "Güvenilir, dinamik ve profesyonel kişi")

    # Strict Voice Lock anchor
    if voice_desc and voice_desc.strip():
        v_lock = voice_desc.strip()
    elif p_type == "influencer_creator":
        v_lock = "Authentic personal voice of the avatar: warm, natural conversational Turkish male baritone, 100% stable pitch, authentic native Turkish diction, zero foreign accent, zero robotic vocoder glitch"
    else:
        v_lock = "Natural native Turkish speech, consistent warm tone, clear pronunciation, zero robotic artifact"

    # Select loop bridge
    bridge_options = LOOP_BRIDGES.get(loop_archetype, LOOP_BRIDGES["syntactic_question"])
    loop_bridge_phrase = bridge_options.get(p_type, "Peki siz ne yapardınız?")

    parts_list = []
    clean_vp = value_prop.strip().rstrip(".")

    # Context-aware continuity anchors & scene locks
    if scene_desc and scene_desc.strip():
        env_anchor = scene_desc.strip()
        clothing_anchor = "Şık minimalist günlük kıyafet, sade ve marka logosuz"
    elif p_type == "influencer_creator":
        clothing_anchor = "Şık minimalist günlük kıyafet / bisiklet yaka tişört, sade ve marka logosuz"
        if resolved_edit_style == "hybrid_talking_head_motion":
            env_anchor = "Mat krem nötr stüdyo arka planı (hybrid_talking_head_motion kağıt-kolaj B-Roll dünyasıyla ton uyumlu editorial 9:16 kadraj)"
        else:
            env_anchor = "Estetik modern içerik stüdyosu / akustik ahşap çıtalar veya minimalist ofis"
    elif p_type == "automotive":
        clothing_anchor = "Koyu füme polo tişört / minimalist ceket, sade ve marka logosuz"
        env_anchor = "Aydınlık oto garajı / atölye veya profesyonel showroom, sabit derinlik"
    elif p_type == "saas_web":
        clothing_anchor = "Minimalist koyu renk triko / ceket, profesyonel ve sade"
        env_anchor = "Modern teknoloji ofisi / cam ve ahşap detaylı aydınlık çalışma alanı"
    else:
        clothing_anchor = "Minimalist ceket veya polo tişört, sade ve marka logosuz"
        env_anchor = "Modern profesyonel stüdyo veya aydınlık çalışma ortamı, sabit derinlik"

    # Universal Archetype-Aware Camera Motion Tracking & Transition Configuration
    if motion_track:
        if p_type == "influencer_creator":
            if "desk" in scene_desc.lower() or "above" in scene_desc.lower() or "keyboard" in scene_desc.lower() or not scene_desc:
                camera_directive_veo = "Camera: Dynamic motion-tracking 35mm lens looking slightly down from above (creator desk POV). The camera smoothly motion-tracks the avatar's subtle head turns and facial conversational tilts with organic gimbal micro-damping, maintaining eye-contact alignment and centered framing while preserving background geometry with subtle realistic parallax."
                camera_directive_higgs = "Dynamic 35mm motion-tracking locked to avatar head turns and conversational tilts, subtle organic gimbal damping"
            else:
                camera_directive_veo = "Camera: Dynamic motion-tracking 35mm f/1.8 lens. The camera smoothly motion-tracks the creator's conversational head tilts and gestures with organic gimbal micro-damping, maintaining eye-contact alignment and centered framing while locking background environment geometry."
                camera_directive_higgs = "Dynamic 35mm motion-tracking locked to creator conversational movements, subtle organic gimbal damping"
        elif p_type in ("mobile_app", "saas_web"):
            camera_directive_veo = "Camera: Dynamic macro-stabilized 45-degree angle tracking camera. The camera smoothly motion-tracks hand movements, screen orientation, and finger-to-glass interactions with organic gimbal micro-damping, maintaining sharp centered framing on the UI while preserving room background geometry with zero edge warping."
            camera_directive_higgs = "Dynamic macro tracking locked to hand and screen UI gestures, organic gimbal stabilization"
        elif p_type in ("ecommerce_physical", "fashion_apparel"):
            camera_directive_veo = "Camera: Dynamic orbital arc tracking camera (85mm cinema prime). The camera smoothly tracks subject motion and tactile product handling with commercial robotic arm precision and organic gimbal micro-damping, maintaining razor-sharp focus on details while locking studio geometry with zero distortion."
            camera_directive_higgs = "Robotic motion-tracking locked to product handling and subject motion, studio gimbal stabilization"
        elif p_type == "automotive":
            camera_directive_veo = "Camera: Dynamic low-angle tracking dolly push-in (35mm lens). The camera smoothly motion-tracks the expert's natural walking steps and vehicle contours with organic gimbal micro-damping, keeping subject and vehicle centered while locking garage/showroom geometry with zero warping."
            camera_directive_higgs = "Dynamic low-angle tracking locked to presenter movements around vehicle, organic gimbal stabilization"
        elif p_type in ("education_course", "health_longevity"):
            camera_directive_veo = "Camera: Dynamic 50mm instructional tracking camera. The camera smoothly motion-tracks the presenter's subtle head turns and explanatory hand gestures with organic gimbal micro-damping, maintaining eye-contact alignment and centered framing while locking background environment geometry."
            camera_directive_higgs = "Dynamic 50mm motion-tracking locked to presenter gestures and head movements, organic gimbal damping"
        else:
            camera_directive_veo = "Camera: Dynamic motion-tracking 35mm lens. The camera smoothly motion-tracks the subject's subtle head turns and natural gestures with organic gimbal micro-damping, maintaining eye-contact alignment and centered framing while preserving background geometry with subtle realistic parallax."
            camera_directive_higgs = "Dynamic 35mm motion-tracking locked to subject head turns and natural gestures, organic gimbal damping"
    else:
        camera_directive_veo = f"Camera: {archetype['camera_rig']}. {archetype['lens']}."
        camera_directive_higgs = f"{archetype['lens']}, locked static tripod"

    # --- PART 1 (00:00 - 00:08-10s) : Kanca & Problem ---
    if custom_p1 and custom_p1.strip():
        p1_script = custom_p1.strip()
    elif hook_text and hook_text.strip():
        p1_script = hook_text.strip()
    else:
        p1_script = get_dynamic_hook_script(resolved_hook_type, name, p_type, value_prop)

    p1_words = count_words(p1_script)
    if p1_words < 18:
        if p_type == "influencer_creator":
            p1_script += f" Çünkü eski alışkanlıklar hem zamanınızı hem de potansiyelinizi tüketiyor."
        elif p_type == "saas_web":
            p1_script += f" Çünkü manuel süreçler şirketinize her gün binlerce lira kaybettiriyor."
        else:
            p1_script += f" Çünkü eski yöntemler hem paranızı hem de vaktinizi çalıyor."
    elif p1_words > 24:
        words = p1_script.split()
        p1_script = " ".join(words[:24])
    if parts == 1 and infinite_loop:
        if p1_script.endswith("."):
            p1_script = p1_script[:-1] + "--"
        elif not (p1_script.endswith("--") or p1_script.endswith("?") or p1_script.endswith("...")):
            p1_script = p1_script + "--"
    p1_words = count_words(p1_script)

    if p_type == "influencer_creator":
        p1_action_veo = f"Looking up at camera above, gestures expressively while speaking into microphone, turning head subtly left and right. Crash zoom into creator face with intense concern and focused conviction."
        p1_action_higgs = f"Zero dead-air pattern interrupt hook at 00:00.00. Gestures expressively at camera, eye-level vlog focus."
        p1_handoff_end = "Karakter kameraya doğru samimi bir jest yapar, Part 2 çözümüne geçiş için elini hafifçe kaldırır."
    else:
        p1_action_veo = f"Crash zoom into subject face with intense concern, {hook['visual_cue']}. Subject gestures with hand toward a troubled scenario before reaching into pocket for smartphone."
        p1_action_higgs = f"Zero dead-air pattern interrupt hook at 00:00.00. {hook['visual_cue']}. Reaches into pocket to pull out smartphone at second 8."
        p1_handoff_end = "Karakter akıllı telefonunu göğüs hizasına kaldırır, başparmağı ekran üzerindedir (Match-cut pozisyonu)."

    safe_p1_speech, _ = sanitize_flow_dialogue_for_safety(p1_script)
    if voice_clone and voice_clone.strip():
        p1_voice_directive = (
            f"Voice Source (STRICT RULE): MANDATORY USE of {voice_clone.strip()} avatar voice clone. "
            f"Strictly use {voice_clone.strip()} voice, DO NOT generate generic synthetic voice. Zero voice drift. "
            f"Dialogue by {voice_clone.strip()}: '{safe_p1_speech}'."
        )
    else:
        p1_voice_directive = (
            f"Acoustic & Voice Lock: STRICT RULE: The speaker MUST strictly use the avatar's authentic voice timbre and cadence ({v_lock}). "
            f"Pitch, cadence, and vocal energy must remain 100% consistent with zero drift, zero robotic vocoder glitch, and crystal clear native Turkish diction. "
            f"Audio & Foley: Immediate 00:00 50Hz sub-bass impact thump (-2dB) + {hook['audio_cue']} Native speech delivery: '{safe_p1_speech}'."
        )

    if scene_ref and scene_ref.strip():
        p1_veo = build_clean_scene_ref_flow_prompt(
            part_num=1, total_parts=parts, scene_ref=scene_ref, voice_clone=voice_clone or "@Me",
            action_summary="",
            script_line=p1_script, is_final_loop=(parts == 1 and infinite_loop),
            scene_hint=scene_desc or env_anchor,
        )
    else:
        p1_veo = (
            f"Format: {fmt['name']}. Clip Duration: 8 to 10 seconds. "
            f"Subject Anchor & Avatar Lock: {char_desc}. 100% facial identity match, exact hairstyle, skin texture, and clothing consistency across parts. Natural hand holding prop without finger distortion or morphing. "
            f"Environment Anchor & Scene Lock: {env_anchor}. 100% spatial and architectural consistency with user reference scene. Fixed background geometry with ZERO drifting, warping, or furniture morphing. "
            f"{camera_directive_veo} "
            f"Action: ACTION AND DIALOGUE START IMMEDIATELY AT 00:00.00 WITH ZERO DELAY. Speaker begins speaking in first 0.05s. "
            f"STRICTLY NO on-screen text, NO subtitles, NO captions. "
            f"{p1_action_veo} "
            f"{p1_voice_directive}"
        )

    p1_higgs = (
        f"[Model: Gemini Omni / Veo 3.1 / Higgsfield Seedance] "
        f"[Part: 1 of {parts} (8-10s)] "
        f"[Format: {fmt['name']}] "
        f"[Subject: Locked Avatar {char_desc}] "
        f"[Scene Lock: 100% Fixed {env_anchor}] "
        f"[Camera: {camera_directive_higgs}] "
        f"[Action: {p1_action_higgs}]."
    )

    parts_list.append({
        "part_number": 1,
        "target_duration": "8 - 10 saniye (Gemini Omni Kısıtı: Max 10s)",
        "phase_name": "Kanca & Problem Tanımı (Pattern Interrupt & Pain Point)",
        "goal": "İlk 2 saniyede başparmağı durdurmak (Thumb-Stop), bilişsel açık yaratmak.",
        "script_line": p1_script,
        "word_count": p1_words,
        "recommended_pace": "150 WPM (~8.5 saniye konuşma süresi, kesintisiz)",
        "google_flow_veo_prompt": p1_veo,
        "higgsfield_mcsl_prompt": p1_higgs,
        "continuity_anchors": {
            "character": char_desc,
            "clothing": clothing_anchor,
            "environment": env_anchor,
            "scene_lock": "100% sabit mekan geometrisi (Kullanıcı sahnesi kilitli; mobilyalar, ışıklar ve arka plan kaymaz/deforme olmaz)",
            "camera_motion_track": "Kafa hareketlerine kilitli organik gimbal motion-tracking",
            "lighting": "3200K sıcak ana ışık + arkada hafif camgöbeği kicker rim ışığı",
            "lens": "35mm f/1.8 sığ alan derinliği, sabit optik profil"
        },
        "action_handoff": {
            "start_frame_action": "Karakter kameraya şaşkın ve uyarıcı bir ifadeyle bakar (Nötr başlangıç pozisyonu).",
            "end_frame_action": p1_handoff_end,
            "match_cut_note": "Part 1'in son karesindeki duruş ve bakış, Part 2'nin ilk karesiyle birebir aynı eksende olmalıdır."
        }
    })

    # --- PART 2 (08-10s - 16-20s) : Çözüm Demo & Sonsuz Döngü ---
    if parts >= 2:
        if custom_p2 and custom_p2.strip():
            p2_script = custom_p2.strip()
        elif parts == 2:
            if infinite_loop:
                if p_type == "influencer_creator":
                    p2_base = f"İşte bu yüzden ben her gün bu sistemi uyguluyorum. Siz de profilimdeki bağlantıdan ücretsiz rehberi inceleyin!"
                elif p_type == "saas_web":
                    p2_base = f"{name} ile tüm iş akışınızı dakikalar içinde otomatikleştirin. {name}'ı hemen ücretsiz deneyin!"
                elif p_type == "automotive":
                    p2_base = f"{name} gizli riskleri saniyeler içinde eler. {name}'ı hemen ücretsiz indirin!"
                else:
                    p2_base = f"{name} ile {clean_vp} artık saniyeler içinde mümkün. {name}'ı hemen ücretsiz deneyin!"

                p2_script = f"{p2_base} {loop_bridge_phrase}"
                p2_w = count_words(p2_script)
                if p2_w < 18:
                    if p_type == "influencer_creator":
                        p2_script = f"İşte tam bu yüzden ben yıllardır bu yöntemi uyguluyorum. Siz de hemen profilimdeki rehberden başlayın! {loop_bridge_phrase}"
                    elif p_type == "saas_web":
                        p2_script = f"{name} yapay zeka ile tüm işlerinizi otomatikleştirip zaman kazandırır. Hemen ücretsiz deneyin! {loop_bridge_phrase}"
                    else:
                        p2_script = f"{name} yapay zeka ile tüm zorlukları tek tıkla çözer. {name}'ı hemen ücretsiz deneyin! {loop_bridge_phrase}"
                elif p2_w > 24:
                    words = p2_script.split()
                    p2_script = " ".join(words[:24])
            else:
                if p_type == "influencer_creator":
                    p2_script = f"Ben tüm bu yöntemi adım adım profilimdeki linke ekledim. Hemen kaydedip uygulamaya başlayabilirsiniz!"
                elif p_type == "automotive":
                    p2_script = f"{name} ile tek tuşla tüm geçmişi ve gizli riskleri saniyeler içinde cebinize indirin. Hemen ücretsiz indirin!"
                else:
                    p2_script = f"{name} ile tek tuşla tüm süreci saniyeler içinde cebinize indirin. Hemen ücretsiz deneyin!"
        else:
            # parts >= 3
            if p_type == "influencer_creator":
                p2_script = f"İşte tam burada asıl püf nokta devreye giriyor. Doğru stratejiyi kurduğunuzda her şey kendiliğinden akmaya başlıyor."
            elif p_type == "saas_web":
                p2_script = f"İşte tam burada {name} devreye giriyor. Tek bir tıkla tüm karmaşık verileri ve analizleri saniyeler içinde önünüze getiriyor."
            elif p_type == "automotive":
                p2_script = f"İşte tam burada {name} devreye giriyor. Tek bir tuşla aracın tüm hasar geçmişini, tramerini ve piyasa değerini saniyeler içinde önünüze getiriyor."
            else:
                p2_script = f"İşte tam burada {name} devreye giriyor. Tek bir tuşla tüm süreci optimize ederek en iyi sonucu saniyeler içinde önünüze getiriyor."

        p2_words = count_words(p2_script)

        loop_veo_directive = ""
        loop_audio_context_p2 = ""
        if parts == 2 and infinite_loop:
            if p2_script.endswith("."):
                p2_script = p2_script[:-1] + "--"
            elif not (p2_script.endswith("--") or p2_script.endswith("?") or p2_script.endswith("...")):
                p2_script = p2_script + "--"

            p1_lead_in = p1_script.split('.')[0].strip() if '.' in p1_script else p1_script[:60].strip()
            p2_last_words = " ".join(p2_script.replace("--", "").split()[-3:]).rstrip(".,?!")
            loop_audio_context_p2 = (
                f"CRITICAL AUDIO CONTEXT & INTONATION RULE: This clip forms an INFINITE LOOP. "
                f"The final words \"{p2_last_words}--\" DO NOT END THE SENTENCE. They are an unfinished dependent clause "
                f"directly connected to Part 1 opening line: \"{p1_lead_in}\". "
                f"Vocal Cadence: On \"{p2_last_words}\", DO NOT DROP PITCH. Maintain a rising, suspended comma intonation "
                f"with anticipation, as if about to immediately deliver the next sentence without concluding breath. "
            )
            loop_veo_directive = (
                " In the final 1.5 seconds, subject smoothly resets posture, arms, and camera eye-contact "
                "to the exact center-framed neutral position of Part 1 Frame 0 (SSIM >= 0.85 loop anchor). "
                "Native audio tail has a 30ms anti-pop zero-crossing fade leading seamlessly into Part 1 Frame 0 sub-bass thump."
            )

        safe_p2_speech, _ = sanitize_flow_dialogue_for_safety(p2_script)
        if voice_clone and voice_clone.strip():
            p2_voice_directive = f"Voice Source (STRICT RULE): MANDATORY USE of {voice_clone.strip()} avatar voice clone. EXACT MATCH same cloned voice from Part 1. Dialogue by {voice_clone.strip()}: '{safe_p2_speech}'."
        elif p_type == "influencer_creator":
            p2_voice_directive = f"Acoustic & Voice Lock: STRICT RULE: EXACT MATCH avatar voice from Part 1 ({v_lock}). Zero vocal timbre shift, zero pitch drifting, 100% voice identity continuity. Native audio: Warm vocal presence, crisp room acoustics. Speech delivery: '{safe_p2_speech}'."
        else:
            p2_voice_directive = f"Native audio: {archetype['audio'].format(name=name)}. Speech delivery: '{safe_p2_speech}'."

        if scene_ref and scene_ref.strip():
            p1_lead_for_loop = p1_script.split('.')[0].strip() if '.' in p1_script else p1_script[:60].strip()
            p2_veo = build_clean_scene_ref_flow_prompt(
                part_num=2, total_parts=parts, scene_ref=scene_ref, voice_clone=voice_clone or "@Me",
                action_summary="",
                script_line=p2_script, is_final_loop=(parts == 2 and infinite_loop), p1_lead_in=p1_lead_for_loop,
                scene_hint=scene_desc or env_anchor,
            )
            p2_higgs = (
                f"[Model: Omni 1.2 Flash / Veo 3.1 / Higgsfield Seedance] "
                f"[Part: 2 of {parts} (8s)] [SceneRef: {scene_ref}] [Action: Expressive step-one explanation]."
            )
        elif p_type == "influencer_creator":
            p2_loop_posture = (
                " In the final 1.5 seconds, subject smoothly resets posture, head, and camera eye-contact to the exact center-framed neutral position of Part 1 Frame 0 (SSIM >= 0.85 loop anchor)."
                if (parts == 2 and infinite_loop) else ""
            )
            p2_veo = (
                f"Format: {fmt['name']}. Clip Duration: 8 to 10 seconds. "
                f"Subject Anchor & Avatar Lock: EXACT MATCH {char_desc}. Same clothing, same hair, same face as Part 1. "
                f"Environment Anchor & Scene Lock: EXACT MATCH {env_anchor}. Same lighting, same furniture and fixed room architecture as Part 1. Zero background drift. "
                f"{camera_directive_veo} "
                f"Action: Continues seamlessly from Part 1 end frame. STRICTLY NO on-screen text, NO subtitles, NO captions. Creator speaks with high enthusiasm and warmth, turning head naturally while maintaining eye contact with camera. "
                f"Subject looks directly at camera with broad confident smile.{p2_loop_posture}{loop_veo_directive} "
                f"{loop_audio_context_p2}{p2_voice_directive}"
            )
            p2_higgs = (
                f"[Model: Gemini Omni / Veo 3.1 / Higgsfield Seedance] "
                f"[Part: 2 of {parts} (8-10s)] "
                f"[Format: {fmt['name']}] "
                f"[Subject: Locked Avatar from Part 1 ({char_desc})] "
                f"[Scene Lock: EXACT MATCH {env_anchor}] "
                f"[Camera: {camera_directive_higgs}] "
                f"[Action: Breaks down solution passionately, smiles warmly at lens.{' Resets posture to Part 1 Frame 0 neutral pose in last 1.5s for loop' if (parts == 2 and infinite_loop) else ''}]."
            )
        else:
            p2_veo = (
                f"Format: {fmt['name']}. Clip Duration: 8 to 10 seconds. "
                f"Subject Anchor: EXACT MATCH {char_desc}. Same clothing, hair and beard as Part 1. "
                f"Environment Anchor & Scene Lock: EXACT MATCH {env_anchor}. "
                f"{camera_directive_veo} "
                f"Action: Continues seamlessly from Part 1 end frame. Subject's thumb taps the primary action button on {name} UI. "
                f"{archetype['hardware_screen'].format(name=name)}. {archetype['metaphor'].format(name=name)}. "
                f"Subject looks back up at camera with triumphant relief and broad confident smile.{loop_veo_directive} "
                f"{loop_audio_context_p2}{p2_voice_directive}"
            )
            p2_higgs = (
                f"[Model: Gemini Omni / Veo 3.1 / Higgsfield Seedance] "
                f"[Part: 2 of {parts} (8-10s)] "
                f"[Format: {fmt['name']}] "
                f"[Subject: Locked character from Part 1 ({char_desc})] "
                f"[Scene Lock: EXACT MATCH {env_anchor}] "
                f"[Camera: {camera_directive_higgs}] "
                f"[Action: Taps {name} UI button, screen emits confirmation glow, subject smiles directly at lens.{' Resets posture to Part 1 Frame 0 neutral pose in last 1.5s for loop' if (parts == 2 and infinite_loop) else ''}]."
            )

        parts_list.append({
            "part_number": 2,
            "target_duration": "8 - 10 saniye (Gemini Omni Kısıtı: Max 10s)",
            "phase_name": "Ürün Sihri & Çözüm Demo" if parts > 2 else "Çözüm & Sonsuz Döngü (Final)",
            "goal": f"Temel değer önerisini ({value_prop}) canlı rahatlama ve çözüm anıyla göstermek.",
            "script_line": p2_script,
            "word_count": p2_words,
            "recommended_pace": "150 WPM (~8.5 saniye konuşma süresi)",
            "google_flow_veo_prompt": p2_veo,
            "higgsfield_mcsl_prompt": p2_higgs,
            "continuity_anchors": {
                "character": char_desc,
                "clothing": clothing_anchor,
                "environment": env_anchor,
                "scene_lock": "100% sabit mekan geometrisi (Kullanıcı sahnesi kilitli; mobilyalar, ışıklar ve arka plan kaymaz/deforme olmaz)",
                "camera_motion_track": "Kafa hareketlerine kilitli organik gimbal motion-tracking",
                "lighting": "Aynı 3200K ana ışık + doğal sıcak ambiyans",
                "lens": "35mm / 50mm sabit optik profil"
            },
            "action_handoff": {
                "start_frame_action": "Part 1'in bittiği el ve vücut açısından pürüzsüz devam eder (Instant Match-cut).",
                "end_frame_action": ("Son 1.5 saniyede Part 1 Frame 0'daki nötr göğüs hizası duruşuna ve bakışına geri döner (Kusursuz Sonsuz Döngü Köprüsü)."
                                     if (parts == 2 and infinite_loop)
                                     else "Karakter kameraya tebessümle bakar ve takip/aksiyon çağrısında bulunur."),
                "match_cut_note": ("Part 2 kapanış sorusu ('" + loop_bridge_phrase + "'), doğrudan Part 1'in ilk repliğine sentaktik ve lirik olarak ulanır (APV > %115 hedefi)."
                                    if (parts == 2 and infinite_loop)
                                    else "Part 2 tamamlandığında video-edit motorunda 30ms ses miksiyle Part 1'e ulanır.")
            }
        })

    if scene_desc and scene_desc.strip():
        hero_env = scene_desc.strip()
    else:
        hero_env = archetype['lighting']

    if p_type == "influencer_creator":
        hero_image_prompt = (
            f"Authentic 4K portrait of content creator, {fmt['name']} setup, {char_desc}, "
            f"delivering an inspiring insight in aesthetic creator studio. "
            f"Setting: {hero_env}, shot on 35mm f/1.8 cinema prime lens, natural skin pores, realistic depth of field, "
            f"editorial commercial lighting, zero blur, sharp focus --ar {aspect_ratio}"
        )
    else:
        hero_image_prompt = (
            f"Commercial 4K photography for AI video generation, {fmt['name']} setup, {char_desc}, "
            f"holding modern titanium smartphone displaying {name} dark mode application interface. "
            f"Setting: {hero_env}, shot on 35mm f/1.8 cinema prime lens, natural skin pores, realistic depth of field, "
            f"editorial commercial lighting, zero blur, sharp focus --ar {aspect_ratio}"
        )

    # --- PART 3..N (16s .. 120s, Opsiyonel) : Sawtooth Story Arc Beats & Final CTA ---
    custom_map = {3: custom_p3, 4: custom_p4}
    if isinstance(custom_parts, dict):
        for k, v in custom_parts.items():
            try:
                custom_map[int(k)] = v
            except (TypeError, ValueError):
                continue

    for p_num in range(3, parts + 1):
        parts_list.append(
            _build_extension_part_entry(
                p_num=p_num,
                total_parts=parts,
                name=name,
                clean_vp=clean_vp,
                p_type=p_type,
                fmt=fmt,
                char_desc=char_desc,
                clothing_anchor=clothing_anchor,
                env_anchor=env_anchor,
                hero_env=hero_env,
                p1_script=p1_script,
                custom_script=str(custom_map.get(p_num) or ""),
                infinite_loop=infinite_loop,
                loop_bridge_phrase=loop_bridge_phrase,
                scene_ref=scene_ref,
                voice_clone=voice_clone,
                resolved_source_mode=resolved_source_mode,
            )
        )

    total_est_seconds = f"{parts * 8} - {parts * 10} saniye"

    return {
        "product_name": name,
        "product_type": p_type,
        "video_format": chosen_format,
        "video_format_details": fmt,
        "edit_style": resolved_edit_style,
        "edit_style_details": edit_profile,
        "visual_preset": resolved_preset or None,
        "source_mode": resolved_source_mode,
        "closing_mode": closing_mode,
        "value_proposition": value_prop,
        "hook_archetype": requested_hook_type,
        "hook_template_archetype": resolved_hook_type,
        "infinite_loop": infinite_loop,
        "loop_archetype": loop_archetype if infinite_loop else "disabled",
        "loop_bridge_phrase": loop_bridge_phrase if infinite_loop else None,
        "aspect_ratio": aspect_ratio,
        "target_engine": engine,
        "parts_count": parts,
        "total_estimated_duration": total_est_seconds,
        "gemini_omni_compliance": "STRICT 8-10s PER CLIP LIMIT ENFORCED (Omni 1.2 Flash / Veo 3.1)",
        "character_profile": char_desc,
        "hero_keyframe_image_prompt_flux_midjourney": hero_image_prompt,
        "blueprint_context": blueprint_context or {},
        "parts": parts_list,
        "negative_prompts": NEGATIVE_PROMPTS,
        "banned_token_guardrails": BANNED_WORDS,
        "voiceover_pacing_guidelines": {
            "tts_provider": "Google AI Studio / Gemini 3.8 Flash TTS (prebuilt or cloned voice)",
            "target_wpm": f"{int(blueprint_context['target_wpm'])} WPM (Blueprint Kalibreli)" if blueprint_context and blueprint_context.get("target_wpm") else "145 - 160 WPM (2.4 - 2.7 words/sec)",
            "words_per_part_target": "18 - 24 kelime (8 - 10 saniyelik klip için matematiksel tavan)",
            "first_word_latency": "< 0.25s (Dead-air ban)"
        }
    }

def format_markdown_output(data: dict) -> str:
    fmt = data["video_format_details"]
    est = data.get("edit_style_details", {}) or {}
    lines = [
        f"# 🎬 Çok Parçalı (Multi-Part 8-10s) AI Video Prompt Paketi: {data['product_name']}",
        f"**Ürün:** `{data['product_name']}` | **Kategori:** `{data['product_type']}` | **Format:** `{fmt['name']}` ({data['aspect_ratio']})",
        f"**Kurgu Rotası (`--edit-style`):** `{data.get('edit_style', 'talking_head_hud')}` — *{est.get('route_label', 'Broadcast HUD Talking-Head')}*",
        f"**Parça Sayısı:** `{data['parts_count']} Parça` | **Toplam Süre:** `{data['total_estimated_duration']}`",
        f"**Gemini Omni Uyumluluğu:** 🟢 Her parça kesinlikle **8 - 10 saniye** aralığında sınırlandırılmıştır.",
        f"**Sonsuz Döngü (Infinite Loop):** {'🟢 Aktif (' + data['loop_archetype'] + ')' if data['infinite_loop'] else '🔴 Devre Dışı'}",
        f"**Karakter Çapası:** *{data['character_profile']}*",
        "",
        "---",
        "",
        "## 🖼️ 1. Hero Başlangıç Karesi Promptu (FLUX.1 Pro / Midjourney v6.1)",
        "> **Kullanım:** Image-to-Video yapmadan önce karakterin yüz hatlarını, kıyafetini ve mekanını dondurmak için 4K başlangıç karesi üretin.",
        "```text",
        data["hero_keyframe_image_prompt_flux_midjourney"],
        "```",
        "",
        "---",
        "",
        f"## 🧩 2. Çok Parçalı Üretim Kılavuzu ({data['parts_count']} Parça / 8-10s)",
        f"> **ÖNEMLİ KURAL:** Gemini Omni Video'da her parçayı aşağıdaki promptlarla tek tek üretin. Çıkan videoları `projects/{data['product_name']}/part1.mp4`, `part2.mp4` olarak kaydedin.",
        ""
    ]

    for p in data["parts"]:
        p_num = p["part_number"]
        lines.extend([
            f"### 📍 PART {p_num}: {p['phase_name']} ({p['target_duration']})",
            f"* **Hedef:** {p['goal']}",
            f"* **Seslendirme Metni ({p['word_count']} Kelime - {p['recommended_pace']}):**",
            f"  > *'{p['script_line']}'*",
            "",
            f"#### 🎥 Gemini Omni / Veo 3.1 Promptu (Part {p_num}):",
            "```text",
            p["google_flow_veo_prompt"],
            "```",
            "",
            f"#### ⚡ Higgsfield MCSLA Promptu (Part {p_num}):",
            "```text",
            p["higgsfield_mcsl_prompt"],
            "```",
            "",
            f"#### ⚓ Part {p_num} Süreklilik ve Geçiş Çapaları (Continuity):",
            f"- **Karakter:** {p['continuity_anchors']['character']}",
            f"- **Kıyafet:** {p['continuity_anchors']['clothing']}",
            f"- **Mekan & Işık:** {p['continuity_anchors']['environment']} ({p['continuity_anchors']['lighting']})",
            f"- **Başlangıç Karesi Eylemi:** {p['action_handoff']['start_frame_action']}",
            f"- **Bitiş Karesi Eylemi (Handoff):** {p['action_handoff']['end_frame_action']}",
            f"- **Match-Cut Notu:** {p['action_handoff']['match_cut_note']}",
            "",
            "---",
            ""
        ])

    if data.get("infinite_loop") and data.get("loop_bridge_phrase"):
        lines.extend([
            "## 🔄 3. Kusursuz Sonsuz Döngü Mimarisi (Seamless Infinite Loop)",
            "```",
            f"[Part {data['parts_count']} Bitişi]                                     [Part 1 Başlangıcı]",
            f"'{data['loop_bridge_phrase']}' ──(DÖNGÜ KÖPRÜSÜ)──> '{data['parts'][0]['script_line'][:35]}...'",
            "         ▲                                                               │",
            "         └───────────────── Algoritmik Döngü (APV > %115) ───────────────┘",
            "```",
            f"- **Sentaktik / Lirik Ulama:** Son parçanın son repliği (`'{data['loop_bridge_phrase']}'`), video başa sardığı anda Part 1'in açılış kancasına kesintisiz bağlanır.",
            "- **Optik Duruş Kilidi (SSIM >= 0.85):** Son 1.5 saniyede karakter Part 1'in ilk karesindeki nötr duruşa ve doğrudan bakış açısına geri döner.",
            "- **Akustik Dikiş:** 30ms sıfır geçişli yumuşak ses rampası ile son kare, 00:00.00 sub-bass darbesine dijital tık/patlama olmadan bağlanır.",
            "",
            "---",
            ""
        ])

    lines.extend([
        f"## 🛠️ {'4' if data.get('infinite_loop') else '3'}. Sonraki Adım: Otomatik Kurgu (`/video-edit`)",
        f"1. Üretilen {data['parts_count']} parçayı şu konuma yerleştirin:",
        f"   - `projects/{data['product_name']}/part1.mp4`",
        f"   - `projects/{data['product_name']}/part2.mp4`",
        f"2. Ardından `/video-create-orchestrator` veya `/video-edit` çalıştırarak:",
        "   - Ölü sessizliklerin budanmasını,",
        "   - 30ms ses geçişiyle kusursuz jump-cut dikişini,",
        "   - Çok satırlı sarılmış dinamik altyazıları,",
        "   - App Store & Google Play rozetlerini ve uygulama logosunu videoya giydirin.",
        "",
        "---",
        "",
        f"## 🚫 {'5' if data.get('infinite_loop') else '4'}. Negatif Promptlar ve Yasaklı Kelime Kalkanı",
        "### Negatif Prompt:",
        "```text",
        data["negative_prompts"]["google_flow_veo"],
        "```",
        "### ⚠️ Yasaklı Kelimeler (Prompt Rot):",
        f"`{', '.join(data['banned_token_guardrails'])}`"
    ])

    return "\n".join(lines)

def main():
    parser = argparse.ArgumentParser(description="AI Video Multi-Part (8-10s) Prompt Generator for Products & Mobile Apps (v2.8)")
    parser.add_argument("--product-name", required=True, help="Name of product or mobile app")
    parser.add_argument("--product-type", type=parse_product_type_arg, default="mobile_app", help="Category archetype (accepts aliases like creator, saas, app)")
    parser.add_argument("--value-prop", required=True, help="Core value proposition or key feature")
    parser.add_argument("--format", choices=["auto", "fake_podcast", "ugc_confession", "street_interview", "fooh_surreal", "asmr_unboxing", "green_screen"], default="auto", help="Video format archetype")
    parser.add_argument("--engine", choices=["google_flow_veo", "higgsfield", "kling_seedance", "all"], default="all")
    parser.add_argument("--hook-type", type=parse_hook_type_arg, default="contrarian", help="Hook archetype (contrarian, numerical_outcome, curiosity_gap, pov_realism or video-script-architect archetypes)")
    parser.add_argument("--aspect-ratio", default="9:16", help="Aspect ratio (default: 9:16 for Reels/TikTok/Shorts)")
    parser.add_argument("--parts", type=_parse_parts_arg, default=None, help="Number of 8-10s video parts (1-12; auto-inferred from --blueprint or defaults to 2)")
    parser.add_argument("--character-profile", default="", help="Custom character anchor description across parts")
    parser.add_argument("--infinite-loop", dest="infinite_loop", action="store_true", default=True, help="Enforce seamless syntactic & visual infinite loop (default: True)")
    parser.add_argument("--no-infinite-loop", dest="infinite_loop", action="store_false", help="Disable infinite loop engineering")
    parser.add_argument("--closing-mode", choices=["loop", "clean_cta"], default="loop", help="Closing CTA strategy: loop or clean_cta (no forced loop bridge)")
    parser.add_argument("--loop-archetype", choices=list(LOOP_BRIDGES.keys()), default="syntactic_question", help="Loop bridge archetype")
    parser.add_argument("--hook-text", default="", help="Custom hook line text for Part 1 (overrides archetype template)")
    parser.add_argument("--custom-p1", default="", help="Custom script for Part 1")
    parser.add_argument("--custom-p2", default="", help="Custom script for Part 2")
    parser.add_argument("--custom-p3", default="", help="Custom script for Part 3")
    parser.add_argument("--custom-p4", default="", help="Custom script for Part 4")
    parser.add_argument("--custom-parts-json", default="", help="Optional JSON dict/list of custom scripts for parts 1..12")
    parser.add_argument("--source-mode", choices=["auto", "ai_clips", "real_camera", "voiceover_tts"], default="auto", help="A-Roll / audio acquisition mode")
    parser.add_argument("--visual-preset", default="", help="Optional visual preset (e.g. split_graphic_talking_head)")
    parser.add_argument("--scene-desc", default="", help="User-provided exact scene/interior description to strictly lock across parts")
    parser.add_argument("--voice-desc", default="", help="Strict voice and timbre description to lock avatar's authentic voice and prevent pitch drifting")
    parser.add_argument("--voice-clone", default="", help="Tagged avatar voice clone (e.g. '@Me') to strictly enforce without synthetic voice conflict")
    parser.add_argument("--motion-track", dest="motion_track", action="store_true", default=True, help="Enable dynamic camera motion-tracking avatar head movements (default: True)")
    parser.add_argument("--no-motion-track", dest="motion_track", action="store_false", help="Disable head motion tracking camera")
    parser.add_argument("--blueprint", default="", help="Optional path to video-analyze blueprint.json to inherit cadence/duration")
    parser.add_argument("--provider", choices=["google_flow_browser", "higgsfield_cli"], default="google_flow_browser", help="Default Stage 2 generation provider in prompts.json")
    parser.add_argument("--flow-model", default="Omni 1.2 Flash", help="Default Google Flow video model (default: Omni 1.2 Flash)")
    parser.add_argument("--higgsfield-model", default="seedance_2_0", help="Default Higgsfield CLI video model")
    parser.add_argument("--flow-ingredient", default="", help="Saved Google Flow voice/avatar ingredient name (e.g. Me / MeAvatar)")
    parser.add_argument("--scene-ref", default="", help="Saved Google Flow visual scene+character reference image tag (e.g. @KARAKTER_VE_ODA_REFERANSI.png) — enables Anti-Hallucination Zero-Re-Description Mode")
    parser.add_argument("--reference-image", action="append", default=[], help="Local reference image path(s) for Image-to-Video / Ingredients")
    parser.add_argument("--edit-style", type=parse_edit_style_arg, default="auto", help="Edit style (auto, talking_head_hud, talking_head_pip, faceless_motion, hybrid_talking_head_motion, threejs_diorama)")
    parser.add_argument("--editing-engine", choices=["auto", "viral_engine", "hyperframes", "hybrid", "remotion"], default="auto", help="Preferred post-production engine")
    parser.add_argument("--manifest", default="", help="Explicit path to write structured prompts.json manifest (defaults to sibling prompts.json when --output is given)")
    parser.add_argument("--no-manifest", action="store_true", help="Disable writing sibling prompts.json manifest")
    parser.add_argument("--output", help="Path to write output markdown or json file")
    parser.add_argument("--json", action="store_true", help="Output raw JSON")
    args = parser.parse_args()

    blueprint_ctx = load_blueprint_context(args.blueprint) if args.blueprint else {}
    resolved_parts = args.parts if args.parts is not None else int(blueprint_ctx.get("recommended_parts") or 2)
    resolved_preset = args.visual_preset.strip() or (blueprint_ctx.get("recommended_visual_preset") or "")
    effective_edit_style = args.edit_style
    if effective_edit_style == "auto" and blueprint_ctx:
        if blueprint_ctx.get("detected_edit_style"):
            effective_edit_style = blueprint_ctx["detected_edit_style"]
        elif isinstance(blueprint_ctx.get("avg_shot_duration_sec"), (int, float)) and blueprint_ctx["avg_shot_duration_sec"] <= 1.85:
            effective_edit_style = "hybrid_talking_head_motion"
    if effective_edit_style == "auto" and resolved_preset == "split_graphic_talking_head":
        effective_edit_style = "hybrid_talking_head_motion"

    custom_parts_map = {}
    if args.custom_parts_json:
        raw_cp = Path(args.custom_parts_json).read_text(encoding="utf-8") if Path(args.custom_parts_json).exists() else args.custom_parts_json
        try:
            parsed_cp = json.loads(raw_cp)
            if isinstance(parsed_cp, dict):
                custom_parts_map = {int(k): str(v) for k, v in parsed_cp.items()}
            elif isinstance(parsed_cp, list):
                custom_parts_map = {idx: str(v) for idx, v in enumerate(parsed_cp, 1)}
        except Exception:
            custom_parts_map = {}

    data = compile_multipart_package(
        name=args.product_name,
        p_type=args.product_type,
        value_prop=args.value_prop,
        engine=args.engine,
        hook_type=args.hook_type,
        aspect_ratio=args.aspect_ratio,
        video_format=args.format,
        parts=resolved_parts,
        character_profile=args.character_profile,
        infinite_loop=args.infinite_loop,
        loop_archetype=args.loop_archetype,
        custom_p1=custom_parts_map.get(1) or args.custom_p1,
        custom_p2=custom_parts_map.get(2) or args.custom_p2,
        custom_p3=custom_parts_map.get(3) or args.custom_p3,
        custom_p4=custom_parts_map.get(4) or args.custom_p4,
        hook_text=args.hook_text,
        scene_desc=args.scene_desc,
        motion_track=args.motion_track,
        voice_desc=args.voice_desc,
        voice_clone=args.voice_clone,
        scene_ref=args.scene_ref,
        blueprint_context=blueprint_ctx,
        edit_style=effective_edit_style,
        source_mode=args.source_mode,
        visual_preset=resolved_preset,
        closing_mode=args.closing_mode,
        custom_parts=custom_parts_map,
    )

    if args.json:
        output_text = json.dumps(data, indent=2, ensure_ascii=False)
    else:
        output_text = format_markdown_output(data)

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(output_text)
        print(f"✅ Multi-part prompt package ({resolved_parts} parts) successfully written to: {out_path}")

        if not args.no_manifest:
            manifest_path = Path(args.manifest) if args.manifest else (out_path.parent / "prompts.json")
            manifest = build_prompts_manifest(
                data=data,
                provider=args.provider,
                flow_model=args.flow_model,
                higgsfield_model=args.higgsfield_model,
                flow_ingredient=args.flow_ingredient,
                scene_ref=args.scene_ref,
                reference_images=args.reference_image,
                editing_engine=args.editing_engine,
                edit_style=effective_edit_style,
                blueprint_context=blueprint_ctx,
                source_mode=args.source_mode,
                visual_preset=resolved_preset,
            )
            with open(manifest_path, "w", encoding="utf-8") as mf:
                json.dump(manifest, mf, indent=2, ensure_ascii=False)
            print(f"✅ Structured autonomous manifest written to: {manifest_path}")
    else:
        if args.manifest and not args.no_manifest:
            manifest_path = Path(args.manifest)
            manifest_path.parent.mkdir(parents=True, exist_ok=True)
            manifest = build_prompts_manifest(
                data=data,
                provider=args.provider,
                flow_model=args.flow_model,
                higgsfield_model=args.higgsfield_model,
                flow_ingredient=args.flow_ingredient,
                scene_ref=args.scene_ref,
                reference_images=args.reference_image,
                editing_engine=args.editing_engine,
                edit_style=effective_edit_style,
                blueprint_context=blueprint_ctx,
                source_mode=args.source_mode,
                visual_preset=resolved_preset,
            )
            with open(manifest_path, "w", encoding="utf-8") as mf:
                json.dump(manifest, mf, indent=2, ensure_ascii=False)
        print(output_text)

if __name__ == "__main__":
    main()
