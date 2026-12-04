#!/usr/bin/env python3
"""
Shared Edit Style & Format Registry for the autonomous video production pipeline (Schema v1.2).

Reads canonical and experimental archetype definitions from `references/edit_styles.json` so
orchestrate.py, generate_prompt.py, generate_script.py, and decide_edit_style.py share a single
source of truth for format normalization, open-set registration, engine selection, and validation.
"""

import argparse
import json
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


_DECIDE_STYLES_JSON = Path(__file__).resolve().parents[2] / "video-edit-type-decide" / "references" / "edit_styles.json"
_LOCAL_STYLES_JSON = Path(__file__).resolve().parent.parent / "references" / "edit_styles.json"
EDIT_STYLES_JSON = _DECIDE_STYLES_JSON if _DECIDE_STYLES_JSON.exists() else _LOCAL_STYLES_JSON
FORMATS_DIR = Path(__file__).resolve().parents[2] / "video-edit-type-decide" / "references" / "formats"

_REGISTRY_CACHE: Dict[str, Tuple[float, Dict[str, Any]]] = {}


def get_edit_styles_path(override: Optional[Path] = None) -> Path:
    if override is not None:
        return Path(override)
    env = os.environ.get("SELF_LEARNING_EDIT_STYLES_PATH", "").strip()
    return Path(env) if env else EDIT_STYLES_JSON


def clear_edit_style_cache() -> None:
    _REGISTRY_CACHE.clear()


def load_edit_style_registry(path: Optional[Path] = None) -> Dict[str, Any]:
    """Loads edit style definitions and aliases from JSON (mtime-cached, env-overridable)."""
    target = get_edit_styles_path(path)
    key = str(target.resolve())
    try:
        mtime = target.stat().st_mtime
    except OSError:
        mtime = -1.0
    cached = _REGISTRY_CACHE.get(key)
    if cached and cached[0] == mtime:
        return cached[1]
    with open(target, "r", encoding="utf-8") as f:
        data = json.load(f)
    _REGISTRY_CACHE[key] = (mtime, data)
    return data


def save_edit_style_registry(reg: Dict[str, Any], path: Optional[Path] = None) -> Path:
    target = get_edit_styles_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with open(target, "w", encoding="utf-8") as f:
        json.dump(reg, f, indent=2, ensure_ascii=False)
    clear_edit_style_cache()
    return target


def _norm_key(raw: str) -> str:
    return re.sub(r"[\s\-]+", "_", (raw or "").strip().lower())


def parse_edit_style_arg(raw_style: str) -> str:
    """Argparse type validator accepting 'auto', registered canonical/experimental style IDs, and aliases."""
    key = _norm_key(raw_style or "auto")
    if key in ("", "auto"):
        return "auto"
    reg = load_edit_style_registry()
    aliases = {_norm_key(k): v for k, v in reg.get("aliases", {}).items()}
    styles = reg.get("styles", {})
    if key in aliases:
        return aliases[key]
    if key in styles:
        return key
    canonical = sorted(styles.keys())
    alias_preview = ", ".join(sorted(k for k in aliases.keys() if k not in canonical))
    raise argparse.ArgumentTypeError(
        f"Bilinmeyen kurgu formatı '{raw_style}'. Geçerliler: auto, {', '.join(canonical)} (takma adlar: {alias_preview})"
    )


def normalize_edit_style(
    raw_style: Optional[str] = "auto",
    framing: str = "standard",
    default_fallback: str = "talking_head_hud",
) -> str:
    """Resolves aliases and 'auto' into one registered edit style ID."""
    key = _norm_key(raw_style or "auto")
    reg = load_edit_style_registry()
    if key in ("", "auto"):
        if framing in ("pip_facecam", "split_vertical"):
            return "talking_head_pip"
        return default_fallback or reg.get("default_style", "talking_head_hud")
    aliases = {_norm_key(k): v for k, v in reg.get("aliases", {}).items()}
    styles = reg.get("styles", {})
    if key in aliases:
        return aliases[key]
    if key in styles:
        return key
    return reg.get("default_style", "talking_head_hud")


def get_edit_style_profile(style_id: str) -> Dict[str, Any]:
    """Returns metadata profile for a normalized or aliased edit style."""
    canonical = normalize_edit_style(style_id)
    reg = load_edit_style_registry()
    return dict(reg.get("styles", {}).get(canonical, {}))


def find_hyperframes_comp_dir(project_dir: Optional[Path]) -> Optional[Path]:
    """Finds HyperFrames composition directory (project root or `composition/` subfolder)."""
    if not project_dir or not project_dir.exists():
        return None
    for candidate in (project_dir, project_dir / "composition"):
        if (candidate / "index.html").exists() or (candidate / "hyperframes.json").exists():
            return candidate
    return None


def infer_project_edit_style(
    project_dir: Optional[Path],
    manifest: Optional[Dict] = None,
    config: Optional[Dict] = None,
) -> Tuple[str, Dict[str, Any]]:
    """Determines the registered edit style and profile for a workspace project."""
    manifest = manifest or {}
    config = config or {}
    framing_mode = config.get("framing", {}).get("mode", "standard")

    explicit = (
        manifest.get("editing", {}).get("edit_style")
        or config.get("edit_style")
        or ""
    )
    if explicit and _norm_key(explicit) != "auto":
        canonical = normalize_edit_style(explicit, framing=framing_mode)
        return canonical, get_edit_style_profile(canonical)

    if project_dir and project_dir.exists():
        comp_dir = find_hyperframes_comp_dir(project_dir)
        has_comp = comp_dir is not None
        has_diorama = (
            (project_dir / "diorama_config.json").exists()
            or (comp_dir is not None and (comp_dir / "diorama_config.json").exists())
        )
        if has_diorama and "threejs_diorama" in load_edit_style_registry().get("styles", {}):
            return "threejs_diorama", get_edit_style_profile("threejs_diorama")

        has_aroll = (
            (project_dir / "composition" / "assets" / "aroll_stitched.mp4").exists()
            or any(f for f in project_dir.glob("part*.mp4") if f.is_file())
        )
        has_evidence = (project_dir / "evidence").exists()
        if has_comp and has_aroll:
            canonical = "hybrid_talking_head_motion"
            return canonical, get_edit_style_profile(canonical)
        if has_comp:
            canonical = "faceless_motion"
            return canonical, get_edit_style_profile(canonical)
        if framing_mode in ("pip_facecam", "split_vertical") or has_evidence:
            canonical = "talking_head_pip"
            return canonical, get_edit_style_profile(canonical)

    canonical = normalize_edit_style("auto", framing=framing_mode)
    return canonical, get_edit_style_profile(canonical)


def all_style_ids(include_experimental: bool = True) -> List[str]:
    styles = load_edit_style_registry().get("styles", {})
    if include_experimental:
        return sorted(styles.keys())
    return sorted(k for k, v in styles.items() if v.get("maturity", "canonical") == "canonical")


def canonical_style_ids() -> List[str]:
    return all_style_ids(include_experimental=False)


def experimental_style_ids() -> List[str]:
    styles = load_edit_style_registry().get("styles", {})
    return sorted(k for k, v in styles.items() if v.get("maturity", "canonical") == "experimental")


def register_edit_style(
    style_id: str,
    route_label: str,
    engine: str = "hyperframes",
    when_to_use: str = "",
    not_ideal_for: str = "",
    audio_mode: str = "single_voice",
    voice_source: str = "voiceover_tts",
    aroll_clips_required: bool = False,
    requires_composition: bool = True,
    default_crf: int = 18,
    render_flags: Optional[List[str]] = None,
    de_ai_noise_default: bool = True,
    aliases: Optional[List[str]] = None,
    visual_presets: Optional[List[str]] = None,
    key_rules: Optional[List[str]] = None,
    script_layer_tags: Optional[List[str]] = None,
    maturity: str = "experimental",
    path: Optional[Path] = None,
    formats_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """Registers a new experimental (or canonical) edit style into edit_styles.json + generates its format guide."""
    slug = _norm_key(style_id)
    if not slug or not re.match(r"^[a-z0-9_]{3,48}$", slug):
        raise ValueError(f"Invalid style_id '{style_id}': must match ^[a-z0-9_]{{3,48}}$")
    if engine not in ("viral_engine", "hyperframes", "hybrid"):
        raise ValueError(f"Unsupported engine '{engine}'; choose viral_engine, hyperframes, or hybrid")

    reg = load_edit_style_registry(path)
    styles = reg.setdefault("styles", {})
    alias_map = reg.setdefault("aliases", {})

    fdir = Path(formats_dir) if formats_dir else (get_edit_styles_path(path).parent / "formats")
    doc_filename = f"{slug.replace('_', '-')}.md"
    doc_path = fdir / doc_filename
    try:
        ws_root = Path(__file__).resolve().parents[3]
        ref_doc_rel = str(doc_path.resolve().relative_to(ws_root.resolve()))
    except Exception:
        ref_doc_rel = str(doc_path)

    action = "updated" if slug in styles else "registered"
    profile = {
        "id": slug,
        "maturity": maturity if maturity in ("experimental", "canonical") else "experimental",
        "route_label": route_label or slug,
        "engine": engine,
        "framing_default": "standard",
        "aroll_ratio": "100%" if aroll_clips_required else "0%",
        "broll_ratio": "0%" if aroll_clips_required and not requires_composition else "100%",
        "voice_source": voice_source,
        "audio_mode": audio_mode,
        "aroll_clips_required": bool(aroll_clips_required),
        "requires_composition": bool(requires_composition),
        "default_crf": int(default_crf),
        "render_flags": list(render_flags or []),
        "de_ai_noise_default": bool(de_ai_noise_default),
        "recommended_backdrop": "custom",
        "visual_presets": list(visual_presets or [f"{slug}_default"]),
        "renderer_stack": f"{engine} ({audio_mode})",
        "reference_doc": ref_doc_rel,
        "when_to_use": when_to_use or f"Custom {slug} visual production workflow.",
        "not_ideal_for": not_ideal_for or "Standard talking-head HUD videos.",
        "required_assets": [],
        "credit_profile": "0 Flow credits (local motion/TTS)" if not aroll_clips_required else "Flow A-Roll + composition",
        "reference_examples": [],
        "key_rules": list(key_rules or [f"Follow deterministic {engine} rendering rules and audit >= 90/100 before promoting to canonical."]),
    }
    if script_layer_tags:
        profile["script_layer_tags"] = list(script_layer_tags)

    styles[slug] = profile
    alias_map[slug] = slug
    for al in aliases or []:
        al_key = _norm_key(al)
        if al_key:
            alias_map[al_key] = slug

    saved = save_edit_style_registry(reg, path)

    if not doc_path.exists():
        doc_path.parent.mkdir(parents=True, exist_ok=True)
        rules_md = "\n".join(f"- {r}" for r in profile["key_rules"])
        doc_path.write_text(
            f"# {profile['route_label']} (`{slug}`)\n\n"
            f"> **Olgunluk (`maturity`):** `{profile['maturity']}` | **Motor:** `{engine}` | **Ses:** `{audio_mode}`\n\n"
            f"## Ne Zaman Kullanılır?\n{profile['when_to_use']}\n\n"
            f"## Temel Kurallar\n{rules_md}\n",
            encoding="utf-8",
        )

    return {
        "status": "OK",
        "action": action,
        "style_id": slug,
        "maturity": profile["maturity"],
        "registry_path": str(saved),
        "reference_doc": str(doc_path),
        "profile": profile,
    }


def promote_edit_style(style_id: str, path: Optional[Path] = None) -> Dict[str, Any]:
    """Promotes an experimental edit style to canonical maturity after verified production success."""
    reg = load_edit_style_registry(path)
    slug = normalize_edit_style(style_id) if style_id in reg.get("aliases", {}) else _norm_key(style_id)
    styles = reg.get("styles", {})
    if slug not in styles:
        raise ValueError(f"Unknown edit style '{style_id}'")
    prev = styles[slug].get("maturity", "canonical")
    styles[slug]["maturity"] = "canonical"
    saved = save_edit_style_registry(reg, path)
    return {
        "status": "OK",
        "style_id": slug,
        "previous_maturity": prev,
        "maturity": "canonical",
        "registry_path": str(saved),
    }


def add_visual_preset(style_id: str, preset_name: str, path: Optional[Path] = None) -> Dict[str, Any]:
    """Adds a visual theme/preset under an existing edit style to prevent unnecessary style sprawl."""
    reg = load_edit_style_registry(path)
    slug = normalize_edit_style(style_id) if style_id in reg.get("aliases", {}) else _norm_key(style_id)
    styles = reg.get("styles", {})
    if slug not in styles:
        raise ValueError(f"Unknown edit style '{style_id}'")
    preset_slug = _norm_key(preset_name)
    if not preset_slug:
        raise ValueError("Preset name cannot be empty")
    presets = styles[slug].setdefault("visual_presets", [])
    action = "already_present"
    if preset_slug not in presets:
        presets.append(preset_slug)
        action = "added"
        save_edit_style_registry(reg, path)
    return {
        "status": "OK",
        "action": action,
        "style_id": slug,
        "preset": preset_slug,
        "visual_presets": presets,
    }


def safe_composition_duration(duration_sec: float, fps: int = 30, nb_frames: int = 0) -> float:
    """Computes exact N*(1/fps) composition duration clamped to decoded frames (prevents end-frame freeze)."""
    import math
    if fps <= 0:
        raise ValueError("fps must be positive")
    frame_cap = math.floor(max(0.0, float(duration_sec)) * fps + 1e-6)
    if nb_frames and nb_frames > 0:
        frame_cap = min(frame_cap, int(nb_frames))
    return round(max(0, frame_cap) / float(fps), 6)
