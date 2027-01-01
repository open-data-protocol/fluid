#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2025 The FLUID Authors
# SPDX-License-Identifier: Apache-2.0
"""Run the corpus against the reference implementation, not just the schema.

``conformance/run.py`` checks the corpus against the published JSON Schema
using a generic validator. That proves the corpus is right about the schema.
It does not prove the *reference implementation* agrees -- and forge-cli does
more than schema validation, so the two can drift.

This is the check that matters most, because the FLUID contract already has
more than one first-party reader:

  * ``fluid_build.schema_manager.FluidSchemaManager`` (forge-cli)
  * ``flux_engine.seam`` (the FLUX engine, which resolves and compiles a
    referenced FLUID contract with its own type parser)
  * the Command Center

Nothing has ever proved those agree about what a FLUID contract means. A
shared corpus is how they are held to one answer. This script covers the
first; the others plug in the same way.

    pip install data-product-forge
    python3 conformance/check_reference.py
    python3 conformance/check_reference.py --junit reference.xml

A contract is right when the case says it is valid and names no ``problems``, as in
``check_tool.py``.

The installed release has to know every published version. When a numbered preview is
missing there, all other cases run, and then the check fails. This also holds for a preview
whose cases are only in its release. A preview can be published
before a release reads it. Then name it: ``--without 0.8.0-preview.2``. That works only as
long as the release really lacks it, and only for a preview. The version in work is left
out, and the check says so.

Exit 0 when the implementation's verdict matches the corpus on every case, 1 on any
disagreement or when a published preview is missing, 2 if the implementation is not
installed or an option is wrong.

A disagreement is not automatically an implementation bug. It can equally mean
the corpus is wrong, or that the implementation deliberately applies semantic
rules the schema cannot express. The first two must be fixed; the third belongs
in ``tests/optional/`` where it is asserted rather than tolerated.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

sys.path.insert(0, str(Path(__file__).resolve().parent))

from run import (  # noqa: E402
    CorpusError,
    discover_versions,
    is_right,
    load_corpus,
    write_junit,
)
from build_schema import SourceError, version_in_work  # noqa: E402  (run adds scripts/ to the path)
from schema_versions import published  # noqa: E402


def load_reference():
    try:
        from fluid_build.schema_manager import FluidSchemaManager
    except ImportError:
        print(
            "check_reference: the reference implementation is not installed.\n"
            "  pip install data-product-forge\n"
            "This check is skipped rather than failed when forge-cli is absent, "
            "so the corpus stays runnable on its own.",
            file=sys.stderr,
        )
        return None
    return FluidSchemaManager()


def verdict(manager, contract: Dict[str, Any], version: str) -> Dict[str, Any]:
    """Normalise the implementation's answer to valid/invalid plus a reason."""
    try:
        result = manager.validate_contract(contract, schema_version=version)
    except Exception as exc:  # an exception is a verdict of 'invalid', loudly
        return {"valid": False, "reason": f"{type(exc).__name__}: {exc}", "raised": True}

    errors = list(getattr(result, "errors", []) or [])
    is_valid = getattr(result, "is_valid", None)
    if is_valid is None:
        is_valid = not errors
    return {
        "valid": bool(is_valid),
        "reason": "; ".join(str(e) for e in errors[:3]),
        "raised": False,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--version", action="append", dest="versions", metavar="X.Y.Z")
    ap.add_argument("--without", action="append", default=[], metavar="X.Y.Z-preview.N", help="a published preview that no release reads yet")
    ap.add_argument("--junit", type=Path, metavar="PATH")
    args = ap.parse_args(argv)

    manager = load_reference()
    if manager is None:
        return 2

    versions = args.versions
    known = list(getattr(manager, "BUNDLED_VERSIONS", []))
    missing: Dict[str, Optional[int]] = {}  # a published preview that the release lacks, and the number of its cases here
    for version in args.without:
        why = "only a published preview can be left out" if "-preview." not in version or version not in published() else "this release has it" if version in known else ""
        if why:
            print(f"check_reference: --without {version}: {why}", file=sys.stderr)
            return 2
    if not versions:
        try:
            versions = discover_versions()
            work = version_in_work()
            missing = {
                version: len(load_corpus(version, include_optional=True))
                for version in versions
                if "-preview." in version and version != work and version not in args.without and known and version not in known
            }
        except (CorpusError, SourceError) as exc:
            print(f"check_reference: {exc}", file=sys.stderr)
            return 2
        for version in published():
            if "-preview." in version and version not in versions:
                print(f"{version} has its cases in the release v{version}, so they do not run here")
                if known and version not in known and version not in args.without:
                    missing[version] = None
        for version in list(versions):
            if version == work:
                print(f"{version} is in work and no release has it, so it is left out (--version {version} runs it)")
            elif version in args.without:
                print(f"{version} is published and this release does not have it, so it is left out as you asked")
            elif version not in missing:
                continue
            versions.remove(version)
    results: List[Dict[str, Any]] = []
    disagreements: List[str] = []
    unimplemented: List[str] = []

    for version in versions:
        try:
            # optional/ asserts semantics beyond the schema, which is exactly
            # what an implementation MAY implement -- include it here.
            cases = load_corpus(version, include_optional=True)
        except CorpusError as exc:
            print(f"check_reference: {exc}", file=sys.stderr)
            return 2

        for case in cases:
            test_id = f"{version}/{case['id']}"
            got = verdict(manager, case["contract"], version)
            agrees = got["valid"] == is_right(case)
            optional = bool(case.get("optional"))
            detail = ""
            if not agrees and optional:
                # The optional tier asserts behaviour the specification permits
                # but does not require. An implementation that does not do it is
                # still conformant, so this is reported, never failed.
                unimplemented.append(test_id)
                results.append(
                    {
                        "id": test_id,
                        "group": f"{version}.{case['group']}",
                        "source": case["source"],
                        "status": "skip",
                        "detail": "optional behaviour not implemented",
                    }
                )
                continue
            if not agrees:
                expected = "VALID" if is_right(case) else "VALID, AND NOT CONSISTENT" if case["valid"] else "INVALID"
                actual = "VALID" if got["valid"] else "INVALID"
                detail = (
                    f"corpus says {expected}, {version} reference implementation "
                    f"says {actual}"
                )
                if got["reason"]:
                    detail += f"\n  implementation said: {got['reason'][:300]}"
                disagreements.append(test_id)
            results.append(
                {
                    "id": test_id,
                    "group": f"{version}.{case['group']}",
                    "source": case["source"],
                    "status": "pass" if agrees else "fail",
                    "detail": detail,
                }
            )

    for r in results:
        if r["status"] == "fail":
            print(f"\nDISAGREEMENT  {r['id']}\n  ({r['source']})\n  {r['detail']}")

    for test_id in unimplemented:
        print(f"\noptional, not implemented  {test_id}")

    print(
        f"\nreference implementation vs corpus: {len(results)} cases, "
        f"{len(results) - len(disagreements) - len(unimplemented)} agree, "
        f"{len(disagreements)} disagree, "
        f"{len(unimplemented)} optional behaviour(s) not implemented"
    )

    if args.junit:
        write_junit(args.junit, results)
        print(f"  junit: {args.junit}")

    for version, count in missing.items():
        print(
            f"\nMISSING  {version}\n"
            f"  It is published, and the installed reference implementation does not know it.\n"
            f"  That one knows {', '.join(known)}.\n"
            f"  {f'So none of its {count} cases ran' if count else f'Its cases are in the release v{version}'}. Install a release that reads it. If there is none yet,\n"
            f"  say so with --without {version}"
        )

    return 1 if disagreements or missing else 0


if __name__ == "__main__":
    sys.exit(main())
