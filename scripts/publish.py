#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2025 The FLUID Authors
# SPDX-License-Identifier: Apache-2.0
"""Publish the version that source/ is written for, and start the next preview.

    python3 scripts/publish.py                    # write its files to schema/, and record them
    python3 scripts/publish.py --check            # what is published has kept its promises
    python3 scripts/publish.py --check --since origin/main
                                                  # ... and nothing in the record of that commit changed
    python3 scripts/publish.py --next             # the source and the cases get the next number
    python3 scripts/publish.py --newest-preview   # which published preview CI checks

All files of a version are in its folder:

    schema/<version>/fluid-schema-<version>.json
    schema/<version>/register.json
    schema/<version>/advice.json
    schema/<version>/extensions/<name>.json

A shared extension that is not ready has ``notBefore`` in ``source/register.json``, with the
first version that gets it. No version before that has its schema, or its name in the
register and in the advice. ``--next`` removes ``notBefore`` when the source gets that number.

``scripts/published.json`` has the SHA-256 of each. ``generate-docs.py --check-files``
compares the files with it. A published file never changes, so ``--check`` looks at
what may still change here:

* the source of a published version makes exactly its files,
* the register keeps every name with its kinds,
* a shared extension with a published name only adds, so a contract that was valid
  stays valid,
* no shared extension goes away, because its name keeps working,
* a change to the register, the advice or an extension raises its edition.

``--newest-preview`` prints ``version=<version>`` for the newest published version, when that
is a preview. CI takes it from there, checks out the tag of the preview, and runs the cases
of that release. ``--without`` passes over a preview that no release of the reference
implementation reads yet. When a stable version is newer than every preview, nothing is
printed on standard output.

With ``--since``, the record of that commit must stand here unchanged, and only the
version of the source can be new. CI compares with main.

Exit 0 when all is well, 1 when a promise is broken or there is nothing to do, 2 for
a usage error or when git or ``jsonschema`` is missing.

Prior art: the OpenAPI Initiative publishes every iteration of its schemas under an
address of its own, such as https://spec.openapis.org/oas/3.1/schema/2025-09-15, and
does not change it. No code was copied.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from build_schema import REPO, SourceError, as_text, build, extensions, read_json, version_in_work, version_of_the_source
from schema_versions import PUBLISHED, corpus_folder, published, schema_path, version_key


def _made() -> Dict[str, str]:
    """What the source makes: the path of each file, and its text."""
    from build_advice import build_advice

    register, advice, version = build_advice()
    made = {
        schema_path(version): build(),
        f"schema/{version}/register.json": register,
        f"schema/{version}/advice.json": advice,
        **{f"schema/{version}/extensions/{name}.json": schema for name, schema in extensions().items() if name in register["names"]},
    }
    return {path: as_text(content) for path, content in made.items()}


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def publish() -> List[str]:
    version = version_in_work()
    if version is None or version in published():
        raise SourceError(f"{version_of_the_source()} is published. Start the next preview with --next")
    broken = check(None)
    if broken:
        raise SourceError(broken[0])
    made = _made()
    there = [path for path in made if (REPO / path).exists()]
    if there:
        raise SourceError(f"{there[0]} exists, and a published file is never written again")
    for path, text in made.items():
        (REPO / path).parent.mkdir(parents=True, exist_ok=True)
        (REPO / path).write_text(text, encoding="utf-8")
    record = read_json(PUBLISHED)
    record["versions"][version] = {path: _sha256(text) for path, text in made.items()}
    PUBLISHED.write_text(as_text(record), encoding="utf-8")
    return [f"{digest}  {path}" for path, digest in record["versions"][version].items()]


# --------------------------------------------------------------------------
# promises
# --------------------------------------------------------------------------


def _breaks(old: Any, new: Any) -> List[str]:
    """Where a contract that `old` accepts can be refused by `new`, as the compatibility check sees it."""
    spec = importlib.util.spec_from_file_location("check_compat", Path(__file__).resolve().parent / "check-compat.py")
    assert spec and spec.loader
    compat = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(compat)
    findings: List[Any] = []
    compat.compare(old, new, "", findings)
    return [f"{f.pointer}: {f.kind}" for f in findings if f.breaking]


def _edition(schema: Dict[str, Any]) -> List[int]:
    """The editions in the title: one for an extension, and for the advice its own and that of the register."""
    return [int(number) for number in re.findall(r"edition ([0-9]+)", schema["title"])]


def _last(name: str) -> Optional[Any]:
    """The newest published file with this name in the folder of a version."""
    for version in sorted(published(), key=version_key, reverse=True):
        if f"schema/{version}/{name}" in published()[version]:
            return read_json(REPO / f"schema/{version}/{name}")
    return None


def check(since: Optional[str]) -> List[str]:
    """Every broken promise."""
    problems: List[str] = []
    versions = published()
    made = _made()

    version = version_of_the_source()
    if version in versions and versions[version] != {path: _sha256(text) for path, text in made.items()}:
        problems.append(f"{version}: the source does not make the published files any more. Start the next preview with --next")

    register = json.loads(made[f"schema/{version}/register.json"])
    old = _last("register.json")
    if old and old != register:
        if register["edition"] <= old["edition"]:
            problems.append(f"register.json: it differs from the published edition {old['edition']}, so its edition must be higher")
        for name, entry in {**old["names"], **old["words"]}.items():
            now = {**register["names"], **register["words"]}.get(name, {"kinds": []})
            lost = sorted(set(entry["kinds"]) - set(now["kinds"]))
            if lost:
                problems.append(f"register.json: {name!r} is published as {lost[0]!r}, and a name is never removed")

    advice = json.loads(made[f"schema/{version}/advice.json"])
    old = _last("advice.json")
    if old and {**old, "title": ""} != {**advice, "title": ""} and _edition(advice) <= _edition(old):
        problems.append(f"advice.json: it says something else than the published edition {_edition(old)[0]}, so its edition must be higher")

    shared = extensions()
    for path in sorted({path.split("/extensions/")[1] for files in versions.values() for path in files if "/extensions/" in path}):
        if path[: -len(".json")] not in shared:
            problems.append(f"extensions/{path}: published, and its name keeps working, so it stays here")
    for name, schema in shared.items():
        old = _last(f"extensions/{name}.json")
        if old and old != schema:
            if _edition(schema) <= _edition(old):
                problems.append(f"extensions/{name}.json: it differs from the published edition {_edition(old)[0]}, so its edition must be higher")
            problems += [f"extensions/{name}.json: under one name an extension only adds. {place}" for place in _breaks(old, schema)]

    if since is not None:
        before = _record_of(since)
        if before is None and versions:
            problems.append(f"{PUBLISHED.name}: the commit {since} has no such file, so nobody can tell whether a published file has changed")
        before = before or {}
        for old_version, files in before.items():
            now = versions.get(old_version, {})
            for path in sorted({*files, *now}):
                if path not in files:
                    problems.append(f"{path}: new in the record of {old_version}, which is published already")
                elif now.get(path) != files[path]:
                    problems.append(f"{path}: published as {files[path][:12]}, and a published file never changes or goes away")
        for new in sorted(set(versions) - set(before) - {version}):
            problems.append(f"{new}: new in the record, and the source is written for {version}")
    return problems


def _record_of(commit: str) -> Optional[Dict[str, Dict[str, str]]]:
    """The record of another commit. None when that commit has no such file."""

    def git(*args: str) -> str:
        done = subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True)
        if done.returncode:
            raise LookupError(f"git cannot read {PUBLISHED.name} of the commit {commit!r}")
        return done.stdout.strip()

    path = PUBLISHED.relative_to(REPO).as_posix()
    found = git("rev-parse", "--verify", "--quiet", "--end-of-options", f"{commit}^{{commit}}")
    if not git("ls-tree", "--name-only", found, "--", path):
        return None
    return json.loads(git("show", f"{found}:{path}"))["versions"]


def newest_preview(without: Sequence[str]) -> Optional[str]:
    """The newest published version that is not left out, when it is a preview."""
    versions = sorted(set(published()) - set(without), key=version_key)
    return versions[-1] if versions and "-preview." in versions[-1] else None


# --------------------------------------------------------------------------
# the next preview
# --------------------------------------------------------------------------


def start_next() -> Tuple[str, int]:
    """Give the source its next number. Returns it, and how many shared extensions are new in it."""
    from build_advice import ADVICE, REGISTER

    version = version_of_the_source()
    base, _, number = version.partition("-preview.")
    if not number:
        raise SourceError(f"{version} is no preview, so a person has to choose the next version")
    if version not in published():
        raise SourceError(f"{version} is not published yet")
    now = int(number)
    # The cases also name the preview after this one, and one whose number only begins with this one.
    follows = {now: now + 1, now + 1: now + 2, now * 10: (now + 1) * 10}
    folder = corpus_folder(version)
    # In a pattern, each dot has two backslashes before it. A number that begins with a zero is a case of its own.
    written = re.compile("(" + re.escape(f"{base}-preview.") + "|" + re.escape(f"{base[2:]}-preview.".replace(".", "\\\\.")) + ")([1-9][0-9]*)")
    for path in (
        REPO / "source" / "core" / "contract.json",
        *sorted((REPO / "tests" / folder).glob("*.json")),
        *sorted((REPO / "tests" / "optional" / folder).glob("*.json")),
        *sorted((REPO / "tests" / "extensions").glob("*.json")),
    ):
        text = path.read_text(encoding="utf-8")
        path.write_text(written.sub(lambda m: m[1] + str(follows.get(int(m[2]), int(m[2]))), text), encoding="utf-8")

    version = version_of_the_source()
    mark = r'"notBefore":\s*"' + re.escape(version) + '"'
    text, joined = re.subn(rf",\s*{mark}|{mark}\s*,\s*", "", REGISTER.read_text(encoding="utf-8"))
    if joined:
        REGISTER.write_text(text, encoding="utf-8")
        for path in (REGISTER, ADVICE):  # a new name makes a new edition of the register, and so of the advice
            text = path.read_text(encoding="utf-8")
            path.write_text(re.sub(r'("edition":\s*)([0-9]+)', lambda m: m[1] + str(int(m[2]) + 1), text, count=1), encoding="utf-8")
    return version, joined


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    which = ap.add_mutually_exclusive_group()
    which.add_argument("--check", action="store_true", help="say which promise about published files is broken")
    which.add_argument("--next", action="store_true", help="give the source and the cases the number of the next preview")
    which.add_argument("--newest-preview", action="store_true", help="print the published preview that CI checks")
    ap.add_argument("--without", action="append", default=[], metavar="VERSION", help="with --newest-preview: a preview that no release reads yet")
    ap.add_argument("--since", metavar="COMMIT", help="with --check: nothing in the record of this commit has changed")
    args = ap.parse_args(argv)
    if args.since and not args.check:
        ap.error("--since needs --check")
    if args.without and not args.newest_preview:
        ap.error("--without needs --newest-preview")
    try:
        if args.newest_preview:
            version = newest_preview(args.without)
            if version:
                print(f"version={version}")
            else:
                print("publish: no published preview is newer than the stable versions, so there is none to check", file=sys.stderr)
            return 0
        if args.check:
            problems = check(args.since)
            for problem in problems:
                print(f"publish: {problem}", file=sys.stderr)
            print(f"publish: {len(published())} published versions" + ("" if problems else ", and every promise is kept"))
            return 1 if problems else 0
        if args.next:
            version, joined = start_next()
            print(f"publish: the source and the cases are for {version} now")
            if joined:
                print(f"publish: {joined} shared extensions are new in it, so the register and the advice have a new edition")
            return 0
        from build_advice import still_waiting

        lines = publish()
    except ImportError:
        print("publish: jsonschema is not installed", file=sys.stderr)
        return 2
    except LookupError as exc:
        print(f"publish: {exc}", file=sys.stderr)
        return 2
    except SourceError as exc:
        print(f"publish: {exc}", file=sys.stderr)
        return 1
    print("\n".join(lines))
    waiting = still_waiting()
    if waiting:
        print(f"publish: not in this version yet: {', '.join(waiting)}")
    print("publish: written and recorded. source/README.md has the next steps")
    return 0


if __name__ == "__main__":
    sys.exit(main())
