# Contributing to AI Marketing Video Studio

Thank you for your interest in contributing to the **AI Marketing Video Studio & Autonomous Orchestration Pipeline**!

We welcome contributions from the community—whether it's reporting bugs, improving documentation, adding new visual styles, or enhancing viral video auditing algorithms.

---

## 🛠️ Development Setup

### 1. System Requirements
- **Python 3.10+** (Python 3.11 or 3.12 recommended)
- **FFmpeg 5.0+** with `libmp3lame` and TrueType font rendering support
- **Node.js 18+** & npm (for Playwright headless rendering and HyperFrames)

### 2. Environment Setup
```bash
# Clone the repository
git clone https://github.com/alperencinar/antigravity-ai-video-create-project.git
cd antigravity-ai-video-create-project

# Run one-command setup (creates video-edit/.venv, installs deps & Chromium, links skills)
./scripts/setup.sh
```

---

## 🧪 Testing Guidelines

Before submitting a Pull Request, ensure that all unit and integration tests pass:

```bash
# Run pytest test suite
PYTHONPATH=video-edit:video-edit/core video-edit/.venv/bin/pytest video-edit/tests -v
```

All 60+ test cases must pass without regression.

---

## 📐 Coding Standards

- **Python:**
  - Follow PEP 8 style guidelines.
  - Use explicit type annotations (`typing.Optional`, `typing.List`, etc.).
  - Avoid platform-specific hardcoded paths (e.g., macOS `/System/Library/Fonts` or Windows backslashes); use `pathlib.Path` and cross-platform fallbacks.
  - Never commit API keys, personal directories, or customer proprietary data.
- **Node.js / TypeScript:**
  - Strict TypeScript mode.
  - Keep motion templates responsive and safe-zone compliant (1080x1920 9:16).

---

## 🚀 Submitting Changes

1. **Fork** the repository and create your branch from `main`:
   ```bash
   git checkout -b feat/your-feature-name
   ```
2. **Commit** your changes using Conventional Commits:
   ```bash
   git commit -m "feat(renderer): add custom gradient overlays"
   ```
3. **Push** to your fork and submit a **Pull Request** against `main`.
4. Ensure GitHub Actions CI checks pass on your PR.

---

## 📄 License
By contributing to this repository, you agree that your contributions will be licensed under the project's [MIT License](LICENSE).
