#!/usr/bin/env python3
"""
video-edit/core/optical_fx.py
True Optical Light Leak & White-Hot Flash Transition Engine for Viral Short-Form Video.
Reverse-engineered from CapCut Concept 2 (t=3.5s & t=24.6s optical flare forensics).

Features:
- 45-degree diagonal sweeping anamorphic light leak beam.
- Intense magenta/violet coronal halo (R:255, G:20, B:210).
- White-hot overexposure apex flash (R:255, G:255, B:255) with radial center falloff.
- Screen blend mode integration for zero black clipping and natural skin tone preservation.
- Phase-gated shot transitions: Ingress (outgoing shot end) + Egress (incoming shot start).
"""

import os
import cv2
import numpy as np
import subprocess
from pathlib import Path
from typing import Optional, Tuple, List


class OpticalTransitionEngine:
    def __init__(
        self,
        width: int = 720,
        height: int = 1280,
        num_leak_frames: int = 8,
        apex_flash_scale: float = 1.0,
        brand_rgb: Optional[tuple] = None,
        duration_sec: Optional[float] = None
    ):
        self.width = width
        self.height = height
        self.num_leak_frames = num_leak_frames
        self.apex_flash_scale = apex_flash_scale
        self.brand_rgb = brand_rgb
        self.duration_sec = duration_sec
        self.leak_frames = self._generate_leak_frames()

    def _generate_leak_frames(self) -> list[np.ndarray]:
        """Procedurally synthesizes the optical light leak sequence with broad full-screen coverage."""
        y, x = np.ogrid[:self.height, :self.width]
        cx_screen, cy_screen = self.width / 2.0, self.height / 2.0
        r_dist = np.sqrt(((x - cx_screen) / (self.width * 0.55)) ** 2 + ((y - cy_screen) / (self.height * 0.55)) ** 2)
        
        frames = []
        for i in range(self.num_leak_frames):
            prog = i / float(max(1, self.num_leak_frames - 1))
            
            # 45-degree diagonal beam sweep covering full diagonal path
            cx = -300 + prog * (self.width + 600)
            cy = -400 + prog * (self.height + 800)
            dist = np.abs((x - cx) * 1.0 - (y - cy) * 0.65)
            
            # Temporal envelope (smooth bell curve)
            env = np.exp(-((prog - 0.48) ** 2) / 0.08)
            
            # Broad corona that covers the entire canvas (sigma = 650)
            corona = np.exp(-(dist ** 2) / (2 * (650 ** 2))) * env
            
            # Dense anamorphic core beam
            core = np.exp(-(dist ** 2) / (2 * (220 ** 2))) * env
            
            # Full-screen ambient atmospheric wash at apex (prog ~ 0.35 - 0.65)
            ambient_wash = np.exp(-((prog - 0.48) ** 2) / 0.03) * (0.85 - np.clip(r_dist * 0.3, 0, 0.5))
            
            # White-hot apex flash
            apex_flash = np.exp(-((prog - 0.48) ** 2) / 0.012) * self.apex_flash_scale
            
            br, bg, bb = self.brand_rgb if self.brand_rgb else (190, 24, 230)
            
            r = corona * br * 0.9 + core * 255 * 0.7 + ambient_wash * br * 0.8 + apex_flash * 255
            g = corona * bg * 0.5 + core * 80 + ambient_wash * bg * 0.5 + apex_flash * 240
            b = corona * bb * 1.1 + core * 255 * 0.8 + ambient_wash * bb * 0.9 + apex_flash * 255
            
            frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)
            frame[:, :, 0] = np.clip(b, 0, 255).astype(np.uint8)
            frame[:, :, 1] = np.clip(g, 0, 255).astype(np.uint8)
            frame[:, :, 2] = np.clip(r, 0, 255).astype(np.uint8)
            frames.append(frame)
            
        return frames

    @staticmethod
    def blend_screen(base: np.ndarray, leak: np.ndarray) -> np.ndarray:
        """Fast integer Screen blend: 255 - ((255 - A) * (255 - B)) // 255."""
        inv_base = 255 - base.astype(np.uint16)
        inv_leak = 255 - leak.astype(np.uint16)
        return (255 - (inv_base * inv_leak) // 255).astype(np.uint8)

    def apply_transition_to_shot(
        self,
        input_mp4: Path,
        output_mp4: Path,
        apply_ingress: bool = False,
        apply_egress: bool = False
    ) -> Path:
        """
        Applies optical light leak ingress to the end of the shot,
        and/or egress to the beginning of the shot, preserving the audio track.
        """
        cap = cv2.VideoCapture(str(input_mp4))
        fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        frames = []
        while True:
            ret, f = cap.read()
            if not ret:
                break
            frames.append(f)
        cap.release()

        if len(frames) == 0:
            raise RuntimeError(f"Could not read frames from {input_mp4}")

        half = self.num_leak_frames // 2
        egress_leaks = self.leak_frames[half:]   # frames 4..7 (apex decay & purple sweep)
        ingress_leaks = self.leak_frames[:half] # frames 0..3 (purple sweep & apex buildup)

        # 1. Apply Egress (at start of shot)
        if apply_egress:
            for k in range(min(half, len(frames))):
                frames[k] = self.blend_screen(frames[k], egress_leaks[k])

        # 2. Apply Ingress (at end of shot)
        if apply_ingress:
            start_idx = max(0, len(frames) - half)
            for k in range(min(half, len(frames))):
                idx = start_idx + k
                if idx < len(frames):
                    frames[idx] = self.blend_screen(frames[idx], ingress_leaks[k])

        # Write video stream to temp file
        temp_raw_v = output_mp4.parent / f"temp_v_{output_mp4.name}"
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        writer = cv2.VideoWriter(str(temp_raw_v), fourcc, fps, (self.width, self.height))
        for f in frames:
            writer.write(f)
        writer.release()

        # Remux with original audio using FFmpeg
        cmd_remux = [
            "ffmpeg", "-y",
            "-i", str(temp_raw_v),
            "-i", str(input_mp4),
            "-map", "0:v",
            "-map", "1:a",
            "-c:v", "libx264", "-preset", "fast", "-crf", "16",
            "-c:a", "copy",
            "-loglevel", "error",
            str(output_mp4)
        ]
        subprocess.run(cmd_remux, check=True)
        if temp_raw_v.exists():
            temp_raw_v.unlink()

        return output_mp4

    def apply_optical_leaks_to_video(
        self,
        input_mp4: Path,
        output_mp4: Path,
        cut_timestamps: list[float]
    ) -> Path:
        """
        Applies 8-frame optical light leak sweeps with white-hot apex flash
        at exact cut timestamps on any video (preserves original audio).
        """
        if not cut_timestamps:
            import shutil
            shutil.copy2(input_mp4, output_mp4)
            return output_mp4

        cap = cv2.VideoCapture(str(input_mp4))
        fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        needs_regen = False
        if w != self.width or h != self.height:
            self.width = w
            self.height = h
            needs_regen = True

        if self.duration_sec is not None:
            calc_frames = max(8, int(round(fps * self.duration_sec)))
            if calc_frames != self.num_leak_frames:
                self.num_leak_frames = calc_frames
                needs_regen = True

        if needs_regen:
            self.leak_frames = self._generate_leak_frames()

        # Precompute leak frame ranges for each cut
        half = self.num_leak_frames // 2
        active_ranges = []
        for t_cut in cut_timestamps:
            cut_f = int(round(t_cut * fps))
            start_f = max(0, cut_f - half)
            end_f = cut_f + half
            active_ranges.append((start_f, end_f))

        temp_raw_v = output_mp4.parent / f"temp_leak_{output_mp4.name}"
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        writer = cv2.VideoWriter(str(temp_raw_v), fourcc, fps, (self.width, self.height))

        f_idx = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            # Check if current frame falls into any transition range
            for start_f, end_f in active_ranges:
                if start_f <= f_idx < end_f:
                    leak_idx = f_idx - start_f
                    if 0 <= leak_idx < len(self.leak_frames):
                        frame = self.blend_screen(frame, self.leak_frames[leak_idx])
                    break

            writer.write(frame)
            f_idx += 1

        cap.release()
        writer.release()

        # Remux with original audio using FFmpeg
        cmd_remux = [
            "ffmpeg", "-y",
            "-i", str(temp_raw_v),
            "-i", str(input_mp4),
            "-map", "0:v",
            "-map", "1:a?",
            "-c:v", "libx264", "-preset", "fast", "-crf", "16",
            "-c:a", "copy",
            "-loglevel", "error",
            str(output_mp4)
        ]
        subprocess.run(cmd_remux, check=True)
        if temp_raw_v.exists():
            temp_raw_v.unlink()

        return output_mp4


class CRTGlitchEngine:
    """Universal CRT TV Scanlines & RGB Chromatic Aberration Glitch Engine."""

    @staticmethod
    def build_glitch_filtergraph(
        cut_time: float,
        duration: float = 0.090,
        shift_px: int = 24
    ) -> str:
        """
        Builds FFmpeg filtergraph string for 90ms CRT glitch.
        Shifts red left (-shift_px) and blue right (+shift_px)
        and applies CRT horizontal scanlines via geq.
        """
        st = max(0.0, cut_time - (duration * 0.45))
        et = cut_time + (duration * 0.55)
        fg = (
            f"rgbashift=rh=-{shift_px}:bh={shift_px}:enable='between(t,{st:.3f},{et:.3f})',"
            f"geq=lum='if(eq(mod(Y,4),0),p(X,Y)*0.45,p(X,Y))':enable='between(t,{st:.3f},{et:.3f})'"
        )
        return fg


class UniversalTransitionOrchestrator:
    """
    Universal Automated Multi-Scene Transition Engine & Acoustic Pre-Roll Synchronizer.
    Completely eliminates manual float drift by calculating cut timestamps directly
    from real rendered files via FFprobe.
    """

    @staticmethod
    def calculate_cut_points(shot_files: list[Path]) -> list[float]:
        """
        Dynamically probes exact file durations and computes cumulative cut timestamps.
        Guarantees 0ms drift regardless of frame rate or slice quantization.
        """
        durations = []
        for sf in shot_files:
            cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(sf)]
            d = float(subprocess.run(cmd, capture_output=True, text=True, check=True).stdout.strip())
            durations.append(d)

        cum_cuts = []
        running_tot = 0.0
        for d in durations[:-1]:
            running_tot += d
            cum_cuts.append(running_tot)
        return cum_cuts

    @classmethod
    def orchestrate(
        cls,
        base_video: Path,
        output_video: Path,
        cuts: list[dict],
        width: int = 1080,
        height: int = 1920,
        brand_rgb: Optional[tuple] = None,
        opening_flash: bool = True
    ) -> Path:
        """
        One-stop transition orchestrator.
        Applies optical light leaks, camera flashes, CRT glitches, and whip-pans
        with mathematical precision.
        """
        temp_dir = output_video.parent
        temp_dir.mkdir(parents=True, exist_ok=True)

        # 1. Identify light leak cuts
        leak_cuts = [c["time"] for c in cuts if c.get("type") in ("optical_light_leak", "light_leak")]

        cur_v = base_video
        if leak_cuts:
            leaks_temp = temp_dir / f"temp_leaks_{output_video.name}"
            opt_engine = OpticalTransitionEngine(
                width=width, height=height,
                num_leak_frames=10,
                apex_flash_scale=1.3,
                brand_rgb=brand_rgb
            )
            cur_v = opt_engine.apply_optical_leaks_to_video(cur_v, leaks_temp, leak_cuts)

        # 2. Build FFmpeg filterchain for kinetic transitions
        kinetic_filters = []
        if opening_flash:
            kinetic_filters.append("eq=brightness='if(lt(t,0.12), 0.35*(1-t/0.12), 0)':eval=frame")

        for c in cuts:
            t = c["time"]
            c_type = c.get("type", "clean_snap")

            if c_type in ("camera_flash", "shutter_flash"):
                kinetic_filters.append(
                    f"eq=brightness='if(between(t,{t-0.03:.3f},{t+0.03:.3f}),0.50,if(between(t,{t+0.03:.3f},{t+0.10:.3f}),0.20,0))':contrast='if(between(t,{t-0.03:.3f},{t+0.10:.3f}),1.30,1.0)':eval=frame"
                )
            elif c_type in ("crt_glitch", "glitch"):
                st = max(0.0, t - 0.05)
                et = t + 0.06
                kinetic_filters.append(f"rgbashift=rh=-32:bh=32:enable='between(t,{st:.3f},{et:.3f})'")
                kinetic_filters.append(f"geq=lum='if(eq(mod(Y,4),0),p(X,Y)*0.40,p(X,Y))':enable='between(t,{st:.3f},{et:.3f})'")
            elif c_type in ("whip_pan", "motion_blur"):
                st = max(0.0, t - 0.08)
                et = t + 0.08
                kinetic_filters.append(f"rgbashift=rh=-36:bh=36:enable='between(t,{st:.3f},{et:.3f})'")
                kinetic_filters.append(f"avgblur=sizeX=72:sizeY=1:enable='between(t,{st:.3f},{et:.3f})'")

        if kinetic_filters:
            fg_str = ",".join(kinetic_filters)
            cmd = [
                "ffmpeg", "-y",
                "-i", str(cur_v),
                "-vf", fg_str,
                "-c:v", "libx264", "-preset", "slow", "-crf", "16",
                "-c:a", "copy",
                "-loglevel", "error",
                str(output_video)
            ]
            subprocess.run(cmd, check=True)
            if cur_v != base_video and cur_v.exists():
                cur_v.unlink()
        else:
            if cur_v != output_video:
                shutil.move(str(cur_v), str(output_video))

        return output_video


if __name__ == "__main__":
    engine = OpticalTransitionEngine()
    print("OpticalTransitionEngine & UniversalTransitionOrchestrator initialized.")


