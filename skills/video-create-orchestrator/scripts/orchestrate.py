#!/usr/bin/env python3
"""
video-create-orchestrator: Autonomous Smart & Self-Learning Pipeline Orchestrator for AI Marketing Video Production.

Lifecycle:
0. analyze   (/video-analyze)               -> Local video, batch folder, or URL (--url via yt-dlp) -> blueprint.json
1. plan      (/ai-video-prompt-generator)   -> prompts.md + structured prompts.json + starter video_config.json + pipeline_state.json
2. generate  (Google Flow Browser / Higgs)  -> flow_browser_job.json (Omni 1.2 Flash) OR Higgsfield CLI (cost check + create/wait)
3. ingest    (Auto Clip Intake)             -> Maps new downloads to the next empty part slots (ingest_log.json) + check-raw
4. check-raw (FFprobe Verification)         -> Blocks planned parts that are non-9:16 (display rotation aware), silent or missing (exit 2)
5. assemble  (/video-edit or /hyperframes)  -> Multi-engine post-production (UniversalViralEngine v6.5 / HyperFrames / Hybrid / 3D Diorama)
6. audit     (/video-virality-predictor)    -> Composite virality gate (>= 90/100) + 40-point script auto-audit + report persistence
7. next/run  (Autonomous State Controller)  -> Detects exact next step, runs closed-loop auto-refine, & asks user ONLY for missing inputs
"""

import os
import re
import sys
import json
import time
import base64
import hashlib
import shutil
import argparse
import subprocess
import urllib.request
import urllib.error
from pathlib import Path
from datetime import datetime
from typing import Optional

# Path references
SCRIPT_DIR = Path(__file__).parent.resolve()
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from edit_style_registry import (
    find_hyperframes_comp_dir,
    get_edit_style_profile,
    infer_project_edit_style,
    normalize_edit_style,
    parse_edit_style_arg,
)
from self_learning import (
    compute_channel_calibration,
    extract_audit_diagnostic_codes,
    import_performance_csv,
    lint_and_sanitize_flow_dialogue,
    lint_flow_prompt,
    load_guardrails,
    record_performance_metrics,
    record_run_event,
    register_learning_rule,
    rewrite_prompt_for_retry,
    summarize_telemetry,
    trim_leading_dead_air,
    trim_leading_dead_air_audio,
)
import likeness_consent

ORCHESTRATOR_ROOT = SCRIPT_DIR.parent
SKILLS_ROOT = ORCHESTRATOR_ROOT.parent
WORKSPACE_ROOT = SKILLS_ROOT.parent

DECIDE_STYLE_SCRIPT = SKILLS_ROOT / "video-edit-type-decide" / "scripts" / "decide_edit_style.py"
PROMPT_GEN_SCRIPT = SKILLS_ROOT / "ai-video-prompt-generator" / "scripts" / "generate_prompt.py"
VIRALITY_SCRIPT = SKILLS_ROOT / "video-virality-predictor" / "scripts" / "analyze_video.py"
VIDEO_EDIT_DIR = WORKSPACE_ROOT / "video-edit"
PROJECTS_DIR = WORKSPACE_ROOT / "projects" if (WORKSPACE_ROOT / "projects").exists() else (VIDEO_EDIT_DIR / "videos-to-be-edited")
VIDEOS_TO_EDIT_DIR = PROJECTS_DIR  # Backward-compatible alias
OUTPUTS_DIR = VIDEO_EDIT_DIR / "outputs"
REFERENCE_VIDEOS_DIR = WORKSPACE_ROOT / "reference-videos"
# Y12: the raw SFX and music files are not in git; assets/audio/audio_assets.lock.json pins them by SHA-256.
AUDIO_LIBRARY_ROOT = WORKSPACE_ROOT / "assets" / "audio"
AUDIO_FETCH_COMMAND = "python3 scripts/fetch_audio_assets.py fetch"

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

# Single source for the orchestrator version; must match `version:` in ../SKILL.md (checked by
# scripts/check_docs_cli_sync.py).
ORCHESTRATOR_VERSION = "4.4.0"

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
    workspace_path = (WORKSPACE_ROOT / p).resolve()
    if workspace_path.parent.exists():
        return workspace_path
    # A new `projects/<brand>/<video>` path (the documented form) is already workspace-relative:
    # do not nest it again as projects/projects/<brand>/<video>.
    try:
        workspace_path.relative_to(PROJECTS_DIR.resolve())
        return workspace_path
    except ValueError:
        pass
    return (PROJECTS_DIR / p).resolve()


def resolve_input_file(path_arg) -> Path:
    """Resolves a file argument (e.g. verify-part --clip/--ref): absolute, cwd-relative, then workspace-relative."""
    p = Path(path_arg).expanduser()
    if p.is_absolute():
        return p.resolve()
    if (Path.cwd() / p).exists():
        return (Path.cwd() / p).resolve()
    if (WORKSPACE_ROOT / p).exists():
        return (WORKSPACE_ROOT / p).resolve()
    return (Path.cwd() / p).resolve()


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


def _stream_rotation(stream: dict) -> int:
    """Display rotation of a video stream in degrees (0/90/180/270): the "Display Matrix" side data
    (`rotation`), else the legacy `rotate` tag."""
    if not stream:
        return 0
    for side_data in stream.get("side_data_list") or []:
        if isinstance(side_data, dict) and side_data.get("rotation") not in (None, ""):
            try:
                return int(round(float(side_data["rotation"]))) % 360
            except (TypeError, ValueError):
                pass
    try:
        return int(round(float((stream.get("tags") or {}).get("rotate") or 0))) % 360
    except (TypeError, ValueError):
        return 0


def probe_file(file_path: Path):
    """Uses ffprobe to inspect video duration, resolution and streams."""
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries",
        "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate"
        ":stream_tags=rotate:stream_side_data=rotation",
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
        width = int(v_stream.get("width", 0)) if v_stream else 0
        height = int(v_stream.get("height", 0)) if v_stream else 0
        rotation = _stream_rotation(v_stream)
        # Phones store portrait video as landscape-coded frames plus a 90/270 degree display rotation.
        turned = rotation % 180 == 90
        return {
            "duration": dur,
            "size_bytes": size,
            "width": width,
            "height": height,
            "rotation": rotation,
            "display_width": height if turned else width,
            "display_height": width if turned else height,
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


def screen_source_name(cfg: dict) -> str:
    """File name of the pip_facecam / split_vertical screen recording kept in the project folder ("" if none)."""
    framing = cfg.get("framing") if isinstance(cfg.get("framing"), dict) else {}
    src = framing.get("screen_source")
    if not src or not isinstance(src, str) or Path(src).is_absolute():
        return ""
    return Path(src).name


def list_raw_clips(project_dir: Path):
    if not project_dir.exists():
        return []
    cfg = load_json_safe(project_dir / "video_config.json")
    man = load_json_safe(project_dir / "prompts.json")
    state = load_json_safe(project_dir / "pipeline_state.json")
    excluded_names = {
        "screen_record.mp4",
        default_output_filename(project_dir, cfg, man),
    }
    rec = state.get("rendered_output")
    if rec:
        excluded_names.add(Path(rec).name)
    screen_source = screen_source_name(cfg)
    if screen_source:
        excluded_names.add(screen_source)
    clips = [
        f for f in project_dir.iterdir()
        if f.is_file()
        and f.suffix.lower() in (".mp4", ".mov", ".webm")
        and not f.name.startswith(("final_", "output_", "rendered_", "temp_", "_temp_", "stitched_"))
        and not f.stem.lower().endswith(("_master", "-master", "_with_music", "_final", "-final", "_raw", "-raw", "_clean_temp"))
        and f.name not in excluded_names
    ]
    # Prefer part1.mp4, part2.mp4 ordering first
    def sort_key(f: Path):
        m = re.match(r"part(\d+)\.", f.name.lower())
        if m:
            return (0, int(m.group(1)), f.name)
        return (1, 0, f.name)
    return sorted(clips, key=sort_key)


_TR_SLUG_TABLE = str.maketrans({
    "ç": "c", "Ç": "c", "ğ": "g", "Ğ": "g", "ı": "i", "İ": "i",
    "ö": "o", "Ö": "o", "ş": "s", "Ş": "s", "ü": "u", "Ü": "u",
})
_RAW_OR_TEMP_MP4_RE = re.compile(
    r"^(?:part\d+|raw|temp|stitched|screen_record|evidence|base_concat|clip\d+)|(?:_raw|_clean_temp|_temp|_preview)$",
    re.IGNORECASE,
)


def _slugify_output_stem(raw: str) -> str:
    txt = (raw or "").strip().translate(_TR_SLUG_TABLE).lower()
    txt = re.sub(r"\.mp4$", "", txt)
    txt = re.sub(r"[^a-z0-9]+", "-", txt).strip("-")
    return txt[:80].strip("-")


def default_output_filename(
    project_dir: Path,
    config: dict = None,
    manifest: dict = None,
) -> str:
    """Derives a clean content-title MP4 filename (Option A, e.g. `reels-klonla-3d-diorama.mp4`)."""
    cfg = config or {}
    man = manifest or {}

    explicit = cfg.get("output_filename") or cfg.get("output_name")
    if explicit:
        stem = _slugify_output_stem(str(explicit))
        if stem:
            return f"{stem}.mp4"

    # Strip leading episode/sequence prefixes (e.g. `video-34-reels-klonla-3d-diorama` -> `reels-klonla-3d-diorama`)
    dir_name = project_dir.name if project_dir else ""
    stripped = re.sub(r"^(?:video|bolum|episode|ep|reel)[-_]?\d+[-_]*", "", dir_name, flags=re.IGNORECASE)
    stem = _slugify_output_stem(stripped)

    if not stem or stem.isdigit() or len(stem) < 3:
        fallback_title = (
            cfg.get("title")
            or (cfg.get("header") or {}).get("title")
            or man.get("product_name")
            or dir_name
        )
        stem = _slugify_output_stem(str(fallback_title or "")) or "master-reel"

    return f"{stem}.mp4"


def find_rendered_output(project_dir: Path):
    cfg = load_json_safe(project_dir / "video_config.json") if project_dir.exists() else {}
    man = load_json_safe(project_dir / "prompts.json") if project_dir.exists() else {}
    state = load_json_safe(project_dir / "pipeline_state.json") if project_dir.exists() else {}

    # 1. Recorded rendered_output in pipeline_state.json (if still present)
    recorded = state.get("rendered_output")
    if recorded:
        rec_path = Path(recorded)
        if not rec_path.is_absolute():
            rec_path = (WORKSPACE_ROOT / rec_path).resolve()
        if rec_path.exists() and rec_path.is_file() and rec_path.parent == project_dir.resolve():
            return rec_path

    # 2. Content-title default filename + explicit output_filename + legacy final_reels.mp4
    content_default = project_dir / default_output_filename(project_dir, cfg, man)
    local_candidates = [
        content_default,
        project_dir / "final_reels.mp4",
        *sorted(project_dir.glob("final_*.mp4")),
        *sorted(project_dir.glob("output_*.mp4")),
    ]
    for c in local_candidates:
        if c.exists() and c.is_file():
            return c

    # 3. Any clean custom-named master MP4 in project root (e.g. `13-claude-skills.mp4`) excluding raw/temp clips
    custom_masters = [
        p for p in sorted(project_dir.glob("*.mp4"), key=lambda x: x.stat().st_mtime, reverse=True)
        if p.is_file() and not _RAW_OR_TEMP_MP4_RE.search(p.stem)
    ]
    if custom_masters:
        return custom_masters[0]

    if OUTPUTS_DIR.exists():
        matches = sorted(OUTPUTS_DIR.glob(f"*{project_dir.name}*.mp4"), key=lambda p: p.stat().st_mtime, reverse=True)
        if matches:
            return matches[0]
    return None


def _parse_parts_arg(raw_parts: str) -> int:
    """Validates --parts in [1..12] range for short and long Story Arc reels."""
    try:
        val = int(raw_parts)
    except (TypeError, ValueError):
        raise argparse.ArgumentTypeError(f"Geçersiz parça sayısı: '{raw_parts}' (1-12 tam sayı olmalı).")
    if not (1 <= val <= 12):
        raise argparse.ArgumentTypeError(f"Parça sayısı 1 ile 12 arasında olmalı (verilen: {val}).")
    return val


def _is_real_camera_mode(manifest: dict = None, config: dict = None) -> bool:
    man = manifest or {}
    cfg = config or {}
    proj = man.get("project") if isinstance(man.get("project"), dict) else {}
    gen = man.get("generation") if isinstance(man.get("generation"), dict) else {}
    ed = man.get("editing") if isinstance(man.get("editing"), dict) else {}
    src = (
        cfg.get("source_mode")
        or proj.get("source_mode")
        or gen.get("source_mode")
        or ""
    ).strip().lower()
    return src == "real_camera" or ed.get("voice_source") == "real_camera_single_take"


def _project_visual_preset(manifest: dict = None, config: dict = None) -> str:
    man = manifest or {}
    cfg = config or {}
    proj = man.get("project") if isinstance(man.get("project"), dict) else {}
    ed = man.get("editing") if isinstance(man.get("editing"), dict) else {}
    return str(
        cfg.get("visual_preset")
        or proj.get("visual_preset")
        or ed.get("visual_preset")
        or ""
    ).strip()


def _brand_accusative(name: str) -> str:
    """'Rafta' -> "Rafta'yı" via the prompt generator's Turkish suffix helper (fallback: plain name)."""
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("_prompt_gen_suffix_mod", str(PROMPT_GEN_SCRIPT))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.tr_accusative(name)
    except Exception:
        return str(name or "")


def _truncate_words(text: str, limit: int) -> str:
    """Shortens on-screen copy at a word boundary (never mid-word) and marks the cut with an ellipsis."""
    txt = " ".join(str(text or "").split())
    if len(txt) <= limit:
        return txt
    head = txt[: max(1, limit - 1)]
    if " " in head:
        head = head.rsplit(" ", 1)[0]
    return head.rstrip(" ,;:-") + "…"


def create_starter_video_config(
    target_dir: Path,
    brand_name: str,
    product_type: str,
    value_prop: str,
    brand_color: str = "#10B981",
    framing_mode: str = "standard",
    pip_source: str = "",
    creator_mode: bool = False,
    edit_style: str = "auto",
    visual_preset: str = "",
    source_mode: str = "auto",
) -> Path:
    """Writes a zero-hardcoded-timestamp starter video_config.json if none exists."""
    cfg_path = target_dir / "video_config.json"
    if cfg_path.exists():
        return cfg_path

    resolved_style = normalize_edit_style(edit_style, framing=framing_mode)
    style_profile = get_edit_style_profile(resolved_style)
    effective_framing = framing_mode
    if visual_preset == "split_graphic_talking_head" and effective_framing == "standard":
        effective_framing = "split_graphic_bottom"

    cfg = {
        "language": "tr",
        "edit_style": resolved_style,
        "edit_style_profile": {
            "route_label": style_profile.get("route_label", resolved_style),
            "engine": style_profile.get("engine", "viral_engine"),
            "voice_source": "real_camera_single_take" if source_mode == "real_camera" else style_profile.get("voice_source", "aroll_lip_sync"),
            "default_crf": int(style_profile.get("default_crf", 14)),
        },
        "brand": {
            "name": brand_name,
            "color": brand_color,
            "tagline": _truncate_words(value_prop, 64),
            "pill": "AKTİF",
        },
        "creator_mode": bool(creator_mode),
        "tighten_gaps": True,
        "badges": {"enabled": not creator_mode},
        "cta": {
            "enabled": not creator_mode,
            "title": f"{_brand_accusative(brand_name)} Hemen Dene",
            "subtitle": _truncate_words(value_prop, 60),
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
            "max_zooms_per_30s": 3,
        },
        "audio": {
            "sfx_volume": 0.16,
            "target_lufs": -14.0,
            "true_peak": -1.5,
        },
        "framing": {
            "mode": effective_framing,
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
    if visual_preset:
        cfg["visual_preset"] = visual_preset
    if source_mode and source_mode != "auto":
        cfg["source_mode"] = source_mode
    if effective_framing in ("pip_facecam", "split_vertical"):
        cfg["framing"]["screen_source"] = pip_source or "screen_record.mp4"
        if effective_framing == "pip_facecam":
            cfg["framing"]["pip"] = {"position": "top_right", "diameter": 320}
    elif effective_framing == "split_graphic_bottom":
        cfg["framing"]["box"] = {"x": 64, "y": 1320, "width": 952, "height": 520, "radius": 28}
        cfg["subtitles"]["y_center"] = 1230

    save_json(cfg_path, cfg)
    return cfg_path


def _consent_command(project_dir: Path) -> str:
    return likeness_consent.consent_command_hint(rel_display(project_dir))


def _likeness_gate(project_dir: Path, manifest: dict, scope: str, parts=None):
    """SEC-8 likeness consent gate (mirrors the voice-clone consent in video-edit/tools/voiceover.py).

    Returns None when the run sends no face / look / personal avatar to a third-party service, or when a
    valid consent record covers `scope`. Otherwise returns a NEEDS_USER_INPUT payload. The agent shows the
    consent sentence to the user and records consent only after the user explicitly agrees in chat."""
    inputs = likeness_consent.likeness_inputs(manifest, parts)
    if not inputs:
        return None
    consent = likeness_consent.check_consent(project_dir, scope)
    if consent["valid"]:
        return None
    return {
        "status": "NEEDS_USER_INPUT",
        "missing_consent": "likeness_consent",
        "consent_scope": scope,
        "consent_status": consent["status"],
        "consent_reason": consent["reason_tr"],
        "consent_path": consent["path"],
        "likeness_inputs": inputs,
        "consent_sentence": likeness_consent.consent_sentence("self"),
        "consent_command": _consent_command(project_dir),
        "message": (
            "Gerçek bir kişinin yüzü/görünümü (scene_ref, referans görsel, Flow ingredient veya @Me avatarı) üçüncü "
            "taraf bir yapay zekâ hizmetine yüklenecek. Önce kullanıcıdan açık onay alın: onay cümlesini gösterin, "
            "kullanıcı sohbette kabul ederse `consent_command` komutunu çalıştırın. Başka biri görünüyorsa "
            "`--subject-type third_party --evidence <imzalı_onay> --expires YYYY-AA-GG`, kurgusal/AI karakter ise "
            "`--subject-type synthetic` kullanın."
        ),
    }


def audio_library_status(audio_root: Optional[Path] = None) -> dict:
    """Which pinned SFX/music files are missing on disk (Y12: they are fetched, not cloned).

    The engines skip a missing sound without an error, so a fresh clone would render videos without SFX
    and music. This check compares existence and size with the lock (fast); for the SHA-256 check run
    `scripts/fetch_audio_assets.py verify`. Without a lock file (e.g. a portable skill copy) it reports
    `checked: False`.
    """
    root = Path(audio_root) if audio_root else AUDIO_LIBRARY_ROOT
    lock = load_json_safe(root / "audio_assets.lock.json")
    files = lock.get("files") if isinstance(lock, dict) else None
    if not isinstance(files, list):
        return {"checked": False, "root": rel_display(root), "pinned": 0, "missing": []}
    missing = []
    for entry in files:
        rel = entry.get("path") if isinstance(entry, dict) else None
        if not isinstance(rel, str) or not rel or rel.startswith("/") or ".." in Path(rel).parts:
            continue
        path = root / rel
        size = entry.get("size")
        if not path.is_file() or (isinstance(size, int) and path.stat().st_size != size):
            missing.append(rel)
    status = {"checked": True, "root": rel_display(root), "pinned": len(files), "missing": missing}
    if missing:
        status["fix_command"] = AUDIO_FETCH_COMMAND
    return status


def tighten_gaps_in_effect(cfg_data: dict, cli_flag: bool) -> bool:
    """Whether the viral engine already compresses gaps: video_config.json `tighten_gaps` wins over the CLI flag."""
    if cfg_data:
        return bool(cfg_data.get("tighten_gaps", False))
    return bool(cli_flag)


EBU_R128_TARGET_LUFS = -14.0
EBU_R128_TRUE_PEAK = -1.5
DEAD_AIR_ONSET_THRESHOLD_SEC = 0.15
# Remedies the `run` auto-refine loop can apply deterministically (see cmd_run).
AUTO_REFINE_REMEDIES = ("trim_leading_dead_air", "enable_tighten_gaps", "enforce_ebur128")


def ebur128_in_effect(cfg_data: dict, no_de_ai: bool = False) -> bool:
    """Whether the viral engine already normalises to -14 LUFS / -1.5 dBTP (its defaults unless video_config.json overrides them)."""
    if no_de_ai:
        return False
    audio = (cfg_data or {}).get("audio")
    audio = audio if isinstance(audio, dict) else {}
    try:
        lufs = float(audio.get("target_lufs", EBU_R128_TARGET_LUFS))
        peak = float(audio.get("true_peak", EBU_R128_TRUE_PEAK))
    except (TypeError, ValueError):
        return False
    return abs(lufs - EBU_R128_TARGET_LUFS) < 0.05 and abs(peak - EBU_R128_TRUE_PEAK) < 0.05


def auto_refine_skip_reason(
    action: str,
    diag: dict,
    cfg_data: dict,
    *,
    tighten_gaps_flag: bool = False,
    no_de_ai: bool = False,
    hyperframes_only: bool = False,
) -> Optional[tuple]:
    """Why an auto-refine remedy would not change the render, or None when applying it is worthwhile.

    Returns ``("in_effect", message)`` when the remedy's effect is already in force, so re-rendering with it
    would only repeat the same output, or ``("not_applicable", message)`` when it cannot act on this project.
    """
    if action == "enable_tighten_gaps":
        if hyperframes_only:
            # Pure HyperFrames compositions ignore video_config.json tighten_gaps; shifting the WAV timing without
            # re-syncing dialogue_timings.json would break subtitle/lip-sync alignment.
            return ("not_applicable", "saf HyperFrames kompozisyonu tighten_gaps ayarını kullanmaz")
        if tighten_gaps_in_effect(cfg_data, tighten_gaps_flag):
            return ("in_effect", "tighten_gaps zaten etkin")
    elif action == "enforce_ebur128":
        if ebur128_in_effect(cfg_data, no_de_ai):
            return ("in_effect", f"ses zaten {EBU_R128_TARGET_LUFS:g} LUFS / {EBU_R128_TRUE_PEAK:g} dBTP hedefine normalize ediliyor")
    elif action == "trim_leading_dead_air":
        try:
            onset = float((diag or {}).get("value") or 0.0)
        except (TypeError, ValueError):
            onset = 0.0
        if onset <= DEAD_AIR_ONSET_THRESHOLD_SEC:
            return ("in_effect", f"konuşma başlangıcı zaten {DEAD_AIR_ONSET_THRESHOLD_SEC:g}s içinde ({onset:.3f}s)")
    return None


def auto_refine_remedy_plan(
    diagnostics: list,
    cfg_data: dict,
    *,
    tighten_gaps_flag: bool = False,
    no_de_ai: bool = False,
    hyperframes_only: bool = False,
) -> dict:
    """Split the auto-fixable diagnostics into remedies worth a re-render and remedies that would be no-ops."""
    plan = {"effective": [], "in_effect": [], "not_applicable": [], "messages": {}}
    seen = set()
    for diag in diagnostics or []:
        if not isinstance(diag, dict) or not diag.get("auto_fixable"):
            continue
        action = diag.get("action")
        if action not in AUTO_REFINE_REMEDIES or action in seen:
            continue
        seen.add(action)
        skip = auto_refine_skip_reason(
            action, diag, cfg_data,
            tighten_gaps_flag=tighten_gaps_flag, no_de_ai=no_de_ai, hyperframes_only=hyperframes_only,
        )
        if skip is None:
            plan["effective"].append(action)
        else:
            plan[skip[0]].append(action)
            plan["messages"][action] = skip[1]
    return plan


def audio_library_warning(status: dict) -> Optional[dict]:
    """A `warnings` entry for `next`, or None when the audio library is complete."""
    if not status.get("missing"):
        return None
    return {
        "key": "audio_library",
        "message": (
            f"Ses kütüphanesi eksik: kilit dosyasındaki {status['pinned']} dosyanın {len(status['missing'])} tanesi "
            f"{status['root']} altında yok ya da boyutu farklı. Ham SFX/müzik dosyaları git'te tutulmuyor; "
            "bunlar olmadan kurgu SFX ve müzik olmadan, hata vermeden devam eder."
        ),
        "fix_command": status.get("fix_command", AUDIO_FETCH_COMMAND),
    }


# Fallback only; the status from video-edit/core/overlay_renderer.py carries the real command.
CHROMIUM_FIX_COMMAND = "cd video-edit && uv run playwright install chromium"
_OVERLAY_CHROMIUM_STATUS = None


def overlay_chromium_status() -> dict:
    """Can the editing environment launch Playwright's Chromium (subtitles, hook, cards, cover)?

    Runs `chromium_status()` from video-edit/core/overlay_renderer.py with the interpreter `assemble` uses
    (video-edit/.venv if present), because its Playwright version decides which Chromium build is needed.
    Cached for this process. Without video-edit/ (e.g. a portable skill copy) it reports `checked: False`.
    """
    global _OVERLAY_CHROMIUM_STATUS
    if _OVERLAY_CHROMIUM_STATUS is not None:
        return _OVERLAY_CHROMIUM_STATUS
    status = {"checked": False, "ok": None}
    if (VIDEO_EDIT_DIR / "core" / "overlay_renderer.py").is_file():
        python_bin = VIDEO_EDIT_DIR / ".venv/bin/python"
        if not python_bin.exists():
            python_bin = Path(sys.executable)
        snippet = "import json; from core.overlay_renderer import chromium_status; print(json.dumps(chromium_status()))"
        try:
            proc = subprocess.run(
                [str(python_bin), "-c", snippet], cwd=str(VIDEO_EDIT_DIR),
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=90,
            )
            lines = proc.stdout.strip().splitlines()
            if proc.returncode == 0 and lines:
                status = dict(json.loads(lines[-1]), checked=True)
        except (OSError, subprocess.SubprocessError, ValueError):
            pass
    _OVERLAY_CHROMIUM_STATUS = status
    return status


def overlay_chromium_warning(status: dict) -> Optional[dict]:
    """A `warnings` entry for `next` when Playwright's Chromium cannot be launched, else None."""
    if not status.get("checked") or status.get("ok"):
        return None
    fix_command = status.get("fix_command") or CHROMIUM_FIX_COMMAND
    no_uv = status.get("fix_command_no_uv")
    return {
        "key": "playwright_chromium",
        "message": (
            f"Playwright Chromium başlatılamıyor ({status.get('error') or 'bilinmeyen hata'}). Altyazı, kanca, "
            "rozet, CTA, kart ve kapak katmanları Chromium ile render edilir; `assemble` (viral_engine) Chromium "
            "kurulmadan durur."
            + (f" uv kullanmıyorsanız: `{no_uv}`." if no_uv else "")
        ),
        "fix_command": fix_command,
    }


RAW_CHECK_LOG_NAME = "raw_check.json"


def _raw_clip_fingerprint(path: Path) -> dict:
    st = path.stat()
    return {"size": st.st_size, "mtime": round(st.st_mtime, 3)}


def planned_part_names(project_dir: Path, manifest: dict, is_real_camera: bool) -> list:
    """Clip files that are planned A-roll parts: the manifest's part targets, or partN.mp4 files when there
    is no manifest. Real camera footage (raw_talk.*) is never a planned Flow part."""
    if is_real_camera:
        return []
    if manifest.get("parts"):
        return [part.get("target_file") or f"part{part.get('part_number', 0)}.mp4" for part in manifest["parts"]]
    if not project_dir.is_dir():
        return []
    names = [f.name for f in project_dir.iterdir() if f.is_file() and re.fullmatch(r"part\d+\.mp4", f.name, re.I)]
    return sorted(names, key=lambda n: int(re.sub(r"\D", "", n) or 0))


def rejected_raw_parts(project_dir: Path, manifest: dict) -> list:
    """[(manifest part or None, path, raw_check)] for planned parts whose last check-raw failed and whose file
    is still the one that was checked (same size/mtime). Without a manifest the result lives in raw_check.json."""
    if manifest.get("parts"):
        checks = [
            (part, project_dir / (part.get("target_file") or f"part{part.get('part_number', 0)}.mp4"), part.get("raw_check"))
            for part in manifest["parts"]
        ]
    else:
        log = load_json_safe(project_dir / RAW_CHECK_LOG_NAME).get("parts")
        checks = [(None, project_dir / name, rc) for name, rc in sorted((log if isinstance(log, dict) else {}).items())]
    rejected = []
    for part, target, raw_check in checks:
        if not isinstance(raw_check, dict) or raw_check.get("ok", True) or not target.is_file():
            continue
        if {k: raw_check.get(k) for k in ("size", "mtime")} != _raw_clip_fingerprint(target):
            continue
        rejected.append((part, target, raw_check))
    return rejected


def _regenerate_parts_command(project_dir: Path, manifest: dict, provider: str, parts=None) -> str:
    """Command that starts regenerating rejected parts. With a manifest: the Flow job packet (or Higgsfield
    dry-run) for the rejected and missing parts; without one there is nothing to plan, so: ingest the new clip."""
    base = "python3 skills/video-create-orchestrator/scripts/orchestrate.py"
    rel = rel_display(project_dir)
    if not manifest.get("parts"):
        return f"{base} ingest --dir {rel}"
    parts_arg = f" --parts {','.join(str(p['part_number']) for p in parts)}" if parts else ""
    if provider == "google_flow_browser":
        return f"{base} generate --dir {rel} --provider google_flow_browser{parts_arg}"
    return f"{base} generate --dir {rel} --provider higgsfield_cli --dry-run{parts_arg}"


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
    comp_dir = find_hyperframes_comp_dir(project_dir)
    edit_style, edit_profile = infer_project_edit_style(project_dir, manifest, config)
    visual_preset = _project_visual_preset(manifest, config)
    is_real_camera = _is_real_camera_mode(manifest, config)
    aroll_required = bool(
        manifest.get("editing", {}).get("aroll_clips_required", edit_profile.get("aroll_clips_required", True))
    )

    proj_meta = manifest.get("project") if isinstance(manifest.get("project"), dict) else {}
    expected_parts = int(proj_meta.get("parts_count", 0) or len(manifest.get("parts", [])) or 0)
    missing_parts = []
    present_parts = []

    if is_real_camera:
        present_parts = [c.name for c in raw_clips]
        if aroll_required and not present_parts and comp_dir is None:
            missing_parts = ["raw_talk.mp4"]
    elif manifest.get("parts") and aroll_required:
        for part in manifest["parts"]:
            target = project_dir / part.get("target_file", f"part{part['part_number']}.mp4")
            if target.exists():
                present_parts.append(target.name)
            else:
                missing_parts.append(target.name)
    else:
        present_parts = [c.name for c in raw_clips]

    # Planned parts that failed the last check-raw and were not replaced since: regenerate + re-ingest them.
    rejected = [] if (is_real_camera or not aroll_required) else rejected_raw_parts(project_dir, manifest)
    rejected_names = [target.name for _, target, _ in rejected]

    # Detect ONLY truly missing user-provided assets/decisions
    missing_user_inputs = []

    # 1. Missing brief/prompts altogether
    if not manifest_path.exists() and not prompts_md_path.exists() and not raw_clips and comp_dir is None:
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

    # 3. Missing screen recording if PIP or Split-Screen framing is requested (NOT needed for split_graphic_talking_head / hybrid_talking_head_motion)
    framing = config.get("framing", {})
    framing_mode = framing.get("mode", "standard")
    uses_programmatic_split = (
        visual_preset == "split_graphic_talking_head"
        or edit_style == "hybrid_talking_head_motion"
        or framing_mode == "split_graphic_bottom"
    )
    if framing_mode in ("pip_facecam", "split_vertical") and not uses_programmatic_split:
        src_name = framing.get("screen_source", "screen_record.mp4")
        src_path = Path(src_name) if Path(src_name).is_absolute() else (project_dir / src_name)
        if not src_path.exists():
            missing_user_inputs.append({
                "key": f"screen_source:{src_name}",
                "reason": f"`{framing_mode}` çerçeveleme modu için ekran kaydı eksik: {src_name}",
                "ask_user": f"`{framing_mode}` kurgusu için uygulama/web ekran kaydını `{rel_display(src_path)}` olarak sağla (veya standard moda geçelim).",
            })

    if is_real_camera and aroll_required and not present_parts and comp_dir is None:
        missing_user_inputs.append({
            "key": "real_camera_footage:raw_talk.mp4",
            "reason": "Gerçek kamera çekim modunda (`source_mode=real_camera`) ham kamera konuşma videosu henüz proje klasöründe yok.",
            "ask_user": f"Çektiğin tek parça kamera videosunu `{rel_display(project_dir / 'raw_talk.mp4')}` olarak proje klasörüne bırak (AI Flow üretimi gerekmez).",
        })

    # 4. SEC-8: a real person's face / look / personal avatar goes to a third-party generator only with consent
    likeness_inputs = [] if is_real_camera else likeness_consent.likeness_inputs(manifest)
    likeness_state: dict = {"required": bool(likeness_inputs), "inputs": likeness_inputs}
    likeness_blocks_generation = False
    if likeness_inputs:
        for scope in likeness_consent.SCOPES:
            res = likeness_consent.check_consent(project_dir, scope)
            likeness_state[scope] = {"status": res["status"], "valid": res["valid"], "path": res["path"]}
        likeness_state["consent_command"] = _consent_command(project_dir)
        if aroll_required and (missing_parts or rejected_names) and not likeness_state["generation"]["valid"]:
            likeness_blocks_generation = True
            missing_user_inputs.append({
                "key": "likeness_consent",
                "reason": (
                    "Üretimde gerçek kişi yüzü/görünümü kullanılıyor "
                    f"({', '.join(likeness_inputs[:4])}) ve geçerli onay kaydı yok "
                    f"({likeness_state['generation']['status']})."
                ),
                "ask_user": (
                    "Referans görsellerdeki kişi sen misin ve yüzünün/görünümünün Google Flow / Higgsfield / Gemini'ye "
                    "yüklenmesine onay veriyor musun? Başka biri ise imzalı onay belgesi ve geçerlilik tarihi gerekir; "
                    "kurgusal/AI karakter ise bunu belirt."
                ),
            })

    # Recommended editing engine
    recommended_engine = manifest.get("editing", {}).get("recommended_engine") or edit_profile.get("engine", "viral_engine")
    if comp_dir is not None and recommended_engine == "viral_engine":
        recommended_engine = "hybrid" if present_parts else "hyperframes"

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

    if not manifest_path.exists() and not prompts_md_path.exists() and not raw_clips and comp_dir is None:
        stage = "NEEDS_USER_INPUT"
        agent_action = "ask_user_for_brief"
        next_command = (
            f"python3 skills/video-create-orchestrator/scripts/orchestrate.py plan "
            f"--product-name <marka> --value-prop '<deger_onerisi>' --dir {rel_display(project_dir)}"
        )
    elif is_real_camera and aroll_required and missing_parts:
        stage = "NEEDS_USER_INPUT"
        agent_action = "wait_for_real_camera_footage"
        next_command = (
            f"python3 skills/video-create-orchestrator/scripts/orchestrate.py next "
            f"--dir {rel_display(project_dir)}"
        )
    elif likeness_blocks_generation:
        stage = "NEEDS_USER_INPUT"
        agent_action = "ask_user_for_likeness_consent"
        next_command = _consent_command(project_dir)
    elif rejected_names:
        # A rejected part must be regenerated in Flow and ingested again (ingest refills the rejected slot).
        stage = "READY_TO_GENERATE"
        agent_action = "regenerate_rejected_parts"
        next_command = _regenerate_parts_command(project_dir, manifest, provider)
    elif aroll_required and missing_parts:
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
    elif aroll_required and not raw_clips and comp_dir is None:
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
    elif edit_profile.get("requires_composition") and comp_dir is None and not rendered:
        stage = "READY_TO_COMPOSE_HYPERFRAMES"
        agent_action = "build_hyperframes_composition"
        next_command = (
            f"python3 skills/video-create-orchestrator/scripts/orchestrate.py assemble "
            f"--dir {rel_display(project_dir)} --edit-style {edit_style} --engine {recommended_engine}"
        )
    elif not rendered:
        stage = "READY_TO_ASSEMBLE"
        if recommended_engine == "hybrid":
            agent_action = "run_hybrid_hyperframes_render"
        elif recommended_engine == "hyperframes":
            agent_action = "run_hyperframes_render"
        else:
            agent_action = "run_video_edit_assemble"
        next_command = (
            f"python3 skills/video-create-orchestrator/scripts/orchestrate.py run "
            f"--dir {rel_display(project_dir)} --edit-style {edit_style} --engine {recommended_engine}"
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
        # Only recommend a re-render whose remedy is not already in force; repeating it would not move the score.
        report_diagnostics = virality.get("diagnostic_codes") or extract_audit_diagnostic_codes(
            virality, min_score=min_virality_score
        )
        hyperframes_only = comp_dir is not None and (recommended_engine == "hyperframes" or not aroll_required)
        remedy_plan = auto_refine_remedy_plan(report_diagnostics, config, hyperframes_only=hyperframes_only)
        tighten_active = tighten_gaps_in_effect(config, False)
        tighten_useful = (
            "enable_tighten_gaps" in remedy_plan["effective"]
            # No diagnosed remedy at all: keep the generic tighten-gaps pass unless it is already active.
            or (not any(remedy_plan[k] for k in ("effective", "in_effect", "not_applicable"))
                and not tighten_active and not hyperframes_only)
        )
        if tighten_useful:
            agent_action = "optimize_and_reassemble"
            next_command = (
                f"python3 skills/video-create-orchestrator/scripts/orchestrate.py assemble "
                f"--dir {rel_display(project_dir)} --tighten-gaps"
            )
        elif remedy_plan["effective"]:
            # trim_leading_dead_air / enforce_ebur128 are applied by the `run` auto-refine loop.
            agent_action = "auto_refine_and_reassemble"
            next_command = (
                f"python3 skills/video-create-orchestrator/scripts/orchestrate.py run "
                f"--dir {rel_display(project_dir)} --edit-style {edit_style} --engine {recommended_engine}"
            )
        else:
            agent_action = "manual_review_audit_diagnostics"
            next_command = ""
            if tighten_active and "enable_tighten_gaps" not in remedy_plan["in_effect"] + remedy_plan["not_applicable"]:
                remedy_plan["in_effect"].append("enable_tighten_gaps")
                remedy_plan["messages"]["enable_tighten_gaps"] = "tighten_gaps zaten etkin"
    else:
        stage = "COMPLETE"
        agent_action = "deliver_final_reel"
        next_command = ""

    # Y12: warn (not block) when the fetched SFX/music library is incomplete
    audio_library = audio_library_status()
    # Playwright Chromium matters only for viral_engine's HTML overlays; HyperFrames / hybrid render with
    # their own browser, so those projects are neither probed nor warned.
    chromium_warning = (
        overlay_chromium_warning(overlay_chromium_status()) if recommended_engine == "viral_engine" else None
    )
    warnings = [w for w in (audio_library_warning(audio_library), chromium_warning) if w]
    if agent_action == "manual_review_audit_diagnostics":
        skipped = remedy_plan["in_effect"] + remedy_plan["not_applicable"]
        detail = "; ".join(f"{a}: {remedy_plan['messages'].get(a, '')}" for a in skipped) or "otomatik düzeltilebilir teşhis yok"
        warnings.append({
            "key": "auto_refine_remedies_in_effect",
            "message": (
                f"Virallik skoru {audit_score} < {min_virality_score}, ancak etkili bir otomatik düzeltme kalmadı ({detail}); "
                "yeniden render aynı çıktıyı üretir ve skoru değiştirmez. virality_report.json içindeki "
                "diagnostic_codes maddelerini elle inceleyin (kanca, kurgu temposu, kartlar) ve gerekeni düzeltip yeniden kurgulayın."
            ),
            "remedies_in_effect": remedy_plan["in_effect"],
            "remedies_not_applicable": remedy_plan["not_applicable"],
            "fix_command": f"cat {rel_display(virality_path)}",
        })
    # A part that failed the last check-raw (and was not replaced since) stops `run` before assembly.
    for part, target, raw_check in rejected:
        warnings.append({
            "key": f"raw_check:{target.name}",
            "message": (
                f"{target.name} ham parça kontrolünden geçmedi: {' '.join(raw_check.get('issues') or [])} "
                "Parçayı Flow'da yeniden üret, indir ve `ingest` ile içe aktar "
                "(reddedilen dosya rejected/ klasörüne taşınır)."
            ),
            "fix_command": _regenerate_parts_command(project_dir, manifest, provider, [part] if part else None),
        })

    state = {
        "schema_version": "4.0",
        "updated_at": datetime.now().isoformat(timespec="seconds"),
        "project_dir": rel_display(project_dir),
        "stage": stage,
        "agent_action": agent_action,
        "next_command": next_command,
        "edit_style": edit_style,
        "edit_style_title": edit_profile.get("route_label", edit_style),
        "visual_preset": visual_preset or None,
        "source_mode": "real_camera" if is_real_camera else "ai_clips",
        "aroll_clips_required": aroll_required,
        "has_hyperframes_composition": comp_dir is not None,
        "generation_provider": provider,
        "recommended_editing_engine": recommended_engine,
        "expected_parts": expected_parts,
        "present_parts": present_parts,
        "missing_parts": missing_parts,
        "rejected_parts": rejected_names,
        "has_prompts_json": manifest_path.exists(),
        "has_video_config": config_path.exists(),
        "has_icon": (project_dir / "icon.png").exists(),
        "rendered_output": rel_display(rendered) if rendered else None,
        "virality_score": audit_score,
        "min_virality_score": min_virality_score,
        "missing_user_inputs": missing_user_inputs,
        "likeness_consent": likeness_state,
        "audio_library": audio_library,
        "warnings": warnings,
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
    print(f"• Kurgu Formatı (Style) : {state['edit_style']} ({state['edit_style_title']})")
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

    for warning in state.get("warnings", []):
        print(f"\n⚠️ {warning['message']}\n   👉 {warning['fix_command']}")

    if state["next_command"]:
        print(f"\n👉 Sıradaki Komut:\n   {state['next_command']}")
    print("=" * 72)
    return 0


def cmd_status(args):
    """Scans and reports the status of all video projects and pipeline assets."""
    print("=" * 70)
    print(f"🎬 VIDEO CREATE ORCHESTRATOR v{ORCHESTRATOR_VERSION} - PROJE DURUM RAPORU")
    print("=" * 70)

    if not PROJECTS_DIR.exists():
        print(f"⚠️ Çalışma alanı klasörü bulunamadı: {PROJECTS_DIR}")
        return 0

    projects = [
        p for p in PROJECTS_DIR.glob("**/*")
        if p.is_dir() and p.name != "rejected" and (
            any(p.glob("*.mp4"))
            or (p / "prompts.json").exists()
            or (p / "prompts.md").exists()
            or (p / "composition" / "index.html").exists()
        )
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
        p_style, _ = infer_project_edit_style(p, load_json_safe(p / "prompts.json"), load_json_safe(p / "video_config.json"))

        print(f"\n📁 Proje Klasörü: [{rel_path}] ({p_style})")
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
                status_tag = "🟢 UYGUN (6-10s)" if (5.8 <= dur <= 10.5) else f"⚠️ UYARI ({dur:.1f}s, hedef 6-10s)"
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


def _load_decide_edit_style_fn():
    """Lazily loads canonical `decide_edit_style()` from video-edit-type-decide SSOT."""
    if not DECIDE_STYLE_SCRIPT.exists():
        return None
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("_video_edit_type_decide_mod", str(DECIDE_STYLE_SCRIPT))
        if spec is None or spec.loader is None:
            return None
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return getattr(mod, "decide_edit_style", None)
    except Exception:
        return None


def discover_project_script(target_dir, video_path=None):
    """Auto-discovers the best spoken script file in a project for 40-point virality retention auditing."""
    if video_path:
        vp = Path(video_path)
        for ext in (".txt", ".srt", ".vtt", "_script.txt", "_prompt.md"):
            cand = Path(str(vp.with_suffix("")) + ext)
            if cand.exists() and cand.is_file():
                return cand
    if target_dir:
        td = Path(target_dir)
        for rel in (
            "script.txt",
            "prompts.json",
            "composition/dialogue.json",
            "composition/dialogue_timings.json",
            "prompts.md",
        ):
            cand = td / rel
            if cand.exists() and cand.is_file():
                return cand
    return None


def discover_hyperframes_master_audio(target_dir: Path):
    """Finds primary voiceover/dialogue WAV/M4A file for HyperFrames/Diorama auto-refine audio trims."""
    if not target_dir or not target_dir.exists():
        return None
    for rel in (
        "composition/master_dialogue.wav",
        "composition/master_audio.wav",
        "composition/assets/master_audio.wav",
        "composition/assets/master_dialogue.wav",
        "master_dialogue.wav",
        "master_audio.wav",
        "voiceover.wav",
    ):
        cand = target_dir / rel
        if cand.exists() and cand.is_file():
            return cand
    return None


def cmd_plan(args):
    """Calls ai-video-prompt-generator to create prompts.md + structured prompts.json + starter video_config.json."""
    norm_type = normalize_product_type(args.product_type)

    if getattr(args, "dir", None):
        target_dir = resolve_target_dir(args.dir)
    else:
        slug = slugify(args.product_name)
        target_dir = PROJECTS_DIR / slug / f"{slug}_video-1"

    raw_edit_style = getattr(args, "edit_style", "auto")
    raw_visual_preset = (getattr(args, "visual_preset", "") or "").strip()
    raw_source_mode = getattr(args, "source_mode", "auto")
    edit_style_decision = None
    if not raw_edit_style or raw_edit_style == "auto":
        decide_fn = _load_decide_edit_style_fn()
        has_screen = "true" if (args.framing in ("pip_facecam", "split_vertical") or getattr(args, "pip_source", "")) else "auto"
        has_face = "true" if (getattr(args, "scene_ref", "") or getattr(args, "voice_clone", "")) else "auto"
        if decide_fn is not None:
            edit_style_decision = decide_fn(
                goal="",
                has_face=has_face,
                has_screen_record=has_screen,
                project_dir=str(target_dir) if target_dir.exists() else None,
                blueprint_path=getattr(args, "blueprint", None) or None,
            )
            raw_edit_style = edit_style_decision.get("recommended_edit_style", "talking_head_hud")
            if not raw_visual_preset and edit_style_decision.get("recommended_visual_preset"):
                raw_visual_preset = str(edit_style_decision["recommended_visual_preset"]).strip()
            if edit_style_decision.get("novel_style_detected"):
                action_hint = edit_style_decision.get("discovery_action")
                cand = edit_style_decision.get("novel_style_candidate") or {}
                print(
                    f"⚠️ [NOVEL_EDIT_STYLE_DETECTED] Referans video mevcut katalogda birebir eşleşmedi "
                    f"(aksiyon={action_hint}, aday={cand.get('slug', '?')}). "
                    f"Geçici olarak `{raw_edit_style}` seçildi — yeni format gerekiyorsa `decide_edit_style.py register-style` / `add-preset` çalıştırın."
                )
        elif getattr(args, "blueprint", None):
            bp_data = load_json_safe(Path(args.blueprint))
            vdna = bp_data.get("visual_dna", {}) if isinstance(bp_data.get("visual_dna"), dict) else {}
            matched = vdna.get("matched_style") or ""
            conf = int(vdna.get("match_confidence") or 0)
            is_novel = bool(vdna.get("is_novel_format", False))
            if vdna.get("status") == "ANALYZED" and matched and matched != "none":
                if matched == "threejs_diorama" and conf >= 70:
                    raw_edit_style = matched
                elif not is_novel and conf >= 75:
                    raw_edit_style = matched
            if raw_edit_style == "auto":
                avg_shot = bp_data.get("kpi_metrics", {}).get("avg_shot_duration_sec")
                if isinstance(avg_shot, (int, float)) and avg_shot <= 1.85:
                    raw_edit_style = "hybrid_talking_head_motion"
    if (not raw_edit_style or raw_edit_style == "auto") and raw_visual_preset == "split_graphic_talking_head":
        raw_edit_style = "hybrid_talking_head_motion"
    resolved_edit_style = normalize_edit_style(raw_edit_style, framing=args.framing)
    style_profile = get_edit_style_profile(resolved_edit_style)
    print(f"\n🚀 [Aşama 1] Otonom Video Planı & Manifest Derleniyor: {args.product_name} ({norm_type} | {resolved_edit_style})...")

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
        "--edit-style", resolved_edit_style,
        "--editing-engine", args.editing_engine,
        "--source-mode", raw_source_mode,
        "--closing-mode", getattr(args, "closing_mode", "loop"),
        "--output", str(output_file),
        "--manifest", str(manifest_file),
    ]
    if raw_visual_preset:
        cmd.extend(["--visual-preset", raw_visual_preset])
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
        edit_style=resolved_edit_style,
        visual_preset=raw_visual_preset,
        source_mode=raw_source_mode,
    )

    state = inspect_project_state(target_dir)
    if edit_style_decision is not None:
        st_path = target_dir / "pipeline_state.json"
        st_data = load_json_safe(st_path)
        st_data["edit_style_decision"] = {
            "status": edit_style_decision.get("status"),
            "recommended_edit_style": edit_style_decision.get("recommended_edit_style"),
            "recommended_visual_preset": edit_style_decision.get("recommended_visual_preset"),
            "recommended_source_mode": edit_style_decision.get("recommended_source_mode"),
            "recommended_block": edit_style_decision.get("recommended_block"),
            "confidence": edit_style_decision.get("confidence"),
            "needs_user_choice": edit_style_decision.get("needs_user_choice"),
            "novel_style_detected": edit_style_decision.get("novel_style_detected"),
            "discovery_action": edit_style_decision.get("discovery_action"),
            "novel_style_candidate": edit_style_decision.get("novel_style_candidate"),
            "channel_performance_hint": edit_style_decision.get("channel_performance_hint"),
            "reasons": edit_style_decision.get("reasons", []),
        }
        save_json(st_path, st_data)

    manifest_loaded = load_json_safe(manifest_file)
    record_run_event(
        "plan",
        project_dir=target_dir,
        payload={
            "product_name": args.product_name,
            "product_type": norm_type,
            "edit_style": resolved_edit_style,
            "hook_type": args.hook_type,
            "provider": args.provider,
            "model": args.flow_model if args.provider == "google_flow_browser" else args.higgsfield_model,
            "parts_count": len(manifest_loaded.get("parts", [])),
            "safety_notes_count": len(manifest_loaded.get("generation", {}).get("google_flow", {}).get("safety_notes", [])),
        },
    )

    print(f"✅ Kurgu Formatı             : {resolved_edit_style} ({style_profile.get('route_label', resolved_edit_style)})")
    print(f"✅ Prompt paketi oluşturuldu : {rel_display(output_file)}")
    print(f"✅ Yapısal manifest          : {rel_display(manifest_file)}")
    print(f"✅ Kurgu manifesti           : {rel_display(cfg_path)}")
    for warn in (manifest_loaded.get("project", {}) or {}).get("script_warnings", []) or []:
        print(f"⚠️ [SENARYO] {warn}")
    lint_bad = [
        int(p.get("part_number", 0))
        for p in manifest_loaded.get("parts", [])
        if not (p.get("guardrail_lint") or {}).get("passed", True)
    ]
    if lint_bad:
        print(
            f"⚠️ [LINT] Part {', '.join(map(str, lint_bad))} Flow promptu guardrail lint'inden geçmiyor; "
            f"`orchestrate.py lint --dir {rel_display(target_dir)}` ile inceleyin (generate bu durumda iş paketi hazırlamaz)."
        )
    likeness = state.get("likeness_consent") or {}
    if likeness.get("required") and not (likeness.get("generation") or {}).get("valid"):
        print(
            "\n⚠️ Kişilik hakkı onayı (SEC-8): plan gerçek kişi yüzü/görünümü kullanıyor "
            f"({', '.join(likeness['inputs'][:4])})."
        )
        print("   Üretimden önce kullanıcıya şu onay cümlesini gösterin; yalnızca kullanıcı açıkça kabul ederse kaydedin:")
        print(f"   \"{likeness_consent.consent_sentence('self')}\"")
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
    edit_cfg = manifest.get("editing", {})
    if not edit_cfg.get("aroll_clips_required", True):
        style_id = edit_cfg.get("edit_style", "faceless_motion")
        rel_dir = rel_display(target_dir)
        voiceover_cmds = {
            "list_curated_voices": "python3 video-edit/tools/voiceover.py --list-voices --voice-type curated",
            "list_turkish_prebuilt": "python3 video-edit/tools/voiceover.py --list-voices --voice-type prebuilt --lang tr-TR",
            "list_cloned_voices": "python3 video-edit/tools/voiceover.py --list-voices --voice-type replicated",
            "synthesize_example": (
                f"python3 video-edit/tools/voiceover.py {rel_dir}/script_tts.txt "
                f"-o {rel_dir}/voice_gemini_raw.wav --provider gemini --voice-id puck --skip-pacing-adjust"
            ),
        }
        msg = (
            f"ℹ️ `{style_id}` rotası (%100 Faceless Motion) seçili — Google Flow A-Roll klibi gerektirmez. "
            "Gemini 3.8 Flash TTS (hazır Google AI Studio stüdyo sesi ör. puck/kore/tr-tr-tutor-1 veya opsiyonel klon voice_...) "
            "ve HyperFrames Tactile Paper-Cut kompozisyonu üzerinden ilerleyin."
        )
        if args.json:
            print(
                json.dumps(
                    {
                        "status": "NO_AROLL_CLIPS_REQUIRED",
                        "edit_style": style_id,
                        "message": msg,
                        "voiceover_commands": voiceover_cmds,
                    },
                    ensure_ascii=False,
                )
            )
        else:
            print(msg)
            print("   🎙️ Ses Seçimi (klonlama şart değil): " + voiceover_cmds["list_curated_voices"])
            print("   🎙️ Ses Üretimi Örneği              : " + voiceover_cmds["synthesize_example"])
        return 0
    provider = args.provider if args.provider != "auto" else gen_cfg.get("default_provider", "google_flow_browser")
    part_filter = parse_part_filter(args.parts)

    # A part rejected by check-raw is pending again: its file stays until `ingest` replaces it.
    rejected_targets = {target for _, target, _ in rejected_raw_parts(target_dir, manifest)}
    pending_parts = []
    for part in manifest.get("parts", []):
        p_num = int(part["part_number"])
        if part_filter and p_num not in part_filter:
            continue
        target_file = target_dir / part.get("target_file", f"part{p_num}.mp4")
        if target_file.exists() and target_file not in rejected_targets and not part_filter and not args.force:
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

    # SEC-8: no face / look / personal avatar leaves the machine without a recorded likeness consent.
    # Applies to the Flow job packet and to Higgsfield dry-runs alike (both upload the references).
    likeness_gate = _likeness_gate(target_dir, manifest, "generation", pending_parts)
    if likeness_gate:
        likeness_gate["provider"] = provider
        inspect_project_state(target_dir)
        if args.json:
            print(json.dumps(likeness_gate, indent=2, ensure_ascii=False))
        else:
            print("⚠️ Kişilik hakkı onayı eksik (SEC-8) — üretim durduruldu:")
            print(f"   • Durum              : {likeness_gate['consent_status']} — {likeness_gate['consent_reason']}")
            print(f"   • Kimlik girdileri   : {', '.join(likeness_gate['likeness_inputs'])}")
            print(f"   • Onay cümlesi       : \"{likeness_gate['consent_sentence']}\"")
            print("   Kullanıcı sohbette açıkça kabul ederse kaydet:")
            print(f"   {likeness_gate['consent_command']}")
        return 2

    if provider == "google_flow_browser":
        # Guardrail gate: never hand a Flow job to the browser agent with prompts that fail the project's own lint.
        lint_failures = []
        gr_gate = load_guardrails()
        for part in pending_parts:
            res = lint_flow_prompt(part.get("google_flow_prompt", ""), has_scene_ref=bool(part.get("scene_ref")), guardrails=gr_gate)
            if not res["passed"]:
                lint_failures.append({
                    "part_number": int(part["part_number"]),
                    "violations": [f"[{v.get('rule_id')}] {v.get('message')}" for v in res["violations"]],
                })
        if lint_failures and not getattr(args, "allow_lint_violations", False):
            rel_dir = rel_display(target_dir)
            payload = {
                "status": "LINT_FAILED",
                "provider": provider,
                "lint_failures": lint_failures,
                "message": "Flow promptları guardrail lint'inden geçmiyor; iş paketi hazırlanmadı.",
                "fix_command": f"python3 skills/video-create-orchestrator/scripts/orchestrate.py lint --dir {rel_dir} --fix",
                "override_flag": "--allow-lint-violations",
            }
            if args.json:
                print(json.dumps(payload, indent=2, ensure_ascii=False))
            else:
                print("⛔ Flow promptları guardrail lint'inden geçmiyor; iş paketi hazırlanmadı:")
                for lf in lint_failures:
                    for v in lf["violations"]:
                        print(f"   • Part {lf['part_number']}: {v}")
                print(f"   Düzeltmek için: {payload['fix_command']} (veya promptları elle düzeltin)")
                print("   Bilerek devam etmek için: generate ... --allow-lint-violations")
            return 2
        if lint_failures and not args.json:
            print("⚠️ --allow-lint-violations: lint ihlali olan promptlarla iş paketi hazırlanıyor "
                  f"(Part {', '.join(str(lf['part_number']) for lf in lint_failures)}).")

        flow_cfg = gen_cfg.get("google_flow", {})
        model = args.model or flow_cfg.get("model") or DEFAULT_FLOW_MODEL
        target_url = getattr(args, "flow_url", None) or flow_cfg.get("url") or "https://flow.google.com"
        if getattr(args, "flow_url", None):
            gen_cfg.setdefault("google_flow", {})["url"] = target_url
            manifest["generation"] = gen_cfg
            save_json(manifest_path, manifest)
        job_packet = {
            "schema_version": "4.0",
            "status": "READY_FOR_BROWSER_AGENT",
            "provider": "google_flow_browser",
            "project_dir": str(target_dir),
            "target_url": target_url,
            "prefer_existing_project": True,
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
                f"1. Open {target_url} (reuse an open/ready Google Flow project when provided or already carrying @scene_ref / @Me — NEVER create unnecessary New projects; if redirected to accounts.google.com or CAPTCHA appears, PAUSE and ask the user to sign in / verify in the browser pane, then resume in the same tab).",
                "2. Keep using the open project if it already holds your reference images and start a 'New chat' in the right-hand Agent panel; only click 'New project' when starting a brand-new unrelated scene with no existing project (if a 'What's new' modal blocks interaction, reload the project page once).",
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


INGEST_LEDGER_NAME = "ingest_log.json"


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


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

    # Determine target slots. A part rejected by check-raw (file unchanged since) is an open slot again:
    # the regenerated clip replaces it and the rejected file is kept under rejected/.
    has_manifest_parts = bool(manifest.get("parts"))
    rejected_targets = [] if args.overwrite else [t for _, t, _ in rejected_raw_parts(target_dir, manifest)]
    expected_slots = []
    if has_manifest_parts:
        for part in manifest["parts"]:
            name = part.get("target_file", f"part{part['part_number']}.mp4")
            dst = target_dir / name
            if args.overwrite or not dst.exists() or dst in rejected_targets:
                expected_slots.append((part, dst))
        if not expected_slots:
            print("ℹ️ Tüm hedef parça yuvaları zaten dolu (üzerine yazmak için `--overwrite` kullanın).")
            return 0

    # Part-by-part Flow intake runs `ingest` once per downloaded clip against the same folder: a source
    # that was ingested before (ledger) or whose content already sits in a filled slot is never copied again.
    ledger_path = target_dir / INGEST_LEDGER_NAME
    ledger = load_json_safe(ledger_path)
    entries = [] if args.overwrite else [e for e in ledger.get("entries", []) if isinstance(e, dict)]
    known = [] if args.overwrite else sorted({
        *(target_dir / (part.get("target_file") or f"part{part['part_number']}.mp4") for part in manifest.get("parts", [])),
        *target_dir.glob("part*.mp4"),
    })
    known = [k for k in known if k.is_file()]
    hashes: dict = {}

    def sha(path: Path) -> str:
        if path not in hashes:
            hashes[path] = _sha256_file(path)
        return hashes[path]

    new_candidates, skipped = [], []
    for src in candidates:
        st = src.stat()
        seen = any(
            e.get("size") == st.st_size
            and (
                (e.get("source") == str(src) and e.get("mtime") == round(st.st_mtime, 3))
                or e.get("sha256") == sha(src)
            )
            for e in entries
        ) or any(
            k.stat().st_size == st.st_size and sha(k) == sha(src)
            for k in known + new_candidates
        )
        (skipped if seen else new_candidates).append(src)

    for src in skipped:
        print(f"ℹ️ Zaten içe aktarılmış, atlandı: {src.name}")
    if not new_candidates:
        if not has_manifest_parts:
            # Without a plan there is no "next part" to wait for: every found clip already sits in a slot.
            print("ℹ️ İçe aktarılacak yeni klip yok; bulunan dosyalar zaten partN yuvalarında (yuvalar dolu).")
            return 0
        print("❌ İçe aktarılacak yeni klip yok: bulunan dosyalar daha önce içe aktarılmış. "
              "Sıradaki parçayı indirdikten sonra tekrar çalıştır.")
        return 1

    if not has_manifest_parts:
        # Slots only for the new clips: rejected partN files first, then the next free partN numbers.
        expected_slots = [(None, t) for t in rejected_targets][:len(new_candidates)]
        idx = 1
        while len(expected_slots) < len(new_candidates):
            slot = target_dir / f"part{idx}.mp4"
            if args.overwrite or not slot.exists():
                expected_slots.append((None, slot))
            idx += 1

    if args.overwrite:
        overwritten = {str(dst) for _, dst in expected_slots[:len(new_candidates)]}
        entries = [e for e in ledger.get("entries", []) if isinstance(e, dict) and e.get("target") not in overwritten]

    ingested = []
    for src, (part_obj, dst) in zip(new_candidates, expected_slots):
        st = src.stat()
        entry = {
            "source": str(src),
            "size": st.st_size,
            "mtime": round(st.st_mtime, 3),
            "sha256": sha(src),
            "target": str(dst),
            "mode": "move" if args.move else "copy",
            "ingested_at": datetime.now().isoformat(timespec="seconds"),
        }
        if dst in rejected_targets and dst.exists():
            keep = target_dir / "rejected" / f"{dst.stem}_{datetime.now().strftime('%Y%m%d-%H%M%S')}{dst.suffix}"
            keep.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(dst), str(keep))
            print(f"🗂️ Reddedilen parça kenara alındı: {dst.name}  ➔  {rel_display(keep)}")
        if args.move:
            shutil.move(str(src), str(dst))
        else:
            shutil.copy2(str(src), str(dst))
        entries.append(entry)
        if part_obj is not None:
            part_obj["status"] = "generated"
            part_obj.pop("raw_check", None)
        ingested.append((src.name, dst.name))
        print(f"📥 İçe aktarıldı: {src.name}  ➔  {rel_display(dst)}")

    save_json(ledger_path, {"schema_version": 1, "entries": entries})
    if manifest:
        save_json(manifest_path, manifest)

    inspect_project_state(target_dir)

    if not args.skip_check:
        check_ns = argparse.Namespace(dir=str(target_dir), json=False, allow_missing_parts=True)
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


def _load_workspace_gemini_key() -> str:
    """Reads GEMINI_API_KEY from environment or WORKSPACE_ROOT/.env without logging secrets."""
    env_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if env_key:
        return env_key
    env_file = WORKSPACE_ROOT / ".env"
    if env_file.exists():
        for raw_line in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            if k.strip() == "GEMINI_API_KEY":
                return v.strip().strip('"').strip("'")
    return ""


def _build_verify_comparison_jpeg(ref_bgr, frames_with_ts) -> bytes:
    """Composes a 4-panel horizontal comparison sheet: [REFERENCE PHOTO | CLIP t=... frames]."""
    import cv2
    import numpy as np

    tw, th = 360, 640
    header_h = 34
    panels = [("REFERENCE PHOTO", ref_bgr)] + [(f"CLIP @ {ts:.2f}s", fr) for ts, fr in frames_with_ts[:3]]
    canvas = np.full((th + header_h, len(panels) * tw, 3), 18, dtype=np.uint8)
    for idx, (label, img_bgr) in enumerate(panels):
        x0 = idx * tw
        resized = cv2.resize(img_bgr, (tw, th), interpolation=cv2.INTER_AREA)
        canvas[header_h:, x0 : x0 + tw] = resized
        bg_col = (24, 110, 60) if idx == 0 else (35, 40, 48)
        cv2.rectangle(canvas, (x0, 0), (x0 + tw - 1, header_h - 1), bg_col, -1)
        cv2.putText(canvas, label, (x0 + 12, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2, cv2.LINE_AA)
    ok, buf = cv2.imencode(".jpg", canvas, [int(cv2.IMWRITE_JPEG_QUALITY), 90])
    if not ok:
        raise RuntimeError("Failed to encode verification comparison JPEG.")
    return buf.tobytes()


def _run_gemini_vision_hallucination_audit(
    ref_bgr,
    frames_with_ts,
    camera_lock: str = "flexible",
    model: str = "gemini-3.8-flash",
    timeout_s: int = 40,
) -> dict:
    """
    Directly compares generated video clip frames against the reference scene photo using Gemini Vision.
    Detects:
      1. Character / face / hairstyle / jawline drift (e.g., Flow @Me Avatar likeness overriding SceneRef).
      2. Hallucinated background props, shelves, monitors, mics, mirrored layout, or AI on-screen text.
      3. Clothing changes or excessive zoom/framing breaks.
    """
    api_key = _load_workspace_gemini_key()
    if not api_key:
        return {"enabled": False, "status": "SKIPPED_NO_API_KEY"}

    sheet_bytes = _build_verify_comparison_jpeg(ref_bgr, frames_with_ts)
    b64_img = base64.b64encode(sheet_bytes).decode("ascii")

    prompt = (
        "You are an ultra-strict Visual Continuity & Anti-Hallucination Film Inspector.\n"
        "The image shows 4 side-by-side panels:\n"
        "- Panel 1 (green header): REFERENCE PHOTO (the ground-truth person, hair, jawline, clothing, lighting, background).\n"
        "- Panels 2, 3, 4: Sampled frames from a newly AI-generated talking-head video clip.\n\n"
        "Compare Panels 2-4 strictly against Panel 1. Check ESPECIALLY for Avatar likeness bleed "
        "(did the video subtly replace the reference person's hair height/shape, hairline, eye shape, nose, jawline, "
        "or head width with a slightly different persona/avatar?), clothing changes, unrequested tight crop, "
        "invented background objects (shelves, speakers, mics, plants, frames, AI text), or flipped layout.\n"
        f"Camera policy: '{camera_lock}' ("
        + (
            "Deliberate camera-angle or shot-scale variations across parts (e.g., side/overhead vs front/closer framing) ARE WELCOME as viewer-attention pattern interrupts — mark verdict='PASS' and background_and_objects_match >= 72 as long as wall lighting polarity, existing room materials/items, and speaker face/hair/clothing match Panel 1 with ZERO hallucinated extra objects and ZERO horizontal wall mirror flip."
            if camera_lock == "flexible"
            else "Strict camera framing match required: flag noticeable camera angle or desk-orientation shifts."
        )
        + ")\n\n"
        "Be strictly objective and harsh: if the generated hair shape, hairline, or facial proportions visibly drift from Panel 1 "
        "(so a viewer could tell it's slightly a different face/haircut blend), set character_drift_detected=true, "
        "character_identity_match <= 74, and verdict='FAIL'.\n"
        "Also evaluate face-to-face delivery engagement across Panels 2-4: does the speaker show active lens gaze, subtle facial expression shifts, and animated hand/body movement rather than a stiff mannequin stare?\n\n"
        "Return ONLY valid JSON matching this schema:\n"
        "{\n"
        '  "verdict": "PASS" | "FAIL",\n'
        '  "character_identity_match": 0-100,\n'
        '  "hair_and_facial_structure_match": 0-100,\n'
        '  "clothing_match": 0-100,\n'
        '  "background_and_objects_match": 0-100,\n'
        '  "framing_consistency": 0-100,\n'
        '  "interactive_engagement_score": 0-100,\n'
        '  "expressive_delivery_detected": boolean,\n'
        '  "character_drift_detected": boolean,\n'
        '  "hallucinations_detected": ["short string items or empty"],\n'
        '  "diagnosis_tr": "1-2 concise sentences in Turkish explaining exact comparison findings"\n'
        "}"
    )

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {"text": prompt},
                    {"inline_data": {"mime_type": "image/jpeg", "data": b64_img}},
                ],
            }
        ],
        "generationConfig": {
            "temperature": 0.1,
            "responseMimeType": "application/json",
        },
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
        text = raw["candidates"][0]["content"]["parts"][0]["text"]
        parsed = json.loads(text)
        parsed["enabled"] = True
        parsed["model"] = model
        parsed["status"] = "ANALYZED"
        return parsed
    except Exception as exc:
        return {"enabled": True, "status": "ERROR", "error": str(exc)}


def _evaluate_flexible_angle_acceptance(
    *,
    camera_lock: str,
    is_flat_backdrop_ref: bool,
    ref_lr_luma_diff: float,
    avg_clip_lr_diff: float,
    avg_left_lab: float,
    avg_lr_lab: float,
    avg_bg_lab: float,
    avg_hsv_corr: float,
    avg_mirror_lab: float,
    avg_bottom_ssim: float,
    avg_bottom_flip_ssim: float,
    polarity_score: float,
    min_hsv_corr: float,
    min_char_score: float,
    gemini_vision: dict,
) -> tuple[bool, bool]:
    """
    Evaluates horizontal mirroring and hallucination-free camera-angle variation (#57).
    Returns `(layout_mirrored, angle_variation_accepted)`.
    """
    if is_flat_backdrop_ref:
        return False, False

    lr_lighting_reversed = bool(abs(ref_lr_luma_diff) >= 25.0 and (avg_clip_lr_diff * ref_lr_luma_diff < -150.0))
    mirror_lab_swapped = bool(avg_mirror_lab > avg_left_lab + 0.12 and avg_mirror_lab > 0.38)
    bottom_desk_flipped = bool(avg_bottom_flip_ssim > avg_bottom_ssim + 0.15 and avg_bottom_flip_ssim > 0.45)

    vision_analyzed = gemini_vision.get("status") == "ANALYZED"
    vis_hallucinations = [str(x).strip() for x in (gemini_vision.get("hallucinations_detected") or []) if str(x).strip()]
    vision_clean_for_angle = bool(
        vision_analyzed
        and str(gemini_vision.get("verdict", "")).upper() == "PASS"
        and not bool(gemini_vision.get("character_drift_detected", False))
        and len(vis_hallucinations) == 0
        and float(gemini_vision.get("character_identity_match", 0)) >= min_char_score
        and float(gemini_vision.get("background_and_objects_match", 0)) >= 70.0
    )
    walls_not_mirrored = bool(
        (not lr_lighting_reversed)
        and (not mirror_lab_swapped)
        and (abs(ref_lr_luma_diff) < 25.0 or polarity_score >= 0.70)
    )
    ignore_bottom_flip = bool(
        camera_lock == "flexible"
        and bottom_desk_flipped
        and (
            vision_clean_for_angle
            or (abs(ref_lr_luma_diff) >= 25.0 and walls_not_mirrored and avg_mirror_lab <= avg_left_lab)
        )
    )
    layout_mirrored = bool(
        lr_lighting_reversed
        or mirror_lab_swapped
        or (bottom_desk_flipped and not ignore_bottom_flip)
    )
    angle_variation_accepted = bool(
        camera_lock == "flexible"
        and not layout_mirrored
        and vision_clean_for_angle
        and walls_not_mirrored
        and avg_lr_lab >= 0.65
        and (bottom_desk_flipped or avg_bg_lab < 0.68 or avg_hsv_corr < min_hsv_corr or avg_bottom_ssim < 0.38)
    )
    return layout_mirrored, angle_variation_accepted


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
    clip_path = resolve_input_file(args.clip)
    ref_path = resolve_input_file(args.ref)
    if not clip_path.exists():
        print(f"❌ Klip bulunamadı: {clip_path}")
        return 1
    if not ref_path.exists():
        print(f"❌ Referans fotoğraf bulunamadı: {ref_path}")
        return 1

    # SEC-8: Gemini Vision uploads the reference photo and clip frames (a person's face) to Google.
    # `--vision on` without a likeness consent stops here; `auto` falls back to the local OpenCV checks.
    vision_mode = getattr(args, "vision", "auto") or "auto"
    consent_dir = resolve_target_dir(Path(args.dir).expanduser()) if getattr(args, "dir", None) else clip_path.parent
    vision_consent = None
    if vision_mode in ("auto", "on"):
        vision_consent = likeness_consent.check_consent(consent_dir, "vision_verify")
        if not vision_consent["valid"] and vision_mode == "on":
            payload = {
                "status": "NEEDS_USER_INPUT",
                "clip": str(clip_path),
                "reference": str(ref_path),
                "passed": False,
                "block_next_part": True,
                "missing_consent": "likeness_consent",
                "consent_scope": "vision_verify",
                "consent_status": vision_consent["status"],
                "consent_reason": vision_consent["reason_tr"],
                "consent_sentence": likeness_consent.consent_sentence("self"),
                "consent_command": _consent_command(consent_dir),
                "message": (
                    "`--vision on` referans fotoğrafı ve klip karelerini Gemini'ye yükler; önce kişilik hakkı onayı gerekir. "
                    "Onay yoksa `--vision off` ile yalnızca yerel OpenCV denetimi çalışır."
                ),
            }
            if getattr(args, "json", False):
                print(json.dumps(payload, indent=2, ensure_ascii=False))
            else:
                print(f"⚠️ {payload['message']}")
                print(f"   • Durum: {payload['consent_status']} — {payload['consent_reason']}")
                print(f"   • Kullanıcı açıkça kabul ederse: {payload['consent_command']}")
            return 2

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

    # Flat/minimalist studio backdrop detection: measure upper headroom & outer top corners (avoids shoulder overlap)
    upper_bg_mask = np.zeros((th, tw), dtype=bool)
    upper_bg_mask[: int(th * 0.22), :] = True
    upper_bg_mask[: int(th * 0.50), : int(tw * 0.16)] = True
    upper_bg_mask[: int(th * 0.50), int(tw * 0.84) :] = True
    ref_bg_lab_mean = ref_lab[upper_bg_mask].mean(axis=0)
    ref_bg_ab_mean = ref_bg_lab_mean[1:3]
    ref_bg_luma_std = float(ref_gray[upper_bg_mask].std())
    ref_bg_edge_density = float((ref_edges[upper_bg_mask] > 0).mean())
    is_flat_backdrop_ref = bool(ref_bg_luma_std < 12.0 and ref_bg_edge_density < 0.030)
    bg_delta_e_scores = []
    bg_ab_delta_e_scores = []
    clip_bg_edge_densities = []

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

        fr_up_lab_mean = fr_lab[upper_bg_mask].mean(axis=0)
        bg_delta_e_scores.append(float(np.linalg.norm(fr_up_lab_mean - ref_bg_lab_mean)))
        bg_ab_delta_e_scores.append(float(np.linalg.norm(fr_up_lab_mean[1:3] - ref_bg_ab_mean)))
        clip_bg_edge_densities.append(float((fr_edges[upper_bg_mask] > 0).mean()))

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

    avg_bg_delta_e = round(float(np.mean(bg_delta_e_scores)), 2)
    avg_bg_ab_delta_e = round(float(np.mean(bg_ab_delta_e_scores)), 2)
    avg_clip_edge_density = round(float(np.mean(clip_bg_edge_densities)), 4)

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

    if is_flat_backdrop_ref:
        # Solid/editorial backdrops: evaluate chroma consistency (ΔE_ab) + background edge emptiness
        chroma_sim = max(0.0, min(1.0, 1.0 - (avg_bg_ab_delta_e / 22.0)))
        luma_sim = max(0.0, min(1.0, 1.0 - (avg_bg_delta_e / 65.0)))
        edge_limit = max(0.045, ref_bg_edge_density * 2.5)
        edge_sim = 1.0 if avg_clip_edge_density <= edge_limit else max(0.0, 1.0 - avg_clip_edge_density * 8.0)
        bg_fidelity_score = round(100.0 * (0.45 * chroma_sim + 0.20 * luma_sim + 0.35 * edge_sim), 1)
    elif camera_lock == "strict":
        bg_fidelity_score = round(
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
        bg_fidelity_score = round(
            100.0 * (
                0.35 * max(0.0, min(1.0, avg_lr_lab))
                + 0.25 * max(0.0, min(1.0, avg_bg_lab))
                + 0.25 * max(0.0, min(1.0, avg_hsv_corr))
                + 0.15 * max(0.0, min(1.0, polarity_score))
            ),
            1,
        )

    # Direct Gemini Vision Multimodal Character & Hallucination Comparison (Ref Photo vs Clip Frames)
    vision_model = getattr(args, "vision_model", "gemini-3.8-flash") or "gemini-3.8-flash"
    min_char_score = float(getattr(args, "min_character", 70.0) or 70.0)
    gemini_vision = {"enabled": False, "status": "DISABLED"}
    if vision_mode in ("auto", "on"):
        if vision_consent is not None and not vision_consent["valid"]:
            gemini_vision = {
                "enabled": False,
                "status": "SKIPPED_NO_LIKENESS_CONSENT",
                "consent_status": vision_consent["status"],
                "reason_tr": "Kişilik hakkı onayı yok; Gemini'ye görüntü yüklenmedi, yalnızca yerel OpenCV denetimi çalıştı.",
            }
        else:
            gemini_vision = _run_gemini_vision_hallucination_audit(
                ref_bgr, frames, camera_lock=camera_lock, model=vision_model
            )

    fidelity_score = bg_fidelity_score
    if gemini_vision.get("status") == "ANALYZED":
        char_score = float(gemini_vision.get("character_identity_match", 100.0))
        vis_bg = float(gemini_vision.get("background_and_objects_match", 100.0))
        vis_cloth = float(gemini_vision.get("clothing_match", 100.0))
        fidelity_score = round(0.40 * bg_fidelity_score + 0.35 * char_score + 0.15 * vis_bg + 0.10 * vis_cloth, 1)

    root_causes = []
    remediations = []
    min_lr_lab = getattr(args, "min_lr_lab", 0.72)
    min_bottom_ssim = getattr(args, "min_bottom_ssim", 0.38)
    effective_min_fidelity = args.min_fidelity if args.min_fidelity is not None else (72.0 if camera_lock == "flexible" else 55.0)
    layout_mirrored, angle_variation_accepted = _evaluate_flexible_angle_acceptance(
        camera_lock=camera_lock,
        is_flat_backdrop_ref=is_flat_backdrop_ref,
        ref_lr_luma_diff=ref_lr_luma_diff,
        avg_clip_lr_diff=avg_clip_lr_diff,
        avg_left_lab=avg_left_lab,
        avg_lr_lab=avg_lr_lab,
        avg_bg_lab=avg_bg_lab,
        avg_hsv_corr=avg_hsv_corr,
        avg_mirror_lab=avg_mirror_lab,
        avg_bottom_ssim=avg_bottom_ssim,
        avg_bottom_flip_ssim=avg_bottom_flip_ssim,
        polarity_score=polarity_score,
        min_hsv_corr=args.min_hsv_corr,
        min_char_score=min_char_score,
        gemini_vision=gemini_vision,
    )

    if layout_mirrored:
        root_causes.append(
            f"LAYOUT_MIRRORED (mirror_lab={avg_mirror_lab} vs left_lab={avg_left_lab}, "
            f"L/R luma={avg_clip_lr_diff} vs ref={ref_lr_luma_diff:.1f}, bottom_flip={avg_bottom_flip_ssim} vs {avg_bottom_ssim}): "
            "Oda düzeni veya alt masa yatay olarak aynalanmış / duvar yönleri ters dönmüş."
        )
        remediations.append(
            "Prompta kesin non-mirrored düzen kilidi ekle (DO NOT flip or mirror) ve oda nesnelerini metinde tarif etme."
        )

    if is_flat_backdrop_ref:
        if avg_bg_ab_delta_e > 16.0 or avg_clip_edge_density > max(0.045, ref_bg_edge_density * 2.5):
            root_causes.append(
                f"ROOM_DETAILS_OR_ITEMS_DRIFT (flat_studio_chroma_de={avg_bg_ab_delta_e}, edge_density={avg_clip_edge_density}): "
                "Minimalist/düz stüdyo arka planına ekstra eşya/raf/mikrofon veya farklı duvar rengi halüsinasyonu karışmış!"
            )
            remediations.append(
                "Prompta 'plain matte studio background, ZERO props, shelves, microphones, or furniture' kilidini koru ve "
                "`@Me` avatarının arka planı ezmesine izin verme."
            )
    elif camera_lock == "strict":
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
            not angle_variation_accepted
            and (
                avg_lr_lab < min_lr_lab
                or avg_bg_lab < 0.68
                or avg_hsv_corr < args.min_hsv_corr
                or (abs(ref_lr_luma_diff) >= 25.0 and polarity_score < 0.65)
            )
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

    # Enforce Direct Gemini Vision Character Identity & Hallucination Gate
    if vision_mode == "on" and gemini_vision.get("status") in ("SKIPPED_NO_API_KEY", "ERROR"):
        root_causes.append(
            f"GEMINI_VISION_UNAVAILABLE ({gemini_vision.get('status')}): Direct Gemini comparison requested (--vision on) but failed: "
            f"{gemini_vision.get('error', 'GEMINI_API_KEY missing')}."
        )
        remediations.append("`.env` içinde geçerli `GEMINI_API_KEY` bulunduğunu ve ağ bağlantısını doğrula.")
    elif gemini_vision.get("status") == "ANALYZED":
        char_id = float(gemini_vision.get("character_identity_match", 0))
        vis_bg = float(gemini_vision.get("background_and_objects_match", 0))
        vis_verdict = str(gemini_vision.get("verdict", "PASS")).upper()
        drift_flag = bool(gemini_vision.get("character_drift_detected", False))
        diag = gemini_vision.get("diagnosis_tr", "")
        if drift_flag or char_id < min_char_score or vis_verdict == "FAIL":
            root_causes.append(
                f"CHARACTER_IDENTITY_DRIFT_OR_VISION_FAIL (verdict={vis_verdict}, char_match={char_id}, "
                f"bg_match={vis_bg}, drift={drift_flag}): {diag}"
            )
            remediations.extend([
                "Promptta `AUDIO VOICE CLONE ONLY — NEVER copy face, hairstyle, or head shape from @Me` kuralını güçlendir; karakterin saç hacmi ve yüz hatlarını `@<SahneRef>`'e kilitle.",
                "`@Me` avatarı referans yüzü bozmaya devam ederse klibi yalnızca `@<SahneRef>` ile görsel olarak üretip sesi Gemini 3.8 Flash TTS (`voiceover.py`) ile besle veya klibi yenile.",
            ])
        elif vis_bg < 65.0:
            root_causes.append(
                f"GEMINI_HALLUCINATION_DETECTED (bg_match={vis_bg} < 65, items={gemini_vision.get('hallucinations_detected', [])}): {diag}"
            )
            remediations.append("Referansta olmayan ekstra obje/ekipman/metin halüsinasyonu için promptu sadeleştir ve klibi yenile.")
        if gemini_vision.get("expressive_delivery_detected") is False and float(gemini_vision.get("interactive_engagement_score", 100)) < 45.0:
            remediations.append(
                "LOW_INTERACTIVE_ENGAGEMENT (#55): Konuşmacı yüz/el ifadesi donuk çıktı; diyaloga `:` es'i ve 2-vuruşlu göğüs hizası jest ekleyip klibi yenile."
            )

    if not info["has_audio"]:
        root_causes.append("MISSING_AUDIO: Klipte ses kanalı yok.")
        remediations.append("Flow ayarlarında 'Return silent videos' kapalı olduğundan emin ol.")

    clip_manifest = load_json_safe(clip_path.parent / "prompts.json")
    clip_config = load_json_safe(clip_path.parent / "video_config.json")
    is_real_cam_clip = (getattr(args, "source_mode", "auto") == "real_camera") or _is_real_camera_mode(clip_manifest, clip_config)
    if not is_real_cam_clip and not (5.8 <= info["duration"] <= 10.5):
        root_causes.append(f"DURATION_OUT_OF_RANGE: Klip süresi {info['duration']:.2f}s (hedef 5.8–10.5s).")
        remediations.append("Modelin 8-10s video modunda (Omni 1.2 Flash) çalıştığını doğrula.")
    elif is_real_cam_clip and info["duration"] < 3.0:
        root_causes.append(f"DURATION_TOO_SHORT: Gerçek kamera klibi çok kısa ({info['duration']:.2f}s).")
        remediations.append("Gerçek kamera klibinin kesintisiz konuşmayı içerdiğinden emin ol.")

    if vad_onset > 0.45:
        root_causes.append(f"EXCESSIVE_SPEECH_ONSET_LAG: Fiziksel konuşma {vad_onset:.2f}s'de başlıyor (>0.45s).")
        remediations.append("Promptta 'Start speaking immediately at 00:00.00 with zero delay' direktifini güçlendir veya Auto-VAD trim uygula.")

    effective_pass_floor = (
        args.min_fidelity
        if args.min_fidelity is not None
        else (68.0 if angle_variation_accepted else effective_min_fidelity)
    )
    passed = (len(root_causes) == 0) and (fidelity_score >= effective_pass_floor)
    if not passed and not root_causes:
        root_causes.append(f"LOW_FIDELITY_SCORE: Genel oda/karakter tutarlılık skoru {fidelity_score}/100 < {effective_pass_floor}.")
        remediations.append("Görsel kareyi referans fotoğrafla obje-obje ve yüz-yüz kıyasla; tek bir uydurulmuş eşya veya yüz kayması varsa parçayı yenile.")

    report = {
        "clip": str(clip_path),
        "reference": str(ref_path),
        "camera_lock": camera_lock,
        "backdrop_mode": "flat_editorial_studio" if is_flat_backdrop_ref else "multi_object_room",
        "camera_angle_policy": (
            "ANGLE_VARIATION_ACCEPTED (#57): Deliberate camera/desk angle variation accepted cleanly because room polarity holds and Gemini Vision detected ZERO hallucinations or character drift."
            if angle_variation_accepted
            else (
                "CAMERA_ANGLE_VARIATION_ALLOWED: Camera framing/angle may vary across parts, "
                "but background room details, furniture/items, non-mirrored layout, and reference character/clothing MUST strictly match."
                if camera_lock == "flexible"
                else "STRICT_CAMERA_LOCK: Exact pixel-aligned camera angle, room geometry, and desk placement enforced."
            )
        ),
        "passed": passed,
        "block_next_part": not passed,
        "fidelity_score": fidelity_score,
        "bg_fidelity_score": bg_fidelity_score,
        "min_fidelity": effective_pass_floor,
        "gemini_vision_audit": gemini_vision,
        "likeness_consent": {
            "scope": "vision_verify",
            "status": vision_consent["status"] if vision_consent else "NOT_REQUIRED_VISION_OFF",
            "path": vision_consent["path"] if vision_consent else None,
        },
        "metrics": {
            "bg_lab_corr": avg_bg_lab,
            "bg_delta_e": avg_bg_delta_e,
            "clip_bg_edge_density": avg_clip_edge_density,
            "left_lab_corr": avg_left_lab,
            "right_lab_corr": avg_right_lab,
            "avg_lr_lab": avg_lr_lab,
            "polarity_score": polarity_score,
            "mirror_lab_corr": avg_mirror_lab,
            "layout_mirrored": layout_mirrored,
            "angle_variation_accepted": angle_variation_accepted,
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
            "CHARACTER & FACE IDENTITY: Same hairline/hair volume, eyes, nose, jawline, mustache/goatee as SceneRef (zero @Me Avatar likeness bleed)?",
            "OBJECT-BY-OBJECT DIFF: List EVERY item visible in the clip background. Does ANY item appear that is NOT in the reference photo? If YES -> INSTANT REJECT!",
            "SHELF & WALL FIDELITY: Exact same background surfaces, wall color, and lighting?",
            "NON-MIRRORED LAYOUT & CLOTHING: Same shirt/collar/logo and ZERO AI-rendered on-screen text/captions?",
        ],
        "root_causes": root_causes,
        "remediations": remediations,
    }

    # Extract machine-readable error codes, persist per-part report, and record telemetry
    error_codes = []
    for rc_msg in root_causes:
        m_code = re.match(r"([A-Z0-9_]+)", str(rc_msg).strip())
        if m_code:
            error_codes.append(m_code.group(1))
    report["error_codes"] = error_codes

    try:
        save_json(clip_path.parent / f"verify_{clip_path.stem}.json", report)
    except Exception:
        pass

    record_run_event(
        "verify_part",
        project_dir=clip_path.parent,
        payload={
            "clip": clip_path.name,
            "camera_lock": camera_lock,
            "passed": passed,
            "fidelity_score": fidelity_score,
            "bg_fidelity_score": bg_fidelity_score,
            "vad_onset_s": vad_onset,
            "vision_status": gemini_vision.get("status"),
            "error_codes": error_codes,
        },
    )

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print("=" * 72)
        print(f"🔎 PART ODA/EŞYA/KARAKTER KAPISI ({camera_lock.upper()}): {clip_path.name} vs {ref_path.name}")
        print("=" * 72)
        print(f"• Sonuç                  : {'✅ GEÇTİ (Sonraki parçaya geçilebilir)' if passed else '⛔ ENGELLENDİ (Sonraki parçaya GEÇME!)'}")
        print(f"• Bileşik Tutarlılık     : {fidelity_score}/100 (ArkaPlan={bg_fidelity_score}, Eşik>={effective_min_fidelity})")
        if is_flat_backdrop_ref:
            print(f"• Düz Stüdyo Fonu        : ΔE={avg_bg_delta_e} | KenarYoğunluğu={avg_clip_edge_density}")
        else:
            print(f"• Oda LAB / HSV / Polar. : L/R_LAB={avg_lr_lab} | BG_LAB={avg_bg_lab} | HSV={avg_hsv_corr} | Polarite={polarity_score} | Aynalama={layout_mirrored}")
        if gemini_vision.get("status") == "ANALYZED":
            eng_txt = (
                f" | Etkileşim={gemini_vision.get('interactive_engagement_score')}/100"
                if gemini_vision.get("interactive_engagement_score") is not None
                else ""
            )
            print(
                f"• Gemini Vision ({gemini_vision.get('model')}): Verdict={gemini_vision.get('verdict')} | "
                f"Karakter={gemini_vision.get('character_identity_match')}/100 | "
                f"Kıyafet={gemini_vision.get('clothing_match')}/100 | "
                f"Oda={gemini_vision.get('background_and_objects_match')}/100{eng_txt} | "
                f"Drift={gemini_vision.get('character_drift_detected')}"
            )
            if gemini_vision.get("diagnosis_tr"):
                print(f"  ↳ Tanı                 : {gemini_vision['diagnosis_tr']}")
        else:
            print(f"• Gemini Vision          : {gemini_vision.get('status')}")
        print(f"• Süre / Fiziksel VAD    : {info['duration']:.2f}s | Konuşma başlangıcı: {vad_onset:.3f}s")
        if root_causes:
            print("\n⚠️ TESPİT EDİLEN KÖK NEDENLER:")
            for rc in root_causes:
                print(f"   - {rc}")
            print("\n🛠️ OTOMATİK DÜZELTME ÖNERİLERİ (Yeniden Üretim Öncesi):")
            for rem in remediations:
                print(f"   - {rem}")
        print("=" * 72)

    return 0 if passed else 2


def raw_clip_issues(info: Optional[dict], is_real_camera: bool):
    """Problems (Turkish) and non-blocking warnings for one raw clip's ffprobe info.

    Orientation uses the display size: a phone clip stored as landscape-coded frames plus a 90/270 degree
    display rotation is vertical."""
    if not info:
        return ["Dosya okunamadı (ffprobe başarısız; bozuk veya yarım inmiş olabilir)."], []
    issues, warnings = [], []
    w = info.get("display_width", info["width"])
    h = info.get("display_height", info["height"])
    dur = info["duration"]
    if not w or not h:
        issues.append("Video akışı yok.")
    elif h <= w:
        rot = f", döndürme {info.get('rotation')}°" if info.get("rotation") else ""
        issues.append(
            f"Dikey değil ({w}x{h}{rot}); Reels için 9:16 dikey klip gerekir "
            "(Flow'da 9:16 seçip yeniden üret). Yatay klip kurguda siyah bantlı kalır."
        )
    if not info["has_audio"]:
        issues.append("Ses kanalı yok; klibi sesli üret/indir (sessiz klip konuşma kurgusunu bozar).")
    if is_real_camera:
        if dur < 5.0:
            warnings.append(f"Süre {dur:.1f}s; gerçek kamera çekimi için çok kısa (en az 5s).")
    elif not (5.8 <= dur <= 10.5):
        warnings.append(f"Süre {dur:.1f}s; hedef 8-10s (kurgu motoru yine de işleyebilir).")
    return issues, warnings


def _raw_check_item(path: Path, role: str, is_real_camera: bool) -> dict:
    """One check-raw row. Only role "part" (a planned A-roll part) can block; camera footage gets warnings,
    a screen recording and any other file in the folder are reported as info."""
    info = probe_file(path)
    issues, warnings = raw_clip_issues(info, is_real_camera and role == "camera")
    duration_ok = not warnings
    notes = []
    if role == "camera":
        warnings = issues + warnings
        issues = []
    elif role == "screen_source":
        notes = ["Ekran kaydı (framing.screen_source); dikey/ses kontrolü uygulanmaz."]
        if not info:
            warnings = issues
        issues = []
    elif role == "extra":
        notes = ["Planlanan bir parça değil; yalnızca bilgi amaçlı denetlendi."] + issues + warnings
        issues, warnings = [], []
    item = {"file": path.name, "role": role, "blocking": role == "part", "ok": not issues,
            "issues": issues, "warnings": warnings, "notes": notes}
    if not info:
        item["error"] = "ffprobe_failed"
        return item
    w = info.get("display_width", info["width"])
    h = info.get("display_height", info["height"])
    item.update({
        "duration": round(info["duration"], 2),
        "width": w,
        "height": h,
        "rotation": info.get("rotation", 0),
        "has_audio": info["has_audio"],
        "is_vertical": bool(w and h > w),
        "is_duration_ok": duration_ok,
    })
    return item


def cmd_check_raw(args):
    """Verifies the raw parts before assembly.

    Only planned parts (the manifest's part targets, or partN.mp4 files without a manifest) can block (exit 2):
    not 9:16 vertical after display rotation, no audio stream, unreadable, or missing. Duration outside 8-10s is
    a warning. Real camera footage (raw_talk.*) only gets warnings; the screen recording and other files are info."""
    target_dir = resolve_target_dir(args.dir)
    disp_target = rel_display(target_dir)

    if not target_dir.exists():
        print(f"❌ Klasör bulunamadı: {target_dir}")
        return 1

    mp4_files = list_raw_clips(target_dir)
    if not mp4_files:
        print(f"❌ Klasörde hiç ham video (.mp4/.mov) bulunamadı: {disp_target}")
        return 1

    manifest_path = target_dir / "prompts.json"
    manifest = load_json_safe(manifest_path) if manifest_path.exists() else {}
    config = load_json_safe(target_dir / "video_config.json")
    is_real_camera = _is_real_camera_mode(manifest, config)
    planned = set(planned_part_names(target_dir, manifest, is_real_camera))

    report_items = []
    for f in mp4_files:
        role = "part" if f.name in planned else ("camera" if is_real_camera else "extra")
        report_items.append(_raw_check_item(f, role, is_real_camera))
    screen_source = screen_source_name(config)
    if screen_source and (target_dir / screen_source).is_file():
        report_items.append(_raw_check_item(target_dir / screen_source, "screen_source", is_real_camera))
    total_duration = sum(it.get("duration", 0.0) for it in report_items if it["role"] != "screen_source")

    # Persist the verdict of each planned part. A failing clip is marked "rejected" together with the file's
    # size/mtime, so `next` asks for a regeneration until the clip is replaced (manifest, else raw_check.json).
    part_items = {it["file"]: it for it in report_items if it["role"] == "part"}
    verdicts = {
        name: {"ok": it["ok"], "issues": it["issues"], **_raw_clip_fingerprint(target_dir / name)}
        for name, it in part_items.items()
    }
    if manifest.get("parts"):
        for part in manifest["parts"]:
            tf = part.get("target_file", f"part{part['part_number']}.mp4")
            if tf in verdicts:
                part["status"] = "verified" if verdicts[tf]["ok"] else "rejected"
                part["raw_check"] = verdicts[tf]
        save_json(manifest_path, manifest)
    elif verdicts or (target_dir / RAW_CHECK_LOG_NAME).exists():
        save_json(target_dir / RAW_CHECK_LOG_NAME, {"schema_version": 1, "parts": verdicts})

    state = inspect_project_state(target_dir)
    # Same rule as `run`: a planned part may be missing only when a HyperFrames composition carries the video.
    missing_parts = [] if state.get("has_hyperframes_composition") else list(state.get("missing_parts") or [])
    if is_real_camera:
        missing_parts = []
    clips_ok = all(it["ok"] for it in report_items)
    all_passed = clips_ok and not missing_parts
    rejected = [it["file"] for it in report_items if not it["ok"]]
    # `ingest` checks one Flow clip per turn: parts still to come are pending there, not a failure.
    pending_ok = bool(getattr(args, "allow_missing_parts", False))
    passed_rc = 0 if (all_passed or (pending_ok and clips_ok)) else 2
    fix_command = state.get("next_command") if rejected else ""

    if getattr(args, "json", False):
        print(json.dumps({
            "project_dir": disp_target,
            "source_mode": "real_camera" if is_real_camera else "ai_clips",
            "all_passed": all_passed,
            "has_warnings": any(it["warnings"] for it in report_items),
            "total_duration": round(total_duration, 2),
            "planned_parts": sorted(planned),
            "missing_parts": missing_parts,
            "rejected_parts": rejected,
            "fix_command": fix_command,
            "clips": report_items,
        }, indent=2, ensure_ascii=False))
        return passed_rc

    print(f"\n🔍 [Aşama 2/3] Ham Video Parçaları Doğrulanıyor: {disp_target}")
    print(f"Bulunan dosya sayısı: {len(mp4_files)} | Mod: {'real_camera (Tek Çekim/Uzun Kamera)' if is_real_camera else 'ai_clips (Omni 8-10s)'}")
    print("-" * 78)
    hdr_col = "Tek Çekim / Kamera" if is_real_camera else "Omni 1.2 / 8-10s"
    print(f"{'Dosya':<16} | {'Süre (sn)':<10} | {'Çözünürlük':<12} | {'Ses':<8} | {hdr_col}")
    print("-" * 78)
    for it in report_items:
        if it.get("error"):
            status = "❌ HATA (ffprobe okunamadı)" if it["blocking"] else "ℹ️ BİLGİ (ffprobe okunamadı)"
            print(f"{it['file']:<16} | {'-':<10} | {'-':<12} | {'-':<8} | {status}")
            continue
        dim = f"{it['width']}x{it['height']}"
        has_audio = "Var" if it["has_audio"] else "YOK"
        if not it["ok"]:
            dur_status = "❌ UYGUN DEĞİL"
        elif it["role"] in ("extra", "screen_source"):
            dur_status = "ℹ️ BİLGİ (ekran kaydı)" if it["role"] == "screen_source" else "ℹ️ BİLGİ (planlı parça değil)"
        elif is_real_camera:
            dur_status = "🟢 UYGUN (Gerçek Kamera)" if not it["warnings"] else "⚠️ UYARI (Gerçek Kamera)"
        else:
            dur_status = "🟢 UYGUN" if it["is_duration_ok"] else f"⚠️ {it['duration']:.1f}s (hedef 8-10s)"
        print(f"{it['file']:<16} | {it['duration']:<10.2f} | {dim:<12} | {has_audio:<8} | {dur_status}")
    for name in missing_parts:
        print(f"{name:<16} | {'-':<10} | {'-':<12} | {'-':<8} | {'⏳ BEKLENİYOR' if pending_ok else '❌ EKSİK'}")
    print("-" * 78)
    print(f"Toplam Süre: {total_duration:.2f} saniye (Tahmini kurgu sonrası: {total_duration * 0.95:.1f}s)")

    if (target_dir / "icon.png").exists():
        print("✅ Uygulama logosu mevcut (icon.png).")
    else:
        print("ℹ️ icon.png bulunamadı (kurgu motoru dinamik rozet veya logosuz mod kullanacak).")

    for it in report_items:
        for warning in it["warnings"]:
            print(f"   ⚠️ {it['file']}: {warning}")
        for note in it["notes"]:
            print(f"   ℹ️ {it['file']}: {note}")

    if all_passed:
        ok_msg = "TÜM KAMERA KLİPLERİ HAZIR VE DOĞRULANDI!" if is_real_camera else "TÜM PARÇALAR OMNİ 1.2 FLASH / VEO KISITLARINI KARŞILIYOR!"
        print(f"\n🎉 {ok_msg}")
        print(f"👉 Sonraki Adım: python3 skills/video-create-orchestrator/scripts/orchestrate.py run --dir {disp_target}")
        return 0

    if pending_ok and clips_ok:
        print(f"\n✅ İçe aktarılan parçalar uygun. Bekleyen parçalar: {', '.join(missing_parts)}")
        print("👉 Sıradaki parçayı Flow'da üretip indirdikten sonra aynı `ingest` komutunu tekrar çalıştır.")
        return 0

    print("\n⛔ HAM PARÇA KONTROLÜ BAŞARISIZ — bu parçalarla kurgu başlatılmaz:")
    for it in report_items:
        for issue in it["issues"]:
            print(f"   ❌ {it['file']}: {issue}")
    for name in missing_parts:
        print(f"   ❌ {name}: Planlanan parça eksik; Flow'da üretip `ingest` ile içe aktar.")
    if rejected:
        print(
            f"👉 Reddedilen parçaları ({', '.join(rejected)}) Flow'da yeniden üret, indir ve `ingest` ile içe aktar; "
            "ingest reddedilen dosyayı rejected/ klasörüne taşıyıp yerine yenisini koyar."
        )
        if fix_command:
            print(f"   {fix_command}")
    else:
        print(f"👉 Eksik parçaları üretip `ingest` ile içe aktar: {state.get('next_command') or ''}".rstrip())
    return 2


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
    eval_out_dir = Path("/tmp/virality_eval") / f"{video_path.stem}_{int(time.time())}"
    target_dir = resolve_target_dir(args.dir) if getattr(args, "dir", None) else video_path.parent
    cmd = [sys.executable, str(VIRALITY_SCRIPT), str(video_path), "--output-dir", str(eval_out_dir)]
    script_arg = getattr(args, "script", None)
    if script_arg:
        sp = Path(script_arg)
        cmd.extend(["--script", str(sp.resolve()) if sp.exists() else str(script_arg)])
    else:
        auto_script = discover_project_script(target_dir, video_path)
        if auto_script:
            cmd.extend(["--script", str(auto_script.resolve())])
    if getattr(args, "weights", None):
        cmd.extend(["--weights", str(args.weights)])
    if args.json:
        cmd.append("--json")

    code, stdout, stderr = run_cmd(cmd)
    if code != 0:
        print(f"❌ Denetim hatası: {stderr or stdout}")
        return 1

    score, parsed = parse_virality_score(stdout)
    deep_report_path = eval_out_dir / "virality_deep_report.json"
    deep_data = load_json_safe(deep_report_path)
    if deep_data:
        parsed = deep_data
        if score is None:
            score = deep_data.get("virality_evaluation", {}).get("composite_virality_score")

    min_s = getattr(args, "min_score", 90)
    passed_gate = bool(score is not None and score >= min_s)
    diagnostics = extract_audit_diagnostic_codes(parsed, min_score=min_s)
    diag_codes = [d["code"] for d in diagnostics]

    edit_style_str = ""
    if getattr(args, "dir", None):
        target_dir.mkdir(parents=True, exist_ok=True)
        inferred_style, _ = infer_project_edit_style(
            target_dir,
            load_json_safe(target_dir / "prompts.json"),
            load_json_safe(target_dir / "video_config.json"),
        )
        edit_style_str = inferred_style
        save_json(target_dir / "virality_report.json", {
            "audited_at": datetime.now().isoformat(timespec="seconds"),
            "video_file": rel_display(video_path),
            "composite_score": score,
            "min_virality_score": min_s,
            "passed": passed_gate,
            "diagnostic_codes": diagnostics,
            "details": parsed,
        })
        inspect_project_state(target_dir, min_virality_score=min_s)

    record_run_event(
        "audit",
        project_dir=target_dir,
        payload={
            "video_file": video_path.name,
            "edit_style": edit_style_str,
            "composite_score": score,
            "min_virality_score": min_s,
            "passed": passed_gate,
            "error_codes": diag_codes,
        },
    )

    print(stdout)
    if score is not None and not args.json:
        if passed_gate:
            print(f"🏆 VİRALLİK KAPISI GEÇİLDİ: {score}/100 (>= {min_s})")
        else:
            print(f"⚠️ VİRALLİK KAPISI ALTINDA: {score}/100 (Hedef: >= {min_s}) — teşhisler: {', '.join(diag_codes) or 'yok'}")
    return 0


def _render_hyperframes_and_finalize(
    target_dir: Path,
    comp_dir: Path,
    out_mp4: Path,
    style_crf: int,
    enable_de_ai: bool,
    render_flags: list = None,
    enable_de_ai_noise: bool = True,
) -> int:
    """Renders a HyperFrames composition (faceless_motion, hybrid_talking_head_motion, or threejs_diorama) with disk/GPU flags and De-AI sterilization."""
    try:
        free_gb = shutil.disk_usage(str(VIDEO_EDIT_DIR)).free / (1024 ** 3)
    except Exception:
        free_gb = 20.0

    raw_mp4 = out_mp4 if not enable_de_ai else target_dir / f"{out_mp4.stem}_raw.mp4"
    cmd = ["npx", "hyperframes", "render", str(comp_dir), "--fps", "30", "--quality", "high", "--output", str(raw_mp4)]
    for fl in (render_flags or []):
        if fl and fl not in cmd:
            cmd.insert(3, str(fl))
    if free_gb < 10.0:
        cmd.insert(3, "--low-memory-mode")
        print(f"💾 Düşük disk ({free_gb:.1f} GB < 10 GB) algılandı — `--low-memory-mode` otomatik eklendi.")

    print(f"🎞️ [Aşama 4] HyperFrames Render Başlatılıyor ({rel_display(comp_dir)}): {' '.join(cmd)}")
    code, stdout, stderr = run_cmd(cmd, cwd=str(VIDEO_EDIT_DIR))
    if stdout:
        print(stdout)
    if code != 0:
        print(f"❌ HyperFrames render hatası: {stderr}")
        return 1

    if enable_de_ai:
        if str(VIDEO_EDIT_DIR) not in sys.path:
            sys.path.insert(0, str(VIDEO_EDIT_DIR))
        from core.post_processor import MasterPostProcessor, MediaType
        MasterPostProcessor.finalize(
            rendered_video=raw_mp4,
            output_video=out_mp4,
            media_type=MediaType.SYNTHETIC_AI,
            enable_de_ai=True,
            enable_noise=bool(enable_de_ai_noise),
            enable_audio_filter=True,
            verify=True,
            preset="medium",
            crf=int(style_crf or 19),
            cleanup_intermediates=[raw_mp4],
        )
    return 0


def cmd_assemble(args):
    """Multi-format assembly: UniversalViralEngine v6.5 (talking_head_hud / talking_head_pip) OR HyperFrames (faceless_motion / hybrid_talking_head_motion / threejs_diorama)."""
    input_video = getattr(args, "input_video", None)
    target_dir_arg = getattr(args, "dir", None)
    engine = getattr(args, "engine", "auto")
    req_edit_style = getattr(args, "edit_style", "auto")

    target_dir = resolve_target_dir(target_dir_arg) if target_dir_arg else None
    manifest = load_json_safe(target_dir / "prompts.json") if target_dir else {}
    config = load_json_safe(target_dir / "video_config.json") if target_dir else {}

    if req_edit_style and req_edit_style != "auto":
        edit_style = normalize_edit_style(req_edit_style)
        edit_profile = get_edit_style_profile(edit_style)
    else:
        edit_style, edit_profile = infer_project_edit_style(target_dir, manifest, config)

    audio_warning = audio_library_warning(audio_library_status())
    if audio_warning:
        print(f"⚠️ {audio_warning['message']}\n   👉 {audio_warning['fix_command']}")

    comp_dir = find_hyperframes_comp_dir(target_dir)
    if engine == "auto":
        if comp_dir is not None:
            engine = "hybrid" if (target_dir and list_raw_clips(target_dir)) else "hyperframes"
        else:
            engine = manifest.get("editing", {}).get("recommended_engine") or edit_profile.get("engine", "viral_engine")

    if engine in ("hyperframes", "hybrid"):
        if not target_dir or not target_dir.exists():
            print("❌ HyperFrames / Hibrit render için geçerli bir `--dir` proje klasörü gereklidir.")
            return 1
        if comp_dir is None:
            visual_preset = _project_visual_preset(manifest, config)
            if (engine == "hybrid" or edit_style == "hybrid_talking_head_motion") and visual_preset == "split_graphic_talking_head":
                print(
                    f"⚠️ `{rel_display(target_dir)}` içinde `split_graphic_talking_head` HyperFrames kompozisyonu (`index.html` veya `composition/index.html`) bulunamadı.\n"
                    "   Split-Graphic Hazırlık Checklist:\n"
                    "   (1) Başlangıç bloğu olarak `video-edit/motion/blocks/story-arc-chart/story-arc-chart.html` şablonunu projenin `composition/index.html` içine kopyalayıp özelleştirin,\n"
                    "   (2) Üst ~%68 karanlık grafik tuvalini, orta 1-2 kelimelik merkez altyazıyı ve alt `64,1320,952x520` (border-radius: 28px) konuşmacı kutusunu (veya tam ekran konuşmacı kesmelerini) bağlayın,\n"
                    "   (3) Gerçek kamera (`raw_talk.mp4`) varsa `/talking-head-recut` ile dead-air temizleyip yeniden deneyin."
                )
            elif engine == "hybrid" or edit_style == "hybrid_talking_head_motion":
                print(
                    f"⚠️ `{rel_display(target_dir)}` içinde `hybrid_talking_head_motion` HyperFrames kompozisyonu (`index.html` veya `composition/index.html`) bulunamadı.\n"
                    "   Hibrit Checklist: (1) part*.mp4 kliplerini ~0.167s pre-roll budayıp `-g 30 -keyint_min 30` ile `composition/assets/aroll_stitched.mp4` birleştirin,\n"
                    "   (2) Layer 1 (`#aroll-stage`: tam `floor((D - 1/30)*30)/30` kapanış, `#loop-frame0-img` yok) + Layer 2 (`#aroll-overlays`) + Layer 3 (`#broll-world`: `#FAF6EC` `*_diecut.png`) kurgulayın,\n"
                    "   (3) Jump-cut flash yerine `z:44-45` senkron el değiştirme geçişleri + `65ms` `#beat-glaze` kullanın ve tekrar çalıştırın."
                )
            elif edit_profile.get("scaffold_hint"):
                print(
                    f"⚠️ `{rel_display(target_dir)}` içinde henüz `{edit_style}` HyperFrames kompozisyonu (`index.html` veya `composition/index.html`) yok.\n"
                    f"   Kurulum ipucu: {edit_profile['scaffold_hint']}"
                )
            else:
                print(
                    f"⚠️ `{rel_display(target_dir)}` içinde henüz HyperFrames kompozisyonu (`index.html` veya `composition/index.html`) yok.\n"
                    "   `faceless_motion` için `video-edit/tools/voiceover.py` (hazır Google AI Studio sesi ör. `--voice-id puck` / `kore` / `tr-tr-tutor-1` "
                    "veya opsiyonel `voice_...` klon) ile dış ses + 6 sahneli Tactile Paper-Cut kompozisyonu oluşturun."
                )
            return 2

        out_mp4 = (
            Path(args.output)
            if getattr(args, "output", None)
            else (target_dir / default_output_filename(target_dir, config, manifest))
        )
        cfg_style = config.get("style") if isinstance(config.get("style"), dict) else {}
        cfg_crf = cfg_style.get("crf")
        style_crf = int(
            cfg_crf
            if cfg_crf is not None
            else (19 if engine == "hyperframes" else edit_profile.get("default_crf", 19))
        )
        rc = _render_hyperframes_and_finalize(
            target_dir=target_dir,
            comp_dir=comp_dir,
            out_mp4=out_mp4,
            style_crf=style_crf,
            enable_de_ai=not getattr(args, "no_de_ai", False),
            render_flags=list(edit_profile.get("render_flags") or []),
            enable_de_ai_noise=bool(edit_profile.get("de_ai_noise_default", True)),
        )
        if rc != 0:
            return rc
        inspect_project_state(target_dir)
        print(f"\n✅ {edit_style} (`{engine}`) çıktısı hazır: {rel_display(out_mp4)}")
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
    elif target_dir:
        cmd.extend(["--output", str((target_dir / default_output_filename(target_dir, config, manifest)).resolve())])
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
    """One-command autonomous post-clip lifecycle: optional ingest -> check-raw -> assemble -> audit -> closed-loop auto-refine."""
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

    aroll_required = state.get("aroll_clips_required", True)
    if aroll_required and (state["missing_parts"] or not state["present_parts"]) and not state.get("has_hyperframes_composition"):
        print(f"⚠️ Eksik ham video parçaları var: {state['missing_parts'] or 'hiç klip yok'}")
        print(f"👉 Önce Aşama 2 üretimini çalıştırın:\n   {state['next_command']}")
        return 2

    # 1. check-raw (only when raw camera/AI parts exist and are required)
    if aroll_required and state["present_parts"]:
        rc = cmd_check_raw(argparse.Namespace(dir=str(target_dir), json=False))
        if rc != 0:
            print("⛔ Otonom koşu durduruldu: ham parça kontrolü geçmedi, kurgu başlatılmadı.")
            return rc

    # 2. assemble
    assemble_ns = argparse.Namespace(
        dir=str(target_dir),
        input_video=None,
        config=None,
        engine=args.engine,
        edit_style=getattr(args, "edit_style", "auto"),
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

    resolved_script = getattr(args, "script", None)
    if not resolved_script:
        auto_script = discover_project_script(target_dir, rendered)
        if auto_script:
            resolved_script = str(auto_script)

    audit_ns = argparse.Namespace(
        video=str(rendered),
        file=None,
        dir=str(target_dir),
        script=resolved_script,
        weights=getattr(args, "weights", "auto"),
        min_score=args.min_score,
        json=False,
    )
    audit_rc = cmd_audit(audit_ns)
    if audit_rc != 0:
        return audit_rc

    # 4. Closed-Loop Deterministic Auto-Refine (when score < min_score)
    max_rounds = int(getattr(args, "max_refine_rounds", 2) or 0)
    if max_rounds <= 0:
        return 0

    comp_dir = find_hyperframes_comp_dir(target_dir)
    non_rendered_raw = [
        c for c in list_raw_clips(target_dir)
        if not rendered or c.resolve() != rendered.resolve()
    ]
    is_hyperframes_only = (
        comp_dir is not None
        and (
            assemble_ns.engine == "hyperframes"
            or not aroll_required
            or (assemble_ns.engine == "auto" and not non_rendered_raw)
        )
    )

    applied_action_history = set()
    refinement_history = []
    for round_idx in range(1, max_rounds + 1):
        vrep = load_json_safe(target_dir / "virality_report.json")
        prev_score = vrep.get("composite_score")
        if prev_score is None or prev_score >= args.min_score:
            break

        diagnostics = vrep.get("diagnostic_codes") or extract_audit_diagnostic_codes(vrep, min_score=args.min_score)
        fixable = [d for d in diagnostics if d.get("auto_fixable")]
        round_actions = []
        skipped_actions = []
        not_applicable_actions = []

        cfg_path = target_dir / "video_config.json"
        cfg_data = load_json_safe(cfg_path)
        cfg_dirty = False

        for diag in fixable:
            act = diag.get("action")
            if act not in AUTO_REFINE_REMEDIES or act in applied_action_history:
                continue
            skip = auto_refine_skip_reason(
                act, diag, cfg_data,
                tighten_gaps_flag=bool(assemble_ns.tighten_gaps),
                no_de_ai=bool(getattr(assemble_ns, "no_de_ai", False)),
                hyperframes_only=is_hyperframes_only,
            )
            if skip is not None:
                # Re-rendering with a remedy whose effect is already in force only repeats the same render.
                kind, reason = skip
                applied_action_history.add(act)
                (skipped_actions if kind == "in_effect" else not_applicable_actions).append(act)
                print(f"ℹ️ [Auto-Refine Tur {round_idx}] {act} atlandı: {reason}; yeniden render skoru değiştirmez.")
                continue
            if act == "trim_leading_dead_air":
                onset_val = float(diag.get("value") or 0.0)
                p1_clip = target_dir / "part1.mp4"
                trim_res = None
                if p1_clip.exists():
                    trim_res = trim_leading_dead_air(p1_clip, onset_val, fps=30, backup=True)
                    trim_label = "trim_leading_dead_air({sec}s)"
                else:
                    hf_audio = discover_hyperframes_master_audio(target_dir)
                    if hf_audio is not None:
                        trim_res = trim_leading_dead_air_audio(hf_audio, onset_val, fps=30, backup=True)
                        trim_label = f"trim_leading_dead_air_audio({hf_audio.name}:{{sec}}s)"
                applied_action_history.add(act)
                if trim_res and trim_res.get("trimmed"):
                    round_actions.append(trim_label.format(sec=trim_res["trimmed_sec"]))
                else:
                    reason = (trim_res or {}).get("reason", "part1.mp4 veya ana ses dosyası bulunamadı")
                    kind_list = skipped_actions if reason == "onset_already_clean" else not_applicable_actions
                    kind_list.append(act)
                    print(f"ℹ️ [Auto-Refine Tur {round_idx}] {act} atlandı: {reason}.")
            elif act == "enable_tighten_gaps":
                assemble_ns.tighten_gaps = True
                if cfg_data:
                    cfg_data["tighten_gaps"] = True
                    cfg_data["silence_gap_threshold_ms"] = 360
                    cfg_dirty = True
                applied_action_history.add(act)
                round_actions.append("enable_tighten_gaps(360ms)")
            elif act == "enforce_ebur128":
                assemble_ns.no_de_ai = False
                if cfg_data:
                    cfg_data.setdefault("audio", {})["target_lufs"] = EBU_R128_TARGET_LUFS
                    cfg_data.setdefault("audio", {})["true_peak"] = EBU_R128_TRUE_PEAK
                    cfg_dirty = True
                applied_action_history.add(act)
                round_actions.append("enforce_ebur128(-14LUFS)")

        if not round_actions:
            no_effective_remedy = bool(skipped_actions or not_applicable_actions)
            record_run_event(
                "auto_refine",
                project_dir=target_dir,
                payload={
                    "round": round_idx,
                    "before_score": prev_score,
                    "after_score": prev_score,
                    "applied_actions": [],
                    "improved": False,
                    "passed_after": False,
                    "status": "manual_review_required",
                    "error_codes": [d["code"] for d in diagnostics],
                    "skipped_actions_already_in_effect": skipped_actions,
                    "skipped_actions_not_applicable": not_applicable_actions,
                },
            )
            if no_effective_remedy:
                print(
                    f"🛑 [Auto-Refine Tur {round_idx}] Etkili otomatik düzeltme kalmadı "
                    f"(zaten etkin: {', '.join(skipped_actions) or 'yok'}; uygulanamaz: {', '.join(not_applicable_actions) or 'yok'}); "
                    "döngü yeniden render yapmadan durduruldu. virality_report.json teşhislerini elle inceleyin."
                )
            else:
                print(f"ℹ️ [Auto-Refine Tur {round_idx}] Kalan sorunlar deterministik otomatik düzeltme dışı ({', '.join(d['code'] for d in diagnostics) or 'yok'}).")
            break

        if cfg_dirty and cfg_data:
            save_json(cfg_path, cfg_data)

        print(f"\n🔁 [Auto-Refine Tur {round_idx}/{max_rounds}] Skor {prev_score} < {args.min_score} — uygulanan kalkanlar: {', '.join(round_actions)}")
        rc_re = cmd_assemble(assemble_ns)
        if rc_re != 0:
            return rc_re

        rendered = find_rendered_output(target_dir) or rendered
        audit_ns.video = str(rendered)
        rc_au = cmd_audit(audit_ns)
        if rc_au != 0:
            return rc_au

        vrep_after = load_json_safe(target_dir / "virality_report.json")
        after_score = vrep_after.get("composite_score")
        improved = (after_score is not None and after_score > prev_score)
        passed_after = (after_score is not None and after_score >= args.min_score)

        entry = {
            "round": round_idx,
            "before_score": prev_score,
            "after_score": after_score,
            "applied_actions": round_actions,
            "improved": improved,
            "passed_after": passed_after,
        }
        refinement_history.append(entry)
        record_run_event("auto_refine", project_dir=target_dir, payload=entry)

        if passed_after:
            print(f"🏆 [Auto-Refine Tur {round_idx}] Başarılı! Skor {prev_score} → {after_score}/100 (>= {args.min_score})")
            break
        if not improved:
            print(f"🛑 [Auto-Refine Tur {round_idx}] Skor artmadı ({prev_score} → {after_score}); döngü durduruldu.")
            break

    if refinement_history:
        st_path = target_dir / "pipeline_state.json"
        st_data = load_json_safe(st_path)
        st_data["refinement_history"] = refinement_history
        save_json(st_path, st_data)

    return 0


def cmd_learn(args):
    """Registers a new machine-readable guardrail in guardrails.json + concise self-learning-log.md entry."""
    try:
        res = register_learning_rule(
            category=args.category,
            pattern=args.pattern,
            reason=args.reason,
            replacement=args.replacement or "",
            rule_id=args.rule_id or "",
            learning_id=args.learning_id or "",
            severity=args.severity,
            label=args.label or "",
            title=args.title or "",
            append_log=not args.no_log,
            test_sample=args.test_sample,
        )
    except ValueError as exc:
        print(f"❌ Kural kaydı reddedildi: {exc}")
        return 1

    record_run_event(
        "learn",
        payload={
            "category": res["category"],
            "rule_id": res["rule_id"],
            "learning_id": res["learning_id"],
            "action": res["action"],
        },
    )

    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"🧠 Self-Learning Kalkanı Kaydedildi [{res['action'].upper()}]: {res['rule_id']} ({res['learning_id']})")
        print(f"   • Kategori : {res['category']}")
        print(f"   • Dosya    : {res['guardrails_path']}")
        print(f"   • Log MD   : {'güncellendi' if res['log_appended'] else 'atlanmış'}")
        if res.get("sample_verification") is not None:
            sv = res["sample_verification"]
            print(f"   • Örnek Doğrulama: {'✅ EŞLEŞTİ' if sv.get('matched') else '⚠️ EŞLEŞMEDİ'}")
    return 0


def cmd_lint(args):
    """Lints a project manifest, Flow prompt, or script against guardrails.json (optionally auto-fixing safe rewrites)."""
    gr = load_guardrails()
    if args.dir:
        target_dir = resolve_target_dir(args.dir)
        manifest_path = target_dir / "prompts.json"
        if not manifest_path.exists():
            print(f"❌ `{rel_display(manifest_path)}` bulunamadı.")
            return 1
        manifest = load_json_safe(manifest_path)
        parts = manifest.get("parts", [])
        results = []
        any_violation = False
        fixed_any = False

        for p in parts:
            p_num = int(p.get("part_number", 0))
            has_ref = bool(p.get("scene_ref"))
            lint_res = lint_flow_prompt(p.get("google_flow_prompt", ""), has_scene_ref=has_ref, guardrails=gr)
            fix_info = None
            if args.fix and (not lint_res["clean"]):
                findings = lint_res["violations"] + lint_res["warnings"]
                codes = []
                if any("policy" in v.get("rule_id", "") or "policy" in v.get("message", "") for v in findings):
                    codes.append("POLICY_REJECTED")
                if any("halluc" in v.get("rule_id", "") or "room" in v.get("rule_id", "") for v in findings):
                    codes.append("ROOM_DETAILS_OR_ITEMS_DRIFT")
                fixable = bool(codes) or any(
                    v.get("rule_id") == "missing_required_clause"
                    or "phonetic" in str(v.get("message", "")).lower()
                    or "banned action phrase" in str(v.get("message", "")).lower()
                    for v in findings
                )
                # Only repair what lint actually flagged (no blanket room-drift hardening: it lengthened prompts
                # and contradicted their own zoom cues), and keep a repair only when it does not lint worse.
                if fixable:
                    fix_info = rewrite_prompt_for_retry(p, codes, guardrails=gr)
                    after = fix_info["lint_after"]
                    before_ids = {v.get("rule_id") for v in lint_res["violations"]}
                    regressed = (
                        any(v.get("rule_id") not in before_ids for v in after["violations"])
                        or (lint_res["passed"] and not after["passed"])
                        or after["score"] < lint_res["score"]
                    )
                    if regressed:
                        fix_info["changed"] = False
                        fix_info["rejected_as_regression"] = True
                    if fix_info["changed"]:
                        p["google_flow_prompt"] = fix_info["repaired_prompt"]
                        p["guardrail_lint"] = after
                        lint_res = after
                        fixed_any = True
            if not lint_res["passed"]:
                any_violation = True
            results.append({"part_number": p_num, "lint": lint_res, "fix": fix_info})

        if fixed_any:
            save_json(manifest_path, manifest)
            job_path = target_dir / "flow_browser_job.json"
            if job_path.exists():
                job_data = load_json_safe(job_path)
                by_num = {int(p["part_number"]): p["google_flow_prompt"] for p in parts}
                for j in job_data.get("jobs", []):
                    if int(j.get("part_number", 0)) in by_num:
                        j["prompt"] = by_num[int(j["part_number"])]
                save_json(job_path, job_data)

        payload = {
            "project": rel_display(target_dir),
            "passed": not any_violation,
            "fixed": fixed_any,
            "parts": results,
        }
        if args.json:
            print(json.dumps(payload, indent=2, ensure_ascii=False))
        else:
            print(f"🛡️ Guardrails Lint: {rel_display(target_dir)} -> {'✅ PASS' if not any_violation else '⛔ VIOLATIONS'}")
            for r in results:
                lr = r["lint"]
                print(f"   • Part {r['part_number']}: score={lr['score']}/100 | violations={len(lr['violations'])} | warnings={len(lr['warnings'])} | chars={lr['char_count']}")
                for v in lr["violations"]:
                    print(f"      ❌ [{v.get('rule_id')}] {v.get('message')}")
                for w in lr["warnings"]:
                    print(f"      ⚠️ [{w.get('rule_id')}] {w.get('message')}")
            if any(w.get("rule_id") == "prompt_too_long" for r in results for w in r["lint"]["warnings"]):
                print("   ℹ️ `--fix` uzun promptları kısaltmaz; kısa promptlar için `plan` komutunu yeniden çalıştırın veya promptu elle kısaltın.")
        return 0 if not any_violation else 2

    if args.prompt:
        raw_p = Path(args.prompt).read_text(encoding="utf-8") if Path(args.prompt).exists() else args.prompt
        lint_res = lint_flow_prompt(raw_p, has_scene_ref=args.has_scene_ref, guardrails=gr)
        if args.json:
            print(json.dumps(lint_res, indent=2, ensure_ascii=False))
        else:
            print(f"🛡️ Prompt Lint: {'✅ PASS' if lint_res['passed'] else '⛔ FAIL'} (score={lint_res['score']}/100, chars={lint_res['char_count']})")
            for v in lint_res["violations"]:
                print(f"   ❌ [{v.get('rule_id')}] {v.get('message')}")
            for w in lint_res["warnings"]:
                print(f"   ⚠️ [{w.get('rule_id')}] {w.get('message')}")
        return 0 if lint_res["passed"] else 2

    if args.script:
        raw_s = Path(args.script).read_text(encoding="utf-8") if Path(args.script).exists() else args.script
        sanitized, notes, findings = lint_and_sanitize_flow_dialogue(raw_s, apply_safe_rewrites=args.fix, guardrails=gr)
        has_err = any(f.get("severity") == "error" for f in findings)
        payload = {"passed": not has_err, "sanitized": sanitized, "notes": notes, "findings": findings}
        if args.json:
            print(json.dumps(payload, indent=2, ensure_ascii=False))
        else:
            print(f"🛡️ Dialogue Lint: {'✅ PASS' if not has_err else '⛔ ERROR'} ({len(findings)} bulgu)")
            for n in notes:
                print(f"   • {n}")
            if args.fix:
                print(f"   → Güvenli metin: {sanitized}")
        return 0 if not has_err else 2

    print("❌ `--dir`, `--prompt` veya `--script` parametrelerinden birini belirtin.")
    return 1


def cmd_repair_prompt(args):
    """Deterministically repairs a failed part's Flow prompt from verify-part / POLICY_REJECTED codes."""
    target_dir = resolve_target_dir(args.dir)
    manifest_path = target_dir / "prompts.json"
    if not manifest_path.exists():
        print(f"❌ `{rel_display(manifest_path)}` bulunamadı.")
        return 1

    manifest = load_json_safe(manifest_path)
    part_num = int(args.part)
    part_entry = next((p for p in manifest.get("parts", []) if int(p.get("part_number", 0)) == part_num), None)
    if not part_entry:
        print(f"❌ prompts.json içinde Part {part_num} bulunamadı.")
        return 1

    error_codes = []
    for r in args.reason or []:
        for tok in str(r).split(","):
            if tok.strip():
                error_codes.append(tok.strip().upper())

    if not error_codes:
        v_path = target_dir / f"verify_part{part_num}.json"
        if v_path.exists():
            v_rep = load_json_safe(v_path)
            error_codes = list(v_rep.get("error_codes", []) or [])
    if not error_codes:
        error_codes = ["ROOM_DETAILS_OR_ITEMS_DRIFT"]

    res = rewrite_prompt_for_retry(part_entry, error_codes)
    res["part_number"] = part_num
    res["error_codes"] = error_codes
    res["dry_run"] = bool(args.dry_run)

    if not args.dry_run and res["changed"]:
        part_entry["google_flow_prompt"] = res["repaired_prompt"]
        part_entry["guardrail_lint"] = res["lint_after"]
        part_entry["last_repair"] = {
            "at": datetime.now().isoformat(timespec="seconds"),
            "error_codes": error_codes,
            "applied_fixes": res["applied_fixes"],
        }
        save_json(manifest_path, manifest)

        job_path = target_dir / "flow_browser_job.json"
        if job_path.exists():
            job_data = load_json_safe(job_path)
            for j in job_data.get("jobs", []):
                if int(j.get("part_number", 0)) == part_num:
                    j["prompt"] = res["repaired_prompt"]
            save_json(job_path, job_data)

    record_run_event(
        "repair_prompt",
        project_dir=target_dir,
        payload={
            "part_number": part_num,
            "error_codes": error_codes,
            "changed": res["changed"],
            "applied_fixes": res["applied_fixes"],
        },
    )

    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"🔧 Prompt Onarımı (Part {part_num} | Nedenler: {', '.join(error_codes)})")
        print(f"   • Değişti mi : {'✅ Evet' if res['changed'] else 'ℹ️ Zaten uyumlu'}")
        for fix in res["applied_fixes"]:
            print(f"   • Uygulanan  : {fix}")
        print(f"   • Lint Skoru : {res['lint_after']['score']}/100")
    return 0


def cmd_log_metrics(args):
    """Logs real post-publish social performance metrics into performance.json or bulk-imports CSV."""
    if args.import_csv:
        res = import_performance_csv(Path(args.import_csv), projects_root=PROJECTS_DIR)
        if args.json:
            print(json.dumps(res, indent=2, ensure_ascii=False))
        else:
            print(f"📥 CSV Performans İçe Aktarımı: {res['imported_count']} kayıt eklendi, {res['skipped_count']} atlandı.")
        return 0

    if not args.dir:
        print("❌ Tekil kayıt için `--dir` veya toplu aktarım için `--import-csv` belirtin.")
        return 1

    target_dir = resolve_target_dir(args.dir)
    metrics = {
        "platform": args.platform,
        "views": args.views,
        "likes": args.likes,
        "comments": args.comments,
        "shares": args.shares,
        "saves": args.saves,
        "dm_keywords": args.dm_keywords,
        "avg_watch_sec": args.avg_watch_s,
        "duration_sec": args.duration_s,
        "retention_3s_pct": args.retention_3s,
        "completion_pct": args.completion_pct,
        "posted_at": args.posted_at,
        "notes": args.notes,
        "edit_style": args.edit_style,
        "hook_archetype": args.hook_type,
    }
    rec = record_performance_metrics(target_dir, metrics)
    if args.json:
        print(json.dumps(rec, indent=2, ensure_ascii=False))
    else:
        print(f"📈 Yayın Performansı Kaydedildi: {rel_display(target_dir / 'performance.json')}")
        print(f"   • Platform / Format : {rec['primary_platform']} | {rec['edit_style']} | hook={rec['hook_archetype']}")
        print(f"   • Gerçek Endeks     : {rec['performance_index']}/100 (Tahmin: {rec['predicted_virality_score']})")
        print(f"   • İzlenme / Yorum   : {rec['latest_metrics']['views']} izlenme · {rec['latest_metrics']['comments']} yorum · {rec['latest_metrics']['shares']} paylaşım")
    return 0


def cmd_calibrate(args):
    """Computes Predicted-vs-Actual correlation, channel winners, and calibrated virality weights."""
    proot = resolve_target_dir(args.projects_dir) if args.projects_dir else PROJECTS_DIR
    res = compute_channel_calibration(
        projects_root=proot,
        min_samples=args.min_samples,
        apply=args.apply,
        force=args.force,
    )
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print("=" * 72)
        print(f"📐 KANAL GERÇEK PERFORMANS KALİBRASYONU (n={res['sample_count']} video)")
        print("=" * 72)
        pva = res["predicted_vs_actual"]
        print(f"• Tahmin vs Gerçek : Pearson={pva['pearson']} | Spearman={pva['spearman']} (eşleşen={pva['paired_samples']})")
        print(f"• Kanal Medyan     : {res['channel_median_views']} izlenme | Ort. Performans Endeksi={res['channel_avg_performance_index']}/100")
        print(f"• Shrinkage Alpha  : {res['shrinkage_alpha']} (yeterli örnek >= {res['min_samples_required']}: {'✅' if res['sufficient_samples'] else '⚠️'})")
        winners = res["channel_winners"]
        if winners.get("by_edit_style"):
            print("\n🏆 Format Kazananları (edit_style):")
            for row in winners["by_edit_style"]:
                print(f"   - {row['edit_style']}: endeks={row['avg_performance_index']}/100 | lift={row['lift_vs_channel_avg']}x | ort. {row['avg_views']} izlenme, {row['avg_comments']} yorum (n={row['samples']})")
        if winners.get("by_hook_archetype"):
            print("\n🎯 Kanca Kazananları (hook_archetype):")
            for row in winners["by_hook_archetype"]:
                print(f"   - {row['hook_archetype']}: endeks={row['avg_performance_index']}/100 | lift={row['lift_vs_channel_avg']}x | ort. {row['avg_views']} izlenme (n={row['samples']})")
        print("\n⚖️ Önerilen Ağırlıklar:")
        for k, v in res["weights"].items():
            prior = res["default_weights"][k]
            print(f"   - {k:<30}: {prior:.3f} -> {v:.4f}")
        if res.get("saved_to"):
            print(f"\n✅ Kalibre ağırlıklar kaydedildi ve aktifleştirildi: {res['saved_to']}")
        elif args.apply and not res["sufficient_samples"]:
            print(f"\n⚠️ Yetersiz örnek ({res['sample_count']} < {res['min_samples_required']}); zorlamak için `--force` kullanın.")
        print("=" * 72)
    return 0


def cmd_telemetry(args):
    """Prints self-learning run telemetry summary and recurring failure guardrail candidates."""
    summary = summarize_telemetry(last_n=args.last)
    if args.json:
        print(json.dumps(summary, indent=2, ensure_ascii=False))
    else:
        print("=" * 72)
        print(f"📡 SELF-LEARNING TELEMETRİ ÖZETİ ({summary['total_events']} olay)")
        print("=" * 72)
        vp = summary["verify_part"]
        au = summary["audit"]
        rf = summary["auto_refine"]
        vp_rate = f"{vp['pass_rate_pct']}%" if vp["pass_rate_pct"] is not None else "N/A"
        vp_fid = f"{vp['avg_fidelity']}" if vp["avg_fidelity"] is not None else "N/A"
        au_rate = f"{au['pass_rate_pct']}%" if au["pass_rate_pct"] is not None else "N/A"
        au_avg = f"{au['avg_score']}" if au["avg_score"] is not None else "N/A"
        rf_rate = f"{rf['recovery_rate_pct']}%" if rf["recovery_rate_pct"] is not None else "N/A"
        print(f"• verify-part  : {vp['passed']}/{vp['total']} geçti ({vp_rate}) | ort. fidelity={vp_fid}")
        print(f"• audit        : {au['passed']}/{au['total']} geçti ({au_rate}) | ort. skor={au_avg}")
        print(f"• auto-refine  : {rf['recovered']}/{rf['attempts']} iyileşme ({rf_rate})")
        if summary["top_error_codes"]:
            print("\n⚠️ En Sık Hata Kodları:")
            for item in summary["top_error_codes"][:8]:
                print(f"   - {item['code']}: {item['count']}x")
        if summary["guardrail_candidates"]:
            print("\n🧠 Yeni Kalkan Adayları (>=2 tekrar):")
            for cand in summary["guardrail_candidates"]:
                print(f"   - {cand['error_code']} ({cand['occurrences']}x): {cand['recommendation']}")
        print("=" * 72)
    return 0


def cmd_analyze(args):
    """Structural analysis of a reference video (local file, batch folder, or URL via yt-dlp).

    SEC-7: analyze the structure, do not copy the content. The blueprint stores metrics and a short hook
    excerpt by default; `--keep-transcript` is for the user's own or licensed videos. Downloading from a
    URL requires `--rights-confirmed` (the user owns the video or has permission to download it)."""
    script = SKILLS_ROOT / "video-analyze" / "scripts" / "deconstruct_video.py"
    if not script.exists():
        print(f"❌ deconstruct_video.py bulunamadı: {script}")
        return 1

    input_path = getattr(args, "input", None)
    url = getattr(args, "url", None)

    if url and not input_path:
        if not getattr(args, "rights_confirmed", False):
            print(
                "⚠️ NEEDS_USER_INPUT (rights_confirmation): Platformdan video indirmek yalnızca videonun sahibiyseniz "
                "veya indirme izniniz varsa uygundur. Kullanıcı bunu açıkça onaylarsa komutu `--rights-confirmed` ile "
                "tekrarlayın; aksi halde kullanım hakkınız olan yerel bir video dosyasını `--input` ile verin. "
                "Analiz yalnızca yapıyı çıkarır (kesim ritmi, tempo, kanca mekaniği); içerik kopyalanmaz."
            )
            return 2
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
    if getattr(args, "vision", None):
        cmd.extend(["--vision", args.vision])
    if getattr(args, "keep_transcript", False):
        cmd.append("--keep-transcript")
    if url:
        cmd.extend(["--source-url", url])
        if getattr(args, "rights_confirmed", False):
            cmd.append("--rights-confirmed")

    code, stdout, stderr = run_cmd(cmd)
    if stdout:
        print(stdout)
    if stderr:
        print(stderr, file=sys.stderr)
    return code


def _public_consent_result(res: dict) -> dict:
    return {k: v for k, v in res.items() if k != "record"}


def cmd_consent(args):
    """SEC-8: records, shows or revokes the likeness consent of a project or brand folder.

    Without --confirm it only prints the consent sentence (exit 2). The agent passes --confirm only after
    the user has explicitly accepted that sentence in the chat."""
    target_dir = resolve_target_dir(args.dir)
    scopes = sorted(set(args.scope or likeness_consent.SCOPES))
    as_json = getattr(args, "json", False)

    def emit(payload: dict, lines) -> None:
        if as_json:
            print(json.dumps(payload, indent=2, ensure_ascii=False))
        else:
            for line in lines:
                print(line)

    if args.status:
        manifest = load_json_safe(target_dir / "prompts.json")
        checks = {s: _public_consent_result(likeness_consent.check_consent(target_dir, s)) for s in scopes}
        all_valid = all(c["valid"] for c in checks.values())
        payload = {
            "status": "VALID" if all_valid else "NEEDS_USER_INPUT",
            "project_dir": rel_display(target_dir),
            "likeness_inputs": likeness_consent.likeness_inputs(manifest) if manifest else [],
            "scopes": checks,
        }
        if not all_valid:
            payload["consent_command"] = _consent_command(target_dir)
        lines = [f"🪪 Kişilik hakkı onayı (SEC-8): {payload['project_dir']}"]
        lines += [f"   • {s:<14}: {c['status']} — {c['reason_tr']}" for s, c in checks.items()]
        if payload["likeness_inputs"]:
            lines.append(f"   • Kimlik girdileri: {', '.join(payload['likeness_inputs'])}")
        emit(payload, lines)
        return 0 if all_valid else 2

    if args.revoke:
        try:
            res = likeness_consent.revoke_consent(target_dir, reason=args.note)
        except ValueError as exc:
            print(f"❌ {exc}")
            return 1
        record_run_event("likeness_consent_revoked", project_dir=target_dir, payload={"path": res["path"]})
        emit({"status": "REVOKED", "path": res["path"], "revoked_at": res["record"]["revoked_at"]},
             [f"🛑 Onay geri çekildi: {res['path']}"])
        return 0

    if not (args.subject or "").strip():
        print("❌ --subject gerekli (görünen kişinin adı ya da kurgusal karakterin adı).")
        return 2
    sentence = likeness_consent.consent_sentence(args.subject_type, args.subject)
    if not args.confirm:
        payload = {
            "status": "NEEDS_USER_CONFIRMATION",
            "subject": args.subject,
            "subject_type": args.subject_type,
            "scopes": scopes,
            "consent_sentence": sentence,
            "message": "Bu cümleyi kullanıcıya gösterin; yalnızca kullanıcı sohbette açıkça kabul ederse --confirm ile tekrar çalıştırın.",
        }
        emit(payload, [
            "🪪 Onay cümlesi (kullanıcı açıkça kabul etmeden kayıt yapılmaz):",
            f"   \"{sentence}\"",
            f"   Kapsam: {', '.join(scopes)}",
            "   Kullanıcı kabul ederse aynı komutu --confirm ile tekrar çalıştırın.",
        ])
        return 2
    if not target_dir.is_dir():
        print(f"❌ Klasör bulunamadı: {target_dir}")
        return 1
    try:
        res = likeness_consent.record_consent(
            target_dir,
            subject=args.subject,
            subject_type=args.subject_type,
            scopes=scopes,
            evidence=args.evidence or "",
            expires=args.expires or "",
            confirm=True,
            note=args.note or "",
        )
    except ValueError as exc:
        print(f"❌ {exc}")
        return 1
    rec = res["record"]
    # Telemetry keeps the audit trail without the person's name.
    record_run_event(
        "likeness_consent_recorded",
        project_dir=target_dir,
        payload={"subject_type": rec["subject_type"], "scopes": rec["scopes"], "expires_at": rec["expires_at"],
                 "has_evidence": bool(rec["evidence"])},
    )
    emit({"status": "RECORDED", "path": res["path"], "record": rec}, [
        f"✅ Kişilik hakkı onayı kaydedildi: {res['path']}",
        f"   • Kapsam: {', '.join(rec['scopes'])} | Tür: {rec['subject_type']} | Bitiş: {rec['expires_at'] or 'yok'}",
        "   • Geri çekmek için: orchestrate.py consent --dir <klasör> --revoke",
    ])
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=f"Video Create Master Orchestrator v{ORCHESTRATOR_VERSION} (Autonomous Multi-Part AI Video Pipeline)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {ORCHESTRATOR_VERSION}")
    subparsers = parser.add_subparsers(dest="subcommand", help="Orkestratör Komutları")

    # 0. analyze
    p_analyze = subparsers.add_parser("analyze", help="Referans videonun yapısını (kesim ritmi, tempo, kanca mekaniği) analiz edip blueprint.json çıkar; içerik kopyalanmaz")
    p_analyze.add_argument("--input", "-i", help="Analiz edilecek tekil video dosyası")
    p_analyze.add_argument("--url", "-u", help="İndirilip analiz edilecek video bağlantısı (yt-dlp ve --rights-confirmed gerektirir)")
    p_analyze.add_argument("--rights-confirmed", action="store_true", help="Kullanıcı videonun sahibi olduğunu veya indirme izni olduğunu açıkça onayladı (--url için zorunlu)")
    p_analyze.add_argument("--keep-transcript", action="store_true", help="Tam transkripti sakla (yalnızca kendi veya lisanslı videolar için; varsayılan: yalnızca yapı metrikleri)")
    p_analyze.add_argument("--batch", "-b", help="Toplu analiz edilecek video klasörü (varsayılan: reference-videos/)")
    p_analyze.add_argument("--output", "-o", default="blueprints", help="Blueprint çıktı klasörü")
    p_analyze.add_argument("--model", "-m", default="base", help="Whisper model boyutu")
    p_analyze.add_argument("--vision", choices=["auto", "on", "off"], default="auto", help="Gemini Vision görsel format DNA sınıflandırması (varsayılan: auto)")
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
    p_plan.add_argument("--parts", type=_parse_parts_arg, default=None, help="Parça sayısı (1-12; blueprint'ten otomatik hesaplanır veya varsayılan 2)")
    p_plan.add_argument("--source-mode", choices=["auto", "ai_clips", "real_camera", "voiceover_tts"], default="auto", help="A-Roll çekim kaynağı: auto, ai_clips (Flow/Higgsfield), real_camera (gerçek kamera tek çekim), voiceover_tts")
    p_plan.add_argument("--visual-preset", default="", help="Görsel preset (örn: split_graphic_talking_head, story_arc_dark_split)")
    p_plan.add_argument("--closing-mode", choices=["loop", "clean_cta"], default="loop", help="Kapanış stratejisi: loop (sonsuz döngü) veya clean_cta (temiz arzu CTA)")
    p_plan.add_argument("--format", default="ugc_confession", help="Video formatı (auto, ugc_confession, fake_podcast, street_interview, green_screen vb.)")
    p_plan.add_argument("--hook-type", default="contrarian", help="Kanca tipi (contrarian, numerical_outcome, curiosity_gap, pov_realism veya video-script-architect arketipleri)")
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
    p_plan.add_argument("--framing", choices=["standard", "pip_facecam", "split_vertical", "split_graphic_bottom"], default="standard", help="Kurgu çerçeveleme modu")
    p_plan.add_argument("--pip-source", default="", help="PIP veya split-screen için ekran kaydı dosya adı")
    p_plan.add_argument("--mode", choices=["brand", "creator"], default="brand", help="Kurgu modu: brand veya creator")
    p_plan.add_argument("--edit-style", type=parse_edit_style_arg, default="auto", help="Kurgu edit tipi (auto, talking_head_hud, talking_head_pip, faceless_motion, hybrid_talking_head_motion, threejs_diorama)")
    p_plan.add_argument("--editing-engine", choices=["auto", "viral_engine", "hyperframes", "hybrid", "remotion"], default="auto", help="Tercih edilen kurgu motoru")
    p_plan.add_argument("--dir", default=None, help="Özel proje klasörü yolu")
    p_plan.add_argument("--output", help="Özel prompt çıktı dosyası yolu")
    p_plan.set_defaults(func=cmd_plan)

    # 2b. generate
    p_gen = subparsers.add_parser("generate", help="Aşama 2: Google Flow Browser iş paketi hazırla veya Higgsfield CLI ile klipleri üret")
    p_gen.add_argument("--dir", required=True, help="prompts.json içeren proje klasörü")
    p_gen.add_argument("--provider", choices=["auto", "google_flow_browser", "higgsfield_cli"], default="auto", help="Üretim motoru")
    p_gen.add_argument("--flow-url", default=None, help="Açık/hazır Google Flow proje URL'si (örn: https://flow.google.com/u/0/project/<id> — #60)")
    p_gen.add_argument("--model", default=None, help="Model override (örn: 'Omni 1.2 Flash', 'Veo 3.1 - Lite', 'seedance_2_0')")
    p_gen.add_argument("--parts", default=None, help="Yalnızca belirli parçaları üret/yenile (örn: 1,2)")
    p_gen.add_argument("--dry-run", action="store_true", default=True, help="Varsayılan güvenli mod (maliyet tahmini / iş paketi)")
    p_gen.add_argument("--execute", action="store_true", default=False, help="Onaylı üretim icrası (kredi harcar)")
    p_gen.add_argument("--force", action="store_true", default=False, help="Mevcut part*.mp4 dosyalarının üzerine yeniden üret")
    p_gen.add_argument("--allow-lint-violations", action="store_true", default=False, help="Guardrail lint ihlali olan Flow promptlarıyla da iş paketi hazırla (varsayılan: reddet)")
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
    p_vpart.add_argument("--min-bottom-ssim", type=float, default=0.38, help="Strict modda minimum alt-%%30 masa SSIM eşiği")
    p_vpart.add_argument("--min-hsv-corr", type=float, default=0.50, help="Her iki modda zorunlu minimum arka plan HSV renk/yüzey korelasyonu (varsayılan: 0.50)")
    p_vpart.add_argument("--vision", choices=["auto", "on", "off"], default="auto", help="Gemini multimodal model doğrudan referans karakter & halüsinasyon denetimi (varsayılan: auto)")
    p_vpart.add_argument("--vision-model", default="gemini-3.8-flash", help="Karşılaştırma yapacak Gemini modeli (varsayılan: gemini-3.8-flash)")
    p_vpart.add_argument("--min-character", type=float, default=70.0, help="Gemini Vision minimum karakter/yüz eşleşme skoru (varsayılan: 70.0)")
    p_vpart.add_argument("--source-mode", choices=["auto", "ai_clips", "real_camera"], default="auto", help="Klip kaynağı (real_camera uzun çekimlerde 8-10s Omni üst sınırını esnetir)")
    p_vpart.add_argument("--dir", default=None, help="Kişilik hakkı onayının aranacağı proje klasörü (varsayılan: klibin klasörü)")
    p_vpart.add_argument("--json", action="store_true", help="JSON çıktısı")
    p_vpart.set_defaults(func=cmd_verify_part)

    # 2e. consent (SEC-8 likeness consent gate)
    p_consent = subparsers.add_parser(
        "consent",
        help="Gerçek kişi yüzü/görünümü için onay kaydı: göster (--status), kaydet (--confirm) veya geri çek (--revoke)",
        description=(
            "SEC-8: scene_ref, referans görsel, Flow ingredient veya @Me avatarı üçüncü taraf yapay zekâ hizmetine "
            "yüklenmeden önce onay kaydı gerekir. --confirm yalnızca kullanıcı onay cümlesini sohbette açıkça "
            "kabul ettikten sonra verilir. Kayıt <klasör>/consent/likeness.json dosyasına yazılır; proje klasöründen "
            "iki üst klasöre kadar aranır (örn. projects/<marka>/ tüm videoları kapsar)."
        ),
    )
    p_consent.add_argument("--dir", required=True, help="Proje veya marka klasörü")
    p_consent.add_argument("--subject", default="", help="Görünen kişinin adı (synthetic için karakter adı)")
    p_consent.add_argument("--subject-type", choices=list(likeness_consent.SUBJECT_TYPES), default="self",
                           help="self: kişi sizsiniz; third_party: başka biri (--evidence ve --expires zorunlu); synthetic: gerçek kişi değil")
    p_consent.add_argument("--scope", action="append", choices=list(likeness_consent.SCOPES), default=None,
                           help="Onay kapsamı (birden fazla verilebilir; varsayılan: generation + vision_verify)")
    p_consent.add_argument("--evidence", default="", help="İmzalı onay belgesi / onay kaydı dosyası (SHA-256 ile kayda geçer)")
    p_consent.add_argument("--expires", default="", help="Onayın bitiş tarihi (YYYY-MM-DD)")
    p_consent.add_argument("--note", default="", help="Serbest not (--revoke ile: geri çekme nedeni)")
    p_consent.add_argument("--confirm", action="store_true", help="Kullanıcı onay cümlesini sohbette açıkça kabul etti")
    p_consent.add_argument("--status", action="store_true", help="Onay durumunu göster (geçerliyse çıkış kodu 0, değilse 2)")
    p_consent.add_argument("--revoke", action="store_true", help="Mevcut onayı geri çek")
    p_consent.add_argument("--json", action="store_true", help="JSON çıktısı")
    p_consent.set_defaults(func=cmd_consent)

    # 3. check-raw
    p_check = subparsers.add_parser(
        "check-raw",
        help=(
            "Planlı ham parçaları denetle: dikey değil (ekran döndürmesi hesaba katılır), sessiz, okunamayan veya "
            "eksik parça engeller (exit 2); 8-10s dışı süre uyarıdır; diğer dosyalar yalnızca bilgi"
        ),
        description=(
            "Engelleyen kontroller yalnızca planlı parçalara uygulanır: prompts.json'daki part hedefleri, manifest "
            "yoksa partN.mp4 dosyaları. Dikeylik ekran döndürmesine göre ölçülür (Display Matrix / rotate etiketi; "
            "90/270° döndürülmüş yatay kodlu telefon klibi dikey sayılır). Dikey olmayan, ses kanalı olmayan, "
            "okunamayan veya eksik planlı parça exit 2 verir; 8-10s dışı süre yalnızca uyarıdır. Reddedilen parça "
            "prompts.json'da (manifest yoksa raw_check.json'da) işaretlenir ve `next` onu Flow'da yeniden üretip "
            "`ingest` ile içe almayı önerir. real_camera çekimi (raw_talk.*) yalnızca uyarı alır; video_config "
            "framing.screen_source ekran kaydı ve planlı olmayan diğer dosyalar bilgi olarak raporlanır."
        ),
    )
    p_check.add_argument("--dir", required=True, help="Ham parçaların bulunduğu klasör")
    p_check.add_argument("--json", action="store_true", help="JSON çıktısı")
    p_check.set_defaults(func=cmd_check_raw)

    # 4. audit
    p_audit = subparsers.add_parser("audit", help="Viralite, ses (LUFS) ve optik akış denetimi yap")
    p_audit.add_argument("--video", default=None, help="Denetlenecek video dosyası")
    p_audit.add_argument("--file", default=None, help="--video için takma ad (README uyumlu)")
    p_audit.add_argument("--dir", default=None, help="Raporun kaydedileceği proje klasörü (virality_report.json)")
    p_audit.add_argument("--script", default=None, help="Opsiyonel senaryo metin dosyası")
    p_audit.add_argument("--weights", choices=["auto", "default", "calibrated"], default="auto", help="Skor ağırlık profili")
    p_audit.add_argument("--min-score", type=int, default=90, help="Virallik geçme eşiği (varsayılan: 90)")
    p_audit.add_argument("--json", action="store_true", help="JSON formatında çıktı")
    p_audit.set_defaults(func=cmd_audit)

    # 5. assemble
    p_assemble = subparsers.add_parser("assemble", help="Universal Viral Engine veya HyperFrames ile otomatik kurgula")
    p_assemble.add_argument("--dir", default=None, help="Ham kliplerin bulunduğu klasör")
    p_assemble.add_argument("--input", "--video", dest="input_video", default=None, help="Tekil video dosyası")
    p_assemble.add_argument("--config", default=None, help="Özel video_config.json yolu")
    p_assemble.add_argument("--engine", choices=["auto", "viral_engine", "hyperframes", "hybrid"], default="auto", help="Kurgu motoru seçimi")
    p_assemble.add_argument("--edit-style", type=parse_edit_style_arg, default="auto", help="Kurgu edit tipi (auto, talking_head_hud, talking_head_pip, faceless_motion, hybrid_talking_head_motion, threejs_diorama)")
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

    # 6. run (autonomous end-to-end post-clip pipeline + closed-loop auto-refine)
    p_run = subparsers.add_parser("run", help="Tek komutla otonom akış: [ingest] -> check-raw -> assemble -> audit -> kapalı döngü auto-refine")
    p_run.add_argument("--dir", required=True, help="Proje klasörü")
    p_run.add_argument("--from", dest="from_paths", nargs="+", default=None, help="Önce bu kaynak(lar)dan klipleri içe aktar")
    p_run.add_argument("--since-minutes", type=int, default=60, help="İçe aktarmada son N dakika filtresi")
    p_run.add_argument("--move", action="store_true", help="İçe aktarmada taşı")
    p_run.add_argument("--overwrite", action="store_true", help="Mevcut kliplerin üzerine yaz")
    p_run.add_argument("--engine", choices=["auto", "viral_engine", "hyperframes", "hybrid"], default="auto", help="Kurgu motoru")
    p_run.add_argument("--edit-style", type=parse_edit_style_arg, default="auto", help="Kurgu edit tipi (auto, talking_head_hud, talking_head_pip, faceless_motion, hybrid_talking_head_motion, threejs_diorama)")
    p_run.add_argument("--mode", choices=["brand", "creator"], default="brand", help="Kurgu modu")
    p_run.add_argument("--brand", default="", help="Marka adı")
    p_run.add_argument("--color", default="", help="Marka rengi")
    p_run.add_argument("--output", "-o", default=None, help="Özel nihai çıktı yolu")
    p_run.add_argument("--tighten-gaps", action="store_true", default=True, help="Ölü boşlukları otomatik sıkıştır")
    p_run.add_argument("--script", default=None, help="Opsiyonel senaryo dosyası (belirtilmezse proje içi script.txt/prompts.json/dialogue.json otomatik bulunur)")
    p_run.add_argument("--weights", choices=["auto", "default", "calibrated"], default="auto", help="Skor ağırlık profili")
    p_run.add_argument("--min-score", type=int, default=90, help="Virallik geçme eşiği (varsayılan: 90)")
    p_run.add_argument("--max-refine-rounds", type=int, default=2, help="Skor < min-score olursa kapalı döngü deterministik iyileştirme tur sayısı (0=kapalı, varsayılan: 2)")
    p_run.set_defaults(func=cmd_run)

    # 7. learn (register new machine-readable guardrail + log entry)
    p_learn = subparsers.add_parser("learn", help="Yeni öğrenmeyi guardrails.json'a kalıcı kural olarak işle ve self-learning-log.md'ye ekle")
    p_learn.add_argument("--category", required=True, choices=[
        "phonetic_rewrite", "policy_risk", "hallucination_trigger", "banned_action",
        "banned_room_word", "first_2s_jargon", "mechanism_cta", "tech_calque", "custom"
    ], help="Kalkan kategorisi")
    p_learn.add_argument("--pattern", required=True, help="Regex deseni (veya mechanism_cta için tek kelime)")
    p_learn.add_argument("--reason", required=True, help="Kök neden ve kalkan açıklaması")
    p_learn.add_argument("--replacement", default="", help="Güvenli otomatik karşılık (opsiyonel)")
    p_learn.add_argument("--id", dest="rule_id", default="", help="Benzersiz kural kimliği")
    p_learn.add_argument("--learning-id", default="", help="Öğrenme numarası (örn: #36; boş bırakılırsa otomatik artar)")
    p_learn.add_argument("--title", default="", help="self-learning-log.md başlığı")
    p_learn.add_argument("--severity", choices=["warn", "error", "auto_fix"], default="warn", help="Kural şiddeti")
    p_learn.add_argument("--label", default="", help="first_2s_jargon için etiket")
    p_learn.add_argument("--test-sample", default=None, help="Yeni kuralı anında doğrulayacak örnek metin")
    p_learn.add_argument("--no-log", action="store_true", help="self-learning-log.md dosyasına ekleme yapma")
    p_learn.add_argument("--json", action="store_true", help="JSON çıktısı")
    p_learn.set_defaults(func=cmd_learn)

    # 8. lint (guardrails preflight linter)
    p_lint = subparsers.add_parser("lint", help="Proje prompts.json, tekil Flow promptu veya diyaloğu guardrails.json'a göre denetle")
    p_lint.add_argument("--dir", default=None, help="prompts.json içeren proje klasörü")
    p_lint.add_argument("--prompt", default=None, help="Tekil Flow prompt metni veya dosya yolu")
    p_lint.add_argument("--script", default=None, help="Konuşma diyaloğu metni veya dosya yolu")
    p_lint.add_argument("--has-scene-ref", action="store_true", help="--prompt için @scene_ref çift-koşullandırma kontrolünü aç")
    p_lint.add_argument("--fix", action="store_true", help="Güvenli otomatik yeniden yazımları uygula")
    p_lint.add_argument("--json", action="store_true", help="JSON çıktısı")
    p_lint.set_defaults(func=cmd_lint)

    # 9. repair-prompt (deterministic prompt auto-repair from verify-part / POLICY_REJECTED)
    p_repair = subparsers.add_parser("repair-prompt", help="Başarısız bir partN promptunu hata kodlarına göre deterministik onar")
    p_repair.add_argument("--dir", required=True, help="prompts.json içeren proje klasörü")
    p_repair.add_argument("--part", type=_parse_parts_arg, required=True, help="Onarılacak parça numarası (1-12)")
    p_repair.add_argument("--reason", action="append", default=[], help="Hata kodu (POLICY_REJECTED, ROOM_DETAILS_OR_ITEMS_DRIFT, CHARACTER_IDENTITY_DRIFT_OR_VISION_FAIL, LAYOUT_MIRRORED, EXCESSIVE_SPEECH_ONSET_LAG). Boşsa verify_partN.json okunur.")
    p_repair.add_argument("--dry-run", action="store_true", help="prompts.json dosyasını değiştirmeden önizle")
    p_repair.add_argument("--json", action="store_true", help="JSON çıktısı")
    p_repair.set_defaults(func=cmd_repair_prompt)

    # 10. log-metrics (post-publish real-world analytics logger)
    p_metrics = subparsers.add_parser("log-metrics", help="Yayın sonrası gerçek sosyal medya metriklerini performance.json'a kaydet veya CSV'den aktar")
    p_metrics.add_argument("--dir", default=None, help="Proje klasörü")
    p_metrics.add_argument("--import-csv", default=None, help="Toplu metrik aktarılacak CSV dosya yolu")
    p_metrics.add_argument("--platform", default="instagram_reels", help="Platform (instagram_reels, tiktok, youtube_shorts)")
    p_metrics.add_argument("--views", type=int, default=0, help="Toplam izlenme")
    p_metrics.add_argument("--likes", type=int, default=0, help="Beğeni sayısı")
    p_metrics.add_argument("--comments", type=int, default=0, help="Yorum sayısı")
    p_metrics.add_argument("--shares", type=int, default=0, help="Paylaşım/DM sayısı")
    p_metrics.add_argument("--saves", type=int, default=0, help="Kaydetme sayısı")
    p_metrics.add_argument("--dm-keywords", type=int, default=0, help="DM anahtar kelime tetikleme sayısı")
    p_metrics.add_argument("--avg-watch-s", type=float, default=None, help="Ortalama izlenme süresi (sn)")
    p_metrics.add_argument("--duration-s", type=float, default=None, help="Video süresi (sn; boşsa virality_report.json'dan alınır)")
    p_metrics.add_argument("--retention-3s", type=float, default=None, help="İlk 3 saniye tutunma oranı (%%)")
    p_metrics.add_argument("--completion-pct", type=float, default=None, help="Tamamlanma oranı (%%)")
    p_metrics.add_argument("--edit-style", default=None, help="Opsiyonel format override")
    p_metrics.add_argument("--hook-type", default=None, help="Opsiyonel kanca arketipi override")
    p_metrics.add_argument("--posted-at", default=None, help="Yayın tarihi (YYYY-MM-DD)")
    p_metrics.add_argument("--notes", default="", help="Kısa not")
    p_metrics.add_argument("--json", action="store_true", help="JSON çıktısı")
    p_metrics.set_defaults(func=cmd_log_metrics)

    # 11. calibrate (Bayesian calibration + channel winners memory)
    p_cal = subparsers.add_parser("calibrate", help="Gerçek yayın verileriyle tahmin ağırlıklarını kalibre et ve kanal kazananlarını çıkar")
    p_cal.add_argument("--projects-dir", default=None, help="performance.json taranacak kök proje klasörü (varsayılan: projects/)")
    p_cal.add_argument("--min-samples", type=int, default=3, help="Kalibrasyonu aktifleştirmek için minimum video sayısı (varsayılan: 3)")
    p_cal.add_argument("--apply", action="store_true", help="Kalibre ağırlıkları calibrated_weights.json'a kaydet ve aktifleştir")
    p_cal.add_argument("--force", action="store_true", help="Örnek sayısı min-samples altında olsa da kaydet")
    p_cal.add_argument("--json", action="store_true", help="JSON çıktısı")
    p_cal.set_defaults(func=cmd_calibrate)

    # 12. telemetry (self-learning run telemetry summary)
    p_tel = subparsers.add_parser("telemetry", help="runs.jsonl üretim telemetrisi özetini ve tekrarlayan hata kalkan adaylarını raporla")
    p_tel.add_argument("--last", type=int, default=None, help="Yalnızca son N olayı özetle")
    p_tel.add_argument("--json", action="store_true", help="JSON çıktısı")
    p_tel.set_defaults(func=cmd_telemetry)

    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    if not args.subcommand:
        return cmd_status(args) or 0
    return args.func(args) or 0


if __name__ == "__main__":
    sys.exit(main())
