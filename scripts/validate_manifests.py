#!/usr/bin/env python3
"""
Validate plugin manifests and SKILL.md frontmatter across Antigravity,
Claude Code, and Gemini CLI formats.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEBAB_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
ALLOWED_PLUGIN_FIELDS = {
    "name",
    "displayName",
    "version",
    "description",
    "logo",
    "suggestedPrompts",
    "author",
    "homepage",
    "repository",
    "disabled",
}
ALLOWED_LOGO_EXTS = {".png", ".svg", ".jpg", ".jpeg", ".webp"}


def check_frontmatter(skill_md: Path) -> list[str]:
    errors = []
    text = skill_md.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return [f"{skill_md.relative_to(ROOT)}: missing YAML frontmatter"]
    parts = text.split("\n---\n", 1)
    if len(parts) != 2:
        return [f"{skill_md.relative_to(ROOT)}: unterminated YAML frontmatter"]

    fm = parts[0][4:]
    name_match = re.search(r"^name:\s*(.+?)\s*$", fm, re.MULTILINE)
    desc_present = bool(re.search(r"^description:\s*.+", fm, re.MULTILINE))
    expected_name = skill_md.parent.name

    if not name_match:
        errors.append(f"{skill_md.relative_to(ROOT)}: missing 'name' field")
    else:
        name = name_match.group(1).strip().strip("\"'")
        if name != expected_name:
            errors.append(
                f"{skill_md.relative_to(ROOT)}: name '{name}' != directory '{expected_name}'"
            )
        if not KEBAB_RE.match(name):
            errors.append(f"{skill_md.relative_to(ROOT)}: name '{name}' is not kebab-case")

    if not desc_present:
        errors.append(f"{skill_md.relative_to(ROOT)}: missing 'description' field")
    return errors


def main() -> int:
    errors: list[str] = []

    # 1. Antigravity plugin.json
    plugin_path = ROOT / "plugin.json"
    plugin = json.loads(plugin_path.read_text(encoding="utf-8"))
    unknown = set(plugin) - ALLOWED_PLUGIN_FIELDS
    if unknown:
        errors.append(f"plugin.json: unknown top-level fields: {sorted(unknown)}")
    for req in ("name", "displayName", "version", "description", "logo", "author"):
        if not plugin.get(req):
            errors.append(f"plugin.json: missing required field '{req}'")
    if not KEBAB_RE.match(plugin.get("name", "")):
        errors.append(f"plugin.json: name '{plugin.get('name')}' is not kebab-case")
    logo = plugin.get("logo", "")
    if logo:
        logo_path = ROOT / logo
        if logo.startswith(("http://", "https://", "/")):
            errors.append(f"plugin.json: logo must be a relative path, got '{logo}'")
        elif logo_path.suffix.lower() not in ALLOWED_LOGO_EXTS:
            errors.append(f"plugin.json: unsupported logo extension '{logo_path.suffix}'")
        elif not logo_path.is_file():
            errors.append(f"plugin.json: logo file not found at '{logo}'")
    prompts = plugin.get("suggestedPrompts", [])
    if len(prompts) > 3:
        errors.append(f"plugin.json: suggestedPrompts has {len(prompts)} items (max 3)")

    # 2. Claude Code marketplace.json
    mp_path = ROOT / ".claude-plugin" / "marketplace.json"
    mp = json.loads(mp_path.read_text(encoding="utf-8"))
    mp_version = mp.get("metadata", {}).get("version")
    mp_plugin = (mp.get("plugins") or [{}])[0]
    mp_plugin_version = mp_plugin.get("version")
    for rel_skill in mp_plugin.get("skills", []):
        if not (ROOT / rel_skill / "SKILL.md").is_file():
            errors.append(f".claude-plugin/marketplace.json: missing '{rel_skill}/SKILL.md'")

    # 3. Gemini CLI extension manifest
    gem_path = ROOT / "gemini-extension.json"
    gem = json.loads(gem_path.read_text(encoding="utf-8"))
    gem_version = gem.get("version")
    ctx_file = gem.get("contextFileName")
    if ctx_file and not (ROOT / ctx_file).is_file():
        errors.append(f"gemini-extension.json: contextFileName '{ctx_file}' not found")

    # 4. Version parity across manifests
    versions = {
        "plugin.json": plugin.get("version"),
        "marketplace.json (metadata)": mp_version,
        "marketplace.json (plugins[0])": mp_plugin_version,
        "gemini-extension.json": gem_version,
    }
    if len(set(versions.values())) != 1:
        errors.append(f"Version mismatch across manifests: {versions}")

    # 5. Skill frontmatter checks
    skill_files = sorted((ROOT / "skills").glob("*/SKILL.md"))
    if not skill_files:
        errors.append("No skills/*/SKILL.md files found")
    for sf in skill_files:
        errors.extend(check_frontmatter(sf))

    if errors:
        print("[FAIL] Manifest validation failed:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(
        f"[OK] Manifest validation passed: 3 manifests aligned at v{plugin['version']}, "
        f"{len(skill_files)} skills checked."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
