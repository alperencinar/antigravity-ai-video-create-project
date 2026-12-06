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
        "visual_cue": "Fast punch-in as the subject counts the number off on their fingers, eyes wide.",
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

# Accusative suffix vowel by the last vowel of the word (Turkish 4-way vowel harmony).
_TR_ACC_VOWEL = {"a": "ı", "ı": "ı", "â": "ı", "e": "i", "i": "i", "î": "i", "o": "u", "u": "u", "û": "u", "ö": "ü", "ü": "ü"}
# How Turkish speakers read a final digit / a vowel-less acronym letter (decides harmony + buffer 'y').
_TR_DIGIT_READING = {"0": "sıfır", "1": "bir", "2": "iki", "3": "üç", "4": "dört", "5": "beş", "6": "altı", "7": "yedi", "8": "sekiz", "9": "dokuz"}
_TR_LETTER_READING = {
    "b": "be", "c": "ce", "ç": "çe", "d": "de", "f": "fe", "g": "ge", "ğ": "yumuşak ge", "h": "he", "j": "je",
    "k": "ke", "l": "le", "m": "me", "n": "ne", "p": "pe", "q": "kü", "r": "re", "s": "se", "ş": "şe", "t": "te",
    "v": "ve", "w": "ve", "x": "iks", "y": "ye", "z": "ze",
}


def tr_lower(text: str) -> str:
    """Turkish-aware lowercase ('I' -> 'ı', 'İ' -> 'i')."""
    return (text or "").replace("I", "ı").replace("İ", "i").lower()


def tr_accusative(name: str) -> str:
    """Brand name + apostrophe + accusative suffix with vowel harmony and buffer 'y'.

    Rafta -> Rafta'yı, Masrafo -> Masrafo'yu, Notion -> Notion'u, Bütçem -> Bütçem'i, CRM -> CRM'yi.
    Multi-word names whose last word visibly carries the possessive -sI take buffer 'n'
    (Kahve Dünyası'nı, Türk Kahvesi'ni); plain nouns keep buffer 'y' (Smart Taksi'yi, QR Menü'yü).
    """
    base = (name or "").strip().rstrip(".,!?;:")
    if not base:
        return base
    last_token = re.sub(r"[^\wÇĞİÖŞÜçğıöşüâîû]+$", "", base.split()[-1]) or base.split()[-1]
    spoken = tr_lower(last_token)
    if spoken and spoken[-1].isdigit():
        spoken = _TR_DIGIT_READING.get(spoken[-1], "bir")
    elif last_token.isupper() and not any(ch in _TR_VOWELS for ch in last_token):
        # Vowel-less acronym (CRM, BMW): Turkish reads the last letter by name ("me", "ve").
        spoken = _TR_LETTER_READING.get(spoken[-1], "e")
    last_vowel = next((ch for ch in reversed(spoken) if ch in _TR_ACC_VOWEL), "e")
    suffix = _TR_ACC_VOWEL[last_vowel]
    if spoken and spoken[-1] in _TR_ACC_VOWEL:
        # Compound names whose last word ends in the possessive -sI (vowel + s + high vowel:
        # Kahve Dünyası'nı, Türk Kahvesi'ni) take buffer 'n'. Every other vowel ending takes 'y'
        # (Rafta'yı, Smart Taksi'yi, QR Menü'yü, Kolay Ütü'yü). A consonant-stem possessive such as
        # 'Yemek Sepeti' cannot be told apart from a plain noun by spelling and also gets 'y'.
        is_compound_possessive = (
            len(base.split()) > 1
            and len(spoken) >= 3
            and spoken[-1] in "ıiuü"
            and spoken[-2] == "s"
            and spoken[-3] in _TR_ACC_VOWEL
        )
        suffix = ("n" if is_compound_possessive else "y") + suffix
    return f"{base}'{suffix}"


def script_word_budget(guardrails: dict = None) -> int:
    """Hard per-part spoken word ceiling for an 8 s Flow clip (guardrails.json script_copy.max_words_per_part)."""
    gr = guardrails if isinstance(guardrails, dict) else load_guardrails()
    try:
        return int((gr.get("script_copy") or {}).get("max_words_per_part") or 21)
    except (TypeError, ValueError):
        return 21


# Template lines are kept one word under the hard ceiling so the loop bridge / pauses never overflow it.
_TEMPLATE_WORD_MARGIN = 1
# Value propositions longer than this are never pasted into spoken template lines (they make the line
# unspeakable and blow the 8 s budget); the user is told to pass --custom-pN instead.
_MAX_SPOKEN_VP_WORDS = 7


def spoken_value_prop(value_prop: str, name: str = "") -> str:
    """Returns the value proposition as a short phrase that can follow a colon in speech, or '' when too long."""
    vp = re.sub(r"\s+", " ", (value_prop or "")).strip().rstrip(".!?;:,").strip()
    if not vp or count_words(vp) > _MAX_SPOKEN_VP_WORDS:
        return ""
    first = vp.split()[0]
    keep_case = (
        first.isupper()
        or "'" in first
        or (name and tr_lower(first).startswith(tr_lower(name.split()[0])))
        or not first[1:].islower()
    )
    if not keep_case:
        vp = tr_lower(first[:1]) + vp[1:]
    return vp


# Google Flow Omni 1.2 Flash clips are a hard 8.04 s (SKILL.md rule 1): a template line must be sized at
# <= 8 s by estimate_clip_duration_sec, which then asks Flow to finish speaking by 7.5 s.
CLIP_MAX_SEC = 8


def estimated_line_sec(line: str, is_final_loop: bool = False) -> float:
    """Raw spoken duration of a line as estimate_clip_duration_sec sizes it (before rounding/clamping)."""
    safe, _ = sanitize_flow_dialogue_for_safety(line)
    syllables = count_turkish_syllables(safe)
    stops = len(re.findall(r"[.!?;:]", safe or ""))
    return syllables / 6.75 + 0.35 + min(0.36, stops * 0.09) + (0.35 if is_final_loop else 0.0)


def line_fits_clip(line: str, is_final_loop: bool = False) -> bool:
    """True when the spoken line gets an <= 8 s clip (speech done by 7.5 s) from estimate_clip_duration_sec."""
    safe, _ = sanitize_flow_dialogue_for_safety(line)
    return estimate_clip_duration_sec(safe, is_final_loop=is_final_loop)[0] <= CLIP_MAX_SEC


def pick_line(candidates, max_words: int, is_final_loop: bool = False) -> str:
    """First non-empty candidate within the word budget that also fits one 8 s Flow clip.

    Candidates are listed richest first; a final loop part is measured with its loop tail applied.
    Falls back to the candidate with the shortest estimated duration.
    """
    clean = [c.strip() for c in candidates if c and c.strip()]
    if not clean:
        return ""

    def spoken(cand: str) -> str:
        return _apply_loop_tail(cand) if is_final_loop else cand

    for cand in clean:
        if count_words(cand) <= max_words and line_fits_clip(spoken(cand), is_final_loop=is_final_loop):
            return cand
    return min(clean, key=lambda c: (estimated_line_sec(spoken(c), is_final_loop), count_words(c)))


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
    """Dynamically generates a high-retention Turkish hook script tailored to the niche.

    Template hooks are complete, speakable sentences (first sentence <= 12 words, whole line well under the
    21-word / 8 s budget). The raw value proposition is never pasted in: it is usually a long product
    description that cannot be read aloud as a hook (Part 2 introduces it when it is short enough).
    """
    if custom_hook and custom_hook.strip():
        return custom_hook.strip()

    name_acc = tr_accusative(name)

    if hook_type == "contrarian":
        if p_type == "automotive":
            return "İkinci el araç alırken satıcının lafına güvenmeyi bırakın! Asıl masraf görmediğiniz detaylarda saklı."
        elif p_type == "influencer_creator":
            return "Sosyal medyada duyduğunuz o klasik tavsiyeleri unutun! Kimse size bu gerçeği açıkça söylemiyor."
        elif p_type in ("saas_web", "mobile_app"):
            return "Hâlâ saatlerinizi alan eski yöntemlerle mi uğraşıyorsunuz? Bu işin çok daha kısa bir yolu var."
        elif p_type == "health_longevity":
            return "Yorgun uyanmayı ve verimsiz günleri kader sanmayı bırakın! Sorun çoğu zaman küçük bir alışkanlıkta."
        elif p_type == "education_course":
            return "Ezbere dayalı eski çalışma tekniklerini hemen bırakın! Kalıcı öğrenmenin daha verimli bir yolu var."
        else:
            return "Zaman kaybettiren eski yöntemleri bırakın! Aynı sonuca çok daha kısa yoldan ulaşabilirsiniz."

    elif hook_type == "numerical_outcome":
        if p_type == "influencer_creator":
            return "Sadece yedi günde içerik düzenimi nasıl baştan kurdum? Kimse bu pratik yöntemi açıkça anlatmıyor."
        elif p_type == "automotive":
            return "Sadece 30 saniyede 120 bin liralık gizli masraftan nasıl korunduk? Kimse bu yöntemi anlatmıyor."
        elif p_type == "saas_web":
            return "Haftada tam 15 saati nasıl geri kazandık? İşte kimsenin anlatmadığı yöntem."
        else:
            return "Saatler süren bir işi saniyelere nasıl indirdik? Kimse bu pratik yöntemi anlatmıyor."

    elif hook_type == "curiosity_gap":
        if p_type == "influencer_creator":
            return "İçerik üreticilerinin sizden sakladığı önemli bir sır var. Üstelik düşündüğünüzden çok daha basit."
        elif p_type == "automotive":
            return "Oto galericilerin sizden sakladığı bir sır var. Bunu bilmeden sakın araba almayın."
        else:
            return "Sektördeki çoğu uzmanın sizden sakladığı önemli bir sır var. Üstelik düşündüğünüzden çok daha basit."

    elif hook_type == "pov_realism":
        # The brand name sits in a short opening sentence so multi-word names keep it <= 12 words (Law 10).
        if p_type == "influencer_creator":
            return "POV: Her yolu denedin ama sonunda gerçekten işe yarayan tek formülü keşfettin..."
        elif p_type == "automotive":
            return f"POV: Beğendiğin arabayı almaya gittin. Satıcıya sormadan önce cebinden {name_acc} çıkardın..."
        else:
            return f"POV: {name} ile tanıştın. En sıkıcı işin artık tek dokunuşla çözülüyor..."

    return "Dikkat! Bu konuda bildiğiniz her şeyi unutun."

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
        # SEC-7: structural analysis only — a short hook excerpt, never the reference creator's full script
        "hook_transcript_excerpt": " ".join(
            str(speech.get("hook_excerpt") or speech.get("full_text") or "").split()[:8]
        ),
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
    Anti-Hallucination Dual-Tag Google Flow prompt builder (Omni 1.2 Flash 6-8s, compact: <= 1050 chars for template lines).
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
            f"Speaker: {voice_tag} seated in that exact elevated frame and outfit (natural voice: {perf['vocal_emotion']}), speaking at 00:00.00 zero delay ({target_sec}s, 155 WPM finishing before 0{finish_before:.1f}s), no music.\n"
            f"Choreography: {perf['eye_lock']}, {safe_action}.{no_opening_sfx}{loop_cue}\n"
            f"Turkish dialogue: \"{safe_line}\""
        )
    return (
        f"Generate 1 vertical 9:16 video ({target_sec}s) using Omni 1.2 Flash via Reference-to-Video (generate_video_with_references) "
        f"with {ref_tag} FIRST (scene) "
        f"and {voice_tag} SECOND (speaker in their natural voice: {perf['vocal_emotion']}). "
        f"SCENE LOCK: Match 100% of FIRST photo's framing, scale, lighting, outfit, and non-mirrored room; "
        f"NEVER drop to eye-level, NEVER zoom tighter, NEVER pan up, NEVER mirror sides, NEVER invent extra items; "
        f"STRICTLY NO on-screen text, NO subtitles, NO captions. "
        f"Action: Start speaking immediately at 00:00.00 zero delay ({target_sec}s clip, 155 WPM finishing cleanly before 0{finish_before:.1f}s), "
        f"{perf['eye_lock']}, {safe_action}.{no_opening_sfx}{loop_cue} No background music. "
        f"Exact verbatim Turkish dialogue: \"{safe_line}\""
    )


def build_compact_flow_prompt(
    *,
    part_num: int,
    fmt_name: str,
    char_desc: str,
    env_anchor: str,
    camera: str,
    action: str,
    audio: str,
    voice: str,
    script_line: str,
    is_final_loop: bool = False,
    p1_lead_in: str = "",
) -> str:
    """Compact Google Flow prompt for the no-reference path (no --scene-ref).

    Same contract as build_clean_scene_ref_flow_prompt: one clip duration computed from the spoken
    syllables, the guardrails' required 'STRICTLY NO on-screen text' clause, and the dialogue last under an
    'Exact verbatim Turkish dialogue:' header (lint and repair-prompt split prose/dialogue on it), kept
    near the guardrails' 1050-char limit.
    """
    safe_line, _ = sanitize_flow_dialogue_for_safety(script_line)
    target_sec, finish_before = estimate_clip_duration_sec(safe_line, is_final_loop=is_final_loop)
    continuity = " Same person, outfit, room as Part 1." if part_num > 1 else ""
    loop = ""
    if is_final_loop:
        loop = " Loop: end on a rising, unfinished pitch; in the last 1.5s return to the Part 1 opening pose."
    audio_line = f"Audio: {audio} " if audio else ""
    return (
        f"9:16 vertical video, {target_sec}s, {fmt_name}. "
        f"Subject: {char_desc}.{continuity} "
        f"Setting: {env_anchor}; locked background, no drift. "
        f"Camera: {camera} "
        f"Action: Speaks from 00:00.00, done by {finish_before:.1f}s. {action}{loop} "
        f"STRICTLY NO on-screen text, NO subtitles, NO captions. "
        f"{audio_line}{voice} No background music. "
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
            "script_warnings": list(p.get("script_warnings", [])),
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
            "script_warnings": list(data.get("script_warnings", [])),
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


# Spoken Peak / Release beats for Parts 3..N-1. Every line is a sentence the presenter says to the viewer
# (never an editing note) and stays inside the 8 s word budget.
_PEAK_BEATS = (
    "Ama asıl fark şurada: {name} her adımda size yol gösteriyor, siz sadece sonuca odaklanıyorsunuz.",
    "Peki çoğu insan nerede zaman kaybediyor? Tam da kimsenin fark etmediği o küçük tekrarlarda.",
    "Üstelik asıl sürpriz şu: bunu kullanmak için hiçbir teknik bilgiye ihtiyacınız yok.",
)
_RELEASE_BEATS = (
    "Şimdi bakın: {name} ile sonucu ilk günden net bir şekilde görüyorsunuz.",
    "Kısacası, her gün uğraştığınız o karmaşa artık birkaç basit adıma iniyor.",
    "Adım adım ilerliyorsunuz; her şey sade, anlaşılır ve tamamen sizin kontrolünüzde kalıyor.",
)
_TRY_VERB = {"ecommerce_physical": "hemen keşfedin", "fashion_apparel": "hemen keşfedin"}


def clean_cta_lines(p_type: str, name: str, name_acc: str) -> list:
    """Closing lines for --closing-mode clean_cta, richest first.

    Each one carries an explicit comment CTA in the Flow policy-safe form learned in Video 46 (#61):
    'aşağıya X yazmanız yeterli' instead of 'yoruma X yaz'. The script audit
    (generate_script.audit_script_copy, Law 7) recognises it, so a clean ending needs no loop bridge.
    """
    if p_type == "influencer_creator":
        return [
            "Tüm bu sistemi kendi içeriklerinizde uygulamak için videoyu kaydedin; aşağıya SİSTEM yazmanız yeterli, linki göndereyim.",
            "Videoyu kaydedin; aşağıya SİSTEM yazmanız yeterli, linki hemen göndereyim.",
        ]
    if p_type == "automotive":
        return [
            f"Sürpriz masraflara veda etmek için {name_acc} ücretsiz indirin; aşağıya {name} yazmanız yeterli, linki göndereyim.",
            f"{name_acc} ücretsiz indirin; aşağıya {name} yazmanız yeterli, linki göndereyim.",
            f"Aşağıya {name} yazmanız yeterli, linki hemen göndereyim.",
        ]
    verb = _TRY_VERB.get(p_type, "hemen ücretsiz deneyin")
    return [
        f"Zaman kaybetmeden {name_acc} {verb}; aşağıya {name} yazmanız yeterli, bağlantıyı göndereyim.",
        f"{name_acc} {verb}; aşağıya {name} yazmanız yeterli, bağlantıyı göndereyim.",
        f"Aşağıya {name} yazmanız yeterli, bağlantıyı hemen göndereyim.",
    ]


def _final_cta_line(p_type: str, name: str, name_acc: str, infinite_loop: bool, loop_bridge_phrase: str, max_words: int) -> str:
    """Closing CTA for the last part (loop bridge appended in loop mode), kept inside the word and 8 s budget."""
    if infinite_loop:
        bridge = f" {loop_bridge_phrase}" if loop_bridge_phrase else ""
        if p_type == "influencer_creator":
            base = ["Daha fazla tüyo ve ücretsiz rehber için videoyu hemen kaydedin ve takipte kalın!", "Daha fazla tüyo için videoyu kaydedin ve takipte kalın!", "Videoyu kaydedin!"]
        elif p_type == "saas_web":
            base = [f"Ekibinizi hızlandırmak ve verimliliği artırmak için {name_acc} hemen deneyin!", f"Ekibinizi hızlandırmak için {name_acc} hemen deneyin!", f"{name_acc} hemen ücretsiz deneyin!", f"{name_acc} hemen deneyin!"]
        elif p_type == "automotive":
            base = [f"Sürpriz masraflara veda etmek için {name_acc} hemen App Store ve Google Play'den indirin!", f"{name_acc} hemen ücretsiz indirin!", f"{name_acc} hemen indirin!"]
        else:
            verb = _TRY_VERB.get(p_type, "hemen ücretsiz deneyin")
            base = [f"{name_acc} {verb} ve farkı ilk günden görün!", f"{name_acc} {verb}!", f"{name_acc} hemen deneyin!"]
        return pick_line([b + bridge for b in base], max_words, is_final_loop=True)
    return pick_line(clean_cta_lines(p_type, name, name_acc), max_words)


def _apply_loop_tail(script: str) -> str:
    """Marks a template-generated closing line as an unfinished loop sentence ('--')."""
    if script.endswith(("--", "?", "...")):
        return script
    if script.endswith("."):
        return script[:-1] + "--"
    return script + "--"


def check_custom_script(part_num: int, text: str, max_words: int, is_final: bool = False, infinite_loop: bool = False) -> list:
    """User-supplied lines are used verbatim; this only reports what the old code silently 'fixed'."""
    notes = []
    wc = count_words(text)
    if wc > max_words:
        notes.append(
            f"Part {part_num}: özel metin {wc} kelime; 8 sn'lik Flow klibi için üst sınır {max_words} kelime. "
            "Metin değiştirilmeden kullanıldı; konuşma klibe sığmayabilir, kısaltmanız önerilir."
        )
    elif wc < 12:
        notes.append(
            f"Part {part_num}: özel metin yalnızca {wc} kelime (önerilen 16-20). Metin değiştirilmeden kullanıldı; klip kısa kalabilir."
        )
    if is_final and infinite_loop and not (text.endswith("--") or text.endswith("?") or text.endswith("...")):
        notes.append(
            f"Part {part_num}: sonsuz döngü açık ama özel kapanış metni bir döngü köprüsüyle ('?', '...' veya '--') bitmiyor. "
            "Metin değiştirilmeden kullanıldı."
        )
    return notes


def first_sentence(text: str, max_chars: int = 70) -> str:
    """Opening sentence of a line (used to tie the loop ending back to Part 1)."""
    txt = (text or "").strip()
    head = re.split(r"(?<=[.!?])\s+", txt, maxsplit=1)[0].strip()
    return head if len(head) <= max_chars else head[:max_chars].rsplit(" ", 1)[0]


def duration_label(target_sec: int, resolved_source_mode: str = "ai_clips") -> str:
    """Per-part duration shown in prompts.md; the same number the Flow prompt asks for."""
    if resolved_source_mode == "real_camera":
        return "~8 - 9s konuşma dilimi (real_camera tek çekim beat)"
    return f"{target_sec} saniye (Flow klip hedefi)"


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
    v_lock: str = "",
    max_words: int = 21,
) -> dict:
    """Builds Part 3..N entries uniformly: intermediate sawtooth Peak/Release beats and final Payoff+CTA closing."""
    is_final = (p_num == total_parts)
    is_peak = (p_num % 2 == 1)
    name_acc = tr_accusative(name)
    template_budget = max_words - _TEMPLATE_WORD_MARGIN
    script_warnings = []

    is_custom = bool(custom_script and custom_script.strip())
    if is_custom:
        part_script = custom_script.strip()
        script_warnings = check_custom_script(p_num, part_script, max_words, is_final=is_final, infinite_loop=infinite_loop)
    elif is_final:
        part_script = _final_cta_line(p_type, name, name_acc, infinite_loop, loop_bridge_phrase, template_budget)
    else:
        beats = _PEAK_BEATS if is_peak else _RELEASE_BEATS
        start = ((p_num - 3) // 2) % len(beats)
        rotated = [beats[(start + i) % len(beats)].format(name=name) for i in range(len(beats))]
        part_script = pick_line(rotated, template_budget)

    if infinite_loop and is_final and not is_custom:
        part_script = _apply_loop_tail(part_script)
    p1_lead_in = first_sentence(p1_script)

    word_cnt = count_words(part_script)
    is_final_loop = bool(is_final and infinite_loop)
    safe_speech, _ = sanitize_flow_dialogue_for_safety(part_script)
    target_sec, finish_before = estimate_clip_duration_sec(safe_speech, is_final_loop=is_final_loop)

    if scene_ref and scene_ref.strip():
        veo_prompt = build_clean_scene_ref_flow_prompt(
            part_num=p_num,
            total_parts=total_parts,
            scene_ref=scene_ref,
            voice_clone=voice_clone or "@Me",
            action_summary="",
            script_line=part_script,
            is_final_loop=is_final_loop,
            p1_lead_in=p1_lead_in,
            scene_hint=hero_env,
        )
    else:
        if is_final:
            camera = "Medium-wide frontal pull-out, smooth stabilization."
            action = "Delivers the closing line with calm confidence and open hands."
            audio = "Soft synth riser and confirmation ping, 30ms anti-pop ramp at the end."
        elif is_peak:
            camera = "Subtle 1.12x gimbal push-in holding steady eye contact."
            action = "Leans in slightly with one crisp hand beat on the key word."
            audio = "Clean room acoustics, steady conversational pacing."
        else:
            camera = "1.00x balanced medium chest-up framing, smooth gimbal lock."
            action = "Calm two-hand step-by-step gestures, relaxed shoulders."
            audio = "Clean room acoustics, steady conversational pacing."
        if voice_clone and voice_clone.strip():
            voice = f"Voice: {voice_clone.strip()} voice clone only, the same cloned voice as Part 1."
        else:
            voice = f"Voice: {v_lock or 'natural native Turkish speech'}, same voice as Part 1."
        veo_prompt = build_compact_flow_prompt(
            part_num=p_num,
            fmt_name=fmt["name"],
            char_desc=char_desc,
            env_anchor=env_anchor,
            camera=camera,
            action=action,
            audio=audio,
            voice=voice,
            script_line=part_script,
            is_final_loop=is_final_loop,
            p1_lead_in=p1_lead_in,
        )

    higgs_prompt = (
        f"[Model: Gemini Omni / Veo 3.1 / Higgsfield Seedance] "
        f"[Part: {p_num} of {total_parts} ({target_sec}s)] "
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

    return {
        "part_number": p_num,
        "target_duration": duration_label(target_sec, resolved_source_mode),
        "target_clip_sec": target_sec,
        "phase_name": phase_name,
        "goal": goal,
        "recording_mode": resolved_source_mode,
        "script_line": part_script,
        "word_count": word_cnt,
        "recommended_pace": f"150 WPM (~{finish_before} saniye konuşma süresi)",
        "google_flow_veo_prompt": veo_prompt,
        "higgsfield_mcsl_prompt": higgs_prompt,
        "script_warnings": script_warnings,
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
        v_lock = "the avatar's own warm Turkish voice, stable pitch"
    else:
        v_lock = "natural native Turkish voice, warm and clear"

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
                camera_directive_higgs = "Dynamic 35mm motion-tracking locked to avatar head turns and conversational tilts, subtle organic gimbal damping"
            else:
                camera_directive_higgs = "Dynamic 35mm motion-tracking locked to creator conversational movements, subtle organic gimbal damping"
        elif p_type in ("mobile_app", "saas_web"):
            camera_directive_higgs = "Dynamic macro tracking locked to hand and screen UI gestures, organic gimbal stabilization"
        elif p_type in ("ecommerce_physical", "fashion_apparel"):
            camera_directive_higgs = "Robotic motion-tracking locked to product handling and subject motion, studio gimbal stabilization"
        elif p_type == "automotive":
            camera_directive_higgs = "Dynamic low-angle tracking locked to presenter movements around vehicle, organic gimbal stabilization"
        elif p_type in ("education_course", "health_longevity"):
            camera_directive_higgs = "Dynamic 50mm motion-tracking locked to presenter gestures and head movements, organic gimbal damping"
        else:
            camera_directive_higgs = "Dynamic 35mm motion-tracking locked to subject head turns and natural gestures, organic gimbal damping"
    else:
        camera_directive_higgs = f"{archetype['lens']}, locked static tripod"
    # Short camera line for the compact Flow prompts (no --scene-ref), keeps them near the 1050-char limit.
    if not motion_track:
        compact_camera = "Locked static tripod."
    elif p_type == "influencer_creator":
        compact_camera = "35mm tracking on head turns, gentle gimbal damping."
    elif p_type in ("mobile_app", "saas_web"):
        compact_camera = "45-degree tracking on hands and screen, gimbal-stabilized."
    elif p_type in ("ecommerce_physical", "fashion_apparel"):
        compact_camera = "85mm orbital tracking on product handling."
    elif p_type == "automotive":
        compact_camera = "Low-angle 35mm tracking around the vehicle."
    elif p_type in ("education_course", "health_longevity"):
        compact_camera = "50mm tracking on gestures and head turns."
    else:
        compact_camera = "35mm tracking on head turns and gestures."

    # --- PART 1 (00:00 - 00:08s) : Kanca & Problem ---
    # User-supplied lines (--custom-p1 / --hook-text) are used verbatim: out-of-budget text is reported in
    # script_warnings instead of being padded with a stock sentence or cut mid-sentence.
    max_words = script_word_budget()
    template_budget = max_words - _TEMPLATE_WORD_MARGIN
    name_acc = tr_accusative(name)
    vp_spoken = spoken_value_prop(value_prop, name)
    script_warnings = []
    if not vp_spoken and clean_vp:
        script_warnings.append(
            f"Değer önerisi {count_words(clean_vp)} kelime; konuşma metnine birebir alınmadı "
            f"(şablon en fazla {_MAX_SPOKEN_VP_WORDS} kelimelik değer önerisini diyaloğa koyar). "
            "Kendi cümleleriniz için --custom-p1 ... --custom-p4 kullanın."
        )

    p1_custom = (custom_p1 or "").strip() or (hook_text or "").strip()
    p1_warnings = []
    if p1_custom:
        p1_script = p1_custom
        p1_warnings = check_custom_script(1, p1_script, max_words, is_final=(parts == 1), infinite_loop=infinite_loop)
    else:
        p1_script = get_dynamic_hook_script(resolved_hook_type, name, p_type, value_prop)
        if parts == 1 and infinite_loop:
            p1_script = _apply_loop_tail(p1_script)
    p1_words = count_words(p1_script)
    p1_safe, _ = sanitize_flow_dialogue_for_safety(p1_script)
    p1_target_sec, p1_finish = estimate_clip_duration_sec(p1_safe, is_final_loop=(parts == 1 and infinite_loop))

    if p_type == "influencer_creator":
        p1_action_veo = f"{hook['visual_cue']} Expressive gestures, subtle head turns."
        p1_action_higgs = f"Zero dead-air pattern interrupt hook at 00:00.00. Gestures expressively at camera, eye-level vlog focus."
        p1_handoff_end = "Karakter kameraya doğru samimi bir jest yapar, Part 2 çözümüne geçiş için elini hafifçe kaldırır."
    else:
        p1_action_veo = f"{hook['visual_cue']} Gestures toward the problem, then lifts a smartphone to chest height."
        p1_action_higgs = f"Zero dead-air pattern interrupt hook at 00:00.00. {hook['visual_cue']}. Reaches into pocket to pull out smartphone at second 8."
        p1_handoff_end = "Karakter akıllı telefonunu göğüs hizasına kaldırır, başparmağı ekran üzerindedir (Match-cut pozisyonu)."

    if voice_clone and voice_clone.strip():
        p1_voice = f"Voice: {voice_clone.strip()} voice clone only, no generic synthetic voice, zero drift."
    else:
        p1_voice = f"Voice: {v_lock}, zero drift."

    if scene_ref and scene_ref.strip():
        p1_veo = build_clean_scene_ref_flow_prompt(
            part_num=1, total_parts=parts, scene_ref=scene_ref, voice_clone=voice_clone or "@Me",
            action_summary="",
            script_line=p1_script, is_final_loop=(parts == 1 and infinite_loop),
            scene_hint=scene_desc or env_anchor,
        )
    else:
        p1_veo = build_compact_flow_prompt(
            part_num=1,
            fmt_name=fmt["name"],
            char_desc=char_desc,
            env_anchor=env_anchor,
            camera=compact_camera,
            action=p1_action_veo,
            audio=f"{hook['audio_cue']}",
            voice=p1_voice,
            script_line=p1_script,
            is_final_loop=(parts == 1 and infinite_loop),
            p1_lead_in="",
        )

    p1_higgs = (
        f"[Model: Gemini Omni / Veo 3.1 / Higgsfield Seedance] "
        f"[Part: 1 of {parts} ({p1_target_sec}s)] "
        f"[Format: {fmt['name']}] "
        f"[Subject: Locked Avatar {char_desc}] "
        f"[Scene Lock: 100% Fixed {env_anchor}] "
        f"[Camera: {camera_directive_higgs}] "
        f"[Action: {p1_action_higgs}]."
    )

    parts_list.append({
        "part_number": 1,
        "target_duration": duration_label(p1_target_sec, resolved_source_mode),
        "target_clip_sec": p1_target_sec,
        "phase_name": "Kanca & Problem Tanımı (Pattern Interrupt & Pain Point)",
        "goal": "İlk 2 saniyede başparmağı durdurmak (Thumb-Stop), bilişsel açık yaratmak.",
        "script_line": p1_script,
        "word_count": p1_words,
        "recommended_pace": f"150 WPM (~{p1_finish} saniye konuşma süresi, kesintisiz)",
        "google_flow_veo_prompt": p1_veo,
        "higgsfield_mcsl_prompt": p1_higgs,
        "script_warnings": p1_warnings,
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

    # --- PART 2 (08s - 16s) : Çözüm Demo & Sonsuz Döngü ---
    if parts >= 2:
        p2_is_final_loop = bool(parts == 2 and infinite_loop)
        p2_warnings = []
        p2_custom = bool(custom_p2 and custom_p2.strip())
        if p2_custom:
            p2_script = custom_p2.strip()
            p2_warnings = check_custom_script(2, p2_script, max_words, is_final=(parts == 2), infinite_loop=infinite_loop)
        elif parts == 2:
            if infinite_loop:
                bridge = f" {loop_bridge_phrase}"
                # Richest line first; pick_line keeps the first one that fits one 8 s clip with the bridge.
                if p_type == "influencer_creator":
                    p2_candidates = [
                        "İşte bu yüzden her gün bu sistemi uyguluyorum. Ücretsiz rehber profilimdeki bağlantıda!" + bridge,
                        "Ücretsiz rehber profilimdeki bağlantıda!" + bridge,
                    ]
                elif p_type == "saas_web":
                    p2_candidates = [
                        f"{name} şunu yapıyor: {vp_spoken}. Hemen ücretsiz deneyin!" + bridge if vp_spoken else "",
                        f"{name} şunu yapıyor: {vp_spoken}. Hemen deneyin!" + bridge if vp_spoken else "",
                        f"{name} ile tüm iş akışınızı dakikalar içinde otomatikleştirin. {name_acc} hemen ücretsiz deneyin!" + bridge,
                        f"{name} iş akışınızı dakikalar içinde otomatikleştirir. Hemen deneyin!" + bridge,
                        f"{name_acc} hemen deneyin!" + bridge,
                    ]
                elif p_type == "automotive":
                    p2_candidates = [
                        f"{name} gizli riskleri saniyeler içinde eler. {name_acc} hemen ücretsiz indirin!" + bridge,
                        f"{name} gizli riskleri saniyeler içinde eler. Hemen indirin!" + bridge,
                        f"{name_acc} hemen indirin!" + bridge,
                    ]
                else:
                    verb = _TRY_VERB.get(p_type, "hemen ücretsiz deneyin")
                    p2_candidates = [
                        f"{name} şunu yapıyor: {vp_spoken}. {verb[:1].upper() + verb[1:]}!" + bridge if vp_spoken else "",
                        f"{name} şunu yapıyor: {vp_spoken}. Hemen deneyin!" + bridge if vp_spoken else "",
                        f"{name} ile en sıkıcı iş artık saniyeler içinde bitiyor. {name_acc} {verb}!" + bridge,
                        f"{name} ile en sıkıcı iş saniyeler içinde biter. Hemen deneyin!" + bridge,
                        f"{name_acc} {verb}!" + bridge,
                        f"{name_acc} hemen deneyin!" + bridge,
                    ]
            else:
                # Clean ending: the closing line must carry an explicit comment/save CTA (audit Law 7).
                cta = clean_cta_lines(p_type, name, name_acc)
                if p_type == "influencer_creator":
                    p2_candidates = [
                        "Tüm yöntemi adım adım anlattım. Videoyu kaydedin; aşağıya SİSTEM yazmanız yeterli, linki göndereyim.",
                        *cta,
                    ]
                elif p_type == "automotive":
                    p2_candidates = [
                        f"{name} gizli riskleri saniyeler içinde eler. Aşağıya {name} yazmanız yeterli, linki göndereyim.",
                        *cta,
                    ]
                else:
                    p2_candidates = [
                        f"{name} şunu yapıyor: {vp_spoken}. Aşağıya {name} yazmanız yeterli, bağlantıyı göndereyim." if vp_spoken else "",
                        f"{name} ile tüm süreç saniyeler içinde biter. Aşağıya {name} yazmanız yeterli, bağlantıyı göndereyim.",
                        *cta,
                    ]
            p2_script = pick_line(p2_candidates, template_budget, is_final_loop=p2_is_final_loop)
        else:
            # parts >= 3: product reveal (the short value proposition is spoken here when it fits)
            vp_reveal = f"İşte tam burada {name} devreye giriyor: {vp_spoken}." if vp_spoken else ""
            if p_type == "influencer_creator":
                p2_candidates = [
                    "İşte tam burada asıl püf nokta devreye giriyor. Doğru stratejiyi kurduğunuzda her şey kendiliğinden akmaya başlıyor.",
                ]
            elif p_type == "saas_web":
                p2_candidates = [
                    vp_reveal,
                    f"İşte tam burada {name} devreye giriyor. Tek bir tıkla tüm karmaşık verileri saniyeler içinde önünüze getiriyor.",
                ]
            elif p_type == "automotive":
                p2_candidates = [
                    f"İşte tam burada {name} devreye giriyor. Tek bir tuşla aracın hasar geçmişini ve piyasa değerini saniyeler içinde getiriyor.",
                ]
            else:
                p2_candidates = [
                    vp_reveal,
                    f"İşte tam burada {name} devreye giriyor. Tek dokunuşla tüm süreci toparlayıp sonucu saniyeler içinde önünüze getiriyor.",
                    f"İşte tam burada {name} devreye giriyor. Sonucu saniyeler içinde önünüze getiriyor.",
                ]
            if p_type in ("saas_web", "automotive"):
                p2_candidates.append(f"İşte tam burada {name} devreye giriyor. Sonucu saniyeler içinde önünüze getiriyor.")
            p2_script = pick_line(p2_candidates, template_budget)

        if p2_is_final_loop and not p2_custom:
            p2_script = _apply_loop_tail(p2_script)
        p2_words = count_words(p2_script)
        p1_lead_in = first_sentence(p1_script)
        p2_safe, _ = sanitize_flow_dialogue_for_safety(p2_script)
        p2_target_sec, p2_finish = estimate_clip_duration_sec(p2_safe, is_final_loop=p2_is_final_loop)

        if voice_clone and voice_clone.strip():
            p2_voice = f"Voice: {voice_clone.strip()} voice clone only, the same cloned voice as Part 1."
        else:
            p2_voice = f"Voice: {v_lock}, same voice as Part 1."

        if scene_ref and scene_ref.strip():
            p2_veo = build_clean_scene_ref_flow_prompt(
                part_num=2, total_parts=parts, scene_ref=scene_ref, voice_clone=voice_clone or "@Me",
                action_summary="",
                script_line=p2_script, is_final_loop=p2_is_final_loop, p1_lead_in=p1_lead_in,
                scene_hint=scene_desc or env_anchor,
            )
            p2_higgs = (
                f"[Model: Omni 1.2 Flash / Veo 3.1 / Higgsfield Seedance] "
                f"[Part: 2 of {parts} ({p2_target_sec}s)] [SceneRef: {scene_ref}] [Action: Expressive step-one explanation]."
            )
        elif p_type == "influencer_creator":
            p2_veo = build_compact_flow_prompt(
                part_num=2,
                fmt_name=fmt["name"],
                char_desc=char_desc,
                env_anchor=env_anchor,
                camera=compact_camera,
                action="Explains with warmth and enthusiasm, natural head turns, steady eye contact.",
                audio="Warm vocal presence, crisp room acoustics.",
                voice=p2_voice,
                script_line=p2_script,
                is_final_loop=p2_is_final_loop,
                p1_lead_in=p1_lead_in,
            )
            p2_higgs = (
                f"[Model: Gemini Omni / Veo 3.1 / Higgsfield Seedance] "
                f"[Part: 2 of {parts} ({p2_target_sec}s)] "
                f"[Format: {fmt['name']}] "
                f"[Subject: Locked Avatar from Part 1 ({char_desc})] "
                f"[Scene Lock: EXACT MATCH {env_anchor}] "
                f"[Camera: {camera_directive_higgs}] "
                f"[Action: Breaks down solution passionately, smiles at lens.{' Resets posture to Part 1 Frame 0 neutral pose in last 1.5s for loop' if p2_is_final_loop else ''}]."
            )
        else:
            p2_veo = build_compact_flow_prompt(
                part_num=2,
                fmt_name=fmt["name"],
                char_desc=char_desc,
                env_anchor=env_anchor,
                camera=compact_camera,
                action=f"Thumb taps the main button on the {name} screen. {archetype['metaphor'].format(name=name)}.",
                audio="",
                voice=p2_voice,
                script_line=p2_script,
                is_final_loop=p2_is_final_loop,
                p1_lead_in=p1_lead_in,
            )
            p2_higgs = (
                f"[Model: Gemini Omni / Veo 3.1 / Higgsfield Seedance] "
                f"[Part: 2 of {parts} ({p2_target_sec}s)] "
                f"[Format: {fmt['name']}] "
                f"[Subject: Locked character from Part 1 ({char_desc})] "
                f"[Scene Lock: EXACT MATCH {env_anchor}] "
                f"[Camera: {camera_directive_higgs}] "
                f"[Action: Taps {name} UI button, screen emits confirmation glow, subject smiles directly at lens.{' Resets posture to Part 1 Frame 0 neutral pose in last 1.5s for loop' if p2_is_final_loop else ''}]."
            )

        parts_list.append({
            "part_number": 2,
            "target_duration": duration_label(p2_target_sec, resolved_source_mode),
            "target_clip_sec": p2_target_sec,
            "phase_name": "Ürün Sihri & Çözüm Demo" if parts > 2 else "Çözüm & Sonsuz Döngü (Final)",
            "goal": f"Temel değer önerisini ({value_prop}) canlı rahatlama ve çözüm anıyla göstermek.",
            "script_line": p2_script,
            "word_count": p2_words,
            "recommended_pace": f"150 WPM (~{p2_finish} saniye konuşma süresi)",
            "google_flow_veo_prompt": p2_veo,
            "higgsfield_mcsl_prompt": p2_higgs,
            "script_warnings": p2_warnings,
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
                                     if p2_is_final_loop
                                     else "Karakter kameraya tebessümle bakar ve takip/aksiyon çağrısında bulunur."),
                "match_cut_note": ("Part 2 kapanış sorusu ('" + loop_bridge_phrase + "'), doğrudan Part 1'in ilk repliğine sentaktik ve lirik olarak ulanır (APV > %115 hedefi)."
                                    if p2_is_final_loop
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
                v_lock=v_lock,
                max_words=max_words,
            )
        )

    for entry in parts_list:
        script_warnings.extend(entry.get("script_warnings", []))
    total_est_seconds = f"~{sum(int(e.get('target_clip_sec') or 8) for e in parts_list)} saniye"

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
        "gemini_omni_compliance": "PER-CLIP DURATION FROM SPOKEN SYLLABLES (6-9s, Omni 1.2 Flash / Veo 3.1 max 10s)",
        "script_warnings": script_warnings,
        "character_profile": char_desc,
        "hero_keyframe_image_prompt_flux_midjourney": hero_image_prompt,
        "blueprint_context": blueprint_context or {},
        "parts": parts_list,
        "negative_prompts": NEGATIVE_PROMPTS,
        "banned_token_guardrails": BANNED_WORDS,
        "voiceover_pacing_guidelines": {
            "tts_provider": "Google AI Studio / Gemini 3.8 Flash TTS (prebuilt or cloned voice)",
            "target_wpm": f"{int(blueprint_context['target_wpm'])} WPM (Blueprint Kalibreli)" if blueprint_context and blueprint_context.get("target_wpm") else "145 - 160 WPM (2.4 - 2.7 words/sec)",
            "words_per_part_target": f"16 - 20 kelime (8 saniyelik klip için üst sınır {max_words})",
            "first_word_latency": "< 0.25s (Dead-air ban)"
        }
    }

def format_markdown_output(data: dict) -> str:
    fmt = data["video_format_details"]
    est = data.get("edit_style_details", {}) or {}
    lines = [
        f"# 🎬 Çok Parçalı (Multi-Part) AI Video Prompt Paketi: {data['product_name']}",
        f"**Ürün:** `{data['product_name']}` | **Kategori:** `{data['product_type']}` | **Format:** `{fmt['name']}` ({data['aspect_ratio']})",
        f"**Kurgu Rotası (`--edit-style`):** `{data.get('edit_style', 'talking_head_hud')}` — *{est.get('route_label', 'Broadcast HUD Talking-Head')}*",
        f"**Parça Sayısı:** `{data['parts_count']} Parça` | **Toplam Süre:** `{data['total_estimated_duration']}`",
        f"**Gemini Omni Uyumluluğu:** 🟢 Her parçanın klip süresi konuşma uzunluğundan hesaplanır (6 - 9 saniye, üst sınır 10 sn); promptta istenen süre aşağıdaki parça süresiyle aynıdır.",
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
    ]
    if data.get("script_warnings"):
        lines.append("> ⚠️ **Senaryo uyarıları:**")
        lines.extend(f"> - {w}" for w in data["script_warnings"])
        lines.append("")
    lines += [
        f"## 🧩 2. Çok Parçalı Üretim Kılavuzu ({data['parts_count']} Parça)",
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

    for warn in data.get("script_warnings", []):
        print(f"⚠️ [SENARYO] {warn}", file=sys.stderr)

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
