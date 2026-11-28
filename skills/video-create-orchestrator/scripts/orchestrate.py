#!/usr/bin/env python3
"""
video-create-orchestrator (v4.0.0): Autonomous Smart Pipeline Orchestrator for AI Marketing Video Production.

Lifecycle:
0. analyze   (/video-analyze)               -> Local video, batch folder, or URL (--url via yt-dlp) -> blueprint.json
1. plan      (/ai-video-prompt-generator)   -> prompts.md + structured prompts.json + starter video_config.json + pipeline_state.json
2. generate  (Google Flow Browser / Higgs)  -> flow_browser_job.json (Omni 1.2 Flash) OR Higgsfield CLI (cost check + create/wait)
3. ingest    (Auto Clip Intake)             -> Maps downloaded .mp4/.mov files to part1.mp4, part2.mp4... + check-raw
4. check-raw (FFprobe Verification)         -> Validates 8-10s duration, 9:16 orientation, audio streams
5. assemble  (/video-edit or /hyperframes)  -> Dual-engine post-production (UniversalViralEngine v6.4 / HyperFrames)
6. audit     (/video-virality-predictor)    -> Composite virality gate (>= 90/100) + report persistence
7. next/run  (Autonomous State Controller)  -> Detects exact next step & asks user ONLY for missing inputs
"""

import os
import re
import sys
import json
import time
import shutil
import argparse
import subprocess
import urllib.request
from pathlib import Path
from datetime import datetime

# Path references
SCRIPT_DIR = Path(__file__).parent.resolve()
ORCHESTRATOR_ROOT = SCRIPT_DIR.parent
SKILLS_ROOT = ORCHESTRATOR_ROOT.parent
WORKSPACE_ROOT = SKILLS_ROOT.parent

PROMPT_GEN_SCRIPT = SKILLS_ROOT / "ai-video-prompt-generator" / "scripts" / "generate_prompt.py"
VIRALITY_SCRIPT = SKILLS_ROOT / "video-virality-predictor" / "scripts" / "analyze_video.py"
VIDEO_EDIT_DIR = WORKSPACE_ROOT / "video-edit"
PROJECTS_DIR = WORKSPACE_ROOT / "projects" if (WORKSPACE_ROOT / "projects").exists() else (VIDEO_EDIT_DIR / "videos-to-be-edited")
VIDEOS_TO_EDIT_DIR = PROJECTS_DIR  # Backward-compatible alias
OUTPUTS_DIR = VIDEO_EDIT_DIR / "outputs"
REFERENCE_VIDEOS_DIR = WORKSPACE_ROOT / "reference-videos"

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

DEFAULT_FLOW_MODEL = "Omni 1.2 Flash"
FALLBACK_FLOW_MODEL = "Veo 3.1 - Lite"


def normalize_product_type(raw_type: str) -> str:
    if not raw_type:
        return "mobile_app"
    key = raw_type.strip().lower()
    return PRODUCT_TYPE_ALIASES.get(key, key)


def slugify(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", (text or "project").strip().lower()).strip("-")
    return s or "project"


def resolve_target_dir(dir_arg) -> Path:
    p = Path(dir_arg)
    if p.is_absolute():
        return p
    if (Path.cwd() / p).exists():
        return (Path.cwd() / p).resolve()
    if (WORKSPACE_ROOT / p).exists():
        return (WORKSPACE_ROOT / p).resolve()
    if (PROJECTS_DIR / p).exists():
        return (PROJECTS_DIR / p).resolve()
    legacy_path = VIDEO_EDIT_DIR / "videos-to-be-edited" / p
    if legacy_path.exists():
        return legacy_path.resolve()
    if (WORKSPACE_ROOT / p).parent.exists():
        return (WORKSPACE_ROOT / p).resolve()
    return (PROJECTS_DIR / p).resolve()


def rel_display(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(WORKSPACE_ROOT.resolve()))
    except ValueError:
        return str(path)


def run_cmd(cmd, cwd=None):
    """Runs a shell command and returns returncode, stdout, stderr."""
    res = subprocess.run(
        cmd,
        cwd=cwd or str(WORKSPACE_ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        shell=isinstance(cmd, str),
    )
    return res.returncode, res.stdout, res.stderr


def find_higgsfield_bin():
    found = shutil.which("higgsfield")
    if found:
        return found
    local_bin = Path.home() / ".local" / "bin" / "higgsfield"
    if local_bin.exists():
        return str(local_bin)
    return None


def probe_file(file_path: Path):
    """Uses ffprobe to inspect video duration, resolution and streams."""
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate",
        "-of", "json", str(file_path),
    ]
    code, stdout, stderr = run_cmd(cmd)
    if code != 0 or not stdout.strip():
        return None
    try:
        data = json.loads(stdout)
        dur = float(data.get("format", {}).get("duration", 0.0))
        size = int(data.get("format", {}).get("size", 0))
        streams = data.get("streams", [])
        v_stream = next((s for s in streams if s.get("codec_type") == "video"), {})
        a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
        return {
            "duration": dur,
            "size_bytes": size,
            "width": int(v_stream.get("width", 0)) if v_stream else 0,
            "height": int(v_stream.get("height", 0)) if v_stream else 0,
            "has_audio": a_stream is not None,
            "video_codec": v_stream.get("codec_name", "unknown"),
        }
    except Exception:
        return None


def load_json_safe(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_json(path: Path, data: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def list_raw_clips(project_dir: Path):
    if not project_dir.exists():
        return []
    clips = [
        f for f in project_dir.iterdir()
        if f.is_file()
        and f.suffix.lower() in (".mp4", ".mov", ".webm")
        and not f.name.startswith(("final_", "output_", "rendered_", "temp_", "_temp_", "stitched_"))
        and not f.stem.lower().endswith(("_master", "_with_music", "_final"))
        and f.name != "screen_record.mp4"
    ]
    # Prefer part1.mp4, part2.mp4 ordering first
    def sort_key(f: Path):
        m = re.match(r"part(\d+)\.", f.name.lower())
        if m:
            return (0, int(m.group(1)), f.name)
        return (1, 0, f.name)
    return sorted(clips, key=sort_key)


def find_rendered_output(project_dir: Path):
    local_candidates = [
        project_dir / "final_reels.mp4",
        *sorted(project_dir.glob("final_*.mp4")),
        *sorted(project_dir.glob("output_*.mp4")),
    ]
    for c in local_candidates:
        if c.exists() and c.is_file():
            return c
    if OUTPUTS_DIR.exists():
        matches = sorted(OUTPUTS_DIR.glob(f"*{project_dir.name}*.mp4"), key=lambda p: p.stat().st_mtime, reverse=True)
        if matches:
            return matches[0]
    return None


def create_starter_video_config(
    target_dir: Path,
    brand_name: str,
    product_type: str,
    value_prop: str,
    brand_color: str = "#10B981",
    framing_mode: str = "standard",
    pip_source: str = "",
    creator_mode: bool = False,
) -> Path:
    """Writes a zero-hardcoded-timestamp starter video_config.json if none exists."""
    cfg_path = target_dir / "video_config.json"
    if cfg_path.exists():
        return cfg_path

    cfg = {
        "language": "tr",
        "brand": {
            "name": brand_name,
            "color": brand_color,
            "tagline": value_prop[:64],
            "pill": "AKTİF",
        },
        "creator_mode": bool(creator_mode),
        "tighten_gaps": True,
        "badges": {"enabled": not creator_mode},
        "cta": {
            "enabled": not creator_mode,
            "title": f"{brand_name}'ı Hemen Dene",
            "subtitle": value_prop[:60],
        },
        "subtitles": {
            "enabled": True,
            "box_free": True,
            "font_size": 42,
            "y_center": 1125,
        },
        "style": {
            "color_grade": "warm_cinematic",
            "enable_de_ai": True,
            "enable_opening_flash": False,
        },
        "audio": {
            "sfx_volume": 0.16,
            "target_lufs": -14.0,
            "true_peak": -1.5,
        },
        "framing": {
            "mode": framing_mode,
        },
        "transitions": {
            "mode": "auto",
        },
        "triggers": {
            "transitions": {
                "crt_glitch": ["tuzak", "hata", "zarar", "kayıp", "scam", "bug"],
                "optical_light_leak": ["çözüm", "yapay zeka", "fırsat", "otomatik", "kolay"],
            },
            "foley_sfx": {
                "cash_chime": ["para", "fiyat", "indirim", "tasarruf", "maliyet", "tl", "lira"],
                "shutter_slr": ["rapor", "belge", "fotoğraf", "ekspertiz", "ekran"],
                "glitch_zap": ["arıza", "kaza", "tuzak", "çökme", "sahte"],
            },
        },
    }
    if framing_mode in ("pip_facecam", "split_vertical"):
        cfg["framing"]["screen_source"] = pip_source or "screen_record.mp4"
        if framing_mode == "pip_facecam":
            cfg["framing"]["pip"] = {"position": "top_right", "diameter": 320}

    save_json(cfg_path, cfg)
    return cfg_path


def inspect_project_state(project_dir: Path, min_virality_score: int = 90) -> dict:
    """Computes complete autonomous preflight state and exact missing user inputs."""
    project_dir = project_dir.resolve()
    manifest_path = project_dir / "prompts.json"
    prompts_md_path = project_dir / "prompts.md"
    config_path = project_dir / "video_config.json"
    virality_path = project_dir / "virality_report.json"

    manifest = load_json_safe(manifest_path)
    config = load_json_safe(config_path)
    virality = load_json_safe(virality_path)

    raw_clips = list_raw_clips(project_dir)
    rendered = find_rendered_output(project_dir)

    expected_parts = int(manifest.get("project", {}).get("parts_count", 0) or len(manifest.get("parts", [])) or 0)
    missing_parts = []
    present_parts = []

    if manifest.get("parts"):
        for part in manifest["parts"]:
            target = project_dir / part.get("target_file", f"part{part['part_number']}.mp4")
            if target.exists():
                present_parts.append(target.name)
            else:
                missing_parts.append(target.name)
    else:
        present_parts = [c.name for c in raw_clips]

    # Detect ONLY truly missing user-provided assets/decisions
    missing_user_inputs = []

    # 1. Missing brief/prompts altogether
    if not manifest_path.exists() and not prompts_md_path.exists() and not raw_clips:
        missing_user_inputs.append({
            "key": "product_brief_or_reference",
            "reason": "Proje klasöründe henüz prompt manifesti (`prompts.json`) veya ham video yok.",
            "ask_user": "Hangi ürün/konu için video üreteceğiz? (Ürün adı, temel değer önerisi, varsa referans video/görsel)",
        })

    # 2. Missing referenced local images required for Image-to-Video
    ref_images = manifest.get("generation", {}).get("google_flow", {}).get("reference_images", [])
    for ref in ref_images:
        ref_path = Path(ref)
        if not ref_path.is_absolute():
            candidates = [project_dir / ref_path, WORKSPACE_ROOT / ref_path]
            exists = any(c.exists() for c in candidates)
        else:
            exists = ref_path.exists()
        if not exists:
            missing_user_inputs.append({
                "key": f"reference_image:{ref}",
                "reason": f"Manifestte tanımlı referans görsel bulunamadı: {ref}",
                "ask_user": f"`{ref}` referans görselini proje klasörüne ekle veya dosya yolunu paylaş.",
            })

    # 3. Missing screen recording if PIP or Split-Screen framing is requested
    framing = config.get("framing", {})
    framing_mode = framing.get("mode", "standard")
    if framing_mode in ("pip_facecam", "split_vertical"):
        src_name = framing.get("screen_source", "screen_record.mp4")
        src_path = Path(src_name) if Path(src_name).is_absolute() else (project_dir / src_name)
        if not src_path.exists():
            missing_user_inputs.append({
                "key": f"screen_source:{src_name}",
                "reason": f"`{framing_mode}` çerçeveleme modu için ekran kaydı eksik: {src_name}",
                "ask_user": f"`{framing_mode}` kurgusu için uygulama/web ekran kaydını `{rel_display(src_path)}` olarak sağla (veya standard moda geçelim).",
            })

    # Recommended editing engine
    recommended_engine = manifest.get("editing", {}).get("recommended_engine", "viral_engine")
    if (project_dir / "hyperframes.json").exists() or (project_dir / "index.html").exists():
        recommended_engine = "hyperframes"

    provider = manifest.get("generation", {}).get("default_provider", "google_flow_browser")

    # Determine virality audit status
    audit_score = None
    if virality:
        for k in ("composite_score", "virality_score", "score"):
            if isinstance(virality.get(k), (int, float)):
                audit_score = float(virality[k])
                break
        if audit_score is None and isinstance(virality.get("summary"), dict):
            val = virality["summary"].get("composite_score")
            if isinstance(val, (int, float)):
                audit_score = float(val)

    # Determine stage & exact next autonomous action
    stage = "READY_TO_PLAN"
    agent_action = ""
    next_command = ""

    if not manifest_path.exists() and not prompts_md_path.exists() and not raw_clips:
        stage = "NEEDS_USER_INPUT"
        agent_action = "ask_user_for_brief"
        next_command = (
            f"python3 skills/video-create-orchestrator/scripts/orchestrate.py plan "
            f"--product-name <marka> --value-prop '<deger_onerisi>' --dir {rel_display(project_dir)}"
        )
    elif missing_parts:
        stage = "READY_TO_GENERATE"
        if provider == "google_flow_browser":
            agent_action = "invoke_browser_google_flow"
            next_command = (
                f"python3 skills/video-create-orchestrator/scripts/orchestrate.py generate "
                f"--dir {rel_display(project_dir)} --provider google_flow_browser"
            )
        else:
            agent_action = "run_higgsfield_cli"
            next_command = (
                f"python3 skills/video-create-orchestrator/scripts/orchestrate.py generate "
                f"--dir {rel_display(project_dir)} --provider higgsfield_cli --dry-run"
            )
    elif not raw_clips:
        stage = "READY_TO_GENERATE"
        agent_action = "generate_or_ingest_raw_clips"
        next_command = (
            f"python3 skills/video-create-orchestrator/scripts/orchestrate.py generate "
            f"--dir {rel_display(project_dir)}"
        )
    elif missing_user_inputs:
        stage = "NEEDS_USER_INPUT"
        agent_action = "ask_user_for_missing_assets"
        next_command = f"python3 skills/video-create-orchestrator/scripts/orchestrate.py next --dir {rel_display(project_dir)}"
    elif not rendered:
        stage = "READY_TO_ASSEMBLE"
        agent_action = "run_hyperframes_render" if recommended_engine == "hyperframes" else "run_video_edit_assemble"
        next_command = (
            f"python3 skills/video-create-orchestrator/scripts/orchestrate.py run "
            f"--dir {rel_display(project_dir)} --engine {recommended_engine}"
        )
    elif audit_score is None:
        stage = "READY_TO_AUDIT"
        agent_action = "run_virality_audit"
        next_command = (
            f"python3 skills/video-create-orchestrator/scripts/orchestrate.py audit "
            f"--video {rel_display(rendered)} --dir {rel_display(project_dir)}"
        )
    elif audit_score < min_virality_score:
        stage = "NEEDS_OPTIMIZATION"
        agent_action = "optimize_and_reassemble"
        next_command = (
            f"python3 skills/video-create-orchestrator/scripts/orchestrate.py assemble "
            f"--dir {rel_display(project_dir)} --tighten-gaps"
        )
    else:
        stage = "COMPLETE"
        agent_action = "deliver_final_reel"
        next_command = ""

    state = {
        "schema_version": "4.0",
        "updated_at": datetime.now().isoformat(timespec="seconds"),
        "project_dir": rel_display(project_dir),
        "stage": stage,
        "agent_action": agent_action,
        "next_command": next_command,
        "generation_provider": provider,
        "recommended_editing_engine": recommended_engine,
        "expected_parts": expected_parts,
        "present_parts": present_parts,
        "missing_parts": missing_parts,
        "has_prompts_json": manifest_path.exists(),
        "has_video_config": config_path.exists(),
        "has_icon": (project_dir / "icon.png").exists(),
        "rendered_output": rel_display(rendered) if rendered else None,
        "virality_score": audit_score,
        "min_virality_score": min_virality_score,
        "missing_user_inputs": missing_user_inputs,
    }

    if project_dir.exists():
        save_json(project_dir / "pipeline_state.json", state)
    return state


def cmd_next(args):
    """Autonomous preflight inspector: reports stage, missing user inputs, and exact next action."""
    target_dir = resolve_target_dir(args.dir)
    state = inspect_project_state(target_dir, min_virality_score=args.min_score)

    if args.json:
        print(json.dumps(state, indent=2, ensure_ascii=False))
        return 0

    print("=" * 72)
    print(f"🧠 OTONOM PİPELİNE DURUMU: {state['project_dir']}")
    print("=" * 72)
    print(f"• Mevcut Aşama          : {state['stage']}")
    print(f"• Sonraki Ajan Eylemi   : {state['agent_action']}")
    print(f"• Üretim Sağlayıcısı    : {state['generation_provider']}")
    print(f"• Önerilen Kurgu Motoru : {state['recommended_editing_engine']}")
    print(f"• Mevcut Klipler        : {state['present_parts'] or 'Yok'}")
    if state["missing_parts"]:
        print(f"• Eksik Klipler         : {state['missing_parts']}")
    if state["rendered_output"]:
        print(f"• Nihai Çıktı           : {state['rendered_output']}")
    if state["virality_score"] is not None:
        gate = "✅ GEÇTİ" if state["virality_score"] >= state["min_virality_score"] else "⚠️ İYİLEŞTİRME GEREKLİ"
        print(f"• Virallik Skoru        : {state['virality_score']}/100 ({gate})")

    if state["missing_user_inputs"]:
        print("\n🙋 KULLANICIDAN İSTENMESİ GEREKEN EKSİK GİRDİLER:")
        for item in state["missing_user_inputs"]:
            print(f"   - [{item['key']}] {item['ask_user']}")
    else:
        print("\n✅ Kullanıcıdan beklenen eksik dosya yok — ajan otonom devam edebilir.")

    if state["next_command"]:
        print(f"\n👉 Sıradaki Komut:\n   {state['next_command']}")
    print("=" * 72)
    return 0


def cmd_status(args):
    """Scans and reports the status of all video projects and pipeline assets."""
    print("=" * 70)
    print("🎬 VIDEO CREATE ORCHESTRATOR v4.0 - PROJE DURUM RAPORU")
    print("=" * 70)

    if not PROJECTS_DIR.exists():
        print(f"⚠️ Çalışma alanı klasörü bulunamadı: {PROJECTS_DIR}")
        return 0

    projects = [
        p for p in PROJECTS_DIR.glob("**/*")
        if p.is_dir() and (any(p.glob("*.mp4")) or (p / "prompts.json").exists() or (p / "prompts.md").exists())
    ]

    if not projects:
        projects = [p for p in PROJECTS_DIR.iterdir() if p.is_dir()]

    if not projects:
        print("ℹ️ Henüz 'projects/' altında proje bulunamadı.")
        print("💡 Yeni bir proje başlatmak için:")
        print("   python3 skills/video-create-orchestrator/scripts/orchestrate.py plan --product-name <marka_adi> --value-prop '<deger_onerisi>' --parts 2")
        return 0

    for p in sorted(projects):
        rel_path = rel_display(p)
        mp4_files = list_raw_clips(p)
        icon_file = p / "icon.png"
        has_json = (p / "prompts.json").exists()
        prompt_files = list(p.glob("*prompt*.md"))

        print(f"\n📁 Proje Klasörü: [{rel_path}]")
        prompt_tag = "✅ prompts.json + md" if (has_json and prompt_files) else (
            "✅ prompts.json" if has_json else (
                "✅ " + prompt_files[0].name if prompt_files else "❌ Yok (orchestrate.py plan çalıştırın)"
            )
        )
        print(f"   ├─ Manifest / Prompt: {prompt_tag}")
        print(f"   ├─ Kurgu Config     : {'✅ video_config.json' if (p / 'video_config.json').exists() else 'ℹ️ otomatik oluşturulacak'}")
        print(f"   ├─ Uygulama Logosu  : {'✅ icon.png mevcut' if icon_file.exists() else 'ℹ️ icon.png yok (opsiyonel)'}")
        print(f"   └─ Ham Video Parçaları ({len(mp4_files)} dosya):")

        total_dur = 0.0
        for mp4 in mp4_files:
            info = probe_file(mp4)
            if info:
                dur = info["duration"]
                total_dur += dur
                dim = f"{info['width']}x{info['height']}"
                audio_tag = "🔊 Ses Var" if info["has_audio"] else "🔇 Sessiz"
                status_tag = "🟢 UYGUN (8-10s)" if (7.5 <= dur <= 10.5) else f"⚠️ UYARI ({dur:.1f}s, hedef 8-10s)"
                print(f"      • {mp4.name}: {dur:.1f}s | {dim} | {audio_tag} | {status_tag}")
            else:
                print(f"      • {mp4.name}: (ffprobe okunamadı)")

        if mp4_files:
            print(f"   ⏱️ Toplam Ham Süre: {total_dur:.1f} saniye")
            rendered = find_rendered_output(p)
            if rendered:
                print(f"   🎉 Kurgulanmış Çıktı: ✅ {rel_display(rendered)}")
            else:
                print(f"   ⚙️ Sonraki Adım: python3 skills/video-create-orchestrator/scripts/orchestrate.py run --dir {rel_path}")
        elif has_json:
            print(f"   ⚙️ Sonraki Adım: python3 skills/video-create-orchestrator/scripts/orchestrate.py generate --dir {rel_path}")

    print("\n" + "=" * 70)
    return 0


def cmd_plan(args):
    """Calls ai-video-prompt-generator to create prompts.md + structured prompts.json + starter video_config.json."""
    norm_type = normalize_product_type(args.product_type)
    print(f"\n🚀 [Aşama 1] Otonom Video Planı & Manifest Derleniyor: {args.product_name} ({norm_type})...")

    if getattr(args, "dir", None):
        target_dir = resolve_target_dir(args.dir)
    else:
        slug = slugify(args.product_name)
        target_dir = PROJECTS_DIR / slug / f"{slug}_video-1"
    target_dir.mkdir(parents=True, exist_ok=True)

    output_file = Path(args.output) if args.output else (target_dir / "prompts.md")
    manifest_file = target_dir / "prompts.json"

    cmd = [
        sys.executable, str(PROMPT_GEN_SCRIPT),
        "--product-name", args.product_name,
        "--product-type", norm_type,
        "--value-prop", args.value_prop,
        "--format", args.format,
        "--hook-type", args.hook_type,
        "--aspect-ratio", args.aspect_ratio,
        "--provider", args.provider,
        "--flow-model", args.flow_model,
        "--higgsfield-model", args.higgsfield_model,
        "--editing-engine", args.editing_engine,
        "--output", str(output_file),
        "--manifest", str(manifest_file),
    ]
    if args.parts is not None:
        cmd.extend(["--parts", str(args.parts)])
    if getattr(args, "blueprint", None):
        cmd.extend(["--blueprint", str(Path(args.blueprint).resolve())])
    if args.character_profile:
        cmd.extend(["--character-profile", args.character_profile])
    if getattr(args, "scene_desc", None):
        cmd.extend(["--scene-desc", args.scene_desc])
    if getattr(args, "voice_desc", None):
        cmd.extend(["--voice-desc", args.voice_desc])
    if getattr(args, "voice_clone", None):
        cmd.extend(["--voice-clone", args.voice_clone])
    if getattr(args, "flow_ingredient", None):
        cmd.extend(["--flow-ingredient", args.flow_ingredient])
    if getattr(args, "scene_ref", None):
        cmd.extend(["--scene-ref", args.scene_ref])
    for ref in getattr(args, "reference_image", None) or []:
        cmd.extend(["--reference-image", ref])
    if getattr(args, "hook_text", None):
        cmd.extend(["--hook-text", args.hook_text])
    if getattr(args, "custom_p1", None):
        cmd.extend(["--custom-p1", args.custom_p1])
    if getattr(args, "custom_p2", None):
        cmd.extend(["--custom-p2", args.custom_p2])
    if getattr(args, "custom_p3", None):
        cmd.extend(["--custom-p3", args.custom_p3])
    if getattr(args, "custom_p4", None):
        cmd.extend(["--custom-p4", args.custom_p4])
    if not getattr(args, "motion_track", True):
        cmd.append("--no-motion-track")
    if getattr(args, "loop_archetype", None):
        cmd.extend(["--loop-archetype", args.loop_archetype])

    code, stdout, stderr = run_cmd(cmd)
    if code != 0:
        print(f"❌ Prompt derleme hatası: {stderr or stdout}")
        return 1

    cfg_path = create_starter_video_config(
        target_dir=target_dir,
        brand_name=args.product_name,
        product_type=norm_type,
        value_prop=args.value_prop,
        brand_color=args.brand_color,
        framing_mode=args.framing,
        pip_source=args.pip_source,
        creator_mode=(args.mode == "creator"),
    )

    state = inspect_project_state(target_dir)

    print(f"✅ Prompt paketi oluşturuldu : {rel_display(output_file)}")
    print(f"✅ Yapısal manifest          : {rel_display(manifest_file)}")
    print(f"✅ Kurgu manifesti           : {rel_display(cfg_path)}")
    print(f"\n👉 Sonraki Otonom Adım ({state['agent_action']}):")
    print(f"   {state['next_command']}")
    return 0


def parse_part_filter(parts_arg: str):
    if not parts_arg:
        return None
    selected = set()
    for token in parts_arg.split(","):
        token = token.strip()
        if token.isdigit():
            selected.add(int(token))
    return selected or None


def extract_urls_from_obj(obj):
    urls = []
    if isinstance(obj, str):
        if obj.startswith(("http://", "https://")) and any(ext in obj.lower() for ext in (".mp4", ".mov", "video", "cloudfront", "googleapis", "higgsfield")):
            urls.append(obj)
    elif isinstance(obj, dict):
        for v in obj.values():
            urls.extend(extract_urls_from_obj(v))
    elif isinstance(obj, list):
        for item in obj:
            urls.extend(extract_urls_from_obj(item))
    # Deduplicate preserving order
    seen = set()
    out = []
    for u in urls:
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out


def cmd_generate(args):
    """Stage 2 autonomous generation orchestrator (Google Flow Browser Packet OR Higgsfield CLI)."""
    target_dir = resolve_target_dir(args.dir)
    if not target_dir.exists():
        print(f"❌ Proje klasörü bulunamadı: {target_dir}")
        return 1

    manifest_path = target_dir / "prompts.json"
    if not manifest_path.exists():
        print(f"❌ `{rel_display(manifest_path)}` bulunamadı. Önce `orchestrate.py plan` çalıştırın.")
        return 1

    manifest = load_json_safe(manifest_path)
    gen_cfg = manifest.get("generation", {})
    provider = args.provider if args.provider != "auto" else gen_cfg.get("default_provider", "google_flow_browser")
    part_filter = parse_part_filter(args.parts)

    pending_parts = []
    for part in manifest.get("parts", []):
        p_num = int(part["part_number"])
        if part_filter and p_num not in part_filter:
            continue
        target_file = target_dir / part.get("target_file", f"part{p_num}.mp4")
        if target_file.exists() and not part_filter and not args.force:
            continue
        pending_parts.append(part)

    if not pending_parts:
        print(f"✅ `{rel_display(target_dir)}` için üretilecek eksik parça kalmadı.")
        inspect_project_state(target_dir)
        return 0

    # Verify any referenced local images exist before spending effort/credits
    missing_refs = []
    for part in pending_parts:
        for ref in part.get("reference_images", []):
            rp = Path(ref)
            resolved = rp if rp.is_absolute() else (target_dir / rp if (target_dir / rp).exists() else WORKSPACE_ROOT / rp)
            if not resolved.exists():
                missing_refs.append(ref)
    if missing_refs:
        payload = {
            "status": "NEEDS_USER_INPUT",
            "provider": provider,
            "missing_reference_images": sorted(set(missing_refs)),
            "message": "Image-to-Video için referans görseller eksik; kullanıcıdan dosya yolunu isteyin.",
        }
        if args.json:
            print(json.dumps(payload, indent=2, ensure_ascii=False))
        else:
            print("⚠️ Referans görsel eksik (kullanıcıdan istenmeli):")
            for r in payload["missing_reference_images"]:
                print(f"   - {r}")
        return 2

    if provider == "google_flow_browser":
        flow_cfg = gen_cfg.get("google_flow", {})
        model = args.model or flow_cfg.get("model") or DEFAULT_FLOW_MODEL
        job_packet = {
            "schema_version": "4.0",
            "status": "READY_FOR_BROWSER_AGENT",
            "provider": "google_flow_browser",
            "project_dir": str(target_dir),
            "target_url": flow_cfg.get("url", "https://flow.google.com"),
            "model": model,
            "fallback_model": flow_cfg.get("fallback_model", FALLBACK_FLOW_MODEL),
            "aspect_ratio": flow_cfg.get("aspect_ratio", "9:16"),
            "outputs_per_prompt": int(flow_cfg.get("outputs_per_prompt", 1)),
            "flow_ingredient": flow_cfg.get("flow_ingredient", ""),
            "scene_ref": flow_cfg.get("scene_ref", ""),
            "max_clips_per_browser_turn": 1,
            "strict_part_continuity_gate": True,
            "camera_lock_mode": "flexible",
            "requires_user_confirmation_before_submit": not args.execute,
            "verified_ui_protocol": [
                "1. Open https://flow.google.com (if redirected to accounts.google.com or CAPTCHA appears, PAUSE and ask the user to sign in / verify in the browser pane, then resume in the same tab).",
                "2. Create a New project (if a 'What's new' modal blocks interaction, reload the project page once).",
                f"3. In the right-hand Agent panel ('Untitled session'), open Agent settings (gear icon) -> Video defaults -> select Model: '{model}' (fallback '{flow_cfg.get('fallback_model', FALLBACK_FLOW_MODEL)}'), Aspect Ratio: '{flow_cfg.get('aspect_ratio', '9:16')}', Outputs: x{int(flow_cfg.get('outputs_per_prompt', 1))}.",
                "4. STRICT 1-CLIP-PER-TURN & COMPACT PROMPT RULE: Send ONLY ONE clip per browser subagent message (<~1,000 chars) via `generate_video_with_references` (note: `generate_video_with_first_frame` cannot combine `@Me` voice cloning).",
                "5. DUAL-TAG ROLE SEPARATION: Attach @scene_ref for 100% background room, items/furniture, non-mirrored layout, character face & clothing lock (NEVER re-describe room objects in text) and @Me STRICTLY for VOICE CLONE ONLY; include 'STRICTLY NO on-screen text, NO subtitles, NO captions.'",
                "6. HARD PART CONTINUITY GATE (Camera-Angle Exception): After downloading Part N, IMMEDIATELY run `orchestrate.py verify-part --clip <partN.mp4> --ref <scene_ref_image>` + visual frame inspection. Camera angle/framing MAY vary slightly across parts, BUT background room details, furniture/items, non-mirrored layout, and reference character/clothing MUST remain 100% identical with zero hallucinated extras. NEVER advance to Part N+1 until Part N passes!",
            ],
            "post_part_verify_command": (
                f"python3 skills/video-create-orchestrator/scripts/orchestrate.py verify-part "
                f"--clip <DOWNLOADED_PART_MP4> --ref <SCENE_REFERENCE_IMAGE> --camera-lock flexible --json"
            ),
            "jobs": [
                {
                    "part_number": p["part_number"],
                    "target_file": p.get("target_file", f"part{p['part_number']}.mp4"),
                    "phase_name": p.get("phase_name", ""),
                    "flow_ingredient": p.get("flow_ingredient", flow_cfg.get("flow_ingredient", "")),
                    "reference_images": p.get("reference_images", []),
                    "prompt": p["google_flow_prompt"],
                }
                for p in pending_parts
            ],
            "post_download_command": (
                f"python3 skills/video-create-orchestrator/scripts/orchestrate.py run "
                f"--dir {rel_display(target_dir)} --from <BROWSER_DOWNLOADS_DIR>"
            ),
        }
        packet_path = target_dir / "flow_browser_job.json"
        save_json(packet_path, job_packet)
        inspect_project_state(target_dir)

        if args.json:
            print(json.dumps(job_packet, indent=2, ensure_ascii=False))
        else:
            print("=" * 72)
            print(f"🌐 [Aşama 2] GOOGLE FLOW BROWSER AGENT İŞ PAKETİ HAZIR ({len(pending_parts)} Parça)")
            print("=" * 72)
            print(f"• İş Paketi Dosyası : {rel_display(packet_path)}")
            print(f"• Hedef URL         : {job_packet['target_url']}")
            print(f"• Model / Oran      : {job_packet['model']} | {job_packet['aspect_ratio']} | x{job_packet['outputs_per_prompt']}")
            if job_packet["flow_ingredient"]:
                print(f"• Flow Ingredient   : {job_packet['flow_ingredient']}")
            print("• Üretilecek Parçalar:")
            for j in job_packet["jobs"]:
                print(f"   - Part {j['part_number']} -> {j['target_file']} ({len(j['prompt'])} karakter)")
            print("\n🤖 Antigravity Tarayıcı Ajanı (browser subagent) bu paketi doğrudan icra edebilir.")
            print(f"👉 İndirme sonrası tek komutla kurgu + denetim:\n   {job_packet['post_download_command']}")
            print("=" * 72)
        return 0

    # Provider: higgsfield_cli
    hf_bin = find_higgsfield_bin()
    if not hf_bin:
        msg = "Higgsfield CLI (`higgsfield`) sistemde bulunamadı. `npm i -g @higgsfield/cli` veya `~/.local/bin/higgsfield` kurun."
        if args.json:
            print(json.dumps({"status": "NEEDS_USER_INPUT", "provider": "higgsfield_cli", "message": msg}, ensure_ascii=False))
        else:
            print(f"❌ {msg}")
        return 1

    hf_cfg = gen_cfg.get("higgsfield", {})
    hf_model = args.model or hf_cfg.get("model") or "seedance_2_0"
    aspect_ratio = hf_cfg.get("aspect_ratio", "9:16")

    results = []
    for part in pending_parts:
        p_num = int(part["part_number"])
        prompt_text = part.get("higgsfield_prompt") or part.get("google_flow_prompt") or ""
        refs = part.get("reference_images", [])

        if not args.execute:
            # Safe cost estimate dry-run
            cmd = [hf_bin, "generate", "cost", hf_model, "--prompt", prompt_text, "--aspect-ratio", aspect_ratio, "--json"]
            for r in refs[:1]:
                rp = Path(r) if Path(r).is_absolute() else (target_dir / r if (target_dir / r).exists() else WORKSPACE_ROOT / r)
                cmd.extend(["--start-image", str(rp)])
            code, stdout, stderr = run_cmd(cmd)
            parsed = None
            try:
                parsed = json.loads(stdout) if stdout.strip() else None
            except Exception:
                parsed = None
            results.append({
                "part_number": p_num,
                "target_file": part.get("target_file", f"part{p_num}.mp4"),
                "mode": "dry_run_cost",
                "model": hf_model,
                "returncode": code,
                "cost_response": parsed if parsed is not None else (stdout.strip() or stderr.strip()),
            })
        else:
            cmd = [
                hf_bin, "generate", "create", hf_model,
                "--prompt", prompt_text,
                "--aspect-ratio", aspect_ratio,
                "--wait", "--wait-timeout", "20m", "--wait-interval", "5s",
                "--json",
            ]
            for r in refs[:1]:
                rp = Path(r) if Path(r).is_absolute() else (target_dir / r if (target_dir / r).exists() else WORKSPACE_ROOT / r)
                cmd.extend(["--start-image", str(rp)])
            code, stdout, stderr = run_cmd(cmd)
            target_path = target_dir / part.get("target_file", f"part{p_num}.mp4")
            downloaded = False
            video_url = None
            if code == 0 and stdout.strip():
                try:
                    resp = json.loads(stdout)
                    urls = extract_urls_from_obj(resp)
                    if urls:
                        video_url = urls[0]
                        urllib.request.urlretrieve(video_url, str(target_path))
                        downloaded = target_path.exists() and target_path.stat().st_size > 0
                except Exception as exc:
                    stderr = f"{stderr}\nDownload error: {exc}".strip()
            if downloaded:
                part["status"] = "generated"
            results.append({
                "part_number": p_num,
                "target_file": target_path.name,
                "mode": "execute",
                "model": hf_model,
                "returncode": code,
                "video_url": video_url,
                "downloaded": downloaded,
                "error": stderr.strip() if not downloaded else "",
            })

    if args.execute:
        save_json(manifest_path, manifest)
    inspect_project_state(target_dir)

    summary = {
        "status": "DRY_RUN_COST_ESTIMATE" if not args.execute else "GENERATED",
        "provider": "higgsfield_cli",
        "model": hf_model,
        "project_dir": rel_display(target_dir),
        "results": results,
    }
    if args.json:
        print(json.dumps(summary, indent=2, ensure_ascii=False))
    else:
        print("=" * 72)
        print(f"⚡ [Aşama 2] HIGGSFIELD CLI ({'MALİYET TAHMİNİ / DRY-RUN' if not args.execute else 'ÜRETİM TAMAMLANDI'})")
        print("=" * 72)
        for r in results:
            if not args.execute:
                print(f"• Part {r['part_number']} ({r['target_file']}): {r['cost_response']}")
            else:
                tag = "✅ İndirildi" if r["downloaded"] else f"❌ Hata ({r['error']})"
                print(f"• Part {r['part_number']} ({r['target_file']}): {tag}")
        if not args.execute:
            print(f"\n👉 Onaylıyorsanız üretimi başlatmak için `--execute` ekleyin:")
            print(f"   python3 skills/video-create-orchestrator/scripts/orchestrate.py generate --dir {rel_display(target_dir)} --provider higgsfield_cli --model {hf_model} --execute")
        print("=" * 72)
    return 0


def cmd_ingest(args):
    """Automatically maps downloaded video files into part1.mp4, part2.mp4... and runs check-raw."""
    target_dir = resolve_target_dir(args.dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = target_dir / "prompts.json"
    manifest = load_json_safe(manifest_path)

    sources = args.from_paths or [str(Path.home() / "Downloads")]
    cutoff = (time.time() - args.since_minutes * 60) if (args.since_minutes and args.since_minutes > 0) else 0

    candidates = []
    for s in sources:
        p = Path(s).expanduser().resolve()
        if not p.exists():
            print(f"⚠️ Kaynak bulunamadı, atlanıyor: {p}")
            continue
        if p.is_file() and p.suffix.lower() in (".mp4", ".mov", ".webm"):
            candidates.append(p)
        elif p.is_dir():
            for f in p.iterdir():
                if f.is_file() and f.suffix.lower() in (".mp4", ".mov", ".webm"):
                    if cutoff == 0 or f.stat().st_mtime >= cutoff:
                        candidates.append(f)

    # Sort chronologically oldest -> newest so sequential downloads match Part 1, Part 2...
    candidates = sorted(set(candidates), key=lambda f: (f.stat().st_mtime, f.name))

    if not candidates:
        print("❌ İçe aktarılacak uygun .mp4/.mov dosyası bulunamadı.")
        return 1

    # Determine target slots
    expected_slots = []
    if manifest.get("parts"):
        for part in manifest["parts"]:
            name = part.get("target_file", f"part{part['part_number']}.mp4")
            if args.overwrite or not (target_dir / name).exists():
                expected_slots.append((part, target_dir / name))
    else:
        idx = 1
        while len(expected_slots) < len(candidates):
            slot = target_dir / f"part{idx}.mp4"
            if args.overwrite or not slot.exists():
                expected_slots.append((None, slot))
            idx += 1

    if not expected_slots:
        print("ℹ️ Tüm hedef parça yuvaları zaten dolu (üzerine yazmak için `--overwrite` kullanın).")
        return 0

    ingested = []
    for src, (part_obj, dst) in zip(candidates, expected_slots):
        if args.move:
            shutil.move(str(src), str(dst))
        else:
            shutil.copy2(str(src), str(dst))
        if part_obj is not None:
            part_obj["status"] = "generated"
        ingested.append((src.name, dst.name))
        print(f"📥 İçe aktarıldı: {src.name}  ➔  {rel_display(dst)}")

    if manifest:
        save_json(manifest_path, manifest)

    inspect_project_state(target_dir)

    if not args.skip_check:
        check_ns = argparse.Namespace(dir=str(target_dir), json=False)
        return cmd_check_raw(check_ns)
    return 0


def _compute_ssim_gray(a, b) -> float:
    """Lightweight SSIM on float32 [0..255] grayscale arrays (no scikit-image dependency)."""
    import numpy as np
    c1 = (0.01 * 255) ** 2
    c2 = (0.03 * 255) ** 2
    mu_a = float(np.mean(a))
    mu_b = float(np.mean(b))
    var_a = float(np.var(a))
    var_b = float(np.var(b))
    cov = float(np.mean((a - mu_a) * (b - mu_b)))
    num = (2 * mu_a * mu_b + c1) * (2 * cov + c2)
    den = (mu_a ** 2 + mu_b ** 2 + c1) * (var_a + var_b + c2)
    return float(num / den) if den > 0 else 0.0


def _detect_clip_vad_onset(clip_path: Path, threshold_db: float = -26.0) -> float:
    import wave
    import tempfile
    import numpy as np
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        tmp_wav = Path(tf.name)
    try:
        code, _, _ = run_cmd([
            "ffmpeg", "-y", "-v", "error", "-i", str(clip_path),
            "-vn", "-ac", "1", "-ar", "16000", "-acodec", "pcm_s16le", str(tmp_wav),
        ])
        if code != 0 or not tmp_wav.exists():
            return 0.0
        with wave.open(str(tmp_wav), "rb") as wf:
            sr = wf.getframerate()
            raw = wf.readframes(wf.getnframes())
        samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        win = int(sr * 0.01)
        if len(samples) < win * 3:
            return 0.0
        n_w = len(samples) // win
        rms = np.sqrt(np.mean(samples[: n_w * win].reshape(n_w, win) ** 2, axis=1) + 1e-10)
        db = 20.0 * np.log10(rms)
        for i in range(len(db) - 3):
            if db[i] > threshold_db and db[i + 1] > threshold_db and db[i + 2] > threshold_db:
                return round(max(0.0, i * 0.01), 3)
        return round(len(samples) / sr, 3)
    finally:
        tmp_wav.unlink(missing_ok=True)


def cmd_verify_part(args):
    """
    HARD PART-BY-PART ROOM, ITEM, CHARACTER & ACOUSTIC CONTINUITY GATE.
    Compares a generated partN.mp4 against the reference scene photo (--ref).
    - Default mode (`--camera-lock flexible`): Camera angle/framing MAY vary naturally across
      parts (e.g., wide diagonal -> intimate CTA close-up), PROVIDED background room details,
      lighting polarity, furniture/items, non-mirrored layout, and reference character/clothing
      remain 100% identical (zero hallucinated extras).
    - Strict mode (`--camera-lock strict`): Also enforces pixel-aligned camera angle SSIM +
      bottom-30% desk-orientation lock.
    Blocks advancing to Part N+1 (exit code 2) with explicit root-cause diagnosis & remediation
    whenever room details, layout mirroring, or audio pacing fail!
    """
    clip_path = Path(args.clip).expanduser().resolve()
    ref_path = Path(args.ref).expanduser().resolve()
    if not clip_path.exists():
        print(f"❌ Klip bulunamadı: {clip_path}")
        return 1
    if not ref_path.exists():
        print(f"❌ Referans fotoğraf bulunamadı: {ref_path}")
        return 1

    info = probe_file(clip_path)
    if not info:
        print(f"❌ ffprobe klip dosyasını okuyamadı: {clip_path}")
        return 1

    import cv2
    import numpy as np

    ref_bgr = cv2.imread(str(ref_path))
    if ref_bgr is None:
        print(f"❌ Referans fotoğraf açılamadı: {ref_path}")
        return 1

    cap = cv2.VideoCapture(str(clip_path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    sample_times = [0.5, 2.5, min(5.5, max(1.0, info["duration"] - 1.0))]
    frames = []
    for ts in sample_times:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(ts * fps))
        ok, fr = cap.read()
        if ok and fr is not None:
            frames.append((ts, fr))
    cap.release()

    if not frames:
        print(f"❌ Klipten kare okunamadı: {clip_path}")
        return 1

    camera_lock = getattr(args, "camera_lock", "flexible") or "flexible"

    # Normalize to 360x640 (9:16) for consistent structural/palette/layout comparison
    tw, th = 360, 640
    ref_rs = cv2.resize(ref_bgr, (tw, th), interpolation=cv2.INTER_AREA)
    ref_gray = cv2.cvtColor(ref_rs, cv2.COLOR_BGR2GRAY).astype(np.float32)
    ref_hsv = cv2.cvtColor(ref_rs, cv2.COLOR_BGR2HSV)
    ref_lab = cv2.cvtColor(ref_rs, cv2.COLOR_BGR2LAB)
    ref_edges = cv2.Canny(ref_gray.astype(np.uint8), 50, 150).astype(np.float32)

    # Outer background mask (walls/shelves/piano/edges)
    bg_mask = np.zeros((th, tw), dtype=bool)
    bg_mask[: int(th * 0.34), :] = True
    bg_mask[:, : int(tw * 0.22)] = True
    bg_mask[:, int(tw * 0.78) :] = True
    bg_mask_u8 = bg_mask.astype(np.uint8) * 255

    # Viewpoint-invariant left/right upper-room halves (detects room walls/shelves & mirroring)
    left_bg = np.zeros((th, tw), dtype=np.uint8)
    left_bg[: int(th * 0.65), : int(tw * 0.35)] = 255
    right_bg = np.zeros((th, tw), dtype=np.uint8)
    right_bg[: int(th * 0.65), int(tw * 0.65) :] = 255

    def _lab_hist(lab_img, mask_u8):
        h = cv2.calcHist([lab_img], [0, 1, 2], mask_u8, [8, 8, 8], [0, 256, 0, 256, 0, 256])
        cv2.normalize(h, h)
        return h

    ref_hsv_hist = cv2.calcHist([ref_hsv], [0, 1], bg_mask_u8, [30, 32], [0, 180, 0, 256])
    cv2.normalize(ref_hsv_hist, ref_hsv_hist)
    ref_lab_bg = _lab_hist(ref_lab, bg_mask_u8)
    ref_lab_left = _lab_hist(ref_lab, left_bg)
    ref_lab_right = _lab_hist(ref_lab, right_bg)
    ref_lr_luma_diff = float(ref_gray[right_bg > 0].mean() - ref_gray[left_bg > 0].mean())

    bg_ssim_scores = []
    full_ssim_scores = []
    bottom_ssim_scores = []
    bottom_flip_ssim_scores = []
    hsv_corr_scores = []
    edge_corr_scores = []
    bg_lab_scores = []
    left_lab_scores = []
    right_lab_scores = []
    mirror_lab_scores = []
    clip_lr_diffs = []

    bottom_y = int(th * 0.70)
    ref_bottom = ref_gray[bottom_y:, :]
    ref_bottom_flip = ref_bottom[:, ::-1]

    for _, fr in frames:
        fr_rs = cv2.resize(fr, (tw, th), interpolation=cv2.INTER_AREA)
        fr_gray = cv2.cvtColor(fr_rs, cv2.COLOR_BGR2GRAY).astype(np.float32)
        fr_hsv = cv2.cvtColor(fr_rs, cv2.COLOR_BGR2HSV)
        fr_lab = cv2.cvtColor(fr_rs, cv2.COLOR_BGR2LAB)
        fr_edges = cv2.Canny(fr_gray.astype(np.uint8), 50, 150).astype(np.float32)

        bg_ssim_scores.append(_compute_ssim_gray(ref_gray[bg_mask], fr_gray[bg_mask]))
        full_ssim_scores.append(_compute_ssim_gray(ref_gray, fr_gray))
        bottom_ssim_scores.append(_compute_ssim_gray(ref_bottom, fr_gray[bottom_y:, :]))
        bottom_flip_ssim_scores.append(_compute_ssim_gray(ref_bottom_flip, fr_gray[bottom_y:, :]))

        fr_hsv_hist = cv2.calcHist([fr_hsv], [0, 1], bg_mask_u8, [30, 32], [0, 180, 0, 256])
        cv2.normalize(fr_hsv_hist, fr_hsv_hist)
        hsv_corr_scores.append(float(cv2.compareHist(ref_hsv_hist, fr_hsv_hist, cv2.HISTCMP_CORREL)))

        bg_lab_scores.append(float(cv2.compareHist(ref_lab_bg, _lab_hist(fr_lab, bg_mask_u8), cv2.HISTCMP_CORREL)))
        fr_lab_left = _lab_hist(fr_lab, left_bg)
        fr_lab_right = _lab_hist(fr_lab, right_bg)
        left_lab_scores.append(float(cv2.compareHist(ref_lab_left, fr_lab_left, cv2.HISTCMP_CORREL)))
        right_lab_scores.append(float(cv2.compareHist(ref_lab_right, fr_lab_right, cv2.HISTCMP_CORREL)))
        mirror_lab_scores.append(float(cv2.compareHist(ref_lab_right, fr_lab_left, cv2.HISTCMP_CORREL)))
        clip_lr_diffs.append(float(fr_gray[right_bg > 0].mean() - fr_gray[left_bg > 0].mean()))

        r_e = ref_edges[bg_mask]
        f_e = fr_edges[bg_mask]
        denom = float(np.linalg.norm(r_e) * np.linalg.norm(f_e))
        edge_corr_scores.append(float(np.dot(r_e, f_e) / denom) if denom > 0 else 0.0)

    avg_bg_ssim = round(float(np.mean(bg_ssim_scores)), 3)
    avg_full_ssim = round(float(np.mean(full_ssim_scores)), 3)
    avg_bottom_ssim = round(float(np.mean(bottom_ssim_scores)), 3)
    avg_bottom_flip_ssim = round(float(np.mean(bottom_flip_ssim_scores)), 3)
    avg_hsv_corr = round(float(np.mean(hsv_corr_scores)), 3)
    avg_edge_corr = round(float(np.mean(edge_corr_scores)), 3)
    avg_bg_lab = round(float(np.mean(bg_lab_scores)), 3)
    avg_left_lab = round(float(np.mean(left_lab_scores)), 3)
    avg_right_lab = round(float(np.mean(right_lab_scores)), 3)
    avg_lr_lab = round(0.5 * (avg_left_lab + avg_right_lab), 3)
    avg_mirror_lab = round(float(np.mean(mirror_lab_scores)), 3)
    avg_clip_lr_diff = round(float(np.mean(clip_lr_diffs)), 1)
    vad_onset = _detect_clip_vad_onset(clip_path)

    # Viewpoint-invariant directional lighting polarity preservation (catches wall swaps & horizontal flips)
    if abs(ref_lr_luma_diff) >= 25.0:
        polarity_score = round(max(0.0, min(1.0, avg_clip_lr_diff / ref_lr_luma_diff)), 3)
    else:
        polarity_score = 1.0

    layout_mirrored = bool(
        (abs(ref_lr_luma_diff) >= 25.0 and (avg_clip_lr_diff * ref_lr_luma_diff < -150.0))
        or (avg_mirror_lab > avg_left_lab + 0.12 and avg_mirror_lab > 0.38)
        or (avg_bottom_flip_ssim > avg_bottom_ssim + 0.15 and avg_bottom_flip_ssim > 0.45)
    )

    if camera_lock == "strict":
        fidelity_score = round(
            100.0 * (
                0.35 * max(0.0, min(1.0, avg_bg_ssim))
                + 0.30 * max(0.0, min(1.0, avg_hsv_corr))
                + 0.20 * max(0.0, min(1.0, avg_edge_corr * 2.5))
                + 0.15 * max(0.0, min(1.0, avg_bottom_ssim))
            ),
            1,
        )
    else:
        # Flexible camera-angle mode (DEFAULT): allows angle/shot-size variation ONLY when
        # room surface palette (HSV), L/R wall/shelf zones (LAB), and directional polarity all hold!
        fidelity_score = round(
            100.0 * (
                0.35 * max(0.0, min(1.0, avg_lr_lab))
                + 0.25 * max(0.0, min(1.0, avg_bg_lab))
                + 0.25 * max(0.0, min(1.0, avg_hsv_corr))
                + 0.15 * max(0.0, min(1.0, polarity_score))
            ),
            1,
        )

    root_causes = []
    remediations = []
    min_lr_lab = getattr(args, "min_lr_lab", 0.72)
    min_bottom_ssim = getattr(args, "min_bottom_ssim", 0.38)
    effective_min_fidelity = args.min_fidelity if args.min_fidelity is not None else (72.0 if camera_lock == "flexible" else 55.0)

    if layout_mirrored:
        root_causes.append(
            f"LAYOUT_MIRRORED (mirror_lab={avg_mirror_lab} vs left_lab={avg_left_lab}, "
            f"L/R luma={avg_clip_lr_diff} vs ref={ref_lr_luma_diff:.1f}, bottom_flip={avg_bottom_flip_ssim} vs {avg_bottom_ssim}): "
            "Oda düzeni veya alt masa yatay olarak aynalanmış / duvar yönleri ters dönmüş."
        )
        remediations.append(
            "Prompta kesin non-mirrored düzen kilidi ekle (DO NOT flip or mirror) ve oda nesnelerini metinde tarif etme."
        )

    if camera_lock == "strict":
        if avg_bg_ssim < args.min_bg_ssim or avg_hsv_corr < args.min_hsv_corr or avg_bottom_ssim < min_bottom_ssim:
            root_causes.append(
                f"CAMERA_ANGLE_OR_ROOM_DRIFT (bg_ssim={avg_bg_ssim} < {args.min_bg_ssim}, "
                f"hsv_corr={avg_hsv_corr} < {args.min_hsv_corr}, bottom_ssim={avg_bottom_ssim} < {min_bottom_ssim}): "
                "Strict kamera açısı modunda oda/mobilya/kamera açısı referans fotoğraftan sapmış."
            )
            remediations.extend([
                "Prompt metnindeki TÜM oda/duvar/raf/eşya tariflerini sil (çift koşullandırma / halüsinasyon önleyici) ve ~900 karakter altında kompakt tut.",
                "Yalnızca `@<SahneRef>` etiketini görsel/oda kilidi olarak ata; `@Me` avatarını kesinlikle 'STRICTLY VOICE CLONE ONLY' olarak sınırla.",
                "Kamera açısının birebir aynı olması şart değilse `--camera-lock flexible` (varsayılan) modunu kullan.",
            ])
    else:
        if (
            avg_lr_lab < min_lr_lab
            or avg_bg_lab < 0.68
            or avg_hsv_corr < args.min_hsv_corr
            or (abs(ref_lr_luma_diff) >= 25.0 and polarity_score < 0.65)
        ):
            root_causes.append(
                f"ROOM_DETAILS_OR_ITEMS_DRIFT (avg_lr_lab={avg_lr_lab} < {min_lr_lab}, "
                f"bg_lab={avg_bg_lab}, bg_hsv={avg_hsv_corr} < {args.min_hsv_corr}, polarity={polarity_score}): "
                "Kamera açısı istisnasına rağmen arka plan oda duvarı/rafları/yüzeyleri veya eşyaları referans fotoğraftan sapmış!"
            )
            remediations.extend([
                "Prompt metninden 'dark wall', 'floating LED shelves', 'desk', 'piano' gibi TÜM oda/eşya kelimelerini kaldır — bunları metinde anmak modelin stok YouTuber stüdyosu (ekstra hoparlör/monitör/raf) uydurmasına yol açar!",
                "Sadece `@<SahneRef>` görsel kilidini ve `@Me` (STRICTLY VOICE CLONE ONLY) ayrımını kullan; promptu ~850–950 karakter kompakt tut.",
                "Klip karesiyle referans fotoğrafı obje-obje kıyasla (referansta olmayan TEK BİR ekstra eşya/raf/monitör/hoparlör varsa klibi reddet).",
            ])

    if not info["has_audio"]:
        root_causes.append("MISSING_AUDIO: Klipte ses kanalı yok.")
        remediations.append("Flow ayarlarında 'Return silent videos' kapalı olduğundan emin ol.")

    if not (7.5 <= info["duration"] <= 10.5):
        root_causes.append(f"DURATION_OUT_OF_RANGE: Klip süresi {info['duration']:.2f}s (hedef 7.5–10.5s).")
        remediations.append("Modelin 8-10s video modunda (Omni 1.2 Flash) çalıştığını doğrula.")

    if vad_onset > 0.45:
        root_causes.append(f"EXCESSIVE_SPEECH_ONSET_LAG: Fiziksel konuşma {vad_onset:.2f}s'de başlıyor (>0.45s).")
        remediations.append("Promptta 'Start speaking immediately at 00:00.00 with zero delay' direktifini güçlendir veya Auto-VAD trim uygula.")

    passed = (len(root_causes) == 0) and (fidelity_score >= effective_min_fidelity)
    if not passed and not root_causes:
        root_causes.append(f"LOW_FIDELITY_SCORE: Genel oda/eşya tutarlılık skoru {fidelity_score}/100 < {effective_min_fidelity}.")
        remediations.append("Görsel kareyi referans fotoğrafla obje-obje kıyasla; tek bir uydurulmuş eşya/raf/duvar değişimi varsa parçayı yenile.")

    report = {
        "clip": str(clip_path),
        "reference": str(ref_path),
        "camera_lock": camera_lock,
        "camera_angle_policy": (
            "CAMERA_ANGLE_VARIATION_ALLOWED: Camera framing/angle may vary across parts, "
            "but background room details, furniture/items, non-mirrored layout, and reference character/clothing MUST strictly match."
            if camera_lock == "flexible"
            else "STRICT_CAMERA_LOCK: Exact pixel-aligned camera angle, room geometry, and desk placement enforced."
        ),
        "passed": passed,
        "block_next_part": not passed,
        "fidelity_score": fidelity_score,
        "min_fidelity": effective_min_fidelity,
        "metrics": {
            "bg_lab_corr": avg_bg_lab,
            "left_lab_corr": avg_left_lab,
            "right_lab_corr": avg_right_lab,
            "avg_lr_lab": avg_lr_lab,
            "polarity_score": polarity_score,
            "mirror_lab_corr": avg_mirror_lab,
            "layout_mirrored": layout_mirrored,
            "bg_ssim": avg_bg_ssim,
            "full_ssim": avg_full_ssim,
            "bottom_ssim": avg_bottom_ssim,
            "bg_hsv_corr": avg_hsv_corr,
            "bg_edge_corr": avg_edge_corr,
            "duration_s": round(info["duration"], 2),
            "resolution": f"{info['width']}x{info['height']}",
            "has_audio": info["has_audio"],
            "vad_onset_s": vad_onset,
        },
        "mandatory_visual_eye_qa": [
            "OBJECT-BY-OBJECT DIFF: List EVERY item visible in the clip background (shelves, books, speakers, monitors, mics, desk, wall panels). Does ANY item appear that is NOT in the reference photo? If YES -> INSTANT REJECT!",
            "SHELF & WALL FIDELITY: Exact same shelf count, book orientation (horizontal vs vertical), wall color/molding, and lighting?",
            "NON-MIRRORED LAYOUT & SINGLETON OBJECTS: Piano/mic/desk on exact same side with ZERO duplicates or separate hallucinated desks?",
            "CHARACTER & CLOTHING: Exact same face, hair, and t-shirt graphic with ZERO AI-rendered on-screen text/captions?",
            "Note: Subtle camera-angle / shot-size variation is ALLOWED ONLY when all 4 checks above pass 100%.",
        ],
        "root_causes": root_causes,
        "remediations": remediations,
    }

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print("=" * 72)
        print(f"🔎 PART ODA/EŞYA/KARAKTER KAPISI ({camera_lock.upper()}): {clip_path.name} vs {ref_path.name}")
        print("=" * 72)
        print(f"• Sonuç                  : {'✅ GEÇTİ (Sonraki parçaya geçilebilir)' if passed else '⛔ ENGELLENDİ (Sonraki parçaya GEÇME!)'}")
        print(f"• Oda & Eşya Skoru       : {fidelity_score}/100 (Eşik: >= {effective_min_fidelity})")
        print(f"• Oda LAB / HSV / Polar. : L/R_LAB={avg_lr_lab} | BG_LAB={avg_bg_lab} | HSV={avg_hsv_corr} | Polarite={polarity_score} | Aynalama={layout_mirrored}")
        print(f"• Piksel SSIM (Referans) : BG_SSIM={avg_bg_ssim} | Alt_SSIM={avg_bottom_ssim} | Kenar={avg_edge_corr}")
        print(f"• Süre / Fiziksel VAD    : {info['duration']:.2f}s | Konuşma başlangıcı: {vad_onset:.3f}s")
        if camera_lock == "flexible":
            print("• Kamera Açısı İstisnası : ✅ Açık (açı değişebilir; oda, eşya ve karakter %100 aynı kalmalı)")
        if root_causes:
            print("\n⚠️ TESPİT EDİLEN KÖK NEDENLER:")
            for rc in root_causes:
                print(f"   - {rc}")
            print("\n🛠️ OTOMATİK DÜZELTME ÖNERİLERİ (Yeniden Üretim Öncesi):")
            for rem in remediations:
                print(f"   - {rem}")
        print("=" * 72)

    return 0 if passed else 2


def cmd_check_raw(args):
    """Verifies that all video parts in directory satisfy 8-10s Gemini Omni constraints."""
    target_dir = resolve_target_dir(args.dir)
    disp_target = rel_display(target_dir)

    if not target_dir.exists():
        print(f"❌ Klasör bulunamadı: {target_dir}")
        return 1

    mp4_files = list_raw_clips(target_dir)
    if not mp4_files:
        print(f"❌ Klasörde hiç ham video (.mp4/.mov) bulunamadı: {disp_target}")
        return 1

    report_items = []
    all_passed = True
    total_duration = 0.0

    for f in mp4_files:
        info = probe_file(f)
        if not info:
            report_items.append({"file": f.name, "ok": False, "error": "ffprobe_failed"})
            all_passed = False
            continue
        dur = info["duration"]
        total_duration += dur
        is_dur_ok = (7.5 <= dur <= 10.5)
        is_dim_ok = (info["height"] >= info["width"])
        if not is_dur_ok:
            all_passed = False
        report_items.append({
            "file": f.name,
            "duration": round(dur, 2),
            "width": info["width"],
            "height": info["height"],
            "has_audio": info["has_audio"],
            "is_vertical": is_dim_ok,
            "is_duration_ok": is_dur_ok,
            "ok": is_dur_ok and info["has_audio"],
        })

    # Update manifest verification statuses if present
    manifest_path = target_dir / "prompts.json"
    if manifest_path.exists():
        manifest = load_json_safe(manifest_path)
        item_map = {it["file"]: it for it in report_items}
        for part in manifest.get("parts", []):
            tf = part.get("target_file", f"part{part['part_number']}.mp4")
            if tf in item_map:
                part["status"] = "verified" if item_map[tf].get("ok") else "generated"
        save_json(manifest_path, manifest)

    inspect_project_state(target_dir)

    if getattr(args, "json", False):
        print(json.dumps({
            "project_dir": disp_target,
            "all_passed": all_passed,
            "total_duration": round(total_duration, 2),
            "clips": report_items,
        }, indent=2, ensure_ascii=False))
        return 0

    print(f"\n🔍 [Aşama 2/3] Ham Video Parçaları Doğrulanıyor: {disp_target}")
    print(f"Bulunan dosya sayısı: {len(mp4_files)}")
    print("-" * 78)
    print(f"{'Dosya Adı':<16} | {'Süre (sn)':<10} | {'Çözünürlük':<12} | {'Ses':<8} | {'Omni 1.2 / 8-10s'}")
    print("-" * 78)
    for it in report_items:
        if it.get("error"):
            print(f"{it['file']:<16} | {'HATA':<10} | {'-':<12} | {'-':<8} | ❌ Okunamadı")
            continue
        dim = f"{it['width']}x{it['height']}"
        has_audio = "Var" if it["has_audio"] else "YOK"
        dur_status = "🟢 UYGUN" if it["is_duration_ok"] else f"⚠️ {it['duration']:.1f}s (hedef 8-10s)"
        print(f"{it['file']:<16} | {it['duration']:<10.2f} | {dim:<12} | {has_audio:<8} | {dur_status}")
    print("-" * 78)
    print(f"Toplam Süre: {total_duration:.2f} saniye (Tahmini kurgu sonrası: {total_duration * 0.95:.1f}s)")

    if (target_dir / "icon.png").exists():
        print("✅ Uygulama logosu mevcut (icon.png).")
    else:
        print("ℹ️ icon.png bulunamadı (kurgu motoru dinamik rozet veya logosuz mod kullanacak).")

    if all_passed:
        print("\n🎉 TÜM PARÇALAR OMNİ 1.2 FLASH / VEO KISITLARINI KARŞILIYOR!")
        print(f"👉 Sonraki Adım: python3 skills/video-create-orchestrator/scripts/orchestrate.py run --dir {disp_target}")
    else:
        print("\n⚠️ Bazı parçalar 8-10s sınırının dışında veya yatay formatta; kurgu motoru yine de otomatik ölçekleyip işleyebilir.")
    return 0


def parse_virality_score(stdout: str):
    """Extracts composite virality score from analyze_video.py JSON or text output."""
    if not stdout:
        return None, {}
    try:
        parsed = json.loads(stdout)
        if isinstance(parsed.get("virality_evaluation"), dict):
            val = parsed["virality_evaluation"].get("composite_virality_score")
            if isinstance(val, (int, float)):
                return float(val), parsed
        for k in ("composite_score", "virality_score", "score"):
            if isinstance(parsed.get(k), (int, float)):
                return float(parsed[k]), parsed
        if isinstance(parsed.get("summary"), dict):
            val = parsed["summary"].get("composite_score")
            if isinstance(val, (int, float)):
                return float(val), parsed
        return None, parsed
    except Exception:
        pass
    m = re.search(r"Composite Virality Score:\s*([0-9]+(?:\.[0-9]+)?)\s*/\s*100", stdout)
    if m:
        return float(m.group(1)), {"composite_score": float(m.group(1)), "raw_report": stdout}
    return None, {"raw_report": stdout}


def cmd_audit(args):
    """Runs video-virality-predictor on the raw clips or final video."""
    raw_video_arg = getattr(args, "video", None) or getattr(args, "file", None)
    if not raw_video_arg:
        print("❌ Denetlenecek video dosyasını `--video` (veya `--file`) ile belirtin.")
        return 1

    video_path = Path(raw_video_arg)
    if not video_path.is_absolute():
        video_path = WORKSPACE_ROOT / video_path

    if not video_path.exists():
        print(f"❌ Video dosyası bulunamadı: {video_path}")
        return 1

    print(f"\n📊 [Aşama 5] Viralite & Algoritma Denetimi: {video_path.name}")
    cmd = [sys.executable, str(VIRALITY_SCRIPT), str(video_path)]
    if getattr(args, "script", None):
        cmd.extend(["--script", str(Path(args.script).resolve())])
    if args.json:
        cmd.append("--json")

    code, stdout, stderr = run_cmd(cmd)
    if code != 0:
        print(f"❌ Denetim hatası: {stderr or stdout}")
        return 1

    score, parsed = parse_virality_score(stdout)
    if getattr(args, "dir", None):
        target_dir = resolve_target_dir(args.dir)
        target_dir.mkdir(parents=True, exist_ok=True)
        save_json(target_dir / "virality_report.json", {
            "audited_at": datetime.now().isoformat(timespec="seconds"),
            "video_file": rel_display(video_path),
            "composite_score": score,
            "min_virality_score": getattr(args, "min_score", 90),
            "passed": (score is not None and score >= getattr(args, "min_score", 90)),
            "details": parsed,
        })
        inspect_project_state(target_dir, min_virality_score=getattr(args, "min_score", 90))

    print(stdout)
    if score is not None and not args.json:
        min_s = getattr(args, "min_score", 90)
        if score >= min_s:
            print(f"🏆 VİRALLİK KAPISI GEÇİLDİ: {score}/100 (>= {min_s})")
        else:
            print(f"⚠️ VİRALLİK KAPISI ALTINDA: {score}/100 (Hedef: >= {min_s}) — kanca/boşluk/tempo iyileştirmesi önerilir.")
    return 0


def cmd_assemble(args):
    """Dual-engine assembly: UniversalViralEngine v6.4 (FFmpeg/Whisper/De-AI) OR HyperFrames."""
    input_video = getattr(args, "input_video", None)
    target_dir_arg = getattr(args, "dir", None)
    engine = getattr(args, "engine", "auto")

    target_dir = resolve_target_dir(target_dir_arg) if target_dir_arg else None
    manifest = load_json_safe(target_dir / "prompts.json") if target_dir else {}
    if engine == "auto":
        if target_dir and ((target_dir / "hyperframes.json").exists() or (target_dir / "index.html").exists()):
            engine = "hyperframes"
        else:
            engine = manifest.get("editing", {}).get("recommended_engine", "viral_engine")

    if engine == "hyperframes":
        if not target_dir or not target_dir.exists():
            print("❌ HyperFrames render için geçerli bir `--dir` proje klasörü gereklidir.")
            return 1
        if not ((target_dir / "index.html").exists() or (target_dir / "hyperframes.json").exists()):
            print(f"⚠️ `{rel_display(target_dir)}` içinde henüz HyperFrames kompozisyonu (`index.html`) yok. Önce `/hyperframes` skiliyle kompozisyonu derleyin.")
            return 2
        out_mp4 = Path(args.output) if getattr(args, "output", None) else (target_dir / "final_reels.mp4")
        cmd = ["npx", "hyperframes", "render", str(target_dir), "--output", str(out_mp4)]
        print(f"🎞️ [Aşama 4] HyperFrames Render Başlatılıyor: {' '.join(cmd)}")
        code, stdout, stderr = run_cmd(cmd, cwd=str(VIDEO_EDIT_DIR))
        if stdout:
            print(stdout)
        if code != 0:
            print(f"❌ HyperFrames render hatası: {stderr}")
            return 1
        inspect_project_state(target_dir)
        print(f"\n✅ HyperFrames çıktısı hazır: {rel_display(out_mp4)}")
        return 0

    python_bin = VIDEO_EDIT_DIR / ".venv/bin/python"
    if not python_bin.exists():
        python_bin = Path(sys.executable)

    is_creator_mode = (getattr(args, "mode", "brand") == "creator")
    cmd = [str(python_bin), "-m", "core.viral_engine"]

    if input_video:
        target_file = Path(input_video)
        if not target_file.is_absolute():
            for base in (Path.cwd(), WORKSPACE_ROOT, PROJECTS_DIR):
                if (base / target_file).exists():
                    target_file = (base / target_file).resolve()
                    break
            else:
                target_file = (WORKSPACE_ROOT / target_file).resolve()
        if not target_file.exists():
            print(f"❌ Video dosyası bulunamadı: {target_file}")
            return 1
        print(f"\n✂️ [Aşama 4] Tekil Video Universal Viral Engine Başlatılıyor: {target_file.name}")
        cmd.extend(["--input", str(target_file.resolve())])
    elif target_dir:
        if not target_dir.exists():
            print(f"❌ Klasör bulunamadı: {target_dir}")
            return 1
        print(f"\n✂️ [Aşama 4] Çok Parçalı Universal Viral Engine Başlatılıyor: {rel_display(target_dir)}")
        cmd.extend(["--folder", str(target_dir.resolve())])
    else:
        print("❌ Lütfen kurgulanacak klasörü (--dir) veya tekil video dosyasını (--input / --video) belirtin.")
        return 1

    # Auto-attach video_config.json if present in project directory
    cfg_arg = getattr(args, "config", None)
    if cfg_arg:
        cmd.extend(["--config", str(Path(cfg_arg).resolve())])
    elif target_dir and (target_dir / "video_config.json").exists():
        cmd.extend(["--config", str((target_dir / "video_config.json").resolve())])

    if is_creator_mode:
        print("👤 Kurgu Modu: CREATOR (Temiz İçerik Üreticisi Reels)")

    if getattr(args, "brand", None):
        cmd.extend(["--brand", args.brand])
    if getattr(args, "color", None):
        cmd.extend(["--color", args.color])
    if getattr(args, "title", None):
        cmd.extend(["--title", args.title])
    if getattr(args, "badge", None):
        cmd.extend(["--badge", args.badge])
    if getattr(args, "cta_title", None):
        cmd.extend(["--cta-title", args.cta_title])
    if getattr(args, "output", None):
        cmd.extend(["--output", args.output])
    if getattr(args, "grade", None):
        cmd.extend(["--grade", args.grade])
    if getattr(args, "no_de_ai", False):
        cmd.append("--no-de-ai")
    if is_creator_mode:
        cmd.append("--creator")
    else:
        if getattr(args, "no_cta", False):
            cmd.append("--no-cta")
        if getattr(args, "no_badges", False):
            cmd.append("--no-badges")
    if getattr(args, "tighten_gaps", False):
        cmd.append("--tighten-gaps")
    if getattr(args, "sfx_volume", None) is not None:
        cmd.extend(["--sfx-volume", str(args.sfx_volume)])

    print(f"Komut çalıştırılıyor: {' '.join(cmd)} (Dizin: {VIDEO_EDIT_DIR})")
    code, stdout, stderr = run_cmd(cmd, cwd=str(VIDEO_EDIT_DIR))
    if stdout:
        print(stdout)

    if code != 0:
        print(f"❌ Kurgu işlemi başarısız oldu: {stderr}")
        return 1

    if target_dir:
        inspect_project_state(target_dir)
    print("\n✅ Universal Viral Kurgu başarıyla tamamlandı!")
    return 0


def cmd_run(args):
    """One-command autonomous post-clip lifecycle: optional ingest -> check-raw -> assemble -> audit."""
    target_dir = resolve_target_dir(args.dir)
    if not target_dir.exists():
        print(f"❌ Proje klasörü bulunamadı: {target_dir}")
        return 1

    if args.from_paths:
        ingest_ns = argparse.Namespace(
            dir=str(target_dir),
            from_paths=args.from_paths,
            since_minutes=args.since_minutes,
            move=args.move,
            overwrite=args.overwrite,
            skip_check=True,
        )
        rc = cmd_ingest(ingest_ns)
        if rc != 0:
            return rc

    state = inspect_project_state(target_dir, min_virality_score=args.min_score)
    if state["missing_user_inputs"]:
        print("⚠️ Otonom koşu durduruldu — kullanıcıdan beklenen eksik girdiler var:")
        for item in state["missing_user_inputs"]:
            print(f"   - [{item['key']}] {item['ask_user']}")
        return 2

    if state["missing_parts"] or not state["present_parts"]:
        print(f"⚠️ Eksik ham video parçaları var: {state['missing_parts'] or 'hiç klip yok'}")
        print(f"👉 Önce Aşama 2 üretimini çalıştırın:\n   {state['next_command']}")
        return 2

    # 1. check-raw
    rc = cmd_check_raw(argparse.Namespace(dir=str(target_dir), json=False))
    if rc != 0:
        return rc

    # 2. assemble
    assemble_ns = argparse.Namespace(
        dir=str(target_dir),
        input_video=None,
        config=None,
        engine=args.engine,
        mode=args.mode,
        brand=args.brand,
        color=args.color,
        title="",
        badge="",
        cta_title="",
        output=args.output,
        grade=None,
        no_cta=False,
        no_badges=False,
        no_de_ai=False,
        sfx_volume=None,
        tighten_gaps=args.tighten_gaps,
    )
    rc = cmd_assemble(assemble_ns)
    if rc != 0:
        return rc

    # 3. audit rendered master
    rendered = find_rendered_output(target_dir)
    if not rendered:
        print("⚠️ Kurgu tamamlandı ancak çıktı dosyası otomatik tespit edilemedi; `--output` yolunu kontrol edin.")
        return 0

    audit_ns = argparse.Namespace(
        video=str(rendered),
        file=None,
        dir=str(target_dir),
        script=None,
        min_score=args.min_score,
        json=False,
    )
    return cmd_audit(audit_ns)


def cmd_analyze(args):
    """Reverse engineering & video DNA extraction (local file, batch folder, or URL via yt-dlp)."""
    script = SKILLS_ROOT / "video-analyze" / "scripts" / "deconstruct_video.py"
    if not script.exists():
        script = WORKSPACE_ROOT / "ai-video-create-skills" / "video-analyze" / "scripts" / "deconstruct_video.py"

    if not script.exists():
        print(f"❌ deconstruct_video.py bulunamadı: {script}")
        return 1

    input_path = getattr(args, "input", None)
    url = getattr(args, "url", None)

    if url and not input_path:
        ytdlp = shutil.which("yt-dlp")
        if not ytdlp:
            print("⚠️ URL'den video indirmek için `yt-dlp` gerekli ancak sistemde kurulu değil.")
            print("💡 Çözüm 1 (önerilen): `brew install yt-dlp` çalıştırın ve komutu tekrarlayın.")
            print("💡 Çözüm 2: Referans `.mp4` dosyasını `reference-videos/` klasörüne bırakıp `--input` ile verin.")
            return 2
        REFERENCE_VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
        out_tmpl = str(REFERENCE_VIDEOS_DIR / "%(id)s.%(ext)s")
        print(f"⬇️ Referans video indiriliyor (`yt-dlp`): {url}")
        dl_cmd = [ytdlp, "-f", "mp4/best", "--merge-output-format", "mp4", "--print", "after_move:filepath", "-o", out_tmpl, url]
        code, stdout, stderr = run_cmd(dl_cmd)
        if code != 0 or not stdout.strip():
            print(f"❌ Video indirme başarısız: {stderr or stdout}")
            return 1
        input_path = stdout.strip().splitlines()[-1].strip()
        print(f"✅ İndirildi: {input_path}")

    cmd = [sys.executable, str(script)]
    if input_path:
        cmd.extend(["--input", input_path])
    if getattr(args, "batch", None):
        cmd.extend(["--batch", args.batch])
    if getattr(args, "output", None):
        cmd.extend(["--output", args.output])
    if getattr(args, "model", None):
        cmd.extend(["--model", args.model])

    code, stdout, stderr = run_cmd(cmd)
    if stdout:
        print(stdout)
    if stderr:
        print(stderr, file=sys.stderr)
    return code


def main():
    parser = argparse.ArgumentParser(
        description="Video Create Master Orchestrator v4.0 (Autonomous Multi-Part AI Video Pipeline)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="subcommand", help="Orkestratör Komutları")

    # 0. analyze
    p_analyze = subparsers.add_parser("analyze", help="Referans videoyu (dosya, klasör veya URL) tersine mühendislikle deşip blueprint.json çıkar")
    p_analyze.add_argument("--input", "-i", help="Analiz edilecek tekil video dosyası")
    p_analyze.add_argument("--url", "-u", help="İndirilip analiz edilecek video bağlantısı (yt-dlp gerektirir)")
    p_analyze.add_argument("--batch", "-b", help="Toplu analiz edilecek video klasörü (varsayılan: reference-videos/)")
    p_analyze.add_argument("--output", "-o", default="blueprints", help="Blueprint çıktı klasörü")
    p_analyze.add_argument("--model", "-m", default="base", help="Whisper model boyutu")
    p_analyze.set_defaults(func=cmd_analyze)

    # 1. status
    p_status = subparsers.add_parser("status", help="Tüm video projelerinin ve kurgu durumunun özet raporu")
    p_status.set_defaults(func=cmd_status)

    # 1b. next / preflight
    p_next = subparsers.add_parser("next", aliases=["preflight"], help="Projenin mevcut aşamasını, eksik kullanıcı girdilerini ve sıradaki otonom adımı raporla")
    p_next.add_argument("--dir", required=True, help="Proje klasörü")
    p_next.add_argument("--min-score", type=int, default=90, help="Minimum virallik geçme puanı (varsayılan: 90)")
    p_next.add_argument("--json", action="store_true", help="Makine-okunabilir JSON çıktısı")
    p_next.set_defaults(func=cmd_next)

    # 2. plan
    p_plan = subparsers.add_parser("plan", help="Çok parçalı (8-10s) prompts.md + prompts.json + video_config.json üret")
    p_plan.add_argument("--product-name", required=True, help="Ürün veya uygulama adı")
    p_plan.add_argument("--product-type", default="mobile_app", help="Ürün kategorisi (mobile_app, saas_web, automotive, ecommerce_physical, influencer_creator, education_course vb.)")
    p_plan.add_argument("--value-prop", required=True, help="Temel değer önerisi")
    p_plan.add_argument("--parts", type=int, choices=[1, 2, 3, 4], default=None, help="Parça sayısı (blueprint'ten otomatik hesaplanır veya varsayılan 2)")
    p_plan.add_argument("--format", default="ugc_confession", help="Video formatı (auto, ugc_confession, fake_podcast, street_interview, green_screen vb.)")
    p_plan.add_argument("--hook-type", default="contrarian", help="Kanca tipi (contrarian, numerical_outcome, curiosity_gap, pov_realism)")
    p_plan.add_argument("--aspect-ratio", default="9:16", help="En-boy oranı (varsayılan: 9:16)")
    p_plan.add_argument("--character-profile", default="", help="Karakter / Influencer sabit tanımı")
    p_plan.add_argument("--scene-desc", default="", help="Mekan / dekorasyon sabit tanımı")
    p_plan.add_argument("--voice-desc", default="", help="Ses tınısı ve diksiyon tanımı")
    p_plan.add_argument("--voice-clone", default="", help="Klon ses etiketi (örn: @Me)")
    p_plan.add_argument("--hook-text", default="", help="Özel Part 1 kanca cümlesi")
    p_plan.add_argument("--custom-p1", default="", help="Özel Part 1 metni")
    p_plan.add_argument("--custom-p2", default="", help="Özel Part 2 metni")
    p_plan.add_argument("--custom-p3", default="", help="Özel Part 3 metni")
    p_plan.add_argument("--custom-p4", default="", help="Özel Part 4 metni")
    p_plan.add_argument("--motion-track", dest="motion_track", action="store_true", default=True, help="Dinamik gimbal kamera hareket takibi (varsayılan: True)")
    p_plan.add_argument("--no-motion-track", dest="motion_track", action="store_false", help="Kamera takibini devre dışı bırak")
    p_plan.add_argument("--loop-archetype", default="syntactic_question", choices=["syntactic_question", "dilemma_choice", "conjunction_bridge"], help="Sonsuz döngü köprü tipi")
    p_plan.add_argument("--blueprint", default="", help="video-analyze çıktısı blueprint.json yolu")
    p_plan.add_argument("--provider", choices=["google_flow_browser", "higgsfield_cli"], default="google_flow_browser", help="Aşama 2 üretim sağlayıcısı")
    p_plan.add_argument("--flow-model", default=DEFAULT_FLOW_MODEL, help=f"Google Flow modeli (varsayılan: {DEFAULT_FLOW_MODEL})")
    p_plan.add_argument("--higgsfield-model", default="seedance_2_0", help="Higgsfield CLI modeli")
    p_plan.add_argument("--flow-ingredient", default="", help="Kayıtlı Google Flow ses/avatar adı (örn: Me / MeAvatar)")
    p_plan.add_argument("--scene-ref", default="", help="Kayıtlı Google Flow sahne+karakter görseli etiketi (örn: @KARAKTER_VE_ODA_REFERANSI.png) — sıfır tekrar & halüsinasyon önleyici mod")
    p_plan.add_argument("--reference-image", action="append", default=[], help="Referans görsel yolu (birden fazla verilebilir)")
    p_plan.add_argument("--brand-color", default="#10B981", help="Marka vurgu rengi (hex)")
    p_plan.add_argument("--framing", choices=["standard", "pip_facecam", "split_vertical"], default="standard", help="Kurgu çerçeveleme modu")
    p_plan.add_argument("--pip-source", default="", help="PIP veya split-screen için ekran kaydı dosya adı")
    p_plan.add_argument("--mode", choices=["brand", "creator"], default="brand", help="Kurgu modu: brand veya creator")
    p_plan.add_argument("--editing-engine", choices=["auto", "viral_engine", "hyperframes", "remotion"], default="auto", help="Tercih edilen kurgu motoru")
    p_plan.add_argument("--dir", default=None, help="Özel proje klasörü yolu")
    p_plan.add_argument("--output", help="Özel prompt çıktı dosyası yolu")
    p_plan.set_defaults(func=cmd_plan)

    # 2b. generate
    p_gen = subparsers.add_parser("generate", help="Aşama 2: Google Flow Browser iş paketi hazırla veya Higgsfield CLI ile klipleri üret")
    p_gen.add_argument("--dir", required=True, help="prompts.json içeren proje klasörü")
    p_gen.add_argument("--provider", choices=["auto", "google_flow_browser", "higgsfield_cli"], default="auto", help="Üretim motoru")
    p_gen.add_argument("--model", default=None, help="Model override (örn: 'Omni 1.2 Flash', 'Veo 3.1 - Lite', 'seedance_2_0')")
    p_gen.add_argument("--parts", default=None, help="Yalnızca belirli parçaları üret/yenile (örn: 1,2)")
    p_gen.add_argument("--dry-run", action="store_true", default=True, help="Varsayılan güvenli mod (maliyet tahmini / iş paketi)")
    p_gen.add_argument("--execute", action="store_true", default=False, help="Onaylı üretim icrası (kredi harcar)")
    p_gen.add_argument("--force", action="store_true", default=False, help="Mevcut part*.mp4 dosyalarının üzerine yeniden üret")
    p_gen.add_argument("--json", action="store_true", help="JSON çıktısı")
    p_gen.set_defaults(func=cmd_generate)

    # 2c. ingest
    p_ingest = subparsers.add_parser("ingest", help="İndirilen ham video dosyalarını otomatik part1.mp4, part2.mp4 olarak proje klasörüne al")
    p_ingest.add_argument("--dir", required=True, help="Hedef proje klasörü")
    p_ingest.add_argument("--from", dest="from_paths", nargs="+", default=None, help="Kaynak klasör(ler) veya video dosya(lar)ı (varsayılan: ~/Downloads)")
    p_ingest.add_argument("--since-minutes", type=int, default=60, help="Klasör taramasında son N dakikadaki dosyaları al (0 = tümü)")
    p_ingest.add_argument("--move", action="store_true", help="Kopyalamak yerine taşı")
    p_ingest.add_argument("--overwrite", action="store_true", help="Mevcut part*.mp4 dosyalarının üzerine yaz")
    p_ingest.add_argument("--skip-check", action="store_true", help="İçe aktarma sonrası otomatik check-raw çalıştırma")
    p_ingest.set_defaults(func=cmd_ingest)

    # 2d. verify-part (Hard Room/Item/Character Continuity Gate with Camera-Angle Exception)
    p_vpart = subparsers.add_parser("verify-part", help="Üretilen tek bir partN.mp4 klibini referans fotoğrafa karşı arka plan oda/eşya/karakter tutarlılığı yönünden doğrula (geçmeden sonraki part'a geçilmez)")
    p_vpart.add_argument("--clip", required=True, help="Üretilen partN.mp4 yolu")
    p_vpart.add_argument("--ref", required=True, help="Referans oda+karakter fotoğrafı yolu")
    p_vpart.add_argument("--camera-lock", choices=["flexible", "strict"], default="flexible", help="flexible (varsayılan): kamera açısı değişebilir ama oda/eşya/karakter aynı kalmalı; strict: piksel hizalı sabit kamera açısı zorunlu")
    p_vpart.add_argument("--min-fidelity", type=float, default=None, help="Minimum oda/eşya tutarlılık skoru (varsayılan: flexible=72.0, strict=55.0)")
    p_vpart.add_argument("--min-lr-lab", type=float, default=0.72, help="Flexible modda minimum sol/sağ oda LAB korelasyonu (varsayılan: 0.72)")
    p_vpart.add_argument("--min-bg-ssim", type=float, default=0.42, help="Strict modda minimum arka plan SSIM eşiği")
    p_vpart.add_argument("--min-bottom-ssim", type=float, default=0.38, help="Strict modda minimum alt-%30 masa SSIM eşiği")
    p_vpart.add_argument("--min-hsv-corr", type=float, default=0.50, help="Her iki modda zorunlu minimum arka plan HSV renk/yüzey korelasyonu (varsayılan: 0.50)")
    p_vpart.add_argument("--json", action="store_true", help="JSON çıktısı")
    p_vpart.set_defaults(func=cmd_verify_part)

    # 3. check-raw
    p_check = subparsers.add_parser("check-raw", help="Ham video parçalarının 8-10s sınırını ve ses kanallarını denetle")
    p_check.add_argument("--dir", required=True, help="Ham parçaların bulunduğu klasör")
    p_check.add_argument("--json", action="store_true", help="JSON çıktısı")
    p_check.set_defaults(func=cmd_check_raw)

    # 4. audit
    p_audit = subparsers.add_parser("audit", help="Viralite, ses (LUFS) ve optik akış denetimi yap")
    p_audit.add_argument("--video", default=None, help="Denetlenecek video dosyası")
    p_audit.add_argument("--file", default=None, help="--video için takma ad (README uyumlu)")
    p_audit.add_argument("--dir", default=None, help="Raporun kaydedileceği proje klasörü (virality_report.json)")
    p_audit.add_argument("--script", default=None, help="Opsiyonel senaryo metin dosyası")
    p_audit.add_argument("--min-score", type=int, default=90, help="Virallik geçme eşiği (varsayılan: 90)")
    p_audit.add_argument("--json", action="store_true", help="JSON formatında çıktı")
    p_audit.set_defaults(func=cmd_audit)

    # 5. assemble
    p_assemble = subparsers.add_parser("assemble", help="Universal Viral Engine veya HyperFrames ile otomatik kurgula")
    p_assemble.add_argument("--dir", default=None, help="Ham kliplerin bulunduğu klasör")
    p_assemble.add_argument("--input", "--video", dest="input_video", default=None, help="Tekil video dosyası")
    p_assemble.add_argument("--config", default=None, help="Özel video_config.json yolu")
    p_assemble.add_argument("--engine", choices=["auto", "viral_engine", "hyperframes"], default="auto", help="Kurgu motoru seçimi")
    p_assemble.add_argument("--mode", choices=["brand", "creator"], default="brand", help="Kurgu modu: brand veya creator")
    p_assemble.add_argument("--brand", default="", help="Marka veya ürün adı")
    p_assemble.add_argument("--color", default="", help="Marka ana vurgu rengi (hex)")
    p_assemble.add_argument("--title", default="", help="Üst kanca başlığı")
    p_assemble.add_argument("--badge", default="", help="Üst kanca rozet metni")
    p_assemble.add_argument("--cta-title", default="", help="Alt CTA kartı başlığı")
    p_assemble.add_argument("--output", "-o", default=None, help="Özel çıktı dosya adı")
    p_assemble.add_argument("--grade", default=None, choices=["warm_cinematic", "neutral_punch", "subtle", "none"], help="Renk derecelendirme")
    p_assemble.add_argument("--no-cta", action="store_true", help="CTA kartını devre dışı bırak")
    p_assemble.add_argument("--no-badges", action="store_true", help="Üst rozetleri devre dışı bırak")
    p_assemble.add_argument("--no-de-ai", action="store_true", help="De-AI filtresini devre dışı bırak")
    p_assemble.add_argument("--sfx-volume", type=float, default=None, help="Geçiş ses efektleri ses katsayısı")
    p_assemble.add_argument("--tighten-gaps", action="store_true", help="Cümle içi 400ms üzeri ölü sessizlikleri sıkıştır")
    p_assemble.set_defaults(func=cmd_assemble)

    # 6. run (autonomous end-to-end post-clip pipeline)
    p_run = subparsers.add_parser("run", help="Tek komutla otonom akış: [ingest] -> check-raw -> assemble -> audit")
    p_run.add_argument("--dir", required=True, help="Proje klasörü")
    p_run.add_argument("--from", dest="from_paths", nargs="+", default=None, help="Önce bu kaynak(lar)dan klipleri içe aktar")
    p_run.add_argument("--since-minutes", type=int, default=60, help="İçe aktarmada son N dakika filtresi")
    p_run.add_argument("--move", action="store_true", help="İçe aktarmada taşı")
    p_run.add_argument("--overwrite", action="store_true", help="Mevcut kliplerin üzerine yaz")
    p_run.add_argument("--engine", choices=["auto", "viral_engine", "hyperframes"], default="auto", help="Kurgu motoru")
    p_run.add_argument("--mode", choices=["brand", "creator"], default="brand", help="Kurgu modu")
    p_run.add_argument("--brand", default="", help="Marka adı")
    p_run.add_argument("--color", default="", help="Marka rengi")
    p_run.add_argument("--output", "-o", default=None, help="Özel nihai çıktı yolu")
    p_run.add_argument("--tighten-gaps", action="store_true", default=True, help="Ölü boşlukları otomatik sıkıştır")
    p_run.add_argument("--min-score", type=int, default=90, help="Virallik geçme eşiği (varsayılan: 90)")
    p_run.set_defaults(func=cmd_run)

    args = parser.parse_args()
    if not args.subcommand:
        cmd_status(args)
    else:
        sys.exit(args.func(args) or 0)


if __name__ == "__main__":
    main()
