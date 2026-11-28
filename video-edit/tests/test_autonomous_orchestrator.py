import json
import os
import subprocess
import sys
import time
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parents[2]
ORCHESTRATE_PY = WORKSPACE_ROOT / "skills" / "video-create-orchestrator" / "scripts" / "orchestrate.py"
PROMPT_GEN_PY = WORKSPACE_ROOT / "skills" / "ai-video-prompt-generator" / "scripts" / "generate_prompt.py"


def run_cli(script: Path, *args):
    res = subprocess.run(
        [sys.executable, str(script), *args],
        cwd=str(WORKSPACE_ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    return res.returncode, res.stdout, res.stderr


def make_synthetic_mp4(path: Path, duration: float = 8.5):
    """Generates a valid 9:16 8.5s MP4 with an audio track via ffmpeg."""
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "lavfi", "-i", f"color=c=0x111827:s=360x640:r=24:d={duration}",
        "-f", "lavfi", "-i", f"sine=frequency=440:duration={duration}",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
        str(path),
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    assert res.returncode == 0, f"ffmpeg failed: {res.stderr}"


def test_generate_prompt_blueprint_and_manifest(tmp_path):
    bp_path = tmp_path / "blueprint.json"
    bp_path.write_text(json.dumps({
        "metadata": {"file_name": "viral_ref.mp4", "duration": 27.0},
        "speech_analysis": {"wpm": 154.0, "full_text": "Dikkat! Bu hatayi yapmayin.", "speech_onset_latency": 0.04},
        "cloning_template": {"target_duration_sec": 27.0, "target_wpm": 154.0},
        "shots": [{"start": 0.0}, {"start": 3.2}, {"start": 9.1}],
    }), encoding="utf-8")

    out_md = tmp_path / "prompts.md"
    code, stdout, stderr = run_cli(
        PROMPT_GEN_PY,
        "--product-name", "Masrafo",
        "--product-type", "mobile_app",
        "--value-prop", "Yapay zeka ile 3 saniyede harcama analizi",
        "--blueprint", str(bp_path),
        "--flow-ingredient", "MeAvatar",
        "--output", str(out_md),
    )
    assert code == 0, f"generate_prompt failed: {stderr}\n{stdout}"
    assert out_md.exists()

    manifest_path = tmp_path / "prompts.json"
    assert manifest_path.exists()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["schema_version"] == "4.0"
    assert manifest["project"]["parts_count"] == 3  # ceil(27.0 / 9.5) == 3
    assert len(manifest["parts"]) == 3
    assert manifest["generation"]["default_provider"] == "google_flow_browser"
    assert manifest["generation"]["google_flow"]["model"] == "Omni 1.2 Flash"
    assert manifest["generation"]["google_flow"]["flow_ingredient"] == "MeAvatar"
    assert manifest["blueprint"]["target_wpm"] == 154.0


def test_orchestrate_plan_alias_next_and_flow_job_packet(tmp_path):
    proj_dir = tmp_path / "demo_saas_proj"
    code, stdout, stderr = run_cli(
        ORCHESTRATE_PY,
        "plan",
        "--product-name", "FlowMetric",
        "--product-type", "saas",  # alias -> saas_web
        "--value-prop", "Otomatik SaaS gelir analizi",
        "--parts", "2",
        "--provider", "google_flow_browser",
        "--flow-model", "Omni 1.2 Flash",
        "--framing", "pip_facecam",
        "--dir", str(proj_dir),
    )
    assert code == 0, f"plan failed: {stderr}\n{stdout}"
    assert (proj_dir / "prompts.md").exists()
    assert (proj_dir / "prompts.json").exists()
    assert (proj_dir / "video_config.json").exists()
    assert (proj_dir / "pipeline_state.json").exists()

    # Check preflight detects missing screen_record.mp4 (user asset) and READY_TO_GENERATE
    code, stdout, stderr = run_cli(ORCHESTRATE_PY, "next", "--dir", str(proj_dir), "--json")
    assert code == 0, stderr
    state = json.loads(stdout)
    assert state["stage"] == "READY_TO_GENERATE"
    assert state["agent_action"] == "invoke_browser_google_flow"
    assert any("screen_source:screen_record.mp4" == item["key"] for item in state["missing_user_inputs"])

    # Generate Google Flow Browser Job Packet
    code, stdout, stderr = run_cli(
        ORCHESTRATE_PY,
        "generate",
        "--dir", str(proj_dir),
        "--provider", "google_flow_browser",
        "--json",
    )
    assert code == 0, f"generate failed: {stderr}\n{stdout}"
    job = json.loads(stdout)
    assert job["status"] == "READY_FOR_BROWSER_AGENT"
    assert job["model"] == "Omni 1.2 Flash"
    assert job["aspect_ratio"] == "9:16"
    assert len(job["jobs"]) == 2
    assert job["jobs"][0]["target_file"] == "part1.mp4"
    assert (proj_dir / "flow_browser_job.json").exists()


def test_orchestrate_ingest_check_raw_and_state_transition(tmp_path):
    proj_dir = tmp_path / "demo_ingest_proj"
    dl_dir = tmp_path / "downloads"
    dl_dir.mkdir()

    code, stdout, stderr = run_cli(
        ORCHESTRATE_PY,
        "plan",
        "--product-name", "Arabal",
        "--product-type", "automotive",
        "--value-prop", "Sahte ikinci el indirimlerini aninda yakalar",
        "--parts", "2",
        "--dir", str(proj_dir),
    )
    assert code == 0, stderr

    clip_a = dl_dir / "flow_take_first.mp4"
    clip_b = dl_dir / "flow_take_second.mp4"
    make_synthetic_mp4(clip_a, duration=8.4)
    make_synthetic_mp4(clip_b, duration=8.6)
    # Guarantee deterministic chronological ordering
    now = time.time()
    os.utime(clip_a, (now - 10, now - 10))
    os.utime(clip_b, (now - 2, now - 2))

    code, stdout, stderr = run_cli(
        ORCHESTRATE_PY,
        "ingest",
        "--dir", str(proj_dir),
        "--from", str(dl_dir),
        "--since-minutes", "60",
    )
    assert code == 0, f"ingest failed: {stderr}\n{stdout}"
    assert (proj_dir / "part1.mp4").exists()
    assert (proj_dir / "part2.mp4").exists()

    manifest = json.loads((proj_dir / "prompts.json").read_text(encoding="utf-8"))
    assert all(p["status"] == "verified" for p in manifest["parts"])

    code, stdout, stderr = run_cli(ORCHESTRATE_PY, "next", "--dir", str(proj_dir), "--json")
    assert code == 0, stderr
    state = json.loads(stdout)
    assert state["stage"] == "READY_TO_ASSEMBLE"
    assert state["missing_parts"] == []
    assert state["missing_user_inputs"] == []


def test_orchestrate_missing_reference_image_prompts_user(tmp_path):
    proj_dir = tmp_path / "demo_missing_ref"
    code, stdout, stderr = run_cli(
        ORCHESTRATE_PY,
        "plan",
        "--product-name", "CreatorBrand",
        "--product-type", "creator",
        "--value-prop", "Organik buyume rehberi",
        "--parts", "2",
        "--reference-image", "missing_avatar.png",
        "--dir", str(proj_dir),
    )
    assert code == 0, stderr

    code, stdout, stderr = run_cli(
        ORCHESTRATE_PY,
        "generate",
        "--dir", str(proj_dir),
        "--provider", "google_flow_browser",
        "--json",
    )
    assert code == 2  # Explicitly flags missing user asset instead of crashing or proceeding
    payload = json.loads(stdout)
    assert payload["status"] == "NEEDS_USER_INPUT"
    assert "missing_avatar.png" in payload["missing_reference_images"]


def test_scene_ref_anti_hallucination_mode_and_verify_part_gate(tmp_path):
    """Self-learning guardrail tests:
    1. --scene-ref emits clean @SceneRef visual lock + @Me voice-clone-only + NO on-screen text.
    2. verify-part PASSES a matching clip and BLOCKS (exit code 2) a room/angle-drifted clip.
    """
    proj_dir = tmp_path / "scene_ref_proj"
    code, stdout, stderr = run_cli(
        ORCHESTRATE_PY,
        "plan",
        "--product-name", "OtonomTest",
        "--product-type", "creator",
        "--value-prop", "Tam otonom reels",
        "--parts", "4",
        "--scene-ref", "@KARAKTER_VE_ODA_REFERANSI.png",
        "--voice-clone", "@Me",
        "--flow-ingredient", "Me",
        "--dir", str(proj_dir),
    )
    assert code == 0, f"plan failed: {stderr}\n{stdout}"
    manifest = json.loads((proj_dir / "prompts.json").read_text(encoding="utf-8"))
    assert manifest["generation"]["max_clips_per_browser_turn"] == 1
    assert manifest["generation"]["strict_part_continuity_gate"] is True
    for part in manifest["parts"]:
        prompt = part["google_flow_prompt"]
        assert "@KARAKTER_VE_ODA_REFERANSI.png" in prompt
        assert "VOICE CLONE ONLY" in prompt
        assert "STRICTLY NO on-screen text" in prompt

    # Build a realistic synthetic studio photo with distinct dark-left / warm-right textured walls
    import cv2
    import numpy as np

    rng = np.random.default_rng(42)
    ref_img = np.zeros((640, 360, 3), dtype=np.uint8)
    grad_y = np.linspace(-10, 10, 640, dtype=np.int16)[:, None, None]
    noise = rng.integers(-6, 7, size=(640, 360, 3), dtype=np.int16)
    left_base = np.full((640, 180, 3), (36, 38, 44), dtype=np.int16)
    right_base = np.full((640, 180, 3), (170, 192, 220), dtype=np.int16)
    ref_img[:, :180] = np.clip(left_base + grad_y + noise[:, :180], 0, 255).astype(np.uint8)
    ref_img[:, 180:] = np.clip(right_base + grad_y + noise[:, 180:], 0, 255).astype(np.uint8)
    cv2.rectangle(ref_img, (20, 120), (140, 360), (18, 18, 22), -1)  # Piano left
    cv2.line(ref_img, (200, 60), (345, 70), (235, 225, 195), 10)     # Floating LED shelf right
    cv2.rectangle(ref_img, (200, 460), (355, 635), (48, 52, 62), -1) # Desk lower-right
    ref_path = tmp_path / "scene_ref.png"
    cv2.imwrite(str(ref_path), ref_img)

    def _img_to_mp4(img_arr, out_path: Path):
        img_p = out_path.with_suffix(".png")
        cv2.imwrite(str(img_p), img_arr)
        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-loop", "1", "-i", str(img_p),
            "-f", "lavfi", "-i", "sine=frequency=440:duration=8.2",
            "-t", "8.2", "-r", "24", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
            str(out_path),
        ], check=True)

    # 1. Exact matching clip passes both flexible (default) and strict modes
    match_mp4 = tmp_path / "part_match.mp4"
    _img_to_mp4(ref_img, match_mp4)

    code, stdout, stderr = run_cli(
        ORCHESTRATE_PY, "verify-part",
        "--clip", str(match_mp4),
        "--ref", str(ref_path),
        "--json",
    )
    assert code == 0, f"matching clip should pass: {stderr}\n{stdout}"
    rep_ok = json.loads(stdout)
    assert rep_ok["passed"] is True
    assert rep_ok["block_next_part"] is False
    assert rep_ok["camera_lock"] == "flexible"

    # 2. Closer camera angle of the EXACT SAME room (cropped/zoomed 1.25x) PASSES in flexible mode (Camera-Angle Exception!)
    zoom_crop = ref_img[40:580, 30:330]
    zoom_img = cv2.resize(zoom_crop, (360, 640), interpolation=cv2.INTER_LINEAR)
    zoom_mp4 = tmp_path / "part_zoom_same_room.mp4"
    _img_to_mp4(zoom_img, zoom_mp4)

    code, stdout, stderr = run_cli(
        ORCHESTRATE_PY, "verify-part",
        "--clip", str(zoom_mp4),
        "--ref", str(ref_path),
        "--camera-lock", "flexible",
        "--json",
    )
    assert code == 0, f"same room with closer camera angle must pass in flexible mode: {stderr}\n{stdout}"
    rep_zoom = json.loads(stdout)
    assert rep_zoom["passed"] is True
    assert rep_zoom["metrics"]["layout_mirrored"] is False

    # 3. Horizontally mirrored room/desk -> MUST BE BLOCKED (exit 2, LAYOUT_MIRRORED)
    mirrored_mp4 = tmp_path / "part_mirrored.mp4"
    _img_to_mp4(cv2.flip(ref_img, 1), mirrored_mp4)

    code, stdout, stderr = run_cli(
        ORCHESTRATE_PY, "verify-part",
        "--clip", str(mirrored_mp4),
        "--ref", str(ref_path),
        "--json",
    )
    assert code == 2, f"mirrored room must be blocked: code={code}\n{stdout}"
    rep_mirror = json.loads(stdout)
    assert rep_mirror["passed"] is False
    assert rep_mirror["block_next_part"] is True
    assert any("LAYOUT_MIRRORED" in rc for rc in rep_mirror["root_causes"])

    # 4. Same dark-left / warm-right polarity BUT swapped room surfaces/items (like hallucinated studio shelves/monitor) -> MUST BE BLOCKED!
    fake_studio = np.zeros((640, 360, 3), dtype=np.uint8)
    fake_studio[:, :180] = (45, 55, 40)       # Different greenish-dark left wall
    fake_studio[:, 180:] = (110, 185, 230)    # Different yellowish-orange right wall with extra shelves/monitor
    cv2.rectangle(fake_studio, (210, 200), (350, 380), (20, 20, 25), -1)  # Invented monitor/speaker
    fake_studio_mp4 = tmp_path / "part_fake_studio.mp4"
    _img_to_mp4(fake_studio, fake_studio_mp4)

    code, stdout, stderr = run_cli(
        ORCHESTRATE_PY, "verify-part",
        "--clip", str(fake_studio_mp4),
        "--ref", str(ref_path),
        "--json",
    )
    assert code == 2, f"hallucinated studio with same L/R polarity must be blocked: code={code}\n{stdout}"
    rep_studio = json.loads(stdout)
    assert rep_studio["passed"] is False
    assert any("ROOM_DETAILS_OR_ITEMS_DRIFT" in rc for rc in rep_studio["root_causes"])

    # 5. Hallucinated completely different room -> MUST BE BLOCKED (exit 2)
    drift_mp4 = tmp_path / "part_drift.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "lavfi", "-i", "color=c=0x10b981:s=360x640:r=24:d=8.2",
        "-f", "lavfi", "-i", "sine=frequency=440:duration=8.2",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
        str(drift_mp4),
    ], check=True)

    code, stdout, stderr = run_cli(
        ORCHESTRATE_PY, "verify-part",
        "--clip", str(drift_mp4),
        "--ref", str(ref_path),
        "--json",
    )
    assert code == 2, f"drifted room must block Part N+1: code={code}\n{stdout}"
    rep_fail = json.loads(stdout)
    assert rep_fail["passed"] is False
    assert rep_fail["block_next_part"] is True
    assert any("ROOM_DETAILS_OR_ITEMS_DRIFT" in rc for rc in rep_fail["root_causes"])


def test_video_create_goal_configure_workspace(tmp_path):
    """Verifies /video-create-goal configure_workspace.py tailors profile, skills, and video_config.json."""
    cfg_script = WORKSPACE_ROOT / "skills" / "video-create-goal" / "scripts" / "configure_workspace.py"
    assert cfg_script.exists()

    ws_root = tmp_path / "user_clone"
    code, stdout, stderr = run_cli(
        cfg_script,
        "--brand-name", "CreatorLab",
        "--niche", "creator",
        "--value-prop", "Sadece Gemini Pro ile otonom Reels",
        "--provider", "google_flow_browser",
        "--character-mode", "real_ref_and_voice",
        "--language", "tr",
        "--parts", "4",
        "--subtitle-style", "box_free",
        "--hud-mode", "anti_clutter",
        "--framing", "standard",
        "--brand-color", "#10B981",
        "--cta-text", 'YORUMA "FLOW" YAZ • TAKİBE AL',
        "--workspace-root", str(ws_root),
        "--run-plan",
        "--json",
    )
    assert code == 0, f"configure_workspace failed: {stderr}\n{stdout}"
    payload = json.loads(stdout)
    assert payload["status"] == "CONFIGURED"
    assert payload["plan_scaffolded"] is True

    # 1. Persistent workspace_profile.json
    prof_path = ws_root / "workspace_profile.json"
    assert prof_path.exists()
    prof = json.loads(prof_path.read_text(encoding="utf-8"))
    assert prof["brand"]["name"] == "CreatorLab"
    assert prof["generation"]["provider"] == "google_flow_browser"
    assert prof["generation"]["scene_ref"] == "@SAHNE_REFERANS.png"
    assert prof["generation"]["voice_clone"] == "@Me"
    assert prof["editing"]["subtitle_box_free"] is True

    # 2. All 3 tailored skill override profiles written
    assert len(payload["tailored_skill_profiles"]) == 3
    for rel in payload["tailored_skill_profiles"]:
        assert (ws_root / rel).exists(), f"Missing tailored skill profile: {rel}"

    # 3. Tailored starter video_config.json + prompts.json scaffolded
    starter_dir = Path(payload["starter_project_dir"])
    vcfg = json.loads((starter_dir / "video_config.json").read_text(encoding="utf-8"))
    assert vcfg["subtitles"]["box_free"] is True
    assert vcfg["brand"]["color"] == "#10B981"
    assert (starter_dir / "prompts.json").exists()

    # 4. Google Flow first-login reminder included in environment notes
    assert any("flow.google.com" in n and "Gemini Pro" in n for n in payload["environment"]["notes"])


def test_hook_copy_linter_and_virality_guards(tmp_path):
    """Verifies the 7 Hook & Copy Quality Laws in video-script-architect and video-virality-predictor."""
    script_gen_py = WORKSPACE_ROOT / "skills" / "video-script-architect" / "scripts" / "generate_script.py"
    virality_py = WORKSPACE_ROOT / "skills" / "video-virality-predictor" / "scripts" / "analyze_video.py"

    # 1. Weak jargon-heavy draft -> MUST BE FLAGGED (exit 2)
    weak_script = (
        "Part 1: Tek kuruş API parası ödemeden /video-create-orchestrator ile tüm kodları bugün bedava açtım!\n"
        "Part 2: Repoyu indirip tek kurulum komutunu çalıştırıyorsun ve ayarları bitiriyorsun.\n"
        "Part 3: Sadece Gemini Pro ile sahneleri üretip altyazı ve kurguyu yapıyorsun.\n"
        "Part 4: GitHub linki için yoruma REPO yaz ve takibe al."
    )
    weak_file = tmp_path / "weak_script.txt"
    weak_file.write_text(weak_script, encoding="utf-8")

    code, stdout, stderr = run_cli(script_gen_py, "--audit-script", str(weak_file), "--json")
    assert code == 2, f"Weak jargon script must be flagged: code={code}\n{stdout}\n{stderr}"
    weak_rep = json.loads(stdout)
    assert weak_rep["passed"] is False
    assert len(weak_rep["first_2s_jargon_hits"]) >= 1
    assert weak_rep["cta_keyword"] == "REPO"
    assert weak_rep["has_loop_bridge"] is False
    assert any("Law 1" in w for w in weak_rep["warnings"])
    assert any("Law 3" in w for w in weak_rep["warnings"])
    assert any("Law 4" in w for w in weak_rep["warnings"])

    # 2. Gold-standard Video 20 final 4-part script -> MUST PASS 100/100 (exit 0)
    gold_script = (
        "Part 1: Tek kuruş ekstra para harcamadan, kamera açmadan kendi viral Reels sistemini kurabilirsin; tüm kodları bugün bedava yayınladım! Peki nasıl mı?\n"
        "Part 2: Antigravity'ye repo linkini verip bunu nasıl kurarız yazınca sistem repoyu kuruyor, sana sorular sorup sana özel tüm ayarları kendi yapıyor.\n"
        "Part 3: İster kişisel markan, ister uygulaman için: sadece Gemini Pro ile sahneleri üretip altyazı, ses efekti ve kurguyu baştan sona yapıyor.\n"
        "Part 4: Üstelik her sahneyi halüsinasyona karşı denetleyip doksan üstü puanla onaylıyor. GitHub linki için yoruma REELS yaz ve takibe al! Böylece--"
    )
    gold_file = tmp_path / "gold_script.txt"
    gold_file.write_text(gold_script, encoding="utf-8")

    code, stdout, stderr = run_cli(script_gen_py, "--audit-script", str(gold_file), "--json")
    assert code == 0, f"Gold script must pass 100/100: code={code}\n{stdout}\n{stderr}"
    gold_rep = json.loads(stdout)
    assert gold_rep["passed"] is True
    assert gold_rep["score"] == 100
    assert gold_rep["cta_keyword"] == "REELS"
    assert gold_rep["has_loop_bridge"] is True
    assert all(p["word_count"] == 20 for p in gold_rep["parts"])

    # 3. Virality predictor semantic retention + first-2s copy guard
    import importlib.util
    spec = importlib.util.spec_from_file_location("virality_analyze", str(virality_py))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    ret_gold = mod.audit_semantic_retention_cues(gold_script)
    cue_ids = {c["id"] for c in ret_gold["detected_cues"]}
    assert 30 in cue_ids  # Böylece-- loop bridge
    assert 37 in cue_ids  # yoruma REELS yaz DM funnel
    assert 38 in cue_ids  # Zero-Jargon Barrier Removal Hook
    assert ret_gold["hook_copy_quality"]["first_2s_clean"] is True
    assert ret_gold["hook_copy_quality"]["warnings"] == []

    ret_weak = mod.audit_semantic_retention_cues(weak_script)
    assert ret_weak["hook_copy_quality"]["first_2s_clean"] is False
    assert ret_weak["hook_copy_quality"]["mechanism_cta_warning"] is not None



