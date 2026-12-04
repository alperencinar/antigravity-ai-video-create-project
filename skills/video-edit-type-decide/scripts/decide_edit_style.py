#!/usr/bin/env python3
"""
video-edit-type-decide CLI helper: Lists canonical & experimental edit formats,
recommends the best `--edit-style` from goal/assets/blueprint visual DNA,
detects novel open-set formats (`NOVEL_EDIT_STYLE_DETECTED`), and manages
`register-style`, `promote-style`, and `add-preset`.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional


SKILLS_DIR = Path(__file__).resolve().parents[2]
ORCH_SCRIPTS = SKILLS_DIR / "video-create-orchestrator" / "scripts"
if str(ORCH_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(ORCH_SCRIPTS))

from edit_style_registry import (
    add_visual_preset,
    all_style_ids,
    find_hyperframes_comp_dir,
    get_edit_style_profile,
    load_edit_style_registry,
    promote_edit_style,
    register_edit_style,
)
try:
    from self_learning import load_calibrated_weights
except Exception:
    load_calibrated_weights = None


DIORAMA_3D_KEYWORDS = (
    "voxel",
    "3d",
    "diorama",
    "maskot",
    "mascot",
    "laptop ekran",
    "threejs",
    "three.js",
    "rota c",
    "rota_c",
    "çift ses",
    "cift ses",
    "iki karakter",
)
MOTION_KEYWORDS = (
    "motion",
    "animasyon",
    "kolaj",
    "paper",
    "kağıt",
    "kagit",
    "hibrit",
    "hybrid",
    "rota b",
    "rota_b",
    "b-roll",
    "broll",
    "görsel şölen",
    "metafor",
)
FACELESS_KEYWORDS = ("yüzsüz", "faceless", "kamera açmadan", "kamerasız", "rota a", "rota_a", "dış ses", "voiceover")
SPLIT_GRAPHIC_KEYWORDS = (
    "story arc",
    "hikaye yayı",
    "hikaye yayi",
    "modern story",
    "split graphic",
    "veri grafiği",
    "veri grafigi",
    "eğri çizimi",
    "egri cizimi",
    "retention graph",
    "çizgi grafik",
    "data chart",
)
PIP_KEYWORDS = ("ekran kaydı", "screen", "pip", "split", "uygulama demo", "arayüz göster", "kanıt video", "evidence")
HUD_KEYWORDS = ("hud", "sade konuşma", "hızlı duyuru", "günlük", "tek kamera", "talking head", "broadcast")


def _parse_tri(raw: str) -> str:
    val = (raw or "auto").strip().lower()
    if val in ("true", "1", "yes", "evet", "var"):
        return "true"
    if val in ("false", "0", "no", "hayır", "hayir", "yok"):
        return "false"
    return "auto"


def _format_entry(sid: str, p: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "id": sid,
        "maturity": p.get("maturity", "canonical"),
        "route_label": p.get("route_label", sid),
        "engine": p.get("engine"),
        "audio_mode": p.get("audio_mode", "single_voice"),
        "aroll_ratio": p.get("aroll_ratio"),
        "broll_ratio": p.get("broll_ratio"),
        "voice_source": p.get("voice_source"),
        "aroll_clips_required": bool(p.get("aroll_clips_required", True)),
        "requires_composition": bool(p.get("requires_composition", False)),
        "visual_presets": p.get("visual_presets", []),
        "render_flags": p.get("render_flags", []),
        "when_to_use": p.get("when_to_use", ""),
        "not_ideal_for": p.get("not_ideal_for", ""),
        "required_assets": p.get("required_assets", []),
        "credit_profile": p.get("credit_profile", ""),
        "reference_examples": p.get("reference_examples", []),
        "reference_doc": p.get("reference_doc", ""),
    }


def list_formats_payload(include_experimental: bool = False) -> Dict[str, Any]:
    reg = load_edit_style_registry()
    styles = reg.get("styles", {})
    preferred_order = [
        "talking_head_hud",
        "talking_head_pip",
        "faceless_motion",
        "hybrid_talking_head_motion",
        "threejs_diorama",
    ]
    ordered_ids = [sid for sid in preferred_order if sid in styles] + [
        sid for sid in sorted(styles.keys()) if sid not in preferred_order
    ]

    canonical_items = [_format_entry(sid, styles[sid]) for sid in ordered_ids if styles[sid].get("maturity", "canonical") == "canonical"]
    experimental_items = [_format_entry(sid, styles[sid]) for sid in ordered_ids if styles[sid].get("maturity", "canonical") == "experimental"]
    all_items = [_format_entry(sid, styles[sid]) for sid in ordered_ids]

    return {
        "default_style": reg.get("default_style", "talking_head_hud"),
        "formats": all_items if include_experimental else canonical_items,
        "experimental_formats": experimental_items,
        "all_formats": all_items,
    }


def _inspect_context_signals(project_dir: Optional[str], blueprint_path: Optional[str]) -> Dict[str, Any]:
    signals: Dict[str, Any] = {
        "detected_screen": False,
        "detected_comp": False,
        "detected_aroll": False,
        "detected_diorama": False,
        "blueprint_fast_pacing": False,
        "blueprint_avg_shot": None,
        "blueprint_duration_sec": None,
        "blueprint_visual_dna": {},
    }
    if project_dir:
        pdir = Path(project_dir)
        if pdir.exists():
            comp_dir = find_hyperframes_comp_dir(pdir)
            signals["detected_screen"] = (pdir / "screen_record.mp4").exists() or (pdir / "evidence").exists()
            signals["detected_comp"] = comp_dir is not None
            signals["detected_diorama"] = (
                (pdir / "diorama_config.json").exists()
                or (comp_dir is not None and (comp_dir / "diorama_config.json").exists())
            )
            signals["detected_aroll"] = (pdir / "composition" / "assets" / "aroll_stitched.mp4").exists() or any(
                f.is_file() for f in pdir.glob("part*.mp4")
            )
    if blueprint_path:
        bpath = Path(blueprint_path)
        if bpath.exists():
            try:
                bp = json.loads(bpath.read_text(encoding="utf-8"))
                if isinstance(bp, dict):
                    dur_val = bp.get("cloning_template", {}).get("target_duration_sec") or bp.get("metadata", {}).get("duration")
                    if isinstance(dur_val, (int, float)) and dur_val > 0:
                        signals["blueprint_duration_sec"] = float(dur_val)
                    # Fixed schema bug: deconstruct_video.py writes kpi_metrics.avg_shot_duration_sec
                    avg_shot = (
                        bp.get("kpi_metrics", {}).get("avg_shot_duration_sec")
                        or bp.get("pacing", {}).get("avg_shot_duration")
                        or bp.get("metadata", {}).get("avg_shot_duration")
                    )
                    if isinstance(avg_shot, (int, float)):
                        signals["blueprint_avg_shot"] = float(avg_shot)
                        if avg_shot <= 1.85:
                            signals["blueprint_fast_pacing"] = True
                    if isinstance(bp.get("visual_dna"), dict):
                        signals["blueprint_visual_dna"] = bp["visual_dna"]
            except Exception:
                pass
    return signals


def decide_edit_style(
    goal: str = "",
    has_face: str = "auto",
    has_screen_record: str = "auto",
    broll_level: str = "auto",
    voice_source: str = "auto",
    project_dir: Optional[str] = None,
    blueprint_path: Optional[str] = None,
) -> Dict[str, Any]:
    """Recommends registered `--edit-style` or flags `NOVEL_EDIT_STYLE_DETECTED` for open-set discovery."""
    reg = load_edit_style_registry()
    valid_styles = set(reg.get("styles", {}).keys())

    text = (goal or "").lower()
    face = _parse_tri(has_face)
    screen = _parse_tri(has_screen_record)
    broll = (broll_level or "auto").strip().lower()
    voice = (voice_source or "auto").strip().lower()
    ctx = _inspect_context_signals(project_dir, blueprint_path)
    vdna = ctx.get("blueprint_visual_dna") or {}

    if ctx["detected_screen"] and screen == "auto":
        screen = "true"

    reasons: List[str] = []
    confidence = "high"
    needs_user_choice = False
    novel_style_detected = False
    novel_style_candidate: Dict[str, Any] = {}
    discovery_action: Optional[str] = None
    recommended_preset: Optional[str] = None

    # Open-set Visual DNA signal evaluation (when blueprint has Gemini Vision or heuristic DNA)
    vdna_matched = vdna.get("matched_style") or ""
    vdna_conf = int(vdna.get("match_confidence") or 0)
    vdna_analyzed = vdna.get("status") == "ANALYZED"
    vdna_cand = vdna.get("novel_style_candidate") or {}
    vdna_cand_slug = (vdna_cand.get("slug") or "").strip().lower()
    is_split_graphic_dna = bool(
        vdna_analyzed
        and not ctx["detected_screen"]
        and not bool(vdna.get("has_diegetic_screen", False))
        and (
            vdna_cand_slug in ("split_graphic_talking_head", "story_arc_split", "story_arc_dark_split")
            or (
                vdna.get("visual_medium") == "mixed_hybrid"
                and bool(vdna.get("has_screen_ui_overlay", False))
                and bool(vdna.get("has_live_human_face", True))
                and vdna_matched in ("talking_head_pip", "hybrid_talking_head_motion")
            )
        )
    )

    if ctx["detected_diorama"] and "threejs_diorama" in valid_styles:
        selected = "threejs_diorama"
        reasons.append("Proje klasöründe `diorama_config.json` tespit edildi -> `threejs_diorama` (3D Voxel Diorama).")
    elif (
        "threejs_diorama" in valid_styles
        and (
            any(k in text for k in DIORAMA_3D_KEYWORDS)
            or (vdna_analyzed and (vdna.get("is_3d_cgi") or vdna.get("visual_medium") == "voxel_3d_diorama" or vdna_matched == "threejs_diorama") and vdna_conf >= 70)
        )
    ):
        selected = "threejs_diorama"
        reasons.append("3D Voxel Diorama / çift maskot / diegetik 3D laptop ekran sahnesi tespit edildi -> `threejs_diorama`.")
    elif is_split_graphic_dna and "hybrid_talking_head_motion" in valid_styles and screen == "auto":
        selected = "hybrid_talking_head_motion"
        recommended_preset = "split_graphic_talking_head"
        reasons.append(
            "Referans video ekran kaydı değil programatik grafik/hikaye eğrisi + konuşmacı bölünmüş düzeni kullanıyor -> "
            "`hybrid_talking_head_motion` (preset: `split_graphic_talking_head`, motor: `hybrid` / HyperFrames)."
        )
    elif vdna_analyzed and (vdna.get("is_novel_format") or vdna_conf < 75 or vdna_matched not in valid_styles):
        novel_style_detected = True
        novel_style_candidate = dict(vdna_cand)
        is_preset = bool(novel_style_candidate.get("is_preset_only", False))
        parent = novel_style_candidate.get("parent_style") or ""
        if is_preset and parent in valid_styles:
            selected = parent
            discovery_action = "add_visual_preset"
            confidence = "medium"
            reasons.append(
                f"Referans video `{parent}` mimarisine uyuyor ancak yeni bir görsel tema (`{novel_style_candidate.get('slug', 'custom_preset')}`) içeriyor -> `add-preset` önerilir."
            )
        else:
            selected = vdna_matched if vdna_matched in valid_styles else "faceless_motion"
            discovery_action = "research_and_register_experimental"
            confidence = "low"
            needs_user_choice = True
            reasons.append(
                f"NOVEL_EDIT_STYLE_DETECTED: Referans video ({vdna.get('visual_medium')}, güven={vdna_conf}%) mevcut listede birebir yok; "
                f"internet araştırması + motor fizibilitesi sonrası `{novel_style_candidate.get('slug', 'new_style')}` deneysel format olarak kaydedilmeli."
            )
    elif vdna_analyzed and vdna_matched in valid_styles and vdna_conf >= 75 and broll == "auto" and face == "auto":
        selected = vdna_matched
        reasons.append(f"Referans video Visual DNA ({vdna.get('visual_medium')}, güven={vdna_conf}%) doğrudan `{selected}` ile eşleşti.")
    elif ctx["detected_comp"] and ctx["detected_aroll"] and broll == "auto" and screen == "auto":
        selected = "hybrid_talking_head_motion"
        reasons.append("Proje klasöründe hem HyperFrames kompozisyonu hem A-Roll (`part*.mp4`) mevcut -> `hybrid_talking_head_motion`.")
    elif ctx["detected_comp"] and not ctx["detected_aroll"] and face == "auto" and broll == "auto":
        selected = "faceless_motion"
        reasons.append("Proje klasöründe A-Roll olmadan HyperFrames kompozisyonu mevcut -> `faceless_motion`.")
    elif face == "false" or voice == "tts" or (face != "true" and any(k in text for k in FACELESS_KEYWORDS)):
        selected = "faceless_motion"
        reasons.append("Konuşan kafa / kamera klibi yok veya dış sesli kolaj hedefleniyor -> `faceless_motion`.")
    elif any(k in text for k in SPLIT_GRAPHIC_KEYWORDS) and screen != "true":
        selected = "hybrid_talking_head_motion"
        recommended_preset = "split_graphic_talking_head"
        reasons.append("Veri grafiği / Modern Story Arc + konuşmacı bölünmüş düzeni hedefleniyor -> `hybrid_talking_head_motion` (`split_graphic_talking_head`).")
    elif screen == "true" or broll == "pip" or any(k in text for k in PIP_KEYWORDS):
        selected = "talking_head_pip"
        reasons.append("Uygulama ekranı veya yan kanıt videosu konuşmacı ile birlikte gösterilecek -> `talking_head_pip`.")
    elif broll == "full" or any(k in text for k in MOTION_KEYWORDS):
        selected = "hybrid_talking_head_motion"
        reasons.append("Konuşmacı güveni + tam ekran kağıt-kolaj/animasyon B-Roll geçişi isteniyor -> `hybrid_talking_head_motion`.")
    elif ctx["blueprint_fast_pacing"] and broll == "auto":
        selected = "hybrid_talking_head_motion"
        confidence = "medium"
        reasons.append(f"Referans blueprint hızlı kesim temposuna sahip ({ctx['blueprint_avg_shot']}s <= 1.85s ort. shot); en yakın ritim `hybrid_talking_head_motion` yapıyla sağlanır.")
    elif any(k in text for k in HUD_KEYWORDS) or broll == "none":
        selected = "talking_head_hud"
        reasons.append("Hızlı, sade konuşmacı + HUD kartları kurgusu yeterli -> `talking_head_hud`.")
    else:
        selected = "talking_head_hud"
        confidence = "low"
        needs_user_choice = True
        reasons.append("Brief/bayraklarda kesin format sinyali yok; sade HUD varsayılan olarak seçildi (kullanıcıya sorulması önerilir).")

    channel_performance_hint = None
    if load_calibrated_weights is not None:
        cal = load_calibrated_weights()
        winners = cal.get("channel_winners", {}) or {}
        top_style = winners.get("top_edit_style")
        if cal.get("active") and top_style:
            top_row = next((r for r in winners.get("by_edit_style", []) if r.get("edit_style") == top_style), {})
            channel_performance_hint = {
                "sample_count": cal.get("sample_count", 0),
                "top_edit_style": top_style,
                "avg_performance_index": top_row.get("avg_performance_index"),
                "lift_vs_channel_avg": top_row.get("lift_vs_channel_avg"),
                "avg_views": top_row.get("avg_views"),
                "avg_comments": top_row.get("avg_comments"),
            }
            if needs_user_choice and not novel_style_detected and top_style in valid_styles:
                selected = top_style
                reasons.append(
                    f"Kanal gerçek yayın verilerine göre (n={cal.get('sample_count', 0)}) en yüksek performanslı format `{top_style}` "
                    f"(lift={top_row.get('lift_vs_channel_avg', 1.0)}x); ilk öneri olarak öne çıkarıldı."
                )

    profile = get_edit_style_profile(selected)
    ordered_all = all_style_ids(include_experimental=True)
    alternatives = [sid for sid in ordered_all if sid != selected]
    clarifying_questions = []
    if needs_user_choice:
        opts = [
            f"{sid} ({reg['styles'][sid].get('route_label', sid)})"
            for sid in ordered_all
            if sid in reg.get("styles", {})
        ]
        clarifying_questions = [
            {
                "question": (
                    "Referans video mevcut kalıpların dışında görünüyor — deneysel yeni format kaydedelim mi, yoksa mevcut bir formatı mı kullanalım?"
                    if novel_style_detected
                    else "Bu videoda hangi kurgu formatını uygulayalım?"
                ),
                "options": opts,
            }
        ]

    bp_dur = ctx.get("blueprint_duration_sec")
    source_mode_rec = (
        "real_camera_or_multipart"
        if isinstance(bp_dur, (int, float)) and bp_dur > 40.0 and bool(profile.get("aroll_clips_required", True))
        else ("voiceover_tts" if not bool(profile.get("aroll_clips_required", True)) else "ai_clips")
    )
    recommended_block = (
        "video-edit/motion/blocks/story-arc-chart/story-arc-chart.html"
        if recommended_preset == "split_graphic_talking_head"
        else None
    )

    return {
        "status": "NOVEL_EDIT_STYLE_DETECTED" if novel_style_detected else "MATCHED",
        "recommended_edit_style": selected,
        "recommended_visual_preset": recommended_preset,
        "recommended_source_mode": source_mode_rec,
        "recommended_block": recommended_block,
        "maturity": profile.get("maturity", "canonical"),
        "route_label": profile.get("route_label", selected),
        "recommended_engine": profile.get("engine", "viral_engine"),
        "audio_mode": profile.get("audio_mode", "single_voice"),
        "confidence": confidence,
        "needs_user_choice": needs_user_choice,
        "novel_style_detected": novel_style_detected,
        "discovery_action": discovery_action,
        "novel_style_candidate": novel_style_candidate,
        "clarifying_questions": clarifying_questions,
        "reasons": reasons,
        "channel_performance_hint": channel_performance_hint,
        "reference_doc": profile.get("reference_doc", ""),
        "required_assets": profile.get("required_assets", []),
        "credit_profile": profile.get("credit_profile", ""),
        "next_plan_command": (
            f"python3 skills/video-create-orchestrator/scripts/orchestrate.py plan "
            f"--product-name <MARKA> --value-prop '<DEGER_ONERISI>' --edit-style {selected}"
            + (f" --visual-preset {recommended_preset}" if recommended_preset else "")
        ),
        "alternatives": alternatives,
    }


def main():
    parser = argparse.ArgumentParser(description="video-edit-type-decide CLI: open-set format catalog, discovery & lifecycle gate")
    sub = parser.add_subparsers(dest="command")

    p_list = sub.add_parser("list", help="List registered edit types")
    p_list.add_argument("--include-experimental", action="store_true", help="Include experimental styles in `formats` list")
    p_list.add_argument("--json", action="store_true", help="Print JSON output")

    p_dec = sub.add_parser("decide", help="Recommend an edit type from goal, assets, project dir, or blueprint visual DNA")
    p_dec.add_argument("--goal", default="", help="Free-text summary of the video goal")
    p_dec.add_argument("--has-face", default="auto", help="auto|true|false")
    p_dec.add_argument("--has-screen-record", default="auto", help="auto|true|false")
    p_dec.add_argument("--broll-level", default="auto", choices=["auto", "none", "pip", "full"], help="Desired B-Roll intensity")
    p_dec.add_argument("--voice-source", default="auto", choices=["auto", "camera_or_flow", "tts"], help="Primary voice channel")
    p_dec.add_argument("--dir", dest="project_dir", default="", help="Optional project directory to inspect existing assets")
    p_dec.add_argument("--blueprint", dest="blueprint_path", default="", help="Optional blueprint.json from /video-analyze")
    p_dec.add_argument("--json", action="store_true", help="Print JSON output")

    p_reg = sub.add_parser("register-style", help="Register a newly discovered edit style (default maturity: experimental)")
    p_reg.add_argument("--id", required=True, dest="style_id", help="snake_case style ID (e.g. split_reaction_cgi)")
    p_reg.add_argument("--label", required=True, help="Human-readable route label")
    p_reg.add_argument("--engine", choices=["viral_engine", "hyperframes", "hybrid"], default="hyperframes")
    p_reg.add_argument("--audio-mode", choices=["single_voice", "dual_voice_dialogue"], default="single_voice")
    p_reg.add_argument("--voice-source", default="voiceover_tts")
    p_reg.add_argument("--when-to-use", default="")
    p_reg.add_argument("--not-ideal-for", default="")
    p_reg.add_argument("--aroll-required", action="store_true")
    p_reg.add_argument("--no-composition", action="store_true")
    p_reg.add_argument("--default-crf", type=int, default=18)
    p_reg.add_argument("--render-flag", action="append", default=[])
    p_reg.add_argument("--no-de-ai-noise", action="store_true")
    p_reg.add_argument("--alias", action="append", default=[])
    p_reg.add_argument("--preset", action="append", default=[])
    p_reg.add_argument("--rule", action="append", default=[])
    p_reg.add_argument("--maturity", choices=["experimental", "canonical"], default="experimental")
    p_reg.add_argument("--json", action="store_true")

    p_prom = sub.add_parser("promote-style", help="Promote an experimental style to canonical after verified audit >= 90/100")
    p_prom.add_argument("--id", required=True, dest="style_id", help="Style ID to promote")
    p_prom.add_argument("--virality-score", type=float, default=None, help="Optional verified virality score to enforce >= min-score gate")
    p_prom.add_argument("--project-dir", default="", help="Optional project directory containing virality_report.json to verify >= min-score gate")
    p_prom.add_argument("--min-score", type=float, default=90.0, help="Minimum composite virality score required when verifying gate (default: 90)")
    p_prom.add_argument("--force", action="store_true", help="Bypass virality score gate even when score is below min-score")
    p_prom.add_argument("--json", action="store_true")

    p_pre = sub.add_parser("add-preset", help="Add a visual theme/preset under an existing edit style (prevents style sprawl)")
    p_pre.add_argument("--style", required=True, help="Existing parent edit style ID")
    p_pre.add_argument("--preset", required=True, help="New visual preset slug")
    p_pre.add_argument("--json", action="store_true")

    args = parser.parse_args()
    if args.command == "decide":
        res = decide_edit_style(
            goal=args.goal,
            has_face=args.has_face,
            has_screen_record=args.has_screen_record,
            broll_level=args.broll_level,
            voice_source=args.voice_source,
            project_dir=args.project_dir or None,
            blueprint_path=args.blueprint_path or None,
        )
        if args.json:
            print(json.dumps(res, indent=2, ensure_ascii=False))
        else:
            print(f"🎯 Önerilen Edit Tipi : {res['recommended_edit_style']} [{res['maturity']}] ({res['route_label']})")
            print(f"⚙️ Kurgu Motoru      : {res['recommended_engine']} | Ses: {res['audio_mode']} | Güven: {res['confidence']}")
            if res["novel_style_detected"]:
                print(f"🆕 YENİ FORMAT TESPİTİ: aksiyon={res['discovery_action']} | aday={res['novel_style_candidate'].get('slug', '?')}")
            for r in res["reasons"]:
                print(f"• Neden              : {r}")
            print(f"📄 Format Rehberi    : {res['reference_doc']}")
            print(f"👉 Plan Komutu       : {res['next_plan_command']}")
        return 0

    if args.command == "register-style":
        res = register_edit_style(
            style_id=args.style_id,
            route_label=args.label,
            engine=args.engine,
            when_to_use=args.when_to_use,
            not_ideal_for=args.not_ideal_for,
            audio_mode=args.audio_mode,
            voice_source=args.voice_source,
            aroll_clips_required=args.aroll_required,
            requires_composition=not args.no_composition,
            default_crf=args.default_crf,
            render_flags=args.render_flag,
            de_ai_noise_default=not args.no_de_ai_noise,
            aliases=args.alias,
            visual_presets=args.preset or None,
            key_rules=args.rule or None,
            maturity=args.maturity,
        )
        if args.json:
            print(json.dumps(res, indent=2, ensure_ascii=False))
        else:
            print(f"✅ Edit stili kaydedildi [{res['action'].upper()}]: {res['style_id']} ({res['maturity']})")
            print(f"   • Rehber: {res['reference_doc']}")
        return 0

    if args.command == "promote-style":
        verified_score = args.virality_score
        if verified_score is None and args.project_dir:
            vrep_path = Path(args.project_dir) / "virality_report.json"
            if vrep_path.exists():
                try:
                    vrep = json.loads(vrep_path.read_text(encoding="utf-8"))
                    if vrep.get("composite_score") is not None:
                        verified_score = float(vrep["composite_score"])
                except Exception:
                    verified_score = None
            else:
                msg = f"virality_report.json bulunamadı: {vrep_path}"
                if args.json:
                    print(json.dumps({"status": "BLOCKED", "reason": msg, "style_id": args.style_id}, indent=2, ensure_ascii=False))
                else:
                    print(f"⛔ Terfi engellendi: {msg}", file=sys.stderr)
                return 2
        if verified_score is not None and verified_score < float(args.min_score) and not args.force:
            msg = f"Virallik skoru ({verified_score}/100) terfi eşiğinin ({args.min_score}/100) altında."
            if args.json:
                print(json.dumps({
                    "status": "BLOCKED",
                    "reason": msg,
                    "style_id": args.style_id,
                    "virality_score": verified_score,
                    "min_score": float(args.min_score),
                }, indent=2, ensure_ascii=False))
            else:
                print(f"⛔ Terfi engellendi: {msg}", file=sys.stderr)
            return 2

        res = promote_edit_style(args.style_id)
        if verified_score is not None:
            res["verified_virality_score"] = verified_score
        if args.json:
            print(json.dumps(res, indent=2, ensure_ascii=False))
        else:
            print(f"🏆 Edit stili terfi ettirildi: {res['style_id']} ({res['previous_maturity']} -> {res['maturity']})")
        return 0

    if args.command == "add-preset":
        res = add_visual_preset(args.style, args.preset)
        if args.json:
            print(json.dumps(res, indent=2, ensure_ascii=False))
        else:
            print(f"🎨 Visual preset [{res['action'].upper()}]: {res['style_id']} -> {res['preset']}")
        return 0

    payload = list_formats_payload(include_experimental=bool(getattr(args, "include_experimental", False)))
    if getattr(args, "json", False):
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print("🎛️ Video Konseyi Edit Tipleri (Canonical):")
        for item in payload["formats"]:
            print(f"- {item['id']} [{item['engine']} | {item['maturity']}]: {item['route_label']}")
            print(f"  Kullanım : {item['when_to_use']}")
            print(f"  Doküman  : {item['reference_doc']}")
        if not getattr(args, "include_experimental", False) and payload["experimental_formats"]:
            print("\n🧪 Deneysel (Experimental) Edit Tipleri:")
            for item in payload["experimental_formats"]:
                print(f"- {item['id']} [{item['engine']} | experimental]: {item['route_label']}")
                print(f"  Doküman  : {item['reference_doc']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
