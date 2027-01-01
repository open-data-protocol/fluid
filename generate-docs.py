#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2025 The FLUID Authors
# SPDX-License-Identifier: Apache-2.0
"""Render the HTML schema reference: specs/<version>/fluid-spec.html.

    python3 generate-docs.py                      # every synced version
    python3 generate-docs.py --all                # the same, spelled out
    python3 generate-docs.py --version 0.7.6      # one version (repeatable)
    python3 generate-docs.py --check              # render to a temp dir and
                                                  # fail if specs/ is stale, or
                                                  # holds a file it should not
    python3 generate-docs.py --check-files        # the offline half of --check
    python3 generate-docs.py --print-latest-stable

Which versions are "synced", and which one is the latest STABLE version, is
recorded once, in scripts/schema-versions.json. The versions that are written in
this repository are in scripts/published.json, and they get a page too. The latest stable version is
not the highest version number: a preview has the higher number and is never
"latest". This script used to render only the highest-numbered schema, so a
re-vendored older version kept its stale HTML, and vendoring a preview would
have made the preview the only page CI and the docs deploy ever refreshed.

The renderer is json-schema-for-humans, run in-process, with the exact
versions pinned in scripts/requirements-docs.txt (the file a person edits) and
installed from scripts/requirements-docs.lock (the same pins plus their
transitive closure, hash-locked, which is what CI installs). The output is
committed and --check compares it byte for byte, so the renderer version is
part of the input; the script refuses to run with any other installed version.
The footer timestamp is switched off so that the same schema and the same
renderer give the same bytes.

The pages use the renderer's offline template, so a page loads nothing from a
third-party host: its stylesheets, scripts and fonts are files in
specs/<version>/css, js and font. They are the same files in every version;
"offlineAssets" in scripts/schema-versions.json lists them with their sha256,
and --check compares the file set of a fresh render with that list. jQuery is
the one file that does not come from the renderer: the renderer's copy is old,
so the file in scripts/vendor/ takes its place in every page directory.

--check also accounts for every file under schema/ and specs/, offline. A file
is either generated (schema/fluid-schema-<synced>.json, which the drift check
compares with the reference implementation, and the page and support files of a
synced version under specs/), a support file of a page (hashed against
"offlineAssets"), or "frozen": listed with its sha256 in
scripts/schema-versions.json. A file that is none of these fails the check, as
does a frozen file whose bytes changed. Without this, only the synced versions'
outputs were compared, and the older pages and schemas -- and any extra file
dropped beside the generated ones -- could change with every gate green.
--check-files runs just this part, the lock check, and a tripwire for third-party
hosts (a tag in a page that fetches a file, or an @import or url() in a
stylesheet, that names one; GENERATOR_DOCS.md says what it does not see). It
needs no renderer.
"""

from __future__ import annotations

import argparse
import filecmp
import hashlib
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path, PurePosixPath
from typing import Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts"))

from schema_versions import PUBLISHED, VERSION_RE, is_stable, published, schema_path, version_key, versions_here  # noqa: E402

REPO = Path(__file__).resolve().parent
SCHEMA_DIR = REPO / "schema"
SPECS_DIR = REPO / "specs"
VERSIONS_FILE = REPO / "scripts" / "schema-versions.json"
REQUIREMENTS = REPO / "scripts" / "requirements-docs.txt"
LOCK = REPO / "scripts" / "requirements-docs.lock"
PAGE = "fluid-spec.html"
# The renderer writes its own, older copy of jQuery. Each page gets this file in its place, from this repository.
RENDERER_JQUERY = "js/jquery-3.4.1.min.js"
JQUERY = "js/jquery-3.8.0.min.js"
JQUERY_SOURCE = REPO / "scripts" / "vendor" / PurePosixPath(JQUERY).name
# A page loads files from its own directory only. These find a load from another host: an absolute or
# protocol-relative URL in a tag that fetches something, or in a stylesheet. They are a tripwire for the usual ways
# a page pulls in a third-party file, not a sandbox: the pages are also checked byte for byte. White space is squeezed
# to single spaces before the search and a tag body excludes "<" and ">", so the search stays linear on any input.
LOADING_TAG = re.compile(
    r"<(?:script|link|img|iframe|embed|object|source|video|audio|track|input|base|image|use)\b([^<>]*)>",
    re.IGNORECASE,
)
EXTERNAL_ATTRIBUTE = re.compile(
    r"\b(?:src|href|data|poster|srcset|imagesrcset) ?= ?[\"']? ?((?:https?:)?//[^ \"'>]+)",
    re.IGNORECASE,
)
EXTERNAL_LOAD_IN_CSS = re.compile(
    r"@import ?(?:url\( ?)?[\"']? ?((?:https?:)?//[^ \"')]+)|url\( ?[\"']? ?((?:https?:)?//[^ \"')]+)",
    re.IGNORECASE,
)


def log(msg: str) -> None:
    print(f"[fluid-docs] {msg}")


def load_versions() -> Dict:
    data = json.loads(VERSIONS_FILE.read_text())
    stable = data["latestStable"]
    preview = set(data.get("preview", []))
    if stable in preview:
        sys.exit(f"{VERSIONS_FILE.name}: latestStable {stable} is also listed as preview")
    known = with_page(data)
    if stable not in known:
        sys.exit(f"{VERSIONS_FILE.name}: latestStable {stable} is not in synced, and not published here")
    highest_stable = max((v for v in known if is_stable(v, preview)), key=version_key)
    if highest_stable != stable:
        sys.exit(
            f"{VERSIONS_FILE.name}: latestStable is {stable}, but {highest_stable} "
            "is a higher version that is not a preview"
        )
    return data


def with_page(data: Dict) -> List[str]:
    """The versions whose page is rendered from the schema: the synced ones, and those published here."""
    return [*data["synced"], *published()]


def check_renderer_pins() -> None:
    """Refuse to render with anything but the pinned renderer."""
    from importlib.metadata import PackageNotFoundError, version

    pins = {}
    for line in REQUIREMENTS.read_text().splitlines():
        line = line.split("#", 1)[0].strip()
        m = re.fullmatch(r"([A-Za-z0-9_.-]+)==([^\s]+)", line)
        if m:
            pins[m.group(1)] = m.group(2)
    wrong = []
    for name, wanted in pins.items():
        try:
            got = version(name)
        except PackageNotFoundError:
            got = "not installed"
        if got != wanted:
            wrong.append(f"{name}: need {wanted}, found {got}")
    if wrong:
        sys.exit(
            "generate-docs: the HTML renderer does not match its pins:\n  "
            + "\n  ".join(wrong)
            + f"\nInstall them with:  pip install --require-hashes -r {LOCK.relative_to(REPO)}"
        )


def _normalise(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def check_lock() -> List[str]:
    """requirements-docs.txt (edited) and requirements-docs.lock (installed) pin the same versions."""
    if not LOCK.is_file():
        return [f"{LOCK.relative_to(REPO)} is missing (pip-compile --generate-hashes; see its sibling .txt)"]
    locked = {}
    for line in LOCK.read_text().splitlines():
        m = re.match(r"([A-Za-z0-9_.-]+)==(\S+?)\s*\\?\s*$", line)
        if m:
            locked[_normalise(m.group(1))] = m.group(2)
    problems = []
    for line in REQUIREMENTS.read_text().splitlines():
        m = re.fullmatch(r"([A-Za-z0-9_.-]+)==([^\s]+)", line.split("#", 1)[0].strip())
        if not m:
            continue
        name, wanted = m.groups()
        got = locked.get(_normalise(name))
        if got != wanted:
            problems.append(
                f"{REQUIREMENTS.name} pins {name}=={wanted}, but {LOCK.name} has "
                f"{'no entry' if got is None else got}; recompile the lock"
            )
    return problems


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def frozen_sha256(rel: str, entry: object, problems: List[str]) -> Optional[str]:
    """A "frozen" entry is a sha256, or an object that also records why the lock last changed."""
    if isinstance(entry, str):
        return entry
    if isinstance(entry, dict) and isinstance(entry.get("sha256"), str) and isinstance(entry.get("reason"), str) and entry["reason"].strip():
        return entry["sha256"]
    problems.append(f'{rel}: a "frozen" entry is a sha256 string, or an object with "sha256" and a non-empty "reason"')
    return None


def output_files(data: Dict) -> List[str]:
    """The files of one page directory: the page, then the support files the offline template writes."""
    assets = data.get("offlineAssets")
    if not isinstance(assets, dict) or not assets:
        sys.exit(f'{VERSIONS_FILE.name} has no "offlineAssets" map (the support files of a page, with their sha256)')
    for name in assets:
        path = PurePosixPath(name)
        if not path.parts or path.is_absolute() or ".." in path.parts or "\\" in name or name == PAGE:
            sys.exit(f'{VERSIONS_FILE.name}: "offlineAssets" lists relative paths inside a page directory, not {name!r}')
    return [PAGE, *sorted(assets)]


def page_versions(data: Dict) -> List[str]:
    """Every version with a rendered page, also the older ones whose page is locked in "frozen"."""
    older = set()
    for rel in data.get("frozen", {}):
        m = re.fullmatch(rf"specs/([^/]+)/{re.escape(PAGE)}", rel)
        if m and VERSION_RE.fullmatch(m.group(1)):
            older.add(m.group(1))
    return sorted({*with_page(data), *older}, key=version_key)


def check_inventory(data: Dict) -> List[str]:
    """Every file under schema/ and specs/ is generated output, a support file of a page, published here, or frozen.

    The synced versions' outputs are compared with a fresh render and the synced
    schemas with the reference implementation. The support files of every page
    are hashed against "offlineAssets", and all other files against the "frozen"
    map, both in scripts/schema-versions.json. The files that this repository has
    published itself are hashed against scripts/published.json.
    """
    synced = data["synced"]
    frozen = data.get("frozen")
    if not isinstance(frozen, dict):
        return [f'{VERSIONS_FILE.name} has no "frozen" map, so nothing under schema/ or specs/ outside the synced versions can be accounted for']
    assets = data.get("offlineAssets")
    if not isinstance(assets, dict) or not assets:
        return [f'{VERSIONS_FILE.name} has no "offlineAssets" map, so the support files of the pages cannot be accounted for']

    generated = {f"specs/{v}/{name}" for v in with_page(data) for name in output_files(data)}
    support = {f"specs/{v}/{name}": digest for v in page_versions(data) for name, digest in assets.items()}
    synced_schemas = {schema_path(v) for v in synced}
    problems: List[str] = []
    try:
        versions_here()
    except ValueError as exc:
        problems.append(str(exc))

    if not JQUERY_SOURCE.is_file() or sha256_of(JQUERY_SOURCE) != assets.get(JQUERY):
        problems.append(f"{JQUERY_SOURCE.relative_to(REPO).as_posix()}: missing, or differs from the sha256 of {JQUERY} in \"offlineAssets\"")

    ours = {rel: (v, digest) for v, files in published().items() for rel, digest in files.items()}
    for rel, (version, digest) in sorted(ours.items()):
        path = REPO / rel
        if ".." in rel.split("/") or not rel.startswith(f"schema/{version}/"):
            problems.append(f"{rel}: not a place for a file of {version} in {PUBLISHED.name}")
        elif path.is_symlink() or not path.is_file():
            problems.append(f"{rel}: published here, but the file is missing")
        elif sha256_of(path) != digest:
            problems.append(f"{rel}: not the file that {PUBLISHED.name} records. A published file never changes")

    for rel, digest in sorted(support.items()):
        path = REPO / rel
        if path.is_symlink() or not path.is_file():
            problems.append(f"{rel}: missing; every page directory holds the support files listed in \"offlineAssets\"")
        elif sha256_of(path) != digest:
            problems.append(f"{rel}: differs from its sha256 in \"offlineAssets\"")

    for rel, entry in sorted(frozen.items()):
        if rel in generated or rel in synced_schemas or rel in support or rel in ours:
            problems.append(f"{rel}: listed in \"frozen\", but it belongs to a synced version or is a support file, which are compared instead")
            continue
        if not rel.startswith(("schema/", "specs/")) or ".." in rel.split("/"):
            problems.append(f"{rel}: \"frozen\" lists only files under schema/ and specs/")
            continue
        if rel.startswith("schema/") and rel.count("/") > 1:
            problems.append(f"{rel}: from 0.8 on, a published file is recorded in {PUBLISHED.name} and not in \"frozen\"")
            continue
        digest = frozen_sha256(rel, entry, problems)
        if digest is None:
            continue
        path = REPO / rel
        if path.is_symlink() or not path.is_file():
            problems.append(f"{rel}: listed in \"frozen\", but the file is missing")
        elif sha256_of(path) != digest:
            problems.append(f"{rel}: differs from its frozen sha256 (a frozen file is never edited; changing one is a deliberate edit to \"frozen\")")

    for root in (SCHEMA_DIR, SPECS_DIR):
        for path in sorted(root.rglob("*")):
            if path.is_dir() and not path.is_symlink():
                continue
            rel = path.relative_to(REPO).as_posix()
            if path.is_symlink():
                problems.append(f"{rel}: a symbolic link; schema/ and specs/ hold regular files only")
            elif rel not in generated and rel not in synced_schemas and rel not in frozen and rel not in support and rel not in ours:
                problems.append(
                    f"{rel}: neither generated output of a version, a support file of a page, published here, "
                    f"nor listed in \"frozen\" in scripts/{VERSIONS_FILE.name}"
                )
    return problems


def squeeze(text: str) -> str:
    """White space runs become one space, so that a long run cannot hide a URL from the patterns above."""
    return re.sub(r"\s+", " ", text)


def check_no_third_party(data: Dict) -> List[str]:
    """A tripwire: no tag in a page that fetches a file, and no stylesheet beside one, names a host other than its own."""
    problems: List[str] = []
    for v in page_versions(data):
        page_dir = SPECS_DIR / v
        page = page_dir / PAGE
        if page.is_file() and not page.is_symlink():
            for tag in LOADING_TAG.finditer(squeeze(page.read_text(encoding="utf-8", errors="replace"))):
                for m in EXTERNAL_ATTRIBUTE.finditer(tag.group(1)):
                    problems.append(f"specs/{v}/{PAGE}: loads {m.group(1)}; a page loads files from its own directory only")
        css_dir = page_dir / "css"
        for css in sorted(css_dir.glob("*.css")) if css_dir.is_dir() else []:
            for m in EXTERNAL_LOAD_IN_CSS.finditer(squeeze(css.read_text(encoding="utf-8", errors="replace"))):
                problems.append(f"specs/{v}/css/{css.name}: loads {m.group(1) or m.group(2)}; a stylesheet loads files from its own directory only")
    return problems


def render(version: str, out_dir: Path) -> None:
    from json_schema_for_humans.generate import generate_from_filename
    from json_schema_for_humans.generation_configuration import GenerationConfiguration

    try:
        schema_file = REPO / schema_path(version)
    except ValueError as exc:
        sys.exit(f"generate-docs: {exc}")
    if not schema_file.is_file():
        sys.exit(f"generate-docs: no schema for version {version}: {schema_file}")
    out_dir.mkdir(parents=True, exist_ok=True)
    config = GenerationConfiguration(template_name="js_offline", footer_show_time=False)
    generate_from_filename(str(schema_file), str(out_dir / PAGE), config=config)
    replace_jquery(out_dir)


def replace_jquery(out_dir: Path) -> None:
    """Put JQUERY in the place of the renderer's copy, in the directory and in the page."""
    page = out_dir / PAGE
    html = page.read_bytes()
    old, new = (f'src="{name}"'.encode() for name in (RENDERER_JQUERY, JQUERY))
    if html.count(old) != 1:
        sys.exit(f"generate-docs: the rendered page does not load {RENDERER_JQUERY} exactly once; see replace_jquery")
    page.write_bytes(html.replace(old, new))
    (out_dir / RENDERER_JQUERY).unlink()
    shutil.copyfile(JQUERY_SOURCE, out_dir / JQUERY)


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    which = ap.add_mutually_exclusive_group()
    which.add_argument("--all", action="store_true", help="every synced version (the default)")
    which.add_argument("--version", action="append", dest="versions", metavar="X.Y.Z")
    ap.add_argument(
        "--check",
        action="store_true",
        help="fail if specs/ differs from a fresh render, or schema/ or specs/ holds an unaccounted-for file",
    )
    ap.add_argument(
        "--check-files",
        action="store_true",
        help="only the offline half of --check (every file accounted for, lock matches pins); needs no renderer",
    )
    ap.add_argument("--print-latest-stable", action="store_true")
    args = ap.parse_args(argv)

    data = load_versions()
    if args.print_latest_stable:
        print(data["latestStable"])
        return 0

    versions = args.versions or with_page(data)

    if args.check or args.check_files:
        lock_problems = check_lock()
        if lock_problems:
            print("generate-docs: the lock does not match the pins:", file=sys.stderr)
            for problem in lock_problems:
                print(f"  {problem}", file=sys.stderr)
        inventory_problems = check_inventory(data)
        if inventory_problems:
            print("generate-docs: files under schema/ and specs/ that are not accounted for:", file=sys.stderr)
            for problem in inventory_problems:
                print(f"  {problem}", file=sys.stderr)
        offline_problems = check_no_third_party(data)
        if offline_problems:
            print("generate-docs: pages that load something from a third-party host:", file=sys.stderr)
            for problem in offline_problems:
                print(f"  {problem}", file=sys.stderr)
        file_problems = lock_problems + inventory_problems + offline_problems
        if args.check_files:
            if file_problems:
                return 1
            log(
                "every file under schema/ and specs/ is generated, a support file, published here or frozen, "
                "the lock matches the pins, and no loading tag, @import or url() names a third-party host"
            )
            return 0
    else:
        file_problems = []

    check_renderer_pins()

    if not args.check:
        for v in versions:
            log(f"rendering {v} -> specs/{v}/fluid-spec.html")
            render(v, SPECS_DIR / v)
        previews = [v for v in with_page(data) if not is_stable(v, set(data.get("preview", [])))]
        log(f"latest stable: {data['latestStable']}; preview: {', '.join(previews) or 'none'}")
        return 0

    names = output_files(data)
    stale = []
    unlisted = []
    with tempfile.TemporaryDirectory() as tmp:
        for v in versions:
            fresh = Path(tmp) / v
            render(v, fresh)
            produced = sorted(p.relative_to(fresh).as_posix() for p in fresh.rglob("*") if p.is_file())
            for name in sorted(set(produced) ^ set(names)):
                what = "written by the renderer but not listed" if name in produced else "listed but not written by the renderer"
                unlisted.append(f"specs/{v}/{name}: {what}")
            for name in names:
                committed = SPECS_DIR / v / name
                if not (fresh / name).is_file() or not committed.is_file() or not filecmp.cmp(fresh / name, committed, shallow=False):
                    stale.append(f"specs/{v}/{name}")
    if unlisted:
        print('generate-docs: the files the renderer writes do not match "offlineAssets":', file=sys.stderr)
        for line in unlisted:
            print(f"  {line}", file=sys.stderr)
        print("Edit \"offlineAssets\" in scripts/schema-versions.json to name exactly the support files it writes.", file=sys.stderr)
    if stale:
        print("generate-docs: specs/ is out of date with schema/:", file=sys.stderr)
        for path in stale:
            print(f"  {path}", file=sys.stderr)
        print(
            "Run `python3 generate-docs.py` and commit the result.",
            file=sys.stderr,
        )
    if stale or unlisted or file_problems:
        return 1
    log(f"specs/ is current for {', '.join(versions)}; every other file under schema/ and specs/ is a support file or frozen, and unchanged")
    return 0


if __name__ == "__main__":
    sys.exit(main())
