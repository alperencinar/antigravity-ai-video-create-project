"""
video-edit/core/workspace_resolver.py
Universal Project Workspace Resolver.

Provides unified, robust path resolution for video production projects across
the root-level 'projects/' workspace and legacy 'video-edit/videos-to-be-edited/' paths.
"""

import os
from pathlib import Path
from typing import Optional, Union

# Root directory of the repository (contains projects/, video-edit/, skills/, etc.)
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
VIDEO_EDIT_DIR = REPO_ROOT / "video-edit"
PRIMARY_PROJECTS_DIR = REPO_ROOT / "projects"
LEGACY_PROJECTS_DIR = VIDEO_EDIT_DIR / "videos-to-be-edited"

def get_projects_root() -> Path:
    """Returns the primary projects directory, falling back to legacy if necessary."""
    if PRIMARY_PROJECTS_DIR.exists():
        return PRIMARY_PROJECTS_DIR
    if LEGACY_PROJECTS_DIR.exists():
        return LEGACY_PROJECTS_DIR
    PRIMARY_PROJECTS_DIR.mkdir(parents=True, exist_ok=True)
    return PRIMARY_PROJECTS_DIR

def resolve_project_path(path_or_name: Union[str, Path]) -> Path:
    """
    Intelligently resolves a project folder path from various input styles:
    1. Absolute path
    2. Path relative to current working directory
    3. Path inside root 'projects/'
    4. Path inside legacy 'video-edit/videos-to-be-edited/'
    5. Pure project / product name (e.g. 'arabal/video-01')
    """
    p = Path(path_or_name)
    if p.is_absolute() and p.exists():
        return p

    # Check relative to cwd
    cwd_path = Path.cwd() / p
    if cwd_path.exists():
        return cwd_path.resolve()

    # Check inside primary projects root
    primary = PRIMARY_PROJECTS_DIR / p
    if primary.exists():
        return primary.resolve()

    # Check inside legacy projects root
    legacy = LEGACY_PROJECTS_DIR / p
    if legacy.exists():
        return legacy.resolve()

    # Strip prefixes if user passed "projects/..." or "videos-to-be-edited/..."
    parts = list(p.parts)
    if parts and parts[0] == "projects":
        sub = Path(*parts[1:]) if len(parts) > 1 else Path(".")
        cand = PRIMARY_PROJECTS_DIR / sub
        return cand.resolve()
    if parts and parts[0] in ("videos-to-be-edited", "video-edit"):
        if parts[0] == "video-edit" and len(parts) > 1 and parts[1] == "videos-to-be-edited":
            sub = Path(*parts[2:]) if len(parts) > 2 else Path(".")
        else:
            sub = Path(*parts[1:]) if len(parts) > 1 else Path(".")
        cand = PRIMARY_PROJECTS_DIR / sub
        if cand.exists():
            return cand.resolve()
        legacy_cand = LEGACY_PROJECTS_DIR / sub
        if legacy_cand.exists():
            return legacy_cand.resolve()
        return cand.resolve()

    # Fallback to primary projects path
    return (PRIMARY_PROJECTS_DIR / p).resolve()
