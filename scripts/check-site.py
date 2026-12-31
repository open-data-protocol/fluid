#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2025 The FLUID Authors
# SPDX-License-Identifier: Apache-2.0
"""Check that the site has each published file at its address.

    python3 scripts/check-site.py docs/.vuepress/dist      # the site, after npm run docs:build
    python3 scripts/check-site.py docs/.vuepress/public    # the files for it, after npm run sync:assets

The address of a schema is its ``$id``. It never changes, and from 0.8 on the file is at
another place in this repository. The schemas up to 0.4.0 name an address outside this
site, and the site has them beside the others. A schema has one address, so no other
``fluid-schema-*.json`` may be in the folder schema/ of the site.

The other files in ``scripts/published.json`` must be there too, at their own path.

Exit 0 when all is well, 1 when a file is missing, has another text or must not be there,
and 2 when there is no site to look at.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Dict, List, Optional, Sequence

from schema_versions import REPO, published, schema_path, version_key, versions_here

SITE = "https://open-data-protocol.github.io/fluid/"


def expected() -> Dict[str, str]:
    """The path of each file on the site, and its SHA-256."""
    files = {}
    for version in versions_here():
        files[on_the_site(version)] = hashlib.sha256((REPO / schema_path(version)).read_bytes()).hexdigest()
    for version, record in published().items():
        for path, digest in record.items():
            files[on_the_site(version) if path == schema_path(version) else path] = digest
    return files


def on_the_site(version: str) -> str:
    return f"schema/fluid-schema-{version}.json"


def check(site: Path) -> List[str]:
    problems = []
    for version in versions_here():
        address = json.loads((REPO / schema_path(version)).read_text(encoding="utf-8")).get("$id")
        if address != SITE + on_the_site(version) and version_key(version) >= (0, 5, 7):
            problems.append(f"{schema_path(version)}: its $id is {address!r}, and the site has it at {SITE}{on_the_site(version)}")
    files = expected()
    for path, digest in files.items():
        if not (site / path).is_file():
            problems.append(f"{SITE}{path}: the site has no such file")
        elif hashlib.sha256((site / path).read_bytes()).hexdigest() != digest:
            problems.append(f"{SITE}{path}: the site has another text than this repository")
    for path in sorted(there.relative_to(site).as_posix() for there in (site / "schema").glob("**/fluid-schema-*.json")):
        if path not in files:
            problems.append(f"{SITE}{path}: no schema has this address, so the site must not have the file")
    return problems


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("site", type=Path, metavar="DIR")
    site = ap.parse_args(argv).site
    if not (site / "schema").is_dir():
        print(f"check-site: there is no folder schema/ in {site}, so there is nothing to check", file=sys.stderr)
        return 2
    try:
        problems = check(site)
    except ValueError as exc:
        problems = [str(exc)]
    for problem in problems:
        print(f"check-site: {problem}", file=sys.stderr)
    if not problems:
        print(f"check-site: {len(expected())} files are at their address")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
