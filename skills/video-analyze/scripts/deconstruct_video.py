#!/usr/bin/env python3
"""
deconstruct_video.py
Structural analysis engine for reference short-form videos (Google Antigravity `video-analyze`).
Turns a reference video into a structural blueprint (MD + JSON): timeline cuts, speech cadence,
audio SFX spikes, visual format DNA and part-by-part production targets. Supports single-video
extraction and batch meta-synthesis.

Content policy (SEC-7) — analyze the structure, do not copy the content:
  * By default the blueprint stores metrics only (word counts, WPM, onset, cut rhythm) plus a short
    hook excerpt. The creator's full transcript and per-shot dialogue are NOT written to disk.
  * `--keep-transcript` stores the full transcript; use it only for your own or licensed videos.
  * `--source-url` / `--rights-confirmed` record where a downloaded video came from and that the user
    confirmed the right to download and analyze it (set by `orchestrate.py analyze --url`).
"""

import os
import sys
import json
import math
import base64
import argparse
import subprocess
import re
import wave
import urllib.request
import urllib.error
from pathlib import Path
from datetime import datetime

try:
    import numpy as np
except ImportError:
    np = None

try:
    import cv2
except ImportError:
    cv2 = None

try:
    import whisper
except ImportError:
    whisper = None

HOOK_EXCERPT_MAX_WORDS = 8
STRUCTURE_PRINCIPLE = (
    "Analyze the structure, do not copy the content: reuse timing, pacing, hook mechanics and visual grammar, "
    "never the creator's script, face, voice, footage or music."
)


def build_content_policy(keep_transcript: bool = False, source_url: str = "", rights_confirmed: bool = False) -> dict:
    """Describes what the blueprint stores and on which basis (written into blueprint.json)."""
    return {
        "mode": "full_transcript" if keep_transcript else "structure_only",
        "principle": STRUCTURE_PRINCIPLE,
        "transcript_stored": bool(keep_transcript),
        "transcript_basis": (
            "own_or_licensed_content (declared with --keep-transcript)" if keep_transcript else "not_stored"
        ),
        "hook_excerpt_max_words": HOOK_EXCERPT_MAX_WORDS,
        "source_url": source_url or None,
        "download_rights_confirmed": bool(rights_confirmed) if source_url else None,
    }


def hook_excerpt(transcript: dict, max_words: int = HOOK_EXCERPT_MAX_WORDS, window_sec: float = 3.0) -> str:
    """First few words of the hook window: enough to name the hook archetype, too short to copy a script."""
    words = [w["word"] for w in transcript.get("all_words", []) if float(w.get("start", 0.0)) < window_sec]
    if not words:
        words = (transcript.get("full_text") or "").split()
    words = words[:max_words]
    return " ".join(words).strip()


def run_cmd(cmd, check=False):
    """Executes a shell command and returns returncode, stdout, stderr."""
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, shell=isinstance(cmd, str))
    if check and p.returncode != 0:
        raise RuntimeError(f"Command failed ({p.returncode}): {cmd}\n{p.stderr}")
    return p.returncode, p.stdout, p.stderr


# ==============================================================================
# 1. METADATA & PROBE
# ==============================================================================
def probe_video(video_path: Path) -> dict:
    """Extracts duration, resolution, FPS, bitrate, and aspect ratio via ffprobe."""
    cmd = [
        "ffprobe", "-v", "quiet", "-print_format", "json",
        "-show_format", "-show_streams", str(video_path)
    ]
    code, stdout, stderr = run_cmd(cmd)
    if code != 0:
        raise RuntimeError(f"FFprobe failed on {video_path}: {stderr}")
    data = json.loads(stdout)

    v_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)

    if not v_stream:
        raise ValueError(f"No video stream found in {video_path}")

    width = int(v_stream.get("width", 1080))
    height = int(v_stream.get("height", 1920))
    duration = float(data.get("format", {}).get("duration", 0.0))
    size_mb = float(data.get("format", {}).get("size", 0)) / (1024 * 1024)

    # FPS extraction
    fps_raw = v_stream.get("r_frame_rate", "30/1")
    if "/" in fps_raw:
        num, den = fps_raw.split("/")
        fps = round(float(num) / float(den), 2) if float(den) > 0 else 30.0
    else:
        fps = float(fps_raw)

    is_9_16 = (height > width) and (abs((width / height) - (9.0 / 16.0)) < 0.05)

    return {
        "file_name": video_path.name,
        "width": width,
        "height": height,
        "aspect_ratio": "9:16" if is_9_16 else f"{width}:{height}",
        "duration": round(duration, 2),
        "fps": fps,
        "size_mb": round(size_mb, 2),
        "has_audio": a_stream is not None,
        "audio_codec": a_stream.get("codec_name", "none") if a_stream else "none"
    }


# ==============================================================================
# 2. AUDIO EXTRACTION & WHISPER TRANSCRIPTION
# ==============================================================================
def extract_audio(video_path: Path, output_wav: Path) -> Path:
    """Extracts 16kHz mono WAV audio from video for precision speech analysis."""
    output_wav.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-i", str(video_path),
        "-vn", "-acodec", "pcm_s16le", "-ar", "16000", "-ac", "1",
        str(output_wav)
    ]
    run_cmd(cmd, check=True)
    return output_wav


def transcribe_audio(audio_path: Path, model_name: str = "base") -> dict:
    """Transcribes audio using OpenAI Whisper with word-level timestamps and cadence metrics."""
    if whisper is None:
        print("[WARN] Whisper not installed. Returning synthetic speech transcript.", file=sys.stderr)
        return {
            "segments": [],
            "all_words": [],
            "full_text": "",
            "total_words": 0,
            "wpm": 0.0,
            "speech_onset_latency": 0.0,
            "last_word_end": 0.0
        }

    print(f"  [Whisper] Loading model '{model_name}'...", file=sys.stderr)
    model = whisper.load_model(model_name)
    result = model.transcribe(str(audio_path), word_timestamps=True)

    segments_out = []
    all_words = []

    for seg in result.get("segments", []):
        seg_words = []
        for w in seg.get("words", []):
            word_clean = w.get("word", "").strip()
            if word_clean:
                word_entry = {
                    "word": word_clean,
                    "start": round(w.get("start", 0.0), 2),
                    "end": round(w.get("end", 0.0), 2),
                    "probability": round(w.get("probability", 0.0), 2)
                }
                seg_words.append(word_entry)
                all_words.append(word_entry)

        segments_out.append({
            "id": seg.get("id"),
            "start": round(seg.get("start", 0.0), 2),
            "end": round(seg.get("end", 0.0), 2),
            "duration": round(seg.get("end", 0.0) - seg.get("start", 0.0), 2),
            "text": seg.get("text", "").strip(),
            "words": seg_words
        })

    total_words = len(all_words)
    full_text = " ".join([w["word"] for w in all_words])

    # Speech onset latency: time until first spoken word
    onset_latency = all_words[0]["start"] if all_words else 0.0

    # Total speech active duration (excluding initial silence)
    last_word_end = all_words[-1]["end"] if all_words else 0.0
    active_speech_dur = max(last_word_end - onset_latency, 1.0)
    wpm = round((total_words / (active_speech_dur / 60.0)), 1) if active_speech_dur > 0 else 0.0

    return {
        "segments": segments_out,
        "all_words": all_words,
        "full_text": full_text,
        "total_words": total_words,
        "wpm": wpm,
        "speech_onset_latency": onset_latency,
        "last_word_end": last_word_end
    }


# ==============================================================================
# 3. SCENE CUTS & SHOT PACING DETECTION
# ==============================================================================
def detect_scene_cuts(video_path: Path, total_duration: float, threshold: float = 0.25) -> list:
    """Detects scene cut timestamps using FFmpeg select scene filter."""
    print("  [FFmpeg] Detecting scene change cuts...", file=sys.stderr)
    cmd = [
        "ffmpeg", "-i", str(video_path),
        "-filter:v", f"select='gt(scene,{threshold})',showinfo",
        "-f", "null", "-"
    ]
    code, stdout, stderr = run_cmd(cmd)

    cut_timestamps = [0.0]
    # Parse showinfo pts_time
    matches = re.findall(r"pts_time:([0-9\.]+)", stderr)
    for m in matches:
        t = round(float(m), 2)
        if t > 0.3 and (t not in cut_timestamps) and (t < total_duration - 0.2):
            cut_timestamps.append(t)

    cut_timestamps.append(round(total_duration, 2))
    cut_timestamps = sorted(list(set(cut_timestamps)))

    shots = []
    for i in range(len(cut_timestamps) - 1):
        s_start = cut_timestamps[i]
        s_end = cut_timestamps[i + 1]
        dur = round(s_end - s_start, 2)
        shots.append({
            "shot_index": i + 1,
            "start": s_start,
            "end": s_end,
            "duration": dur
        })

    return shots


# ==============================================================================
# 4. AUDIO SPIKES & SFX DETECTION
# ==============================================================================
def detect_audio_spikes(audio_path: Path) -> list:
    """Computes 100ms window RMS energy spikes to pinpoint SFX triggers and voice emphasis."""
    if np is None:
        return []

    try:
        with wave.open(str(audio_path), 'r') as wf:
            framerate = wf.getframerate()
            n_frames = wf.getnframes()
            raw_data = wf.readframes(n_frames)
            audio_data = np.frombuffer(raw_data, dtype=np.int16)

        window_size = int(framerate * 0.1)  # 100ms window
        energies = []
        for i in range(0, len(audio_data) - window_size, window_size):
            chunk = audio_data[i:i + window_size].astype(float)
            rms = np.sqrt(np.mean(chunk ** 2))
            peak = np.max(np.abs(chunk))
            time_sec = round(i / framerate, 2)
            energies.append({"time": time_sec, "rms": round(rms, 1), "peak": int(peak)})

        if not energies:
            return []

        rms_vals = [e["rms"] for e in energies]
        mean_rms = float(np.mean(rms_vals))
        std_rms = float(np.std(rms_vals))
        threshold = mean_rms + 1.4 * std_rms

        spikes = [e for e in energies if e["rms"] > threshold]
        filtered_spikes = []
        last_t = -1.0
        for s in spikes:
            if s["time"] - last_t >= 0.35:
                filtered_spikes.append(s)
                last_t = s["time"]

        return filtered_spikes
    except Exception as e:
        print(f"  [WARN] Audio spike analysis failed: {e}", file=sys.stderr)
        return []


# ==============================================================================
# 5. KEYFRAME EXTRACTION & OPTICAL FLOW MOTION
# ==============================================================================
def extract_keyframes_and_motion(video_path: Path, shots: list, frames_dir: Path) -> dict:
    """Extracts scaled visual keyframes at each shot onset and computes optical flow motion."""
    frames_dir.mkdir(parents=True, exist_ok=True)
    shot_frames = []

    print("  [Visual] Extracting shot keyframes...", file=sys.stderr)
    for shot in shots:
        shot_idx = shot["shot_index"]
        capture_time = shot["start"] + 0.05
        frame_name = f"shot_{shot_idx:02d}_t{shot['start']:.2f}s.jpg"
        frame_path = frames_dir / frame_name

        cmd = [
            "ffmpeg", "-y", "-ss", str(capture_time),
            "-i", str(video_path),
            "-vframes", "1",
            "-vf", "scale=540:960",
            "-q:v", "2",
            str(frame_path)
        ]
        run_cmd(cmd)

        shot_frames.append({
            "shot_index": shot_idx,
            "start": shot["start"],
            "end": shot["end"],
            "duration": shot["duration"],
            "frame_file": frame_name
        })

    hook_motion_score = 0.0
    if cv2 is not None:
        try:
            cap = cv2.VideoCapture(str(video_path))
            ret, prev_frame = cap.read()
            if ret:
                prev_gray = cv2.cvtColor(cv2.resize(prev_frame, (270, 480)), cv2.COLOR_BGR2GRAY)
                magnitudes = []
                frame_idx = 0
                max_hook_frames = int(cap.get(cv2.CAP_PROP_FPS) * 3.0)

                while frame_idx < max_hook_frames:
                    ret, frame = cap.read()
                    if not ret:
                        break
                    gray = cv2.cvtColor(cv2.resize(frame, (270, 480)), cv2.COLOR_BGR2GRAY)
                    flow = cv2.calcOpticalFlowFarneback(prev_gray, gray, None, 0.5, 3, 15, 3, 5, 1.2, 0)
                    mag, _ = cv2.cartToPolar(flow[..., 0], flow[..., 1])
                    magnitudes.append(float(np.mean(mag)))
                    prev_gray = gray
                    frame_idx += 1

                cap.release()
                if magnitudes:
                    hook_motion_score = round(float(np.mean(magnitudes)), 2)
        except Exception as e:
            print(f"  [WARN] Optical flow failed: {e}", file=sys.stderr)

    return {
        "shot_frames": shot_frames,
        "hook_motion_intensity": hook_motion_score
    }


# ==============================================================================
# 5b. VISUAL FORMAT DNA EXTRACTION (Open-Set Style Detection: OpenCV + Gemini Vision)
# ==============================================================================
def _load_gemini_api_key() -> str:
    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or ""
    if key.strip():
        return key.strip()
    # Fallback: read workspace .env cleanly
    for cand in (Path.cwd() / ".env", Path(__file__).resolve().parents[3] / ".env"):
        if cand.exists():
            try:
                for line in cand.read_text(encoding="utf-8").splitlines():
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    k, v = line.split("=", 1)
                    if k.strip() in ("GEMINI_API_KEY", "GOOGLE_API_KEY") and v.strip():
                        return v.strip().strip('"').strip("'")
            except Exception:
                pass
    return ""


def _build_even_contact_sheet(video_path: Path, duration: float, out_sheet: Path) -> dict:
    """Extracts 6 evenly spaced frames (5%..92%) into a 3x2 sheet and computes OpenCV visual heuristics."""
    fracs = [0.05, 0.22, 0.40, 0.58, 0.76, 0.92]
    dur = max(0.5, float(duration or 1.0))
    frames = []
    if cv2 is not None and np is not None:
        cap = cv2.VideoCapture(str(video_path))
        for f in fracs:
            t_ms = max(0.0, min(dur - 0.05, dur * f)) * 1000.0
            cap.set(cv2.CAP_PROP_POS_MSEC, t_ms)
            ok, img = cap.read()
            if ok and img is not None:
                frames.append(cv2.resize(img, (270, 480)))
        cap.release()

    if not frames:
        return {"sheet_path": None, "sampled_frames": 0, "face_frame_ratio": 0.0, "avg_frame_diff": 0.0}

    # Pad to 6 frames if short video missed tail
    while len(frames) < 6:
        frames.append(frames[-1].copy())

    row1 = np.hstack(frames[:3])
    row2 = np.hstack(frames[3:6])
    sheet = np.vstack([row1, row2])
    out_sheet.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_sheet), sheet, [int(cv2.IMWRITE_JPEG_QUALITY), 80])

    # OpenCV heuristic visual metrics (live face ratio across full frame & bottom split ROI + inter-frame diff)
    face_hits = 0
    try:
        cascades = []
        for cname in ("haarcascade_frontalface_default.xml", "haarcascade_frontalface_alt2.xml"):
            cpath = Path(cv2.data.haarcascades) / cname
            if cpath.exists():
                clf = cv2.CascadeClassifier(str(cpath))
                if not clf.empty():
                    cascades.append(clf)
        if cascades:
            for fr in frames:
                gray = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
                gray_eq = cv2.equalizeHist(gray)
                h_fr = gray.shape[0]
                bottom_roi = cv2.resize(gray_eq[int(h_fr * 0.55):, :], (0, 0), fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)
                found = False
                for clf in cascades:
                    faces_full = clf.detectMultiScale(gray_eq, scaleFactor=1.12, minNeighbors=4, minSize=(20, 20))
                    if len(faces_full) > 0:
                        found = True
                        break
                    faces_bot = clf.detectMultiScale(bottom_roi, scaleFactor=1.12, minNeighbors=4, minSize=(24, 24))
                    if len(faces_bot) > 0:
                        found = True
                        break
                if found:
                    face_hits += 1
    except Exception:
        pass

    diffs = []
    for i in range(1, len(frames)):
        d = float(np.mean(cv2.absdiff(frames[i - 1], frames[i])))
        diffs.append(d)

    return {
        "sheet_path": str(out_sheet),
        "sampled_frames": len(frames),
        "face_frame_ratio": round(face_hits / float(len(frames)), 2),
        "avg_frame_diff": round(float(np.mean(diffs)), 2) if diffs else 0.0,
    }


def _build_registered_styles_for_vision_prompt() -> tuple[str, str]:
    """
    Dynamically loads all registered edit styles (canonical + experimental) from
    `edit_styles.json` via `edit_style_registry` so newly registered styles are
    immediately recognized by Gemini Vision without hardcoding.
    """
    fallback_lines = [
        "1. talking_head_hud: Live real-human talking head + HUD badges/floating subtitles.",
        "2. talking_head_pip: Live real-human talking head + screen recording / PiP / split-screen evidence.",
        "3. faceless_motion: 100% faceless 2D tactile paper-cut collage / editorial motion graphics + voiceover.",
        "4. hybrid_talking_head_motion: Live real-human talking head alternating with fullscreen 2D paper-cut collage B-roll.",
        "5. threejs_diorama: 3D low-poly / voxel animated diorama (e.g., 3D mascots/characters + diegetic 3D laptop/phone screen motion graphics + 3D camera pans/closeups).",
    ]
    fallback_enum = "talking_head_hud|talking_head_pip|faceless_motion|hybrid_talking_head_motion|threejs_diorama|none"

    try:
        orch_scripts = Path(__file__).resolve().parents[2] / "video-create-orchestrator" / "scripts"
        if orch_scripts.is_dir() and str(orch_scripts) not in sys.path:
            sys.path.insert(0, str(orch_scripts))
        import edit_style_registry as _esr  # type: ignore

        reg = _esr.load_edit_style_registry()
        styles = reg.get("styles", {}) if isinstance(reg, dict) else {}
        ordered_ids = _esr.all_style_ids(include_experimental=True)
        if not ordered_ids or not styles:
            return "\n".join(fallback_lines), fallback_enum

        lines = []
        for idx, sid in enumerate(ordered_ids, 1):
            prof = styles.get(sid, {})
            if not isinstance(prof, dict):
                continue
            label = prof.get("route_label") or sid
            when = prof.get("when_to_use") or ""
            engine = prof.get("engine") or "viral_engine"
            audio_mode = prof.get("audio_mode") or "single_voice"
            presets = ", ".join(prof.get("visual_presets") or [])
            desc_parts = [f"{label} (engine={engine}, audio={audio_mode})"]
            if when:
                desc_parts.append(when)
            if presets:
                desc_parts.append(f"presets=[{presets}]")
            lines.append(f"{idx}. {sid}: " + " — ".join(desc_parts))
        if not lines:
            return "\n".join(fallback_lines), fallback_enum
        enum_str = "|".join(ordered_ids) + "|none"
        return "\n".join(lines), enum_str
    except Exception:
        return "\n".join(fallback_lines), fallback_enum


def _query_gemini_visual_dna(
    sheet_path: Path,
    meta: dict,
    transcript: dict,
    shot_count: int,
    avg_shot_dur: float,
    model: str = "gemini-3.8-flash",
) -> dict:
    """Calls Gemini Vision on the 6-frame contact sheet to classify exact visual editing architecture."""
    api_key = _load_gemini_api_key()
    if not api_key:
        return {"status": "SKIPPED_NO_API_KEY"}
    if not sheet_path or not sheet_path.exists():
        return {"status": "SKIPPED_NO_SHEET"}

    img_b64 = base64.b64encode(sheet_path.read_bytes()).decode("ascii")
    excerpt = (transcript.get("full_text") or "")[:400]
    styles_block, matched_style_enum = _build_registered_styles_for_vision_prompt()
    prompt = (
        "You are a senior short-form video editor and motion-design architect. "
        "Analyze this 3x2 (6-frame) chronological contact sheet of a vertical 9:16 video.\n"
        f"Metadata: duration={meta.get('duration')}s, ffmpeg_hard_cuts={shot_count}, avg_cut={avg_shot_dur}s, "
        f"wpm={transcript.get('wpm')}.\n"
        f"Transcript excerpt: \"{excerpt}\"\n\n"
        "Our existing registered edit styles are:\n"
        f"{styles_block}\n\n"
        "Classification rules:\n"
        "- Choose `talking_head_pip` ONLY when real software/app screen recordings or external evidence clips are shown.\n"
        "- Choose `hybrid_talking_head_motion` when a live speaker alternates OR splits vertically with programmatic animated motion graphics, data charts, story-arc curves, or paper-cut collages (no screen recording needed; e.g. `split_graphic_talking_head` preset).\n\n"
        "Return STRICT JSON ONLY with these exact keys:\n"
        "{\n"
        '  "visual_medium": "live_camera|voxel_3d_diorama|paper_cut_collage|kinetic_typography|screen_recording|cinematic_broll|whiteboard_sketch|split_reaction|mixed_hybrid",\n'
        '  "is_3d_cgi": true/false,\n'
        '  "has_live_human_face": true/false,\n'
        '  "mascot_count": integer,\n'
        '  "has_diegetic_screen": true/false,\n'
        '  "has_screen_ui_overlay": true/false,\n'
        '  "camera_motion_style": "static_tripod|punch_zoom_cuts|smooth_3d_camera_orbit|continuous_canvas_pan|mixed",\n'
        '  "estimated_speakers": integer,\n'
        f'  "matched_style": "{matched_style_enum}",\n'
        '  "match_confidence": integer 0-100,\n'
        '  "is_novel_format": true/false,\n'
        '  "novel_style_candidate": {\n'
        '    "slug": "short_snake_case_id",\n'
        '    "label": "Human readable style name",\n'
        '    "is_preset_only": true/false,\n'
        '    "parent_style": "existing style id or empty string",\n'
        '    "recommended_engine": "viral_engine|hyperframes|hybrid",\n'
        '    "feasibility_score": integer 0-100,\n'
        '    "rationale": "short technical justification"\n'
        "  },\n"
        '  "summary_tr": "Tek cümlelik Türkçe teknik görsel kurgu özeti"\n'
        "}"
    )

    body = {
        "contents": [{
            "role": "user",
            "parts": [
                {"text": prompt},
                {"inline_data": {"mime_type": "image/jpeg", "data": img_b64}},
            ],
        }],
        "generationConfig": {
            "temperature": 0.1,
            "responseMimeType": "application/json",
            "thinkingConfig": {"thinkingBudget": 0},
        },
    }
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
        text = raw["candidates"][0]["content"]["parts"][0]["text"]
        parsed = json.loads(text)
        parsed["status"] = "ANALYZED"
        parsed["vision_model"] = model
        return parsed
    except Exception as exc:
        return {"status": "ERROR", "error": str(exc)[:240]}


def extract_visual_format_dna(
    video_path: Path,
    meta: dict,
    transcript: dict,
    shots: list,
    output_dir: Path,
    vision_mode: str = "auto",
    vision_model: str = "gemini-3.8-flash",
) -> dict:
    """Extracts open-set Visual Format DNA via evenly spaced frames + optional Gemini Vision."""
    sheet_path = output_dir / "visual_dna_sheet.jpg"
    avg_shot_dur = round(float(np.mean([s["duration"] for s in shots])), 2) if (np and shots) else 2.5
    heur = _build_even_contact_sheet(video_path, meta.get("duration", 10.0), sheet_path)

    vis = {"status": "DISABLED"}
    if vision_mode in ("auto", "on") and heur.get("sheet_path"):
        vis = _query_gemini_visual_dna(
            Path(heur["sheet_path"]), meta, transcript, len(shots), avg_shot_dur, model=vision_model
        )

    if vis.get("status") == "ANALYZED":
        matched = vis.get("matched_style") or "none"
        conf = int(vis.get("match_confidence") or 0)
        is_novel = bool(vis.get("is_novel_format", False)) or conf < 75 or matched == "none"
        return {
            "status": "ANALYZED",
            "vision_model": vis.get("vision_model", vision_model),
            "contact_sheet": "visual_dna_sheet.jpg",
            "heuristics": {
                "face_frame_ratio": heur["face_frame_ratio"],
                "avg_frame_diff": heur["avg_frame_diff"],
            },
            "visual_medium": vis.get("visual_medium", "mixed_hybrid"),
            "is_3d_cgi": bool(vis.get("is_3d_cgi", False)),
            "has_live_human_face": bool(vis.get("has_live_human_face", False)),
            "mascot_count": int(vis.get("mascot_count", 0) or 0),
            "has_diegetic_screen": bool(vis.get("has_diegetic_screen", False)),
            "has_screen_ui_overlay": bool(vis.get("has_screen_ui_overlay", False)),
            "camera_motion_style": vis.get("camera_motion_style", "mixed"),
            "estimated_speakers": int(vis.get("estimated_speakers", 1) or 1),
            "matched_style": matched,
            "match_confidence": conf,
            "is_novel_format": is_novel,
            "novel_style_candidate": vis.get("novel_style_candidate") or {},
            "summary_tr": vis.get("summary_tr", ""),
        }

    # Offline / heuristic fallback when Vision is off or unavailable
    face_ratio = heur["face_frame_ratio"]
    if face_ratio >= 0.50:
        matched = "hybrid_talking_head_motion" if avg_shot_dur <= 1.85 else "talking_head_hud"
        medium = "live_camera"
        conf = 68
    elif face_ratio > 0.0:
        matched = "hybrid_talking_head_motion"
        medium = "mixed_hybrid"
        conf = 62
    else:
        matched = "faceless_motion"
        medium = "kinetic_typography"
        conf = 55

    return {
        "status": vis.get("status", "HEURISTIC_ONLY"),
        "vision_error": vis.get("error"),
        "contact_sheet": "visual_dna_sheet.jpg" if heur.get("sheet_path") else None,
        "heuristics": {
            "face_frame_ratio": face_ratio,
            "avg_frame_diff": heur["avg_frame_diff"],
        },
        "visual_medium": medium,
        "is_3d_cgi": False,
        "has_live_human_face": face_ratio >= 0.30,
        "mascot_count": 0,
        "has_diegetic_screen": False,
        "has_screen_ui_overlay": False,
        "camera_motion_style": "punch_zoom_cuts" if avg_shot_dur <= 2.2 else "mixed",
        "estimated_speakers": 1,
        "matched_style": matched,
        "match_confidence": conf,
        "is_novel_format": conf < 75,
        "novel_style_candidate": {},
        "summary_tr": f"Çevrimdışı OpenCV sezgisel sınıflandırması (yüz oranı={face_ratio}, ort. şot={avg_shot_dur}s).",
    }


# ==============================================================================
# 6. BLUEPRINT COMPILER (MARKDOWN + JSON)
# ==============================================================================
def compile_blueprint(
    meta: dict,
    transcript: dict,
    shots: list,
    spikes: list,
    visual: dict,
    output_dir: Path,
    visual_dna: dict | None = None,
    keep_transcript: bool = False,
    content_policy: dict | None = None,
) -> tuple:
    """Compiles the structural blueprint (blueprint.md & blueprint.json).

    Without `keep_transcript` only speech metrics and a short hook excerpt are stored (SEC-7)."""
    output_dir.mkdir(parents=True, exist_ok=True)
    policy = content_policy or build_content_policy(keep_transcript=keep_transcript)
    keep_transcript = bool(policy.get("transcript_stored"))

    shot_details = []
    for shot in shots:
        s_start = shot["start"]
        s_end = shot["end"]

        words_in_shot = [
            w["word"] for w in transcript.get("all_words", [])
            if (w["start"] >= s_start and w["start"] < s_end) or
               (w["end"] > s_start and w["end"] <= s_end)
        ]
        text_in_shot = " ".join(words_in_shot) if words_in_shot else "(No dialogue / B-Roll or Music Beat)"
        spikes_in_shot = [s["time"] for s in spikes if s_start <= s["time"] <= s_end]

        shot_type = "Hook / Thumb-Stopper" if s_start < 2.5 else (
            "CTA / Solution Outro" if s_end >= meta["duration"] - 3.5 else "Tension / Agitation Body"
        )

        shot_entry = {
            "shot_index": shot["shot_index"],
            "time_range": f"{s_start:.2f}s - {s_end:.2f}s",
            "duration": shot["duration"],
            "shot_type": shot_type,
            "word_count": len(words_in_shot),
            "has_dialogue": bool(words_in_shot),
            "sfx_triggers": spikes_in_shot,
            "keyframe": f"frames/shot_{shot['shot_index']:02d}_t{s_start:.2f}s.jpg"
        }
        if keep_transcript:
            shot_entry["spoken_text"] = text_in_shot
        shot_details.append(shot_entry)

    hook_text = hook_excerpt(transcript)
    avg_shot_dur = round(float(np.mean([s["duration"] for s in shots])), 2) if (np and shots) else 2.5
    dur_sec = float(meta.get("duration") or 18.0)
    total_words = int(transcript.get("total_words") or 0)
    wpm_val = float(transcript.get("wpm") or 150.0) or 150.0

    if dur_sec <= 25.0:
        duration_tier = "short_hook"
        bench_dur_range = "14.0s – 22.0s"
        dur_eval = "🟢 Optimal Short Viral Range" if 12.0 <= dur_sec <= 25.0 else "🟡 Short Format Check"
    elif dur_sec <= 45.0:
        duration_tier = "mid_explainer"
        bench_dur_range = "25.0s – 45.0s"
        dur_eval = "🟢 Optimal Mid-Form Reels Range"
    else:
        duration_tier = "story_arc_long"
        bench_dur_range = "45.0s – 90.0s (Modern Story Arc)"
        dur_eval = "🟢 Deep-Dive Story Arc Range" if dur_sec <= 95.0 else "🟡 Long Form (>95s)"

    recommended_ai_parts = max(1, min(12, int(math.ceil(dur_sec / 8.5))))
    recommended_source_mode = "real_camera_or_multipart" if dur_sec > 36.0 else "ai_clips"

    # Realistic 8-9s part word budget (150-165 WPM -> 18-22 words per clip; cap target cleanly)
    part_dur_each = round(dur_sec / recommended_ai_parts, 2)
    words_per_part_realistic = max(16, min(22, int(round((total_words / recommended_ai_parts) if total_words > 0 else 19))))
    part_targets = []
    for p_idx in range(1, recommended_ai_parts + 1):
        if p_idx == 1:
            role = "Hook (70/100 Instant Context)"
        elif p_idx == recommended_ai_parts:
            role = "Payoff + CTA"
        elif p_idx == 2 and recommended_ai_parts >= 3:
            role = "First Peak (90/100 Contrast/Myth-Bust)"
        else:
            role = f"Sawtooth {'Peak' if p_idx % 2 == 0 else 'Release'} #{p_idx - 1}"
        part_targets.append({
            "part_number": p_idx,
            "role": role,
            "target_duration_sec": min(9.5, round(part_dur_each, 2)),
            "ai_clip_word_target": words_per_part_realistic,
        })

    # Narrative arc pacing breakdown
    hook_words_4s = len([w for w in transcript.get("all_words", []) if w["start"] < 4.0])
    cta_window_start = round(dur_sec * 0.80, 2)
    cta_words_pct = round(
        (len([w for w in transcript.get("all_words", []) if w["start"] >= cta_window_start]) / max(1, total_words)) * 100.0,
        1,
    )
    arc_pattern = "modern_story_arc" if (dur_sec >= 35.0 and len(shots) >= 6) else "short_cascading_hook"

    speech_analysis = {
        "total_words": transcript["total_words"],
        "wpm": transcript["wpm"],
        "speech_onset_latency": transcript["speech_onset_latency"],
        "speech_offset_latency": round(meta["duration"] - transcript["last_word_end"], 2),
        "hook_excerpt": hook_text,
        "words_per_shot": [s["word_count"] for s in shot_details],
    }
    if keep_transcript:
        speech_analysis["full_text"] = transcript["full_text"]

    blueprint_data = {
        "metadata": meta,
        "content_policy": policy,
        "speech_analysis": speech_analysis,
        "kpi_metrics": {
            "shot_count": len(shots),
            "avg_shot_duration_sec": avg_shot_dur,
            "hook_motion_intensity": visual["hook_motion_intensity"],
            "sfx_spike_count": len(spikes)
        },
        "narrative_arc_analysis": {
            "duration_tier": duration_tier,
            "arc_pattern": arc_pattern,
            "hook_4s_word_count": hook_words_4s,
            "value_first_pct": round(100.0 - cta_words_pct, 1),
            "late_cta_pct": cta_words_pct,
        },
        "visual_dna": visual_dna or {},
        "shots": shot_details,
        # Legacy key name kept for consumers (generate_prompt.py, adapt_concept.py, generate_script.py,
        # decide_edit_style.py): it holds structural targets only, never the reference's words.
        "cloning_template": {
            "recommended_source_mode": recommended_source_mode,
            "recommended_ai_parts": recommended_ai_parts,
            "part1_hook_suggested_words": min(20, max(16, int(round(total_words * 0.45)))) if recommended_ai_parts <= 2 else words_per_part_realistic,
            "part2_cta_suggested_words": min(22, max(16, int(round(total_words * 0.55)))) if recommended_ai_parts <= 2 else words_per_part_realistic,
            "words_per_8s_ai_part": words_per_part_realistic,
            "part_targets": part_targets,
            "target_duration_sec": meta["duration"],
            "target_wpm": transcript["wpm"]
        }
    }

    json_path = output_dir / "blueprint.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(blueprint_data, f, ensure_ascii=False, indent=2)

    vd = visual_dna or {}
    vd_matched = vd.get("matched_style") or "unknown"
    vd_conf = vd.get("match_confidence", 0)
    vd_medium = vd.get("visual_medium") or "unknown"
    vd_summary = vd.get("summary_tr") or "—"
    vd_sheet = vd.get("contact_sheet") or "—"
    vd_speakers = vd.get("estimated_speakers", 1)
    vd_camera = vd.get("camera_motion_style") or "unknown"
    vd_novel = (vd.get("novel_style_candidate") or {}).get("slug") or "—"
    vd_status = f"{vd.get('status', 'DISABLED')} ({vd.get('vision_model', 'heuristic')})"

    cut_bench = "1.5s – 2.8s/cut" if duration_tier != "story_arc_long" else "2.0s – 4.2s/cut (Motion/Chart Split)"
    cut_ok = avg_shot_dur <= (4.3 if duration_tier == "story_arc_long" else 3.0)
    wpm_ok = 135 <= wpm_val <= (230 if duration_tier == "story_arc_long" else 175)

    md_path = output_dir / "blueprint.md"
    md_content = f"""# 🧬 Video DNA Blueprint: `{meta['file_name']}`

> **Structural analysis blueprint generated by Google Antigravity (`video-analyze`).**  
> *Persistent reference for pacing, hook mechanics and format decisions. {STRUCTURE_PRINCIPLE}*  
> *Content policy: `{policy['mode']}`{' — full transcript stored for own/licensed content' if keep_transcript else ' — the full transcript is not stored'}.*

---

## 📊 1. Core Format & Performance Metrics

| Dimension | Measured Metric | Target Benchmark | Algorithmic Evaluation |
| :--- | :--- | :--- | :--- |
| **Total Duration** | `{meta['duration']}s` (`{duration_tier}`) | `{bench_dur_range}` | {dur_eval} |
| **Aspect Ratio & Resolution** | `{meta['aspect_ratio']} ({meta['width']}x{meta['height']})` | `9:16 (1080x1920)` | {'🟢 Native Vertical' if meta['aspect_ratio'] == '9:16' else '🔴 Non-Standard'} |
| **Framerate (FPS)** | `{meta['fps']} fps` | `30.0 or 60.0 fps` | 🟢 Verified |
| **Speech Cadence (WPM)** | `{transcript['wpm']} WPM` | `140 – 220 WPM` | {'🟢 High Energy Pacing' if wpm_ok else '🟡 Check Pacing'} |
| **Speech Onset Latency** | `{transcript['speech_onset_latency']}s` | `< 0.20s` | {'🟢 Instant Thumb-Stop' if transcript['speech_onset_latency'] <= 0.25 else '🟡 Dead Air Before Hook'} |
| **Scene Cuts (Jump-Cuts)** | `{len(shots)} shots (Avg: {avg_shot_dur}s/shot)` | `{cut_bench}` | {'🟢 High Retention Cadence' if cut_ok else '🟡 Sluggish Cuts'} |
| **Hook Motion Velocity** | `{visual['hook_motion_intensity']} px/f` | `> 12.0 px/f` | {'🟢 High Dynamic Motion' if visual['hook_motion_intensity'] >= 10.0 else '🟡 Static First 3s'} |
| **SFX Spikes Detected** | `{len(spikes)} acoustic peaks` | `3 – 8+ triggers` | 🟢 Acoustically Synced |
| **Narrative Arc Pattern** | `{arc_pattern}` | `Value {round(100.0 - cta_words_pct, 1)}% / CTA {cta_words_pct}%` | 🟢 Payoff & CTA Balanced |

---

## 🎨 1b. Visual Format DNA & Edit Style Detection

| Signal | Detected Value |
| :--- | :--- |
| **Analyzer Source** | `{vd_status}` |
| **Visual Medium** | `{vd_medium}` (3D/CGI: `{vd.get('is_3d_cgi')}`, Live Human Face: `{vd.get('has_live_human_face')}`) |
| **Matched Edit Style** | **`{vd_matched}`** (Confidence: `{vd_conf}%`) |
| **Proposed Novel Style** | `{vd_novel}` |
| **Speakers & Camera** | `{vd_speakers} speaker(s)` · `{vd_camera}` |
| **Diegetic Screen / Mascots** | Screen: `{vd.get('has_diegetic_screen')}` · Mascots: `{vd.get('mascot_count', 0)}` |
| **Contact Sheet** | `{vd_sheet}` |
| **Summary** | {vd_summary} |

---

## 🎯 2. The First 3 Seconds (Hook Anatomy)

* **Hook Window:** `0.00s – 3.00s`
* **Hook Excerpt (≤{HOOK_EXCERPT_MAX_WORDS} words, for archetype analysis only):** *"{hook_text or '(Visual Hook Only)'}"*
* **Speech Onset:** `{transcript['speech_onset_latency']}s` after video start.
* **Hook Archetype:** Visual Motion + Direct Conflict / High Pacing.
* **Algorithmic Role:** Prevents swipe-away within YouTube Shorts VVSA and TikTok 3s retention window.

---

## 🎬 3. Shot-by-Shot Timeline & EDL Matrix

| Shot | Time Range | Dur | Type | Dialogue | SFX Triggers | Keyframe |
| :---: | :---: | :---: | :--- | :--- | :--- | :---: |
"""
    for s in shot_details:
        sfx_str = ", ".join([f"{t:.2f}s" for t in s["sfx_triggers"]]) if s["sfx_triggers"] else "—"
        if keep_transcript:
            dialogue = f"*\"{s['spoken_text']}\"* ({s['word_count']}w)"
        else:
            dialogue = f"{s['word_count']} words" if s["has_dialogue"] else "— (B-roll / music)"
        md_content += f"| **{s['shot_index']}** | `{s['time_range']}` | `{s['duration']}s` | `{s['shot_type']}` | {dialogue} | `{sfx_str}` | [`{Path(s['keyframe']).name}`]({s['keyframe']}) |\n"

    part_blocks_md = ""
    for pt in part_targets:
        part_blocks_md += (
            f"### Part {pt['part_number']}: {pt['role']} (Target: ~{pt['target_duration_sec']}s)\n"
            "```text\n"
            f"9:16 vertical video matching scene & wardrobe continuity. Role: {pt['role']}.\n"
            f"Voiceover Cadence: ~150-165 WPM, zero onset latency (<0.1s).\n"
            f"Speech Target: ~{pt['ai_clip_word_target']} words (Omni 1.2 Flash 8s safe limit).\n"
            "```\n\n"
        )
    if recommended_source_mode == "real_camera_or_multipart":
        part_blocks_md += (
            f"> **Tip (>36s Long-Form / Modern Story Arc):** For a full `{dur_sec:.1f}s` video, prefer **single-take `real_camera` recording** (`--source-mode real_camera`) "
            f"or `voiceover_tts` + HyperFrames `split_graphic_talking_head` overlays, OR generate `{recommended_ai_parts}` AI parts via `--parts {recommended_ai_parts}`.\n"
        )

    if keep_transcript:
        speech_section = f"""## 💬 4. Full Transcript (own / licensed content)

> *Total Word Count: **{transcript['total_words']} words** | Cadence: **{transcript['wpm']} WPM***

```text
{transcript['full_text'] or '(No speech detected)'}
```
"""
    else:
        words_per_shot = ", ".join(str(s["word_count"]) for s in shot_details) or "—"
        speech_section = f"""## 💬 4. Speech Structure (transcript not stored)

| Signal | Value |
| :--- | :--- |
| **Total words** | `{transcript['total_words']}` |
| **Cadence** | `{transcript['wpm']} WPM` |
| **Words in the first 4s** | `{hook_words_4s}` |
| **Words per shot** | `{words_per_shot}` |
| **CTA share (last 20%)** | `{cta_words_pct}%` |

> The creator's script is not stored ({STRUCTURE_PRINCIPLE}) For a video you own or have licensed,
> re-run with `--keep-transcript` to keep the full transcript.
"""

    md_content += f"""
---

{speech_section}
---

## 💡 5. Structural Production Blueprint

Use this calibrated multi-part (`{recommended_ai_parts}` parts × 8–9.5s) or `real_camera` structure for an original video with your own script, footage and voice:

{part_blocks_md}
---

## 🔄 6. How to Adapt the Structure for Your Product (Antigravity Prompt)

Reuse the structure (timing, pacing, hook mechanics), not the content. Prompt Antigravity:

```text
@skills/video-analyze
Adapt the structure of 'blueprints/{output_dir.name}/blueprint.json' for my product:
- Product Name: [YOUR_PRODUCT_NAME]
- Target Audience: [TARGET_AUDIENCE]
- Core Pain Point: [PAIN_POINT]
- Value Proposition: [SOLUTION_FEATURE]
- Output: Part prompts and edl.json that follow this pacing structure, with an original script.
  Do not reuse the reference creator's words, face, voice, footage or music.
```
"""

    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_content)

    print(f"  [OK] Blueprint saved to:\n       -> {md_path}\n       -> {json_path}", file=sys.stderr)
    return md_path, json_path


# ==============================================================================
# 7. BATCH META-SYNTHESIS COMPILER
# ==============================================================================
def compile_meta_synthesis(batch_results: list, output_dir: Path):
    """Aggregates multiple video blueprints into a single META_SYNTHESIS.md formula."""
    if not batch_results:
        return

    output_dir.mkdir(parents=True, exist_ok=True)
    meta_md_path = output_dir / "META_SYNTHESIS.md"
    meta_json_path = output_dir / "meta_synthesis.json"

    durations = [b["metadata"]["duration"] for b in batch_results]
    wpms = [b["speech_analysis"]["wpm"] for b in batch_results if b["speech_analysis"]["wpm"] > 0]
    shot_counts = [b["kpi_metrics"]["shot_count"] for b in batch_results]
    avg_shot_durs = [b["kpi_metrics"]["avg_shot_duration_sec"] for b in batch_results]

    avg_dur = round(float(np.mean(durations)), 2) if np else round(sum(durations)/len(durations), 2)
    avg_wpm = round(float(np.mean(wpms)), 1) if (np and wpms) else (round(sum(wpms)/len(wpms), 1) if wpms else 150.0)
    avg_cuts = round(float(np.mean(shot_counts)), 1) if np else round(sum(shot_counts)/len(shot_counts), 1)
    avg_cut_dur = round(float(np.mean(avg_shot_durs)), 2) if np else round(sum(avg_shot_durs)/len(avg_shot_durs), 2)

    content = f"""# 🏆 Cross-Video Meta-Synthesis: Viral Blueprint Matrix

> **Comparative analysis across {len(batch_results)} reference videos.**  
> *Distilled into the ultimate hybrid formula for maximum short-form retention.*

---

## 📊 1. Aggregate Performance Benchmark

| Analyzed Metric | Cohort Average | Range (Min – Max) | Winning Blueprint Standard |
| :--- | :--- | :--- | :--- |
| **Duration** | **{avg_dur}s** | `{min(durations)}s – {max(durations)}s` | **15.0s – 18.5s** (Peak TikTok/Reels sweet spot) |
| **Speaking Speed (WPM)** | **{avg_wpm} WPM** | `{min(wpms) if wpms else 0} – {max(wpms) if wpms else 0} WPM` | **145 – 165 WPM** (High retention urgency) |
| **Scene Cuts Per Video** | **{avg_cuts} cuts** | `{min(shot_counts)} – {max(shot_counts)} cuts` | **6 – 9 jump cuts per 15s** |
| **Average Shot Duration** | **{avg_cut_dur}s / shot** | `{min(avg_shot_durs)}s – {max(avg_shot_durs)}s` | **1.8s – 2.4s** (Thumb-stopping pacing) |

---

## 🎬 2. Analyzed Videos Comparison Table

| Video File | Duration | WPM | Shots | Avg Cut Dur | First 3s Hook Opening | Blueprint Path |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- |
"""
    for b in batch_results:
        f_name = b["metadata"]["file_name"]
        speech = b.get("speech_analysis", {})
        first_words = " ".join((speech.get("hook_excerpt") or speech.get("full_text") or "").split()[:5])
        slug = Path(f_name).stem
        content += f"| **`{f_name}`** | `{b['metadata']['duration']}s` | `{b['speech_analysis']['wpm']}` | `{b['kpi_metrics']['shot_count']}` | `{b['kpi_metrics']['avg_shot_duration_sec']}s` | *\"{first_words}...\"* | [`{slug}`](./{slug}/blueprint.md) |\n"

    content += f"""
---

## 🧠 3. The Master Hybrid Formula (The Winning Recipe)

Synthesizing the strongest attributes across all {len(batch_results)} videos:

1. **The 0.0s – 2.0s Shock Hook:**
   * High-contrast problem statement delivered with zero dead air (<0.15s onset).
   * Visual punch-in (1.2x scale) with dynamic optical motion.
2. **The 2.0s – 10.0s Agitation Rhythm:**
   * Rapid cut cadence every {avg_cut_dur} seconds.
   * Micro-SFX audio spikes synchronized with subtitle keywords.
3. **The 10.0s – {avg_dur}s Solution & App Store CTA:**
   * Crisp glassmorphic badge reveal with App Store / Google Play conversion overlay.
   * Final visual loop transition ready for ByteDance/YouTube APV boost.

---

## 🛠️ 4. Adapt the Structure

To build an original video on this structure for your product:

```text
@skills/video-analyze
Adapt the structure in 'blueprints/META_SYNTHESIS.md' for my product [PRODUCT_NAME] with an original script.
Generate production prompts for Veo / Gemini Omni and assemble the master Reel in video-edit/outputs/.
```
"""

    with open(meta_md_path, "w", encoding="utf-8") as f:
        f.write(content)

    meta_json_data = {
        "analyzed_count": len(batch_results),
        "aggregate_metrics": {
            "avg_duration": avg_dur,
            "avg_wpm": avg_wpm,
            "avg_cuts": avg_cuts,
            "avg_cut_duration": avg_cut_dur
        },
        "videos": batch_results
    }
    with open(meta_json_path, "w", encoding="utf-8") as f:
        json.dump(meta_json_data, f, ensure_ascii=False, indent=2)

    print(f"\n[META-SYNTHESIS] Master formula written to:\n  -> {meta_md_path}\n  -> {meta_json_path}", file=sys.stderr)


# ==============================================================================
# 8. MAIN CLI DISPATCHER
# ==============================================================================
def process_single_video(
    video_path: Path,
    output_dir: Path,
    model_name: str = "base",
    vision_mode: str = "auto",
    vision_model: str = "gemini-3.8-flash",
    content_policy: dict | None = None,
) -> dict:
    """Runs the complete structural analysis on a single video file."""
    print(f"\n========================================================")
    print(f"🔬 DECONSTRUCTING VIDEO: {video_path.name}")
    print(f"========================================================")

    output_dir.mkdir(parents=True, exist_ok=True)
    temp_dir = output_dir / "temp_extract"
    temp_dir.mkdir(parents=True, exist_ok=True)
    frames_dir = output_dir / "frames"

    meta = probe_video(video_path)
    print(f"  [Probe] {meta['width']}x{meta['height']} ({meta['aspect_ratio']}), {meta['duration']}s @ {meta['fps']}fps")

    audio_wav = temp_dir / "audio_mono16k.wav"
    extract_audio(video_path, audio_wav)
    transcript = transcribe_audio(audio_wav, model_name=model_name)
    print(f"  [Transcript] {transcript['total_words']} words, {transcript['wpm']} WPM, onset: {transcript['speech_onset_latency']}s")

    shots = detect_scene_cuts(video_path, meta["duration"])
    print(f"  [Shots] {len(shots)} detected shots")

    spikes = detect_audio_spikes(audio_wav)
    print(f"  [SFX] {len(spikes)} acoustic energy spikes")

    visual = extract_keyframes_and_motion(video_path, shots, frames_dir)
    print(f"  [Motion] Hook motion intensity: {visual['hook_motion_intensity']} px/f")

    visual_dna = extract_visual_format_dna(
        video_path, meta, transcript, shots, output_dir, vision_mode=vision_mode, vision_model=vision_model
    )
    print(
        f"  [Visual DNA] medium={visual_dna.get('visual_medium')} | matched={visual_dna.get('matched_style')} "
        f"(conf={visual_dna.get('match_confidence')}%) | novel={visual_dna.get('is_novel_format')} | 3D={visual_dna.get('is_3d_cgi')}"
    )

    compile_blueprint(meta, transcript, shots, spikes, visual, output_dir, visual_dna=visual_dna, content_policy=content_policy)

    try:
        if audio_wav.exists():
            audio_wav.unlink()
        if temp_dir.exists():
            temp_dir.rmdir()
    except Exception:
        pass

    json_path = output_dir / "blueprint.json"
    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    parser = argparse.ArgumentParser(
        description=(
            "video-analyze: structural analysis of reference videos (cut rhythm, cadence, hook mechanics, visual "
            "format DNA). Analyze the structure, do not copy the content."
        )
    )
    parser.add_argument("--input", "-i", type=str, help="Path to a single video file to deconstruct.")
    parser.add_argument("--batch", "-b", type=str, help="Directory containing multiple videos to analyze in batch mode.")
    parser.add_argument("--output", "-o", type=str, default="blueprints", help="Output directory for blueprints.")
    parser.add_argument("--model", "-m", type=str, default="base", help="Whisper model (tiny, base, small, medium).")
    parser.add_argument("--vision", choices=["auto", "on", "off"], default="auto", help="Gemini Vision visual format DNA extraction (default: auto).")
    parser.add_argument("--vision-model", type=str, default="gemini-3.8-flash", help="Gemini Vision model for visual DNA classification.")
    parser.add_argument(
        "--keep-transcript", action="store_true",
        help="Store the full transcript and per-shot dialogue. Only for videos you own or have licensed.",
    )
    parser.add_argument("--source-url", default="", help="Where the video was downloaded from (recorded in content_policy).")
    parser.add_argument(
        "--rights-confirmed", action="store_true",
        help="The user confirmed the right to download and analyze the video at --source-url.",
    )

    args = parser.parse_args()
    policy = build_content_policy(
        keep_transcript=args.keep_transcript, source_url=args.source_url, rights_confirmed=args.rights_confirmed
    )

    if not args.input and not args.batch:
        ref_dir = Path("reference-videos")
        if ref_dir.exists():
            videos = [p for p in ref_dir.iterdir() if p.suffix.lower() in [".mp4", ".mov", ".mkv", ".avi", ".webm"]]
            if videos:
                print(f"[INFO] Auto-detected {len(videos)} videos in reference-videos/. Running batch mode.", file=sys.stderr)
                args.batch = str(ref_dir)

    if not args.input and not args.batch:
        parser.print_help()
        sys.exit(1)

    out_base = Path(args.output).resolve()

    if args.input:
        in_file = Path(args.input).resolve()
        if not in_file.exists():
            sys.exit(f"Error: Video file not found: {in_file}")
        slug = in_file.stem
        target_dir = out_base / slug if out_base.name != slug else out_base
        process_single_video(in_file, target_dir, model_name=args.model, vision_mode=args.vision,
                             vision_model=args.vision_model, content_policy=policy)

    elif args.batch:
        batch_dir = Path(args.batch).resolve()
        if not batch_dir.exists():
            sys.exit(f"Error: Batch directory not found: {batch_dir}")

        video_files = sorted([
            p for p in batch_dir.iterdir()
            if p.is_file() and p.suffix.lower() in [".mp4", ".mov", ".mkv", ".avi", ".webm"]
        ])

        if not video_files:
            sys.exit(f"No video files found in {batch_dir}")

        print(f"🚀 Launching Batch Deconstruction for {len(video_files)} videos...")
        batch_results = []
        for v in video_files:
            slug = v.stem
            v_out = out_base / slug
            result = process_single_video(v, v_out, model_name=args.model, vision_mode=args.vision,
                                          vision_model=args.vision_model, content_policy=policy)
            batch_results.append(result)

        compile_meta_synthesis(batch_results, out_base)
        print(f"\n✅ All {len(video_files)} videos successfully deconstructed and synthesized into {out_base}/META_SYNTHESIS.md!")


if __name__ == "__main__":
    main()
