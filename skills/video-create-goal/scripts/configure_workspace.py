#!/usr/bin/env python3
"""
video-create-goal/scripts/configure_workspace.py (v1.0.0)

Deterministic Workspace & Skill Auto-Tailoring Tool.
Translates the user's goal discovery answers into:
1. Root `workspace_profile.json` (persistent creator/brand configuration)
2. Tailored active override profiles for:
   - skills/video-create-orchestrator/references/active-workspace-profile.md
   - skills/ai-video-prompt-generator/references/active-creative-defaults.md
   - skills/video-edit/references/active-editing-profile.md
3. Tailored starter `projects/<slug>/video_config.json` (and optional `orchestrate.py plan`)
4. Local environment prerequisite readiness report (Python, FFmpeg, Playwright/Pillow, yt-dlp, Node, Higgsfield)
"""

import argparse
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
SKILLS_ROOT = SKILL_ROOT.parent
REPO_ROOT = SKILLS_ROOT.parent
ORCHESTRATE_PY = SKILLS_ROOT / "video-create-orchestrator" / "scripts" / "orchestrate.py"

NICHE_DEFAULTS = {
    "creator": {
        "product_type": "influencer_creator",
        "hook_type": "contrarian",
        "format": "ugc_confession",
        "color_grade": "warm_cinematic",
        "editing_engine": "viral_engine",
    },
    "influencer_creator": {
        "product_type": "influencer_creator",
        "hook_type": "contrarian",
        "format": "ugc_confession",
        "color_grade": "warm_cinematic",
        "editing_engine": "viral_engine",
    },
    "mobile_app": {
        "product_type": "mobile_app",
        "hook_type": "numerical_outcome",
        "format": "ugc_confession",
        "color_grade": "neutral_punch",
        "editing_engine": "viral_engine",
    },
    "saas_web": {
        "product_type": "saas_web",
        "hook_type": "curiosity_gap",
        "format": "green_screen",
        "color_grade": "neutral_punch",
        "editing_engine": "viral_engine",
    },
    "ecommerce_physical": {
        "product_type": "ecommerce_physical",
        "hook_type": "pov_realism",
        "format": "asmr_unboxing",
        "color_grade": "warm_cinematic",
        "editing_engine": "viral_engine",
    },
    "education_course": {
        "product_type": "education_course",
        "hook_type": "contrarian",
        "format": "fake_podcast",
        "color_grade": "warm_cinematic",
        "editing_engine": "viral_engine",
    },
    "automotive": {
        "product_type": "automotive",
        "hook_type": "contrarian",
        "format": "ugc_confession",
        "color_grade": "neutral_punch",
        "editing_engine": "viral_engine",
    },
}


def slugify(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", (text or "my-video").strip().lower()).strip("-")
    return s or "my-video"


def check_environment_prerequisites(provider: str) -> dict:
    """Checks required & optional technologies installed on the user's machine."""
    venv_py = REPO_ROOT / "video-edit" / ".venv" / "bin" / "python"
    has_playwright = importlib.util.find_spec("playwright") is not None
    has_pillow = importlib.util.find_spec("PIL") is not None
    has_whisper = importlib.util.find_spec("whisper") is not None
    has_cv2 = importlib.util.find_spec("cv2") is not None

    prereqs = {
        "python_version": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
        "venv_present": venv_py.exists(),
        "ffmpeg": bool(shutil.which("ffmpeg")),
        "ffprobe": bool(shutil.which("ffprobe")),
        "git": bool(shutil.which("git")),
        "yt_dlp_optional": bool(shutil.which("yt-dlp")),
        "node_optional": bool(shutil.which("node")),
        "higgsfield_cli_optional": bool(shutil.which("higgsfield") or (Path.home() / ".local" / "bin" / "higgsfield").exists()),
        "python_packages": {
            "pillow": has_pillow,
            "opencv": has_cv2,
            "whisper": has_whisper,
            "playwright": has_playwright,
        },
        "missing_required": [],
        "notes": [],
    }
    if not prereqs["ffmpeg"] or not prereqs["ffprobe"]:
        prereqs["missing_required"].append("ffmpeg/ffprobe (macOS: `brew install ffmpeg`, Ubuntu: `sudo apt install ffmpeg`)")
    if provider == "google_flow_browser":
        prereqs["notes"].append(
            "Google Flow İlk Giriş Notu: Antigravity tarayıcı ajanı ilk kez https://flow.google.com açtığında durur; "
            "açık tarayıcı panelinden Gemini Pro (Google AI Pro / Ultra) hesabınızla giriş yapıp (varsa CAPTCHA'yı geçip) "
            "'devam et' dediğinizde ajan aynı açık sekmeden üretimi otonom sürdürür."
        )
    elif provider == "higgsfield_cli" and not prereqs["higgsfield_cli_optional"]:
        prereqs["notes"].append(
            "Higgsfield CLI kurulu değil — `npm i -g @higgsfield/cli` ile kurabilir veya Higgsfield MCP sunucusunu bağlayabilirsiniz."
        )
    return prereqs


def write_tailored_skill_profiles(profile: dict, workspace_root: Path):
    """Writes user-tailored override reference sheets for the core pipeline skills."""
    skills_root = workspace_root / "skills"
    brand = profile["brand"]["name"]
    niche = profile["project"]["product_type"]
    provider = profile["generation"]["provider"]
    flow_model = profile["generation"]["flow_model"]
    scene_ref = profile["generation"]["scene_ref"]
    voice_clone = profile["generation"]["voice_clone"]
    camera_lock = profile["generation"]["camera_lock"]
    char_mode = profile["generation"]["character_mode"]
    lang = profile["content"]["language"]
    parts = profile["content"]["parts"]
    hook_type = profile["content"]["hook_type"]
    fmt = profile["content"]["format"]
    cta_text = profile["content"]["cta_text"]
    sub_box_free = profile["editing"]["subtitle_box_free"]
    hud_mode = profile["editing"]["hud_mode"]
    framing = profile["editing"]["framing_mode"]
    color_grade = profile["editing"]["color_grade"]
    brand_color = profile["brand"]["color"]
    bg_music = profile["editing"]["background_music"]

    # 1. Orchestrator active workspace profile
    orch_ref = skills_root / "video-create-orchestrator" / "references" / "active-workspace-profile.md"
    orch_ref.parent.mkdir(parents=True, exist_ok=True)
    orch_ref.write_text(
        f"""# 🎯 Active Workspace Profile (Generated by `/video-create-goal`)

- **Updated:** {profile['updated_at']}
- **Brand / Channel:** {brand} (`{niche}`)
- **Core Value Prop:** {profile['brand']['value_prop']}
- **Default Stage 2 Provider:** `{provider}` (Model: `{flow_model}`)
- **Character Strategy:** `{char_mode}` | Scene Ref: `{scene_ref or 'None'}` | Voice Clone: `{voice_clone or 'None'}`
- **Part Continuity Gate (`verify-part`):** `--camera-lock {camera_lock}` (Background room, items & character must strictly match reference; max 2 auto-retries per part)
- **Target Virality Gate:** `>= {profile['quality']['min_virality_score']}/100` + De-AI `enabled` + Safe-Zone `0 risks`

## First-Run Provider Protocol
{"- **Google Flow (Gemini Pro):** Antigravity Browser Agent opens `https://flow.google.com`. On first login or CAPTCHA, pause so the user signs in to their Gemini Pro account in the browser pane, then resume in the same tab (`max_clips_per_browser_turn = 1`, `generate_video_with_references`)." if provider == "google_flow_browser" else "- **Higgsfield MCP/CLI:** Run cost dry-run (`--dry-run`) before `--execute`." if provider == "higgsfield_cli" else "- **Real Camera Mode:** Skip Stage 2 AI generation; ingest raw clips directly and run Universal Viral Engine with `MediaType.REAL_CAMERA` lossless preservation."}
""",
        encoding="utf-8",
    )

    # 2. Prompt generator active creative defaults
    pg_ref = skills_root / "ai-video-prompt-generator" / "references" / "active-creative-defaults.md"
    pg_ref.parent.mkdir(parents=True, exist_ok=True)
    pg_ref.write_text(
        f"""# ✍️ Active Creative Defaults (Generated by `/video-create-goal`)

- **Brand / Channel:** {brand}
- **Product Type / Niche:** `{niche}`
- **Language:** `{lang}`
- **Default Parts Count:** `{parts}` (`8s` per part on `Omni 1.2 Flash`, `150-155 WPM`, `18-22` words/part)
- **Default Hook Archetype:** `{hook_type}`
- **Default Format:** `{fmt}`
- **Primary CTA:** `{cta_text}`
- **Visual/Audio Tag Lock:**
  - Scene Ref (`@`): `{scene_ref or '(set per project)'}` — **ZERO room/furniture words in prompt text** to prevent object hallucinations.
  - Voice Clone (`@`): `{voice_clone or '(none)'}` — **`STRICTLY VOICE CLONE ONLY`** (never overrides room/clothing).
- **Mandatory Guardrail:** Include `STRICTLY NO on-screen text, NO subtitles, NO captions.` in every AI clip prompt.
""",
        encoding="utf-8",
    )

    # 3. Video edit active editing profile
    ve_ref = skills_root / "video-edit" / "references" / "active-editing-profile.md"
    ve_ref.parent.mkdir(parents=True, exist_ok=True)
    ve_ref.write_text(
        f"""# ✂️ Active Editing Engine Profile (Generated by `/video-create-goal`)

- **Brand / Channel:** {brand} (Accent Color: `{brand_color}`)
- **HUD Mode:** `{hud_mode}` (`creator_mode={hud_mode == 'creator_clean'}`)
- **Subtitle Standard:** `box_free={sub_box_free}` ({'Kutusuz süzülen tipografi: 4px siyah dış kontur + yumuşak yayılımlı gölge, arka plan kutusu YOK' if sub_box_free else 'Yarı saydam cam kapsül altyazı'})
- **Framing Mode:** `{framing}`
- **Color Grade:** `{color_grade}`
- **Audio & Loudness:** EBU R128 `-14.0 LUFS`, `TP <= -1.5 dBFS`, 10ms physical RMS VAD onset trim, `-50ms` Studio Foley pre-roll, Background Music: `{'ON (sidechain-ducked)' if bg_music else 'OFF (clean voice master)'}`
- **Primary CTA Pill:** `{cta_text}`
- **De-AI Forensic Sterilization:** `{'ON (SYNTHETIC_AI)' if provider != 'real_camera' else 'Lossless Bitstream (REAL_CAMERA)'}`
""",
        encoding="utf-8",
    )

    return [str(orch_ref.relative_to(workspace_root)), str(pg_ref.relative_to(workspace_root)), str(ve_ref.relative_to(workspace_root))]


def build_tailored_video_config(profile: dict) -> dict:
    """Produces a zero-hardcoded-timestamp video_config.json tailored to the user's goal."""
    hud_mode = profile["editing"]["hud_mode"]
    creator_mode = (hud_mode == "creator_clean")
    framing = profile["editing"]["framing_mode"]
    cfg = {
        "language": profile["content"]["language"],
        "brand": {
            "name": profile["brand"]["name"],
            "color": profile["brand"]["color"],
            "tagline": profile["brand"]["value_prop"][:64],
            "pill": "AKTİF" if profile["content"]["language"] == "tr" else "LIVE",
        },
        "creator_mode": creator_mode,
        "hud_mode": hud_mode,
        "tighten_gaps": True,
        "badges": {"enabled": not creator_mode},
        "cta": {
            "enabled": not creator_mode,
            "title": profile["content"]["cta_text"],
            "subtitle": profile["brand"]["value_prop"][:60],
        },
        "subtitles": {
            "enabled": True,
            "box_free": profile["editing"]["subtitle_box_free"],
            "stroke_width": 4,
            "drop_shadow_blur": 5,
            "font_size": 42,
            "y_center": 1125,
        },
        "style": {
            "color_grade": profile["editing"]["color_grade"],
            "enable_de_ai": profile["generation"]["provider"] != "real_camera",
            "enable_opening_flash": False,
        },
        "audio": {
            "sfx_volume": 0.16,
            "target_lufs": -14.0,
            "true_peak": -1.5,
            "background_music": profile["editing"]["background_music"],
        },
        "framing": {
            "mode": framing,
        },
        "transitions": {
            "mode": "auto",
        },
        "triggers": {
            "transitions": {
                "crt_glitch": ["hata", "tuzak", "zarar", "kayıp", "mistake", "trap", "bug"],
                "optical_light_leak": ["çözüm", "yapay zeka", "otomatik", "sistem", "solution", "ai", "auto"],
            },
            "foley_sfx": {
                "cash_chime": ["para", "maliyet", "fiyat", "api", "ücretsiz", "cost", "free", "price"],
                "shutter_slr": ["analiz", "rapor", "sahne", "ekran", "kare", "screen", "report"],
                "glitch_zap": ["hata", "tuzak", "halüsinasyon", "çökme", "crash", "warning"],
            },
        },
    }
    if framing in ("pip_facecam", "split_vertical"):
        cfg["framing"]["screen_source"] = "screen_record.mp4"
        if framing == "pip_facecam":
            cfg["framing"]["pip"] = {"position": "top_right", "diameter": 320}
    return cfg


def main():
    parser = argparse.ArgumentParser(
        description="Configure workspace_profile.json, tailored skill overrides, and starter project config from /video-create-goal answers."
    )
    parser.add_argument("--brand-name", required=True, help="Brand, product, or creator channel name")
    parser.add_argument("--value-prop", required=True, help="Core value proposition or content topic")
    parser.add_argument(
        "--niche",
        default="creator",
        choices=list(NICHE_DEFAULTS.keys()),
        help="Target content niche / vertical",
    )
    parser.add_argument(
        "--provider",
        default="google_flow_browser",
        choices=["google_flow_browser", "higgsfield_cli", "real_camera"],
        help="Stage 2 video production engine",
    )
    parser.add_argument(
        "--character-mode",
        default="real_ref_and_voice",
        choices=["real_ref_and_voice", "ai_character", "faceless"],
        help="On-screen presenter strategy",
    )
    parser.add_argument("--language", default="tr", choices=["tr", "en"], help="Spoken & subtitle language")
    parser.add_argument("--parts", type=int, choices=[1, 2, 3, 4], default=4, help="Default clip count (8-10s each)")
    parser.add_argument("--subtitle-style", default="box_free", choices=["box_free", "capsule"], help="Subtitle visual style")
    parser.add_argument(
        "--hud-mode",
        default="anti_clutter",
        choices=["anti_clutter", "creator_clean", "brand_full"],
        help="HUD density preset",
    )
    parser.add_argument("--framing", default="standard", choices=["standard", "pip_facecam", "split_vertical"], help="Video framing mode")
    parser.add_argument("--brand-color", default="#10B981", help="Primary brand accent hex color")
    parser.add_argument("--cta-text", default='YORUMA "FLOW" YAZ • TAKİBE AL', help="Primary call-to-action pill text")
    parser.add_argument("--scene-ref", default="", help="Google Flow scene reference tag (e.g. @SAHNE_REFERANS.png)")
    parser.add_argument("--voice-clone", default="", help="Google Flow voice clone avatar tag (e.g. @Me)")
    parser.add_argument("--camera-lock", default="flexible", choices=["flexible", "strict"], help="verify-part camera lock policy")
    parser.add_argument("--color-grade", default="", help="Optional color grade override (warm_cinematic, neutral_punch, subtle, none)")
    parser.add_argument("--no-music", action="store_true", default=False, help="Disable sidechain background music by default")
    parser.add_argument("--project-dir", default="", help="Optional custom starter project directory")
    parser.add_argument("--workspace-root", default="", help="Optional custom workspace root (useful for isolated testing)")
    parser.add_argument("--run-plan", action="store_true", default=False, help="Also execute orchestrate.py plan for the starter project")
    parser.add_argument("--json", action="store_true", default=False, help="Emit machine-readable JSON output")
    args = parser.parse_args()

    workspace_root = Path(args.workspace_root).resolve() if args.workspace_root else REPO_ROOT
    defaults = NICHE_DEFAULTS[args.niche]
    color_grade = args.color_grade or defaults["color_grade"]
    slug = slugify(args.brand_name)

    if args.project_dir:
        p_arg = Path(args.project_dir)
        project_dir = p_arg.resolve() if p_arg.is_absolute() else (workspace_root / p_arg).resolve()
    else:
        project_dir = (workspace_root / "projects" / slug / f"{slug}_video-1").resolve()

    scene_ref = args.scene_ref.strip()
    voice_clone = args.voice_clone.strip()
    if args.character_mode == "real_ref_and_voice" and args.provider == "google_flow_browser":
        scene_ref = scene_ref or "@SAHNE_REFERANS.png"
        voice_clone = voice_clone or "@Me"

    profile = {
        "schema_version": "1.0",
        "updated_at": datetime.now().isoformat(timespec="seconds"),
        "brand": {
            "name": args.brand_name.strip(),
            "slug": slug,
            "value_prop": args.value_prop.strip(),
            "color": args.brand_color.strip(),
        },
        "project": {
            "product_type": defaults["product_type"],
            "starter_dir": str(project_dir.relative_to(workspace_root)) if str(project_dir).startswith(str(workspace_root)) else str(project_dir),
        },
        "generation": {
            "provider": args.provider,
            "flow_model": "Omni 1.2 Flash",
            "fallback_model": "Veo 3.1 - Lite",
            "character_mode": args.character_mode,
            "scene_ref": scene_ref,
            "voice_clone": voice_clone,
            "camera_lock": args.camera_lock,
            "max_clips_per_browser_turn": 1,
            "max_auto_retries_per_part": 2,
        },
        "content": {
            "language": args.language,
            "parts": args.parts,
            "hook_type": defaults["hook_type"],
            "format": defaults["format"],
            "cta_text": args.cta_text.strip(),
        },
        "editing": {
            "engine": defaults["editing_engine"],
            "hud_mode": args.hud_mode,
            "subtitle_box_free": (args.subtitle_style == "box_free"),
            "framing_mode": args.framing,
            "color_grade": color_grade,
            "background_music": not args.no_music,
        },
        "quality": {
            "min_virality_score": 90,
            "require_de_ai": args.provider != "real_camera",
            "max_safe_zone_risks": 0,
        },
    }

    # 1. Save root workspace_profile.json
    workspace_root.mkdir(parents=True, exist_ok=True)
    profile_path = workspace_root / "workspace_profile.json"
    profile_path.write_text(json.dumps(profile, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 2. Write tailored skill override sheets
    skill_profiles = write_tailored_skill_profiles(profile, workspace_root)

    # 3. Write tailored starter project video_config.json
    project_dir.mkdir(parents=True, exist_ok=True)
    video_cfg_path = project_dir / "video_config.json"
    video_cfg_path.write_text(json.dumps(build_tailored_video_config(profile), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 4. Optionally scaffold prompts.md + prompts.json via orchestrate.py plan
    plan_ran = False
    plan_error = ""
    if args.run_plan and ORCHESTRATE_PY.exists() and args.provider != "real_camera":
        plan_cmd = [
            sys.executable, str(ORCHESTRATE_PY), "plan",
            "--product-name", args.brand_name,
            "--product-type", defaults["product_type"],
            "--value-prop", args.value_prop,
            "--parts", str(args.parts),
            "--format", defaults["format"],
            "--hook-type", defaults["hook_type"],
            "--provider", args.provider,
            "--brand-color", args.brand_color,
            "--framing", args.framing,
            "--mode", "creator" if args.hud_mode == "creator_clean" else "brand",
            "--dir", str(project_dir),
        ]
        if scene_ref:
            plan_cmd.extend(["--scene-ref", scene_ref])
        if voice_clone:
            plan_cmd.extend(["--voice-clone", voice_clone, "--flow-ingredient", voice_clone.lstrip("@")])
        res = subprocess.run(plan_cmd, cwd=str(REPO_ROOT), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        plan_ran = (res.returncode == 0)
        if not plan_ran:
            plan_error = (res.stderr or res.stdout).strip()

    env_report = check_environment_prerequisites(args.provider)

    result = {
        "status": "CONFIGURED",
        "workspace_profile": str(profile_path),
        "tailored_skill_profiles": skill_profiles,
        "starter_project_dir": str(project_dir),
        "starter_video_config": str(video_cfg_path),
        "plan_scaffolded": plan_ran,
        "plan_error": plan_error,
        "environment": env_report,
        "next_command": f"python3 skills/video-create-orchestrator/scripts/orchestrate.py next --dir {project_dir} --json",
    }

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print("=" * 72)
        print(f"🎯 WORKSPACE KALİBRE EDİLDİ: {args.brand_name} ({defaults['product_type']})")
        print("=" * 72)
        print(f"• Profil Dosyası        : {profile_path.name}")
        print(f"• Özelleştirilen Skiller: {', '.join(skill_profiles)}")
        print(f"• Kurgu Config          : {video_cfg_path}")
        print(f"• Üretim Motoru         : {args.provider} | Altyazı: {args.subtitle_style} | HUD: {args.hud_mode}")
        if plan_ran:
            print(f"• Başlangıç Manifesti   : ✅ prompts.md + prompts.json hazır")
        if env_report["missing_required"]:
            print("\n⚠️ EKSİK ZORUNLU SİSTEM ARAÇLARI:")
            for m in env_report["missing_required"]:
                print(f"   - {m}")
        for note in env_report["notes"]:
            print(f"\nℹ️  {note}")
        print(f"\n👉 Sıradaki Adım:\n   {result['next_command']}")
        print("=" * 72)


if __name__ == "__main__":
    main()
