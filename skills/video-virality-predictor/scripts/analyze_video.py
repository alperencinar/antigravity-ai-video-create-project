#!/usr/bin/env python3
"""
video-virality-predictor (v3.0.0): Autonomous Short-Form Video Virality, Skip-Rate & Retention Engine
Specialized for TikTok, Instagram Reels, and YouTube Shorts (9:16 Vertical)

Upgrades through v3.0:
- Honest 4-Channel Skip-Rate Audit (`audit_skip_rate_and_hook_channels`):
  * Upper-Center Hook Focal-Zone Saliency (Y: 12%..56%, X: 14%..86% at 0.0s & 0.8s) -> catches EMPTY_HOOK_FOCAL_ZONE!
  * Verbal Hook Compression (first sentence <= 12w) & Sawtooth Re-Hook Cadence audit.
  * Audio Dynamic Contrast (0.5s sliding RMS p90-p10 spread) -> distinguishes cinematic build-up/silence drops vs flat voice.
  * Heuristic `predicted_skip_rate_pct` & `predicted_3s_hold_pct`: linear formulas over the hook score with
    hand-set bounds; not fitted to platform data (only the composite weights can be calibrated, via
    `orchestrate.py calibrate --apply` once real metrics are logged).
- Multi-Modal Infinite Loop Engine: Optical SSIM (full + CTA-masked core) + Acoustic Tail Ramp Continuity.
- 40-Point Semantic Retention Checklist + First-2s Jargon & Mechanism CTA Guard + Dynamic guardrails.json & Bayesian Calibration.
- Automatic project script discovery (script.txt, prompts.json, composition/dialogue.json, prompts.md).
"""

import os
import sys
import json
import argparse
import subprocess
import re
from datetime import datetime
from pathlib import Path
import cv2
import numpy as np

_ORCH_SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "video-create-orchestrator" / "scripts"
if _ORCH_SCRIPTS_DIR.exists() and str(_ORCH_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_ORCH_SCRIPTS_DIR))

try:
    from self_learning import (
        DEFAULT_VIRALITY_WEIGHTS as _SL_DEFAULT_WEIGHTS,
        extract_audit_diagnostic_codes,
        load_calibrated_weights,
        load_guardrails,
    )
except Exception:
    _SL_DEFAULT_WEIGHTS = {
        "hook_velocity_score": 0.30,
        "pacing_motion_score": 0.20,
        "audio_dynamics_score": 0.15,
        "infinite_loop_score": 0.10,
        "safe_zone_compliance_score": 0.10,
        "retention_engineering_score": 0.10,
        "format_aspect_ratio_score": 0.05,
    }
    extract_audit_diagnostic_codes = None
    load_calibrated_weights = None
    load_guardrails = None

def run_cmd(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return p.returncode, p.stdout, p.stderr

def probe_video_metadata(video_path):
    cmd = [
        "ffprobe", "-v", "quiet", "-print_format", "json",
        "-show_format", "-show_streams", video_path
    ]
    code, stdout, stderr = run_cmd(cmd)
    if code != 0:
        raise RuntimeError(f"FFprobe failed on {video_path}: {stderr}")
    data = json.loads(stdout)
    
    video_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), None)
    audio_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    
    if not video_stream:
        raise ValueError("No video stream found in input file.")
        
    width = int(video_stream.get("width", 0))
    height = int(video_stream.get("height", 0))
    duration = float(data.get("format", {}).get("duration", 0.0))
    size_mb = float(data.get("format", {}).get("size", 0)) / (1024 * 1024)
    
    return {
        "width": width,
        "height": height,
        "duration": duration,
        "size_mb": round(size_mb, 2),
        "video_stream": video_stream,
        "has_audio": audio_stream is not None,
        "is_9_16": (height > width) and (abs((width / height) - (9.0 / 16.0)) < 0.05)
    }

def analyze_ebur128_loudness(video_path):
    """Executes FFmpeg ebur128 filter to compute Integrated LUFS, LRA and True Peak."""
    cmd = [
        "ffmpeg", "-nostdin", "-i", video_path,
        "-af", "ebur128=framelog=verbose",
        "-f", "null", "/dev/null"
    ]
    code, stdout, stderr = run_cmd(cmd)
    
    integrated_lufs = None
    lra = None
    true_peak = None
    
    m_i = re.search(r"Integrated loudness:\s+I:\s+([-\d.]+)\s+LUFS", stderr)
    if m_i:
        integrated_lufs = float(m_i.group(1))
        
    m_lra = re.search(r"Loudness range:\s+LRA:\s+([-\d.]+)\s+LU", stderr)
    if m_lra:
        lra = float(m_lra.group(1))
        
    m_tp = re.search(r"True peak:\s+Peak:\s+([-\d.]+)\s+dBFS", stderr)
    if m_tp:
        true_peak = float(m_tp.group(1))
        
    status = "OPTIMAL"
    if integrated_lufs is not None:
        if integrated_lufs < -18.5:
            status = "TOO_QUIET_VOLUME_DROP_RISK"
        elif integrated_lufs > -11.0:
            status = "TOO_LOUD_HEAVY_COMPRESSION_RISK"
            
    return {
        "integrated_lufs": integrated_lufs,
        "loudness_range_lu": lra,
        "true_peak_dbfs": true_peak,
        "loudness_compliance": status,
        "target_lufs": -14.0
    }

def analyze_hook_latency_and_silence(video_path):
    """Detects audio silence in opening 1.5s using silencedetect and high-res PCM buffer."""
    # 1. Silencedetect for macro silences
    cmd = [
        "ffmpeg", "-nostdin", "-i", video_path,
        "-af", "silencedetect=noise=-32dB:d=0.25",
        "-f", "null", "/dev/null"
    ]
    code, stdout, stderr = run_cmd(cmd)
    
    silences = []
    current_start = None
    for line in stderr.splitlines():
        if "silence_start:" in line:
            m = re.search(r"silence_start:\s+([-\d.]+)", line)
            if m:
                current_start = float(m.group(1))
        elif "silence_end:" in line and current_start is not None:
            m = re.search(r"silence_end:\s+([-\d.]+)", line)
            if m:
                end_time = float(m.group(1))
                duration = end_time - current_start
                silences.append({"start": round(current_start, 3), "end": round(end_time, 3), "duration": round(duration, 3)})
                current_start = None

    # 2. Precision Acoustic Speech / Audio Punch Onset in opening 2.0s
    speech_onset_sec = 0.0
    dead_air_at_start = False
    try:
        cmd_audio = [
            "ffmpeg", "-nostdin", "-ss", "0.0", "-t", "2.0", "-i", video_path,
            "-ac", "1", "-ar", "48000", "-f", "s16le", "pipe:1"
        ]
        p_proc = subprocess.run(cmd_audio, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        raw_samples = np.frombuffer(p_proc.stdout, dtype=np.int16)
        if len(raw_samples) > 0:
            window = 960 # 20ms chunks
            rms_vals = []
            times = []
            for i in range(0, len(raw_samples), window):
                chunk = raw_samples[i:i+window].astype(np.float64)
                rms = np.sqrt(np.mean(chunk**2)) if len(chunk) > 0 else 0
                db = 20 * np.log10(rms / 32768.0) if rms > 0 else -100
                rms_vals.append(db)
                times.append(i / 48000.0)
            early_max = max(rms_vals[:8]) if len(rms_vals) >= 8 else -100.0
            if early_max >= -26.0:
                speech_onset_sec = 0.0
                dead_air_at_start = False
            else:
                ambient_floor = float(np.median(rms_vals[:5])) if len(rms_vals) >= 5 else -40.0
                speech_thresh = max(-26.0, ambient_floor + 6.0)
                speech_onset_sec = 2.0
                for t, db in zip(times, rms_vals):
                    if db >= speech_thresh:
                        speech_onset_sec = round(t, 3)
                        break
                if speech_onset_sec > 0.15:
                    dead_air_at_start = True
    except Exception as e:
        pass

    hook_silence = dead_air_at_start or any(s["start"] < 1.0 and s["duration"] > 0.35 for s in silences)

    internal_silences = [s for s in silences if s["start"] > 1.0]
    max_internal_silence = max([s["duration"] for s in internal_silences], default=0.0)
    worst_silence_start = next((s["start"] for s in internal_silences if s["duration"] == max_internal_silence), None)

    return {
        "silence_intervals": silences,
        "speech_onset_sec": speech_onset_sec,
        "hook_silence_detected": hook_silence,
        "dead_air_at_start": dead_air_at_start,
        "max_internal_silence_sec": round(max_internal_silence, 3),
        "worst_silence_start_sec": worst_silence_start,
        "has_long_internal_pause": max_internal_silence >= 0.38
    }

def analyze_motion_energy_and_static_sinks(video_path, duration):
    """Computes optical flow motion energy and detects static scenes > 2.0s using Farneback."""
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    
    motion_timeline = []
    prev_gray = None
    frame_idx = 0
    skip_step = 2
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame_idx += 1
        if frame_idx % skip_step != 0:
            continue
            
        timestamp = frame_idx / fps
        small = cv2.resize(frame, (180, 320))
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        
        if prev_gray is not None:
            flow = cv2.calcOpticalFlowFarneback(prev_gray, gray, None, 0.5, 3, 15, 3, 5, 1.2, 0)
            mag, _ = cv2.cartToPolar(flow[..., 0], flow[..., 1])
            energy = float(np.mean(mag))
            motion_timeline.append({"t": round(timestamp, 2), "energy": round(energy, 3)})
            
        prev_gray = gray
        if timestamp > duration:
            break
            
    cap.release()
    
    if not motion_timeline:
        return {
            "median_motion_energy": 0.5,
            "avg_hook_energy": 0.5,
            "hook_energy_multiplier": 1.0,
            "hook_has_motion_spike": True,
            "static_retention_sinks": []
        }
        
    all_energies = [p["energy"] for p in motion_timeline]
    median_e = float(np.median(all_energies))
    
    hook_energies = [p["energy"] for p in motion_timeline if p["t"] <= 1.5]
    avg_hook_e = float(np.mean(hook_energies)) if hook_energies else median_e
    hook_mult = round(avg_hook_e / (median_e + 1e-4), 2)
    hook_spike = (hook_mult >= 1.20) or (avg_hook_e >= 0.85)
    
    # Identify static retention sinks (energy < 0.25 for >= 2.0 consecutive seconds)
    static_sinks = []
    sink_start = None
    sink_thresh = max(0.12, median_e * 0.35)
    for p in motion_timeline:
        if p["energy"] <= sink_thresh:
            if sink_start is None:
                sink_start = p["t"]
        else:
            if sink_start is not None:
                duration_sink = p["t"] - sink_start
                if duration_sink >= 2.0:
                    static_sinks.append({
                        "start": round(sink_start, 2),
                        "end": round(p["t"], 2),
                        "duration": round(duration_sink, 2)
                    })
                sink_start = None

    # Flush trailing static sink extending to EOF
    if sink_start is not None and motion_timeline:
        end_t = max(motion_timeline[-1]["t"], float(duration or 0.0))
        duration_sink = end_t - sink_start
        if duration_sink >= 2.0:
            static_sinks.append({
                "start": round(sink_start, 2),
                "end": round(end_t, 2),
                "duration": round(duration_sink, 2)
            })
                
    return {
        "median_motion_energy": round(median_e, 3),
        "avg_hook_energy": round(avg_hook_e, 3),
        "hook_energy_multiplier": hook_mult,
        "hook_has_motion_spike": hook_spike,
        "static_retention_sinks": static_sinks
    }

def extract_keyframes(video_path, duration, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    base_timestamps = [0.0, 0.8, 1.5, 3.0, 5.0, 10.0, 15.0, round(max(0.0, duration - 0.2), 2)]
    # Full-timeline uniform coverage so post-15s safe-zone / edge-clip defects are never missed
    step = max(4.0, duration / 14.0) if duration > 15.0 else 4.0
    uniform_ts = [round(t, 2) for t in np.arange(0.0, max(0.1, duration - 0.15), step)]
    timestamps = sorted(list(set([t for t in (base_timestamps + uniform_ts) if 0.0 <= t <= duration])))
    # Deduplicate timestamps within 0.35s to keep keyframe extraction fast
    filtered_ts = []
    for t in timestamps:
        if not filtered_ts or (t - filtered_ts[-1]) >= 0.35 or abs(t - max(0.0, duration - 0.2)) < 0.05:
            filtered_ts.append(t)
    timestamps = filtered_ts
    
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    extracted = {}
    
    for t in timestamps:
        frame_no = int(t * fps)
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_no)
        ret, frame = cap.read()
        if ret:
            label = f"{t}s"
            fname = f"frame_{str(t).replace('.', '_')}s.jpg"
            out_p = os.path.join(output_dir, "keyframes", fname)
            os.makedirs(os.path.dirname(out_p), exist_ok=True)
            cv2.imwrite(out_p, frame)
            extracted[label] = out_p
            
    cap.release()
    return extracted

def compute_pure_opencv_ssim(img1, img2):
    C1 = (0.01 * 255)**2
    C2 = (0.03 * 255)**2
    
    img1 = img1.astype(np.float64)
    img2 = img2.astype(np.float64)
    kernel = cv2.getGaussianKernel(11, 1.5)
    window = np.outer(kernel, kernel.transpose())
    
    mu1 = cv2.filter2D(img1, -1, window)[5:-5, 5:-5]
    mu2 = cv2.filter2D(img2, -1, window)[5:-5, 5:-5]
    
    mu1_sq = mu1**2
    mu2_sq = mu2**2
    mu1_mu2 = mu1 * mu2
    
    sigma1_sq = cv2.filter2D(img1**2, -1, window)[5:-5, 5:-5] - mu1_sq
    sigma2_sq = cv2.filter2D(img2**2, -1, window)[5:-5, 5:-5] - mu2_sq
    sigma12 = cv2.filter2D(img1 * img2, -1, window)[5:-5, 5:-5] - mu1_mu2
    
    ssim_map = ((2 * mu1_mu2 + C1) * (2 * sigma12 + C2)) / ((mu1_sq + mu2_sq + C1) * (sigma1_sq + sigma2_sq + C2))
    return float(np.clip(ssim_map.mean(), 0.0, 1.0))

def audit_acoustic_loop_boundary(video_path, duration):
    """Analyzes acoustic boundary continuity between video head and tail."""
    try:
        # Head audio (first 0.25s)
        p_head = subprocess.run(
            ["ffmpeg", "-nostdin", "-ss", "0.0", "-t", "0.25", "-i", video_path, "-ac", "1", "-ar", "48000", "-f", "s16le", "pipe:1"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE
        )
        head_samples = np.frombuffer(p_head.stdout, dtype=np.int16)

        # Tail audio (last 0.25s)
        tail_start = max(0.0, duration - 0.25)
        p_tail = subprocess.run(
            ["ffmpeg", "-nostdin", "-ss", str(tail_start), "-t", "0.25", "-i", video_path, "-ac", "1", "-ar", "48000", "-f", "s16le", "pipe:1"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE
        )
        tail_samples = np.frombuffer(p_tail.stdout, dtype=np.int16)

        if len(head_samples) == 0 or len(tail_samples) == 0:
            return {"acoustic_loop_score": 60, "status": "UNKNOWN_AUDIO", "has_anti_pop_fade": False}

        # Check last 30ms of tail (1440 samples at 48kHz)
        last_30ms = tail_samples[-1440:] if len(tail_samples) >= 1440 else tail_samples
        max_tail_val = np.max(np.abs(last_30ms))
        has_anti_pop = max_tail_val < 32000

        head_rms = np.sqrt(np.mean(head_samples.astype(np.float64)**2))
        tail_rms = np.sqrt(np.mean(tail_samples.astype(np.float64)**2))

        score = 80
        if has_anti_pop:
            score += 10
        if head_rms > 400 and tail_rms > 400:
            score += 10
        elif tail_rms < 80:
            score -= 10

        score = max(20, min(100, score))
        return {
            "acoustic_loop_score": score,
            "head_rms": round(float(head_rms), 1),
            "tail_rms": round(float(tail_rms), 1),
            "has_anti_pop_fade": bool(has_anti_pop),
            "status": "SEAMLESS_AUDIO_BRIDGE" if score >= 85 else "SMOOTH_AUDIO_FLOW"
        }
    except Exception as e:
        return {"acoustic_loop_score": 60, "error": str(e), "has_anti_pop_fade": False, "status": "ACOUSTIC_CHECK_FAILED"}

def audit_infinite_loop(video_path, duration):
    """
    Multi-Modal Infinite Loop Engine (v2.5):
    - Full-frame optical SSIM + CTA-masked core region SSIM
    - HSV color distribution correlation
    - Acoustic boundary tail ramp analysis
    """
    cap = cv2.VideoCapture(video_path)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    ret_first, first_frame = cap.read()
    cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, total_frames - 2))
    ret_last, last_frame = cap.read()
    cap.release()
    
    if not ret_first or not ret_last:
        return {"status": "FRAME_READ_FAILED", "composite_loop_score": 50}
        
    g1 = cv2.resize(cv2.cvtColor(first_frame, cv2.COLOR_BGR2GRAY), (360, 640))
    g2 = cv2.resize(cv2.cvtColor(last_frame, cv2.COLOR_BGR2GRAY), (360, 640))
    
    ssim_full = compute_pure_opencv_ssim(g1, g2)
    
    # CTA-Aware Masked SSIM: Focus on upper & center core (Y: 0.05 to 0.60, excluding bottom CTA graphics)
    g1_core = g1[:int(640 * 0.60), :]
    g2_core = g2[:int(640 * 0.60), :]
    ssim_core = compute_pure_opencv_ssim(g1_core, g2_core)
    
    effective_optic_ssim = max(ssim_full, ssim_core * 0.95)
    
    # HSV Histogram Correlation
    hsv1 = cv2.cvtColor(first_frame, cv2.COLOR_BGR2HSV)
    hsv2 = cv2.cvtColor(last_frame, cv2.COLOR_BGR2HSV)
    hist1 = cv2.calcHist([hsv1], [0, 1], None, [50, 60], [0, 180, 0, 256])
    hist2 = cv2.calcHist([hsv2], [0, 1], None, [50, 60], [0, 180, 0, 256])
    cv2.normalize(hist1, hist1, 0, 1, cv2.NORM_MINMAX)
    cv2.normalize(hist2, hist2, 0, 1, cv2.NORM_MINMAX)
    hist_corr = float(cv2.compareHist(hist1, hist2, cv2.HISTCMP_CORREL))
    
    optical_score = int((effective_optic_ssim * 65) + (max(0.0, hist_corr) * 35))
    optical_score = max(10, min(100, optical_score))
    
    # Acoustic Boundary Analysis
    acoustic_res = audit_acoustic_loop_boundary(video_path, duration)
    acoustic_score = acoustic_res.get("acoustic_loop_score", 60)
    
    # Multi-Modal Composite Loop Score
    if optical_score >= 80:
        composite_loop = optical_score
    else:
        composite_loop = int((optical_score * 0.60) + (acoustic_score * 0.40))
        
    composite_loop = max(10, min(100, composite_loop))
    
    if composite_loop >= 80:
        verdict = "PERFECT_SEAMLESS_LOOP"
    elif composite_loop >= 60:
        verdict = "THEMATIC_ACOUSTIC_LOOP"
    else:
        verdict = "HARD_CUT_NO_LOOP"
        
    return {
        "visual_ssim": round(ssim_full, 3),
        "visual_ssim_core_cta_masked": round(ssim_core, 3),
        "effective_optic_ssim": round(effective_optic_ssim, 3),
        "hist_correlation": round(hist_corr, 3),
        "acoustic_loop_score": acoustic_score,
        "composite_loop_score": composite_loop,
        "is_seamless": composite_loop >= 80,
        "verdict": verdict,
        "acoustic_details": acoustic_res
    }

def _detect_canvas_edge_clips(img):
    """
    Detects UI pills, badges, or text elements sliced off at the left/right canvas border
    (e.g. overflowing x >= w or x <= 0) on motion-graphic / clean-border frames while
    ignoring natural full-bleed live-action camera backgrounds.
    """
    h, w = img.shape[:2]
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    clips = []

    for side in ("RIGHT", "LEFT"):
        border_strip = img[:, w - 4:w, :] if side == "RIGHT" else img[:, 0:4, :]
        col_mean = border_strip.mean(axis=1)
        med_bg = np.median(col_mean, axis=0)
        dist = np.linalg.norm(col_mean - med_bg, axis=1)
        uniform_frac = float(np.mean(dist < 28.0))
        if uniform_frac < 0.60:
            continue

        col_gray = gray[:, w - 3:w].mean(axis=1) if side == "RIGHT" else gray[:, 0:3].mean(axis=1)
        y_start, y_end = int(h * 0.12), int(h * 0.88)
        win_h = max(24, int(h * 0.05))
        inner_x0, inner_x1 = (w - int(w * 0.18), w - 2) if side == "RIGHT" else (2, int(w * 0.18))
        near_w = max(18, int(w * 0.035))
        best = None

        for y in range(y_start, y_end - win_h, max(6, win_h // 4)):
            b_dist = dist[y:y + win_h]
            b_vert_diff = np.abs(np.diff(col_gray[y:y + win_h]))
            border_color_break = float(np.mean(b_dist > 30.0))
            border_sharp_lines = int(np.sum(b_vert_diff > 28.0))
            if border_color_break < 0.12 and border_sharp_lines < 2:
                continue

            patch = gray[y:y + win_h, inner_x0:inner_x1]
            dx = np.abs(np.diff(patch.astype(np.int16), axis=1))
            row_transitions = np.sum(dx > 45, axis=1)
            text_row_frac = float(np.mean(row_transitions >= 4))

            near_patch = gray[y:y + win_h, w - near_w:w] if side == "RIGHT" else gray[y:y + win_h, 0:near_w]
            near_dx = np.abs(np.diff(near_patch.astype(np.int16), axis=1))
            near_dy = np.abs(np.diff(near_patch.astype(np.int16), axis=0))
            near_stroke_density = float(np.mean((near_dx[:-1, :] > 40) | (near_dy[:, :-1] > 40)))

            if text_row_frac >= 0.25 and near_stroke_density >= 0.14:
                score = round(text_row_frac * 0.6 + near_stroke_density * 2.0, 3)
                if score >= 0.45 and (best is None or score > best["confidence"]):
                    best = {
                        "side": side,
                        "y_pct": round((y / h) * 100, 1),
                        "confidence": score,
                    }
        if best:
            clips.append(best)
    return clips


def audit_safe_zone_occlusions(keyframes_dict):
    """Inspects high-contrast edge regions and border-touching text/UI clips across full-timeline keyframes."""
    violations = []
    edge_clip_count = 0
    
    for label, img_path in keyframes_dict.items():
        img = cv2.imread(img_path)
        if img is None:
            continue
        h, w = img.shape[:2]
        
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
        grad = cv2.morphologyEx(gray, cv2.MORPH_GRADIENT, kernel)
        _, thresh = cv2.threshold(grad, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
        
        bottom_danger = thresh[int(h * 0.75):, :]
        right_danger = thresh[int(h * 0.32):int(h * 0.90), int(w * 0.81):]
        top_danger = thresh[:int(h * 0.12), :]
        
        bottom_density = float(np.mean(bottom_danger)) / 255.0
        right_density = float(np.mean(right_danger)) / 255.0
        top_density = float(np.mean(top_danger)) / 255.0
        
        if bottom_density > 0.16:
            violations.append({"frame": label, "area": "BOTTOM_CAPTION_ZONE", "risk": "High chance subtitles will be hidden by TikTok/Reels caption box"})
        if right_density > 0.16:
            violations.append({"frame": label, "area": "RIGHT_ENGAGEMENT_RAIL", "risk": "Graphic elements obscured by like/comment/share icons"})

        for clip in _detect_canvas_edge_clips(img):
            edge_clip_count += 1
            violations.append({
                "frame": label,
                "area": f"{clip['side']}_EDGE_CLIP",
                "y_pct": clip["y_pct"],
                "risk": f"Text or UI pill clipped at {clip['side'].lower()} canvas border (~Y={clip['y_pct']}%)"
            })

    safe_score = max(30, 100 - (len(violations) * 15))
    return {
        "safe_zone_score": safe_score,
        "violations_found": len(violations),
        "edge_clip_violations": edge_clip_count,
        "keyframes_checked": len(keyframes_dict),
        "violations": violations[:6]
    }

def analyze_scene_cuts(video_path, duration):
    cmd = [
        "ffmpeg", "-nostdin", "-i", video_path,
        "-filter:v", "select='gt(scene,0.08)',showinfo", "-f", "null", "/dev/null"
    ]
    code, stdout, stderr = run_cmd(cmd)
    timestamps = [0.0]
    raw_cuts = []
    for line in stderr.splitlines():
        if "pts_time:" in line:
            m = re.search(r"pts_time:\s*([\d.]+)", line)
            if m:
                t = float(m.group(1))
                if t - timestamps[-1] >= 0.25: # filter micro-jitters
                    timestamps.append(round(t, 2))
                    raw_cuts.append(round(t, 2))
                    
    shot_durations = []
    for i in range(len(timestamps)):
        next_t = timestamps[i+1] if i+1 < len(timestamps) else duration
        shot_durations.append(round(next_t - timestamps[i], 2))
        
    avg_shot = round(float(np.mean(shot_durations)), 2) if shot_durations else duration
    longest_shot = max(shot_durations) if shot_durations else duration
    cuts_first_3s = len([t for t in timestamps if 0.0 < t <= 3.0])
    
    return {
        "total_shots": len(timestamps),
        "shot_timestamps": timestamps,
        "shot_durations": shot_durations,
        "avg_shot_duration_sec": avg_shot,
        "longest_shot_sec": longest_shot,
        "cuts_in_first_3s": cuts_first_3s
    }

RETENTION_PATTERNS = {
    1: {"name": "Ask a Question", "category": "Initial Hook", "pattern": r"(?:\?|\b(?:neden|nasıl|niçin|kim|hangi|why|how|what|who)\b)"},
    2: {"name": "Add a Problem", "category": "Cognitive Open Loop", "pattern": r"(?:ama\s+bir\s+problem|tek\s+bir\s+sorun|büyük\s+bir\s+engel|problem\s+şu|yanlış\s+(?:eğri|yöntem)|çalışmıyor|but\s+there'?s\s+one\s+problem|the\s+problem\s+is|no\s+longer\s+works|wrong\s+(?:story\s+arc|way))"},
    3: {"name": "Tease What's Coming", "category": "Cognitive Open Loop", "pattern": r"(?:sonucu\s+görene\s+kadar|sonuna\s+kadar|bekle|şok\s+olacaksın|wait\s+until|until\s+the\s+end)"},
    4: {"name": "Show Proof", "category": "Initial Hook", "pattern": r"(?:işte\s+kanıt|kanıtı|dashboard|canlı\s+sonuç|veriler|here'?s\s+the\s+proof|the\s+data)"},
    5: {"name": "Add a Twist", "category": "Cognitive Open Loop", "pattern": r"(?:garip\s+bir\s+şey|beklenmedik|ters\s+köşe|bunun\s+yerine|zıtlık|karşıt\s+argüman|but\s+then\s+something|weird\s+happened|plot\s+twist|\binstead\b|contrast\s+moment|contrarian)"},
    6: {"name": "Show a Comment", "category": "Social Proof", "pattern": r"(?:yorum|gelen\s+mesaj|soru|comment|someone\s+asked)"},
    7: {"name": "Make a Comparison", "category": "Initial Hook", "pattern": r"(?:\bvs\b|kıyasla|karşılaştır|karşı|versus|compared\s+to)"},
    8: {"name": "Reveal a Mistake", "category": "Cognitive Open Loop", "pattern": r"(?:yaptığım\s+hata|nerede\s+yanlış|çuvalladım|batırdım|where\s+i\s+went\s+wrong|my\s+mistake)"},
    9: {"name": "Show a Before & After", "category": "Initial Hook", "pattern": r"(?:önce.*sonra|before.*after|dönüşüm|before\s+and\s+after)"},
    10: {"name": "Warn Them", "category": "Initial Hook", "pattern": r"(?:sakın|dur|yapma|yapmayın|don'?t\s+do\s+this|stop\s+scrolling|warning|uyarı)"},
    11: {"name": "Reveal a Number", "category": "Initial Hook", "pattern": r"(?:\b\d+%\b|%\d+|\b\d+\s*(?:bin|k|milyon|tl|dolar|usd|saat|dakika|adım)\b|only\s*\d+%)"},
    12: {"name": "Challenge Them", "category": "Initial Hook", "pattern": r"(?:\bfark\s+edebildin\s+mi\b|hatayı\s+bul|can\s+you\s+spot|meydan\s+okuyorum|challenge)"},
    13: {"name": "Hold Back the Answer", "category": "Cognitive Open Loop", "pattern": r"(?:söylemeden\s+önce|anlatmadan\s+önce|before\s+i\s+tell\s+you|hold\s+on)"},
    14: {"name": "Show an Example", "category": "Social Proof", "pattern": r"(?:örneğin|mesela|şunu\s+kastediyorum|aslında\s+.*başlar|here'?s\s+what\s+i\s+mean|for\s+example|for\s+instance|actually\s+starts)"},
    15: {"name": "Correct Yourself", "category": "Cognitive Open Loop", "pattern": r"(?:aslında.*yanlış|dur.*öyle\s+değil|ortada\s+değil|sıfırdan\s+başlamaz|actually.*wrong|wait\s+no|doesn'?t\s+(?:start|happen)|not\s+in\s+the\s+middle)"},
    16: {"name": "Raise the Stakes", "category": "Cognitive Open Loop", "pattern": r"(?:daha\s+da\s+kötüsü|bununla\s+bitmiyor|nabzı\s+\d+['’]?[ae]\s+fırlat|ilk\s+beş\s+saniyede\s+kaybet|and\s+it\s+gets\s+worse|stakes|spike\s+(?:the\s+viewer|up\s+to\s+\d+)|release\s+dopamine|scroll\s+away)"},
    17: {"name": "Reveal Something Hidden", "category": "Cognitive Open Loop", "pattern": r"(?:görmediğiniz|saklanan|gizli|perde\s+arkası|bütün\s+sırrı|what\s+you\s+don'?t\s+see|hidden|the\s+secret\s+to|re-?hooking)"},
    18: {"name": "Add an Exception", "category": "Cognitive Open Loop", "pattern": r"(?:bunu\s+yapmıyorsan|istisna|unless\s+you|except)"},
    19: {"name": "Make a Prediction", "category": "Social Proof", "pattern": r"(?:şimdi\s+ne\s+olacak|tahminim|gelecekte|here'?s\s+what\s+happens\s+next|predict)"},
    20: {"name": "Add Another Benefit", "category": "Cognitive Open Loop", "pattern": r"(?:en\s+iyi\s+kısmı\s+bu\s+bile\s+değil|bitmedi|not\s+even\s+the\s+best\s+part|bonus)"},
    21: {"name": "Switch the Shot", "category": "Cinematic", "pattern": r"(?:kamera\s+açısı|farklı\s+açı|switch\s+shot|angle|reverse\s+angle)"},
    22: {"name": "Cut to B-Roll", "category": "Cinematic", "pattern": r"(?:b-roll|ekran\s+görüntüsü|kod\s+ekranı|show\s+b-roll|cut\s+to)"},
    23: {"name": "Use a Prop", "category": "Cinematic", "pattern": r"(?:prop|mikrofon|telefon|kart|fiziksel|bring\s+prop)"},
    24: {"name": "Zoom In", "category": "Cinematic", "pattern": r"(?:punch-in|punch\s+zoom|zoom\s+in|yakınlaş)"},
    25: {"name": "Change Location", "category": "Cinematic", "pattern": r"(?:mekan\s+değiştir|başka\s+yer|change\s+location)"},
    26: {"name": "Switch the Format", "category": "Cinematic", "pattern": r"(?:split-screen|pip_facecam|facecam|switch\s+format|talking\s+head)"},
    27: {"name": "Bring In Another Person", "category": "Cinematic", "pattern": r"(?:ikinci\s+kişi|konuk|another\s+person|guest|second\s+voice)"},
    28: {"name": "Pause Before the Payoff", "category": "Payoff & Loop", "pattern": r"(?:\.\.\.|--|bekle\.\.\.|pause|anticipation)"},
    29: {"name": "Call Back to the Hook", "category": "Payoff & Loop", "pattern": r"(?:hatırladın\s+mı|başta\s+dediğim|remember\s+what\s+i\s+said|as\s+i\s+said)"},
    30: {"name": "Open Another Question", "category": "Payoff & Loop", "pattern": r"(?:peki\s+.*mı|soru\s+şu|neden\s+mi|çünkü|böylece|bu\s+sayede|işte\s+bu\s+yüzden|leaves\s+one\s+question|what\s+about)"},
    # Advanced Extensions (Video 1, 2, 19 & 20 Blueprint)
    31: {"name": "Time-Compression Authority Hook", "category": "Initial Hook", "pattern": r"(?:(?:\d+|on)\s*(?:yıl|yılımı|yıllık|sene|year).*?(?:\d+|bir)\s*(?:dakika|saniye|min|sec)|öğrenmem.*öğreteceğim|took\s+me.*teach\s+it)"},
    32: {"name": "Excuse-Busting Negative Hook", "category": "Initial Hook", "pattern": r"(?:bana\s+.*demeyin|sakın\s+.*demeyin|don'?t\s+tell\s+me)"},
    33: {"name": "Generational Knowledge Gap Hook", "category": "Initial Hook", "pattern": r"(?:babanın|ailenin|okulun\s+öğretmediği|supposed\s+to\s+teach\s+you)"},
    34: {"name": "Controversial Myth-Buster", "category": "Initial Hook", "pattern": r"(?:\bkills?\s+your\s+gains?\b|öldürür|yok\s+eder|mahveder|yanlış\s+biliyorsunuz)"},
    35: {"name": "Cascading Open Loop 1 (Pre-Drop)", "category": "Cascading Loop", "pattern": r"(?:bir\s+şey\s+daha\s+var|one\s+more\s+thing|bitmedi\s+ama|another\s+peak|very\s+soon|\bboom\b|over\s+and\s+over|mini\s+doruk|tekrar\s+tekrar|yeni\s+bir\s+zirve)"},
    36: {"name": "Cascading Open Loop 2 (Mess-Up Trap)", "category": "Cascading Loop", "pattern": r"(?:çoğu\s*(?:insanın|kişinin)\s*çuvalladığı|hata\s*yaptığı|en\s*büyük\s*tuzak|before\s+the\s+rising\s+action|most\s+people\s+scroll|scroll\s+away|izleyici\s+tam\s+çıkacakken|where\s*(?:most\s*people)?\s*mess\s*up)"},
    37: {"name": "DM Automation Keyword Funnel", "category": "Social Proof", "pattern": r"(?:yorum(?:a|lara)?\s*(?:['\"]?\S+['\"]?\s*)?(?:yap|yaz)|comment\s*['\"].*?['\"]|dm\s*gönder|dm'den\s*atayım)"},
    38: {"name": "Zero-Jargon Barrier Removal Hook", "category": "Initial Hook", "pattern": r"(?:tek\s+kuruş|ekstra\s+para\s+harcamadan|kamera\s+açmadan|bedava\s+yayınladım|without\s+spending|zero\s+extra\s+cost|no\s+camera)"},
    39: {"name": "Early Post-Hook Curiosity Escalation", "category": "Cognitive Open Loop", "pattern": r"(?:asıl\s+(?:sürpriz|olay|güzel\s+kısım)|devreye\s+giriyor|yarın\s+sabah|sabah\s+(?:saat\s+)?\d+|the\s+real\s+(?:magic|surprise)|kicks\s+in\s+at)"},
    40: {"name": "Mid-Roll Engagement & Re-Watch Trigger", "category": "Social Proof", "pattern": r"(?:buraya\s+kadar\s+geldiysen|videoyu\s+beğenmişsindir|tekrar\s+izle|if\s+you\s+made\s+it\s+this\s+far|watch\s+again)"}
}

FIRST_2S_JARGON_RE = re.compile(
    r"(?:(?:^|\s)/[a-z0-9][a-z0-9_-]{2,}|\b(?:api|cli|sdk|json|yaml|mcp|ffmpeg|repo|repoyu|github|script|terminal)\b|https?://\S+)",
    re.IGNORECASE,
)
MECHANISM_CTA_KEYWORDS = {"REPO", "FLOW", "CLI", "API", "JSON", "GIT", "SDK", "SCRIPT", "MCP", "CODE", "GITHUB"}


def audit_hook_copy_quality(script_or_text):
    """Checks the opening ~2s (first 8 words) for mass-audience jargon leaks and mechanism-word CTAs (backed by guardrails.json)."""
    if not script_or_text or not script_or_text.strip():
        return {"status": "NOT_PROVIDED", "first_2s_clean": True, "first_2s_jargon_hits": [], "mechanism_cta_warning": None, "warnings": []}

    gr = load_guardrails() if load_guardrails else {}
    sc = gr.get("script_copy", {}) if isinstance(gr, dict) else {}
    window_n = int(sc.get("first_2s_window_words", 8))

    cleaned = re.sub(r"(?:^|\n)\s*Part\s*\d+[^\n:]*:\s*", " ", script_or_text, flags=re.IGNORECASE).strip()
    opening_window = " ".join(re.findall(r"\S+", cleaned)[:window_n])
    jargon_hits = [m.group(0).strip() for m in FIRST_2S_JARGON_RE.finditer(opening_window)]

    seen_hits = {h.lower() for h in jargon_hits}
    for rule in sc.get("first_2s_jargon_patterns", []):
        pat = rule.get("pattern", "")
        if not pat:
            continue
        try:
            for m in re.finditer(pat, opening_window, flags=re.IGNORECASE):
                tok = m.group(0).strip()
                if tok and tok.lower() not in seen_hits:
                    jargon_hits.append(tok)
                    seen_hits.add(tok.lower())
        except re.error:
            continue

    mech_words = set(MECHANISM_CTA_KEYWORDS) | {str(w).upper() for w in sc.get("mechanism_cta_words", [])}

    warnings = []
    if jargon_hits:
        warnings.append(
            f"First-2s jargon detected ({', '.join(jargon_hits)}) — remove slash-commands/dev acronyms from opening {window_n} words to avoid losing non-tech viewers and Frame-0 pronunciation glitches."
        )

    cta_match = re.search(r"(?:yoruma|yorumlara|comment)\s+['\"]?([A-Za-zÇĞİÖŞÜçğıöşü0-9_-]{2,15})['\"]?", script_or_text, flags=re.IGNORECASE)
    mechanism_cta_warning = None
    if cta_match and cta_match.group(1).upper() in mech_words:
        kw = cta_match.group(1).upper()
        mechanism_cta_warning = f"CTA keyword '{kw}' is a tool/mechanism word; prefer a Desire-Word (e.g. REELS, SİSTEM, FORMÜL)."
        warnings.append(mechanism_cta_warning)

    return {
        "status": "ANALYZED",
        "first_2s_window": opening_window,
        "first_2s_clean": len(jargon_hits) == 0,
        "first_2s_jargon_hits": jargon_hits,
        "mechanism_cta_warning": mechanism_cta_warning,
        "warnings": warnings,
    }


def audit_semantic_retention_cues(script_or_text):
    """Audits script/text against the 38 Short-Form Retention & Pattern Interrupt cues, including Cascading Loops and First-2s Jargon Guard."""
    if not script_or_text or not script_or_text.strip():
        return {
            "status": "NOT_PROVIDED",
            "detected_count": 0,
            "detected_cues": [],
            "retention_score": 60,
            "has_initial_hook": False,
            "has_mid_open_loop": False,
            "has_loop_bridge": False,
            "has_cascading_loops": False,
            "hook_copy_quality": audit_hook_copy_quality("")
        }
    
    text = script_or_text.lower()
    detected = []
    has_initial = False
    has_mid = False
    has_loop = False
    has_cascading_1 = False
    has_cascading_2 = False

    for item_id, data in RETENTION_PATTERNS.items():
        m = re.search(data["pattern"], text, re.IGNORECASE)
        if m:
            detected.append({
                "id": item_id,
                "name": data["name"],
                "category": data["category"],
                "matched_text": m.group(0)
            })
            if data["category"] == "Initial Hook":
                has_initial = True
            elif data["category"] == "Cognitive Open Loop":
                has_mid = True
            elif data["category"] == "Payoff & Loop":
                has_loop = True
            elif item_id == 35:
                has_cascading_1 = True
            elif item_id == 36:
                has_cascading_2 = True

    has_cascading_loops = has_cascading_1 and has_cascading_2
    hook_copy_quality = audit_hook_copy_quality(script_or_text)

    base = 40
    if has_initial:
        base += 25
    if has_mid:
        base += 15
    if has_loop:
        base += 15
    if has_cascading_loops:
        base += 10
    if not hook_copy_quality["first_2s_clean"]:
        base -= 10
    retention_score = max(20, min(100, base + len(detected) * 2))

    return {
        "status": "ANALYZED",
        "detected_count": len(detected),
        "detected_cues": detected,
        "retention_score": retention_score,
        "has_initial_hook": has_initial,
        "has_mid_open_loop": has_mid,
        "has_loop_bridge": has_loop,
        "has_cascading_loops": has_cascading_loops,
        "hook_copy_quality": hook_copy_quality
    }


def _measure_focal_zone_sharpness(img) -> dict:
    """
    Measures high-contrast visual/text graphic saliency inside the viewer's
    0-1s mobile focal zone (Upper-Center: Y 12%..56%, X 14%..86%).
    Catches blank walls behind talking heads that cause >50% Instagram skip rates.
    """
    h, w = img.shape[:2]
    roi_up = img[int(h * 0.12):int(h * 0.48), int(w * 0.16):int(w * 0.84)]
    roi_mid = img[int(h * 0.14):int(h * 0.58), int(w * 0.14):int(w * 0.86)]

    def _sharp(roi):
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        dx = np.abs(np.diff(gray.astype(np.int16), axis=1))
        dy = np.abs(np.diff(gray.astype(np.int16), axis=0))
        sharp_px = float(np.mean((dx[:-1, :] > 40) | (dy[:, :-1] > 40)))
        edges = float(np.mean(cv2.Canny(gray, 80, 180) > 0))
        return sharp_px, edges

    s_up, e_up = _sharp(roi_up)
    s_mid, _ = _sharp(roi_mid)
    return {
        "sharp_upper": round(s_up, 4),
        "sharp_mid": round(s_mid, 4),
        "edge_upper": round(e_up, 4),
        "score_raw": round(max(s_up, s_mid), 4),
    }


def _measure_audio_dynamic_contrast(video_path: str) -> dict:
    """
    Computes 0.5s sliding RMS envelope spread (p90 - p10 in dB) to distinguish
    cinematic dynamic mixes (build-up music + pre-reveal silence drops + impacts,
    typically >= 6.8 dB) from flat uniform voice/music tracks.
    """
    cmd = [
        "ffmpeg", "-nostdin", "-v", "error", "-i", video_path,
        "-ac", "1", "-ar", "16000", "-f", "s16le", "-"
    ]
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0 or len(p.stdout) < 16000:
        return {"status": "UNAVAILABLE", "rms_spread_db": None, "p10_db": None, "p50_db": None, "p90_db": None}

    sig = np.frombuffer(p.stdout, dtype=np.int16).astype(np.float32) / 32768.0
    win = 8000  # 0.5s at 16kHz
    step = 4000
    rms_db = []
    for i in range(0, max(1, len(sig) - win + 1), step):
        chunk = sig[i:i + win]
        if len(chunk) < win // 2:
            continue
        r = float(np.sqrt(np.mean(chunk ** 2)) + 1e-9)
        rms_db.append(20.0 * np.log10(r))
    if not rms_db:
        return {"status": "UNAVAILABLE", "rms_spread_db": None, "p10_db": None, "p50_db": None, "p90_db": None}

    p10, p50, p90 = [float(x) for x in np.percentile(rms_db, [10, 50, 90])]
    spread = round(p90 - p10, 2)
    if spread >= 6.8:
        status = "CINEMATIC_DYNAMIC"
    elif spread >= 4.5:
        status = "STANDARD_VOICE"
    else:
        status = "FLAT_AUDIO_ENVELOPE"
    return {
        "status": status,
        "rms_spread_db": spread,
        "p10_db": round(p10, 1),
        "p50_db": round(p50, 1),
        "p90_db": round(p90, 1),
    }


def audit_skip_rate_and_hook_channels(keyframes_dict, video_path, duration, script_text="", has_audio=True):
    """
    v3.0.0 Honest 4-Channel Skip-Rate Audit (heuristic thresholds, not fitted to platform data):
      1+2. Visual + Text Hook Focal Zone (Y: 12%..56%, X: 14%..86% at 0.0s and 0.8s)
      3.   Verbal Hook Compression (first sentence <= 12 words) & Sawtooth Re-Hook Cadence
      4.   Audio Dynamic Contrast (0.5s RMS spread for risers/music/silence drops)
    """
    # 1+2. Upper-Center Focal Zone at 0.0s & 0.8s
    f0_path = keyframes_dict.get("0.0s") or keyframes_dict.get("0.1s")
    f08_path = keyframes_dict.get("0.8s") or keyframes_dict.get("1.5s")
    m0 = None
    m08 = None
    if f0_path and os.path.exists(f0_path):
        im0 = cv2.imread(f0_path)
        if im0 is not None:
            m0 = _measure_focal_zone_sharpness(im0)
    if f08_path and os.path.exists(f08_path):
        im08 = cv2.imread(f08_path)
        if im08 is not None:
            m08 = _measure_focal_zone_sharpness(im08)

    s0 = m0["score_raw"] if m0 else 0.0
    s08 = m08["score_raw"] if m08 else s0
    focal_mean = round((s0 + s08) / 2.0, 4)

    if focal_mean >= 0.022 and s0 >= 0.011:
        focal_status = "STRONG"
    elif focal_mean >= 0.016 and not (s0 < 0.0085 and s08 < 0.018):
        focal_status = "MODERATE"
    else:
        focal_status = "EMPTY_HOOK_FOCAL_ZONE"

    # 3. Verbal Hook Compression & Sawtooth Re-Hook Cadence
    first_sentence_words = None
    verbal_hook_status = "NO_SCRIPT"
    rehook_count = 0
    rehook_status = "NO_SCRIPT"
    if script_text and len(script_text.strip()) >= 12:
        part_split = re.split(r"(?im)^\s*(?:part|bölüm|sahne)\s*\d+\s*:\s*", script_text.strip())
        first_block = part_split[1] if (len(part_split) > 1 and part_split[1].strip()) else script_text.strip()
        first_block_flat = re.sub(r"\s+", " ", first_block).strip()
        first_sentence = re.split(r"[.!?]+", first_block_flat)[0].strip()
        cleaned = re.sub(r"(?im)^\s*(?:part|bölüm|sahne)\s*\d+\s*:\s*", "", script_text.strip())
        cleaned_flat = re.sub(r"\s+", " ", cleaned).strip()
        words = [w for w in re.findall(r"[A-Za-zÇĞİÖŞÜçğıöşü0-9'-]+", first_sentence) if w]
        first_sentence_words = len(words)
        if first_sentence_words <= 12:
            verbal_hook_status = "TIGHT"
        elif first_sentence_words <= 15:
            verbal_hook_status = "BORDERLINE"
        else:
            verbal_hook_status = "SLOW_VERBAL_HOOK"

        rehook_pat = re.compile(
            r"\b(?:ama|fakat|üstelik|işte|asıl|dahası|sürpriz|çünkü|peki|şimdi|dikkat|hata|bununla\s+bitmiyor|"
            r"en\s+kritik|en\s+önemlisi|tuzak|fark\s+burada|bunun\s+yerine|tekrar\s+tekrar|zıtlık|kırılma|karşı\s+argüman|"
            r"but|however|here'?s\s+why|the\s+twist|wait|except|even\s+better|instead|very\s+soon|boom|over\s+and\s+over|"
            r"contrast|contrarian|re-?hook(?:ing)?|stacking\s+mini\s+peaks|actually\s+starts|the\s+secret)\b",
            re.IGNORECASE,
        )
        rehook_count = len(rehook_pat.findall(cleaned_flat))
        min_rehooks = 2 if duration >= 20.0 else 1
        rehook_status = "STRONG_SAWTOOTH" if rehook_count >= min_rehooks else "LOW_REHOOK_CADENCE"

    # 4. Audio Dynamic Contrast
    audio_contrast = _measure_audio_dynamic_contrast(video_path) if has_audio else {
        "status": "NO_AUDIO", "rms_spread_db": None, "p10_db": None, "p50_db": None, "p90_db": None
    }

    return {
        "hook_focal_zone_status": focal_status,
        "focal_sharpness_0s": round(s0, 4),
        "focal_sharpness_08s": round(s08, 4),
        "focal_sharpness_mean": focal_mean,
        "verbal_hook_status": verbal_hook_status,
        "first_sentence_words": first_sentence_words,
        "sawtooth_rehook_status": rehook_status,
        "sawtooth_rehook_count": rehook_count,
        "audio_dynamic_contrast": audio_contrast,
    }


def compute_advanced_virality_score(meta, loudness, silence, cuts, motion, loop, safe_zone, retention=None, skip_audit=None, weights_mode="auto"):
    duration = meta["duration"]
    skip_audit = skip_audit or {}

    # 1. Format Score (9:16 vertical check)
    is_vertical = meta.get("is_9_16_vertical", meta.get("is_9_16", False))
    format_score = 100 if is_vertical else 35

    # 2. Honest 4-Channel Hook Saliency & Velocity Score (0 - 1.5s) — v3.0 heuristic
    hook_score = 68
    if silence["dead_air_at_start"]:
        hook_score -= 30
    elif silence["hook_silence_detected"]:
        hook_score -= 15

    focal_status = skip_audit.get("hook_focal_zone_status", "MODERATE")
    if focal_status == "STRONG":
        hook_score += 14
    elif focal_status == "MODERATE":
        hook_score += 6
    elif focal_status == "EMPTY_HOOK_FOCAL_ZONE":
        hook_score -= 14

    if motion["hook_has_motion_spike"]:
        hook_score += 10
    else:
        hook_score -= 8

    if cuts["cuts_in_first_3s"] >= 1:
        hook_score += 6

    if retention and retention.get("has_initial_hook"):
        hook_score += 6

    verbal_status = skip_audit.get("verbal_hook_status", "NO_SCRIPT")
    if verbal_status == "TIGHT":
        hook_score += 4
    elif verbal_status == "SLOW_VERBAL_HOOK":
        hook_score -= 6

    hook_score = max(20, min(100, hook_score))

    # 3. Pacing & Motion Continuity Score
    avg_cut = cuts["avg_shot_duration_sec"]
    median_motion = float(motion.get("median_motion_energy", 0.0) or 0.0)
    zero_static_sinks = (len(motion.get("static_retention_sinks", [])) == 0)
    if 1.4 <= avg_cut <= 2.4:
        pacing_score = 95
    elif 0.8 <= avg_cut < 1.4:
        pacing_score = 85
    elif 2.4 < avg_cut <= 3.5:
        pacing_score = 70
    else:
        pacing_score = 45

    # Continuous animated motion-graphic / split-canvas reels sustain engagement inside single scenes
    # without hard camera cuts; credit active pixel flow + zero static retention sinks.
    if avg_cut > 2.4 and zero_static_sinks and median_motion >= 0.35:
        pacing_score = max(pacing_score, 82 if avg_cut <= 4.5 else 76)

    if len(motion["static_retention_sinks"]) > 0:
        pacing_score -= min(30, len(motion["static_retention_sinks"]) * 12)
    if silence.get("has_long_internal_pause", False):
        pacing_score -= 8

    if retention and retention.get("has_mid_open_loop"):
        pacing_score += 8

    pacing_score = max(20, min(100, pacing_score))

    # 4. Audio Quality & Dynamics Score (EBU R128 + Dynamic Contrast)
    audio_score = 85
    if loudness["loudness_compliance"] == "OPTIMAL":
        audio_score += 10
    elif loudness["loudness_compliance"] == "TOO_QUIET_VOLUME_DROP_RISK":
        audio_score -= 25
    elif loudness["loudness_compliance"] == "TOO_LOUD_HEAVY_COMPRESSION_RISK":
        audio_score -= 15

    if loudness["true_peak_dbfs"] is not None and loudness["true_peak_dbfs"] > 0.0:
        audio_score -= 15

    ac_status = (skip_audit.get("audio_dynamic_contrast") or {}).get("status", "UNAVAILABLE")
    if ac_status == "CINEMATIC_DYNAMIC":
        audio_score += 5
    elif ac_status == "FLAT_AUDIO_ENVELOPE":
        audio_score -= 5
    audio_score = max(20, min(100, audio_score))

    # 5. Multi-Modal Infinite Loop Score
    loop_score = loop["composite_loop_score"]
    if retention and retention.get("has_loop_bridge"):
        loop_score = min(100, loop_score + 8)

    # 6. Safe-Zone Compliance
    safe_score = safe_zone["safe_zone_score"]

    # 7. Semantic Retention Engineering Score
    ret_score = retention.get("retention_score", 70) if retention else 70
    if skip_audit.get("sawtooth_rehook_status") == "LOW_REHOOK_CADENCE":
        ret_score = max(20, ret_score - 6)

    # Weighted Composite Virality Score (Normalized to 100; uses calibrated weights when active)
    weights = dict(_SL_DEFAULT_WEIGHTS)
    weights_source = "default"
    if weights_mode != "default" and load_calibrated_weights is not None:
        cal = load_calibrated_weights()
        if (weights_mode == "calibrated" and cal.get("weights")) or (
            weights_mode == "auto" and cal.get("active") and cal.get("weights")
        ):
            weights = dict(cal["weights"])
            weights_source = f"calibrated (n={cal.get('sample_count', 0)})"

    composite_virality = int(
        (hook_score * float(weights["hook_velocity_score"])) +
        (pacing_score * float(weights["pacing_motion_score"])) +
        (audio_score * float(weights["audio_dynamics_score"])) +
        (loop_score * float(weights["infinite_loop_score"])) +
        (safe_score * float(weights["safe_zone_compliance_score"])) +
        (ret_score * float(weights["retention_engineering_score"])) +
        (format_score * float(weights["format_aspect_ratio_score"]))
    )

    # 8. Heuristic APV, 3s hold / skip-rate and platform estimates (hand-set factors, not calibrated)
    if duration <= 15:
        base_apv_factor = 1.25
    elif duration <= 35:
        base_apv_factor = 0.95
    elif skip_audit.get("sawtooth_rehook_status") == "STRONG_SAWTOOTH" and zero_static_sinks:
        base_apv_factor = 0.85
    else:
        base_apv_factor = 0.75
    pred_apv = int(composite_virality * base_apv_factor)

    if loop_score >= 80:
        pred_apv = min(140, int(pred_apv * 1.30))
    elif loop_score >= 60:
        pred_apv = min(120, int(pred_apv * 1.15))

    if retention and retention.get("has_cascading_loops"):
        pred_apv = min(145, int(pred_apv * 1.10))

    # Heuristic Instagram Reels 3s hold & skip-rate estimate (linear in hook_score; not calibrated)
    focal_adj = 6.0 if focal_status == "STRONG" else (-10.0 if focal_status == "EMPTY_HOOK_FOCAL_ZONE" else 0.0)
    audio_adj = 4.0 if ac_status == "CINEMATIC_DYNAMIC" else (-3.0 if ac_status == "FLAT_AUDIO_ENVELOPE" else 0.0)
    pred_3s_hold = round(max(22.0, min(78.0, (hook_score * 0.68) + focal_adj + audio_adj)), 1)
    pred_skip_rate = round(100.0 - pred_3s_hold, 1)
    skip_risk_tier = (
        "LOW_SKIP_RISK" if pred_skip_rate <= 35.0
        else ("MODERATE_SKIP_RISK" if pred_skip_rate <= 48.0 else "HIGH_SKIP_RISK")
    )

    if duration <= 15:
        pred_vvsa = min(88, int(hook_score * 0.88 + 8))
        pred_completion = min(85, int(composite_virality * 0.85 + 5))
    elif duration <= 35:
        pred_vvsa = min(85, int(hook_score * 0.85 + 5))
        pred_completion = min(78, int(composite_virality * 0.78 + 2))
    else:
        pred_vvsa = min(82, int(hook_score * 0.82 + 2))
        pred_completion = min(68, int(composite_virality * 0.68))

    return {
        "composite_virality_score": composite_virality,
        "weights_source": weights_source,
        "weights_used": weights,
        "sub_scores": {
            "hook_velocity_score": hook_score,
            "pacing_motion_score": pacing_score,
            "audio_dynamics_score": audio_score,
            "infinite_loop_score": loop_score,
            "safe_zone_compliance_score": safe_score,
            "retention_engineering_score": ret_score,
            "format_aspect_ratio_score": format_score
        },
        "algorithmic_predictions": {
            "predicted_3s_hold_pct": pred_3s_hold,
            "predicted_skip_rate_pct": pred_skip_rate,
            "target_skip_rate_pct": 35.0,
            "skip_risk_tier": skip_risk_tier,
            "predicted_vvsa_pct": pred_vvsa,
            "target_vvsa_pct": 75,
            "predicted_tiktok_completion_pct": pred_completion,
            "target_tiktok_completion_pct": 70,
            "predicted_apv_pct": pred_apv,
            "reels_sends_multiplier": "HIGH" if composite_virality >= 80 else ("MODERATE" if composite_virality >= 65 else "LOW")
        }
    }

def _extract_script_text_from_file(script_path: str) -> str:
    """
    Loads spoken script text cleanly from .txt/.srt/.vtt, prompts.json,
    generate_script JSON, Three.js diorama dialogue.json, or prompts.md.
    """
    p = Path(script_path)
    if not p.exists() or not p.is_file():
        return ""
    raw = p.read_text(encoding="utf-8", errors="ignore")
    suffix = p.suffix.lower()

    if suffix == ".json":
        try:
            data = json.loads(raw)
        except Exception:
            return raw
        if isinstance(data, dict):
            # 1) generate_script.py JSON output
            if isinstance(data.get("teleprompter_script"), str) and data["teleprompter_script"].strip():
                return data["teleprompter_script"].strip()
            # 2) prompts.json manifest -> preserve Part N: labels for Law 1 first-2s window accuracy
            parts = data.get("parts")
            if isinstance(parts, list) and parts:
                lines = []
                for idx, part in enumerate(parts, 1):
                    if not isinstance(part, dict):
                        continue
                    txt = (part.get("script_line") or part.get("dialogue") or "").strip()
                    if txt:
                        pnum = part.get("part_number", idx)
                        lines.append(f"Part {pnum}: {txt}")
                if lines:
                    return "\n".join(lines)
            # 3) threejs_diorama dialogue.json / dialogue_timings.json
            turns = data.get("turns")
            if isinstance(turns, list) and turns:
                turn_lines = [str(t.get("text", "")).strip() for t in turns if isinstance(t, dict) and str(t.get("text", "")).strip()]
                if turn_lines:
                    return "\n".join(turn_lines)
        return raw

    if suffix == ".md":
        # Prefer extracted Turkish dialogue lines from prompts.md so metadata prose does not pollute First-2s check
        quoted = re.findall(r'Exact verbatim Turkish dialogue:\s*"([^"]+)"', raw)
        if quoted:
            return "\n".join(f"Part {idx}: {q.strip()}" for idx, q in enumerate(quoted, 1) if q.strip())
        # Fallback: blockquote spoken script lines (`> "..."`)
        bq = re.findall(r'^>\s*"([^"]{12,})"', raw, flags=re.MULTILINE)
        if bq:
            return "\n".join(f"Part {idx}: {q.strip()}" for idx, q in enumerate(bq, 1) if q.strip())
        return raw

    return raw


def _auto_discover_script_for_video(video_path: str) -> tuple[str, str]:
    """
    Auto-locates spoken script/transcript for a rendered video:
    1) Same-stem files (.txt, .srt, .vtt, _script.txt, _prompt.md)
    2) Project directory sources (script.txt, prompts.json, composition/dialogue.json,
       composition/dialogue_timings.json, prompts.md).
    """
    base_no_ext = os.path.splitext(video_path)[0]
    for candidate_ext in [".txt", ".srt", ".vtt", "_script.txt", "_prompt.md"]:
        cand = base_no_ext + candidate_ext
        if os.path.exists(cand):
            txt = _extract_script_text_from_file(cand)
            if txt.strip():
                return txt, cand

    vdir = Path(video_path).parent
    project_candidates = [
        vdir / "script.txt",
        vdir / "prompts.json",
        vdir / "composition" / "dialogue.json",
        vdir / "composition" / "dialogue_timings.json",
        vdir / "prompts.md",
    ]
    for cand_p in project_candidates:
        if cand_p.exists() and cand_p.is_file():
            txt = _extract_script_text_from_file(str(cand_p))
            if txt.strip():
                return txt, str(cand_p)

    return "", ""


def main():
    parser = argparse.ArgumentParser(description="AI Video Virality & Retention Predictor (v2.8.0)")
    parser.add_argument("video_path", help="Path to input video file (.mp4, .mov)")
    parser.add_argument("--script", default=None, help="Path to script/transcript file (.txt/.srt/.json/.md) or raw text to audit 40-point retention cues")
    parser.add_argument("--weights", choices=["auto", "default", "calibrated"], default="auto", help="Scoring weight profile (auto uses calibrated_weights.json when active)")
    parser.add_argument("--output-dir", default="/tmp/virality_eval", help="Directory to save keyframes & full JSON report")
    parser.add_argument("--json", action="store_true", help="Print raw JSON to stdout")
    args = parser.parse_args()

    video_path = os.path.abspath(args.video_path)
    if not os.path.exists(video_path):
        print(f"Error: Video file not found at {video_path}", file=sys.stderr)
        sys.exit(1)

    output_dir = os.path.abspath(args.output_dir)
    os.makedirs(output_dir, exist_ok=True)

    # Resolve Script / Transcript for 40-point retention check
    script_text = ""
    script_source = ""
    if args.script:
        if os.path.exists(args.script):
            script_text = _extract_script_text_from_file(args.script)
            script_source = os.path.abspath(args.script)
        else:
            script_text = args.script
            script_source = "inline_text"
    else:
        script_text, script_source = _auto_discover_script_for_video(video_path)

    # 1. Video metadata
    meta = probe_video_metadata(video_path)
    duration = meta["duration"]
    video_stream = meta["video_stream"]
    meta_clean = {
        "file_path": video_path,
        "file_size_mb": meta["size_mb"],
        "duration": round(duration, 2),
        "width": meta["width"],
        "height": meta["height"],
        "aspect_ratio": round(meta["width"] / meta["height"], 3) if meta["height"] else 0,
        "is_9_16_vertical": meta["is_9_16"],
        "has_audio": meta["has_audio"],
        "video_codec": video_stream.get("codec_name")
    }

    # 2. Audio EBU R128 & silence analysis
    loudness = analyze_ebur128_loudness(video_path) if meta["has_audio"] else {"integrated_lufs": None, "loudness_compliance": "NO_AUDIO"}
    silence = analyze_hook_latency_and_silence(video_path) if meta["has_audio"] else {"silence_intervals": [], "hook_silence_detected": True, "dead_air_at_start": True}

    # 3. Scene cuts & pacing
    cuts = analyze_scene_cuts(video_path, duration)

    # 4. Farneback Optical Flow Motion Energy
    motion = analyze_motion_energy_and_static_sinks(video_path, duration)

    # 5. Keyframes extraction
    keyframes = extract_keyframes(video_path, duration, output_dir)

    # 6. Safe-Zone Occlusion Check
    safe_zone = audit_safe_zone_occlusions(keyframes)

    # 7. Multi-Modal Infinite Loop Continuity
    loop = audit_infinite_loop(video_path, duration)

    # 8. 40-Point Semantic Retention Cues Audit
    retention = audit_semantic_retention_cues(script_text)
    if script_source:
        retention["script_source"] = script_source

    # 8.5 Honest 4-Channel Skip-Rate & Hook Focal-Zone Audit (v3.0)
    skip_audit = audit_skip_rate_and_hook_channels(
        keyframes, video_path, duration, script_text=script_text, has_audio=meta["has_audio"]
    )

    # 9. Advanced Virality & Retention Scoring
    virality = compute_advanced_virality_score(
        meta_clean, loudness, silence, cuts, motion, loop, safe_zone, retention,
        skip_audit=skip_audit, weights_mode=args.weights
    )

    # Assemble comprehensive report
    report = {
        "status": "SUCCESS",
        "engine": "video-virality-predictor-v3.0.0",
        "timestamp": datetime.now().isoformat(),
        "video_metadata": meta_clean,
        "virality_evaluation": virality,
        "skip_rate_audit": skip_audit,
        "retention_engineering_analysis": retention,
        "audio_ebur128": loudness,
        "hook_silence_analysis": silence,
        "motion_energy_analysis": motion,
        "pacing_analysis": cuts,
        "infinite_loop_analysis": loop,
        "safe_zone_analysis": safe_zone,
        "extracted_keyframes": keyframes,
        "output_directory": output_dir
    }
    report["diagnostic_codes"] = (
        extract_audit_diagnostic_codes(report) if extract_audit_diagnostic_codes is not None else []
    )

    report_file = os.path.join(output_dir, "virality_deep_report.json")
    with open(report_file, "w") as f:
        json.dump(report, f, indent=2)

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        v_score = virality["composite_virality_score"]
        preds = virality["algorithmic_predictions"]
        ac = skip_audit.get("audio_dynamic_contrast", {})
        print(f"==================================================")
        print(f"🚀 AI VIDEO VIRALITY PREDICTOR - DEEP AUDIT REPORT (v3.0.0)")
        print(f"==================================================")
        print(f"🏆 Composite Virality Score: {v_score} / 100")
        print(f"📊 Platform Forecasts:")
        print(f"   - Instagram 3s Skip Rate:    {preds['predicted_skip_rate_pct']}% ({preds['skip_risk_tier']} | Target: <={preds['target_skip_rate_pct']}%)")
        print(f"   - Instagram 3s Hold Rate:    {preds['predicted_3s_hold_pct']}%")
        print(f"   - YouTube Shorts VVSA:       {preds['predicted_vvsa_pct']}% (Viral Benchmark: >{preds['target_vvsa_pct']}%)")
        print(f"   - TikTok Completion:         {preds['predicted_tiktok_completion_pct']}% (Viral Benchmark: >{preds['target_tiktok_completion_pct']}%)")
        print(f"   - Predicted Retention (APV): {preds['predicted_apv_pct']}% (Algorithmic Loop Bonus Applied)")
        print(f"   - Instagram DM Share:        {preds['reels_sends_multiplier']}")
        print(f"--------------------------------------------------")
        print(f"🎯 Hook Velocity Score: {virality['sub_scores']['hook_velocity_score']}/100")
        print(f"   - 0-1s Upper-Center Focal:   {skip_audit['hook_focal_zone_status']} (0s={skip_audit['focal_sharpness_0s']}, 0.8s={skip_audit['focal_sharpness_08s']}, mean={skip_audit['focal_sharpness_mean']})")
        fsw_txt = f"{skip_audit['first_sentence_words']}w" if skip_audit["first_sentence_words"] is not None else "N/A"
        print(f"   - Verbal Hook Compression:   {skip_audit['verbal_hook_status']} ({fsw_txt}) | Sawtooth Re-Hooks: {skip_audit['sawtooth_rehook_count']} ({skip_audit['sawtooth_rehook_status']})")
        print(f"   - Dead Air at Frame 0:       {'⚠️ YES (>0.35s lag)' if silence['dead_air_at_start'] else 'No (Fast Start)'}")
        print(f"   - Hook Motion Energy:        {motion['avg_hook_energy']} ({motion['hook_energy_multiplier']}x median energy)")
        print(f"✂️ Pacing & Motion Score: {virality['sub_scores']['pacing_motion_score']}/100")
        print(f"   - Total Cuts: {cuts['total_shots']} | Avg Shot: {cuts['avg_shot_duration_sec']}s")
        print(f"   - Static Sinks (>=2.0s frozen): {len(motion['static_retention_sinks'])} detected")
        if silence.get("has_long_internal_pause", False):
            print(f"   - ⚠️ Longest Internal Pause: {silence.get('max_internal_silence_sec')*1000:.0f}ms at {silence.get('worst_silence_start_sec')}s (Pacing Penalty -8, --tighten-gaps recommended)")
        else:
            print(f"   - Internal Pauses: Optimal (<{silence.get('max_internal_silence_sec', 0)*1000:.0f}ms)")
        print(f"🔊 Audio Loudness (EBU R128): {loudness['integrated_lufs']} LUFS ({loudness['loudness_compliance']}) | Dynamic Contrast: {ac.get('rms_spread_db')} dB ({ac.get('status')})")
        print(f"🔄 Infinite Loop Score: {loop['composite_loop_score']}/100 ({loop['verdict']})")
        print(f"   - Optical SSIM: {loop['visual_ssim']} (Core CTA-Masked: {loop.get('visual_ssim_core_cta_masked', 'N/A')})")
        print(f"   - Acoustic Tail Ramp: {loop.get('acoustic_loop_score', 0)}/100 ({loop.get('acoustic_details', {}).get('status', 'N/A')})")
        print(f"🛡️ Safe-Zone Occlusions: {safe_zone['violations_found']} risks detected (Edge-Clips: {safe_zone.get('edge_clip_violations', 0)}, Checked: {safe_zone.get('keyframes_checked', 0)} frames)")
        for v in safe_zone.get("violations", [])[:4]:
            print(f"   - ⚠️ [{v['frame']}] {v['area']}: {v['risk']}")
        print(f"🧠 40-Point Retention Framework: {retention['retention_score']}/100 ({retention['status']})")
        if retention['detected_count'] > 0:
            cues_summary = ", ".join([f"#{c['id']} {c['name']}" for c in retention['detected_cues'][:6]])
            print(f"   - Detected Cues ({retention['detected_count']}): {cues_summary}")
            if retention.get('has_cascading_loops'):
                print(f"   - ⚡ Cascading Value-Loop Architecture: VERIFIED (+10% APV bonus)")
            for hw in retention.get("hook_copy_quality", {}).get("warnings", []):
                print(f"   - ⚠️  Hook Copy Guard: {hw}")
        else:
            print(f"   - Detected Cues: None provided (use --script to audit verbal hooks)")

        print(f"--------------------------------------------------")
        print(f"📄 Full JSON Report: {report_file}")
        print(f"🖼️ Keyframes Saved in: {output_dir}/keyframes")

if __name__ == "__main__":
    main()

