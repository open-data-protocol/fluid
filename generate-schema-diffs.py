#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2025 The FLUID Authors
# SPDX-License-Identifier: Apache-2.0
"""
generate-schema-diffs.py
------------------------
Generates human-readable diff files between consecutive versions of FLUID schemas.

Creates markdown files showing:
- New properties added
- Properties removed  
- Properties modified
- Value changes in a clear, readable format
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

# Resolve paths relative to this script
SCRIPT_DIR = Path(__file__).resolve().parent
SCHEMA_DIR = SCRIPT_DIR / "schema"
DIFFS_DIR = SCRIPT_DIR / "schema-diffs"
VERSIONS_FILE = SCRIPT_DIR / "scripts" / "schema-versions.json"


def log(msg: str):
    """Simple logger"""
    print(f"[schema-diff] {msg}")


def extract_version(filename: Path) -> str:
    """Extract version X.Y or X.Y.Z from schema filename"""
    match = re.fullmatch(r"fluid-schema-(\d+\.\d+(?:\.\d+)?)\.json", filename.name)
    if not match:
        raise ValueError(f"Could not extract version from: {filename}")
    return match.group(1)


def version_key(version_str: str) -> Tuple[int, ...]:
    """Sortable tuple: 0.7.7 < 0.8 < 0.8.1, and 0.8 is the same as 0.8.0"""
    parts = [int(p) for p in version_str.split(".")]
    return tuple(parts + [0] * (3 - len(parts)))


def find_schema_files() -> List[Tuple[str, Path]]:
    """Find all schema files and return sorted list of (version, path) tuples"""
    log(f"Looking for schema files in: {SCHEMA_DIR}")
    if not SCHEMA_DIR.exists():
        log("❌ Schema directory does not exist.")
        return []

    candidates = list(SCHEMA_DIR.glob("fluid-schema-*.json"))
    versions = [(extract_version(f), f) for f in candidates]
    versions.sort(key=lambda x: version_key(x[0]))
    for (old, _), (new, _) in zip(versions, versions[1:]):
        if version_key(old) == version_key(new):
            raise ValueError(f"The same version twice in {SCHEMA_DIR}: {old} and {new}")
    
    log(f"Found {len(versions)} schema versions")
    return versions


def compare_dicts(old: Dict, new: Dict, path: str = "") -> Dict[str, List]:
    """
    Recursively compare two dictionaries and categorize changes.
    Returns dict with 'added', 'removed', 'modified' keys.
    """
    changes = {
        'added': [],
        'removed': [],
        'modified': []
    }
    
    old_keys = set(old.keys()) if isinstance(old, dict) else set()
    new_keys = set(new.keys()) if isinstance(new, dict) else set()
    
    # Find added keys
    for key in new_keys - old_keys:
        full_path = f"{path}.{key}" if path else key
        changes['added'].append((full_path, new[key]))
    
    # Find removed keys
    for key in old_keys - new_keys:
        full_path = f"{path}.{key}" if path else key
        changes['removed'].append((full_path, old[key]))
    
    # Find modified keys
    for key in old_keys & new_keys:
        full_path = f"{path}.{key}" if path else key
        old_val = old[key]
        new_val = new[key]
        
        # Both are dicts - recurse
        if isinstance(old_val, dict) and isinstance(new_val, dict):
            sub_changes = compare_dicts(old_val, new_val, full_path)
            changes['added'].extend(sub_changes['added'])
            changes['removed'].extend(sub_changes['removed'])
            changes['modified'].extend(sub_changes['modified'])
        # Both are lists - simple comparison
        elif isinstance(old_val, list) and isinstance(new_val, list):
            if old_val != new_val:
                changes['modified'].append((full_path, old_val, new_val))
        # Direct value comparison
        elif old_val != new_val:
            changes['modified'].append((full_path, old_val, new_val))
    
    return changes


def format_value(val: Any, indent: int = 0) -> str:
    """Format a value for display in markdown"""
    indent_str = "  " * indent
    
    if isinstance(val, dict):
        if not val:
            return "{}"
        lines = ["{"]
        for k, v in list(val.items())[:5]:  # Limit to first 5 items
            lines.append(f"{indent_str}  {k}: {format_value(v, indent + 1)}")
        if len(val) > 5:
            lines.append(f"{indent_str}  ... ({len(val) - 5} more)")
        lines.append(f"{indent_str}}}")
        return "\n".join(lines)
    elif isinstance(val, list):
        if not val:
            return "[]"
        if len(val) <= 3:
            return json.dumps(val)
        return f"[...{len(val)} items...]"
    elif isinstance(val, str) and len(val) > 100:
        return f'"{val[:100]}..."'
    else:
        return json.dumps(val)


NOTE_START = "<!-- HUMAN-NOTE:START -->"
NOTE_END = "<!-- HUMAN-NOTE:END -->"


def extract_preserved_note(output_file: Path) -> str:
    """Preserve a hand-written note block (between the HUMAN-NOTE markers) across
    regenerations. The auto-generated property lists truncate enum arrays, so a
    short human summary of breaking changes lives here and must survive re-runs."""
    if not output_file.exists():
        return ""
    try:
        text = output_file.read_text(encoding="utf-8")
    except OSError:
        return ""
    if NOTE_START in text and NOTE_END in text:
        return text[text.index(NOTE_START):text.index(NOTE_END) + len(NOTE_END)]
    return ""


def generate_diff_markdown(old_version: str, new_version: str,
                          old_schema: Dict, new_schema: Dict,
                          preserved_note: str = "") -> str:
    """Generate a markdown document showing the differences"""
    changes = compare_dicts(old_schema, new_schema)

    # Count changes
    total_changes = (len(changes['added']) + len(changes['removed']) +
                    len(changes['modified']))

    md = [
        f"# Schema Changes: {old_version} → {new_version}",
        "",
        f"**Total changes:** {total_changes}",
        f"- ✅ Added: {len(changes['added'])}",
        f"- ❌ Removed: {len(changes['removed'])}",
        f"- 📝 Modified: {len(changes['modified'])}",
        "",
    ]
    if preserved_note:
        md.append(preserved_note)
        md.append("")
    md += [
        "---",
        ""
    ]
    
    # Added properties
    if changes['added']:
        md.append("## ✅ Added Properties")
        md.append("")
        for path, value in sorted(changes['added']):
            md.append(f"### `{path}`")
            md.append("```json")
            md.append(format_value(value))
            md.append("```")
            md.append("")
    
    # Removed properties
    if changes['removed']:
        md.append("## ❌ Removed Properties")
        md.append("")
        for path, value in sorted(changes['removed']):
            md.append(f"### `{path}`")
            md.append("```json")
            md.append(format_value(value))
            md.append("```")
            md.append("")
    
    # Modified properties
    if changes['modified']:
        md.append("## 📝 Modified Properties")
        md.append("")
        for item in sorted(changes['modified'], key=lambda x: x[0]):
            path = item[0]
            old_val = item[1]
            new_val = item[2]
            
            md.append(f"### `{path}`")
            md.append("")
            md.append("**Before:**")
            md.append("```json")
            md.append(format_value(old_val))
            md.append("```")
            md.append("")
            md.append("**After:**")
            md.append("```json")
            md.append(format_value(new_val))
            md.append("```")
            md.append("")
    
    # No changes
    if total_changes == 0:
        md.append("## No Changes Detected")
        md.append("")
        md.append("The schemas appear to be identical.")
        md.append("")
    
    return "\n".join(md)


def generate_diff(old_version: str, old_path: Path,
                 new_version: str, new_path: Path) -> Tuple[Path, str]:
    """Render the diff file between two schema versions (not yet written)."""

    # Load schemas
    with open(old_path, 'r', encoding='utf-8') as f:
        old_schema = json.load(f)

    with open(new_path, 'r', encoding='utf-8') as f:
        new_schema = json.load(f)

    # Preserve any hand-written HUMAN-NOTE block already in the file
    output_file = DIFFS_DIR / f"diff-{old_version}-to-{new_version}.md"
    preserved_note = extract_preserved_note(output_file)
    markdown = generate_diff_markdown(old_version, new_version, old_schema, new_schema, preserved_note)
    return output_file, markdown


def preview_versions() -> set:
    """Versions scripts/schema-versions.json marks as preview."""
    if not VERSIONS_FILE.is_file():
        return set()
    return set(json.loads(VERSIONS_FILE.read_text()).get("preview", []))


def generate_index(versions: List[Tuple[str, Path]]) -> Tuple[Path, str]:
    """Render the index file listing all diffs (not yet written)."""
    preview = preview_versions()
    md = [
        "# FLUID Schema Version History",
        "",
        "This directory contains human-readable diffs between consecutive versions of the FLUID schema.",
        "",
        "## Version Progression",
        ""
    ]

    for i in range(len(versions) - 1):
        old_ver = versions[i][0]
        new_ver = versions[i + 1][0]
        note = f" ({new_ver} is a preview and may still change)" if new_ver in preview else ""
        md.append(f"- [{old_ver} → {new_ver}](diff-{old_ver}-to-{new_ver}.md){note}")

    md.append("")
    md.append("---")
    md.append("")
    md.append(f"**Versions tracked:** {len(versions)}")
    md.append(f"**Diff files generated:** {len(versions) - 1}")
    md.append("")

    return DIFFS_DIR / "README.md", "\n".join(md)


def main(argv=None) -> int:
    """Main entry point"""
    ap = argparse.ArgumentParser(description="Generate schema-diffs/ from schema/.")
    ap.add_argument("--check", action="store_true",
                    help="fail if schema-diffs/ differs from a fresh generation")
    args = ap.parse_args(argv)

    log("Starting schema diff generation...")

    # Find all schema versions
    versions = find_schema_files()

    if len(versions) < 2:
        log("❌ Need at least 2 schema versions to generate diffs")
        return 1

    outputs: List[Tuple[Path, str]] = []
    for i in range(len(versions) - 1):
        old_ver, old_path = versions[i]
        new_ver, new_path = versions[i + 1]
        log(f"Comparing {old_ver} -> {new_ver}")
        outputs.append(generate_diff(old_ver, old_path, new_ver, new_path))
    outputs.append(generate_index(versions))

    if args.check:
        stale = [p for p, text in outputs
                 if not p.is_file() or p.read_text(encoding="utf-8") != text]
        if stale:
            log("❌ schema-diffs/ is out of date with schema/:")
            for p in stale:
                log(f"  {p.relative_to(SCRIPT_DIR)}")
            log("Run `python3 generate-schema-diffs.py` and commit the result.")
            return 1
        log(f"✅ schema-diffs/ is current ({len(outputs) - 1} diff files)")
        return 0

    DIFFS_DIR.mkdir(parents=True, exist_ok=True)
    for path, text in outputs:
        path.write_text(text, encoding="utf-8")
        log(f"✅ Generated: {path.name}")
    log(f"✅ Complete! Generated {len(versions) - 1} diff files in {DIFFS_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
