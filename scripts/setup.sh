#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VIDEO_EDIT_DIR="$REPO_ROOT/video-edit"
VENV_DIR="$VIDEO_EDIT_DIR/.venv"
AGY_SKILLS_DIR="${HOME}/.gemini/config/skills"
CLAUDE_SKILLS_DIR="${HOME}/.claude/skills"
LINK_CLAUDE=false
SKIP_TESTS=false
SKIP_BROWSER=false

for arg in "$@"; do
  case "$arg" in
    --claude) LINK_CLAUDE=true ;;
    --skip-tests) SKIP_TESTS=true ;;
    --skip-browser) SKIP_BROWSER=true ;;
    -h|--help)
      echo "Usage: ./scripts/setup.sh [--claude] [--skip-browser] [--skip-tests]"
      echo "  --claude        Also symlink all 7 pipeline skills into ~/.claude/skills/"
      echo "  --skip-browser  Skip Playwright Chromium install (only if already installed)"
      echo "  --skip-tests    Skip pytest verification after install"
      exit 0
      ;;
  esac
done

echo "========================================================================"
echo "🎬 Antigravity Autonomous AI Video Creation Pipeline — Setup"
echo "========================================================================"

# 1. Check system tools
for tool in python3 ffmpeg ffprobe; do
  if ! command -v "$tool" >/dev/null 2>&1; then
    echo "❌ Missing required tool: $tool"
    if [[ "$tool" == "ffmpeg" || "$tool" == "ffprobe" ]]; then
      echo "   Install on macOS: brew install ffmpeg"
      echo "   Install on Ubuntu/Debian: sudo apt-get install -y ffmpeg"
    fi
    exit 1
  fi
done
echo "✅ System tools verified: python3 ($(python3 --version | awk '{print $2}')), ffmpeg, ffprobe"

# 2. Setup Python virtualenv inside video-edit/.venv
if command -v uv >/dev/null 2>&1; then
  echo "⚡ Installing Python environment with uv..."
  (cd "$VIDEO_EDIT_DIR" && uv venv --allow-existing .venv && uv pip install --python "$VENV_DIR/bin/python" -e ".[test]" || uv pip install --python "$VENV_DIR/bin/python" requests pillow numpy librosa matplotlib playwright python-dotenv soundfile openai-whisper opencv-python edge-tts pytest)
else
  echo "🐍 Creating Python virtualenv at video-edit/.venv..."
  python3 -m venv "$VENV_DIR"
  "$VENV_DIR/bin/pip" install --upgrade pip >/dev/null
  "$VENV_DIR/bin/pip" install requests pillow numpy librosa matplotlib playwright python-dotenv soundfile openai-whisper opencv-python edge-tts pytest
fi
echo "✅ Python environment ready: $VENV_DIR/bin/python"

# 2b. Install Playwright Chromium binary required by OverlayRenderer / UniversalViralEngine
if [[ "$SKIP_BROWSER" == "false" ]]; then
  echo "🌐 Installing Playwright Chromium for HTML overlay rendering..."
  "$VENV_DIR/bin/python" -m playwright install chromium
fi

# 3. Symlink all 8 core skills into Antigravity (~/.gemini/config/skills/)
mkdir -p "$AGY_SKILLS_DIR"
CORE_SKILLS=(
  video-create-goal
  video-create-orchestrator
  video-analyze
  video-script-architect
  ai-video-prompt-generator
  video-edit
  video-de-ai
  video-virality-predictor
)

for skill in "${CORE_SKILLS[@]}"; do
  src="$REPO_ROOT/skills/$skill"
  dst="$AGY_SKILLS_DIR/$skill"
  if [[ -L "$dst" ]]; then
    rm "$dst"
  elif [[ -e "$dst" ]]; then
    echo "⚠️  Existing non-symlink skill found at $dst — skipping (remove manually to replace)"
    continue
  fi
  ln -s "$src" "$dst"
  echo "🔗 Linked Antigravity skill: $skill -> $dst"
done

if [[ "$LINK_CLAUDE" == "true" ]]; then
  mkdir -p "$CLAUDE_SKILLS_DIR"
  for skill in "${CORE_SKILLS[@]}"; do
    src="$REPO_ROOT/skills/$skill"
    dst="$CLAUDE_SKILLS_DIR/$skill"
    [[ -L "$dst" ]] && rm "$dst"
    [[ ! -e "$dst" ]] && ln -s "$src" "$dst" && echo "🔗 Linked Claude skill: $skill -> $dst"
  done
fi

# 4. Create local .env from template if missing
if [[ ! -f "$REPO_ROOT/.env" && -f "$REPO_ROOT/.env.example" ]]; then
  cp "$REPO_ROOT/.env.example" "$REPO_ROOT/.env"
  echo "📝 Created .env from .env.example (no paid API key required for Gemini Pro + Google Flow!)"
fi

# 5. Smoke verification
echo ""
echo "🔍 Running orchestrator preflight & test verification..."
"$VENV_DIR/bin/python" "$REPO_ROOT/skills/video-create-orchestrator/scripts/orchestrate.py" status

if [[ "$SKIP_TESTS" == "false" ]]; then
  PYTHONPATH="$VIDEO_EDIT_DIR:$VIDEO_EDIT_DIR/core" "$VENV_DIR/bin/pytest" "$VIDEO_EDIT_DIR/tests" -q
fi

echo ""
echo "========================================================================"
echo "✅ SETUP COMPLETE!"
echo "👉 Open this folder in Google Antigravity and type: /video-create-goal"
echo "   (Read QUICKSTART_FLOW.md for Google Flow Gemini Pro first-login steps)"
echo "========================================================================"
