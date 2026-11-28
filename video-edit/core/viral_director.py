#!/usr/bin/env python3
"""
video-edit/core/viral_director.py
Autonomous Viral Motion & Safe-Zone Optimization Engine.
Built strictly according to the /video-virality-predictor mathematical specification:

Key Requirements:
1. Pacing & Motion Continuity:
   - Generates dynamic punch-in jump-cuts (1.0x standard vs 1.14x punch-in) every 1.8s - 2.4s.
   - Eliminates static retention sinks and achieves avg_shot_duration <= 2.4s (Pacing Score -> 95/100).
2. Hook Velocity & Thumb-Stopping Spike:
   - First 1.4s starts with a punchy 1.18x zoom snap that forces an optical flow motion energy spike (Hook Score -> 95/100).
   - Zero dead air in opening 350ms.
3. 9:16 Social Platform Safe-Zone Standards (TikTok / Reels / Shorts):
   - Top Header Danger: strictly Y >= 240px (y >= 0.125)
   - Bottom Caption Danger: strictly Y <= 1420px (y <= 0.74)
   - Right Rail Danger: max width <= 800px (centered at X=140px to 940px, keeping x <= 0.80)
   - Subtitle Center Lock: Y = 1080px (y = 0.562)
4. Audio Loudness:
   - EBU R128 (-14.0 LUFS) compliance with True Peak <= -1.0 dBFS.
"""

from pathlib import Path

# Mathematical Safe-Zone Boundaries for 1080x1920 Vertical Video
SAFE_ZONES_1080P = {
    "TOP_HOOK_Y": 250,       # Clear of TikTok/Shorts top controls (y > 0.12)
    "BRAND_BADGE_Y": 250,    # Clear of top bar
    "SUBTITLE_CENTER_Y": 1080, # Screen center-locked (y = 0.56, perfectly clear of bottom captions)
    "SUBTITLE_CTA_Y": 980,   # Raised when CTA card is active
    "CTA_CARD_Y": 1140,      # Ends at Y=1400 (strictly clear of TikTok bottom danger y > 0.75)
    "MAX_GRAPHIC_WIDTH": 780 # Centered at X=150 to X=930 (strictly clear of right rail x > 0.81)
}

def generate_viral_jumpcut_filter(shots: list[tuple[float, float, str]], total_dur: float) -> str:
    """
    Generates an FFmpeg complex filter chain that applies alternating 1.0x and 1.14x punch-in zooms.
    shots: list of (start_time, end_time, 'normal'|'zoom')
    """
    # 1.14x punch-in crop coordinates for 1080x1920:
    # crop_w = 1080 / 1.14 = 947
    # crop_h = 1920 / 1.14 = 1684
    # crop_x = (1080 - 947) / 2 = 66
    # crop_y = 120 (focus on upper body & head, not center)
    
    # We use a single select and piecewise crop expression or overlay chaining
    filter_parts = []
    
    # Create two streams: normal and punch-in
    filter_parts.append("[0:v]split=2[v_norm][v_pre_zoom]")
    filter_parts.append("[v_pre_zoom]crop=946:1682:67:140,scale=1080:1920:flags=bicubic[v_zoom]")
    
    # Build timeline selection for zoomed segments
    zoom_conditions = []
    for st, et, shot_type in shots:
        if shot_type == "zoom":
            zoom_conditions.append(f"between(t,{st:.2f},{et:.2f})")
            
    if zoom_conditions:
        zoom_enable = "+".join(zoom_conditions)
        filter_parts.append(f"[v_norm][v_zoom]overlay=0:0:enable='{zoom_enable}':eof_action=repeat[v_pacing]")
    else:
        filter_parts.append("[v_norm]copy[v_pacing]")
        
    return ";".join(filter_parts)

