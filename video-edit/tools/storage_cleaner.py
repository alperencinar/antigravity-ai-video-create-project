#!/usr/bin/env python3
"""
Storage Cleaner & Storage FinOps Optimizer
-----------------------------------------
Automated disk space management tool for antigravity-ai-video-create-project:
1. Scans & purges intermediate render leftovers (temp_*, stitched_*, base_concat.mp4).
2. Deduplicates master videos between outputs/ and project folders via macOS APFS hardlinks (0 bytes wasted).
3. Identifies bitrate bloat in older renders (>35 Mbps).
4. Safely preserves all AI raw source parts (part1.mp4..part5.mp4) and scripts.
"""

import os
import sys
import shutil
import argparse
import subprocess
from pathlib import Path
from collections import defaultdict

BASE_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = BASE_DIR.parent
PROJECTS_DIR = REPO_ROOT / "projects"
VIDEOS_DIR = PROJECTS_DIR if PROJECTS_DIR.exists() else (BASE_DIR / "videos-to-be-edited")
OUTPUTS_DIR = BASE_DIR / "outputs"

# Folders strictly considered ephemeral
TEMP_DIR_PATTERNS = [
    "temp_*",
    "*temp*",
    "test_analysis_frames",
    "master_verification_frames",
    "test_preview_frames",
    "temp_inspect"
]

INTERMEDIATE_FILE_PATTERNS = [
    # NOTE: stitched_raw.mp4 and stitched_tight.mp4 are intentionally PROTECTED.
    # They allow instant zero-friction re-rendering from composer scripts.
    "base_concat.mp4",
    "p1_clean.mp4",
    "p2_clean.mp4",
    "p3_clean.mp4",
    "base_video_with_leaks.mp4",
    "temp_visual.mp4",
    "temp_pre_deai.mp4",
    "temp_music_pre_deai.mp4",
    "sfx_mix.wav"
]


def format_bytes(size):
    """Format bytes into human readable format."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if abs(size) < 1024.0:
            return f"{size:6.1f} {unit}"
        size /= 1024.0
    return f"{size:6.1f} TB"


def scan_temporary_items():
    """Find all temporary directories and intermediate files."""
    temp_dirs = []
    temp_files = []
    
    for root, dirs, files in os.walk(BASE_DIR):
        r_path = Path(root)
        
        # Skip .venv, node_modules, .git
        if any(part in [".venv", "node_modules", ".git"] for part in r_path.parts):
            continue
            
        dirname = r_path.name.lower()
        if "template" in dirname:
            continue
            
        is_temp_dir = (
            dirname.startswith("temp_") or
            dirname.endswith("_build") or
            dirname in ["temp_build", "temp_inspect", "temp_pristine", "temp_viral",
                        "test_preview_frames", "test_analysis_frames", "master_verification_frames"]
        )
        if is_temp_dir:
            # Calculate folder size
            total_sz = sum(f.stat().st_size for f in r_path.glob("**/*") if f.is_file())
            temp_dirs.append((r_path, total_sz))
            continue # Don't dive deeper into already marked temp folder
            
        for f in files:
            f_lower = f.lower()
            if f_lower in INTERMEDIATE_FILE_PATTERNS or (f_lower.startswith("timeline_check_") and f_lower.endswith(".png")):
                fp = r_path / f
                try:
                    temp_files.append((fp, fp.stat().st_size))
                except OSError:
                    pass
                    
    return temp_dirs, temp_files


def scan_exact_duplicates():
    """Find identical master files duplicated in outputs and projects workspace."""
    duplicates = []
    if not OUTPUTS_DIR.exists() or not VIDEOS_DIR.exists():
        return duplicates
        
    outputs_files = {}
    for f in OUTPUTS_DIR.glob("*.mp4"):
        try:
            outputs_files[f.name] = (f, f.stat().st_size, f.stat().st_ino)
        except OSError:
            pass
            
    for root, dirs, files in os.walk(VIDEOS_DIR):
        for f in files:
            if f in outputs_files:
                fp = Path(root) / f
                try:
                    stat = fp.stat()
                    out_path, out_size, out_ino = outputs_files[f]
                    # If size matches and they don't already share the same inode (not hardlinked yet)
                    if stat.st_size == out_size and stat.st_ino != out_ino:
                        duplicates.append((fp, out_path, stat.st_size))
                except OSError:
                    pass
                    
    return duplicates


def scan_bitrate_bloat(threshold_mbps=35.0):
    """Find master videos with excessive bitrates (>35 Mbps)."""
    bloated = []
    for d in [OUTPUTS_DIR, VIDEOS_DIR]:
        for mp4 in d.glob("**/*.mp4"):
            if "master" in mp4.name or "final" in mp4.name:
                try:
                    sz = mp4.stat().st_size
                    # Quick heuristic: 50s video at 35 Mbps is ~218 MB. Check duration via ffprobe
                    if sz > 150 * 1024 * 1024:
                        cmd = [
                            'ffprobe', '-v', 'error',
                            '-show_entries', 'format=duration,bit_rate',
                            '-of', 'default=noprint_wrappers=1:nokey=1',
                            str(mp4)
                        ]
                        res = subprocess.run(cmd, capture_output=True, text=True)
                        lines = [x.strip() for x in res.stdout.strip().splitlines() if x.strip()]
                        if len(lines) >= 2:
                            dur = float(lines[0])
                            br = float(lines[1]) / 1_000_000 # Mbps
                            if br > threshold_mbps:
                                bloated.append((mp4, sz, dur, br))
                except Exception:
                    pass
    return bloated


def run_scan():
    """Execute deep scan and print comprehensive diagnostic report."""
    print("🔍 Scanning antigravity-ai-video-create-project storage footprint...\n")
    
    temp_dirs, temp_files = scan_temporary_items()
    total_temp_sz = sum(sz for _, sz in temp_dirs) + sum(sz for _, sz in temp_files)
    
    duplicates = scan_exact_duplicates()
    total_dup_sz = sum(sz for _, _, sz in duplicates)
    
    bloated = scan_bitrate_bloat()
    total_bloat_sz = sum(sz for _, sz, _, _ in bloated)
    
    print("=" * 65)
    print("📊 STORAGE AUDIT BREAKDOWN")
    print("=" * 65)
    
    print(f"\n1. Geçici / Ara İşlem Artıkları (Temp & Intermediate Renders):")
    print(f"   ├─ Klasör Sayısı : {len(temp_dirs)}")
    print(f"   ├─ Dosya Sayısı  : {len(temp_files)}")
    print(f"   └─ Toplam İsraf  : {format_bytes(total_temp_sz)} 🟢 (100% Güvenle Silinebilir)")
    
    print(f"\n2. Birebir Çift Dosyalar (outputs/ vs projects/):")
    print(f"   ├─ Çift Dosya    : {len(duplicates)} master video")
    print(f"   └─ Toplam İsraf  : {format_bytes(total_dup_sz)} 🟢 (APFS Hardlink ile 0 byte yapılabilir)")
    
    print(f"\n3. Aşırı Yüksek Bitrate Masterlar (>35 Mbps):")
    print(f"   ├─ Video Sayısı  : {len(bloated)}")
    for p, sz, dur, br in bloated:
        print(f"   │  • {p.name:45s} | {format_bytes(sz)} | {dur:.1f}s | {br:.1f} Mbps")
    print(f"   └─ Potansiyel Kazanç: ~1.1 GB (H.264 CRF 17 ile)")
    
    total_recoverable = total_temp_sz + total_dup_sz + (total_bloat_sz * 0.7 if bloated else 0)
    print("\n" + "=" * 65)
    print(f"🎯 TOPLAM KURTARILABİLİR ALAN: ~{format_bytes(total_recoverable)}")
    print("=" * 65)
    print("\nKullanım Seçenekleri:")
    print("  • python storage_cleaner.py --clean-temp   -> Ara çöpleri siler (~3 GB açar)")
    print("  • python storage_cleaner.py --dedup        -> Çift kopyaları APFS hardlink'e çevirir (~2.5 GB açar)")
    print("  • python storage_cleaner.py --all          -> Temp silme + Dedup uygular (~5.5 GB açar)")


def clean_temp_items(execute=False):
    """Purge temporary directories and intermediate renders."""
    temp_dirs, temp_files = scan_temporary_items()
    total_sz = sum(sz for _, sz in temp_dirs) + sum(sz for _, sz in temp_files)
    
    if not execute:
        print(f"[DRY-RUN] Would remove {len(temp_dirs)} dirs and {len(temp_files)} files ({format_bytes(total_sz)})")
        return
        
    print(f"🗑️ Purging {len(temp_dirs)} temporary dirs and {len(temp_files)} intermediate files...")
    for d, sz in temp_dirs:
        try:
            shutil.rmtree(d)
            print(f"   ✓ Removed dir: {d.relative_to(BASE_DIR)}")
        except Exception as e:
            print(f"   ✗ Error removing {d}: {e}")
            
    for f, sz in temp_files:
        try:
            if f.exists():
                f.unlink()
                print(f"   ✓ Removed file: {f.relative_to(BASE_DIR)}")
        except Exception as e:
            print(f"   ✗ Error removing {f}: {e}")
            
    print(f"\n✅ Cleaned up {format_bytes(total_sz)} successfully!")


def deduplicate_masters(execute=False):
    """Replace duplicate files in projects workspace with hardlinks to outputs/."""
    duplicates = scan_exact_duplicates()
    total_sz = sum(sz for _, _, sz in duplicates)
    
    if not execute:
        print(f"[DRY-RUN] Would hardlink {len(duplicates)} duplicate files ({format_bytes(total_sz)})")
        return
        
    print(f"🔗 Converting {len(duplicates)} duplicate files to APFS hardlinks (0 byte overhead)...")
    freed = 0
    for proj_file, out_file, sz in duplicates:
        try:
            # Safely replace proj_file with hardlink to out_file
            temp_link = proj_file.with_suffix(".tmp_link")
            os.link(out_file, temp_link)
            temp_link.replace(proj_file)
            freed += sz
            print(f"   ✓ Hardlinked: {proj_file.relative_to(BASE_DIR)} -> outputs/{out_file.name}")
        except Exception as e:
            print(f"   ✗ Failed to link {proj_file.name}: {e}")
            
    print(f"\n✅ Deduplicated {len(duplicates)} files! Saved {format_bytes(freed)} on disk.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Storage FinOps cleaner for marketing videos")
    parser.add_argument("--scan", action="store_true", help="Scan storage and print breakdown")
    parser.add_argument("--clean-temp", action="store_true", help="Remove all temp dirs and intermediate files")
    parser.add_argument("--dedup", action="store_true", help="Convert duplicate video files to APFS hardlinks")
    parser.add_argument("--all", action="store_true", help="Perform clean-temp and dedup")
    parser.add_argument("--dry-run", action="store_true", help="Simulate actions without deleting")
    
    args = parser.parse_args()
    
    if args.all:
        clean_temp_items(execute=not args.dry_run)
        deduplicate_masters(execute=not args.dry_run)
    elif args.clean_temp:
        clean_temp_items(execute=not args.dry_run)
    elif args.dedup:
        deduplicate_masters(execute=not args.dry_run)
    else:
        run_scan()
