# SPDX-FileCopyrightText: 2025 The FLUID Authors
# SPDX-License-Identifier: Apache-2.0
"""How a schema version is written, and where its schema is. The other Python scripts ask here.

A version is X.Y.Z, or X.Y.Z-preview.N for a numbered preview. Each number is 0 or
starts with 1 to 9, and N starts at 1, so each version has one spelling.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

REPO = Path(__file__).resolve().parent.parent
RECORD = Path(__file__).resolve().parent / "schema-versions.json"
PUBLISHED = Path(__file__).resolve().parent / "published.json"
_NUMBER = r"(0|[1-9][0-9]*)"
VERSION_RE = re.compile(rf"{_NUMBER}\.{_NUMBER}\.{_NUMBER}(?:-preview\.([1-9][0-9]*))?")


def version_key(version: str) -> Tuple[int, ...]:
    """Sorts 0.8.0-preview.2 < 0.8.0-preview.10 < 0.8.0 < 0.8.1, as semver.org item 11 orders them."""
    m = VERSION_RE.fullmatch(version)
    if not m:
        raise ValueError(f"not a version: {version!r} (expected X.Y.Z or X.Y.Z-preview.N)")
    major, minor, patch, number = m.groups()
    return (int(major), int(minor), int(patch), 0 if number else 1, int(number or 0))


def corpus_folder(version: str) -> str:
    """The folder under tests/ with the cases of this version. All previews of X.Y.Z share the one of X.Y.Z."""
    return version.split("-preview.")[0]


def versions_in(names: Sequence[str], where: str) -> List[str]:
    """The versions of the schema files among these names, oldest first.

    A file named like a schema whose version cannot be read is an error:
    skipped, it would be a schema that nobody compared.
    """
    found = []
    for name in sorted(names):
        if name.startswith("fluid-schema-") and name.endswith(".json"):
            version = name[len("fluid-schema-"):-len(".json")]
            if not VERSION_RE.fullmatch(version):
                raise ValueError(f"{where}: cannot read a version from {name} (expected X.Y.Z or X.Y.Z-preview.N)")
            found.append(version)
    return sorted(found, key=version_key)


def schema_path(version: str) -> str:
    """Where this repository keeps the schema of a version: from 0.8 on in the folder of the version.

    The address of the schema is another one, and it stays: its ``$id``. scripts/sync-public-assets.mjs
    puts the file there on the site. "Publishing a preview" in source/README.md says why.
    """
    folder = "schema" if version_key(version) < (0, 8) else f"schema/{version}"
    return f"{folder}/fluid-schema-{version}.json"


def versions_here() -> List[str]:
    """The versions that have a schema in schema/, oldest first. A schema at another place is an error."""
    found = []
    for path in sorted(path.relative_to(REPO).as_posix() for path in (REPO / "schema").glob("**/fluid-schema-*.json")):
        name = path.rsplit("/", 1)[1]
        version = versions_in([name], "schema/")[0]
        if path != schema_path(version):
            why = "" if path != f"schema/{name}" else (
                ". Releases of forge-cli up to 0.56 download the schema of a version that they do not know from the "
                "old place, and then they run the contract by the rules of the versions that they know"
            )
            raise ValueError(f"{path}: this schema belongs to {schema_path(version)}{why}")
        found.append(version)
    return sorted(found, key=version_key)


def preview_versions() -> Set[str]:
    """The versions that the record marks as preview."""
    preview = json.loads(RECORD.read_text())["preview"]
    for version in preview:
        version_key(version)
    return set(preview)


def published() -> Dict[str, Dict[str, str]]:
    """The versions that this repository has published itself, with the SHA-256 of each file."""
    versions = json.loads(PUBLISHED.read_text())["versions"]
    unreadable = [version for version in versions if not VERSION_RE.fullmatch(version)]
    if unreadable:
        raise ValueError(f"{PUBLISHED.name}: not a version: {unreadable[0]!r}")
    return versions


def is_stable(version: str, preview: Set[str]) -> bool:
    """A numbered preview is told by its name, and an older one by the record."""
    return "-preview." not in version and version not in preview


def pairs_to_compare(versions: Sequence[str], preview: Set[str]) -> List[Tuple[str, str]]:
    """Each version, oldest first, with the last stable version before it."""
    unknown = sorted(preview - set(versions))
    if unknown:
        raise ValueError(f"marked as preview, but there is no such schema: {', '.join(unknown)}")
    pairs: List[Tuple[str, str]] = []
    base: Optional[str] = None
    for version in versions:
        if base:
            pairs.append((base, version))
        elif version != versions[0]:
            raise ValueError(f"there is no stable version before {version} to compare it with")
        if is_stable(version, preview):
            base = version
    return pairs
