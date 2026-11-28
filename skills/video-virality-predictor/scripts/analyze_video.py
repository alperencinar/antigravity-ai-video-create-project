#!/usr/bin/env python3
"""
video-virality-predictor (v2.5.0): Autonomous Short-Form Video Virality & Retention Engine
Specialized for TikTok, Instagram Reels, and YouTube Shorts (9:16 Vertical)

Upgrades in v2.5:
- Multi-Modal Infinite Loop Engine: Optical SSIM (full + CTA-masked core) + Acoustic Tail Ramp Continuity.
- Algorithmic APV Multiplier: Loops with verified seamless boundaries trigger ByteDance/Shorts retention boosts (APV > 100%).
- CTA-Aware Loop Tolerance: Clean 2D graphics overlays in lower safe-zone don't artificially zero out loop scores.
"""

import os
import sys
import json
import argparse
import subprocess
import re
from datetime import datetime
import cv2
import numpy as np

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
                
    return {
        "median_motion_energy": round(median_e, 3),
        "avg_hook_energy": round(avg_hook_e, 3),
        "hook_energy_multiplier": hook_mult,
        "hook_has_motion_spike": hook_spike,
        "static_retention_sinks": static_sinks
    }

def extract_keyframes(video_path, duration, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    timestamps = [0.0, 0.8, 1.5, 3.0, 5.0, 10.0, 15.0, max(0.0, duration - 0.2)]
    timestamps = sorted(list(set([t for t in timestamps if t <= duration])))
    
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

def audit_safe_zone_occlusions(keyframes_dict):
    """Inspects high-contrast edge regions in keyframes to ensure content is inside the 9:16 safe-zone."""
    violations = []
    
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

    safe_score = max(30, 100 - (len(violations) * 15))
    return {
        "safe_zone_score": safe_score,
        "violations_found": len(violations),
        "violations": violations[:4]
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
    2: {"name": "Add a Problem", "category": "Cognitive Open Loop", "pattern": r"(?:ama\s+bir\s+problem|tek\s+bir\s+sorun|büyük\s+bir\s+engel|problem\s+şu|but\s+there'?s\s+one\s+problem|the\s+problem\s+is)"},
    3: {"name": "Tease What's Coming", "category": "Cognitive Open Loop", "pattern": r"(?:sonucu\s+görene\s+kadar|sonuna\s+kadar|bekle|şok\s+olacaksın|wait\s+until|until\s+the\s+end)"},
    4: {"name": "Show Proof", "category": "Initial Hook", "pattern": r"(?:işte\s+kanıt|kanıtı|dashboard|canlı\s+sonuç|veriler|here'?s\s+the\s+proof|the\s+data)"},
    5: {"name": "Add a Twist", "category": "Cognitive Open Loop", "pattern": r"(?:garip\s+bir\s+şey|beklenmedik|ters\s+köşe|but\s+then\s+something|weird\s+happened|plot\s+twist)"},
    6: {"name": "Show a Comment", "category": "Social Proof", "pattern": r"(?:yorum|gelen\s+mesaj|soru|comment|someone\s+asked)"},
    7: {"name": "Make a Comparison", "category": "Initial Hook", "pattern": r"(?:\bvs\b|kıyasla|karşılaştır|karşı|versus|compared\s+to)"},
    8: {"name": "Reveal a Mistake", "category": "Cognitive Open Loop", "pattern": r"(?:yaptığım\s+hata|nerede\s+yanlış|çuvalladım|batırdım|where\s+i\s+went\s+wrong|my\s+mistake)"},
    9: {"name": "Show a Before & After", "category": "Initial Hook", "pattern": r"(?:önce.*sonra|before.*after|dönüşüm|before\s+and\s+after)"},
    10: {"name": "Warn Them", "category": "Initial Hook", "pattern": r"(?:sakın|dur|yapma|yapmayın|don'?t\s+do\s+this|stop\s+scrolling|warning|uyarı)"},
    11: {"name": "Reveal a Number", "category": "Initial Hook", "pattern": r"(?:\b\d+%\b|%\d+|\b\d+\s*(?:bin|k|milyon|tl|dolar|usd|saat|dakika|adım)\b|only\s*\d+%)"},
    12: {"name": "Challenge Them", "category": "Initial Hook", "pattern": r"(?:\bfark\s+edebildin\s+mi\b|hatayı\s+bul|can\s+you\s+spot|meydan\s+okuyorum|challenge)"},
    13: {"name": "Hold Back the Answer", "category": "Cognitive Open Loop", "pattern": r"(?:söylemeden\s+önce|anlatmadan\s+önce|before\s+i\s+tell\s+you|hold\s+on)"},
    14: {"name": "Show an Example", "category": "Social Proof", "pattern": r"(?:örneğin|şunu\s+kastediyorum|here'?s\s+what\s+i\s+mean|for\s+example)"},
    15: {"name": "Correct Yourself", "category": "Cognitive Open Loop", "pattern": r"(?:aslında.*yanlış|dur.*öyle\s+değil|actually.*wrong|wait\s+no)"},
    16: {"name": "Raise the Stakes", "category": "Cognitive Open Loop", "pattern": r"(?:daha\s+da\s+kötüsü|bununla\s+bitmiyor|and\s+it\s+gets\s+worse|stakes)"},
    17: {"name": "Reveal Something Hidden", "category": "Cognitive Open Loop", "pattern": r"(?:görmediğiniz|saklanan|gizli|perde\s+arkası|what\s+you\s+don'?t\s+see|hidden)"},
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
    35: {"name": "Cascading Open Loop 1 (Pre-Drop)", "category": "Cascading Loop", "pattern": r"(?:bir\s+şey\s+daha\s+var|one\s+more\s+thing|bitmedi\s+ama)"},
    36: {"name": "Cascading Open Loop 2 (Mess-Up Trap)", "category": "Cascading Loop", "pattern": r"(?:çoğu\s*(?:insanın|kişinin)\s*çuvalladığı|hata\s*yaptığı|en\s*büyük\s*tuzak|where\s*(?:most\s*people)?\s*mess\s*up)"},
    37: {"name": "DM Automation Keyword Funnel", "category": "Social Proof", "pattern": r"(?:yorum(?:a|lara)?\s*(?:['\"]?\S+['\"]?\s*)?(?:yap|yaz)|comment\s*['\"].*?['\"]|dm\s*gönder|dm'den\s*atayım)"},
    38: {"name": "Zero-Jargon Barrier Removal Hook", "category": "Initial Hook", "pattern": r"(?:tek\s+kuruş|ekstra\s+para\s+harcamadan|kamera\s+açmadan|bedava\s+yayınladım|without\s+spending|zero\s+extra\s+cost|no\s+camera)"}
}

FIRST_2S_JARGON_RE = re.compile(
    r"(?:(?:^|\s)/[a-z0-9][a-z0-9_-]{2,}|\b(?:api|cli|sdk|json|yaml|mcp|ffmpeg|repo|repoyu|github|script|terminal)\b|https?://\S+)",
    re.IGNORECASE,
)
MECHANISM_CTA_KEYWORDS = {"REPO", "FLOW", "CLI", "API", "JSON", "GIT", "SDK", "SCRIPT", "MCP", "CODE", "GITHUB"}


def audit_hook_copy_quality(script_or_text):
    """Checks the opening ~2s (first 8 words) for mass-audience jargon leaks and mechanism-word CTAs."""
    if not script_or_text or not script_or_text.strip():
        return {"status": "NOT_PROVIDED", "first_2s_clean": True, "first_2s_jargon_hits": [], "mechanism_cta_warning": None, "warnings": []}

    cleaned = re.sub(r"(?:^|\n)\s*Part\s*\d+[^\n:]*:\s*", " ", script_or_text, flags=re.IGNORECASE).strip()
    opening_window = " ".join(re.findall(r"\S+", cleaned)[:8])
    jargon_hits = [m.group(0).strip() for m in FIRST_2S_JARGON_RE.finditer(opening_window)]

    warnings = []
    if jargon_hits:
        warnings.append(
            f"First-2s jargon detected ({', '.join(jargon_hits)}) — remove slash-commands/dev acronyms from opening 8 words to avoid losing non-tech viewers and Frame-0 pronunciation glitches."
        )

    cta_match = re.search(r"(?:yoruma|yorumlara|comment)\s+['\"]?([A-Za-zÇĞİÖŞÜçğıöşü0-9_-]{2,15})['\"]?", script_or_text, flags=re.IGNORECASE)
    mechanism_cta_warning = None
    if cta_match and cta_match.group(1).upper() in MECHANISM_CTA_KEYWORDS:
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

def compute_advanced_virality_score(meta, loudness, silence, cuts, motion, loop, safe_zone, retention=None):
    duration = meta["duration"]
    
    # 1. Format Score (9:16 vertical check)
    is_vertical = meta.get("is_9_16_vertical", meta.get("is_9_16", False))
    format_score = 100 if is_vertical else 35

    # 2. Hook Saliency & Velocity Score (0 - 1.5s)
    hook_score = 80
    if silence["dead_air_at_start"]:
        hook_score -= 30
    elif silence["hook_silence_detected"]:
        hook_score -= 15
        
    if motion["hook_has_motion_spike"]:
        hook_score += 15
    else:
        hook_score -= 10
        
    if cuts["cuts_in_first_3s"] >= 1:
        hook_score += 10

    if retention and retention.get("has_initial_hook"):
        hook_score += 8
        
    hook_score = max(20, min(100, hook_score))

    # 3. Pacing & Motion Continuity Score
    avg_cut = cuts["avg_shot_duration_sec"]
    if 1.4 <= avg_cut <= 2.4:
        pacing_score = 95
    elif 0.8 <= avg_cut < 1.4:
        pacing_score = 85
    elif 2.4 < avg_cut <= 3.5:
        pacing_score = 70
    else:
        pacing_score = 45

    if len(motion["static_retention_sinks"]) > 0:
        pacing_score -= min(30, len(motion["static_retention_sinks"]) * 12)
    if silence.get("has_long_internal_pause", False):
        pacing_score -= 8
        
    if retention and retention.get("has_mid_open_loop"):
        pacing_score += 8

    pacing_score = max(20, min(100, pacing_score))

    # 4. Audio Quality & Dynamics Score
    audio_score = 85
    if loudness["loudness_compliance"] == "OPTIMAL":
        audio_score += 10
    elif loudness["loudness_compliance"] == "TOO_QUIET_VOLUME_DROP_RISK":
        audio_score -= 25
    elif loudness["loudness_compliance"] == "TOO_LOUD_HEAVY_COMPRESSION_RISK":
        audio_score -= 15

    if loudness["true_peak_dbfs"] is not None and loudness["true_peak_dbfs"] > 0.0:
        audio_score -= 15
    audio_score = max(20, min(100, audio_score))

    # 5. Multi-Modal Infinite Loop Score
    loop_score = loop["composite_loop_score"]
    if retention and retention.get("has_loop_bridge"):
        loop_score = min(100, loop_score + 8)

    # 6. Safe-Zone Compliance
    safe_score = safe_zone["safe_zone_score"]

    # 7. Semantic Retention Engineering Score
    ret_score = retention.get("retention_score", 70) if retention else 70

    # Weighted Composite Virality Score (Normalized to 100)
    composite_virality = int(
        (hook_score * 0.30) +
        (pacing_score * 0.20) +
        (audio_score * 0.15) +
        (loop_score * 0.10) +
        (safe_score * 0.10) +
        (ret_score * 0.10) +
        (format_score * 0.05)
    )

    # 8. ByteDance-Style Debiased Retention & Platform Predictions with Loop Multiplier
    base_apv_factor = 1.25 if duration <= 15 else (0.95 if duration <= 35 else 0.75)
    pred_apv = int(composite_virality * base_apv_factor)

    # Algorithmic Loop APV Bonus:
    if loop_score >= 80:
        pred_apv = min(140, int(pred_apv * 1.30))
    elif loop_score >= 60:
        pred_apv = min(120, int(pred_apv * 1.15))

    if retention and retention.get("has_cascading_loops"):
        pred_apv = min(145, int(pred_apv * 1.10))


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
            "predicted_vvsa_pct": pred_vvsa,
            "target_vvsa_pct": 75,
            "predicted_tiktok_completion_pct": pred_completion,
            "target_tiktok_completion_pct": 70,
            "predicted_apv_pct": pred_apv,
            "reels_sends_multiplier": "HIGH" if composite_virality >= 80 else ("MODERATE" if composite_virality >= 65 else "LOW")
        }
    }

def main():
    parser = argparse.ArgumentParser(description="AI Video Virality & Retention Predictor (v2.6.0)")
    parser.add_argument("video_path", help="Path to input video file (.mp4, .mov)")
    parser.add_argument("--script", default=None, help="Path to script/transcript file or raw text to audit 30-point retention cues")
    parser.add_argument("--output-dir", default="/tmp/virality_eval", help="Directory to save keyframes & full JSON report")
    parser.add_argument("--json", action="store_true", help="Print raw JSON to stdout")
    args = parser.parse_args()

    video_path = os.path.abspath(args.video_path)
    if not os.path.exists(video_path):
        print(f"Error: Video file not found at {video_path}", file=sys.stderr)
        sys.exit(1)

    output_dir = os.path.abspath(args.output_dir)
    os.makedirs(output_dir, exist_ok=True)

    # Resolve Script / Transcript for 30-point retention check
    script_text = ""
    if args.script:
        if os.path.exists(args.script):
            with open(args.script, "r", encoding="utf-8", errors="ignore") as sf:
                script_text = sf.read()
        else:
            script_text = args.script
    else:
        # Check auto-located files
        base_no_ext = os.path.splitext(video_path)[0]
        for candidate_ext in [".txt", ".srt", ".vtt", "_script.txt", "_prompt.md"]:
            cand = base_no_ext + candidate_ext
            if os.path.exists(cand):
                with open(cand, "r", encoding="utf-8", errors="ignore") as cf:
                    script_text = cf.read()
                break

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

    # 8. 30-Point Semantic Retention Cues Audit
    retention = audit_semantic_retention_cues(script_text)

    # 9. Advanced Virality & Retention Scoring
    virality = compute_advanced_virality_score(meta_clean, loudness, silence, cuts, motion, loop, safe_zone, retention)

    # Assemble comprehensive report
    report = {
        "status": "SUCCESS",
        "engine": "video-virality-predictor-v2.6.0",
        "timestamp": datetime.now().isoformat(),
        "video_metadata": meta_clean,
        "virality_evaluation": virality,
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

    report_file = os.path.join(output_dir, "virality_deep_report.json")
    with open(report_file, "w") as f:
        json.dump(report, f, indent=2)

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        v_score = virality["composite_virality_score"]
        preds = virality["algorithmic_predictions"]
        print(f"==================================================")
        print(f"🚀 AI VIDEO VIRALITY PREDICTOR - DEEP AUDIT REPORT (v2.6.0)")
        print(f"==================================================")
        print(f"🏆 Composite Virality Score: {v_score} / 100")
        print(f"📊 Platform Forecasts:")
        print(f"   - YouTube Shorts VVSA:       {preds['predicted_vvsa_pct']}% (Viral Benchmark: >{preds['target_vvsa_pct']}%)")
        print(f"   - TikTok Completion:         {preds['predicted_tiktok_completion_pct']}% (Viral Benchmark: >{preds['target_tiktok_completion_pct']}%)")
        print(f"   - Predicted Retention (APV): {preds['predicted_apv_pct']}% (Algorithmic Loop Bonus Applied)")
        print(f"   - Instagram DM Share:        {preds['reels_sends_multiplier']}")
        print(f"--------------------------------------------------")
        print(f"🎯 Hook Velocity Score: {virality['sub_scores']['hook_velocity_score']}/100")
        print(f"   - Dead Air at Frame 0: {'⚠️ YES (>0.35s lag)' if silence['dead_air_at_start'] else 'No (Fast Start)'}")
        print(f"   - Hook Motion Energy:  {motion['avg_hook_energy']} ({motion['hook_energy_multiplier']}x median energy)")
        print(f"✂️ Pacing & Motion Score: {virality['sub_scores']['pacing_motion_score']}/100")
        print(f"   - Total Cuts: {cuts['total_shots']} | Avg Shot: {cuts['avg_shot_duration_sec']}s")
        print(f"   - Static Sinks (>=2.0s frozen): {len(motion['static_retention_sinks'])} detected")
        if silence.get("has_long_internal_pause", False):
            print(f"   - ⚠️ Longest Internal Pause: {silence.get('max_internal_silence_sec')*1000:.0f}ms at {silence.get('worst_silence_start_sec')}s (Pacing Penalty -8, --tighten-gaps recommended)")
        else:
            print(f"   - Internal Pauses: Optimal (<{silence.get('max_internal_silence_sec', 0)*1000:.0f}ms)")
        print(f"🔊 Audio Loudness (EBU R128): {loudness['integrated_lufs']} LUFS ({loudness['loudness_compliance']})")
        print(f"🔄 Infinite Loop Score: {loop['composite_loop_score']}/100 ({loop['verdict']})")
        print(f"   - Optical SSIM: {loop['visual_ssim']} (Core CTA-Masked: {loop.get('visual_ssim_core_cta_masked', 'N/A')})")
        print(f"   - Acoustic Tail Ramp: {loop.get('acoustic_loop_score', 0)}/100 ({loop.get('acoustic_details', {}).get('status', 'N/A')})")
        print(f"🛡️ Safe-Zone Occlusions: {safe_zone['violations_found']} risks detected")
        print(f"🧠 30-Point Retention Framework: {retention['retention_score']}/100 ({retention['status']})")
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

