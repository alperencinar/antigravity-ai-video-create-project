#!/usr/bin/env python3
"""
self_learning.py: Machine-Readable Guardrails, Run Telemetry, Post-Publish Calibration,
and Closed-Loop Auto-Refinement Core for the Autonomous AI Video Studio.

Connects four pillars across the pipeline:
  1. Guardrails SSOT (`references/guardrails.json`) + `register_learning_rule()`
  2. Automatic Run Telemetry (`telemetry/runs.jsonl`) + failure pattern mining
  3. Post-Publish Performance Tracking (`performance.json`) + Bayesian Predictor Calibration
  4. Closed-Loop Auto-Refine Diagnostics & Deterministic Prompt Auto-Repair
"""

from __future__ import annotations

import csv
import json
import math
import os
import re
import shutil
import subprocess
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


SCRIPT_DIR = Path(__file__).resolve().parent
ORCHESTRATOR_ROOT = SCRIPT_DIR.parent
SKILLS_ROOT = ORCHESTRATOR_ROOT.parent
WORKSPACE_ROOT = SKILLS_ROOT.parent

DEFAULT_GUARDRAILS_PATH = ORCHESTRATOR_ROOT / "references" / "guardrails.json"
DEFAULT_LOG_MD_PATH = ORCHESTRATOR_ROOT / "references" / "self-learning-log.md"
DEFAULT_CALIBRATION_PATH = SKILLS_ROOT / "video-virality-predictor" / "references" / "calibrated_weights.json"
DEFAULT_TELEMETRY_PATH = WORKSPACE_ROOT / "telemetry" / "runs.jsonl"

DEFAULT_VIRALITY_WEIGHTS: Dict[str, float] = {
    "hook_velocity_score": 0.30,
    "pacing_motion_score": 0.20,
    "audio_dynamics_score": 0.15,
    "infinite_loop_score": 0.10,
    "safe_zone_compliance_score": 0.10,
    "retention_engineering_score": 0.10,
    "format_aspect_ratio_score": 0.05,
}

SUBSCORE_KEYS = list(DEFAULT_VIRALITY_WEIGHTS.keys())


def get_guardrails_path(override: Optional[Path] = None) -> Path:
    if override is not None:
        return Path(override)
    env = os.environ.get("SELF_LEARNING_GUARDRAILS_PATH", "").strip()
    return Path(env) if env else DEFAULT_GUARDRAILS_PATH


def get_telemetry_path(override: Optional[Path] = None) -> Path:
    if override is not None:
        return Path(override)
    env = os.environ.get("SELF_LEARNING_TELEMETRY_PATH", "").strip()
    return Path(env) if env else DEFAULT_TELEMETRY_PATH


def get_calibration_path(override: Optional[Path] = None) -> Path:
    if override is not None:
        return Path(override)
    env = os.environ.get("SELF_LEARNING_CALIBRATION_PATH", "").strip()
    return Path(env) if env else DEFAULT_CALIBRATION_PATH


def get_log_md_path(override: Optional[Path] = None) -> Path:
    if override is not None:
        return Path(override)
    env = os.environ.get("SELF_LEARNING_LOG_PATH", "").strip()
    return Path(env) if env else DEFAULT_LOG_MD_PATH


def _default_guardrails_fallback() -> Dict[str, Any]:
    return {
        "schema_version": "1.0",
        "flow_prompt": {
            "max_chars": 1050,
            "target_char_range": [850, 950],
            "max_clips_per_browser_turn": 1,
            "safe_action_default": "natural conversational hand gestures, warm eye contact",
            "required_clauses": ["STRICTLY NO on-screen text"],
            "phonetic_rewrites": [
                {
                    "id": "flow_skill_phonetic",
                    "pattern": r"\bskill[A-Za-zÇĞİÖŞÜçğıöşü']*",
                    "mode": "strip_double_l",
                    "replacement": "skil",
                    "severity": "auto_fix",
                    "learning_id": "#33",
                    "reason": "Rewrites 'Skill*' -> 'Skil*' in Flow prompts (avoids 'kill' moderation block; keep 'SKILL' in HUD/subtitles).",
                }
            ],
            "policy_risk_patterns": [
                {
                    "id": "policy_kill_substring",
                    "pattern": r"\b[A-Za-zÇĞİÖŞÜçğıöşü']*kill[A-Za-zÇĞİÖŞÜçğıöşü']*\b",
                    "replacement": "",
                    "severity": "error",
                    "learning_id": "#33",
                    "reason": "Tokens contain 'kill' substring.",
                }
            ],
            "hallucination_dialogue_triggers": [
                {
                    "id": "halluc_studio_tr",
                    "pattern": r"\bstüdyo\w*\b",
                    "replacement": "çekim",
                    "severity": "warn",
                    "learning_id": "#17",
                    "reason": "Avoid 'stüdyo' in Flow spoken script (triggers phantom studio gear).",
                }
            ],
            "banned_action_phrases": [],
            "banned_room_words_with_scene_ref": [],
        },
        "script_copy": {
            "max_words_per_part": 21,
            "optimal_word_range": [18, 20],
            "first_2s_window_words": 8,
            "first_2s_jargon_patterns": [],
            "mechanism_cta_words": ["REPO", "FLOW", "CLI", "API", "JSON", "GIT", "SDK", "SCRIPT", "MCP", "CODE", "GITHUB"],
            "tech_calque_patterns": [],
        },
        "engine_invariants": {
            "min_virality_score": 90,
            "max_speech_onset_sec": 0.15,
            "max_internal_silence_sec": 0.36,
            "max_static_shot_sec": 2.55,
            "target_lufs": -14.0,
            "lufs_tolerance": 1.5,
            "hyperframes_fps": 30,
            "max_auto_refine_rounds": 2,
        },
        "custom_rules": [],
    }


def load_guardrails(path: Optional[Path] = None) -> Dict[str, Any]:
    """Loads guardrails.json from disk with safe fallback."""
    gp = get_guardrails_path(path)
    if gp.exists():
        try:
            with open(gp, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict) and "flow_prompt" in data:
                return data
        except Exception:
            pass
    return _default_guardrails_fallback()


def save_guardrails(data: Dict[str, Any], path: Optional[Path] = None) -> Path:
    gp = get_guardrails_path(path)
    gp.parent.mkdir(parents=True, exist_ok=True)
    data["updated_at"] = datetime.now().strftime("%Y-%m-%d")
    with open(gp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    return gp


# ---------------------------------------------------------------------------
# 1. GUARDRAILS ENGINE (Flow Dialogue, Action Prose, Prompt Lint, Learn CLI)
# ---------------------------------------------------------------------------

def _match_case_replacement(matched: str, replacement: str) -> str:
    if not replacement:
        return replacement
    if matched.isupper():
        return replacement.upper()
    if matched[:1].isupper() and matched[1:].islower():
        return replacement[:1].upper() + replacement[1:]
    return replacement


def _apply_phonetic_rule(text: str, rule: Dict[str, Any]) -> Tuple[str, int]:
    pattern = rule.get("pattern", "")
    if not pattern:
        return text, 0
    mode = rule.get("mode", "literal")
    replacement = rule.get("replacement", "")
    if mode == "strip_double_l":
        def _strip_ll(m: re.Match) -> str:
            return re.sub(r"(?i)ll", lambda mm: mm.group(0)[0], m.group(0), count=1)
        return re.subn(pattern, _strip_ll, text, flags=re.IGNORECASE)
    return re.subn(
        pattern,
        lambda m: _match_case_replacement(m.group(0), replacement),
        text,
        flags=re.IGNORECASE,
    )


def lint_and_sanitize_flow_dialogue(
    script_line: str,
    apply_safe_rewrites: bool = False,
    guardrails: Optional[Dict[str, Any]] = None,
) -> Tuple[str, List[str], List[Dict[str, Any]]]:
    """
    Runs guardrails.json phonetic rewrites, policy-risk checks, and hallucination-trigger
    checks on spoken dialogue intended for Google Flow prompts.
    Keep original `script_line` intact for subtitles/HUD.

    Returns:
      (sanitized_text, human_notes, structured_findings)
    """
    gr = guardrails or load_guardrails()
    fp = gr.get("flow_prompt", {})
    text = script_line or ""
    notes: List[str] = []
    findings: List[Dict[str, Any]] = []

    # 1. Always-on phonetic rewrites (e.g., Skill* -> Skil*)
    for rule in fp.get("phonetic_rewrites", []):
        pat = rule.get("pattern", "")
        if not pat:
            continue
        try:
            new_text, count = _apply_phonetic_rule(text, rule)
        except re.error:
            continue
        if count > 0:
            text = new_text
            notes.append(
                f"phonetic_rewrite: [{rule.get('id', 'phonetic')}] {rule.get('reason', 'Phonetic rewrite applied')}"
            )
            findings.append({
                "rule_id": rule.get("id", "phonetic"),
                "category": "phonetic_rewrite",
                "severity": "auto_fixed",
                "count": count,
                "learning_id": rule.get("learning_id", ""),
                "reason": rule.get("reason", ""),
            })

    # 2. Policy risk patterns
    for rule in fp.get("policy_risk_patterns", []):
        pat = rule.get("pattern", "")
        if not pat:
            continue
        try:
            matches = [m.group(0) for m in re.finditer(pat, text, flags=re.IGNORECASE)]
        except re.error:
            continue
        if not matches:
            continue
        repl = rule.get("replacement", "")
        applied = False
        if apply_safe_rewrites and repl:
            text = re.sub(pat, lambda m: _match_case_replacement(m.group(0), repl), text, flags=re.IGNORECASE)
            applied = True
        notes.append(
            f"moderation_risk: [{rule.get('id', 'policy')}] {', '.join(matches)} — {rule.get('reason', '')}"
            + (f" (auto-replaced -> '{repl}')" if applied else "")
        )
        findings.append({
            "rule_id": rule.get("id", "policy"),
            "category": "policy_risk",
            "severity": "auto_fixed" if applied else rule.get("severity", "warn"),
            "matched": matches,
            "replacement": repl,
            "applied": applied,
            "learning_id": rule.get("learning_id", ""),
            "reason": rule.get("reason", ""),
        })

    # 3. Hallucination dialogue triggers (e.g., 'stüdyo', 'kamera kurmaya')
    for rule in fp.get("hallucination_dialogue_triggers", []):
        pat = rule.get("pattern", "")
        if not pat:
            continue
        try:
            matches = [m.group(0) for m in re.finditer(pat, text, flags=re.IGNORECASE)]
        except re.error:
            continue
        if not matches:
            continue
        repl = rule.get("replacement", "")
        applied = False
        if apply_safe_rewrites and repl:
            text = re.sub(pat, lambda m: _match_case_replacement(m.group(0), repl), text, flags=re.IGNORECASE)
            applied = True
        notes.append(
            f"hallucination_risk: [{rule.get('id', 'halluc')}] {', '.join(matches)} — {rule.get('reason', '')}"
            + (f" (auto-replaced -> '{repl}')" if applied else "")
        )
        findings.append({
            "rule_id": rule.get("id", "halluc"),
            "category": "hallucination_trigger",
            "severity": "auto_fixed" if applied else rule.get("severity", "warn"),
            "matched": matches,
            "replacement": repl,
            "applied": applied,
            "learning_id": rule.get("learning_id", ""),
            "reason": rule.get("reason", ""),
        })

    # 4. Custom rules targeting flow_dialogue
    for rule in gr.get("custom_rules", []):
        if rule.get("scope", "flow_dialogue") not in ("flow_dialogue", "all"):
            continue
        pat = rule.get("pattern", "")
        if not pat:
            continue
        try:
            matches = [m.group(0) for m in re.finditer(pat, text, flags=re.IGNORECASE)]
        except re.error:
            continue
        if not matches:
            continue
        repl = rule.get("replacement", "")
        applied = False
        if (apply_safe_rewrites or rule.get("severity") == "auto_fix") and repl:
            text = re.sub(pat, lambda m: _match_case_replacement(m.group(0), repl), text, flags=re.IGNORECASE)
            applied = True
        notes.append(f"custom_guardrail: [{rule.get('id', 'custom')}] {', '.join(matches)} — {rule.get('reason', '')}")
        findings.append({
            "rule_id": rule.get("id", "custom"),
            "category": "custom",
            "severity": "auto_fixed" if applied else rule.get("severity", "warn"),
            "matched": matches,
            "replacement": repl,
            "applied": applied,
            "learning_id": rule.get("learning_id", ""),
            "reason": rule.get("reason", ""),
        })

    return text, notes, findings


def sanitize_action_summary(
    action_summary: str,
    guardrails: Optional[Dict[str, Any]] = None,
) -> Tuple[str, List[Dict[str, Any]]]:
    """Rewrites banned framing-drift action tokens ('warm smile', 'nodding', 'pointing downward')."""
    gr = guardrails or load_guardrails()
    fp = gr.get("flow_prompt", {})
    cleaned = (action_summary or "").strip()
    fixes: List[Dict[str, Any]] = []

    for rule in fp.get("banned_action_phrases", []):
        pat = rule.get("pattern", "")
        if not pat:
            continue
        try:
            m = re.search(pat, cleaned, flags=re.IGNORECASE)
        except re.error:
            continue
        if m:
            repl = rule.get("replacement", "natural conversational hand gestures")
            cleaned = re.sub(pat, repl, cleaned, flags=re.IGNORECASE)
            fixes.append({
                "rule_id": rule.get("id", "banned_action"),
                "matched": m.group(0),
                "replaced_with": repl,
                "learning_id": rule.get("learning_id", ""),
            })

    # Clean duplicate adjacent phrases or messy commas created by replacements
    cleaned = re.sub(r"\s{2,}", " ", cleaned).strip(" ,")
    if not cleaned:
        cleaned = fp.get("safe_action_default", "natural conversational hand gestures, warm eye contact")
    return cleaned, fixes


def lint_flow_prompt(
    prompt_text: str,
    has_scene_ref: bool = False,
    guardrails: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Lints a complete Google Flow prompt string against guardrails.json invariants."""
    gr = guardrails or load_guardrails()
    fp = gr.get("flow_prompt", {})
    text = prompt_text or ""
    violations: List[Dict[str, Any]] = []
    warnings: List[Dict[str, Any]] = []

    # Separate prose before dialogue so room/action checks don't false-positive on Turkish speech
    split_match = re.search(r"(?:Exact verbatim )?Turkish dialogue:\s*", text, flags=re.IGNORECASE)
    prose_part = text[: split_match.start()] if split_match else text
    dialogue_part = text[split_match.end():].strip().strip('"').strip("'") if split_match else ""

    # 1. Required clauses
    for clause in fp.get("required_clauses", []):
        if clause.lower() not in text.lower():
            violations.append({
                "rule_id": "missing_required_clause",
                "severity": "error",
                "message": f"Missing required Flow guardrail clause: '{clause}'",
            })

    # 2. Length discipline
    max_chars = int(fp.get("max_chars", 1050))
    if len(text) > max_chars:
        warnings.append({
            "rule_id": "prompt_too_long",
            "severity": "warn",
            "message": f"Flow prompt is {len(text)} chars (target <= {max_chars}; long prompts trigger room drift / truncation).",
        })

    # 3. Banned action phrases in prose
    for rule in fp.get("banned_action_phrases", []):
        pat = rule.get("pattern", "")
        if not pat:
            continue
        try:
            m = re.search(pat, prose_part, flags=re.IGNORECASE)
        except re.error:
            continue
        if m:
            violations.append({
                "rule_id": rule.get("id", "banned_action"),
                "severity": "error",
                "matched": m.group(0),
                "learning_id": rule.get("learning_id", ""),
                "message": f"Banned action phrase '{m.group(0)}' in Flow prompt: {rule.get('reason', '')}",
            })

    # 4. Double-conditioning room object words when scene_ref is active
    if has_scene_ref:
        for rule in fp.get("banned_room_words_with_scene_ref", []):
            pat = rule.get("pattern", "")
            if not pat:
                continue
            try:
                m = re.search(pat, prose_part, flags=re.IGNORECASE)
            except re.error:
                continue
            if m:
                violations.append({
                    "rule_id": rule.get("id", "banned_room_word"),
                    "severity": "error",
                    "matched": m.group(0),
                    "learning_id": rule.get("learning_id", ""),
                    "message": f"Double-conditioning room word '{m.group(0)}' with @scene_ref active: {rule.get('reason', '')}",
                })

    # 5. Dialogue safety & hallucination audit inside the Flow prompt
    if dialogue_part:
        _, _, dlg_findings = lint_and_sanitize_flow_dialogue(dialogue_part, apply_safe_rewrites=False, guardrails=gr)
        for fnd in dlg_findings:
            if fnd["category"] == "phonetic_rewrite":
                violations.append({
                    "rule_id": fnd["rule_id"],
                    "severity": "error",
                    "learning_id": fnd.get("learning_id", ""),
                    "message": f"Unsanitized phonetic token remains in Flow dialogue: {fnd.get('reason', '')}",
                })
            elif fnd["severity"] == "error":
                violations.append({
                    "rule_id": fnd["rule_id"],
                    "severity": "error",
                    "matched": fnd.get("matched", []),
                    "learning_id": fnd.get("learning_id", ""),
                    "message": f"{fnd['category']}: {fnd.get('reason', '')}",
                })
            else:
                warnings.append({
                    "rule_id": fnd["rule_id"],
                    "severity": "warn",
                    "matched": fnd.get("matched", []),
                    "learning_id": fnd.get("learning_id", ""),
                    "message": f"{fnd['category']}: {fnd.get('reason', '')}",
                })

    advisories: List[Dict[str, Any]] = []
    if len(prose_part) > 120:
        low_prose = prose_part.lower()
        if any(g in low_prose for g in ("clear analytical hand gestures", "engaging expressive gestures matching the hook energy")):
            advisories.append({
                "rule_id": "flat_generic_choreography",
                "severity": "info",
                "learning_id": "#55",
                "message": "Action uses legacy flat phrasing; prefer 2-beat seated chest-level choreography + @Me vocal emotion arc.",
            })

    score = max(0, 100 - len(violations) * 20 - len(warnings) * 8)
    return {
        "passed": len(violations) == 0,
        "clean": len(violations) == 0 and len(warnings) == 0,
        "score": score,
        "char_count": len(text),
        "violations": violations,
        "warnings": warnings,
        "advisories": advisories,
    }


def _next_learning_number(log_path: Path) -> int:
    if not log_path.exists():
        return 1
    try:
        content = log_path.read_text(encoding="utf-8")
        nums = [int(m) for m in re.findall(r"##\s+Öğrenme\s+#(\d+)", content)]
        return (max(nums) + 1) if nums else 1
    except Exception:
        return 1


def register_learning_rule(
    category: str,
    pattern: str,
    reason: str,
    replacement: str = "",
    rule_id: str = "",
    learning_id: str = "",
    severity: str = "warn",
    label: str = "",
    title: str = "",
    guardrails_path: Optional[Path] = None,
    log_path: Optional[Path] = None,
    append_log: bool = True,
    test_sample: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Atomically adds/updates a machine-readable guardrail in guardrails.json,
    optionally appends a concise entry to self-learning-log.md, and validates
    the rule against an optional test sample.
    """
    valid_categories = {
        "phonetic_rewrite",
        "policy_risk",
        "hallucination_trigger",
        "banned_action",
        "banned_room_word",
        "first_2s_jargon",
        "mechanism_cta",
        "tech_calque",
        "custom",
    }
    if category not in valid_categories:
        raise ValueError(f"Unsupported learning category '{category}'. Valid: {sorted(valid_categories)}")

    # Validate regex (except mechanism_cta which is a plain uppercase token)
    if category != "mechanism_cta":
        try:
            re.compile(pattern, flags=re.IGNORECASE)
        except re.error as exc:
            raise ValueError(f"Invalid regex pattern '{pattern}': {exc}") from exc

    gr = load_guardrails(guardrails_path)
    lp = get_log_md_path(log_path)

    if not learning_id:
        learning_id = f"#{_next_learning_number(lp)}"

    slug = re.sub(r"[^a-z0-9]+", "_", (rule_id or pattern[:24]).lower()).strip("_") or "rule"
    resolved_id = rule_id or f"{category}_{slug}"

    action_taken = "added"
    if category == "mechanism_cta":
        token = pattern.strip().upper()
        words = gr.setdefault("script_copy", {}).setdefault("mechanism_cta_words", [])
        if token in words:
            action_taken = "already_present"
        else:
            words.append(token)
        entry_obj: Dict[str, Any] = {"token": token, "learning_id": learning_id, "reason": reason}
    else:
        entry_obj = {
            "id": resolved_id,
            "pattern": pattern,
            "learning_id": learning_id,
            "reason": reason,
        }
        if category == "phonetic_rewrite":
            entry_obj["mode"] = "literal"
            entry_obj["replacement"] = replacement
            entry_obj["severity"] = "auto_fix"
            target_list = gr.setdefault("flow_prompt", {}).setdefault("phonetic_rewrites", [])
        elif category == "policy_risk":
            entry_obj["replacement"] = replacement
            entry_obj["severity"] = severity or "warn"
            target_list = gr.setdefault("flow_prompt", {}).setdefault("policy_risk_patterns", [])
        elif category == "hallucination_trigger":
            entry_obj["replacement"] = replacement
            entry_obj["severity"] = severity or "warn"
            target_list = gr.setdefault("flow_prompt", {}).setdefault("hallucination_dialogue_triggers", [])
        elif category == "banned_action":
            entry_obj["replacement"] = replacement or "natural conversational hand gestures"
            target_list = gr.setdefault("flow_prompt", {}).setdefault("banned_action_phrases", [])
        elif category == "banned_room_word":
            target_list = gr.setdefault("flow_prompt", {}).setdefault("banned_room_words_with_scene_ref", [])
        elif category == "first_2s_jargon":
            entry_obj["label"] = label or "custom_jargon"
            target_list = gr.setdefault("script_copy", {}).setdefault("first_2s_jargon_patterns", [])
        elif category == "tech_calque":
            entry_obj["message"] = reason
            target_list = gr.setdefault("script_copy", {}).setdefault("tech_calque_patterns", [])
        else:
            entry_obj["replacement"] = replacement
            entry_obj["severity"] = severity or "warn"
            entry_obj["scope"] = "flow_dialogue"
            target_list = gr.setdefault("custom_rules", [])

        existing_idx = next(
            (i for i, r in enumerate(target_list) if r.get("id") == resolved_id or r.get("pattern") == pattern),
            None,
        )
        if existing_idx is not None:
            target_list[existing_idx] = entry_obj
            action_taken = "updated"
        else:
            target_list.append(entry_obj)

    saved_path = save_guardrails(gr, guardrails_path)

    log_appended = False
    if append_log and action_taken != "already_present":
        lp.parent.mkdir(parents=True, exist_ok=True)
        entry_title = title or f"Otomatik Kalkan ({category}: `{resolved_id}`)"
        md_block = (
            f"\n\n---\n\n## Öğrenme {learning_id} — {entry_title}\n"
            f"- **Kategori:** `{category}` (`guardrails.json` → `{resolved_id}`)\n"
            f"- **Desen / Kural:** `{pattern}`"
            + (f" → Güvenli karşılık: `{replacement}`" if replacement else "")
            + f"\n- **Kök Neden & Kalkan:** {reason}\n"
            f"- **Kayıt Tarihi:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
        )
        with open(lp, "a", encoding="utf-8") as lf:
            lf.write(md_block)
        log_appended = True

    sample_verification = None
    if test_sample is not None:
        if category in ("phonetic_rewrite", "policy_risk", "hallucination_trigger", "custom"):
            rewritten, notes, findings = lint_and_sanitize_flow_dialogue(
                test_sample, apply_safe_rewrites=bool(replacement), guardrails=gr
            )
            matched = any(f.get("rule_id") == resolved_id for f in findings)
            sample_verification = {
                "matched": matched,
                "rewritten": rewritten,
                "notes": notes,
            }
        elif category in ("banned_action", "banned_room_word"):
            lint_res = lint_flow_prompt(
                test_sample, has_scene_ref=(category == "banned_room_word"), guardrails=gr
            )
            matched = any(v.get("rule_id") == resolved_id for v in lint_res["violations"])
            sample_verification = {"matched": matched, "lint": lint_res}
        elif category == "mechanism_cta":
            matched = pattern.strip().upper() in test_sample.upper()
            sample_verification = {"matched": matched}
        else:
            matched = bool(re.search(pattern, test_sample, flags=re.IGNORECASE))
            sample_verification = {"matched": matched}

    return {
        "status": "OK",
        "action": action_taken,
        "category": category,
        "rule_id": resolved_id,
        "learning_id": learning_id,
        "guardrails_path": str(saved_path),
        "log_appended": log_appended,
        "rule": entry_obj,
        "sample_verification": sample_verification,
    }


# ---------------------------------------------------------------------------
# 2. AUTOMATIC TELEMETRY ENGINE (`telemetry/runs.jsonl`)
# ---------------------------------------------------------------------------

def record_run_event(
    event_type: str,
    project_dir: Optional[Path] = None,
    payload: Optional[Dict[str, Any]] = None,
    telemetry_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """Appends one structured JSONL telemetry record without ever failing the caller."""
    explicit_env = os.environ.get("SELF_LEARNING_TELEMETRY_PATH", "").strip()
    tp = get_telemetry_path(telemetry_path)
    proj_str = ""
    if project_dir is not None:
        try:
            proj_str = str(Path(project_dir).resolve().relative_to(WORKSPACE_ROOT.resolve()))
        except Exception:
            proj_str = str(project_dir)

    record = {
        "ts": datetime.now().isoformat(timespec="seconds"),
        "event": event_type,
        "project": proj_str,
        **(payload or {}),
    }
    # Never pollute production workspace telemetry during pytest unless explicitly directed
    if telemetry_path is None and not explicit_env and os.environ.get("PYTEST_CURRENT_TEST"):
        return record
    try:
        tp.parent.mkdir(parents=True, exist_ok=True)
        with open(tp, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    except Exception:
        pass
    return record


def load_telemetry_events(
    telemetry_path: Optional[Path] = None,
    last_n: Optional[int] = None,
    event_type: Optional[str] = None,
) -> List[Dict[str, Any]]:
    tp = get_telemetry_path(telemetry_path)
    if not tp.exists():
        return []
    events: List[Dict[str, Any]] = []
    with open(tp, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except Exception:
                continue
            if event_type and obj.get("event") != event_type:
                continue
            events.append(obj)
    if last_n and last_n > 0:
        return events[-last_n:]
    return events


def summarize_telemetry(
    telemetry_path: Optional[Path] = None,
    last_n: Optional[int] = None,
) -> Dict[str, Any]:
    events = load_telemetry_events(telemetry_path=telemetry_path, last_n=last_n)
    by_event = Counter(e.get("event", "unknown") for e in events)
    error_counts: Counter = Counter()
    verify_passed = 0
    verify_total = 0
    verify_scores: List[float] = []
    audit_passed = 0
    audit_total = 0
    audit_scores: List[float] = []
    refine_total = 0
    refine_recovered = 0
    style_scores: Dict[str, List[float]] = defaultdict(list)

    for ev in events:
        et = ev.get("event")
        for code in ev.get("error_codes", []) or []:
            error_counts[str(code)] += 1
        if et == "verify_part":
            verify_total += 1
            if ev.get("passed"):
                verify_passed += 1
            if isinstance(ev.get("fidelity_score"), (int, float)):
                verify_scores.append(float(ev["fidelity_score"]))
        elif et == "audit":
            audit_total += 1
            if ev.get("passed"):
                audit_passed += 1
            if isinstance(ev.get("composite_score"), (int, float)):
                audit_scores.append(float(ev["composite_score"]))
                if ev.get("edit_style"):
                    style_scores[str(ev["edit_style"])].append(float(ev["composite_score"]))
        elif et == "auto_refine":
            refine_total += 1
            if ev.get("improved") or ev.get("passed_after"):
                refine_recovered += 1

    guardrail_candidates = [
        {"error_code": code, "occurrences": cnt, "recommendation": f"Recurring failure ({cnt}x) — consider hardening via `orchestrate.py learn`."}
        for code, cnt in error_counts.most_common(10)
        if cnt >= 2
    ]

    return {
        "telemetry_file": str(get_telemetry_path(telemetry_path)),
        "total_events": len(events),
        "events_by_type": dict(by_event),
        "verify_part": {
            "total": verify_total,
            "passed": verify_passed,
            "pass_rate_pct": round(100.0 * verify_passed / verify_total, 1) if verify_total else None,
            "avg_fidelity": round(sum(verify_scores) / len(verify_scores), 1) if verify_scores else None,
        },
        "audit": {
            "total": audit_total,
            "passed": audit_passed,
            "pass_rate_pct": round(100.0 * audit_passed / audit_total, 1) if audit_total else None,
            "avg_score": round(sum(audit_scores) / len(audit_scores), 1) if audit_scores else None,
        },
        "auto_refine": {
            "attempts": refine_total,
            "recovered": refine_recovered,
            "recovery_rate_pct": round(100.0 * refine_recovered / refine_total, 1) if refine_total else None,
        },
        "avg_audit_score_by_edit_style": {
            k: round(sum(v) / len(v), 1) for k, v in style_scores.items()
        },
        "top_error_codes": [{"code": c, "count": n} for c, n in error_counts.most_common(10)],
        "guardrail_candidates": guardrail_candidates,
    }


# ---------------------------------------------------------------------------
# 3. POST-PUBLISH PERFORMANCE TRACKING & BAYESIAN CALIBRATION ENGINE
# ---------------------------------------------------------------------------

def compute_performance_index(metrics: Dict[str, Any], channel_median_views: float = 0.0) -> float:
    """
    Computes a normalized 0-100 Real-World Performance Index from social analytics:
      - Engagement quality (comments*3 + shares*4 + saves*3 + likes*1 per view)
      - Retention / completion (completion_pct, avg_watch_sec/duration_sec, retention_3s_pct)
      - Relative reach (views vs channel median or 5,000 baseline)
    Gracefully handles partially supplied fields.
    """
    views = max(0.0, float(metrics.get("views") or 0))
    likes = max(0.0, float(metrics.get("likes") or 0))
    comments = max(0.0, float(metrics.get("comments") or 0))
    shares = max(0.0, float(metrics.get("shares") or 0))
    saves = max(0.0, float(metrics.get("saves") or 0))
    dm_keywords = max(0.0, float(metrics.get("dm_keywords") or 0))

    # 1. Reach component (0-100): log ratio vs median (or 5k baseline)
    baseline = channel_median_views if channel_median_views > 0 else 5000.0
    if views > 0:
        ratio = views / max(1.0, baseline)
        # ratio=1.0 -> ~60, ratio=5x -> ~83, ratio=20x -> ~98, ratio=0.2x -> ~36
        reach_score = max(0.0, min(100.0, 60.0 + 30.0 * math.log10(max(0.01, ratio))))
    else:
        reach_score = 0.0

    # 2. Engagement quality component (0-100)
    # Weighted interactions: shares & comments/DM keywords are strongest viral signals
    weighted_eng = likes + 3.0 * max(comments, dm_keywords) + 4.0 * shares + 3.0 * saves
    if views > 0:
        eng_rate = weighted_eng / views  # 0.15 (15% weighted) is strong viral territory
        engagement_score = max(0.0, min(100.0, 100.0 * (1.0 - math.exp(-eng_rate / 0.10))))
    else:
        engagement_score = 0.0

    # 3. Retention component (0-100, optional if retention fields provided)
    ret_parts: List[float] = []
    comp_pct = metrics.get("completion_pct")
    if comp_pct is not None:
        ret_parts.append(max(0.0, min(100.0, float(comp_pct))))
    avg_watch = metrics.get("avg_watch_sec")
    dur = metrics.get("duration_sec")
    if avg_watch is not None and dur and float(dur) > 0:
        watch_ratio_pct = (float(avg_watch) / float(dur)) * 100.0
        # 100% APV maps to 85, 130% APV maps to 100
        ret_parts.append(max(0.0, min(100.0, watch_ratio_pct * 0.85)))
    ret_3s = metrics.get("retention_3s_pct")
    if ret_3s is not None:
        ret_parts.append(max(0.0, min(100.0, float(ret_3s))))

    if ret_parts:
        retention_score = sum(ret_parts) / len(ret_parts)
        composite = 0.40 * retention_score + 0.35 * engagement_score + 0.25 * reach_score
    else:
        composite = 0.60 * engagement_score + 0.40 * reach_score

    return round(max(0.0, min(100.0, composite)), 2)


def _load_json_dict(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            obj = json.load(f)
        return obj if isinstance(obj, dict) else {}
    except Exception:
        return {}


def record_performance_metrics(
    project_dir: Path,
    metrics: Dict[str, Any],
    telemetry_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Persists real-world post-publish analytics to `<project_dir>/performance.json`
    and cross-links them with the project's pre-publish virality report, edit style,
    and hook archetype for calibration.
    """
    pdir = Path(project_dir)
    pdir.mkdir(parents=True, exist_ok=True)

    virality = _load_json_dict(pdir / "virality_report.json")
    manifest = _load_json_dict(pdir / "prompts.json")
    config = _load_json_dict(pdir / "video_config.json")

    details = virality.get("details", {}) if isinstance(virality.get("details"), dict) else {}
    vir_eval = details.get("virality_evaluation", {}) if isinstance(details.get("virality_evaluation"), dict) else {}
    sub_scores = vir_eval.get("sub_scores", {}) if isinstance(vir_eval.get("sub_scores"), dict) else {}
    pred_score = virality.get("composite_score")
    if pred_score is None:
        pred_score = vir_eval.get("composite_virality_score")

    meta_dur = details.get("video_metadata", {}).get("duration") if isinstance(details.get("video_metadata"), dict) else None
    duration_sec = metrics.get("duration_sec") or meta_dur

    edit_style = (
        metrics.get("edit_style")
        or manifest.get("editing", {}).get("edit_style")
        or manifest.get("project", {}).get("edit_style")
        or config.get("edit_style")
        or "unknown"
    )
    hook_archetype = (
        metrics.get("hook_archetype")
        or manifest.get("project", {}).get("hook_archetype")
        or "unknown"
    )
    platform = (metrics.get("platform") or "instagram_reels").strip().lower()

    clean_metrics = {
        "platform": platform,
        "views": int(metrics.get("views") or 0),
        "likes": int(metrics.get("likes") or 0),
        "comments": int(metrics.get("comments") or 0),
        "shares": int(metrics.get("shares") or 0),
        "saves": int(metrics.get("saves") or 0),
        "dm_keywords": int(metrics.get("dm_keywords") or 0),
        "avg_watch_sec": float(metrics["avg_watch_sec"]) if metrics.get("avg_watch_sec") is not None else None,
        "duration_sec": float(duration_sec) if duration_sec is not None else None,
        "retention_3s_pct": float(metrics["retention_3s_pct"]) if metrics.get("retention_3s_pct") is not None else None,
        "completion_pct": float(metrics["completion_pct"]) if metrics.get("completion_pct") is not None else None,
        "posted_at": metrics.get("posted_at") or datetime.now().strftime("%Y-%m-%d"),
        "notes": metrics.get("notes") or "",
    }
    perf_index = compute_performance_index(clean_metrics)

    perf_path = pdir / "performance.json"
    existing = _load_json_dict(perf_path)
    platforms_map = existing.get("platforms", {}) if isinstance(existing.get("platforms"), dict) else {}
    platforms_map[platform] = {**clean_metrics, "performance_index": perf_index, "recorded_at": datetime.now().isoformat(timespec="seconds")}

    record = {
        "schema_version": "1.0",
        "updated_at": datetime.now().isoformat(timespec="seconds"),
        "project_name": pdir.name,
        "edit_style": edit_style,
        "hook_archetype": hook_archetype,
        "predicted_virality_score": pred_score,
        "predicted_sub_scores": sub_scores,
        "primary_platform": platform,
        "latest_metrics": clean_metrics,
        "performance_index": perf_index,
        "platforms": platforms_map,
    }
    with open(perf_path, "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2, ensure_ascii=False)

    record_run_event(
        "performance",
        project_dir=pdir,
        payload={
            "platform": platform,
            "edit_style": edit_style,
            "hook_archetype": hook_archetype,
            "views": clean_metrics["views"],
            "comments": clean_metrics["comments"],
            "shares": clean_metrics["shares"],
            "saves": clean_metrics["saves"],
            "performance_index": perf_index,
            "predicted_virality_score": pred_score,
        },
        telemetry_path=telemetry_path,
    )
    return record


def import_performance_csv(
    csv_path: Path,
    projects_root: Optional[Path] = None,
    telemetry_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """Bulk imports social metrics CSV rows into per-project `performance.json` files."""
    cpath = Path(csv_path)
    if not cpath.exists():
        raise FileNotFoundError(f"CSV not found: {cpath}")
    proot = Path(projects_root) if projects_root else (WORKSPACE_ROOT / "projects")

    imported = []
    skipped = []
    with open(cpath, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader, start=1):
            raw_dir = (row.get("project_dir") or row.get("project") or row.get("dir") or "").strip()
            if not raw_dir:
                skipped.append({"row": idx, "reason": "missing project_dir/project column"})
                continue
            cand = Path(raw_dir)
            if not cand.is_absolute():
                if (proot / cand).exists():
                    cand = proot / cand
                elif (WORKSPACE_ROOT / cand).exists():
                    cand = WORKSPACE_ROOT / cand
                else:
                    cand = proot / cand

            def _opt_float(key: str) -> Optional[float]:
                v = (row.get(key) or "").strip()
                return float(v) if v != "" else None

            def _opt_int(key: str) -> int:
                v = (row.get(key) or "").strip()
                return int(float(v)) if v != "" else 0

            metrics = {
                "platform": (row.get("platform") or "instagram_reels").strip(),
                "views": _opt_int("views"),
                "likes": _opt_int("likes"),
                "comments": _opt_int("comments"),
                "shares": _opt_int("shares"),
                "saves": _opt_int("saves"),
                "dm_keywords": _opt_int("dm_keywords"),
                "avg_watch_sec": _opt_float("avg_watch_sec"),
                "duration_sec": _opt_float("duration_sec"),
                "retention_3s_pct": _opt_float("retention_3s_pct"),
                "completion_pct": _opt_float("completion_pct"),
                "edit_style": (row.get("edit_style") or "").strip() or None,
                "hook_archetype": (row.get("hook_archetype") or "").strip() or None,
                "posted_at": (row.get("posted_at") or "").strip() or None,
                "notes": (row.get("notes") or "").strip(),
            }
            rec = record_performance_metrics(cand, metrics, telemetry_path=telemetry_path)
            imported.append({"project": str(cand), "performance_index": rec["performance_index"]})

    return {"imported_count": len(imported), "skipped_count": len(skipped), "imported": imported, "skipped": skipped}


def _pearson_corr(xs: List[float], ys: List[float]) -> float:
    n = len(xs)
    if n < 2 or len(ys) != n:
        return 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den_x = math.sqrt(sum((x - mx) ** 2 for x in xs))
    den_y = math.sqrt(sum((y - my) ** 2 for y in ys))
    if den_x < 1e-9 or den_y < 1e-9:
        return 0.0
    return round(max(-1.0, min(1.0, num / (den_x * den_y))), 4)


def _rank_values(vals: List[float]) -> List[float]:
    indexed = sorted(enumerate(vals), key=lambda pair: pair[1])
    ranks = [0.0] * len(vals)
    i = 0
    while i < len(indexed):
        j = i
        while j + 1 < len(indexed) and indexed[j + 1][1] == indexed[i][1]:
            j += 1
        avg_rank = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[indexed[k][0]] = avg_rank
        i = j + 1
    return ranks


def _spearman_corr(xs: List[float], ys: List[float]) -> float:
    if len(xs) < 2 or len(ys) != len(xs):
        return 0.0
    return _pearson_corr(_rank_values(xs), _rank_values(ys))


def discover_performance_records(projects_root: Optional[Path] = None) -> List[Dict[str, Any]]:
    proot = Path(projects_root) if projects_root else (WORKSPACE_ROOT / "projects")
    if not proot.exists():
        return []
    records: List[Dict[str, Any]] = []
    for perf_file in sorted(proot.rglob("performance.json")):
        rec = _load_json_dict(perf_file)
        if not rec:
            continue
        rec = dict(rec)
        rec.setdefault("_project_dir", str(perf_file.parent))
        records.append(rec)
    return records


def compute_channel_calibration(
    projects_root: Optional[Path] = None,
    records: Optional[List[Dict[str, Any]]] = None,
    min_samples: int = 3,
    apply: bool = False,
    force: bool = False,
    calibration_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Correlates pre-publish virality sub-scores with real post-publish performance,
    computes Bayesian-shrunk calibrated weights, and ranks winning edit_styles & hook_archetypes.
    """
    recs = list(records) if records is not None else discover_performance_records(projects_root)
    n = len(recs)

    # Re-normalize performance index relative to channel median views
    all_views = sorted(
        float((r.get("latest_metrics") or {}).get("views") or 0)
        for r in recs
        if float((r.get("latest_metrics") or {}).get("views") or 0) > 0
    )
    median_views = 0.0
    if all_views:
        mid = len(all_views) // 2
        median_views = all_views[mid] if len(all_views) % 2 == 1 else (all_views[mid - 1] + all_views[mid]) / 2.0

    enriched: List[Dict[str, Any]] = []
    for r in recs:
        m = r.get("latest_metrics") or {}
        idx = compute_performance_index(m, channel_median_views=median_views) if m else float(r.get("performance_index") or 0.0)
        enriched.append({**r, "_norm_perf_index": idx})

    # Overall Predicted vs Actual correlation
    pred_pairs = [
        (float(r["predicted_virality_score"]), float(r["_norm_perf_index"]))
        for r in enriched
        if r.get("predicted_virality_score") is not None
    ]
    overall_pearson = _pearson_corr([p[0] for p in pred_pairs], [p[1] for p in pred_pairs]) if len(pred_pairs) >= 2 else 0.0
    overall_spearman = _spearman_corr([p[0] for p in pred_pairs], [p[1] for p in pred_pairs]) if len(pred_pairs) >= 2 else 0.0

    # Per sub-score correlations
    sub_corrs: Dict[str, Dict[str, Any]] = {}
    empirical_signal: Dict[str, float] = {}
    for key in SUBSCORE_KEYS:
        pairs = [
            (float(r["predicted_sub_scores"][key]), float(r["_norm_perf_index"]))
            for r in enriched
            if isinstance(r.get("predicted_sub_scores"), dict) and r["predicted_sub_scores"].get(key) is not None
        ]
        p_corr = _pearson_corr([p[0] for p in pairs], [p[1] for p in pairs]) if len(pairs) >= 2 else 0.0
        s_corr = _spearman_corr([p[0] for p in pairs], [p[1] for p in pairs]) if len(pairs) >= 2 else 0.0
        sub_corrs[key] = {"samples": len(pairs), "pearson": p_corr, "spearman": s_corr}
        # Map correlation [-1, +1] to positive weight signal centered around default prior
        empirical_signal[key] = max(0.05, 0.5 * (p_corr + s_corr) + 0.5)

    # Bayesian shrinkage from prior defaults toward empirical correlation signal
    prior_weights = dict(DEFAULT_VIRALITY_WEIGHTS)
    emp_total = sum(empirical_signal.values()) or 1.0
    emp_norm = {k: v / emp_total for k, v in empirical_signal.items()}

    calibrated_weights: Dict[str, float] = {}
    alpha = min(0.50, n / (n + 15.0)) if n >= min_samples else 0.0
    for k in SUBSCORE_KEYS:
        blended = (1.0 - alpha) * prior_weights[k] + alpha * emp_norm[k]
        calibrated_weights[k] = max(0.03, min(0.45, blended))
    w_sum = sum(calibrated_weights.values()) or 1.0
    calibrated_weights = {k: round(v / w_sum, 4) for k, v in calibrated_weights.items()}

    # Channel winners by edit_style and hook_archetype
    channel_avg_perf = (sum(r["_norm_perf_index"] for r in enriched) / n) if n else 0.0

    def _rank_group(field: str) -> List[Dict[str, Any]]:
        buckets: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        for r in enriched:
            val = str(r.get(field) or "unknown").strip()
            if val and val != "unknown":
                buckets[val].append(r)
        ranked = []
        for val, items in buckets.items():
            avg_p = sum(i["_norm_perf_index"] for i in items) / len(items)
            avg_v = sum(float((i.get("latest_metrics") or {}).get("views") or 0) for i in items) / len(items)
            avg_c = sum(float((i.get("latest_metrics") or {}).get("comments") or 0) for i in items) / len(items)
            avg_sh = sum(float((i.get("latest_metrics") or {}).get("shares") or 0) for i in items) / len(items)
            lift = round(avg_p / channel_avg_perf, 2) if channel_avg_perf > 0 else 1.0
            ranked.append({
                field: val,
                "samples": len(items),
                "avg_performance_index": round(avg_p, 1),
                "avg_views": int(round(avg_v)),
                "avg_comments": round(avg_c, 1),
                "avg_shares": round(avg_sh, 1),
                "lift_vs_channel_avg": lift,
            })
        return sorted(ranked, key=lambda d: (d["avg_performance_index"], d["samples"]), reverse=True)

    by_style = _rank_group("edit_style")
    by_hook = _rank_group("hook_archetype")

    sufficient = n >= min_samples
    result = {
        "schema_version": "1.0",
        "calibrated_at": datetime.now().isoformat(timespec="seconds"),
        "active": bool(apply and (sufficient or force)),
        "sample_count": n,
        "min_samples_required": min_samples,
        "sufficient_samples": sufficient,
        "channel_median_views": int(round(median_views)),
        "channel_avg_performance_index": round(channel_avg_perf, 1),
        "shrinkage_alpha": round(alpha, 3),
        "predicted_vs_actual": {
            "paired_samples": len(pred_pairs),
            "pearson": overall_pearson,
            "spearman": overall_spearman,
        },
        "sub_score_correlations": sub_corrs,
        "default_weights": prior_weights,
        "weights": calibrated_weights,
        "channel_winners": {
            "by_edit_style": by_style,
            "by_hook_archetype": by_hook,
            "top_edit_style": by_style[0]["edit_style"] if by_style else None,
            "top_hook_archetype": by_hook[0]["hook_archetype"] if by_hook else None,
        },
    }

    if apply and (sufficient or force):
        cpath = get_calibration_path(calibration_path)
        cpath.parent.mkdir(parents=True, exist_ok=True)
        with open(cpath, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        result["saved_to"] = str(cpath)

    return result


def load_calibrated_weights(calibration_path: Optional[Path] = None) -> Dict[str, Any]:
    """Loads active calibrated weights and channel winners if present."""
    cpath = get_calibration_path(calibration_path)
    data = _load_json_dict(cpath)
    if not data:
        return {"active": False, "weights": dict(DEFAULT_VIRALITY_WEIGHTS), "channel_winners": {}}
    weights = data.get("weights", {})
    if not isinstance(weights, dict) or not all(k in weights for k in SUBSCORE_KEYS):
        weights = dict(DEFAULT_VIRALITY_WEIGHTS)
    return {
        "active": bool(data.get("active", False)),
        "sample_count": int(data.get("sample_count", 0)),
        "weights": weights,
        "channel_winners": data.get("channel_winners", {}) or {},
        "calibrated_at": data.get("calibrated_at"),
    }


# ---------------------------------------------------------------------------
# 4. CLOSED-LOOP AUTO-REFINE & DETERMINISTIC PROMPT AUTO-REPAIR
# ---------------------------------------------------------------------------

def extract_audit_diagnostic_codes(audit_report: Dict[str, Any], min_score: int = 90) -> List[Dict[str, Any]]:
    """
    Translates a `video-virality-predictor` JSON report into canonical machine diagnostic
    codes + deterministic remediation directives for closed-loop auto-refinement.
    """
    if not isinstance(audit_report, dict):
        return []
    # Support both raw analyze_video.py output and orchestrator virality_report.json wrapper
    details = audit_report.get("details") if isinstance(audit_report.get("details"), dict) else audit_report
    vir = details.get("virality_evaluation", {}) if isinstance(details.get("virality_evaluation"), dict) else {}
    subs = vir.get("sub_scores", {}) if isinstance(vir.get("sub_scores"), dict) else {}
    silence = details.get("hook_silence_analysis", {}) if isinstance(details.get("hook_silence_analysis"), dict) else {}
    pacing = details.get("pacing_analysis", {}) if isinstance(details.get("pacing_analysis"), dict) else {}
    motion = details.get("motion_energy_analysis", {}) if isinstance(details.get("motion_energy_analysis"), dict) else {}
    loudness = details.get("audio_ebur128", {}) if isinstance(details.get("audio_ebur128"), dict) else {}
    safe_zone = details.get("safe_zone_analysis", {}) if isinstance(details.get("safe_zone_analysis"), dict) else {}
    loop = details.get("infinite_loop_analysis", {}) if isinstance(details.get("infinite_loop_analysis"), dict) else {}
    retention = details.get("retention_engineering_analysis", {}) if isinstance(details.get("retention_engineering_analysis"), dict) else {}
    hook_copy = retention.get("hook_copy_quality", {}) if isinstance(retention.get("hook_copy_quality"), dict) else {}
    skip_audit = details.get("skip_rate_audit", {}) if isinstance(details.get("skip_rate_audit"), dict) else {}

    diags: List[Dict[str, Any]] = []

    if skip_audit.get("hook_focal_zone_status") == "EMPTY_HOOK_FOCAL_ZONE":
        diags.append({
            "code": "EMPTY_HOOK_FOCAL_ZONE",
            "auto_fixable": False,
            "action": "stack_upper_center_visual_and_headline_pill",
            "value": skip_audit.get("focal_sharpness_mean"),
            "message": "0-1s upper-center focal zone (Y: 12%..56%, X: 14%..86%) lacks visual proof/headline contrast -> HIGH skip-rate risk; stack proof card + 3-6w native curiosity pill above forehead.",
        })

    if skip_audit.get("verbal_hook_status") == "SLOW_VERBAL_HOOK":
        diags.append({
            "code": "SLOW_VERBAL_HOOK",
            "auto_fixable": False,
            "action": "compress_opening_hook_sentence",
            "value": skip_audit.get("first_sentence_words"),
            "message": f"Opening sentence is {skip_audit.get('first_sentence_words')} words (>15w); compress verbal hook to <=10-12 words (<=2.2s).",
        })

    if skip_audit.get("sawtooth_rehook_status") == "LOW_REHOOK_CADENCE":
        diags.append({
            "code": "LOW_REHOOK_CADENCE",
            "auto_fixable": False,
            "action": "add_sawtooth_rehooks",
            "value": skip_audit.get("sawtooth_rehook_count"),
            "message": "Low sawtooth re-hook cadence detected; inject mid-video twist/curiosity reset phrases ('ama asıl...', 'işte fark burada...').",
        })

    ac = skip_audit.get("audio_dynamic_contrast") or {}
    if ac.get("status") == "FLAT_AUDIO_ENVELOPE":
        diags.append({
            "code": "FLAT_AUDIO_ENVELOPE",
            "auto_fixable": True,
            "action": "apply_audio_bed_engine_dynamics",
            "value": ac.get("rms_spread_db"),
            "message": f"Flat audio envelope ({ac.get('rms_spread_db')} dB < 4.5 dB); layer escalating build-up music + pre-reveal silence drops + risers via audio_bed_engine.py.",
        })

    speech_onset = float(silence.get("speech_onset_sec") or 0.0)
    if silence.get("dead_air_at_start") or speech_onset > 0.15:
        diags.append({
            "code": "SPEECH_ONSET_LATE",
            "auto_fixable": True,
            "action": "trim_leading_dead_air",
            "value": speech_onset,
            "message": f"Speech onset delayed ({speech_onset:.3f}s > 0.15s); apply frame-aligned head silence trim.",
        })

    if silence.get("has_long_internal_pause") or float(silence.get("max_internal_silence_sec") or 0.0) >= 0.38:
        diags.append({
            "code": "INTERNAL_SILENCE_GAP",
            "auto_fixable": True,
            "action": "enable_tighten_gaps",
            "value": float(silence.get("max_internal_silence_sec") or 0.0),
            "message": "Long internal silence pause detected; enable `--tighten-gaps`.",
        })

    if int(subs.get("pacing_motion_score", 100)) < 85 or float(pacing.get("avg_shot_duration_sec") or 0.0) > 2.4:
        diags.append({
            "code": "LOW_PACING",
            "auto_fixable": True,
            "action": "enable_tighten_gaps",
            "value": pacing.get("avg_shot_duration_sec"),
            "message": f"Pacing below optimal (avg shot={pacing.get('avg_shot_duration_sec')}s); tighten gaps / shorten shot windows.",
        })

    if len(motion.get("static_retention_sinks", []) or []) > 0:
        diags.append({
            "code": "STATIC_RETENTION_SINK",
            "auto_fixable": False,
            "action": "add_visual_interrupt",
            "value": len(motion.get("static_retention_sinks", [])),
            "message": "Static retention sink >= 2.0s detected; inject zoom cut or B-roll pattern interrupt.",
        })

    if loudness.get("loudness_compliance") not in (None, "OPTIMAL", "NO_AUDIO"):
        diags.append({
            "code": "AUDIO_LOUDNESS_OFF",
            "auto_fixable": True,
            "action": "enforce_ebur128",
            "value": loudness.get("integrated_lufs"),
            "message": f"Audio loudness {loudness.get('integrated_lufs')} LUFS ({loudness.get('loudness_compliance')}); enforce EBU R128 -14 LUFS.",
        })

    if int(safe_zone.get("edge_clip_violations") or 0) > 0:
        diags.append({
            "code": "EDGE_CLIP",
            "auto_fixable": False,
            "action": "fix_layout_margins",
            "value": int(safe_zone.get("edge_clip_violations") or 0),
            "message": "Canvas edge-clipped text/card detected; constrain overlays inside X: 40..1040.",
        })
    elif int(safe_zone.get("violations_found") or 0) > 0:
        diags.append({
            "code": "SAFE_ZONE_OCCLUSION",
            "auto_fixable": False,
            "action": "fix_safe_zone_layout",
            "value": int(safe_zone.get("violations_found") or 0),
            "message": "Safe-zone overlap detected; move HUD/subtitles out of top 15% and bottom 25% UI zones.",
        })

    if hook_copy.get("status") == "ANALYZED" and not hook_copy.get("first_2s_clean", True):
        diags.append({
            "code": "FIRST_2S_JARGON",
            "auto_fixable": False,
            "action": "rewrite_hook_copy",
            "value": hook_copy.get("first_2s_jargon_hits", []),
            "message": "First-2s technical jargon detected in script opening.",
        })

    if hook_copy.get("mechanism_cta_warning"):
        diags.append({
            "code": "MECHANISM_CTA",
            "auto_fixable": False,
            "action": "rewrite_cta_desire_word",
            "value": hook_copy.get("mechanism_cta_warning"),
            "message": str(hook_copy.get("mechanism_cta_warning")),
        })

    if int(loop.get("composite_loop_score", 100)) < 65:
        diags.append({
            "code": "LOW_LOOP_SCORE",
            "auto_fixable": False,
            "action": "improve_loop_seam",
            "value": loop.get("composite_loop_score"),
            "message": "Infinite loop continuity below 65; ensure natural loop bridge and exact frame-grid end.",
        })

    return diags


def trim_leading_dead_air(
    clip_path: Path,
    onset_sec: float,
    fps: int = 30,
    backup: bool = True,
) -> Dict[str, Any]:
    """
    Trims frame-aligned leading dead air from a raw clip (`n * 1/fps`) using FFmpeg.
    Never modifies clip if trim amount < 1 frame or > 1.5s (safety guard).
    """
    cpath = Path(clip_path)
    if not cpath.exists():
        return {"trimmed": False, "reason": "clip_not_found"}
    target_trim = max(0.0, float(onset_sec) - 0.02)
    frames = int(round(target_trim * fps))
    if frames < 1:
        return {"trimmed": False, "reason": "onset_already_clean", "frames": 0}
    trim_sec = round(frames / float(fps), 4)
    if trim_sec > 1.5:
        return {"trimmed": False, "reason": "trim_exceeds_safety_cap_1.5s", "trim_sec": trim_sec}

    backup_path = cpath.with_name(f"{cpath.stem}_raw_backup{cpath.suffix}")
    if backup and not backup_path.exists():
        shutil.copy2(cpath, backup_path)

    tmp_out = cpath.with_name(f"{cpath.stem}_trimmed_tmp{cpath.suffix}")
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{trim_sec:.4f}",
        "-i", str(cpath),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart",
        str(tmp_out),
    ]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0 or not tmp_out.exists():
        if tmp_out.exists():
            tmp_out.unlink()
        return {"trimmed": False, "reason": f"ffmpeg_error: {proc.stderr.strip()[:200]}"}

    shutil.move(str(tmp_out), str(cpath))
    return {
        "trimmed": True,
        "clip": str(cpath),
        "backup": str(backup_path) if backup else None,
        "trimmed_frames": frames,
        "trimmed_sec": trim_sec,
    }


def trim_leading_dead_air_audio(
    audio_path: Path,
    onset_sec: float,
    fps: int = 30,
    backup: bool = True,
) -> Dict[str, Any]:
    """
    Trims frame-aligned leading dead air (`n * 1/fps`) from a HyperFrames / TTS master audio file
    (.wav/.m4a/.mp3) using FFmpeg. Safety-capped at 1.5s.
    """
    apath = Path(audio_path)
    if not apath.exists():
        return {"trimmed": False, "reason": "audio_not_found"}
    target_trim = max(0.0, float(onset_sec) - 0.02)
    frames = int(round(target_trim * fps))
    if frames < 1:
        return {"trimmed": False, "reason": "onset_already_clean", "frames": 0}
    trim_sec = round(frames / float(fps), 4)
    if trim_sec > 1.5:
        return {"trimmed": False, "reason": "trim_exceeds_safety_cap_1.5s", "trim_sec": trim_sec}

    backup_path = apath.with_name(f"{apath.stem}_raw_backup{apath.suffix}")
    if backup and not backup_path.exists():
        shutil.copy2(apath, backup_path)

    tmp_out = apath.with_name(f"{apath.stem}_trimmed_tmp{apath.suffix}")
    suffix = apath.suffix.lower()
    codec_args = ["-c:a", "pcm_s16le", "-ar", "48000"] if suffix == ".wav" else ["-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{trim_sec:.4f}",
        "-i", str(apath),
        *codec_args,
        str(tmp_out),
    ]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0 or not tmp_out.exists():
        if tmp_out.exists():
            tmp_out.unlink()
        return {"trimmed": False, "reason": f"ffmpeg_error: {proc.stderr.strip()[:200]}"}

    shutil.move(str(tmp_out), str(apath))
    return {
        "trimmed": True,
        "audio": str(apath),
        "backup": str(backup_path) if backup else None,
        "trimmed_frames": frames,
        "trimmed_sec": trim_sec,
    }


def rewrite_prompt_for_retry(
    part_entry: Dict[str, Any],
    error_codes: List[str],
    guardrails: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Deterministically repairs a failed part's Google Flow prompt using guardrails.json
    based on concrete failure codes from `verify-part` or Flow moderation rejection.
    """
    gr = guardrails or load_guardrails()
    fp = gr.get("flow_prompt", {})
    codes = {str(c).strip().upper() for c in (error_codes or []) if str(c).strip()}

    orig_prompt = str(part_entry.get("google_flow_prompt") or "")
    orig_dialogue = str(part_entry.get("script_line") or "")
    repaired_prompt = orig_prompt
    repaired_dialogue = orig_dialogue
    applied_fixes: List[str] = []

    # 1. Always sanitize dialogue with safe rewrites when policy or hallucination error occurred
    apply_safe = bool(
        codes & {
            "POLICY_REJECTED",
            "ROOM_DETAILS_OR_ITEMS_DRIFT",
            "GEMINI_HALLUCINATION_DETECTED",
            "CAMERA_ANGLE_OR_ROOM_DRIFT",
        }
    )
    sanitized_dlg, dlg_notes, _ = lint_and_sanitize_flow_dialogue(
        repaired_dialogue, apply_safe_rewrites=apply_safe, guardrails=gr
    )
    if sanitized_dlg != repaired_dialogue:
        repaired_dialogue = sanitized_dlg
        applied_fixes.extend(dlg_notes)

    # 2. Policy-specific Turkish Flow hardening (Learning #15, #22, #33, #61)
    if "POLICY_REJECTED" in codes:
        # Turkish-safe Title-Case (avoids Python's 'İ'.lower() -> 'i\u0307' bug on ÜRETİM -> Üreti̇m)
        def _tr_lower(s: str) -> str:
            return s.replace("İ", "i").replace("I", "ı").lower()

        def _decap(m: re.Match) -> str:
            w = m.group(0)
            return w[:1] + _tr_lower(w[1:])

        decap_dlg, n_cap = re.subn(r"\b[A-ZÇĞİÖŞÜ]{4,}\b", _decap, repaired_dialogue)
        if n_cap > 0:
            repaired_dialogue = decap_dlg
            applied_fixes.append("policy_decap: converted ALL-CAPS words in Flow dialogue to Turkish-safe Title-Case (Öğrenme #15/#61)")
        if "--" in repaired_dialogue:
            repaired_dialogue = repaired_dialogue.replace("--", "...")
            applied_fixes.append("policy_punctuation: replaced '--' with '...' in Flow dialogue (Öğrenme #33)")

        # Learning #61: Replace imperative "yoruma <Keyword> yaz!" with natural solicitation-safe CTA
        cta_dlg, n_cta = re.subn(
            r"(?:hemen\s+(?:şimdi\s+)?)?(?:şimdi\s+)?yoruma\s+([A-Za-zÇĞİÖŞÜçğıöşü]+)\s+yaz(?:[!.,]*)",
            r"aşağıya \1 yazman yeterli.",
            repaired_dialogue,
            flags=re.IGNORECASE,
        )
        if n_cta > 0:
            repaired_dialogue = cta_dlg
            applied_fixes.append("policy_cta_soften: softened 'yoruma <X> yaz' -> 'aşağıya <X> yazman yeterli' (Öğrenme #61)")

        # Strip loop intonation trailing hints in English choreography/speaker lines if POLICY_REJECTED hit
        for eng_pat, eng_rep, tag in (
            (r"\bRising unfinished (?:pitch|tone) on final word for(?: seamless)? loop\.?", "", "loop_hint_removed"),
            (r"\bsettling calmly to neutral(?: seated)? pose(?: at end)?\.?", "calm natural ending posture.", "calm_settle_softened"),
        ):
            cleaned_eng, n_eng = re.subn(eng_pat, eng_rep, repaired_prompt, flags=re.IGNORECASE)
            if n_eng > 0:
                repaired_prompt = cleaned_eng
                applied_fixes.append(f"policy_prose_{tag}: sanitized English CTA/loop phrasing (Öğrenme #61)")

    # 3. Strip banned action phrases from prompt prose (Learning #9, #21, #58, #59)
    split_match = re.search(r"(?:Exact verbatim )?Turkish dialogue:\s*", repaired_prompt, flags=re.IGNORECASE)
    dialogue_header = split_match.group(0).strip() if split_match else "Exact verbatim Turkish dialogue:"
    if split_match:
        prose = repaired_prompt[: split_match.start()].rstrip()
        prompt_dialogue = repaired_prompt[split_match.end():].strip()
    else:
        prose = repaired_prompt
        prompt_dialogue = ""

    cleaned_prose, action_fixes = sanitize_action_summary(prose, guardrails=gr)
    if action_fixes:
        prose = cleaned_prose
        applied_fixes.extend([f"action_sanitized: '{f['matched']}' -> '{f['replaced_with']}'" for f in action_fixes])

    # 4. Room/object drift or hallucination hardening (Learning #1, #11, #14, #21)
    if codes & {"ROOM_DETAILS_OR_ITEMS_DRIFT", "GEMINI_HALLUCINATION_DETECTED", "CAMERA_ANGLE_OR_ROOM_DRIFT"}:
        for rule in fp.get("banned_room_words_with_scene_ref", []):
            pat = rule.get("pattern", "")
            if pat and re.search(pat, prose, flags=re.IGNORECASE):
                prose = re.sub(pat, "", prose, flags=re.IGNORECASE)
                applied_fixes.append(f"stripped_room_word: [{rule.get('id')}]")
        # Never contradict a zoom the prompt itself asks for ('crash zoom', 'push-in', 'punch-in').
        has_intended_zoom = bool(re.search(r"\b(?:crash\s+zoom|zoom\s+into|push-?in|punch-?in|pull-?out)\b", prose, flags=re.IGNORECASE))
        lock_add = (
            "NEVER pan up, NEVER rotate framing, NEVER invent extra items."
            if has_intended_zoom
            else "NEVER zoom tighter, NEVER pan up, NEVER rotate framing, NEVER invent extra items."
        )
        if "never pan up" not in prose.lower():
            prose = prose.rstrip(". ") + ". " + lock_add
            applied_fixes.append("hardened_visual_lock: added NEVER pan up / NEVER invent extra items" + ("" if has_intended_zoom else " / NEVER zoom tighter"))

    # 5. Character identity drift hardening (Learning #31)
    if "CHARACTER_IDENTITY_DRIFT_OR_VISION_FAIL" in codes:
        char_add = "AUDIO VOICE CLONE ONLY — NEVER copy face, hairstyle, hairline, or head shape from @Me; lock 100% facial geometry to the attached reference image."
        if "never copy face" not in prose.lower():
            prose = prose.rstrip(". ") + ". " + char_add
            applied_fixes.append("hardened_character_lock: enforced strict @Me AUDIO VOICE CLONE ONLY separation")

    # 6. Mirrored layout hardening (Learning #9)
    if "LAYOUT_MIRRORED" in codes:
        mirror_add = "STRICT NON-MIRRORED LAYOUT: Preserve exact left-to-right orientation of the attached reference image; NEVER flip or mirror sides."
        if "strict non-mirrored layout" not in prose.lower():
            prose = prose.rstrip(". ") + ". " + mirror_add
            applied_fixes.append("hardened_mirror_lock: added STRICT NON-MIRRORED LAYOUT")

    # 7. Speech onset lag hardening (Learning #7, #21)
    if "EXCESSIVE_SPEECH_ONSET_LAG" in codes:
        lag_add = "Start speaking immediately at 00:00.00 on Frame 0 with ZERO inhale pause or delay."
        if "zero inhale pause" not in prose.lower():
            prose = prose.rstrip(". ") + ". " + lag_add
            applied_fixes.append("hardened_onset_lock: enforced 00:00.00 Frame 0 zero-delay start")

    # 8. Guardrail clauses the prompt must always carry (e.g. 'STRICTLY NO on-screen text'); idempotent.
    for clause in fp.get("required_clauses", []):
        if clause and clause.lower() not in prose.lower() and clause.lower() not in repaired_prompt.lower():
            add = "STRICTLY NO on-screen text, NO subtitles, NO captions." if clause.lower() == "strictly no on-screen text" else clause.rstrip(". ") + "."
            prose = prose.rstrip(". ") + ". " + add
            applied_fixes.append(f"required_clause_added: '{clause}'")

    prose = re.sub(r"[ \t]{2,}", " ", prose).strip()
    if split_match:
        sep = "\n" if "\n" in prose else " "
        dialogue_text = f'"{repaired_dialogue}"' if repaired_dialogue else prompt_dialogue
        repaired_prompt = f"{prose}{sep}{dialogue_header} {dialogue_text}"
    else:
        # Legacy prompts carry the dialogue inline ("Speech delivery: '...'"): swap it in place instead of
        # appending a second copy under a new header.
        inline_before = lint_and_sanitize_flow_dialogue(orig_dialogue, apply_safe_rewrites=False, guardrails=gr)[0]
        if repaired_dialogue and inline_before and inline_before != repaired_dialogue and inline_before in prose:
            prose = prose.replace(inline_before, repaired_dialogue)
        repaired_prompt = prose

    return {
        "original_prompt": orig_prompt,
        "repaired_prompt": repaired_prompt,
        "original_dialogue": orig_dialogue,
        "repaired_dialogue": repaired_dialogue,
        "applied_fixes": applied_fixes,
        "changed": (repaired_prompt != orig_prompt),
        "lint_after": lint_flow_prompt(repaired_prompt, has_scene_ref=bool(part_entry.get("scene_ref")), guardrails=gr),
    }
