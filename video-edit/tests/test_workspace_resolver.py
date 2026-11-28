#!/usr/bin/env python3
"""
video-edit/tests/test_workspace_resolver.py
Unit tests for Universal Project Workspace Resolver.
"""

import sys
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).parent.resolve()
CORE_DIR = TESTS_DIR.parent / "core"
sys.path.insert(0, str(CORE_DIR))

from workspace_resolver import (
    REPO_ROOT,
    PRIMARY_PROJECTS_DIR,
    LEGACY_PROJECTS_DIR,
    get_projects_root,
    resolve_project_path
)


class TestWorkspaceResolver(unittest.TestCase):
    def test_get_projects_root_returns_existing_dir(self):
        """Verify get_projects_root returns an existing directory."""
        root = get_projects_root()
        self.assertTrue(root.exists())
        self.assertEqual(root, PRIMARY_PROJECTS_DIR)

    def test_resolve_with_projects_prefix(self):
        """Verify paths starting with 'projects/' resolve to PRIMARY_PROJECTS_DIR."""
        resolved = resolve_project_path("projects/arabal")
        expected = PRIMARY_PROJECTS_DIR / "arabal"
        self.assertEqual(resolved, expected)

    def test_resolve_with_legacy_prefix(self):
        """Verify legacy 'videos-to-be-edited/...' resolves cleanly."""
        resolved = resolve_project_path("videos-to-be-edited/arabal")
        # Should resolve to existing path or mapped to primary
        self.assertTrue(resolved.exists() or resolved.parent.exists())

    def test_resolve_with_video_edit_legacy_prefix(self):
        """Verify legacy 'video-edit/videos-to-be-edited/arabal' resolves cleanly."""
        resolved = resolve_project_path("video-edit/videos-to-be-edited/arabal")
        self.assertTrue(resolved.exists() or resolved.parent.exists())

    def test_resolve_direct_project_name(self):
        """Verify bare project name resolves inside PRIMARY_PROJECTS_DIR."""
        resolved = resolve_project_path("arabal")
        expected = PRIMARY_PROJECTS_DIR / "arabal"
        self.assertEqual(resolved, expected)

    def test_legacy_path_mapping(self):
        """Verify legacy paths map cleanly to primary projects workspace."""
        resolved = resolve_project_path("videos-to-be-edited/arabal")
        self.assertEqual(resolved, PRIMARY_PROJECTS_DIR / "arabal")


if __name__ == "__main__":
    unittest.main()
