#!/usr/bin/env python3
"""
Validate the MarcomCraft Agent Skill bundle and repository hygiene against:
1. Agent Skills Open Specification (agentskills.io) — 6 allowed frontmatter keys,
   kebab-case name matching directory, compatibility <=500 chars, string metadata map
2. Cross-harness constraints (DSH 500-char catalog cap, <=250 line lean SKILL.md, <5000 tokens)
3. Reference path integrity, flat 1-hop bundle navigation & zero bundle binary/cache artifacts
4. Locale module frontmatter checks
5. Repository-wide IP, confidentiality, internal-route & personal-path hygiene
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / ".agents" / "skills" / "marcom-craft"
SKILL_MD = SKILL_DIR / "SKILL.md"
SELF_PATH = Path(__file__).resolve()

ALLOWED_FRONTMATTER_KEYS = {
    "name",
    "description",
    "license",
    "compatibility",
    "metadata",
    "allowed-tools",
}

IP_FORBIDDEN_PATTERNS: list[tuple[str, int]] = [
    (r"(?:STRICTLY|PROPRIETARY|INTERNAL|CORPORATE)\s+CONFIDENTIAL", re.I),
    (r"\b[A-Z][a-z]{2,}\s+Confidential\b", 0),
    (r"\bCONFIDENTIAL\s*[-—–:]", re.I),
    (r"©\s*\d{4}[^\n]*All\s+rights\s+reserved", re.I),
    (r"DO NOT DISTRIBUTE", re.I),
    (r"Internal Use Only", re.I),
    (r"\bcompany-[a-z0-9-]+/", re.I),
    (r"/Users/[A-Za-z0-9._-]+/", 0),
    (r"C:\\Users\\[A-Za-z0-9._-]+\\", 0),
]


def parse_frontmatter(text: str, strict_yaml: bool = True) -> tuple[dict[str, object], str]:
    norm = text.replace("\r\n", "\n")
    m = re.match(r"^---\n([\s\S]*?)\n---\n([\s\S]*)$", norm)
    if not m:
        raise ValueError("Missing YAML frontmatter delimited by ---")
    raw_fm, body = m.group(1), m.group(2)
    data: dict[str, object] = {}
    current_map_key: str | None = None

    for idx, line in enumerate(raw_fm.splitlines(), start=2):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith("  ") or line.startswith("\t"):
            if current_map_key is None:
                if strict_yaml:
                    raise ValueError(f"Unexpected indented line at L{idx}: {line!r}")
                continue
            stripped = line.strip()
            if stripped.startswith("- "):
                cur = data.get(current_map_key)
                if not isinstance(cur, list):
                    cur = []
                    data[current_map_key] = cur
                cur.append(stripped[2:].strip().strip('"').strip("'"))
            elif ":" in stripped:
                cur = data.get(current_map_key)
                if not isinstance(cur, dict):
                    cur = {}
                    data[current_map_key] = cur
                mk, mv = stripped.split(":", 1)
                raw_mv = mv.strip()
                if strict_yaml and not raw_mv:
                    raise ValueError(f"Empty nested metadata value at L{idx} for key '{mk.strip()}'")
                cur[mk.strip()] = raw_mv.strip('"').strip("'")
            elif strict_yaml:
                raise ValueError(f"Unsupported multiline scalar at L{idx}: {line!r}")
            continue

        current_map_key = None
        if ":" not in line:
            raise ValueError(f"Malformed frontmatter line L{idx}: {line!r}")
        k, v = line.split(":", 1)
        key = k.strip()
        raw_val = v.strip()
        if raw_val in {">", "|", ">-", "|-"}:
            raise ValueError(f"Block scalar '{raw_val}' not supported in portable single-line frontmatter (L{idx})")
        if not raw_val:
            current_map_key = key
            data[key] = {}
            continue
        if strict_yaml and raw_val[0] not in {'"', "'"} and ": " in raw_val:
            raise ValueError(f"Unquoted ': ' inside YAML scalar at L{idx} (quote the string value)")
        data[key] = raw_val.strip('"').strip("'")

    return data, body


def estimate_tokens(text: str) -> int:
    cjk = len(re.findall(r"[\u3000-\u9fff\uff00-\uffef]", text))
    rest = max(0, len(text) - cjk)
    return int(cjk * 1.1 + rest / 4.0)


def validate() -> list[str]:
    errors: list[str] = []

    if not SKILL_MD.exists():
        return [f"Missing SKILL.md at {SKILL_MD}"]

    content = SKILL_MD.read_text(encoding="utf-8")
    lines = content.splitlines()
    try:
        fm, body = parse_frontmatter(content, strict_yaml=True)
    except ValueError as exc:
        return [f"SKILL.md: {exc}"]

    # 1. Allowed top-level frontmatter keys (agentskills.io spec)
    extra_keys = set(fm.keys()) - ALLOWED_FRONTMATTER_KEYS
    if extra_keys:
        errors.append(f"Unsupported frontmatter keys in SKILL.md: {sorted(extra_keys)}")

    # 2. Name & folder parity
    name = str(fm.get("name", ""))
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
        errors.append(f"Invalid kebab-case skill name: '{name}'")
    if len(name) > 64:
        errors.append(f"Skill name exceeds 64 chars: {len(name)}")
    if name != SKILL_DIR.name:
        errors.append(f"Skill name '{name}' does not match directory '{SKILL_DIR.name}'")

    # 3. Description & compatibility limits
    desc = str(fm.get("description", ""))
    if not desc:
        errors.append("Missing required frontmatter field: description")
    elif len(desc) > 480:
        errors.append(f"Description length {len(desc)} exceeds 480-char safe cap (DSH truncates at 500)")

    compat = str(fm.get("compatibility", ""))
    if len(compat) > 500:
        errors.append(f"Compatibility field length {len(compat)} exceeds 500-char spec limit")

    meta = fm.get("metadata")
    if meta is not None and not isinstance(meta, dict):
        errors.append("Frontmatter 'metadata' must be a key-value string mapping")

    # 4. SKILL.md lean progressive-disclosure budget
    if len(lines) > 250:
        errors.append(f"SKILL.md has {len(lines)} lines (budget <=250 lines; spec recommends <500)")
    body_tokens = estimate_tokens(body)
    if body_tokens >= 5000:
        errors.append(f"SKILL.md estimated tokens ({body_tokens}) exceeds 5000-token spec ceiling")

    # 5. Bundle cleanliness: zero __pycache__, .pyc, or .DS_Store inside .agents/skills/marcom-craft
    for junk in SKILL_DIR.rglob("*"):
        if junk.name == "__pycache__" or junk.suffix.lower() in {".pyc", ".pyo"} or junk.name == ".DS_Store":
            errors.append(f"Unwanted binary/cache artifact inside skill bundle: {junk.relative_to(ROOT)}")

    # 6. Referenced file integrity & orphan detection
    referenced_paths: set[str] = set()
    for rel in re.findall(r"(?:references|assets|scripts)/[A-Za-z0-9_./-]+\.(?:md|py)", body):
        if "<" in rel or ">" in rel:
            continue
        referenced_paths.add(rel)
        target = SKILL_DIR / rel
        if not target.exists():
            errors.append(f"Broken relative reference in SKILL.md: '{rel}'")

    for sub in ("references/core", "references/locales", "references/examples", "assets", "scripts"):
        subdir = SKILL_DIR / sub
        if not subdir.exists():
            errors.append(f"Missing expected directory: {sub}")
            continue
        for p in sorted(subdir.iterdir()):
            if not p.is_file():
                continue
            rel = p.relative_to(SKILL_DIR).as_posix()
            if rel not in referenced_paths and p.name not in body:
                errors.append(f"Orphaned resource not referenced by SKILL.md: {rel}")

    # Check internal Markdown links inside skill bundle files do not point outside SKILL_DIR
    for md_file in SKILL_DIR.rglob("*.md"):
        md_txt = md_file.read_text(encoding="utf-8")
        for m in re.finditer(r"\[[^\]]+\]\((?!https?://|#|mailto:)([^)]+)\)", md_txt):
            link_target = m.group(1).split("#", 1)[0].strip()
            if not link_target:
                continue
            resolved = (md_file.parent / link_target).resolve()
            if not resolved.exists() or not str(resolved).startswith(str(SKILL_DIR.resolve())):
                errors.append(f"Out-of-bundle or broken Markdown link '{link_target}' in {md_file.relative_to(ROOT)}")

    # 7. Locale metadata checks
    locales_dir = SKILL_DIR / "references" / "locales"
    for loc_file in sorted(locales_dir.glob("*.md")):
        loc_text = loc_file.read_text(encoding="utf-8")
        try:
            lfm, _ = parse_frontmatter(loc_text, strict_yaml=True)
        except ValueError as exc:
            errors.append(f"{loc_file.name}: {exc}")
            continue
        if lfm.get("locale") != loc_file.stem:
            errors.append(f"{loc_file.name}: frontmatter locale '{lfm.get('locale')}' != filename '{loc_file.stem}'")

    # 8. Repository-wide IP, internal route & personal-path hygiene
    scan_files: list[Path] = []
    for root_doc in ROOT.glob("*.md"):
        if root_doc.name != "RELEASE_AUDIT.md":
            scan_files.append(root_doc)
    for sroot in (SKILL_DIR, ROOT / "docs", ROOT / "evals", ROOT / "tests"):
        if sroot.exists():
            for path in sroot.rglob("*"):
                if path.is_file() and path.resolve() != SELF_PATH and path.suffix.lower() in {".md", ".py", ".json", ".yml", ".yaml", ".txt"}:
                    scan_files.append(path)

    for path in scan_files:
        txt = path.read_text(encoding="utf-8", errors="ignore")
        for pat, flags in IP_FORBIDDEN_PATTERNS:
            if re.search(pat, txt, flags):
                errors.append(f"Hygiene violation ({pat}) in {path.relative_to(ROOT)}")

    return errors


def main() -> int:
    errs = validate()
    content = SKILL_MD.read_text(encoding="utf-8") if SKILL_MD.exists() else ""
    fm, body = parse_frontmatter(content, strict_yaml=False) if content else ({}, "")
    desc_len = len(str(fm.get("description", "")))
    line_count = len(content.splitlines())
    est_tokens = estimate_tokens(body)

    if errs:
        print(f"[FAIL] Skill validation found {len(errs)} error(s):")
        for e in errs:
            print(f"  - {e}")
        return 1

    print(
        f"[PASS] marcom-craft skill valid | lines={line_count} (<=250) | "
        f"description={desc_len} chars (<=480) | est_L2_tokens~{est_tokens} (<5000) | hygiene clean"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
