"""
likeness_consent.py — consent gate for using a real person's face / likeness (SEC-8).

Mirrors the voice-clone consent pattern (`video-edit/tools/voiceover.py`: a fixed consent sentence
plus a mandatory consent recording before a voice clone is created). Before a person's face, look or
personal avatar (`scene_ref`, `reference_images`, Flow ingredient / `@Me`) is sent to a third-party
generator (Google Flow, Higgsfield) or to Gemini Vision for continuity checks, the project needs a
consent record:

    <project or brand folder>/consent/likeness.json   (git-ignored together with projects/*)

The record names the subject, the subject type, the scopes it covers, an optional expiry date and,
for third parties, the SHA-256 of the signed release / recorded consent. Lookup walks from the video
project folder up to two parent folders, so one record in `projects/<brand>/consent/` covers every
video of that brand.

Subject types:
  self         the operator is the person shown (statement + explicit confirmation)
  third_party  someone else is shown: evidence file (signed release) and expiry date are mandatory
  synthetic    the reference shows no real, identifiable person (AI-generated / fictional character)
"""

from __future__ import annotations

import hashlib
import json
import re
from datetime import date, datetime
from pathlib import Path
from typing import Dict, List, Optional

SCHEMA_VERSION = 1
CONSENT_REL = Path("consent") / "likeness.json"
SCOPES = ("generation", "vision_verify")
SUBJECT_TYPES = ("self", "third_party", "synthetic")
MAX_PARENT_LEVELS = 2
# `@Me` personal avatar tags and "MANDATORY USE of @X avatar voice clone" directives in prompt text.
AVATAR_TAG_RE = re.compile(r"(@Me)\b|MANDATORY USE of (@[\w.\-]+) avatar")

SCOPE_LABELS_TR = {
    "generation": "AI video üretimi (Google Flow / Higgsfield referans yüklemesi)",
    "vision_verify": "Gemini Vision süreklilik denetimi (referans foto + klip kareleri yüklemesi)",
}

TR_LIKENESS_CONSENT_SENTENCES = {
    "self": (
        "Referans görsellerdeki kişi benim; yüzümün ve görünümümün bu proje için Google Flow, Higgsfield ve "
        "Gemini gibi üçüncü taraf yapay zekâ hizmetlerine yüklenmesine ve sentetik video üretiminde "
        "kullanılmasına izin veriyorum."
    ),
    "third_party": (
        "Referans görsellerdeki kişinin ({subject}) yazılı onayını aldım; onay belgesi kayıtlıdır ve kişinin "
        "yüzü/görünümü yalnızca belirtilen kapsam ve süre içinde üçüncü taraf yapay zekâ hizmetlerine yüklenebilir."
    ),
    "synthetic": (
        "Referans görseller gerçek ve tanınabilir bir kişiyi değil, yapay olarak üretilmiş ya da kurgusal bir "
        "karakteri gösteriyor."
    ),
}


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def consent_sentence(subject_type: str, subject: str = "") -> str:
    return TR_LIKENESS_CONSENT_SENTENCES[subject_type].format(subject=subject or "<kişi>")


def consent_path(target_dir: Path) -> Path:
    return Path(target_dir) / CONSENT_REL


def find_consent(project_dir: Path, max_parent_levels: int = MAX_PARENT_LEVELS) -> Optional[Path]:
    current = Path(project_dir).resolve()
    for _ in range(max_parent_levels + 1):
        candidate = current / CONSENT_REL
        if candidate.is_file():
            return candidate
        if current.parent == current:
            break
        current = current.parent
    return None


def _parse_date(raw: str) -> date:
    return datetime.strptime(raw, "%Y-%m-%d").date()


def record_consent(
    target_dir: Path,
    subject: str,
    subject_type: str = "self",
    scopes: Optional[List[str]] = None,
    evidence: str = "",
    expires: str = "",
    confirm: bool = False,
    note: str = "",
    today: Optional[date] = None,
) -> Dict:
    """Validates the request and writes `<target_dir>/consent/likeness.json`. Raises ValueError on bad input."""
    today = today or date.today()
    subject = (subject or "").strip()
    if subject_type not in SUBJECT_TYPES:
        raise ValueError(f"subject_type must be one of {SUBJECT_TYPES}")
    if not subject:
        raise ValueError("--subject is required (who is shown, or the synthetic character's name)")
    if not confirm:
        raise ValueError("consent must be explicitly confirmed by the user (--confirm)")
    scopes = sorted(set(scopes or SCOPES))
    unknown = [s for s in scopes if s not in SCOPES]
    if unknown:
        raise ValueError(f"unknown scope(s): {unknown}; allowed: {SCOPES}")

    expires_at = None
    if expires:
        exp = _parse_date(expires)
        if exp < today:
            raise ValueError("--expires is in the past")
        expires_at = exp.isoformat()

    evidence_rec = None
    if subject_type == "third_party":
        if not evidence:
            raise ValueError("third_party consent requires --evidence (signed release or recorded consent file)")
        if not expires_at:
            raise ValueError("third_party consent requires --expires YYYY-MM-DD")
    if evidence:
        ev = Path(evidence).expanduser().resolve()
        if not ev.is_file():
            raise ValueError(f"evidence file not found: {ev}")
        evidence_rec = {"path": str(ev), "sha256": _sha256(ev), "size": ev.stat().st_size}

    record = {
        "schema_version": SCHEMA_VERSION,
        "kind": "likeness_consent",
        "subject": subject,
        "subject_type": subject_type,
        "scopes": scopes,
        "consent_sentence": consent_sentence(subject_type, subject),
        "confirmed": True,
        "evidence": evidence_rec,
        "recorded_at": datetime.now().isoformat(timespec="seconds"),
        "expires_at": expires_at,
        "revoked_at": None,
        "revocation_reason": "",
        "note": note,
    }
    path = consent_path(target_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"path": str(path), "record": record}


def revoke_consent(project_dir: Path, reason: str = "") -> Dict:
    path = find_consent(project_dir)
    if path is None:
        raise ValueError("no likeness consent record found to revoke")
    record = json.loads(path.read_text(encoding="utf-8"))
    record["revoked_at"] = datetime.now().isoformat(timespec="seconds")
    record["revocation_reason"] = reason
    path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"path": str(path), "record": record}


def check_consent(project_dir: Path, scope: str, today: Optional[date] = None) -> Dict:
    """Returns {valid, status, path, reason_tr, record}. Status: VALID | MISSING | INVALID | REVOKED |
    EXPIRED | SCOPE_NOT_COVERED | EVIDENCE_CHANGED."""
    today = today or date.today()
    path = find_consent(project_dir)
    if path is None:
        return {"valid": False, "status": "MISSING", "path": None, "record": None,
                "reason_tr": "Gerçek kişi yüzü/görünümü için onay kaydı (consent/likeness.json) yok."}
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return {"valid": False, "status": "INVALID", "path": str(path), "record": None,
                "reason_tr": f"Onay kaydı okunamadı: {exc}"}

    def result(status: str, reason: str, valid: bool = False) -> Dict:
        return {"valid": valid, "status": status, "path": str(path), "record": record, "reason_tr": reason}

    if record.get("kind") != "likeness_consent" or not record.get("confirmed") or record.get("subject_type") not in SUBJECT_TYPES:
        return result("INVALID", "Onay kaydı eksik ya da onaylanmamış (confirmed=true değil).")
    if record.get("revoked_at"):
        return result("REVOKED", f"Onay {record['revoked_at']} tarihinde geri çekildi.")
    if record.get("expires_at"):
        try:
            if _parse_date(record["expires_at"]) < today:
                return result("EXPIRED", f"Onayın süresi {record['expires_at']} tarihinde doldu.")
        except ValueError:
            return result("INVALID", "expires_at tarihi YYYY-MM-DD biçiminde değil.")
    if scope not in (record.get("scopes") or []):
        return result("SCOPE_NOT_COVERED", f"Onay '{scope}' kapsamını içermiyor ({SCOPE_LABELS_TR.get(scope, scope)}).")
    evidence = record.get("evidence") or None
    if record.get("subject_type") == "third_party" and not evidence:
        return result("INVALID", "Üçüncü kişi onayında kanıt dosyası (evidence) zorunlu.")
    if evidence:
        ev = Path(evidence.get("path", ""))
        if ev.is_file() and _sha256(ev) != evidence.get("sha256"):
            return result("EVIDENCE_CHANGED", "Onay belgesi kayıttan sonra değişmiş (SHA-256 uyuşmuyor).")
    return result("VALID", "Onay geçerli.", valid=True)


def likeness_inputs(manifest: Dict, parts: Optional[List[Dict]] = None) -> List[str]:
    """Lists the identity inputs (face / look / personal avatar) a generation run would upload."""
    gen_raw = manifest.get("generation")
    gen: Dict = gen_raw if isinstance(gen_raw, dict) else {}
    flow_raw = gen.get("google_flow")
    flow: Dict = flow_raw if isinstance(flow_raw, dict) else {}
    found: List[str] = []
    if str(flow.get("scene_ref") or "").strip():
        found.append(f"scene_ref:{str(flow['scene_ref']).strip()}")
    for ref in flow.get("reference_images") or []:
        found.append(f"reference_image:{ref}")
    if str(flow.get("flow_ingredient") or "").strip():
        found.append(f"flow_ingredient:{str(flow['flow_ingredient']).strip()}")
    if str(flow.get("voice_clone") or "").strip():
        found.append(f"voice_clone:{str(flow['voice_clone']).strip()}")
    for part in parts if parts is not None else (manifest.get("parts") or []):
        if not isinstance(part, dict):
            continue
        for ref in part.get("reference_images") or []:
            found.append(f"reference_image:{ref}")
        if str(part.get("flow_ingredient") or "").strip():
            found.append(f"flow_ingredient:{str(part['flow_ingredient']).strip()}")
        prompt = str(part.get("google_flow_prompt") or "") + " " + str(part.get("higgsfield_prompt") or "")
        # Personal avatar / voice-clone tags (e.g. `@Me`) are written into the prompt text, not a manifest field.
        for me_tag, other_tag in AVATAR_TAG_RE.findall(prompt):
            found.append(f"avatar_tag:{me_tag or other_tag}")
    seen, unique = set(), []
    for item in found:
        if item not in seen:
            seen.add(item)
            unique.append(item)
    return unique


def consent_command_hint(project_display: str, subject_type: str = "self") -> str:
    return (
        "python3 skills/video-create-orchestrator/scripts/orchestrate.py consent "
        f"--dir {project_display} --subject \"<Ad Soyad>\" --subject-type {subject_type} --confirm"
    )
