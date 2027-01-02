#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2025 The FLUID Authors
# SPDX-License-Identifier: Apache-2.0
"""Meta-test: prove the gates can actually fail.

A green gate is not evidence that the thing it guards is sound -- it is only
evidence that the gate said nothing. This file breaks things on purpose and
asserts that each gate goes red, so "conformance passed" and "compat passed"
carry information.

Every check runs against a disposable copy of the repo, so nothing here can
touch the real corpus, schemas or waivers.

    python3 tests/meta_test.py      (exit 0 = the gates are load-bearing)

Discipline borrowed from flux-spec's tests/test_regression.py (Apache-2.0,
same owner), which pairs its conformance vectors with a meta-test proving a
broken gate fails.
"""

from __future__ import annotations

import contextlib
import collections
import copy
import hashlib
import http.client
import importlib.util
import io
import itertools
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List, Optional, Tuple
from xml.etree import ElementTree

REPO = Path(__file__).resolve().parent.parent
PYTHON = sys.executable
sys.path.insert(0, str(REPO / "scripts"))  # the scripts import schema_versions from there
sys.path.insert(0, str(REPO / "conformance"))  # run.py imports consistency from there

RESULTS: List[Tuple[bool, str]] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    RESULTS.append((condition, name if not detail else f"{name} -- {detail}"))
    print(f"  {'ok  ' if condition else 'FAIL'}  {name}")
    if not condition and detail:
        print(f"        {detail}")


def sandbox() -> Path:
    """A disposable copy of everything the gates read."""
    tmp = Path(tempfile.mkdtemp(prefix="fluid-meta-"))
    for sub in ("schema", "source", "tests", "conformance", "scripts"):
        src = REPO / sub
        if src.is_dir():
            shutil.copytree(
                src, tmp / sub, ignore=shutil.ignore_patterns("__pycache__", "*.pyc")
            )
    # The tests change the source. So in the copy, its version is not published yet.
    version = _load_script("build_schema", tmp / "scripts").version_of_the_source()
    edit_json(tmp / "scripts" / "published.json", lambda d: {**d, "versions": {v: files for v, files in d["versions"].items() if v != version}})
    shutil.rmtree(tmp / "schema" / version, ignore_errors=True)
    return tmp


def run(root: Path, script: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [PYTHON, str(root / script), *args],
        capture_output=True,
        text=True,
        cwd=root,
    )


def edit_json(path: Path, mutate: Callable[[Any], Any]) -> None:
    doc = json.loads(path.read_text())
    path.write_text(json.dumps(mutate(doc), indent=2))


def with_an_old_preview(root: Path) -> None:
    """Up to 0.7.7, a version was a preview first, under the number it kept. The tests still need one of this kind."""
    edit_json(root / "scripts" / "schema-versions.json", lambda d: {**d, "latestStable": "0.7.6", "preview": ["0.7.7"]})


# --------------------------------------------------------------------------
# the conformance runner must fail on a broken corpus
# --------------------------------------------------------------------------


def conformance_gate_is_load_bearing() -> None:
    print("\nconformance runner:")

    baseline = run(sandbox_root, "conformance/run.py", "-q")
    check(
        "clean corpus passes",
        baseline.returncode == 0,
        f"exit={baseline.returncode} {baseline.stdout[-300:]}",
    )

    # 1. a document that does not validate, asserted valid
    root = sandbox()
    envelope = root / "tests" / "0.7.5" / "envelope.json"
    edit_json(
        envelope,
        lambda d: {
            **d,
            "cases": d["cases"]
            + [
                {
                    "description": "META truly invalid asserted valid",
                    "contract": {"fluidVersion": "0.7.5"},
                    "valid": True,
                }
            ],
        },
    )
    r = run(root, "conformance/run.py", "-q")
    check("rejects an invalid document asserted valid", r.returncode == 1, f"exit={r.returncode}")
    shutil.rmtree(root, ignore_errors=True)

    # 2. a valid document asserted invalid
    root = sandbox()
    edit_json(
        root / "tests" / "0.7.5" / "envelope.json",
        lambda d: {
            **d,
            "cases": [
                {**c, "valid": False, "errors": [{"keyword": "required"}]}
                if c["description"].startswith("minimal document")
                else c
                for c in d["cases"]
            ],
        },
    )
    r = run(root, "conformance/run.py", "-q")
    check("rejects a valid document asserted invalid", r.returncode == 1, f"exit={r.returncode}")
    shutil.rmtree(root, ignore_errors=True)

    # 3. right verdict, wrong declared reason
    root = sandbox()
    edit_json(
        root / "tests" / "0.7.5" / "envelope.json",
        lambda d: {
            **d,
            "cases": [
                {**c, "errors": [{"pointer": "/nonexistent", "keyword": "maxLength"}]}
                if not c["valid"]
                else c
                for c in d["cases"]
            ],
        },
    )
    r = run(root, "conformance/run.py", "-q")
    check(
        "rejects a case that fails for a reason other than the declared one",
        r.returncode == 1,
        f"exit={r.returncode}",
    )
    shutil.rmtree(root, ignore_errors=True)

    # 4. an invalid case that declares no reason is a corpus error, not a pass
    root = sandbox()
    edit_json(
        root / "tests" / "0.7.5" / "envelope.json",
        lambda d: {
            **d,
            "cases": d["cases"]
            + [{"description": "META no reason", "contract": {}, "valid": False}],
        },
    )
    r = run(root, "conformance/run.py", "-q")
    check("refuses an invalid case with no declared reason", r.returncode == 2, f"exit={r.returncode}")
    shutil.rmtree(root, ignore_errors=True)

    # 5. a known-failure that starts passing must be reported, not silently absorbed
    root = sandbox()
    listing = run(root, "conformance/run.py", "--list")
    first_id = listing.stdout.splitlines()[0].strip()
    (root / "conformance" / "known-failures.txt").write_text(first_id + "\n")
    r = run(root, "conformance/run.py", "-q")
    check(
        "reports a known-failure that unexpectedly passes",
        r.returncode == 1,
        f"exit={r.returncode} for id {first_id!r}",
    )
    shutil.rmtree(root, ignore_errors=True)

    # 6. a known-failure naming no existing test is stale and must be reported
    root = sandbox()
    (root / "conformance" / "known-failures.txt").write_text("0.7.5/nosuch/case\n")
    r = run(root, "conformance/run.py", "-q")
    check("reports a stale known-failure entry", r.returncode == 1, f"exit={r.returncode}")
    shutil.rmtree(root, ignore_errors=True)

    # 7. an unsorted known-failures file is refused
    root = sandbox()
    (root / "conformance" / "known-failures.txt").write_text("z/case\na/case\n")
    r = run(root, "conformance/run.py", "-q")
    check("refuses an unsorted known-failures file", r.returncode == 2, f"exit={r.returncode}")
    shutil.rmtree(root, ignore_errors=True)


def conformance_refuses_to_judge_nothing() -> None:
    print("\nconformance runner, nothing to run:")

    r = run(sandbox_root, "conformance/run.py", "--group", "nosuch")
    check("exits 2 when a group matches no case", r.returncode == 2, f"exit={r.returncode}")
    r = run(sandbox_root, "conformance/run.py", "--group", "nosuch", "--list")
    check("exits 2 when --list selects no case", r.returncode == 2, f"exit={r.returncode}")
    r = run(sandbox_root, "conformance/mutation_coverage.py", "--group", "nosuch", "--min-coverage", "0")
    check(
        "mutation coverage reports no percentage from zero cases",
        r.returncode == 2 and "%" not in r.stdout,
        f"exit={r.returncode} {r.stdout[-200:]}",
    )

    for label, version in (("latestStable", "0.7.6"), ("preview", "0.7.7")):
        root = sandbox()
        with_an_old_preview(root)
        shutil.rmtree(root / "tests" / version)
        r = run(root, "conformance/run.py", "-q")
        check(
            f"exits 2 when the {label} version has no corpus",
            r.returncode == 2 and version in r.stderr,
            f"exit={r.returncode}",
        )
        r = run(root, "conformance/mutation_coverage.py", "--min-coverage", "0")
        check(f"mutation coverage exits 2 when the {label} version has no corpus", r.returncode == 2, f"exit={r.returncode}")
        shutil.rmtree(root, ignore_errors=True)


def mutation_coverage_loses_no_case() -> None:
    """It runs only the cases that reach a mutation. That must not change its result."""
    print("\nmutation coverage, the cases it leaves out:")
    module = _load_script("mutation_coverage", REPO / "conformance")

    def report() -> Dict[str, Any]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            # A column has members called "type" and "required", like the keywords.
            module.main(["--version", "0.7.6", "--group", "contract-schema",
                         "--pointer-filter", "/$defs/column/", "--format", "json"])
        return json.loads(out.getvalue())["0.7.6"]

    class Every:
        def __init__(self, cases: List[Dict[str, Any]]) -> None:
            self.cases = cases

        def get(self, place: int, default: Any) -> List[Dict[str, Any]]:
            return self.cases

    chosen = report()
    module.cases_by_place = lambda cases, schema: Every(cases)
    every = report()
    check(
        "the result is the same as with every case",
        chosen == every and 0 < every["covered"] < every["mutations"],
        f"{chosen['covered']} covered, {every['covered']} with every case, of {every['mutations']}",
    )


# --------------------------------------------------------------------------
# the compatibility gate must fail on each class of narrowing
# --------------------------------------------------------------------------


NARROWINGS: List[Tuple[str, Callable[[Dict[str, Any]], Dict[str, Any]]]] = [
    (
        "a newly required member",
        lambda s: {**s, "required": s["required"] + ["domain"]},
    ),
    (
        "a removed enum value",
        lambda s: _set_in(s, ["properties", "kind", "enum"], ["DataProduct"]),
    ),
    (
        "a removed property on a closed object",
        lambda s: _drop_in(s, ["properties", "metadata", "properties"], "layer"),
    ),
    (
        "a tightened lower bound",
        lambda s: _set_in(s, ["properties", "exposes", "minItems"], 2),
    ),
    (
        "a narrowed type",
        lambda s: _set_in(s, ["properties", "name", "type"], "null"),
    ),
    (
        "a removed $defs definition",
        lambda s: _drop_in(s, ["$defs"], "sovereignty"),
    ),
    (
        "an object becoming closed",
        lambda s: _set_in(s, ["$defs", "labels", "additionalProperties"], False),
    ),
]


def _set_in(schema: Dict[str, Any], path: List[str], value: Any) -> Dict[str, Any]:
    out = copy.deepcopy(schema)
    node = out
    for key in path[:-1]:
        node = node[key]
    node[path[-1]] = value
    return out


def _drop_in(schema: Dict[str, Any], path: List[str], key: str) -> Dict[str, Any]:
    out = copy.deepcopy(schema)
    node = out
    for part in path:
        node = node[part]
    node.pop(key, None)
    return out


def _add_waiver(path: Path, entry: str) -> None:
    """Insert `entry` where the file stays sorted."""
    lines = path.read_text().splitlines()
    at = next(
        (i for i, line in enumerate(lines) if line.strip() and not line.startswith("#") and line > entry),
        len(lines),
    )
    lines.insert(at, entry)
    path.write_text("\n".join(lines) + "\n")


def compat_gate_is_load_bearing() -> None:
    print("\ncompatibility gate:")

    baseline = run(sandbox_root, "scripts/check-compat.py", "--from", "0.7.4", "--to", "0.7.5")
    check(
        "0.7.4 -> 0.7.5 passes as shipped",
        baseline.returncode == 0,
        f"exit={baseline.returncode}",
    )

    # the default run covers every pair the promise covers, and passes
    default = run(sandbox_root, "scripts/check-compat.py")
    check(
        "the default run (every promised pair) passes as shipped",
        default.returncode == 0,
        f"exit={default.returncode} {default.stdout[-300:]}",
    )
    # ... while the pre-promise history it skips is a real break, so the floor is
    # what makes the default pass, not a gate that cannot fail
    history = run(sandbox_root, "scripts/check-compat.py", "--all-history")
    check(
        "--all-history still reports the pre-promise break",
        history.returncode == 1,
        f"exit={history.returncode}",
    )

    for name, mutate in NARROWINGS:
        root = sandbox()
        target = root / "schema" / "fluid-schema-0.7.5.json"
        target.write_text(json.dumps(mutate(json.loads(target.read_text())), indent=2))
        r = run(root, "scripts/check-compat.py", "--from", "0.7.4", "--to", "0.7.5")
        check(f"catches {name}", r.returncode == 1, f"exit={r.returncode}")
        shutil.rmtree(root, ignore_errors=True)

    # a waiver must silence exactly its own finding and nothing else
    root = sandbox()
    target = root / "schema" / "fluid-schema-0.7.5.json"
    original = json.loads(target.read_text())
    narrowed = _set_in(original, ["properties", "exposes", "minItems"], 2)
    target.write_text(json.dumps(narrowed, indent=2))
    waivers = root / "scripts" / "compat-waivers.txt"
    pristine = waivers.read_text()
    _add_waiver(waivers, "0.7.4->0.7.5 /properties/exposes minItems-tightened")
    pair = ("--from", "0.7.4", "--to", "0.7.5")
    r = run(root, "scripts/check-compat.py", *pair)
    check("a waiver silences its own finding", r.returncode == 0, f"exit={r.returncode} {r.stdout[-300:]}")

    # ... but not another kind of narrowing at the same pointer
    target.write_text(json.dumps(_set_in(narrowed, ["properties", "exposes", "maxItems"], 5), indent=2))
    r = run(root, "scripts/check-compat.py", *pair)
    check(
        "a waiver does NOT silence another kind at the same pointer",
        r.returncode == 1 and "maxItems tightened" in r.stdout,
        f"exit={r.returncode}",
    )

    # ... and not a narrowing elsewhere
    target.write_text(json.dumps(_set_in(narrowed, ["properties", "kind", "enum"], ["DataProduct"]), indent=2))
    r = run(root, "scripts/check-compat.py", *pair)
    check("a waiver does NOT silence an unrelated narrowing", r.returncode == 1, f"exit={r.returncode}")

    # a waiver that matches nothing is an error, for one pair and for all
    target.write_text(json.dumps(original, indent=2))
    for label, args in (("for the pair asked about", pair), ("in the default run", ())):
        r = run(root, "scripts/check-compat.py", *args)
        check(
            f"reports a stale waiver {label}",
            r.returncode == 1 and "stale waiver" in r.stderr,
            f"exit={r.returncode}",
        )
    waivers.write_text(pristine)
    _add_waiver(waivers, "0.9.0->0.9.1 /properties/exposes minItems-tightened")
    r = run(root, "scripts/check-compat.py")
    check(
        "reports a waiver for a pair that does not exist",
        r.returncode == 1 and "0.9.0->0.9.1" in r.stderr,
        f"exit={r.returncode}",
    )
    for label, line in (
        ("that names no kind", "0.7.4->0.7.5 /properties/exposes"),
        ("whose first word is not a pair of versions", "0.7.4 -> 0.7.5 /properties/exposes minItems-tightened"),
    ):
        waivers.write_text(line + "\n")
        r = run(root, "scripts/check-compat.py", *pair)
        check(f"refuses a waiver {label}", r.returncode == 2, f"exit={r.returncode}")
    shutil.rmtree(root, ignore_errors=True)

    # the empirical pass must catch a narrowing the static pass would miss:
    # a pattern that rejects a value the corpus uses, with no structural change.
    root = sandbox()
    target = root / "schema" / "fluid-schema-0.7.5.json"
    schema = json.loads(target.read_text())
    schema["properties"]["name"]["pattern"] = "^ZZZ"
    target.write_text(json.dumps(schema, indent=2))
    (root / "tests" / "0.7.4").mkdir(parents=True, exist_ok=True)
    shutil.copy(
        root / "tests" / "0.7.5" / "envelope.json", root / "tests" / "0.7.4" / "envelope.json"
    )
    r = run(root, "scripts/check-compat.py", "--from", "0.7.4", "--to", "0.7.5")
    check(
        "the empirical pass catches a previously-valid contract being rejected",
        r.returncode == 1 and "now rejected" in r.stdout,
        f"exit={r.returncode}",
    )
    shutil.rmtree(root, ignore_errors=True)


# --------------------------------------------------------------------------
# narrowings on small schemas, each with a document that proves it is one
# --------------------------------------------------------------------------


def _load_script(name: str, folder: Path = REPO / "scripts"):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), folder / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _folder(version: str) -> str:
    return _load_script("schema_versions").corpus_folder(version)


def _breaking(compat, old: Any, new: Any) -> List[str]:
    found: List[Any] = []
    compat.compare(old, new, "", found)
    return [f"{f.pointer} {f.slug}" for f in found if f.breaking]


_REFS = {"$defs": {"any": {"type": "string"}, "short": {"type": "string", "maxLength": 1}}}

# The first condition is also met by a document without `p`. The second is not.
_IF_P = {"properties": {"p": {"const": 1}}}
_IF_HAS_P = {**_IF_P, "required": ["p"]}
_NEEDS_Q = {"required": ["q"]}

# (name, old schema, new schema, a document valid under old only)
_CLOSED: Dict[str, Any] = {"properties": {"a": {}, "b": {}}, "additionalProperties": False}

SMALL_NARROWINGS: List[Tuple[str, Any, Any, Any]] = [
    ("a new allOf branch", {}, {"allOf": [{"type": "string"}]}, 1),
    ("a new if/then", {}, {"if": {"type": "string"}, "then": {"maxLength": 1}}, "ab"),
    ("a condition that applies to more documents", {"if": _IF_HAS_P, "then": _NEEDS_Q}, {"if": _IF_P, "then": _NEEDS_Q}, {}),
    ("a narrower condition with a stricter then", {"if": _IF_P, "then": _NEEDS_Q}, {"if": _IF_HAS_P, "then": {"required": ["q", "r"]}}, {"p": 1, "q": 1}),
    ("a narrower condition that leaves more to else", {"if": _IF_P, "else": _NEEDS_Q}, {"if": _IF_HAS_P, "else": _NEEDS_Q}, {}),
    (
        "a narrower condition that refers to a definition which got wider",
        {"$defs": {"x": {"maxLength": 0}}, "if": {"$ref": "#/$defs/x"}, "then": False},
        {"$defs": {"x": {"maxLength": 1}}, "if": {"$ref": "#/$defs/x", "type": "string"}, "then": False},
        "a",
    ),
    ("a new const", {}, {"const": 1}, 2),
    ("a new not", {}, {"not": {"type": "null"}}, None),
    ("new items", {"type": "array"}, {"type": "array", "items": {"type": "string"}}, [1]),
    ("a new dependentRequired", {}, {"dependentRequired": {"a": ["b"]}}, {"a": 1}),
    ("a new rule for names that a closed object breaks", _CLOSED, {**_CLOSED, "propertyNames": {"pattern": "^a"}}, {"b": 1}),
    ("a new rule for names on an open object", {}, {"propertyNames": {"pattern": "^a"}}, {"b": 1}),
    ("a $ref that points elsewhere", {**_REFS, "$ref": "#/$defs/any"}, {**_REFS, "$ref": "#/$defs/short"}, "ab"),
    ("a new property on an open object", {"type": "object"}, {"type": "object", "properties": {"a": {"type": "string"}}}, {"a": 1}),
    ("additionalProperties going from true to a schema", {"additionalProperties": True}, {"additionalProperties": {"type": "string"}}, {"a": 1}),
    ("additionalProperties going from absent to a schema", {}, {"additionalProperties": {"type": "string"}}, {"a": 1}),
    ("a definition changed under not", {"$defs": {"x": {"maxLength": 0}}, "not": {"$ref": "#/$defs/x"}}, {"$defs": {"x": {"maxLength": 1}}, "not": {"$ref": "#/$defs/x"}}, "a"),
    ("a pattern removed from a closed object", {"patternProperties": {"^a": True}, "additionalProperties": False}, {"additionalProperties": False}, {"a": 1}),
    ("a definition widened under not in an unchanged allOf", {"$defs": {"x": {"maxLength": 0}}, "allOf": [{"not": {"$ref": "#/$defs/x"}}]}, {"$defs": {"x": {"maxLength": 1}}, "allOf": [{"not": {"$ref": "#/$defs/x"}}]}, "a"),
    ("a definition widened under not in an unchanged anyOf", {"$defs": {"x": {"maxLength": 0}}, "anyOf": [{"not": {"$ref": "#/$defs/x"}}]}, {"$defs": {"x": {"maxLength": 1}}, "anyOf": [{"not": {"$ref": "#/$defs/x"}}]}, "a"),
    ("a changed oneOf", {"oneOf": [{"type": "string"}]}, {"oneOf": [{"type": "string"}, {"maxLength": 1}]}, "a"),
    ("a new unevaluatedProperties", {}, {"unevaluatedProperties": False}, {"a": 1}),
    ("a keyword the script has no rule for", {}, {"dependencies": {"a": ["b"]}}, None),
    ("a tightened multipleOf", {"multipleOf": 2}, {"multipleOf": 4}, 2),
    ("a fractional multipleOf, which validators round", {"multipleOf": 0.3}, {"multipleOf": 0.1}, 0.6),
    ("an enum value 1 replaced by true", {"enum": [1]}, {"enum": [True]}, 1),
    (
        "a change behind a reference with an encoded slash",
        {"$defs": {"a": {"$defs": {"b": {"maxLength": 0}}}}, "not": {"$ref": "#/$defs/a%2F$defs%2Fb"}},
        {"$defs": {"a": {"$defs": {"b": {"maxLength": 1}}}}, "not": {"$ref": "#/$defs/a%2F$defs%2Fb"}},
        "a",
    ),
    (
        "a change behind a $dynamicRef in a place nobody looked at",
        {"definitions": {"x": {"$dynamicRef": "#t"}}, "$defs": {"y": {"$dynamicAnchor": "t", "maxLength": 0}}, "not": {"$ref": "#/definitions/x"}},
        {"definitions": {"x": {"$dynamicRef": "#t"}}, "$defs": {"y": {"$dynamicAnchor": "t", "maxLength": 1}}, "not": {"$ref": "#/definitions/x"}},
        "a",
    ),
    (
        "another dialect",
        {"$schema": "https://json-schema.org/draft/2020-12/schema", "dependencies": {"a": ["b"]}},
        {"$schema": "http://json-schema.org/draft-07/schema#", "dependencies": {"a": ["b"]}},
        {"a": 1},
    ),
]


def small_narrowings_are_reported() -> None:
    print("\ncompatibility gate, each kind of narrowing:")
    from jsonschema import Draft202012Validator
    from jsonschema.validators import validator_for

    def valid(schema: Any, document: Any) -> bool:
        return validator_for(schema, default=Draft202012Validator)(schema).is_valid(document)

    compat = _load_script("check-compat")
    for name, old, new, document in SMALL_NARROWINGS:
        found = _breaking(compat, old, new)
        proven = valid(old, document) and (
            # 2020-12 does not read `dependencies`, so that one has no proof
            document is None and "dependencies" in new or not valid(new, document)
        )
        check(f"reports {name}", bool(found) and proven, f"findings={found} proven={proven}")

    tree = {"tree": {"properties": {n: {"$ref": "#/$defs/tree"} for n in ("left", "right")}}}
    both = {"required": ["q", "r"]}
    for name, old, new in (
        (
            "a condition that also asks for the member it tests",
            {"if": _IF_P, "then": _NEEDS_Q},
            {"if": _IF_HAS_P, "then": _NEEDS_Q},
        ),
        (
            "a narrower condition with a then that the rest already demands",
            {**both, "if": _IF_P, "then": _NEEDS_Q},
            {**both, "if": _IF_HAS_P, "then": both},
        ),
        (
            "a closed object that opens for more names, when its own names fit",
            _CLOSED,
            {"properties": _CLOSED["properties"], "propertyNames": {"type": "string", "pattern": "^[a-z]"}},
        ),
        (
            "a new member whose definition refers to itself twice and accepts everything",
            {"$defs": tree, "type": "object"},
            {"$defs": tree, "type": "object", "properties": {"root": {"$ref": "#/$defs/tree"}}},
        ),
    ):
        found = _breaking(compat, old, new)
        check(f"accepts {name}", not found, f"findings={found[:3]}")

    stable, preview = (
        json.loads((REPO / "schema" / f"fluid-schema-{v}.json").read_text()) for v in ("0.7.6", "0.7.7")
    )
    shipped = _breaking(compat, stable, preview)
    for rule in preview["$defs"]["build"]["allOf"][1:]:
        rule["if"]["required"] = ["pattern"]
    found = _breaking(compat, stable, preview)
    check("judges the build rules of 0.7.7 with narrower conditions", found == shipped, f"{len(found)} findings")

    def nested(limit: int, depth: int) -> Any:
        """Each level has three branches to compare with three others."""
        if depth == 0:
            return {"minLength": limit}
        inner = nested(limit, depth - 1)
        return {"anyOf": [{"properties": {"a": inner}, "minProperties": i} for i in range(3)]}

    found = _breaking(compat, nested(1, 8), nested(2, 8))
    check(
        "gives up on too many combinations, and says so",
        any("cannot-judge" in f for f in found),
        f"{len(found)} findings",
    )

    reference = _breaking(compat, {"$ref": "https://example.org/a"}, {"$ref": "https://example.org/a"})
    check("cannot judge a reference that is not local", bool(reference), "no finding")
    same = {"title": "a", "anyOf": [{"type": "string"}, {"enum": [[1], {"a": 1}]}], "format": "uri"}
    check(
        "ignores annotations",
        not _breaking(compat, same, {**same, "title": "b", "format": "email", "deprecated": True}),
    )


_TEXT = {"type": "string"}

# (name, listed values, new schema, the values it refuses as the report shows them)
OPENED_LISTS: List[Tuple[str, List[Any], Dict[str, Any], str]] = [
    ("a pattern that fits every value", ["gcp", "aws"], {**_TEXT, "pattern": "^[a-z]+$"}, ""),
    ("annotations beside the rule", ["gcp"], {**_TEXT, "title": "t", "format": "uri"}, ""),
    ("a pattern that refuses one value", ["gcp", "AWS"], {**_TEXT, "pattern": "^[a-z]+$"}, "AWS"),
    ("a maxLength", ["ab", "abc"], {**_TEXT, "maxLength": 2}, "abc"),
    ("a minLength", ["a", "ab"], {**_TEXT, "minLength": 2}, "a"),
    ("another type for texts", ["a", "b"], {"type": "integer"}, "a, b"),
    ("integer for numbers", [1.0, 1.5], {"type": "integer"}, "1.5"),
    ("a list of types", ["a", 2], {"type": ["string", "integer"]}, ""),
    ("a minimum that fits", [1, 2], {"minimum": 1}, ""),
    ("a minimum", [1, 2], {"minimum": 2}, "1"),
    ("a maximum that fits", [1, 2], {"maximum": 2}, ""),
    ("a maximum", [1, 2], {"maximum": 1}, "2"),
    ("an exclusiveMinimum that fits", [1, 2], {"exclusiveMinimum": 0}, ""),
    ("an exclusiveMinimum", [1, 2], {"exclusiveMinimum": 1}, "1"),
    ("an exclusiveMaximum that fits", [1, 2], {"exclusiveMaximum": 3}, ""),
    ("an exclusiveMaximum", [1, 2], {"exclusiveMaximum": 2}, "2"),
    ("an escaped dollar", ["a$"], {"pattern": r"^a\$"}, ""),
    ("a dollar in a class", ["a$"], {"pattern": "^a[$]$"}, ""),
    ("a pattern that repeats a group", ["a-b"], {"pattern": "^([a-z]+-?)+$"}, ""),
    # Python accepts these two. ECMA-262, the dialect of JSON Schema, does not.
    ("a pattern, for a line break at the end", ["a\n"], {"pattern": "^a$"}, "a\n"),
    ("a pattern, for a letter outside ASCII", ["é"], {"pattern": r"^\w$"}, "é"),
]

# (name, listed values, new schema, the breaking kinds, as they were before lists were tried)
UNTRIED_LISTS: List[Tuple[str, List[Any], Dict[str, Any], List[str]]] = [
    ("multipleOf", [2, 4], {"multipleOf": 2}, ["multipleOf-tightened"]),
    ("anyOf", ["a"], {**_TEXT, "anyOf": [{"maxLength": 0}]}, ["type-constraint-added", "anyOf-added"]),
    ("true in the list", ["a", True], _TEXT, ["type-constraint-added"]),
    ("null in the list", ["a", None], _TEXT, ["type-constraint-added"]),
    ("an object in the list", [{"a": 1}], _TEXT, ["type-constraint-added"]),
    ("a list in the list", [["a"]], _TEXT, ["type-constraint-added"]),
    ("a pattern that does not compile", ["a"], {"pattern": "("}, ["pattern-added"]),
    ("a pattern that is no text", ["a"], {"pattern": 5}, ["pattern-added"]),
    ("a pattern with a number too large", ["a"], {"pattern": "a{99999999999}"}, ["pattern-added"]),
    ("a type that is no type", ["a"], {"type": 5}, ["type-constraint-added"]),
] + [
    # Python accepts the value in each of these. ECMA-262, the dialect of JSON
    # Schema, does not have the pattern, or text_rules.py does not read it.
    (f"the pattern {pattern}", [value], {"pattern": pattern}, ["pattern-added"])
    for pattern, value in (
        ("(?i)^a$", "A"), (r"^a\Z", "a"), ("^a{,3}$", "aaa"), ("^[]a]$", "a"), ("^[^]a]$", "b"), ("^a++$", "aaa"),
        ("^a{2}+$", "aa"), (r"^\U00000061$", "a"), (r"^\N{DIGIT ONE}$", "1"), (r"^[^\a]$", "a"), (r"^(?!(a)?\1b)", "b"),
        (r"^\-$", "-"), ("^[[:alpha:]]+$", "a]"), ("^(?>a)$", "a"), ("^(?P<n>a)$", "a"), ("^(a)(?(1)b)$", "ab"),
        (r"^(a)\1$", "aa"), (r"^a\b", "a"), ("^a*?*$", "a"), ("^a(?!b)", "a"), ("^a(?<=a)$", "a"),
    )
]

_LISTED_TEXTS = ["", "a", "b", "A", "ab", "abc", "aaaa", "1", "x1", "a$", "a b", "a-b"]
_LISTED_NUMBERS: List[Any] = [-2, -1, 0, 1, 2, 3, 7, -0.5, 0.5, 1.0, 2.5]
_LISTED_PATTERNS = ["^a", "b$", "^[a-z]*$", "1", "^x", r"a\$", "[$]", "^a(?![\\s\\S])"]


def _random_rule(rng: random.Random) -> Dict[str, Any]:
    """One to three of the keywords a list can be opened to."""
    bound = lambda: rng.choice([-1, 0, 0.5, 1, 2, 3])
    choices: Dict[str, Callable[[], Any]] = {
        "type": lambda: rng.choice(["string", "integer", "number", "null", ["string", "integer"]]),
        "pattern": lambda: rng.choice(_LISTED_PATTERNS),
        "minLength": lambda: rng.randint(0, 3),
        "maxLength": lambda: rng.randint(0, 4),
        "minimum": bound,
        "maximum": bound,
        "exclusiveMinimum": bound,
        "exclusiveMaximum": bound,
    }
    return {kw: choices[kw]() for kw in rng.sample(sorted(choices), rng.randint(1, 3))}


def opened_lists_are_judged_by_value() -> None:
    print("\ncompatibility gate, a closed list that was opened:")
    from jsonschema import Draft202012Validator

    compat = _load_script("check-compat")

    def findings(old: Any, new: Any) -> List[Tuple[str, str, bool]]:
        found: List[Any] = []
        compat.compare(old, new, "", found)
        return [(f.slug, f.detail, f.breaking) for f in found]

    for name, values, new, refused in OPENED_LISTS:
        found = findings({"enum": values}, new)
        if refused:
            expected = [("enum-values-removed", refused, True)]
        else:
            expected = [("enum-opened", f"all {len(values)} values still fit", False)]
        check(f"tries the values: {name}", found == expected, f"findings={found}")

    found = findings({"const": "a"}, {**_TEXT, "pattern": "^a$"})
    check("tries the value of a const", found == [("enum-opened", "all 1 values still fit", False)], f"findings={found}")

    for name, values, new, kinds in UNTRIED_LISTS:
        found = [slug for slug, _, breaking in findings({"enum": values}, new) if breaking]
        check(f"does not try the values with {name}", found == kinds, f"findings={found}")

    # A branch is a new schema too: the list is tried against it.
    found = findings({"enum": ["a"]}, {"anyOf": [{"maxLength": 1}]})
    check("tries the values against a branch", not any(b for _, _, b in found), f"findings={found}")

    # Nothing was breaking here before, and nothing is said now.
    found = findings({**_TEXT, "enum": ["a"]}, _TEXT)
    check("says nothing new where a list is only removed", not found, f"findings={found}")

    rng = random.Random(SOUNDNESS_SEED)
    wrong, fitting = "", 0
    for number in range(SOUNDNESS_PAIRS):
        pool = rng.choice([_LISTED_TEXTS, _LISTED_NUMBERS, _LISTED_TEXTS + _LISTED_NUMBERS])
        values = rng.sample(pool, rng.randint(1, 4))
        new = _random_rule(rng)
        validator = Draft202012Validator(new)
        fits = all(validator.is_valid(v) for v in values)
        fitting += fits
        if fits == any(breaking for _, _, breaking in findings({"enum": values}, new)):
            wrong = f"seed={SOUNDNESS_SEED} pair={number} values={json.dumps(values)} new={json.dumps(new)}"
            break
    check(f"is exact on {SOUNDNESS_PAIRS} random lists (seed {SOUNDNESS_SEED})", not wrong, wrong)
    check(f"finds some of them fitting ({fitting})", fitting > SOUNDNESS_PAIRS // 20, f"fitting={fitting}")


def _like(pattern: str, **more: Any) -> Dict[str, Any]:
    return {**_TEXT, "pattern": pattern, **more}


_ONE_LINE = {"not": {"pattern": "[\n\r]"}}

# (name, old rule, new rule, a shortest text that is refused now, or None)
TEXT_RULES: List[Tuple[str, Any, Any, Optional[str]]] = [
    ("a pattern that takes more", _like("^[a-z]+$"), _like("^[a-z0-9]+$"), None),
    ("a pattern that takes less", _like("^[a-z0-9]+$"), _like("^[a-z]+$"), "0"),
    ("the end of a text, written in another way", _like("^a$"), _like(r"^a(?![\s\S])"), None),
    ("line breaks refused, where the pattern ends before one", _like("^a$"), _like("^a$", **_ONE_LINE), None),
    ("line breaks refused, where the pattern has no end", _like("^a"), _like("^a", **_ONE_LINE), "a\n"),
    ("digits, written in another way", _like(r"^\d+$"), _like("^[0-9]+$"), None),
    ("a dot, which takes no line break", _like("^.$"), _like("^[^\n]$"), None),
    ("a dot, which takes no carriage return either", _like("^[^\n]$"), _like("^.$"), "\r"),
    ("a pattern that may match anywhere", _like("^b"), _like("b"), None),
    ("a pattern that must match at the start", _like("b"), _like("^b"), "!b"),
    ("a look-ahead, written out", _like("^(?=[a-z]*[0-9])[a-z0-9]{2,}$"), _like("^([0-9][a-z0-9]|[a-z]+[0-9])[a-z0-9]*$"), None),
    ("a look-ahead, written out badly", _like("^(?=[a-z]*[0-9])[a-z0-9]{2,}$"), _like("^[0-9][a-z0-9]+$"), "a0"),
    ("a look-ahead that begins in the middle", _like("(^|_)(?=[a-z]*[0-9])[a-z0-9]{2}(_|$)"), _like("[0-9]"), None),
    ("more than the first letter, as a length", _like("^P(?!$)([0-9]+D)?$"), _like("^P([0-9]+D)?$", minLength=2), None),
    ("a list or a pattern", {"anyOf": [{"enum": ["dbt"]}, _like("^dbt-[a-z]+$")]}, _like("^[a-z][a-z-]*$"), None),
    ("a list or a pattern, one of which breaks", {"anyOf": [{"enum": ["d b"]}, _like("^x$")]}, _like("^[a-z]+$"), "d b"),
    ("a length that grew", {**_TEXT, "minLength": 1}, {**_TEXT, "minLength": 2}, "!"),
    ("an exclusion that got smaller", {**_TEXT, "not": {"pattern": "a"}}, {**_TEXT, "not": {"pattern": "aa"}}, None),
    ("an exclusion that grew", {**_TEXT, "not": {"pattern": "aa"}}, {**_TEXT, "not": {"pattern": "a"}}, "a"),
    ("branches that exclude each other", {"enum": ["a", "b"]}, {"oneOf": [_like("^[ab]$"), _like("^c")]}, None),
    ("branches that overlap", {"enum": ["a", "b"]}, {"oneOf": [_like("^[ab]$"), _like("^b")]}, "b"),
    ("a condition", {"enum": ["ax", "b"]}, {"if": _like("^a"), "then": {"minLength": 2}, "else": {"maxLength": 1}}, None),
    ("a condition that one breaks", {"enum": ["a", "b"]}, {"if": _like("^a"), "then": {"minLength": 2}}, "a"),
    ("a reference", {"enum": ["a"]}, {**_TEXT, "$ref": "#/$defs/s", "$defs": {"s": _like("^a")}}, None),
    ("a rule for something else", {"enum": ["a"]}, {**_TEXT, "minItems": 1, "minimum": 5, "required": ["x"]}, None),
    ("capital and small letters", _like("(?i)^ab$"), _like("^[ABab]{2}$"), None),
    ("the other letters that Python takes for i", _like("(?i)^i$"), _like("^[Ii]$"), "\u0130"),
    ("the other white space of Python beside (?i)", _like(r"(?i)^a\s*$"), _like("^[Aa][ \t\n\v\f\r]*$"), "A\x1c"),
    ("a pattern, where something else than a text was valid too", {"pattern": "^a"}, {"pattern": "^[ab]"}, None),
    ("the same, when it takes less", {"pattern": "^[ab]"}, {"pattern": "^a"}, "b"),
    ("a length, where something else was valid too", {"pattern": "^aa"}, {"pattern": "^aa", "minLength": 2}, None),
    ("names of members", {"propertyNames": {"pattern": "^a$"}}, {"propertyNames": _like("^[a-z]$")}, None),
]


def _random_pattern(rng: random.Random, depth: int = 2) -> str:
    """A pattern that Python and ECMA-262 read the same way, for printable ASCII."""
    if depth == 0 or rng.random() < 0.4:
        return rng.choice(["a", "b", "1", "-", "[ab]", "[^a]", "[a-c1]", "[^b-]", r"\d", r"\w", ".", r"\-"[1:], r"\."])
    kind = rng.randrange(6)
    if kind == 0:
        return "".join(_random_pattern(rng, depth - 1) for _ in range(rng.randint(2, 3)))
    if kind == 1:
        return f"({_random_pattern(rng, depth - 1)}|{_random_pattern(rng, depth - 1)})"
    if kind == 2:
        return f"(?:{_random_pattern(rng, depth - 1)}){rng.choice(['*', '+', '?', '{2}', '{1,}', '{0,2}', '*?', '+?'])}"
    if kind == 3:
        return f"(?={_random_pattern(rng, depth - 1)}){_random_pattern(rng, depth - 1)}"
    if kind == 4:
        return f"(^|{_random_pattern(rng, depth - 1)}){_random_pattern(rng, depth - 1)}"
    return rng.choice(["^", ""]) + _random_pattern(rng, depth - 1) + rng.choice(["$", "", r"(?![\s\S])", "(?!$)"])


def _random_text_rule(rng: random.Random, depth: int = 2) -> Dict[str, Any]:
    if depth == 0 or rng.random() < 0.5:
        return rng.choice([
            lambda: {"pattern": _random_pattern(rng)},
            lambda: {"enum": rng.sample(_SHORT_TEXTS, 3)},
            lambda: {rng.choice(["minLength", "maxLength"]): rng.randint(0, 3)},
        ])()
    kind = rng.choice(["not", "allOf", "anyOf", "oneOf", "if"])
    below = [_random_text_rule(rng, depth - 1) for _ in range(3)]
    if kind == "not":
        return {"not": below[0]}
    if kind == "if":
        return {"if": below[0], "then": below[1], "else": below[2]}
    return {kind: below[: rng.randint(1, 3)]}


_SHORT_TEXTS = ["".join(t) for n in range(4) for t in itertools.product("ab1-", repeat=n)]


def rules_for_texts_are_compared_as_a_whole() -> None:
    print("\ncompatibility gate, rules for a text:")
    from jsonschema import Draft202012Validator

    compat = _load_script("check-compat")
    rules = _load_script("text_rules")

    for name, old, new, refused in TEXT_RULES:
        found: List[Any] = []
        compat.compare(old, new, "", found)
        breaking = [f for f in found if f.breaking]
        if refused is None:
            check(f"accepts {name}", not breaking, f"findings={[(f.slug, f.detail) for f in breaking]}")
        else:
            check(f"refuses {name}", any(refused in f.detail or repr(refused) in f.detail for f in breaking),
                  f"findings={[(f.slug, f.detail) for f in found]}")

    nowhere = lambda ref: None
    twice = {"$defs": {str(n): {"allOf": [{"$ref": f"#/$defs/{n + 1}"}] * 2} for n in range(30)}}
    twice["$defs"]["30"] = {}
    ahead = "^" + "".join(f"(?=.*{c})" for c in "abcdefgh") + ".*$"
    for name, old, new in (
        ("a pattern with too many places", {}, _like("^((((a{9}){9}){9}){9}){9}$")),
        ("a number that is too large", {}, _like("^a{" + "9" * 5000 + "}$")),
        ("a pattern with 2000 groups in each other", {}, _like("(" * 2000 + "a" + ")" * 2000)),
        ("eight look-aheads at once", _like(ahead), _like(ahead)),
        ("30 definitions that each refer to the next one twice", {}, {"$ref": "#/$defs/0"}),
        ("a rule that refers nowhere", {}, {"$ref": "#/x"}),
        ("a rule in another dialect", {}, {"$schema": "http://json-schema.org/draft-04/schema#", "maxLength": 1}),
        ("a repeated condition", _like("^a$"), _like("^{1}a")),
        ("a repeated look-ahead", _like("^a$"), _like("(?=a){1}a")),
        ("(?i) in the new rule", _like("^a$"), _like("(?i)^a$")),
        ("(?i) beside a letter outside ASCII", _like("(?i)^\u00e9$"), _like("^\u00e9$")),
        ("(?i) beside a short name for digits", _like(r"(?i)^\d$"), _like("^[0-9]$")),
        ("(?i) beside a class that excludes", _like("(?i)^[^a]$"), _like("^[^a]$")),
        ("(?i) beside a dot", _like("(?i)^.$"), _like("^.$")),
    ):
        begin = time.monotonic()
        try:
            answer = repr(rules.refused_text(old, new, nowhere, lambda ref: twice["$defs"].get(ref[len("#/$defs/"):])))
        except rules.Unknown:
            answer = "unknown"
        took = time.monotonic() - begin
        check(f"does not guess about {name}", answer == "unknown" and took < 60, f"answer={answer} after {took:.0f} s")

    rng = random.Random(SOUNDNESS_SEED)
    wrong, hits = "", 0
    for _ in range(1500):
        pattern = _random_pattern(rng, 3)
        for text in rng.sample(_SHORT_TEXTS, 8) + ["".join(rng.choices("ab1-c .", k=rng.randint(4, 7)))]:
            expected = bool(re.search(pattern, text))
            hits += expected
            if rules.matches(pattern, text) != expected:
                wrong = f"pattern={pattern!r} text={text!r} python={expected}"
    check("reads 1500 random patterns as Python does, for printable ASCII", not wrong and hits > 1000, wrong or f"{hits} matches")

    wrong, fits = "", 0
    for number in range(400):
        old, new = ({"type": "string", **_random_text_rule(rng)} for _ in range(2))
        refused = rules.refused_text(old, new, nowhere, nowhere)
        before, after = Draft202012Validator(old), Draft202012Validator(new)
        if refused is None:
            fits += 1
            shown = [t for t in _SHORT_TEXTS if before.is_valid(t) and not after.is_valid(t)]
        else:
            shorter = [t for t in _SHORT_TEXTS if len(t) < len(refused) and before.is_valid(t) and not after.is_valid(t)]
            printable = refused.isascii() and refused.isprintable()
            shown = shorter or ([refused] if printable and not (before.is_valid(refused) and not after.is_valid(refused)) else [])
        if shown:
            wrong = f"pair={number} answer={refused!r} but {shown[0]!r}\n        old={json.dumps(old)}\n        new={json.dumps(new)}"
            break
    check("is right for 400 random pairs of rules", not wrong, wrong)
    check(f"finds some of them fitting ({fits})", 20 < fits < 380, f"fits={fits}")


def versions_are_read_or_refused() -> None:
    print("\nschema file names:")

    versions = _load_script("schema_versions")
    ordered = ["0.7.7", "0.8.0-preview.2", "0.8.0-preview.10", "0.8.0", "0.8.1"]
    got = sorted(reversed(ordered), key=versions.version_key)
    check("orders numbered previews by number, before their stable version", got == ordered, f"got={got}")
    for bad in ("0.8", "0.8-preview.1", "0.8.0-preview.0", "0.8.0-preview.01", "0.8.0preview1", "0.8.0-beta.1", "0.8.0-rc.1", "0.07.1", "next"):
        try:
            versions.versions_in([f"fluid-schema-{bad}.json"], "here")
            check(f"refuses the name fluid-schema-{bad}.json", False)
        except ValueError:
            check(f"refuses the name fluid-schema-{bad}.json", True)
    places = {version: versions.schema_path(version) for version in ("0.7.7", "0.7.10", "0.8.0-preview.1", "0.8.0", "1.0.0")}
    check(
        "from 0.8 on, the schema of a version is in its folder",
        places == {
            "0.7.7": "schema/fluid-schema-0.7.7.json",
            "0.7.10": "schema/fluid-schema-0.7.10.json",
            "0.8.0-preview.1": "schema/0.8.0-preview.1/fluid-schema-0.8.0-preview.1.json",
            "0.8.0": "schema/0.8.0/fluid-schema-0.8.0.json",
            "1.0.0": "schema/1.0.0/fluid-schema-1.0.0.json",
        },
        f"{places}",
    )
    listed = ["0.7.5", "0.7.6", "0.7.7", "0.8.0-preview.1", "0.8.0-preview.2", "0.8.0", "0.8.1"]
    pairs = [f"{old}->{new}" for old, new in versions.pairs_to_compare(listed, {"0.7.7"})]
    check(
        "compares each version with the last stable one before it",
        pairs == [
            "0.7.5->0.7.6", "0.7.6->0.7.7", "0.7.6->0.8.0-preview.1", "0.7.6->0.8.0-preview.2",
            "0.7.6->0.8.0", "0.8.0->0.8.1",
        ],
        f"pairs={pairs}",
    )

    for label, preview in (("a preview that is no schema", {"0.7.70"}), ("previews only", set(listed))):
        try:
            versions.pairs_to_compare(listed, preview)
            refused = False
        except ValueError:
            refused = True
        check(f"chooses no base when the record has {label}", refused)

    def numbered(root: Path, version: str, **exposes: int) -> None:
        """A copy of 0.7.6 under a new name, which a contract can name in fluidVersion."""
        schema = json.loads((root / "schema" / "fluid-schema-0.7.6.json").read_text())
        member = schema["properties"]["fluidVersion"]
        member["enum"].append(version)
        del member["pattern"]
        schema["properties"]["exposes"].update(exposes)
        (root / "schema" / version).mkdir(exist_ok=True)
        (root / versions.schema_path(version)).write_text(json.dumps(schema))

    root = sandbox()
    with_an_old_preview(root)
    numbered(root, "0.9.0-preview.1")
    r = run(root, "scripts/check-compat.py")
    check(
        "a numbered preview that is a copy of 0.7.6 passes, and 0.7.7 is not its base",
        r.returncode == 0 and "0.7.6->0.9.0-preview.1: compatible" in r.stdout and "0.7.7->0.9.0" not in r.stdout,
        f"exit={r.returncode} {r.stdout[-300:]} {r.stderr[-300:]}",
    )
    numbered(root, "0.9.0-preview.2", maxItems=50)
    r = run(root, "scripts/check-compat.py")
    check(
        "a numbered preview that breaks something is compared with 0.7.6",
        r.returncode == 1 and "0.7.6->0.9.0-preview.2: BREAKS" in r.stdout,
        f"exit={r.returncode} {r.stdout[-300:]} {r.stderr[-300:]}",
    )
    offered = re.findall(r"as a waiver: (.+)", r.stdout)
    waivers = root / "scripts" / "compat-waivers.txt"
    recorded = waivers.read_text()
    _add_waiver(waivers, offered[0] if offered else "")
    r = run(root, "scripts/check-compat.py")
    check("the waiver line that the report offers counts for a numbered preview", r.returncode == 0 and offered[0].startswith("0.7.6->0.9.0 "), f"exit={r.returncode} {r.stderr[-300:]}")
    waivers.write_text(recorded)
    _add_waiver(waivers, offered[0].replace("0.9.0 ", "0.9.0-preview.2 ", 1))
    r = run(root, "scripts/check-compat.py")
    check("a waiver does not name a single preview", r.returncode == 2 and "all its previews" in r.stderr, f"exit={r.returncode} {r.stderr[-300:]}")
    waivers.write_text(recorded)
    # A published stable version cannot change any more, so its waiver needs no SHA-256.
    numbered(root, "0.9.0", maxItems=50)
    _add_waiver(waivers, offered[0].split(" sha256:")[0])
    r = run(root, "scripts/check-compat.py", "--from", "0.7.6", "--to", "0.9.0")
    check("a waiver without a SHA-256 counts for a stable version in its folder", r.returncode == 0 and "1 waived" in r.stdout, f"exit={r.returncode} {r.stdout[-300:]} {r.stderr[-300:]}")
    shutil.rmtree(root / "schema" / "0.9.0")
    waivers.write_text(recorded)
    (root / versions.schema_path("0.9.0-preview.2")).unlink()
    numbered(root, "0.9.0-preview.2")

    record = root / "scripts" / "schema-versions.json"
    pristine = record.read_text()
    for label, text in (("that is not JSON", "{"), ("with a preview that is no version", '{"preview": ["0.7"]}')):
        record.write_text(text)
        r = run(root, "scripts/check-compat.py")
        check(f"check-compat refuses a record {label}", r.returncode == 2, f"exit={r.returncode} {r.stderr[-200:]}")
    record.write_text(pristine)

    # the drift check and both generators read a numbered preview that is published here
    for name in ("generate-schema-diffs.py", "generate-docs.py"):
        shutil.copy(REPO / name, root / name)
    release, manager = _fake_release(root)
    drift_args = ("--source-dir", str(release), "--schema-manager", str(manager))
    manager.write_text(manager.read_text().replace('"0.7.7"', '"0.7.7", "0.9.0-preview.1"'))
    here = versions.schema_path("0.9.0-preview.1")
    name = here.rsplit("/", 1)[1]
    shutil.copy(root / here, release / name)
    r = run(root, "scripts/check-schema-drift.py", *drift_args)
    check("the drift check refuses a numbered preview that is not published here", r.returncode == 1 and "published here first" in r.stderr, f"exit={r.returncode} {r.stderr[-300:]}")
    edit_json(root / "scripts" / "published.json", lambda doc: doc["versions"].update({"0.9.0-preview.1": {here: "0" * 64}}) or doc)
    r = run(root, "scripts/check-schema-drift.py", *drift_args)
    check(
        "the drift check takes a copy of a published preview, and does not call it the latest stable",
        r.returncode == 0 and "0.9.0-preview.1  a copy of what is published here" in r.stdout,
        f"exit={r.returncode} {r.stderr[-300:]}",
    )
    before = record.read_text()
    edit_json(record, lambda doc: {**doc, "latestStable": "0.9.0"})
    edit_json(root / "scripts" / "published.json", lambda doc: doc["versions"].update({"0.9.0": {}}) or doc)
    r = run(root, "scripts/check-schema-drift.py", *drift_args)
    check("the drift check waits for a copy of a stable version that is published here first", r.returncode == 0, f"exit={r.returncode} {r.stderr[-300:]}")
    record.write_text(before)
    edit_json(root / "scripts" / "published.json", lambda doc: doc["versions"].pop("0.9.0") and None or doc)
    (release / name).write_text((release / name).read_text() + " ")
    r = run(root, "scripts/check-schema-drift.py", *drift_args)
    check("the drift check refuses a copy with another text", r.returncode == 1 and "copy that one again" in r.stderr, f"exit={r.returncode} {r.stderr[-300:]}")
    drift = _load_script("check-schema-drift")
    check(
        "the drift check reads a numbered preview as a preview version",
        drift.parse_preview('PREVIEW_VERSIONS = frozenset({"0.9.0-preview.1"})') == {"0.9.0-preview.1"},
    )
    r = run(root, "generate-schema-diffs.py")
    index = (root / "schema-diffs" / "README.md")
    check(
        "the schema diff generator compares each numbered preview with 0.7.6",
        r.returncode == 0
        and all(f"(diff-0.7.6-to-0.9.0-preview.{n}.md)" in index.read_text() for n in (1, 2))
        and "diff-0.7.7-to" not in index.read_text(),
        f"exit={r.returncode} {r.stderr[-300:]}",
    )
    (root / "schema-diffs" / "diff-0.7.7-to-0.9.0-preview.1.md").write_text("written before the base changed")
    r = run(root, "generate-schema-diffs.py", "--check")
    check(
        "the schema diff generator names a diff that it does not write any more",
        r.returncode == 1 and "diff-0.7.7-to-0.9.0-preview.1.md" in r.stdout,
        f"exit={r.returncode} {r.stdout[-200:]}",
    )
    r = run(root, "generate-docs.py", "--print-latest-stable")
    check(
        "the docs generator does not call a numbered preview the latest stable",
        r.returncode == 0 and r.stdout.strip() == "0.7.6",
        f"exit={r.returncode} {r.stderr[-300:]}",
    )
    docs = _load_script("generate-docs", REPO)
    pages = docs.page_versions({"synced": ["0.9.0"], "frozen": {"specs/0.9.0-preview.1/fluid-spec.html": ""}})
    check("the docs generator reads the page of a numbered preview", pages[-2:] == ["0.9.0-preview.1", "0.9.0"], f"pages={pages}")
    shutil.rmtree(release, ignore_errors=True)

    # ... and each refuses a name it cannot read
    edit_json(record, lambda doc: doc["synced"].append("0.8") or doc)
    r = run(root, "generate-docs.py", "--print-latest-stable")
    check("the docs generator refuses the version 0.8", r.returncode != 0 and "0.8" in r.stderr, f"exit={r.returncode}")
    record.write_text(pristine)
    release, manager = _fake_release(root)
    drift_args = ("--source-dir", str(release), "--schema-manager", str(manager))
    shutil.copy(release / "fluid-schema-0.7.7.json", release / "fluid-schema-0.8.json")
    r = run(root, "scripts/check-schema-drift.py", *drift_args)
    check("the drift check refuses the name of 0.8 in a release", r.returncode == 2, f"exit={r.returncode} {r.stderr[-200:]}")
    shutil.copy(root / "schema" / "fluid-schema-0.7.7.json", root / "schema" / "fluid-schema-next.json")
    r = run(root, "scripts/check-compat.py")
    check("check-compat refuses a name it cannot read", r.returncode == 2, f"exit={r.returncode} {r.stderr[-200:]}")
    r = run(root, "generate-schema-diffs.py", "--check")
    check(
        "the schema diff generator refuses a name it cannot read",
        r.returncode != 0 and "fluid-schema-next.json" in r.stderr,
        f"exit={r.returncode}",
    )
    shutil.rmtree(release, ignore_errors=True)
    shutil.rmtree(root, ignore_errors=True)


# --------------------------------------------------------------------------
# the source of the version in work
# --------------------------------------------------------------------------


def _source_edit(name: str, mutate: Callable[[Any], Any]) -> Callable[[Path], None]:
    """An edit of one source file, given its parsed contents."""
    return lambda source: edit_json(source / name, lambda doc: mutate(doc) or doc)


def _source_text(name: str, old: str, new: str) -> Callable[[Path], None]:
    """An edit of one source file as text, for what a parser would not keep."""

    def apply(source: Path) -> None:
        text = (source / name).read_text()
        assert old in text, f"{name} has no {old!r}"
        (source / name).write_text(text.replace(old, new, 1))

    return apply


def _definitions(extra: Dict[str, Any]) -> Callable[[Path], None]:
    return _source_edit("common.json", lambda d: d["$defs"].update(extra))


def _source_mistakes() -> List[Tuple[str, Callable[[Path], None], List[str]]]:
    """(name, edit of source/core, words the message must hold)."""
    table: List[Tuple[str, Callable[[Path], None], List[str]]] = [
        ("a file that is not JSON", lambda s: (s / "common.json").write_text("{"), ["common.json", "JSON"]),
        ("NaN", _source_text("contract.json", '"examples": [', '"examples": [NaN, '), ["contract.json", "NaN is not JSON"]),
        ("Infinity", _source_text("contract.json", '"examples": [', '"examples": [-Infinity, '), ["contract.json", "-Infinity is not JSON"]),
        ("a key twice", _source_text("common.json", "{", '{"$comment": "once more",'), ["common.json", "$comment", "twice"]),
        ("no contract.json", lambda s: (s / "contract.json").unlink(), ["contract.json", "not found"]),
        ("a contract that is no object", lambda s: (s / "contract.json").write_text("[]"), ["contract.json", "object"]),
        ("$defs in the contract", _source_edit("contract.json", lambda d: d.update({"$defs": {}})), ["contract.json", "$defs"]),
        ("another address", _source_edit("contract.json", lambda d: d.update({"$id": "https://example.com/fluid-schema-0.8.0.json"})), ["contract.json", "$id"]),
        ("an address with another ending", _source_edit("contract.json", lambda d: d.update({"$id": d["$id"].replace(".json", ".yaml")})), ["contract.json", "$id"]),
        ("an address with no version", _source_edit("contract.json", lambda d: d.update({"$id": d["$id"].replace("0.8.0", "0.8")})), ["contract.json", "$id"]),
        ("a third key", _source_edit("common.json", lambda d: d.update({"title": "x"})), ["common.json", "exactly two keys"]),
        ("no $comment", _source_edit("common.json", lambda d: d.pop("$comment") and None), ["common.json", "exactly two keys"]),
        ("a $comment that is no text", _source_edit("common.json", lambda d: d.update({"$comment": 1})), ["common.json", "exactly two keys"]),
        ("$defs that is empty", _source_edit("common.json", lambda d: d.update({"$defs": {}})), ["common.json", "exactly two keys"]),
        (
            "one definition in two files",
            lambda s: _source_edit("packaging.json", lambda d: d["$defs"].update(json.loads((s / "common.json").read_text())["$defs"]))(s),
            ["common.json", "packaging.json", "is also in"],
        ),
        ("a $ref of another form", _source_edit("contract.json", lambda d: d["properties"].update({"x": {"$ref": "common.json#/$defs/labels"}})), ["contract.json", "/properties/x", "$ref must be written"]),
        ("a $ref into a definition", _definitions({"labels": {"$ref": "#/$defs/labels/type"}}), ["common.json", "'labels'", "$ref must be written"]),
        ("a $ref to nothing in the contract", _source_edit("contract.json", lambda d: d["properties"].update({"x": {"$ref": "#/$defs/noSuch"}})), ["contract.json", "noSuch"]),
        ("a $ref to nothing in a definition", _definitions({"labels": {"items": {"$ref": "#/$defs/noSuch"}}}), ["common.json", "'labels'", "noSuch"]),
        ("a definition that nothing uses", _definitions({"orphan": {}}), ["does not reach", "common.json", "orphan"]),
        (
            "two definitions that only use each other",
            _definitions({"orphan": {"$ref": "#/$defs/other"}, "other": {"$ref": "#/$defs/orphan"}}),
            ["does not reach", "common.json", "'orphan'", "'other'"],
        ),
    ]
    line = {"$ref": "#/$defs/oneLine"}
    for what, pattern in (
        ("a look-ahead", "^(?=a)a"), ("a group without a number", "(?:a|b)"), ("a flag", "(?i)a"), ("a short name for digits", r"^\d"),
        ("a dot", "^a."), ("a repeated group", "^(a+)+"), ("a second repetition", "^a++"),
    ):
        table.append((f"a pattern with {what}", _definitions({"identifier": {**line, "pattern": pattern}}), ["common.json", "identifier", repr(pattern), "every language"]))
    table += [
        ("patterns for names", _definitions({"labels": {"patternProperties": {"^a$": {}}}}), ["common.json", "labels", "patternProperties"]),
        ("a pattern with an end and no rule for line breaks", _definitions({"identifier": {"type": "string", "pattern": "^a$"}}), ["common.json", "identifier", "oneLine"]),
        ("the same behind a class with a bracket", _definitions({"identifier": {"type": "string", "pattern": r"^[a\]]$"}}), ["common.json", "identifier", "oneLine"]),
        ("a keyword that does not exist", _definitions({"labels": {"requird": ["a"]}}), ["common.json", "labels", "requird"]),
        ("a default for a member that is required", _definitions({"labels": {"required": ["a"], "properties": {"a": {"default": 1}}}}), ["common.json", "labels", "'a' is required", "says nothing"]),
        ("a condition that does not require what it tests", _definitions({"labels": {"if": {"properties": {"a": {"const": 1}}}, "then": {"required": ["b"]}}}), ["common.json", "labels", "'a'", "does not require"]),
        ("a condition that refers to a definition", _definitions({"labels": {"if": {"allOf": [{"$ref": "#/$defs/tags"}]}, "then": False}}), ["common.json", "labels", "if/allOf/0 refers to"]),
        ("the same in a branch of a condition", _definitions({"labels": {"if": {"anyOf": [{"required": ["a"]}, {"properties": {"b": {"const": 1}}}]}, "then": False}}), ["common.json", "labels", "'b'", "does not require"]),
    ]
    for keyword in ("$id", "$schema", "$anchor", "$dynamicAnchor", "$dynamicRef", "$defs"):
        table.append((
            f"{keyword} in a definition",
            _definitions({"labels": {keyword: {} if keyword == "$defs" else "x"}}),
            ["common.json", "'labels'", f"{keyword} is only allowed"],
        ))
        table.append((
            f"{keyword} below the top of the contract",
            _source_edit("contract.json", lambda d, k=keyword: d["properties"].update({"x": {"allOf": [{k: {} if k == "$defs" else "x"}]}})),
            ["contract.json", "/properties/x/allOf/0", f"{keyword} is only allowed"],
        ))
    return table


def source_gate_is_load_bearing() -> None:
    print("\nsource of the version in work:")

    root = sandbox()
    source = root / "source" / "core"
    pristine = {p.name: p.read_bytes() for p in source.glob("*.json")}

    def restore() -> None:
        for path in source.glob("*.json"):
            path.unlink()
        for name, data in pristine.items():
            (source / name).write_bytes(data)

    def build(*args: str) -> subprocess.CompletedProcess:
        return run(root, "scripts/build_schema.py", *args)

    def refused(name: str, edit: Callable[[Path], None], words: List[str]) -> None:
        edit(source)
        r = build()
        check(
            f"refuses {name}",
            r.returncode == 1 and "Traceback" not in r.stderr and all(w in r.stderr for w in words),
            f"exit={r.returncode} {r.stderr[-300:]}",
        )
        restore()

    baseline = build()
    check("builds the source as shipped", baseline.returncode == 0, f"exit={baseline.returncode} {baseline.stderr[-300:]}")
    work = baseline.stdout.split(":")[0]

    for name, edit, words in _source_mistakes():
        refused(name, edit, words)

    refused(
        "an example that is not valid",
        _source_edit("contract.json", lambda d: d["examples"][0].pop("id") and None),
        ["contract.json", "the example at /", "'id'"],
    )
    refused(
        "an example that breaks the rule it stands at",
        _source_edit("binding.json", lambda d: d["$defs"]["binding"]["properties"]["platform"]["examples"].append("two words")),
        ["binding.json", "the example at /$defs/binding/properties/platform", "two words"],
    )
    refused(
        "a default that breaks the rule it stands at",
        _source_edit("builds.json", lambda d: d["$defs"]["build"]["properties"]["engine"].update({"default": 5})),
        ["builds.json", "the default at /$defs/build/properties/engine"],
    )
    refused(
        "a definition that refers to itself without end",
        _source_edit("exposes.json", lambda d: d["$defs"]["expose"].update({"allOf": [{"$ref": "#/$defs/expose"}]})),
        ["contract.json", "the example at /", "without end"],
    )
    refused("a schema that is no JSON Schema", _definitions({"labels": {"type": "strng"}}), ["common.json", "labels", "not a valid JSON Schema"])

    # what is data or a name is not read as a keyword
    odd = {"$ref": "nowhere", "$id": "x"}
    _source_edit(
        "contract.json",
        lambda d: d["properties"].update({
            "x": {"enum": [odd], "const": odd, "default": odd, "examples": [odd]},
            "y": {"properties": {"$id": {}, "$defs": {}, "enum": {"$ref": "#/$defs/labels"}}},
            "z": {"dependentSchemas": {"$anchor": {}, "$schema": {}}, "dependentRequired": {"$ref": ["a"]}},
        }),
    )(source)
    r = build()
    check("does not read data or the name of a property as a keyword", r.returncode == 0, f"exit={r.returncode} {r.stderr[-300:]}")
    restore()

    r = build("--out", "out")
    written = root / "out" / f"fluid-schema-{work}.json"
    made = _load_script("build_schema", root / "scripts").build()
    check(
        "--out writes the file of the version, with what build() returns",
        r.returncode == 0 and written.is_file() and written.read_text() == json.dumps(made, indent=2, ensure_ascii=False) + "\n",
        f"exit={r.returncode} {r.stderr[-300:]}",
    )
    contract = json.loads((source / "contract.json").read_text())
    check(
        "the result is the contract, then the definitions sorted by name",
        list(made) == list(contract) + ["$defs"] and list(made["$defs"]) == sorted(made["$defs"]),
    )
    before = written.read_bytes() if written.is_file() else b""
    moved: Dict[str, Any] = {}
    _source_edit("common.json", lambda d: moved.update(dict([d["$defs"].popitem()])))(source)
    _source_edit("packaging.json", lambda d: d["$defs"].update(moved))(source)
    r = build("--out", "out")
    check(
        "a definition can move to another file without a change to the result",
        r.returncode == 0 and written.is_file() and written.read_bytes() == before,
        f"exit={r.returncode} {r.stderr[-300:]}",
    )
    restore()
    check("exits 2 on a usage error", build("--nope").returncode == 2)

    # the checks use what the source makes
    folder = work.split("-preview.")[0]
    wrong = root / "tests" / folder / "version.json"
    saved = wrong.read_text()
    edit_json(wrong, lambda d: {**d, "cases": d["cases"] + [{"description": "META wrong", "contract": {}, "valid": True}]})
    r = run(root, "conformance/run.py", "--version", work)
    check(f"a wrong case for {work} fails the run", r.returncode == 1 and "META wrong" in r.stdout, f"exit={r.returncode} {r.stderr[-300:]}")
    wrong.write_text(saved)

    def ends_with_2(name: str, script: str, args: List[str], words: str) -> None:
        r = run(root, script, *args)
        check(
            name,
            r.returncode == 2 and words in r.stderr and len(r.stderr.strip().splitlines()) == 1,
            f"exit={r.returncode} {r.stderr[-400:]}",
        )

    corpus = root / "tests" / folder
    corpus.rename(root / "away")
    ends_with_2(f"the run needs a corpus for {work}", "conformance/run.py", ["-q"], f"no corpus for {work}")
    (root / "away").rename(corpus)

    (root / "tests" / "0.9.9").mkdir()
    ends_with_2("the run refuses a corpus folder with no schema", "conformance/run.py", ["-q"], "tests/0.9.9")
    (root / "tests" / "0.9.9").rmdir()

    ends_with_2("mutation coverage refuses an unknown version", "conformance/mutation_coverage.py", ["--version", "0.9.9"], "0.9.9")

    for label, edit, words in (
        ("a source that is not JSON", lambda s: (s / "common.json").write_text("{"), "common.json"),
        ("a source that is no JSON Schema", _definitions({"labels": {"type": "strng"}}), "strng"),
    ):
        edit(source)
        ends_with_2(f"the run ends with exit 2 for {label}", "conformance/run.py", ["--version", work, "-q"], words)
        ends_with_2(f"mutation coverage ends with exit 2 for {label}", "conformance/mutation_coverage.py", ["--version", work], words)
        ends_with_2(f"check-compat ends with exit 2 for {label}", "scripts/check-compat.py", [], words)
        restore()
    (source / "contract.json").write_text("{")
    ends_with_2("the run ends with exit 2 when the version cannot be read", "conformance/run.py", ["-q"], "contract.json")
    ends_with_2("mutation coverage does the same", "conformance/mutation_coverage.py", [], "contract.json")
    ends_with_2("check-compat does the same", "scripts/check-compat.py", [], "contract.json")
    restore()

    r = run(root, "scripts/check-compat.py")
    check(
        f"the default compatibility run compares {work} with 0.7.6",
        r.returncode == 0 and f"0.7.6->{work}: compatible" in r.stdout,
        f"exit={r.returncode} {r.stdout[-300:]} {r.stderr[-300:]}",
    )
    pair = ("scripts/check-compat.py", "--from", "0.7.6", "--to", work)
    _source_edit("contract.json", lambda d: d["required"].append("domain"))(source)
    r = run(root, *pair)
    check(
        "a stricter rule in the source breaks the promise, and the report says where",
        r.returncode == 1 and "<root>" in r.stdout and "domain" in r.stdout,
        f"exit={r.returncode} {r.stdout[-300:]} {r.stderr[-300:]}",
    )
    restore()

    # a waiver for the version in work is about one rule, and not about its place
    waivers = root / "scripts" / "compat-waivers.txt"
    recorded = waivers.read_text()
    line = "0.7.6->0.8.0 /$defs/build/if conditional-added"
    again = "it is not about this rule"
    for name, change in (
        ("a condition", _source_edit("builds.json", lambda d: d["$defs"]["build"]["if"].update({"required": ["pattern"]}))),
        ("what follows from it", _source_edit("builds.json", lambda d: d["$defs"]["build"]["then"].update({"required": ["engine"]}))),
    ):
        change(source)
        r = run(root, *pair)
        check(f"a waiver does not cover a later change of {name}", r.returncode == 1 and again in r.stdout, f"exit={r.returncode} {r.stdout[-300:]}")
        restore()
    _source_edit("builds.json", lambda d: d["$defs"]["build"].update({"description": "Another text."}))(source)
    r = run(root, *pair)
    check("a waiver still covers a rule with another text", r.returncode == 0, f"exit={r.returncode} {r.stdout[-300:]}")
    restore()
    assert f"{line} sha256:" in recorded, "the waiver has a mark"
    waivers.write_text(re.sub(re.escape(line) + " sha256:[0-9a-f]+", line, recorded))
    r = run(root, *pair)
    check("a waiver for the version in work needs a mark, and the report prints it", r.returncode == 1 and f"as a waiver: {line} sha256:" in r.stdout, f"exit={r.returncode} {r.stdout[-300:]}")
    waivers.write_text(recorded)
    compat = _load_script("check-compat")
    at = compat.Finding("/$defs/a/if", "conditional added", "x", True)
    marks = {compat.mark(at, {"$defs": {"a": {"if": {}, "then": {"$ref": "#/$defs/b"}}, "b": {"$ref": "#/$defs/c"}, "c": {"minLength": n}}}) for n in (1, 2)}
    check("the mark of a waiver follows the definitions that the rule refers to", len(marks) == 2, f"{marks}")
    at = compat.Finding("/$defs/a/properties/x/not", "not added", "x", True)
    marks = {compat.mark(at, {"$defs": {"a": {"properties": {"x": {"$ref": "#/$defs/b"}}}, "b": {"not": {"required": [n]}}}}) for n in ("p", "q")}
    check("the mark of a waiver sees a rule behind a new reference", len(marks) == 2, f"{marks}")
    at = compat.Finding("/$defs/a/properties/x/if", "conditional added", "x", True)
    marks = {compat.mark(at, {"$defs": {"a": {"properties": {"x": {"$ref": "#/$defs/b"}}}, "b": {"if": {"required": [n]}, "then": {"required": ["z"]}}}}) for n in ("p", "q")}
    check("the mark of a waiver sees a condition behind a new reference", len(marks) == 2, f"{marks}")
    marks = set()
    for n in (1, 2):
        found: List[Any] = []
        later = {"$defs": {"b": {"minLength": n}}, "$ref": "#/$defs/b"}
        compat.compare({"$defs": {"a": {}, "b": {}}, "$ref": "#/$defs/b"}, later, "", found)
        marks |= {compat.mark(f, later) for f in found if f.kind == "definition removed"}
    check("the mark for a definition that is gone does not follow the others", len(marks) == 1, f"{marks}")

    # a contract moves by naming the new version, so only the old number itself may go
    r = run(root, "scripts/check-compat.py", "--from", "0.7.1", "--to", "0.7.2")
    check("the number of the old version is no break", r.returncode == 0 and "fluidVersion" not in r.stdout, f"exit={r.returncode} {r.stdout[-300:]}")
    for gone, left in (("0.7.3", "[4-6]"), ("0.7.6", "[3-5]")):
        _source_edit("contract.json", lambda d: d["properties"]["fluidVersion"].update({"pattern": d["properties"]["fluidVersion"]["pattern"].replace("[3-6]", left)}))(source)
        r = run(root, *pair)
        check(f"{work} has to accept the number {gone}", r.returncode == 1 and f"enum values removed: {gone}" in r.stdout, f"exit={r.returncode} {r.stdout[-300:]}")
        restore()

    # once a version is published, its source does not change
    builder = _load_script("build_schema", root / "scripts")
    unpublished = builder.version_in_work()
    published = root / _load_script("schema_versions").schema_path(work)
    published.parent.mkdir()
    published.write_text(json.dumps(made))
    check(
        "a version is in work until schema/ has its file",
        unpublished == work and builder.version_in_work() is None,
        f"before={unpublished} after={builder.version_in_work()}",
    )
    r = build()
    check("accepts a source that equals its published schema", r.returncode == 0, f"exit={r.returncode} {r.stderr[-300:]}")
    refused(
        "a change to the source of a published version",
        _source_edit("contract.json", lambda d: d.update({"title": "changed"})),
        ["does not change", "new version"],
    )
    shutil.rmtree(root, ignore_errors=True)


def the_tables_of_fields_follow_the_schema() -> None:
    print("\ntables of fields on the pages:")

    root = sandbox()
    shutil.copy(REPO / "generate-schema-tables.py", root / "generate-schema-tables.py")
    (root / "docs").mkdir()
    sheet = root / "docs" / "sheet.md"
    stable = json.loads((root / "scripts" / "schema-versions.json").read_text())["latestStable"]
    schema = root / _load_script("schema_versions").schema_path(stable)
    head = "| Field | Purpose | Required | Since | Type |\n|---|---|:-:|:-:|---|\n"
    marker = "<!-- fields: exposes[] without tags, labels -->\n"

    def says(name: str, code: int, words: str, *args: str) -> str:
        r = run(root, "generate-schema-tables.py", *args)
        check(name, r.returncode == code and "Traceback" not in r.stderr and words in r.stdout + r.stderr, f"exit={r.returncode} {(r.stdout + r.stderr)[-300:]}")
        return sheet.read_text()

    sheet.write_text("# Fields\n\n" + marker + head + "| `kind` | A text by hand. | | | |\n\nMore.\n")
    says("notices that the rows are missing", 1, "docs/sheet.md:6: not up to date", "--check")
    # Not every output has a description in the schema of 0.7.7, so the script asks for the texts.
    page = says("asks for a text that neither the page nor the schema has", 1, "'contract' has no text here")
    sheet.write_text(re.sub(r"^(\| `[^`]+` \|) \|", r"\1 A text. |", page, flags=re.M))
    page = says("brings the table up to date", 0, "every table on 1 pages is up to date")
    says("accepts what it has written", 0, "every table on 1 pages is up to date", "--check")
    kind = next(line for line in page.split("\n") if line.startswith("| `kind` "))
    check("keeps the text by hand, and fills in the rest", kind.startswith("| `kind` | A text by hand. | ✅ | 0.5.7 | `table` \\| `view`"), kind[:120])
    check("marks an experimental part, and a value that is one", ", [experimental](/fluid/releases/" in page and "`data_profile` (experimental)" in kind, page[-300:])
    check("names the version of a listed member that came later", "| 0.5.7 | `object`: `state`, `retention`, `expire` (0.7.6), " in page, page[-300:])
    check("leaves the rest of the page alone", page.startswith("# Fields\n\n" + marker + head) and page.endswith("\n\nMore.\n"))
    for name, old, new in (
        ("a wrong tick", kind, kind.replace("✅", "")),
        ("a wrong version", kind, kind.replace("0.5.7", "0.7.1")),
        ("a missing value", kind, kind.replace("`view` \\| ", "")),
        ("a row that is gone", kind + "\n", ""),
        ("a row for a field that does not exist", kind, kind + "\n" + kind.replace("`kind`", "`kinds`")),
    ):
        sheet.write_text(page.replace(old, new))
        says(f"notices {name}", 1, "not up to date", "--check")
    sheet.write_text(page.replace(kind, kind + "\n| `lifecycle.retention` | How long. | | | |"))
    check("fills in a row for a member further down", "| `lifecycle.retention` | How long. | | 0.5.7 | `duration` |" in says("takes a row for a member further down", 0, "up to date"))
    sheet.write_text(page)
    before = schema.read_text()
    new = {
        "colour": {"type": "string", "default": "red", "description": "NEW in v9.9.9: The colour. More about it."},
        "frame": {"type": "object", "required": ["high"], "properties": {"wide": {}, "high": {}}, "description": "The frame."},
        "shade": {"type": "string", "anyOf": [{"enum": ["dark"]}, {"pattern": "^light-[a-z]+$"}, {"pattern": "^a|b$"}], "description": "The shade."},
    }
    edit_json(schema, lambda d: d["$defs"]["expose"]["properties"]["description"].update(description="Other words.") or d)
    says("names a field that the schema describes with other words", 0, "so read their texts: exposes[].description")
    edit_json(schema, lambda d: d["$defs"]["expose"]["properties"]["kind"].update(default="table") or d)
    edit_json(schema, lambda d: d["$defs"]["expose"]["properties"].update(new) or d["$defs"]["expose"].update(dependentRequired={"colour": ["shade"]}) or d)
    later = says("takes a new member", 0, "up to date")
    check("gives a new member the first sentence of its description", "| `colour` | The colour. |" in later)
    check("shows no default for a member that is always required", "default" not in next(line for line in later.split("\n") if line.startswith("| `kind` ")))
    check("shows the default of the schema", f"| {stable} | `string`, default `red` |" in later, later[-400:])
    check("marks a member that a listed object requires", "| `object`: `wide`, `high` ✅ |" in later, later[-400:])
    check("shows how a text begins that a pattern allows beside fixed values", f" | {stable} | `dark` \\| `light-…` \\| another text in a fixed form |" in later, later[-400:])
    check("says that a member is required with another one", "| `shade` | The shade. | sometimes |" in later, later[-400:])
    schema.write_text(before)
    for name, text in (
        ("a marker for no object", marker.replace("exposes[]", "exposed[]") + head),
        ("a marker without a table", marker + "\nMore.\n"),
        ("a marker with a typing error", marker.replace("fields:", "fields") + head),
        ("a marker without its space", marker.replace("<!-- fields", "<!--fields") + head),
        ("a misspelled marker beside a good one", page + "\n" + marker.replace("fields", "feilds") + head),
        ("a table without a marker, with other blanks", page + "\n" + head.replace("| Field", " |  Field")),
        ("a column with a typing error", page.replace("| Since |", "| Sinse |")),
        ("a line right under the table", page.replace("\n\nMore.", "\nMore.")),
        ("a member to leave out that does not exist", page.replace("without tags, labels", "without tags, label")),
    ):
        sheet.write_text(text)
        says(f"refuses {name}", 2, "docs/sheet.md:")
    sheet.write_text(page)
    (root / "docs" / "schema").mkdir()
    (root / "docs" / "schema" / "cheatsheet.md").write_text(page)
    says("refuses a cheatsheet without the table for the contract itself", 2, "docs/schema/cheatsheet.md: the table for the contract itself is gone", "--check")
    shutil.rmtree(root, ignore_errors=True)


def advice_covers_what_only_0_7_7_refuses() -> None:
    """docs/design/0.8.md promises it, under "Compatibility": what 0.7.7 made stricter gets advice in 0.8."""
    print("\nadvice for what only 0.7.7 refuses:")

    from jsonschema import Draft202012Validator as Validator

    root = sandbox()
    before, stricter = (Validator(json.loads((REPO / "schema" / f"fluid-schema-{v}.json").read_text())) for v in ("0.7.6", "0.7.7"))
    builder = _load_script("build_schema", root / "scripts")
    work = builder.version_of_the_source()
    core = Validator(builder.build())
    r = run(root, "scripts/build_advice.py", "--out", "out")
    check("the advice is made for this test", r.returncode == 0, r.stderr[-300:])
    advice = Validator(json.loads((root / "out" / f"fluid-advice-{work}.json").read_text()))
    seen, silent = 0, []
    for path in sorted(REPO.glob("tests/0.[78].*/*.json")):
        for case in json.loads(path.read_text())["cases"]:
            contract = case["contract"]
            if not isinstance(contract, dict) or stricter.is_valid({**contract, "fluidVersion": "0.7.7"}) or not before.is_valid({**contract, "fluidVersion": "0.7.6"}):
                continue
            seen += 1
            contract = {**contract, "fluidVersion": work}
            # The core refuses a line break at the end of an id, which a validator in Python overlooks in 0.7.6.
            if core.is_valid(contract) and advice.is_valid(contract):
                silent.append(f"{path.name}: {case['description']}")
    check("each case that only 0.7.7 refuses gets advice", seen > 100 and not silent, f"{seen} cases, without advice: {silent[:3]}")

    # The same for each reference to a secret: every short text, and the limits of each store.
    old = Validator(stricter.schema["$defs"]["secretRef"])
    definitions = json.loads((root / "source" / "advice.json").read_text())["$defs"]
    new = Validator({"$defs": {**definitions, "oneLine": core.schema["$defs"]["oneLine"]}, "$ref": "#/$defs/secretReference"})
    texts = [
        head + "".join(tail)
        for head, letters in {"file:": "/.a#? ", "vault:": "/.a#@ ", "openbao://a/b": "/.#a?", "op:": "/.a:@#", "env:": "/A1- ", "X:": "/a", "aws-sm:": "/a.#:"}.items()
        for size in range(6)
        for tail in itertools.product(letters, repeat=size)
    ]
    ends = ("", "#f", "#", "?version=1", "?version=01", "#f?version=1", "?version=" + "a" * 32, "?version=" + "a" * 31, "?version=" + "a" * 65)
    limits = ["vault://s/d", "aws://" + "a" * 512, "aws://" + "a" * 513, "aws-sm://arn:aws:secretsmanager:eu-central-1:123456789012:secret:a", "azure-kv://ab/s", "azure-kv://abc/s"]
    limits += ["azure://" + "a" * 24 + "/s", "azure://" + "a" * 25 + "/s", "azure://abc/" + "a" * 128, "gcp-sm://projects/p/secrets/" + "a" * 255, "gcp://projects/p/secrets/" + "a" * 256]
    limits += ["gcp-sm://projects/p/secrets/s/versions/latest", "gcp-sm://projects/p/secrets/s/versions/0", "file:///run/..data/x", "op://me@v/i", "op://me:pw@v/i"]
    limits += [place + sign + "b" for place in ("file:///a", "op://a") for sign in ("\t", "\x1f", "\x7f", "\u00a0", "\u3000")] + ["a_b://x", "vault://.s/d"]
    texts += [text + end for text in limits for end in ends]
    silent = [text for text in texts if new.is_valid(text) and not old.is_valid(text)]
    check("each reference to a secret that 0.7.7 refuses gets advice", len(texts) > 10000 and not silent, f"{len(silent)} of {len(texts)} get none: {silent[:3]}")
    # 0.7.7 lets a token stand before an @. The advice does not, because it can be the secret itself.
    louder = [text for text in texts if old.is_valid(text) and not new.is_valid(text)]
    check("a reference that 0.7.7 accepts gets none, except with an @ before the place", louder and all("@" in text for text in louder), f"{[text for text in louder if '@' not in text][:3]}")

    # What the texts show, people copy. So an address there is one that gets no advice.
    def shown(node: Any) -> Iterator[str]:
        for key, value in node.items() if isinstance(node, dict) else enumerate(node):
            if isinstance(value, (dict, list)):
                yield from shown(value)
            elif key == "description":
                yield from (found.rstrip(".") for found in re.findall(r"\b(?:env|file|vault|openbao|aws|aws-sm|gcp|gcp-sm|azure|azure-kv)://[^\s,;)\"']+", value))
    addresses = [address for path in sorted((REPO / "source").rglob("*.json")) for address in shown(json.loads(path.read_text()))]
    wrong = [address for address in addresses if not new.is_valid(address)]
    check("no text of the source shows an address that gets advice", len(addresses) > 3 and not wrong and not new.is_valid("vault://airbyte/token"), f"{len(addresses)} addresses, with advice: {wrong}")
    shutil.rmtree(root, ignore_errors=True)


def a_valid_contract_stays_valid_with_one_member_less() -> None:
    """The promise of docs/design/0.8.md, on more than the cases: valid ones again, each without one of its members.

    A sample: at most two valid contracts for each member that is gone, and for the words beside it.
    """
    print("\nolder contracts with one member less:")

    from jsonschema import Draft202012Validator as Validator

    compat = _load_script("check-compat")
    builder = _load_script("build_schema")
    work, core = builder.version_of_the_source(), Validator(builder.build())

    def less(node: Any, path: str = "") -> Iterator[Tuple[Any, str]]:
        """The node without one member, and what is gone. Some words belong to it, because they decide which rules apply."""
        if isinstance(node, dict):
            beside = [f"{word}={node[word]}" for word in ("kind", "type", "pattern", "engine", "platform", "format") if isinstance(node.get(word), str)]
            for name, value in node.items():
                text = f"={value}" if isinstance(value, str) and len(value) < 30 else ""
                yield {k: v for k, v in node.items() if k != name}, " ".join([f"{path}/{name}{text}", *beside])
                for smaller, gone in less(value, f"{path}/{name}"):
                    yield {**node, name: smaller}, gone
        elif isinstance(node, list):
            for n, value in enumerate(node):
                for smaller, gone in less(value, path):
                    yield [*node[:n], smaller, *node[n + 1 :]], gone

    for version in ("0.7.6", "0.7.7"):
        older = Validator(compat.without_parts(compat.load(version), compat.experimental_parts(version)))
        tried, valid, refused = collections.Counter(), collections.Counter(), []
        for path in sorted((REPO / "tests" / version).glob("*.json")):
            for case in json.loads(path.read_text())["cases"]:
                # A validator in Python overlooks a line break at the end of an id.
                if not case["valid"] or "\\n\"" in json.dumps(case["contract"]):
                    continue
                for contract, gone in [(case["contract"], ""), *less(case["contract"])]:
                    if "fluidVersion" not in contract or valid[gone] > 1 or tried[gone] > 4:
                        continue
                    tried[gone] += 1
                    if older.is_valid({**contract, "fluidVersion": version}):
                        valid[gone] += 1
                        if not core.is_valid({**contract, "fluidVersion": work}):
                            refused.append(f"{path.name}: {case['description'][:60]}, without {gone}")
        check(f"what {version} accepts is valid as {work}, also without one member", len(valid) > 300 and not refused, f"{sum(valid.values())} contracts, refused: {refused[:3]}")


def what_0_7_7_replaced_is_not_in_0_8() -> None:
    """0.8 began with the texts of 0.7.6. Where 0.7.7 says something else, the old words must be gone."""
    print("\nwords that 0.7.7 replaced:")

    compat, builder = _load_script("check-compat"), _load_script("build_schema")

    def said(node: Any, word: str, at: str = "") -> Iterator[Tuple[str, Any]]:
        if isinstance(node, dict):
            if isinstance(node.get(word), (str, bool, int)):
                yield at, node[word]
            for name, value in node.items():
                yield from said(value, word, f"{at}/{name}")
        elif isinstance(node, list):
            for n, value in enumerate(node):
                yield from said(value, word, f"{at}/{n}")

    # What 0.7.7 adds there is about the audience and the clearance of a consumer, which are experimental.
    may_stay = {"/$defs/consumerRef/properties/exposeIds"}
    for word in ("description", "default"):
        old, new, core = (dict(said(s, word)) for s in (compat.load("0.7.6"), compat.load("0.7.7"), builder.build()))
        replaced = {at for at, value in old.items() if new.get(at) != value}
        left = sorted(at for at in replaced - may_stay if at in core and core[at] == old[at])
        check(f"0.8 has no {word} that 0.7.7 replaced", bool(replaced) and not left, f"{len(replaced)} replaced, still there: {left}")


def experimental_parts_are_outside_the_promise() -> None:
    print("\nexperimental parts:")

    root = sandbox()
    work = _load_script("build_schema", root / "scripts").version_of_the_source()

    # each part of 0.7.7 that is not experimental has to stay
    _source_edit("contract.json", lambda d: d["properties"].pop("version") and None)(root / "source" / "core")
    r = run(root, "scripts/check-compat.py")
    check(
        f"{work} may not drop a part of 0.7.7 that is not experimental",
        r.returncode == 1 and f"0.7.7->{work}: BREAKS" in r.stdout and "removed from a closed object: version" in r.stdout,
        f"exit={r.returncode} {r.stdout[-300:]} {r.stderr[-300:]}",
    )
    shutil.rmtree(root, ignore_errors=True)

    compat = _load_script("check-compat")
    old, new = compat.load("0.7.7"), _load_script("build_schema").build()
    parts = compat.experimental_parts("0.7.7")

    def breaks(listed: List[Any]) -> set:
        found: List[Any] = []
        compat.compare(compat.without_parts(old, listed), new, "", found)
        return {(f.pointer, f.slug) for f in found if f.breaking}

    whole = breaks(parts)
    # A part that 0.7.6 or the core of 0.8 has is covered by the promise, so it cannot be on the list.
    stable = compat.load("0.7.6")

    def has(schema: Any, pointer: str) -> bool:
        for step in pointer.split("/")[1:]:
            if not isinstance(schema, dict) or step not in schema:
                return False
            schema = schema[step]
        return True

    def values(schema: Any, pointer: str) -> List[Any]:
        for step in pointer.split("/")[1:]:
            schema = schema.get(step, {}) if isinstance(schema, dict) else {}
        return schema.get("enum", []) if isinstance(schema, dict) else []

    shared = [pointer for part in parts for pointer in part.get("members", []) for schema in (stable, new) if has(schema, pointer)]
    shared += [f"{pointer}: {value}" for part in parts for pointer, listed in part.get("values", {}).items() for value in listed for schema in (stable, new) if value in values(schema, pointer)]
    check("no experimental part is in 0.7.6 or in the core of 0.8", not shared, f"{shared}")

    # These are members of objects that accept any member, so such a contract stays valid in any case.
    untyped = {"Airflow scheduling", "Compute classes"}
    for part in parts:
        more = breaks([p for p in parts if p is not part]) - whole
        needed = part["name"] not in untyped
        check(f"the promise {'breaks' if needed else 'still holds'} without the entry {part['name']!r}", bool(more) == needed, f"{sorted(more)[:3]}")
    for label, bad in (
        ("that leads nowhere", {"members": ["/$defs/expose/properties/nothing"]}),
        ("past the end of a list", {"members": ["/$defs/binding/allOf/9/then/properties/x"]}),
        ("that is no member", {"members": ["/$defs/alerts"]}),
        ("inside a condition", {"members": ["/$defs/dqRule/allOf/0/if/properties/type"]}),
        ("to all values of a list", {"values": {"/$defs/exposeProfileWindow/properties/mode": ["tumbling", "snapshot"]}}),
    ):
        try:
            compat.without_parts(old, [*parts, {"name": "x", **bad}])
            code = 0
        except SystemExit as exc:
            code = exc.code
        check(f"refuses an experimental part with a pointer {label}", code == 2, f"exit={code}")


# --------------------------------------------------------------------------
# publishing
# --------------------------------------------------------------------------


def the_reference_check_wants_every_published_version() -> None:
    print("\nthe check against the reference implementation:")

    root = sandbox()
    preview = _load_script("build_schema", root / "scripts").version_of_the_source()
    few = root / "tests" / _folder(preview) / "consistency.json"
    cases = json.loads(few.read_text())
    broken = next(case for case in cases["cases"] if case["valid"] and case.get("problems"))
    for path in (root / "tests").glob("[0-9]*/*.json"):
        if path.name != "envelope.json":
            path.unlink()
    shutil.rmtree(root / "tests" / "optional")
    few.write_text(json.dumps({**cases, "cases": [broken]}))
    *older, stable = sorted(path.name for path in (root / "tests").glob("[0-9]*") if path.name != _folder(preview))
    earlier = list(json.loads((root / "scripts" / "published.json").read_text())["versions"])
    made_up = root / "conformance" / "fluid_build"
    made_up.mkdir()
    (made_up / "__init__.py").write_text("")

    def answers(known: Sequence[str], *args: str, consistent: bool = True) -> subprocess.CompletedProcess:
        """The check with a made-up implementation that has these versions and the earlier previews, and is right about them."""
        (made_up / "schema_manager.py").write_text(
            f"""import json
from pathlib import Path
from types import SimpleNamespace

from consistency import SINCE, problems
from jsonschema import Draft202012Validator
from schema_versions import schema_path, version_key

SCHEMAS = {{v: json.loads(Path(schema_path(v)).read_text()) for v in {[*known, *earlier]!r}}}


class FluidSchemaManager:
    BUNDLED_VERSIONS = list(SCHEMAS)

    def validate_contract(self, contract, schema_version):
        right = schema_version in SCHEMAS and Draft202012Validator(SCHEMAS[schema_version]).is_valid(contract)
        if right and {consistent!r} and version_key(schema_version)[:2] >= SINCE:
            right = not problems(contract)
        return SimpleNamespace(is_valid=right, errors=[])
"""
        )
        return run(root, "conformance/check_reference.py", *args)

    def says(name: str, r: subprocess.CompletedProcess, code: int, *words: str) -> None:
        said = r.stdout + r.stderr
        check(name, r.returncode == code and "Traceback" not in said and all(word in said for word in words), f"exit={r.returncode} {said[-600:]}")

    says("leaves out the version in work", answers([*older, stable]), 0, f"{preview} is in work", "0 disagree")
    says("refuses to leave out a version that is not published", answers([*older, stable], "--without", preview), 2, "only a published preview")
    published = run(root, "scripts/publish.py")
    check("publishes the version for this test", published.returncode == 0, published.stderr[-300:])
    lacks = answers([*older, stable])
    says("fails when the release lacks a published preview, after all other cases", lacks, 1, " 0 disagree", f"MISSING  {preview}", "cases ran", f"--without {preview}")
    says("leaves out a published preview when somebody asks for it", answers([*older, stable], "--without", preview), 0, f"{preview} is published", "as you asked")
    says("does not leave out a preview that the release has", answers([*older, stable, preview], "--without", preview), 2, "this release has it")
    says("never leaves out a stable version", answers(older, "--without", stable), 2, "only a published preview")
    says("fails for a stable version that the release lacks", answers([*older, preview]), 1, f"DISAGREEMENT  {stable}/")
    says("runs a preview that the release has", answers([*older, stable, preview]), 0, " 0 disagree")
    says("wants a contract refused that is not consistent", answers([*older, stable, preview], consistent=False), 1, f"DISAGREEMENT  {preview}/consistency/{broken['description']}", "AND NOT CONSISTENT")
    says("runs a preview that somebody asks for", answers([*older, stable], "--version", preview), 1, f"DISAGREEMENT  {preview}/")
    r = run(root, "scripts/publish.py", "--next")
    check("goes on to the next preview for this test", r.returncode == 0, r.stderr[-300:])
    says("says where the cases of an earlier preview are", answers([*older, stable, preview]), 0, f"{preview} has its cases in the release v{preview}")
    says("fails when the release lacks an earlier preview", answers([*older, stable]), 1, f"MISSING  {preview}", f"in the release v{preview}")
    says("leaves out an earlier preview when somebody asks for it", answers([*older, stable], "--without", preview), 0, f"{preview} has its cases")

    def newest(name: str, output: str, *args: str) -> None:
        r = run(root, "scripts/publish.py", "--newest-preview", *args)
        check(name, r.returncode == 0 and r.stdout == output and (bool(output) or "none to check" in r.stderr), f"exit={r.returncode} {r.stdout!r} {r.stderr[-300:]}")

    record = root / "scripts" / "published.json"
    base = preview.split("-preview.")[0]
    newest("names the newest published preview for CI", f"version={preview}\n")
    edit_json(record, lambda d: {**d, "versions": {f"{base}-preview.10": {}, **d["versions"], f"{base}-preview.9": {}}})
    newest("orders previews by their number", f"version={base}-preview.10\n")
    newest("passes over a preview that no release reads yet", f"version={base}-preview.9\n", "--without", f"{base}-preview.10")
    edit_json(record, lambda d: {**d, "versions": {**d["versions"], base: {}}})
    newest("names no preview once the version is stable", "")
    edit_json(record, lambda d: {**d, "versions": {}})
    newest("names no preview when none is published", "")
    shutil.rmtree(root, ignore_errors=True)


def a_publication_keeps_its_promises() -> None:
    print("\npublishing:")

    root = sandbox()
    shutil.copy(REPO / "generate-docs.py", root / "generate-docs.py")
    record = root / "scripts" / "published.json"
    register = root / "source" / "register.json"
    # Here nothing waits for a later version. The next test is about that.
    edit_json(register, lambda d: {**d, "names": {name: {key: value for key, value in entry.items() if key != "notBefore"} for name, entry in d["names"].items()}})
    extension = _with_made_up_extension(root)
    advice = root / "source" / "advice.json"
    builder = _load_script("build_schema", root / "scripts")
    first = builder.version_of_the_source()
    schema = f"schema/{first}/fluid-schema-{first}.json"

    def publish(*args: str) -> subprocess.CompletedProcess:
        return run(root, "scripts/publish.py", *args)

    def says(name: str, r: subprocess.CompletedProcess, code: int, words: str = "") -> None:
        check(name, r.returncode == code and "Traceback" not in r.stderr and words in r.stdout + r.stderr, f"exit={r.returncode} {(r.stdout + r.stderr)[-400:]}")

    says("writes and records every file of the version", publish(), 0, "written and recorded")
    files = json.loads(record.read_text())["versions"].get(first, {})
    wanted = {schema, f"schema/{first}/register.json", f"schema/{first}/advice.json"}
    wanted |= {f"schema/{first}/extensions/{path.name}" for path in (root / "source" / "extensions").glob("*.json")}
    check(
        "the record has the SHA-256 of what was written",
        set(files) == wanted and all(hashlib.sha256((root / path).read_bytes()).hexdigest() == digest for path, digest in files.items()),
        f"{sorted(set(files) ^ wanted)}",
    )
    says("publishes a version once", publish(), 1, "is published")
    says("accepts what it has published", publish("--check"), 0, "every promise is kept")
    says("the cases pass with the published schema", run(root, "conformance/run.py", "-q", "--version", first), 0)
    contract = root / "contract.json"
    contract.write_text(json.dumps(next(c["contract"] for c in json.loads((root / "tests" / _folder(first) / "version.json").read_text())["cases"] if c["valid"] and c["contract"]["fluidVersion"] == first)))
    says("the example tool finds the published schema", run(root, "conformance/example_tool.py", str(contract)), 0, "right")
    cases = root / "tests" / first.partition("-")[0]
    cases.rename(root / "away")
    says("a published preview still needs its cases", run(root, "conformance/run.py", "-q"), 2, f"no corpus for {first}")
    (root / "away").rename(cases)

    def lock() -> str:
        return run(root, "generate-docs.py", "--check-files").stderr

    # Releases of forge-cli up to 0.56 take the schema of a version that they do not know from there.
    shutil.copy(REPO / "generate-schema-diffs.py", root / "generate-schema-diffs.py")
    old_place = root / "schema" / f"fluid-schema-{first}.json"
    shutil.copy(root / schema, old_place)
    for script, *args in (("generate-docs.py", "--check-files"), ("conformance/run.py", "-q"), ("scripts/check-compat.py",), ("generate-schema-diffs.py", "--check"), ("scripts/check-site.py", ".")):
        r = run(root, script, *args)
        check(
            f"{script.rsplit('/', 1)[-1]} refuses a schema at the place where an older forge-cli looks for it, and says why",
            r.returncode != 0 and f"{old_place.relative_to(root)}: this schema belongs to {schema}" in r.stderr and "forge-cli up to 0.56" in r.stderr,
            f"exit={r.returncode} {r.stderr[-300:]}",
        )
    old_place.unlink()
    for label, source, wrong in (("of 0.7.5 in a folder", "schema/fluid-schema-0.7.5.json", "schema/0.7.5"), ("in the folder of another version", schema, "schema/0.8.7")):
        (root / wrong).mkdir()
        shutil.copy(root / source, root / wrong)
        says(f"the runner refuses a schema {label}", run(root, "conformance/run.py", "-q"), 2, f"this schema belongs to {source}")
        shutil.rmtree(root / wrong)

    never = "A published file never changes"
    check("the file check accepts the published files", never not in lock() and "published here, but" not in lock())
    for path in sorted(files):
        original = (root / path).read_bytes()
        (root / path).write_bytes(original + b" ")
        noticed = f"{path}: " in lock() and never in lock()
        (root / path).unlink()
        check(f"the file check notices another byte in {path.rsplit('/', 1)[1]}, and that it is gone", noticed and f"{path}: published here, but the file is missing" in lock())
        (root / path).write_bytes(original)

    versions = root / "scripts" / "schema-versions.json"
    before = versions.read_text()
    more = f"schema/{first}/more.json"
    (root / more).write_text("{}")
    edit_json(versions, lambda d: d["frozen"].update({more: hashlib.sha256(b"{}").hexdigest()}) or d)
    check("the file check takes no file of 0.8 from the list of frozen files", f"{more}: from 0.8 on" in lock())
    (root / more).unlink()
    versions.write_text(before)

    pristine = {path: path.read_text() for path in (register, extension, advice)}
    edit_json(register, lambda d: {**d, "$comment": "Another text."})
    says("notices that the source has moved on from a published version", publish("--check"), 1, "does not make the published files")
    register.write_text(pristine[register])

    # the next preview
    base, _, number = first.partition("-preview.")
    says("starts the next preview", publish("--next"), 0, f"are for {base}-preview.{int(number) + 1} now")
    second = _load_script("build_schema", root / "scripts").version_of_the_source()
    says("starts it only when the last one is published", publish("--next"), 1, "not published yet")
    for program, more in (("run.py", ()), ("check_tool.py", ("--", PYTHON, "tool.py"))):
        r = run(root, f"conformance/{program}", "--version", first, *more)
        says(f"{program} says where the cases of a published preview are", r, 2, f"the cases of {first} are in the release v{first}")
    says("two previews share one folder of cases, which is for the newest", run(root, "conformance/run.py", "-q", "--version", second), 0)
    says("both previews are compared with the last stable version", run(root, "scripts/check-compat.py"), 0, f"0.7.6->{second}: compatible")
    says("the next preview begins with everything in order", publish("--check"), 0)

    def higher(d: Dict[str, Any]) -> Dict[str, Any]:
        return {**d, "edition": d["edition"] + 1} if "edition" in d else {**d, "title": re.sub("[0-9]+$", lambda m: str(int(m[0]) + 1), d["title"])}

    def without_a_name(d: Dict[str, Any]) -> Dict[str, Any]:
        return {**d, "names": {name: entry for name, entry in d["names"].items() if name != "timestampntz"}}

    def with_a_name(d: Dict[str, Any]) -> Dict[str, Any]:
        entry = {"kinds": ["platform"], "title": "META", "link": "https://example.com/meta"}
        return {**d, "names": _ordered({**d["names"], "zz-meta": entry})}

    def narrower(d: Dict[str, Any]) -> Dict[str, Any]:
        return {**d, "required": ["name"], "minProperties": 99}

    def wider(d: Dict[str, Any]) -> Dict[str, Any]:
        return {**d, "description": "Another text."}

    def reworded(d: Dict[str, Any]) -> Dict[str, Any]:
        definition = {**d["$defs"]["noSecret"], "description": "Another text."}
        return {**d, "$defs": {**d["$defs"], "noSecret": definition}}

    for name, path, change, code, words in (
        ("a registered name goes away", register, lambda d: higher(without_a_name(d)), 1, "a name is never removed"),
        ("the register changes without a new edition", register, with_a_name, 1, "its edition must be higher"),
        ("the register gets a name and a new edition", register, lambda d: higher(with_a_name(d)), 0, ""),
        ("a shared extension refuses more under its old name", extension, lambda d: higher(narrower(d)), 1, "an extension only adds"),
        ("a shared extension changes without a new edition", extension, wider, 1, "its edition must be higher"),
        ("a shared extension changes with a new edition", extension, lambda d: higher(wider(d)), 0, ""),
        ("the advice changes without a new edition", advice, reworded, 1, "advice.json: it says something else"),
        ("the advice changes with a new edition", advice, lambda d: higher(reworded(d)), 0, ""),
    ):
        edit_json(path, change)
        says(f"{'accepts' if code == 0 else 'notices'}: {name}", publish("--check"), code, words)
        path.write_text(pristine[path])

    extension.unlink()
    says("notices: a shared extension goes away", publish("--check"), 1, "its name keeps working")
    extension.write_text(pristine[extension])

    # the record itself
    def git(*args: str) -> None:
        subprocess.run(["git", "-C", str(root), "-c", "user.name=meta", "-c", "user.email=meta@example.com", "-c", "commit.gpgsign=false", *args], check=True, capture_output=True)

    git("init", "-q")
    git("commit", "-q", "--allow-empty", "-m", "nothing")
    says("needs a record to compare with, once something is published", publish("--check", "--since", "HEAD"), 1, "has no such file")
    git("add", "scripts")
    git("commit", "-q", "-m", "published")
    says("accepts a record that has not changed since a commit", publish("--check", "--since", "HEAD"), 0)
    kept = record.read_text()
    record.write_text(kept.replace(files[f"schema/{first}/register.json"], "0" * 64))
    says("notices a record that has changed since a commit", publish("--check", "--since", "HEAD"), 1, "never changes or goes away")
    record.write_text(json.dumps({"$comment": "x", "versions": {}}))
    says("notices a version that has gone from the record", publish("--check", "--since", "HEAD"), 1, "never changes or goes away")
    record.write_text(kept)
    edit_json(record, lambda d: d["versions"][first].update({f"schema/{first}/extensions/more.json": "0" * 64}) or d)
    says("notices a file that is new in a published version", publish("--check", "--since", "HEAD"), 1, "which is published already")
    record.write_text(kept)
    edit_json(record, lambda d: d["versions"].update({f"{base}-preview.77": {}}) or d)
    says("notices a version that the source is not written for", publish("--check", "--since", "HEAD"), 1, "new in the record, and the source")
    record.write_text(kept)
    says("exits 2 for an empty commit", publish("--check", "--since", ""), 2, "cannot read")
    says("exits 2 for a commit that git does not know", publish("--check", "--since", "nowhere"), 2, "nowhere")
    says("exits 2 for --since without --check", publish("--since", "HEAD"), 2)
    shutil.rmtree(root, ignore_errors=True)


def the_site_has_each_schema_at_its_address() -> None:
    print("\nthe files for the site:")

    root = sandbox()
    version = _load_script("build_schema", root / "scripts").version_of_the_source()
    run(root, "scripts/publish.py")
    site = root / "docs" / ".vuepress" / "public"
    schema, register = site / "schema" / f"fluid-schema-{version}.json", site / "schema" / version / "register.json"
    second = site / "schema" / version / schema.name
    node = shutil.which("node")
    if not node:
        check("node is there, as on GitHub", not os.environ.get("GITHUB_ACTIONS"))
        print("  skip  the script that puts the files together: it needs node")
        shutil.rmtree(root, ignore_errors=True)
        return

    def gate() -> subprocess.CompletedProcess:
        return run(root, "scripts/check-site.py", str(site))

    r = subprocess.run([node, str(root / "scripts" / "sync-public-assets.mjs")], capture_output=True, text=True, cwd=root)
    check(
        "a schema from its folder comes to its address, and to no other",
        r.returncode == 0 and schema.is_file() and schema.read_bytes() == (root / "schema" / version / schema.name).read_bytes() and not second.exists(),
        f"exit={r.returncode} {r.stderr[-300:]}",
    )
    r = gate()
    check("the check of the site passes", r.returncode == 0, f"exit={r.returncode} {r.stderr[-300:]}")

    for file in (schema, register, site / "schema" / "fluid-schema-0.7.6.json"):
        original = file.read_bytes()
        address = f"https://open-data-protocol.github.io/fluid/{file.relative_to(site).as_posix()}"
        file.unlink()
        r = gate()
        check(f"notices that {file.name} is not there", r.returncode == 1 and f"{address}: the site has no such file" in r.stderr, f"exit={r.returncode} {r.stderr[-300:]}")
        file.write_bytes(original + b" ")
        r = gate()
        check(f"notices another byte in {file.name}", r.returncode == 1 and f"{address}: the site has another text" in r.stderr, f"exit={r.returncode} {r.stderr[-300:]}")
        file.write_bytes(original)
    shutil.copy(schema, second)
    r = gate()
    check("notices a second address", r.returncode == 1 and f"/{version}/{schema.name}: no schema has this address" in r.stderr, f"exit={r.returncode} {r.stderr[-300:]}")
    second.unlink()
    edit_json(root / "schema" / "fluid-schema-0.7.5.json", lambda d: {**d, "$id": "https://example.com/schema.json"})
    r = gate()
    check("notices a schema that names another address", r.returncode == 1 and "schema/fluid-schema-0.7.5.json: its $id is 'https://example.com/schema.json'" in r.stderr, f"exit={r.returncode} {r.stderr[-300:]}")
    r = run(root, "scripts/check-site.py", "tests")
    check("a folder that is no site is no pass", r.returncode == 2, f"exit={r.returncode} {r.stderr[-300:]}")
    shutil.rmtree(root, ignore_errors=True)


def a_shared_extension_can_wait() -> None:
    print("\na shared extension that waits for a later version:")

    root = sandbox()
    register = root / "source" / "register.json"
    first = _load_script("build_schema", root / "scripts").version_of_the_source()
    base, _, number = first.partition("-preview.")
    second, third = (f"{base}-preview.{int(number) + more}" for more in (1, 2))
    _with_made_up_extension(root)
    _with_made_up_extension(root, WAITS, second)
    _with_made_up_extension(root, WAITS_LONGER, third)
    # The mark can stand at any place of an entry.
    edit_json(register, lambda d: d["names"].update({WAITS: {"notBefore": second, **d["names"][WAITS]}}) or d)
    pristine = register.read_text()

    for label, name, version, words in (
        ("for a name without a schema", "meta-draft9", second, "only for a shared extension"),
        ("for the version in work", WAITS, first, f"a version after {first}"),
        ("for a text that is no version", WAITS, "next", f"a version after {first}"),
    ):
        _listed("names", name, kinds=["extension"], notBefore=version)(root / "source")
        r = run(root, "scripts/build_advice.py")
        check(f"refuses notBefore {label}", r.returncode == 1 and f"{name!r}" in r.stderr and words in r.stderr, f"exit={r.returncode} {r.stderr[-300:]}")
        register.write_text(pristine)

    def published(version: str) -> Dict[str, str]:
        """The text of each file that this version has published."""
        record = json.loads((root / "scripts" / "published.json").read_text())["versions"]
        return {path: (root / path).read_text() for path in record.get(version, {})}

    def step(name: str, *args: str) -> None:
        r = run(root, "scripts/publish.py", *args)
        check(name, r.returncode == 0, f"exit={r.returncode} {(r.stdout + r.stderr)[-400:]}")

    step("publishes a version while something waits")
    files = published(first)
    names = [name for name, entry in json.loads(pristine)["names"].items() if "notBefore" in entry]
    check("leaves out the schema of what waits, and its name in every file", {WAITS, WAITS_LONGER} <= set(names) and bool(files) and not any(name in path + text for path, text in files.items() for name in names))
    check("publishes the others", f"schema/{first}/extensions/{MADE_UP}.json" in files)
    r = run(root, "conformance/run.py", "--group", WAITS)
    check("the cases of what waits run all the same", r.returncode == 0 and " 0 failed" in r.stdout, f"exit={r.returncode} {(r.stdout + r.stderr)[-300:]}")

    step("starts the version that it waits for", "--next")
    step("begins this version with everything in order", "--check")
    step("publishes this version")
    before, files = files, published(second)
    check("has the schema now, and the name in the register and in the advice", all(WAITS in files.get(f"schema/{second}/{path}", "") for path in (f"extensions/{WAITS}.json", "register.json", "advice.json")))
    check("and leaves out what waits longer", bool(files) and not any(WAITS_LONGER in path + text for path, text in files.items()))

    def editions(made: Dict[str, str], version: str) -> List[str]:
        """The title of the advice has its own edition and the one of the register."""
        return re.findall("edition ([0-9]+)", json.loads(made.get(f"schema/{version}/advice.json", '{"title": ""}'))["title"])

    old, new = editions(before, first), editions(files, second)
    check("the register and the advice have the next edition", bool(old) and new == [str(int(n) + 1) for n in old], f"{old} and {new}")

    step("starts another version", "--next")
    edit_json(register, lambda d: d["names"][WAITS].update({"notBefore": f"{base}-preview.{int(number) + 9}"}) or {**d, "edition": d["edition"] + 1})
    r = run(root, "scripts/publish.py", "--check")
    check("what is published cannot wait again", r.returncode == 1 and f"{WAITS!r} is published" in r.stderr, f"exit={r.returncode} {r.stderr[-300:]}")
    check("the source is written for the third version", _load_script("build_schema", root / "scripts").version_of_the_source() == third)
    shutil.rmtree(root, ignore_errors=True)


# --------------------------------------------------------------------------
# the register and the advice
# --------------------------------------------------------------------------


def _ordered(entries: Dict[str, Any]) -> Dict[str, Any]:
    return dict(sorted(entries.items(), key=lambda item: (item[0].lower(), item[0])))


def _listed(part: str, name: str, **entry: Any) -> Callable[[Path], None]:
    """Add an entry to the register, where the order of the alphabet wants it."""
    made = {"kinds": ["platform"], "title": f"META {name}", **entry}
    if part == "names":
        made.setdefault("link", "https://example.com/meta")
    return _source_edit("register.json", lambda d: d.update({part: _ordered({**d[part], name: made})}))


def _advice_mistakes(example: str) -> List[Tuple[str, Callable[[Path], None], List[str]]]:
    """(name, edit of source/, words the message must hold). `example` is a registered example of the core."""

    def register(change: Callable[[Dict[str, Any]], Any]) -> Callable[[Path], None]:
        return _source_edit("register.json", change)

    def advice(change: Callable[[Dict[str, Any]], Any]) -> Callable[[Path], None]:
        return _source_edit("advice.json", change)

    airflow = "/$defs/airflowOrchestration/properties/dagId"
    platform = "/$defs/binding/properties/platform"
    return [
        (
            "a name out of order",
            register(lambda d: d.update({"names": {**{k: v for k, v in d["names"].items() if k != "airflow"}, "airflow": d["names"]["airflow"]}})),
            ["names must be in the order", "look at"],
        ),
        ("a name in names and in words", _listed("words", "airflow"), ["'airflow'", "in names and in words"]),
        ("a name with a form the core refuses", _listed("names", "two words"), ["'two words'", "core accepts"]),
        ("a name that is for tests", _listed("names", "Example-db"), ["'Example-db'", "never registered"]),
        ("an extension that is for tests", _listed("names", "com.example.costs", kinds=["extension"]), ["'com.example.costs'", "never registered"]),
        ("an unknown kind", _listed("names", "meta-x", kinds=["nothing"]), ["'meta-x'", "kinds must be"]),
        ("a kind that no place takes", register(lambda d: d["kinds"].update({"orphan": "x"})), ["no place takes", "'orphan'"]),
        (
            "two entries with the same title",
            register(lambda d: d.update({"names": _ordered({**d["names"], "zz-meta": dict(d["names"]["airflow"])})})),
            ["'zz-meta'", "same title", "'airflow'"],
        ),
        ("a link that is not https", _listed("names", "meta-x", link="http://example.com/x"), ["'meta-x'", "https://"]),
        ("a link with another host behind an @", _listed("names", "meta-x", link="https://docs.example.com@evil.example/x"), ["'meta-x'", "plain host name"]),
        ("a title that changes how the rest is shown", _listed("names", "meta-x", title="Example \u202e DB"), ["'meta-x'", "can be printed"]),
        ("kinds that are no texts", _listed("names", "meta-x", kinds=[{}]), ["'meta-x'", "kinds must be"]),
        ("names that are a list", register(lambda d: d.update({"names": []})), ["names must be an object"]),
        ("an entry with one member too many", _listed("names", "meta-x", since="1"), ["'meta-x'", "exactly the keys"]),
        ("an entry with one member too few", register(lambda d: d["names"]["airflow"].pop("title") and None), ["'airflow'", "exactly the keys"]),
        (
            "an example of the core that is not registered",
            register(lambda d: d["names"].pop(example) and None),
            [f"{example!r} is an example at {platform}"],
        ),
        ("an open name of the core that places does not have", advice(lambda d: d["places"].pop(platform) and None), [platform, "places does not say its kind"]),
        ("a place that the core does not have", advice(lambda d: d["places"].update({"/$defs/noSuch": {"kind": "platform"}})), ["/$defs/noSuch", "no open name here"]),
        ("a rule at a place that the core does not have", advice(lambda d: d["rules"].update({"/$defs/noSuch": {}})), ["/$defs/noSuch", "no such place"]),
        ("a rule without a description", advice(lambda d: d["rules"][airflow].pop("description") and None), [airflow, "no description"]),
        ("a rule without an id", advice(lambda d: d["rules"][airflow].pop("title") and None), ["needs a title", "id of the advice"]),
        ("an id of another form", advice(lambda d: d["rules"][airflow].update({"title": "Airflow id"})), ["needs a title", "id of the advice"]),
        ("one id for two texts", advice(lambda d: d["rules"][airflow].update({"title": "unknown-name"})), ["'unknown-name'", "has two texts"]),
        ("a rule that refers to nothing", advice(lambda d: d["rules"].update({airflow: {"$ref": "#/$defs/noSuch"}})), ["'noSuch'", "nobody defines"]),
        (
            "a pattern with a part that is not simple",
            advice(lambda d: d["$defs"]["noSecret"]["anyOf"][0].update({"pattern": "\\d"})),
            ["noSecret", "every language"],
        ),
        (
            "a member that every object in JavaScript has",
            advice(lambda d: d["rules"].update({airflow: {"required": ["constructor"], "description": "x"}})),
            [airflow, "'constructor'"],
        ),
        (
            "a keyword that validators report in different ways",
            advice(lambda d: d["rules"].update({airflow: {"contains": {"type": "string"}, "minContains": 2, "description": "x"}})),
            [airflow, "contains is not used"],
        ),
        ("false as a rule", advice(lambda d: d["rules"].update({airflow: {"items": False}})), [airflow, "false as a rule"]),
        ("a type without a description", advice(lambda d: d["rules"].update({airflow: {"type": "string"}})), [airflow, "no description"]),
        (
            "a rule of the core that stands alone, where it has no text",
            advice(lambda d: d["rules"].update({airflow: {"$ref": "#/$defs/oneLine", "maxLength": 9, "description": "x"}})),
            [airflow, "'oneLine'", "inside of anyOf"],
        ),
        (
            "a description in a part of a choice",
            advice(lambda d: d["$defs"]["secretReference"]["anyOf"][0].update({"description": "x"})),
            ["secretReference/anyOf/0", "must have no description"],
        ),
        (
            "a description beside if",
            advice(lambda d: d["rules"].update({airflow: {"if": {"minLength": 9}, "then": {"maxLength": 99, "title": "x", "description": "x"}, "title": "x", "description": "x"}})),
            [airflow, "one step below"],
        ),
        ("a definition with a name of the core", advice(lambda d: d["$defs"].update({"identifier": {}})), ["'identifier'", "also in the core"]),
        ("an id that needs code, without a text", advice(lambda d: d["code"].update({"lost-encryption": ""})), ["'lost-encryption'", "must be a text"]),
        ("an id that needs code, in another form", advice(lambda d: d["code"].update({"Lost key": "x"})), ["Lost key", "needs a title"]),
        ("an id that needs code, with the name of a definition", advice(lambda d: d["code"].update({"binding": "x"})), ["'binding'", "also a definition"]),
        ("an id that needs code, and that a rule has with another text", advice(lambda d: d["code"].update({"unknown-name": "x"})), ["'unknown-name'", "has two texts"]),
    ]


def advice_source_gate_is_load_bearing() -> None:
    print("\nsource of the register and the advice:")

    root = sandbox()
    source = root / "source"
    pristine = {name: (source / name).read_bytes() for name in ("register.json", "advice.json")}

    def build(*args: str) -> subprocess.CompletedProcess:
        return run(root, "scripts/build_advice.py", *args)

    baseline = build("--out", "out")
    written = sorted(p.name for p in (root / "out").glob("*.json")) if baseline.returncode == 0 else []
    check(
        "builds the register and the advice as shipped, and --out writes both",
        baseline.returncode == 0 and len(written) == 2 and "fluid-register.json" in written,
        f"exit={baseline.returncode} {written} {baseline.stderr[-300:]}",
    )

    core = _load_script("build_schema", root / "scripts").build()
    example = core["$defs"]["binding"]["properties"]["platform"]["examples"][0]
    for name, edit, words in _advice_mistakes(example):
        edit(source)
        r = build()
        check(
            f"refuses {name}",
            r.returncode == 1 and "Traceback" not in r.stderr and all(w in r.stderr for w in words),
            f"exit={r.returncode} {r.stderr[-300:]}",
        )
        for file, data in pristine.items():
            (source / file).write_bytes(data)
    _listed("names", "time-series.x", kinds=["columnType"])(source)
    r = build()
    check("takes a column type with a hyphen and a dot", r.returncode == 0, f"exit={r.returncode} {r.stderr[-300:]}")
    (source / "register.json").write_bytes(pristine["register.json"])

    coverage = run(root, "conformance/mutation_coverage.py", "--version", core["$id"].split("fluid-schema-")[1][:-5], "--group", "advice-rules", "--pointer-filter", "airflowTask/properties/taskId")
    check("mutation coverage runs with cases that declare advice", "Traceback" not in coverage.stderr and coverage.returncode == 0, f"exit={coverage.returncode} {coverage.stderr[-300:]}")
    check("exits 2 on a usage error", build("--nope").returncode == 2)
    shutil.rmtree(root, ignore_errors=True)


def register_keeps_the_names_of_076() -> None:
    print("\nregister and the lists of 0.7.6:")
    from jsonschema import Draft202012Validator

    advice = _load_script("build_advice")
    doc, schema, _ = advice.build_advice()
    places = json.loads((REPO / "source" / "advice.json").read_text())["places"]
    old = json.loads((REPO / "schema" / "fluid-schema-0.7.6.json").read_text())

    lost: List[str] = []
    lists = 0
    types: List[str] = []
    for place, use in places.items():
        node: Any = old
        # 0.7.6 had a closed set of members where 0.8 has names for them.
        keys = place.split("/")[1:]
        keys = keys[:-1] if keys[-1] == "propertyNames" else keys
        # ... and the rule for a type stood at the column itself.
        keys = ["$defs", "column", "properties", "type"] if place == "/$defs/columnType" else keys
        for key in keys:
            node = node.get(key, {})
        names = [n for part in [node, *node.get("anyOf", [])] for n in part.get("enum", [])]
        if place.endswith("/propertyNames"):
            names = list(node.get("properties", {}))
        lists += bool(names)
        if use["kind"] == "columnType":
            types = names
            continue
        lost += [f"{name} at {place}" for name in names if name not in advice.known(doc, use["kind"])]
    check("has every name of a closed list of 0.7.6, with its kind", lists >= 20 and not lost, f"lists={lists} {lost[:5]}")

    rule = {**schema["$defs"]["column"]["properties"]["type"], "$defs": schema["$defs"]}
    validator = Draft202012Validator(rule)
    spoken = types + [t.upper() for t in types] + ["double precision", "timestamp with time zone", "timestamp without time zone"]
    spoken += [f"{t}(10, 2)" for t in types]
    unknown = [t for t in spoken if not validator.is_valid(t)]
    check("gives no advice for a column type of 0.7.6", len(types) > 50 and not unknown, f"{len(types)} types, {unknown[:5]}")


def _way_to(schema: Any, node: Any, place: str, keys: List[Any], rule: Any) -> Optional[List[str]]:
    """The places passed on the way to the rule of an error, also behind each `$ref`."""
    if len(keys) == 1 and node is rule:
        return []
    # jsonschema leaves $ref out of the way, and writes "if" before "then" and "else", which stand beside it.
    if keys and keys[0] == "if" and keys[1:2] in (["then"], ["else"]):
        keys = keys[1:]
    if keys and (isinstance(node, list) or (isinstance(node, dict) and keys[0] in node)):
        below = f"{place}/{keys[0]}"
        way = _way_to(schema, node[keys[0]], below, keys[1:], rule)
        if way is not None:
            return [below, *way]
    if isinstance(node, dict) and "$ref" in node:
        name = node["$ref"].rsplit("/", 1)[1]
        way = _way_to(schema, schema["$defs"][name], f"/$defs/{name}", keys, rule)
        if way is not None:
            return [f"/$defs/{name}", *way]
    return None


def every_advice_rule_has_a_case() -> None:
    print("\nadvice and the corpus:")
    from jsonschema import Draft202012Validator

    advice = _load_script("build_advice")
    _, schema, version = advice.build_advice()
    own = json.loads((REPO / "source" / "advice.json").read_text())
    validator = Draft202012Validator(schema)

    seen: set = set()
    made_up: set = set()
    for path in sorted((REPO / "tests" / _folder(version)).glob("*.json")):
        for case in json.loads(path.read_text())["cases"]:
            if not case["valid"]:
                continue
            for error in validator.iter_errors(case["contract"]):
                if error.schema.get("description"):
                    way = _way_to(schema, schema, "", list(error.absolute_schema_path), error.schema)
                    assert way is not None, f"no way to {list(error.absolute_schema_path)}"
                    seen.update(way)
                    made_up.update(way if "tool" in case else ())
    wanted = set(own["places"]) | set(own["rules"])
    check(
        "every place and every rule of advice.json gives advice in a case",
        len(wanted) > 30 and not wanted - seen,
        f"{len(wanted)} wanted, none for {sorted(wanted - seen)}",
    )
    check(
        "every place that takes a new name has one that is made up, for tools",
        len(own["places"]) > 20 and not set(own["places"]) - made_up,
        f"none for {sorted(set(own['places']) - made_up)}",
    )


def _messages_no_case_names(schema: Dict[str, Any], version: str) -> List[str]:
    """What ``schema`` says about the refused contracts of ``version`` beside the errors that the cases name."""
    from jsonschema import Draft202012Validator

    runner = _load_script("run", REPO / "conformance")
    validator = Draft202012Validator(schema)
    found = []
    for path in sorted((REPO / "tests" / _folder(version)).glob("*.json")):
        for case in json.loads(path.read_text())["cases"]:
            for error in validator.iter_errors(case["contract"]) if not case["valid"] else ():
                if not any(runner._matches(named, [runner._observed(error)]) for named in case["errors"]):
                    found.append(f"{path.name}, {case['description']}: {error.message[-120:]}")
    return found


def one_mistake_gives_one_message() -> None:
    print("\nmessages about refused contracts:")
    builder = _load_script("build_schema")
    version = builder.version_of_the_source()
    found = _messages_no_case_names(builder.build(), version)
    check("each refused case names everything the schema complains about", not found, "; ".join(found[:3]))

    outputs = ["if", "anyOf", 0, "properties", "exposes"]
    build = ["if", "anyOf", 1, "properties", "build"]
    builds = ["if", "anyOf", 2, "properties", "builds"]
    for name, place, part in (
        ("outputs that are no list look like a gap", outputs, "type"),
        ("an output without an extension looks like a gap", [*outputs, "contains", "required"], "extensions"),
        ("an output of any kind looks like a gap", [*outputs, "contains", "properties"], "kind"),
        ("a build that is only a word looks like a gap", build, "type"),
        ("a build without an extension looks like a gap", [*build, "required"], "extensions"),
        ("builds that are no list look like a gap", builds, "type"),
        ("a build in the list that is only a word looks like a gap", [*builds, "contains"], "type"),
        ("a build in the list without an extension looks like a gap", [*builds, "contains", "required"], "extensions"),
        ("a number is told that it has a control character", ["$defs", "columnType", "not"], "type"),
    ):
        schema = builder.build()
        node = schema
        for step in place:
            node = node[step]
        if isinstance(node, list):
            node.remove(part)
        else:
            del node[part]
        check(f"notices when {name}", bool(_messages_no_case_names(schema, version)))


def runners_notice_a_wrong_advice() -> None:
    print("\nrunners and the advice of a case:")

    root = sandbox()
    work = _load_script("build_schema", root / "scripts").version_in_work()
    file = root / "tests" / _folder(work) / "advice-rules.json"
    pristine = file.read_text()
    secret = "not-a-real-password"
    written = "a password written in the connection"
    nobody = {"pointer": "/nowhere", "id": "unknown-name"}

    node = shutil.which("node")
    with_node = bool(node) and (root / "conformance" / "node_modules").is_dir()
    if with_node:
        for script in ("build_schema", "build_advice"):
            run(root, f"scripts/{script}.py", "--out", "out")

    def javascript() -> subprocess.CompletedProcess:
        return subprocess.run([node, str(root / "conformance" / "run.mjs"), "out"], capture_output=True, text=True, cwd=root)

    def change(description: str, **members: Any) -> None:
        edit_json(file, lambda d: {**d, "cases": [{**c, **members} if c["description"] == description else c for c in d["cases"]]})

    if with_node:
        r = javascript()
        check("the runner in JavaScript accepts the corpus as shipped", r.returncode == 0, f"exit={r.returncode} {r.stdout[-300:]}")
    else:
        print("  skip  the runner in JavaScript: it needs node and conformance/node_modules")

    for label, advice, words in (
        ("advice that a case does not name", [], "not declared"),
        ("advice that a case names and nobody gives", [{"pointer": "/build/properties/source/connection/password", "id": "secret-without-reference"}, nobody], "declared but missing"),
    ):
        change(written, advice=advice)
        r = run(root, "conformance/run.py", "--version", work)
        check(
            f"the runner notices {label}, and prints no value",
            r.returncode == 1 and words in r.stdout and written in r.stdout and secret not in r.stdout + r.stderr,
            f"exit={r.returncode} {r.stderr[-300:]}",
        )
        if with_node:
            r = javascript()
            check(
                f"the runner in JavaScript notices {label}, and prints no value",
                r.returncode == 1 and written in r.stdout and secret not in r.stdout + r.stderr,
                f"exit={r.returncode} {r.stderr[-300:]}",
            )
        file.write_text(pristine)

    def refused(label: str, words: str, *args: str) -> None:
        r = run(root, "conformance/run.py", "-q", *args)
        check(f"refuses {label}", r.returncode == 2 and words in r.stderr, f"exit={r.returncode} {r.stderr[-300:]}")

    for label, members, words in (
        ("advice that is no list", {"advice": {}}, "must be a list"),
        ("advice with another member", {"advice": [{**nobody, "detail": "x"}]}, "exactly 'pointer' and 'id'"),
        ("advice without an id", {"advice": [{"pointer": ""}]}, "exactly 'pointer' and 'id'"),
        ("advice with a pointer of another form", {"advice": [{"pointer": "x", "id": "unknown-name"}]}, "must be a list"),
        ("the same advice twice", {"advice": [nobody, nobody]}, "twice"),
        ("advice for a contract that is not valid", {"valid": False, "errors": [{"keyword": "type"}]}, "cannot declare advice"),
        ("a tool without what it stops", {"tool": {"unknown": ["/id"]}}, "exactly 'unknown' and 'stops'"),
        ("a tool that stops something else", {"tool": {"unknown": ["/id"], "stops": ["delete"]}}, "list of run, publish, access"),
        ("a tool with nothing that is unknown", {"tool": {"unknown": [], "stops": []}}, "at least one pointer"),
        ("a tool with a place that is no pointer", {"tool": {"unknown": ["nonsense"], "stops": []}}, "no pointer to a place"),
        ("a tool with a place that is not there", {"tool": {"unknown": ["/exposes/7"], "stops": []}}, "nothing at '/exposes/7'"),
    ):
        change(written, **members)
        refused(label, words, "--version", work)
        file.write_text(pristine)

    edit_json(
        root / "tests" / "0.7.6" / "envelope.json",
        lambda d: {**d, "cases": [{**c, "advice": []} if c["valid"] else c for c in d["cases"]]},
    )
    refused("advice for a version without advice", "only the version of the source has advice", "--version", "0.7.6")

    if with_node:
        (root / "out" / f"fluid-advice-{work}.json").unlink()
        r = javascript()
        check("the runner in JavaScript ends with exit 2 without the advice", r.returncode == 2 and "advice" in r.stderr, f"exit={r.returncode}")
    shutil.rmtree(root, ignore_errors=True)


# --------------------------------------------------------------------------
# the shared extensions
# --------------------------------------------------------------------------


MADE_UP = "meta-draft1"
WAITS = "meta-draft2"
WAITS_LONGER = "meta-draft3"


def _with_made_up_extension(root: Path, made_up: str = MADE_UP, not_before: Optional[str] = None) -> Path:
    """Add a small shared extension with its cases to a copy of the repository. Returns the file of its schema."""
    builder = _load_script("build_schema", root / "scripts")
    schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$comment": "Owner: the tests.",
        "title": f"{made_up}, edition 1",
        "properties": {"exposes": {"items": {"properties": {"extensions": {"properties": {made_up: {"$ref": "#/$defs/ofOutput"}}}}}}},
        "$defs": {
            "ofOutput": {"required": ["note"], "properties": {"note": {"$ref": "#/$defs/text"}}},
            "text": {"$ref": "#/$defs/oneLine", "pattern": "[^ ]", "allOf": [{"not": {"pattern": "[\u202e]"}}]},
            "oneLine": builder.build()["$defs"]["oneLine"],
        },
    }
    at = f"/exposes/0/extensions/{made_up}"
    first = json.loads((root / "tests" / "0.7.6" / "envelope.json").read_text())["cases"][0]["contract"]
    cases = []
    for name, extension, error in (
        ("a note", {"note": "x"}, None),
        ("no note", {}, {"pointer": at, "keyword": "required", "detail": "note"}),
        ("a blank note", {"note": " "}, {"pointer": f"{at}/note", "keyword": "pattern"}),
        ("a note that is a number", {"note": 1}, {"pointer": f"{at}/note", "keyword": "type"}),
        ("a note with a character that nobody sees", {"note": "x\u202e"}, {"pointer": f"{at}/note", "keyword": "not"}),
    ):
        contract = copy.deepcopy(first)
        contract["exposes"][0]["extensions"] = {made_up: extension}
        cases.append({"description": name, "contract": contract, "valid": error is None, **({"errors": [error]} if error else {})})
    for folder, content in (
        ("source", schema),
        ("tests", {"corpusVersion": builder.version_of_the_source(), "group": made_up, "description": "x", "cases": cases}),
    ):
        path = root / folder / "extensions" / f"{made_up}.json"
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(content))
    _listed("names", made_up, kinds=["extension"], **({"notBefore": not_before} if not_before else {}))(root / "source")
    # Once a preview is published, a new name needs a new edition of the register, and so of the advice.
    for file in ("register.json", "advice.json") if not not_before else ():
        edit_json(root / "source" / file, lambda d: {**d, "edition": d["edition"] + 1})
    return root / "source" / "extensions" / f"{made_up}.json"


def _extension_mistakes(name: str) -> List[Tuple[str, Callable[[Path], None], List[str]]]:
    """(name, edit of source/extensions, words the message must hold)."""
    file = f"{name}.json"

    def edit(change: Callable[[Dict[str, Any]], Any]) -> Callable[[Path], None]:
        return _source_edit(file, change)

    return [
        ("a file that is no object", lambda s: (s / file).write_text("[]"), [file, "must be an object"]),
        ("a name that the core does not accept", lambda s: (s / file).rename(s / "two words.json"), ["'two words'", "no name"]),
        ("a title without an edition", edit(lambda d: d.update({"title": name})), [file, "edition <number>"]),
        ("a title with another name", edit(lambda d: d.update({"title": "x, edition 1"})), [file, "title must be"]),
        ("an extension without an owner", edit(lambda d: d.update({"$comment": "See the page."})), [file, "Owner: "]),
        ("an address", edit(lambda d: d.update({"$id": "https://example.com/x.json"})), [file, "no $id"]),
        ("definitions that are a list", edit(lambda d: d.update({"$defs": []})), [file, "$defs must be an object"]),
        ("a definition that nothing uses", edit(lambda d: d["$defs"].update({"orphan": {}})), [file, "'orphan' is not used"]),
        ("a definition that is missing", edit(lambda d: d["$defs"].pop("oneLine") and None), [file, "'oneLine' is not defined"]),
        ("another oneLine than the one of the core", edit(lambda d: d["$defs"]["oneLine"].update({"not": {"pattern": "[\n]"}})), [file, "oneLine", "the core"]),
        ("a pattern with a part that is not simple", edit(lambda d: d["$defs"]["text"].update({"pattern": "\\S"})), [file, "/$defs/text", "every language"]),
        ("a condition that does not require what it tests", edit(lambda d: d.update({"if": {"properties": {"a": {}}}, "then": {}})), [file, "does not require"]),
    ]


# Parts of a shared extension that no case can miss, because of the core or for later.
NO_CASE_CAN_NOTICE: Dict[str, set] = {
    "agent-memory-draft1": {
        "/properties/environments/additionalProperties additionalProperties",
        "/properties/environments/additionalProperties/additionalProperties $ref",
    },
    "agent-access-draft1": {
        "/properties/environments/additionalProperties additionalProperties",
        "/properties/environments/additionalProperties/additionalProperties $ref",
    },
    "agent-context-draft1": {
        # The core refuses an output that has neither a contract nor an extension.
        "/properties/exposes/items/allOf/0/if required",
        # An environment has no other place for extensions today.
        "/properties/environments/additionalProperties additionalProperties",
        "/properties/environments/additionalProperties/additionalProperties $ref",
    },
}


def _parts_of(rule: Dict[str, Any]) -> List[Tuple[str, Any]]:
    """Every keyword of a rule, and every entry of a keyword that lists something."""
    parts: List[Tuple[str, Any]] = []
    for key, value in rule.items():
        if key in ("$schema", "$comment", "$defs", "title", "description", "examples"):
            continue
        parts.append((key, None))
        if key in ("required", "enum", "type", "dependentRequired") and not isinstance(value, str) and len(value) > 1:
            parts += [(key, entry) for entry in value]
    return parts


def _without(schema: Dict[str, Any], place: str, key: str, entry: Any) -> Dict[str, Any]:
    changed = copy.deepcopy(schema)
    node: Any = changed
    for step in place.split("/")[1:]:
        node = node[int(step)] if isinstance(node, list) else node[step]
    if entry is None:
        del node[key]
    elif isinstance(node[key], dict):
        del node[key][entry]
    else:
        node[key].remove(entry)
    return changed


def shared_extensions_are_checked() -> None:
    print("\nshared extensions:")

    root = sandbox()
    _with_made_up_extension(root)
    source, tests = root / "source" / "extensions", root / "tests" / "extensions"
    names = sorted(path.stem for path in source.glob("*.json"))
    pristine = {path: path.read_bytes() for folder in (source, tests) for path in folder.glob("*.json")}

    def restore() -> None:
        for path in [*source.glob("*.json"), *tests.glob("*.json")]:
            path.unlink()
        for path, data in pristine.items():
            path.write_bytes(data)

    r = run(root, "scripts/build_schema.py", "--out", "out")
    written = sorted(path.name for path in (root / "out").glob("fluid-extension-*.json"))
    unseen = [path.name for path in (root / "out").glob("*.json") if any(not c.isprintable() and c != "\n" for c in path.read_text())]
    check("--out writes no character that a person cannot see", not unseen, f"{unseen}")
    check("--out writes every shared extension", bool(names) and r.returncode == 0 and written == [f"fluid-extension-{n}.json" for n in names], f"exit={r.returncode} {written}")
    for name, edit, words in _extension_mistakes(MADE_UP):
        edit(source)
        r = run(root, "scripts/build_schema.py")
        check(f"refuses {name}", r.returncode == 1 and "Traceback" not in r.stderr and all(w in r.stderr for w in words), f"exit={r.returncode} {r.stderr[-300:]}")
        restore()

    (source / "not-registered.json").write_text("{}")
    r = run(root, "scripts/build_advice.py")
    check("a shared extension is in the register", r.returncode == 1 and "'not-registered'" in r.stderr, f"exit={r.returncode} {r.stderr[-300:]}")
    restore()

    def corpus() -> subprocess.CompletedProcess:
        return run(root, "conformance/run.py", "--group", MADE_UP)

    cases = tests / f"{MADE_UP}.json"
    for label, change, code, words in (
        ("a wrong verdict", lambda d: d["cases"][0].update({"valid": False, "errors": [{"keyword": "type"}]}), 1, "accepted it"),
        ("a contract that the core refuses", lambda d: d["cases"][0]["contract"].pop("name"), 1, "the core and not the extension"),
        ("a contract that is not consistent", lambda d: d["cases"][0]["contract"].update({"requiredExtensions": ["com.example.x"]}), 1, "the core and not the extension"),
        ("cases for another version", lambda d: d.update({"corpusVersion": "0.7.6"}), 2, "corpusVersion"),
    ):
        edit_json(cases, lambda d: change(d) and None or d)
        r = corpus()
        check(f"the runner notices {label}", r.returncode == code and words in r.stdout + r.stderr, f"exit={r.returncode} {r.stdout[-300:]} {r.stderr[-300:]}")
        restore()
    cases.unlink()
    r = corpus()
    check("the runner needs cases for each shared extension", r.returncode == 2 and "no cases for the shared extension" in r.stderr, f"exit={r.returncode} {r.stderr[-300:]}")

    # Take out one part at a time. A case must notice.
    builder = _load_script("build_schema")
    runner = _load_script("mutation_coverage", REPO / "conformance")  # it has what run.py offers, and finds its files
    for name, schema in builder.extensions().items():
        listed = runner.load_corpus(builder.version_of_the_source(), False, extension=name)
        tried, missed = 0, set()
        for place, rule in builder.rules_in(schema, ""):
            for key, entry in _parts_of(rule) if not place.startswith("/$defs/oneLine") else []:
                tried += 1
                own = runner._build_validators(_without(schema, place, key, entry))
                if all(runner.run_case(case, own)["ok"] for case in listed):
                    missed.add(f"{place} {key}" + (f" {entry}" if entry is not None else ""))
        expected = NO_CASE_CAN_NOTICE.get(name, set())
        check(f"a case notices each part of {name}", tried > 50 and missed == expected, f"{tried} parts, missed {sorted(missed ^ expected)}")
    shutil.rmtree(root, ignore_errors=True)


# --------------------------------------------------------------------------
# the rules of consistency
# --------------------------------------------------------------------------


# One change at a time to conformance/consistency.py. A case must notice each.
RULES_GONE_WRONG = (
    ("the tilde in a pointer", '.replace("~", "~0")', ""),
    ("the slash in a pointer", '.replace("/", "~1")', ""),
    ("the member build", '    if "build" in contract:\n', "    if False:\n"),
    ("the member builds", '    yield from _list(("", contract), "builds")\n', ""),
    ("builds without an id", "value is not None and value in seen", "value in seen"),
    ("extensions of the contract", "    yield contract\n    environments", "    environments"),
    ("extensions of an environment", "    yield from environments\n", ""),
    ("outputs of an environment", "for owner in [contract, *environments]", "for owner in [contract]"),
    ("extensions of an output", "            yield output\n", ""),
    ("extensions of a binding", '            yield output.get("binding", {})\n', ""),
    ("extensions of a column", "        yield node\n        yield from _columns(", "        yield from _columns("),
    ("columns of a struct", '*node.get("fields", []), ', ""),
    ("the element of an array", '("element", "key", "value")', '("key", "value")'),
    ("the key of a map", '("element", "key", "value")', '("element", "value")'),
    ("the value of a map", '("element", "key", "value")', '("element", "key")'),
    ("extensions of a build", "    yield from (build for _, build in _builds(contract))\n", ""),
    ("extensions of an input", '("consumes", "consumers")', '("consumers",)'),
    ("extensions of a consumer", '("consumes", "consumers")', '("consumes",)'),
    ("ids in an environment", "for environment in _environments(contract))]", "for environment in ())]"),
    ("ids of builds", '    yield from _same_id(builds, "id", "build-id")\n', ""),
    ("outputs of a build", "            if name not in known:", "            if False:"),
    ("outputs of a transformation", ', *_list(build, "transformations")', ","),
    ("a required extension", "        if name not in used:", "        if False:"),
    ("an output without a contract", 'if "contract" not in place[1]]', "if False]"),
    ("an output with a contract", 'if "contract" not in place[1]]', "]"),
    ("a build with sql", ' and "sql" not in build["properties"]', ""),
    ("a build without properties", '"properties" in build and "sql" not in build["properties"]', '"sql" not in build.get("properties", {})'),
    ("one required extension of several", "if not set(node", "if set(node"),
)


def rules_of_consistency_have_cases() -> None:
    print("\nrules of consistency:")

    root = sandbox()
    work = _load_script("build_schema", root / "scripts").version_in_work()
    rules = root / "conformance" / "consistency.py"
    file = root / "tests" / _folder(work) / "consistency.json"
    pristine, cases = rules.read_text(), file.read_text()

    def corpus() -> subprocess.CompletedProcess:
        return run(root, "conformance/run.py", "-q", "--version", work, "--group", "consistency")

    r = corpus()
    check("the cases pass as shipped", r.returncode == 0, f"exit={r.returncode} {r.stdout[-300:]} {r.stderr[-300:]}")
    named = {p["rule"] for c in json.loads(cases)["cases"] for p in c.get("problems", [])}
    known = set(_load_script("consistency", root / "conformance").RULES)
    check("each rule has a case, and no case names another rule", named == known, f"{sorted(named ^ known)}")

    for name, old, new in RULES_GONE_WRONG:
        assert old in pristine, f"{name}: {old!r} is not in consistency.py"
        rules.write_text(pristine.replace(old, new, 1))
        r = corpus()
        check(f"a case notices a wrong rule about {name}", r.returncode == 1 or "Error" in r.stderr, f"exit={r.returncode} {r.stdout[-200:]}")
    rules.write_text(pristine)

    first = json.loads(cases)["cases"][1]
    assert first["problems"], "the second case has a problem"
    for label, problems, code, words in (
        ("a problem that a case does not name", None, 1, "not declared"),
        ("a problem that is not there", [*first["problems"], {"pointer": "/nowhere", "rule": "build-id"}], 1, "declared but missing"),
        ("a rule that does not exist", [{"pointer": "", "rule": "nothing"}], 2, "no rule of consistency"),
        ("problems of another form", [{"pointer": "", "keyword": "enum"}], 2, "exactly 'pointer' and 'rule'"),
    ):
        doc = json.loads(cases)
        doc["cases"][1].pop("problems") if problems is None else doc["cases"][1].update({"problems": problems})
        file.write_text(json.dumps(doc))
        r = run(root, "conformance/run.py", "--version", work, "--group", "consistency")
        check(f"the runner notices {label}", r.returncode == code and words in r.stdout + r.stderr, f"exit={r.returncode} {r.stdout[-300:]}")
    file.write_text(cases)

    edit_json(
        root / "tests" / "0.7.6" / "envelope.json",
        lambda d: {**d, "cases": [{**c, "problems": first["problems"]} if c["valid"] else c for c in d["cases"]]},
    )
    r = run(root, "conformance/run.py", "-q", "--version", "0.7.6")
    check("refuses problems for a version without the rules", r.returncode == 2 and "has no rules" in r.stderr, f"exit={r.returncode} {r.stderr[-200:]}")
    shutil.rmtree(root, ignore_errors=True)


# The rule for environments with one mistake. Each has to fail a case.
ENVIRONMENTS_GONE_WRONG = (
    ("a list", "        return change\n", "        return [*value, *change] if isinstance(value, list) and isinstance(change, list) else change\n"),
    ("a null", "        return change\n", "        return value if change is None else change\n"),
    ("an object in an object", "_changed(value[name], new) if name in value else new", "new"),
    ("the place of an output", "outputs.get(output[\"exposeId\"], {})) for output in result", "next(iter(outputs.values()))) for output in result"),
    ("the order of the outputs", "for output in result[\"exposes\"]]", "for output in sorted(result[\"exposes\"], key=lambda o: list(outputs).index(o[\"exposeId\"]) if o[\"exposeId\"] in outputs else -1)]"),
    ("the member environments", ' if member != "environments"', ""),
    ("another platform", 'new["platform"] != old["platform"]', "False"),
    ("another format", 'new["format"] != old["format"]', "False"),
    ("what stays in another format", 'result["binding"]["location"] = new["location"]', 'result["binding"] = new'),
)


def the_rule_for_environments_has_cases() -> None:
    print("\nthe rule for environments:")

    root = sandbox()
    work = _load_script("build_schema", root / "scripts").version_in_work()
    rule = root / "conformance" / "environments.py"
    file = root / "tests" / _folder(work) / "environments.json"
    pristine, cases = rule.read_text(), file.read_text()

    def corpus() -> subprocess.CompletedProcess:
        return run(root, "conformance/run.py", "--version", work, "--group", "environments")

    r = corpus()
    check("the cases pass as shipped", r.returncode == 0, f"exit={r.returncode} {r.stdout[-300:]} {r.stderr[-300:]}")
    for name, old, new in ENVIRONMENTS_GONE_WRONG:
        assert old in pristine, f"{name}: {old!r} is not in environments.py"
        rule.write_text(pristine.replace(old, new, 1))
        r = corpus()
        check(f"a case notices a wrong rule about {name}", r.returncode == 1, f"exit={r.returncode} {r.stdout[-200:]} {r.stderr[-200:]}")
    rule.write_text(pristine)

    def with_first(change: Callable[[Dict[str, Any]], Any]) -> str:
        doc = json.loads(cases)
        change(doc["cases"][0])
        return json.dumps(doc)

    def only_elsewhere(case: Dict[str, Any]) -> None:
        """The extension that the contract requires is used in another environment only."""
        case["contract"]["requiredExtensions"] = ["com.example.checks"]
        case["contract"]["environments"]["dev"] = {"extensions": {"com.example.checks": {}}}
        case["applied"]["prod"]["requiredExtensions"] = ["com.example.checks"]

    for label, change, code, words in (
        ("another result", lambda c: c["applied"]["prod"].update({"name": "Another name"}), 1, "is not as declared"),
        ("a result that is not consistent", only_elsewhere, 1, "is not valid and consistent"),
        ("an environment that is not there", lambda c: c["applied"].update({"test": c["applied"]["prod"]}), 2, "has no environment 'test'"),
        ("a result with environments", lambda c: c["applied"]["prod"].update({"environments": {}}), 2, "has no member 'environments'"),
        ("no result", lambda c: c.update({"applied": {}}), 2, "at least one environment"),
        ("a result of a contract that is not valid", lambda c: c.update({"valid": False, "errors": [{"pointer": "", "keyword": "required"}]}), 2, "cannot declare 'applied'"),
    ):
        file.write_text(with_first(change))
        r = corpus()
        check(f"the runner notices {label}", r.returncode == code and words in r.stdout + r.stderr, f"exit={r.returncode} {r.stdout[-300:]} {r.stderr[-300:]}")
    shutil.rmtree(root, ignore_errors=True)


def an_environment_fits_the_contract() -> None:
    """What an environment may change, the contract has to have. Otherwise a tool has to refuse a valid contract when it applies the environment."""
    print("\nan environment and the contract:")

    schema = _load_script("build_schema").build()
    contract, definitions = schema["properties"], schema["$defs"]
    change = definitions["environmentConfig"]["properties"]
    metadata = change["metadata"]["properties"]
    for place, parts, whole in (
        ("the contract", change, contract),
        ("the metadata", metadata, contract["metadata"]["properties"]),
        ("the owner", metadata["owner"]["properties"], contract["metadata"]["properties"]["owner"]["properties"]),
        ("an output", change["exposes"]["items"]["properties"], definitions["expose"]["properties"]),
    ):
        # The extensions of the contract itself take more than those of an environment.
        other = [name for name, rule in parts.items() if name not in whole or ("$ref" in rule and name != "extensions" and rule["$ref"] != whole[name].get("$ref"))]
        check(f"{place} has each member that an environment may change, by the same rule", bool(parts) and not other, f"{other}")


# The rule for the advice about environments with one mistake. Each has to fail a case.
LOST_GONE_WRONG = (
    ("the encryption", 'if "encryption" in binding and', "if False and"),
    ("a contract that asks for no key", 'binding["encryption"].get("kms") != "none"', "True"),
    ("the key that the product makes", 'binding["encryption"].get("kms") != "none"', 'binding["encryption"].get("kms", "none") != "none"'),
    ("the grants", '("grants", "tags", "rowFilter")', '("tags", "rowFilter")'),
    ("the tags", '("grants", "tags", "rowFilter")', '("grants", "rowFilter")'),
    ("the row filter", '("grants", "tags", "rowFilter")', '("grants", "tags")'),
    ("a governance that limits nothing", 'if any(lake.get(part) for part in ("grants", "tags", "rowFilter")):', 'if "governance" in binding:'),
    ("the principals", 'if [] in binding.get("principals", {}).values():', "if False:"),
    ("principals that all have an identity", 'if [] in binding.get("principals", {}).values():', 'if binding.get("principals"):'),
    ("one principal of several", 'if [] in binding.get("principals", {}).values():', 'if {*map(str, binding.get("principals", {}).values())} == {"[]"}:'),
    ("the same platform", 'not in (old["platform"], "local")', 'not in ("local",)'),
    ("the machine where the tool runs", 'not in (old["platform"], "local")', 'not in (old["platform"],)'),
    ("a contract on that machine", 'if old and new and new["platform"] not in', 'if old and new and old["platform"] != "local" and new["platform"] not in'),
    ("what the environment names", "for member in _protection(old) if member not in new]", "for member in _protection(old)]"),
    ("the place of an output", 'bindings.get(output.get("exposeId"))', "list(bindings.values())[i]"),
    ("an output that is not there", 'bindings.get(output.get("exposeId"))', 'bindings[output.get("exposeId")]'),
    ("an output without an exposeId", 'bindings.get(output.get("exposeId"))', 'bindings.get(output["exposeId"])'),
    ("the tilde in a pointer", '.replace("~", "~0")', ""),
    ("the slash in a pointer", '.replace("/", "~1")', ""),
)


def the_advice_that_needs_code_has_cases() -> None:
    print("\nadvice that needs code:")

    root = sandbox()
    work = _load_script("build_schema", root / "scripts").version_in_work()
    rule = root / "conformance" / "environments.py"
    pristine = rule.read_text()
    folder = root / "tests" / _folder(work)
    cases = [c for path in sorted(folder.glob("*.json")) for c in json.loads(path.read_text())["cases"] if "advice" in c]
    ids = set(json.loads((root / "source" / "advice.json").read_text())["code"])

    def noticed(text: str) -> bool:
        """Whether a case has other advice than the rule in this text gives, or stops it."""
        made: Dict[str, Any] = {}
        exec(compile(text, str(rule), "exec"), made)
        for case in cases:
            try:
                given = made["lost"](case["contract"])
            except (KeyError, IndexError):
                return True
            if {(one["pointer"], one["id"]) for one in given} != {(one["pointer"], one["id"]) for one in case["advice"] if one["id"] in ids}:
                return True
        return False

    named = {one["id"] for c in cases for one in c["advice"]}
    check("the cases pass as shipped, and each id has one", len(ids) > 2 and not noticed(pristine) and ids <= named, f"{sorted(ids - named)}")
    for name, old, new in LOST_GONE_WRONG:
        assert pristine.count(old) == 1, f"{name}: {old!r} is not in environments.py once"
        check(f"a case notices a wrong rule about {name}", noticed(pristine.replace(old, new)))
    _, old, new = LOST_GONE_WRONG[0]
    rule.write_text(pristine.replace(old, new))
    r = run(root, "conformance/run.py", "--version", work, "--group", "advice-rules")
    check("the runner asks this rule too", r.returncode == 1 and "the advice is not as declared" in r.stdout, f"exit={r.returncode} {r.stdout[-300:]} {r.stderr[-200:]}")
    shutil.rmtree(root, ignore_errors=True)

    # What a new part means for the data, somebody has to decide.
    definitions = _load_script("build_schema").build()["$defs"]
    governance = definitions["bindingGovernance"]["properties"]
    for place, parts, protects, others in (
        ("a binding", definitions["binding"]["properties"], "encryption governance principals", "platform format location icebergConfig vectorConfig tags labels properties packaging serialization extensions"),
        ("the encryption", definitions["binding"]["properties"]["encryption"]["properties"], "kms", ""),
        ("the governance", governance, "lakeFormation", ""),
        ("the governance with Lake Formation", governance["lakeFormation"]["properties"], "grants tags rowFilter", "registerLocation bucketPolicy maskedViews"),
    ):
        new = set(parts) ^ {*protects.split(), *others.split()}
        check(f"each part of {place} is known here, as one that protects the data or one that does not", not new, f"{sorted(new)}: does it protect the data? Then environments.py counts it")


# Tools to test check_tool.py with. {example} is the path of the example tool.
TOOLS_UNDER_TEST = {
    "yes": "",
    "no": "import sys\nsys.exit(1)\n",
    "two": "import sys\nsys.exit(2)\n",
    "three": "import sys\nsys.exit(3)\n",
    # Accepts only when there is nothing to read.
    "stdin": "import sys\nsys.exit(3 if sys.stdin.read() else 0)\n",
    # Makes a folder beside the contract, and is the example tool.
    "folder": """import os, runpy, sys
os.mkdir(os.path.join(os.path.dirname(sys.argv[-1]), "output"))
sys.path.insert(0, os.path.dirname({example!r}))
sys.argv = [{example!r}, *sys.argv[1:]]
runpy.run_path({example!r}, run_name="__main__")
""",
    "noisy": "import sys\nprint('\\x1b[31mred\\x07\\x00 text\\x1b[0m')\nsys.exit(1)\n",
    "slow": "import time\ntime.sleep(30)\n",
    # Stops itself on one contract, and is the example tool for every other one.
    "crash": """import json, os, runpy, signal, sys
target, path = sys.argv[1], sys.argv[-1]
if json.load(open(path)) == json.load(open(target)):
    os.kill(os.getpid(), signal.SIGTERM)
sys.path.insert(0, os.path.dirname({example!r}))
sys.argv = [{example!r}, *sys.argv[2:]]
runpy.run_path({example!r}, run_name="__main__")
""",
}


def the_example_tool_shows_no_secret_and_ends() -> None:
    """People start their own tool from conformance/example_tool.py. So its mistakes would come back in theirs."""
    print("\nthe example tool:")

    root = sandbox()
    version = _load_script("build_schema", root / "scripts").version_of_the_source()
    run(root, "scripts/publish.py")
    secret = "FAKE-S3cret-Pa55word"
    output = {"exposeId": "trips", "kind": "table", "contract": {"schema": [{"name": "id", "type": "string"}]}, "binding": {"platform": "local", "format": "csv", "location": {"path": "trips.csv"}}}
    start = {"fluidVersion": version, "kind": "DataProduct", "id": "bike.trips", "name": "Bike trips", "metadata": {"owner": {"team": "bike-data"}}, "exposes": [output]}
    registry = {"schema_registry": {"url": "https://registry.example.com", "auth": {"secretRef": secret}}}
    source = {"kind": "kafka", "mode": "streaming", "connection": {"secretRef": "env://KAFKA"}, "streams": ["trips"]}
    build = {"id": "load", "pattern": "acquisition", "engine": "kafka-connect", "properties": {"source": source, "sink": {"format": "iceberg"}, "kafka-connect": registry}}
    at = "/builds/0/properties/kafka-connect/schema_registry/auth/secretRef"

    def says(name: str, text: Any, code: int, *words: str, file: str = "contract.yaml", never: str = secret) -> None:
        path = root / file
        path.write_text(text if isinstance(text, str) else json.dumps(text))
        try:
            r = subprocess.run([PYTHON, str(root / "conformance" / "example_tool.py"), str(path)], capture_output=True, text=True, cwd=root, timeout=60)
        except subprocess.TimeoutExpired:
            check(name, False, "no end after 60 seconds")
            return
        said = r.stdout + r.stderr
        check(name, r.returncode == code and all(word in said for word in words) and never not in said, f"exit={r.returncode} {said[-300:]}")

    says("a contract that is right gets no advice for nothing", start, 0, "right", never="advice")
    says("a password in place of a reference gets advice", {**start, "builds": [build]}, 0, "right", "advice:", f"{at}: unknown-secret-address")
    says("and 0.7.7 refuses it, without a word of the password", {**start, "fluidVersion": "0.7.7", "builds": [build]}, 1, "not right", f"{at}: ")
    lake = {**output, "binding": {"platform": "aws", "format": "csv", "location": {"bucket": "acme-lake", "path": "trips"}, "encryption": {"kms": "product"}}}
    table = {"platform": "gcp", "format": "bigquery_table", "location": {"project": "acme-prod", "dataset": "bikes", "table": "trips"}}
    moved = {**start, "exposes": [lake], "environments": {"prod": {"exposes": [{"exposeId": "trips", "binding": table}]}}}
    says("an environment on another platform that loses the key gets advice", moved, 0, "right", "advice:", "/environments/prod/exposes/0/binding: lost-encryption. The contract sets")
    says("and the first preview has no such advice, because a key stays there", {**moved, "fluidVersion": "0.8.0-preview.1"}, 0, "right", never="lost-")
    says("a refused value is not shown, only its place and the rule", {**start, "builds": [{**build, "outputs": secret}]}, 1, '/builds/0/outputs: type "array"')
    says("a line of YAML that cannot be read is not shown", f"id: a\npassword: {secret}: x\n", 2, "cannot read", "line 2, column ")
    says("nor one of JSON", f'{{"id": "a",\n "password": "{secret}" "x"}}', 2, "cannot read", "line 2, column ", file="contract.json")
    says("nor a version that is no text", f"id: a\nfluidVersion:\n  password: {secret}\n", 1, "not right", "/fluidVersion: ")
    glued = {**start, "exposes": [{**output, "labels": "HERE"}]}
    says("nor a name that is a value by mistake", json.dumps(glued).replace('"HERE"', f"{{password:{secret}}}"), 1, "/exposes/0/labels/*: type")
    twice = {"exposes": [{"exposeId": "trips"}, {"exposeId": "trips"}]}
    says("also when one of the five rules finds the mistake", {**start, "environments": {f"password:{secret}": twice}}, 1, "/environments/*/exposes/1/exposeId: rule output-id")
    says("a file that is nested too deep is no wrong contract", "[" * 100_000, 2, "RecursionError", file="contract.json")

    def nested(first: str, levels: int, each: str = "{{ name: c, type: struct, fields: [{} ] }}") -> str:
        """Columns inside of columns: ten aliases of the level below, on each level."""
        lines = [f"  com.example.columns:\n    c0: &c0 {first}"]
        lines += [f"    c{i}: &c{i} " + each.format(", ".join([f"*c{i - 1}"] * 10)) for i in range(1, levels)]
        head = [f"{key}: {json.dumps(value)}" for key, value in start.items() if key != "exposes"]
        tail = ["exposes:", "  - exposeId: trips", "    kind: table", f"    contract: {{ schema: [*c{levels - 1}] }}", f"    binding: {json.dumps(output['binding'])}"]
        return "\n".join([*head, "extensions:", *lines, *tail])

    column = "{ name: c, type: string }"
    says("a few aliases are fine", nested(column, 3), 0, "right")
    for name, text in (
        ("whose aliases stand for billions of values", nested(column, 10)),
        ("with an alias inside of its own node", nested("{ name: c, type: struct, fields: [*c0] }", 1)),
        ("with a list of pairs in a list of pairs", nested(column, 10, "!!pairs [ {} ]").replace("*c", "a: *c")),
        ("with merge keys on ten levels", nested(column, 10, "{{ <<: [{}] }}")),
        ("with a long text and many aliases of it", nested("{ name: c, type: string, description: &d " + "x" * 50_000 + ", tags: [" + ", ".join(["*d"] * 200) + "] }", 1)),
    ):
        says(f"a small file {name} ends at once", text, 2, "TooLarge")
    says("so does a JSON file with too many values", {**start, "requiredExtensions": [1, "a"] * 30_000}, 2, "TooLarge", file="contract.json")

    rules = root / "conformance" / "consistency.py"
    kept = rules.read_text()
    rules.write_text(kept + "\n\ndef problems(contract):\n    raise ValueError(contract)\n")
    says("a crash does not show what the tool was working on", {**start, "labels": {"note": secret}}, 2, "ValueError")
    rules.write_text(kept)
    (root / "schema" / version / "advice.json").unlink()
    says("without the file with the advice, the tool says that it did not check it", start, 0, "right", "not checked")
    says("and 0.7.7 has none", {**start, "fluidVersion": "0.7.7"}, 0, "right", never="advice")
    shutil.rmtree(root, ignore_errors=True)


def the_examples_on_the_pages_are_checked() -> None:
    print("\nexamples on the pages:")

    root = sandbox()
    shutil.copy(REPO / "README.md", root / "README.md")
    shutil.copytree(REPO / "docs", root / "docs", ignore=shutil.ignore_patterns(".vuepress", "node_modules"))

    r = run(root, "scripts/check-examples.py")
    check("passes on the pages as they are", r.returncode == 0 and " 0 errors" in r.stdout, f"exit={r.returncode} {(r.stdout + r.stderr)[-600:]}")

    text = (root / "docs" / "schema" / "minimal-contract.md").read_text()
    whole = text.split("```yaml\n")[1].split("```")[0]

    def block(source: str, mark: str = "") -> str:
        return (f"<!-- fluid-check: {mark} -->\n" if mark else "") + f"```yaml\n{source}```\n"

    into = "merge-into=minimal@0.7.7"
    mistakes = [
        ("a wrong whole contract", block(whole.replace("kind: DataProduct", "kind: Nothing")), 1, "/kind:"),
        ("a wrong merged block", block("tags: 7\n", into), 2, "/tags:"),
        ("a block that should be invalid and is valid", block("tags: [a]\n", f"{into} expect-invalid=tags"), 2, "The result is valid"),
        ("a block that is refused at another place", block("tags: 7\n", f"{into} expect-invalid=kind"), 2, "Refused is:"),
        ("a block that should be invalid without saying where", block("tags: 7\n", f"{into} expect-invalid"), 2, "unknown word"),
        ("a mark for nothing but comments", block("# tags: 7\n", into), 2, "nothing but comments"),
        # Whatever stands before a block, it is read or it is an error.
        ("a block in a quote", "> ```yaml\n> tags: 7\n> ```\n", 1, "is not checked"),
        ("a block behind a list mark", "- ```yaml\n  tags: 7\n  ```\n", 1, "is not checked"),
        ("a block after another one behind a list mark", "- ```bash\n  make\n  ```\n\n" + block("tags: 7\n"), 5, "is not checked"),
        ("a block after a line that only looks like a fence", "    ```text\n\n" + block("tags: 7\n"), 3, "is not checked"),
        ("a block after code in a line", "```one line``` is code.\n\n" + block("tags: 7\n"), 3, "is not checked"),
        ("a block after a comment with a fence", "<!--\n```text\n-->\n\n" + block("tags: 7\n"), 5, "is not checked"),
        ("a block for the one before it, which is skipped", block("tags: [a]\n", into) + block("tags: [b]\n", "skip, a reason") + block("tags: [c]\n", "merge-into=prev"), 10, "no block before this one"),
        ("a block without a mark", block("tags: [a]\n"), 1, "Add a mark"),
        ("a skip without a reason", block("tags: [a]\n", "skip"), 2, "needs a reason"),
        ("an unknown word", block("tags: [a]\n", f"{into} schema-only"), 2, "unknown word"),
        ("a mark without a block", f"<!-- fluid-check: {into} -->\n\nText.\n", 1, "no YAML block"),
        ("a key that is there twice", block("tags: [a]\ntags: [b]\n", into), 2, "there twice"),
        ("a contract that is not consistent", block(whole.replace('"0.7.7"', '"0.8.0-preview.1"') + "builds: [{ id: a, pattern: embedded-logic, engine: sql, properties: { sql: SELECT 1 } }, { id: a, pattern: embedded-logic, engine: sql, properties: { sql: SELECT 1 } }]\n"), 1, "same id"),
    ]
    # One page for each mistake, and one run for all of them.
    for number, (_, markdown, _, _) in enumerate(mistakes):
        (root / "docs" / f"made-up-{number}.md").write_text(markdown)
    r = run(root, "scripts/check-examples.py")
    check("exits with 1 for wrong examples", r.returncode == 1 and "Traceback" not in r.stderr, f"exit={r.returncode} {r.stderr[-600:]}")
    # An error is its file and line, and the indented lines under it.
    said = {entry.split(": ", 1)[0]: entry for entry in re.split(r"\n(?=\S)", r.stdout)}
    for number, (name, _, line, words) in enumerate(mistakes):
        error = said.get(f"docs/made-up-{number}.md:{line}", "")
        check(f"rejects {name}, with file and line", words in error, error[-400:] or r.stdout[-600:])


def check_tool_judges_a_foreign_tool() -> None:
    print("\ntest your tool:")

    root = sandbox()
    work = _load_script("build_schema", root / "scripts").version_in_work()
    example = root / "conformance" / "example_tool.py"
    schemas = root / "built"
    run(root, "scripts/build_schema.py", "--out", str(schemas))
    tools = {name: root / f"{name}.py" for name in TOOLS_UNDER_TEST}
    for name, code in TOOLS_UNDER_TEST.items():
        tools[name].write_text(code.replace("{example!r}", repr(str(example))))
    cases = json.loads((root / "tests" / _folder(work) / "consistency.json").read_text())["cases"]
    right = [c for c in cases if c["valid"] and not c.get("problems")]
    wrong = [c for c in cases if c not in right]

    def judge(*command: str, group: str = "consistency", options: Tuple[str, ...] = (), version: str = work) -> subprocess.CompletedProcess:
        args = ["--version", version, "--group", group, "--jobs", "3", *options]
        return run(root, "conformance/check_tool.py", *args, *(["--", *command] if command else []))

    def told(r: subprocess.CompletedProcess) -> str:
        return f"exit={r.returncode} {r.stdout[-400:]} {r.stderr[-300:]}"

    def tool(name: str, *more: str) -> Tuple[str, ...]:
        return (PYTHON, str(tools[name]), *more)

    good = (PYTHON, str(example), "--schemas", str(schemas))

    r = judge(*tool("yes"))
    accepted = "your tool accepted it, and this contract is wrong: /" in r.stdout
    check("a tool that accepts everything is red", r.returncode == 1 and accepted and "accepted every contract" in r.stdout, told(r))
    r = judge(*tool("no"))
    check("a tool that refuses everything is red, with a hint", r.returncode == 1 and "Your tool refused every contract" in r.stdout, told(r))
    r = judge(*tool("three"))
    check("a tool that never answers is exit 2", r.returncode == 2 and "exit code 3" in r.stderr, told(r))
    r = judge(*tool("two"), group="version")
    check("the exit code 2 is no answer, and no refusal", r.returncode == 2 and "did not answer a single case" in r.stderr, told(r))
    command = [PYTHON, str(root / "conformance" / "check_tool.py"), "--version", work, "--group", "version", "--jobs", "3", "--", *tool("stdin")]
    r = subprocess.run(command, input="text\n", capture_output=True, text=True, cwd=root, timeout=120)
    check("a tool that reads stdin gets an end of file", r.returncode == 1 and bool(re.search(r"no answer: +0\n", r.stdout)), told(r))
    r = judge(*tool("folder", "--schemas", str(schemas)), group="version")
    check("a tool can write beside the contract", r.returncode == 0, told(r))
    r = judge(*tool("slow"), group="version", options=("--timeout", "0.3"))
    check("a tool that does not end is stopped", r.returncode == 2 and "did not end in 0.3 seconds" in r.stderr, told(r))

    target = root / "target.json"
    target.write_text(json.dumps(wrong[0]["contract"]))
    r = judge(*tool("crash", str(target), "--schemas", str(schemas)), options=("--json",))
    counted = f"wrong contracts refused:    {len(wrong) - 1} of {len(wrong)}" in r.stdout
    alone = f"right contracts accepted:   {len(right)} of {len(right)}" in r.stdout and re.search(r"no answer: +1\n", r.stdout)
    check("one crash is red, and it is no refusal", r.returncode == 1 and counted and bool(alone) and "SIGTERM" in r.stdout, told(r))

    for group in ("consistency", "metadata"):
        r = judge(*good, group=group)
        check(f"the example tool is right for {group}", r.returncode == 0 and "Every answer in this group is right." in r.stdout, told(r))
    places = _load_script("schema_versions", root / "scripts")
    stable = root / places.schema_path(_folder(work))
    stable.parent.mkdir()
    stable.write_text("{}")  # published, so a tool can know it
    r = judge(*good, group="version")
    published = set(places.versions_here())
    shutil.rmtree(stable.parent)
    others = json.loads((root / "tests" / _folder(work) / "version.json").read_text())["cases"]
    left = sum(str(c["contract"].get("fluidVersion")) in published for c in others)
    counted = f"left out:                   {left} " in r.stdout and f"{work}, {len(others) - left} cases" in r.stdout
    check("only contracts of another published version are left out", left > 0 and r.returncode == 0 and counted, told(r))
    r = judge(PYTHON, str(example), "{}", "--schemas", str(schemas), group="version")
    check("{} takes the path in the middle of a command", r.returncode == 0, told(r))

    text = example.read_text()
    line = "wrong = [f\"{place(p['pointer'].split('/')[1:])}: rule {p['rule']}\" for p in problems(contract)]"
    assert line in text, "the line of the example tool that reports the rules"
    example.write_text(text.replace(line, "wrong = []"))
    r = judge(*good)
    check("the example tool without the five rules is red", r.returncode == 1 and "two outputs have the same exposeId" in r.stdout, told(r))
    example.write_text(text)

    for label, r, words in (
        ("no command", run(root, "conformance/check_tool.py", "--version", work, "--"), "say which tool"),
        ("no --", judge(), "say which tool"),
        ("a program that is not there", judge("no-such-tool-anywhere"), "cannot start"),
        ("an unknown version", judge(*tool("no"), version="9.9.9"), "There are cases for: "),
        ("an unknown group", judge(*tool("no"), group="nothing"), "no case that counts"),
    ):
        check(f"exit 2 for {label}", r.returncode == 2 and words in r.stderr, told(r))

    kept = root / "kept"
    r = judge(*tool("noisy"), options=("--keep", str(kept), "--junit", str(root / "report.xml")))
    printed = r.stdout + r.stderr
    check("control characters do not reach the output", "last line: red text" in printed and not set(printed) & {"\x00", "\x07", "\x1b"}, told(r))
    import yaml

    contracts = [yaml.safe_load(path.read_text(encoding="utf-8")) for path in sorted(kept.glob("*.yaml"))]
    check("--keep writes the contracts of the wrong answers", contracts == [c["contract"] for c in right], f"{len(contracts)} files, {told(r)}")
    r = judge(*tool("noisy"), options=("--keep", str(kept)))
    check("exit 2 for a folder of --keep with files", r.returncode == 2 and "has files already" in r.stderr, told(r))
    r = judge(*tool("noisy"), options=("--junit", str(kept)))
    check("exit 2 for a folder as --junit", r.returncode == 2 and "is a folder" in r.stderr, told(r))
    empty = judge(PYTHON, str(example), "--schemas", str(kept), group="version")
    check("the example tool without a schema file gives no answer", empty.returncode == 2 and "no schema file" in empty.stderr, told(empty))

    required = json.loads((root / "tests" / "0.7.6" / "metadata.json").read_text())["cases"]
    optional = json.loads((root / "tests" / "optional" / "0.7.6" / "metadata.json").read_text())["cases"]
    r = judge(*tool("yes"), group="metadata", version="0.7.6", options=("--junit", str(root / "report.xml")))
    suite = ElementTree.parse(root / "report.xml").getroot()
    numbers = tuple(int(suite.attrib[name]) for name in ("tests", "failures", "skipped"))
    wanted = (len(required) + len(optional), sum(not c["valid"] for c in required), sum(not c["valid"] for c in optional))
    marked = len(suite.findall("testcase/skipped")) == wanted[2] > 0
    check("--junit counts the failures, and the optional cases as skipped", numbers == wanted and marked, f"{numbers} {wanted} {told(r)}")

    # The writer and the loader of the repository, in this process.
    kit = _load_script("check_tool", REPO / "conformance")
    changed = []
    every = kit.load_corpus(work, include_optional=True)
    from jsonschema import Draft202012Validator

    shared = _load_script("build_schema").extensions()
    empty_or_wrong = [
        f"{case['id']}: {name}"
        for case in every
        if kit.is_right(case)
        for name, schema in shared.items()
        if f'"{name}":' in json.dumps(case["contract"]) and not Draft202012Validator(schema).is_valid(case["contract"])
    ]
    check("a right case fits the schema of each shared extension it uses", bool(shared) and not empty_or_wrong, f"{empty_or_wrong}")
    for case in every:
        path = kit.write_contract(root, case["contract"], as_json=False)
        if json.dumps(yaml.safe_load(path.read_text(encoding="utf-8"))) != json.dumps(case["contract"]):
            changed.append(case["id"])
    check(f"the written YAML gives each contract of {work} back", bool(every) and not changed, f"{changed[:5]}")
    shutil.rmtree(root, ignore_errors=True)


# --------------------------------------------------------------------------
# soundness: "no breaking finding" must mean that nothing valid became invalid
# --------------------------------------------------------------------------


SOUNDNESS_SEED = 20261223
SOUNDNESS_PAIRS = 2500

_SCALARS: List[Any] = [None, True, False, -1, 0, 1, 2, 3, 4, 5, 6, 0.5, 1.5, 2.5]
_STRINGS = ["", "a", "b", "c", "ab", "ba", "abc", "aaaa", "1", "x1"]
SMALL_VALUES: List[Any] = _SCALARS + _STRINGS + [
    [], [1], [2], ["a"], ["ab"], [None], [True], [1, 1], [1, 2], [2, 4], ["a", "a"],
    ["a", "b"], [1, "a"], ["a", 1], [[1]], [[]], [{}], [{"a": 1}], [1, 2, 3], ["a", "b", "c"],
    {}, {"a": 1}, {"a": "a"}, {"a": "abc"}, {"a": None}, {"a": True}, {"a": []}, {"a": [1]},
    {"a": {}}, {"a": {"a": 1}}, {"a": {"b": "a"}}, {"b": 1}, {"b": "a"}, {"c": 2},
    {"ab": 1}, {"x1": "a"}, {"zz": 0}, {"a": 1, "b": 1}, {"a": "a", "b": "b"},
    {"a": 2, "c": "a"}, {"b": 2, "x1": 2}, {"a": 1, "b": 2, "c": 3},
]
_NAMES = ["a", "b", "c", "ab", "x1"]
_TYPES = ["null", "boolean", "integer", "number", "string", "array", "object"]
_PATTERNS = ["^a", "b$", "^[a-z]*$", "1", "^x"]


def _leaf(rng: random.Random, refs: List[str]) -> Any:
    pick = rng.randrange(14)
    if pick == 0:
        return rng.choice([True, False, {}])
    if pick == 1:
        return {"type": rng.choice([rng.choice(_TYPES), rng.sample(_TYPES, 2)])}
    if pick == 2:
        return {"enum": rng.sample(SMALL_VALUES, rng.randint(1, 4))}
    if pick == 3:
        return {"const": rng.choice(SMALL_VALUES)}
    if pick == 4:
        return {"pattern": rng.choice(_PATTERNS)}
    if pick == 5:
        return {rng.choice(["minLength", "maxLength", "minItems", "maxItems", "minProperties", "maxProperties"]): rng.randint(0, 3)}
    if pick == 6:
        return {rng.choice(["minimum", "maximum", "exclusiveMinimum", "exclusiveMaximum"]): rng.randint(-1, 4)}
    if pick == 7:
        return {"multipleOf": rng.choice([0.5, 1, 2, 4])}
    if pick == 8:
        return {"uniqueItems": rng.choice([True, False])}
    if pick == 9:
        return {"required": rng.sample(_NAMES, rng.randint(0, 2))}
    if pick == 10:
        return {"dependentRequired": {rng.choice(_NAMES): rng.sample(_NAMES, rng.randint(0, 2))}}
    if pick == 11 and refs:
        return {"$ref": rng.choice(refs)}
    return {"type": rng.choice(_TYPES)}


def _keyword(rng: random.Random, depth: int, refs: List[str]) -> Dict[str, Any]:
    """One random keyword with its value, subschemas included."""
    def sub() -> Any:
        return _schema(rng, depth - 1, refs)

    def subs() -> List[Any]:
        return [sub() for _ in range(rng.randint(1, 3))]

    def named() -> Dict[str, Any]:
        return {name: sub() for name in rng.sample(_NAMES, rng.randint(1, 2))}

    pick = rng.randrange(20)
    if pick == 0:
        return {"properties": named()}
    if pick == 1:
        return {"additionalProperties": rng.choice([True, False, sub()])}
    if pick == 2:
        return {"patternProperties": {rng.choice(_PATTERNS): sub()}}
    if pick == 3:
        return {rng.choice(["unevaluatedProperties", "unevaluatedItems"]): rng.choice([True, False, sub()])}
    if pick == 4:
        return {"prefixItems": subs()}
    if pick == 5:
        return {"items": sub()}
    if pick == 6:
        return {"propertyNames": sub()}
    if pick == 7:
        return {"contains": sub()}
    if pick == 8:
        return {rng.choice(["minContains", "maxContains"]): rng.randint(0, 2)}
    if pick in (9, 10, 11):
        return {["allOf", "anyOf", "oneOf"][pick - 9]: subs()}
    if pick == 12:
        return {"not": sub()}
    if pick == 13:
        return {"if": sub(), rng.choice(["then", "else"]): sub()}
    if pick == 14:
        return {rng.choice(["then", "else"]): sub()}
    if pick == 15:
        return {"dependentSchemas": named()}
    if pick == 16:
        return {"title": "t", "type": rng.choice(["object", "array", "string"])}
    leaf = _leaf(rng, refs)
    return leaf if isinstance(leaf, dict) else {"not": leaf}


def _schema(rng: random.Random, depth: int, refs: List[str]) -> Any:
    if depth <= 0 or rng.random() < 0.35:
        return _leaf(rng, refs)
    out: Dict[str, Any] = {}
    for _ in range(rng.randint(1, 3)):
        out.update(_keyword(rng, depth, refs))
    if rng.random() < 0.4:
        out["type"] = rng.choice(["object", "array", "string"])
    return out


def _mutate(rng: random.Random, schema: Any, depth: int, refs: List[str]) -> Any:
    """A changed copy: often a small step, so that some changes are safe ones."""
    if not isinstance(schema, dict) or not schema:
        return _schema(rng, depth, refs)
    out = copy.deepcopy(schema)
    key = rng.choice(sorted(out))
    value = out[key]
    how = rng.randrange(10)
    if how == 0:
        del out[key]
    elif how == 1 and depth > 0:
        out.update(_keyword(rng, depth, refs))
    elif how == 2 and depth > 0:
        out = {rng.choice(["allOf", "anyOf", "oneOf"]): [out, _schema(rng, depth - 1, refs)]}
    elif key in ("properties", "patternProperties", "dependentSchemas", "$defs"):
        name = rng.choice(sorted(value) or _NAMES)
        if key != "$defs" and rng.random() < 0.3:
            if rng.random() < 0.5:
                value.pop(name, None)
            else:
                value[rng.choice(_NAMES)] = _schema(rng, depth - 1, refs)
        else:
            if key == "$defs":
                # Keep the definitions free of loops, as `_pair` built them.
                refs = ["#/$defs/d0"] if name == "d1" else []
            value[name] = _mutate(rng, value.get(name, {}), depth - 1, refs)
    elif key in ("allOf", "anyOf", "oneOf", "prefixItems"):
        step = rng.randrange(4)
        if step == 0:
            rng.shuffle(value)
        elif step == 1 and len(value) > 1:
            value.pop(rng.randrange(len(value)))
        elif step == 2:
            value.append(_schema(rng, depth - 1, refs))
        else:
            at = rng.randrange(len(value))
            value[at] = _mutate(rng, value[at], depth - 1, refs)
    elif key in ("enum", "required"):
        if value and rng.random() < 0.5:
            value.pop(rng.randrange(len(value)))
        else:
            extra = rng.choice(SMALL_VALUES if key == "enum" else _NAMES)
            if extra not in value:
                value.append(extra)
    elif key == "dependentRequired":
        value[rng.choice(_NAMES)] = rng.sample(_NAMES, rng.randint(0, 2))
    elif key.startswith(("min", "max", "exclusive")) and isinstance(value, int):
        out[key] = max(0, value + rng.choice([-1, 1]))
    elif key == "$ref":
        out[key] = rng.choice(refs or [value])
    elif isinstance(value, (dict, bool)) and key != "uniqueItems":
        out[key] = _mutate(rng, value, depth - 1, refs)
    else:
        leaf = _leaf(rng, refs)
        out.update(leaf if isinstance(leaf, dict) else {"not": leaf})
    return out


def _pair(rng: random.Random) -> Tuple[Any, Any]:
    refs = ["#/$defs/d0", "#/$defs/d1"]
    # d0 refers to nothing and d1 to d0, so no reference loops in place. d2
    # recurses through a member, which always ends.
    defs = {"d0": _schema(rng, 2, []), "d1": _schema(rng, 2, refs[:1])}
    if rng.random() < 0.2:
        defs["d2"] = {"properties": {"a": {"$ref": "#/$defs/d2"}}, **_keyword(rng, 1, [])}
        refs.append("#/$defs/d2")
    body = _schema(rng, 3, refs)
    old = {**(body if isinstance(body, dict) else {"allOf": [body]}), "$defs": defs}
    new = old
    for _ in range(rng.choice([1, 1, 1, 2, 3])):
        new = _mutate(rng, new, 3, refs)
    if isinstance(new, dict):
        new.setdefault("$defs", copy.deepcopy(defs))
    return old, new


def _conditional_pair(rng: random.Random) -> Tuple[Any, Any]:
    """Two schemas that differ in an if/then/else, often by a narrower condition."""
    refs = ["#/$defs/d0", "#/$defs/d1"]
    defs = {"d0": _schema(rng, 1, []), "d1": _schema(rng, 1, [])}

    def changed(schema: Any, known: List[str]) -> Any:
        return _mutate(rng, schema, 1, known) if rng.random() < 0.4 else copy.deepcopy(schema)

    condition = {"$ref": refs[0]} if rng.random() < 0.5 else {"allOf": [_schema(rng, 1, refs)]}
    old: Dict[str, Any] = {"if": condition, "then": _schema(rng, 1, refs)}
    new: Dict[str, Any] = {"if": {**condition, **_keyword(rng, 1, refs)}, "then": changed(old["then"], refs)}
    if rng.random() < 0.3:
        old["else"] = _schema(rng, 1, refs)
        new["else"] = changed(old["else"], refs)
    beside = [_schema(rng, 1, refs) for _ in range(rng.randint(0, 2))]
    # A definition gets no reference here, so that none leads back to itself.
    new_defs = {name: changed(schema, []) for name, schema in defs.items()}
    return {"$defs": defs, "allOf": [old, *beside]}, {"$defs": new_defs, "allOf": [new, *copy.deepcopy(beside)]}


def soundness(seed: int, pairs: int, pair: Callable[[random.Random], Tuple[Any, Any]] = _pair) -> Tuple[int, str]:
    """(how many pairs were called compatible, the first counterexample or "")."""
    from jsonschema import Draft202012Validator

    compat = _load_script("check-compat")
    rng = random.Random(seed)
    accepted = 0
    for number in range(pairs):
        old, new = pair(rng)
        if _breaking(compat, old, new):
            continue
        accepted += 1
        before, after = Draft202012Validator(old), Draft202012Validator(new)
        for value in SMALL_VALUES:
            if before.is_valid(value) and not after.is_valid(value):
                return accepted, (
                    f"seed={seed} pair={number} value={json.dumps(value)}\n"
                    f"        old={json.dumps(old)}\n        new={json.dumps(new)}"
                )
    return accepted, ""


def compat_gate_is_sound() -> None:
    print("\ncompatibility gate, soundness on random schemas:")
    accepted, counterexample = soundness(SOUNDNESS_SEED, SOUNDNESS_PAIRS)
    check(
        f"no counterexample in {SOUNDNESS_PAIRS} random pairs (seed {SOUNDNESS_SEED})",
        not counterexample,
        counterexample,
    )
    # A gate that calls everything breaking would pass the check above.
    check(f"calls some of them compatible ({accepted})", accepted > SOUNDNESS_PAIRS // 20, f"accepted={accepted}")

    accepted, counterexample = soundness(SOUNDNESS_SEED, SOUNDNESS_PAIRS, _conditional_pair)
    check(f"no counterexample in {SOUNDNESS_PAIRS} random changes of a condition", not counterexample, counterexample)
    check(f"calls some of those compatible ({accepted})", accepted > SOUNDNESS_PAIRS // 20, f"accepted={accepted}")


# --------------------------------------------------------------------------
# the schema drift check must fail when the vendored copy and the reference
# release disagree
# --------------------------------------------------------------------------


def _fake_release(root: Path) -> Tuple[Path, Path]:
    """A local stand-in for a forge-cli release that matches schema/ exactly."""
    record = json.loads((root / "scripts" / "schema-versions.json").read_text())
    release = Path(tempfile.mkdtemp(prefix="fluid-meta-release-"))
    for version in record["synced"]:
        name = f"fluid-schema-{version}.json"
        shutil.copy(root / "schema" / name, release / name)
    preview = ", ".join(f'"{v}"' for v in record.get("preview", []))
    manager = release / "schema_manager.py"
    manager.write_text(
        "class FluidSchemaManager:\n"
        f"    PREVIEW_VERSIONS: FrozenSet[str] = frozenset({{{preview}}})\n"
    )
    return release, manager


def drift_gate_is_load_bearing() -> None:
    print("\nschema drift check:")
    record = json.loads((REPO / "scripts" / "schema-versions.json").read_text())
    newest = max(record["synced"], key=_load_script("schema_versions").version_key)

    def drift(root: Path, release: Path, manager: Path) -> subprocess.CompletedProcess:
        return run(
            root, "scripts/check-schema-drift.py",
            "--source-dir", str(release), "--schema-manager", str(manager),
        )

    root = sandbox()
    with_an_old_preview(root)
    release, manager = _fake_release(root)
    r = drift(root, release, manager)
    check("an identical release passes", r.returncode == 0, f"exit={r.returncode} {r.stderr[-300:]}")

    # 1. a byte of difference, even one that leaves the JSON equal
    target = release / f"fluid-schema-{newest}.json"
    target.write_bytes(target.read_bytes() + b"\n")
    r = drift(root, release, manager)
    check("catches a byte-level difference in a synced schema", r.returncode == 1, f"exit={r.returncode}")
    shutil.rmtree(release, ignore_errors=True)

    # 2. the release bundles a version this repo does not publish
    release, manager = _fake_release(root)
    *head, last = newest.split("-")[0].split(".")
    following = ".".join([*head, str(int(last) + 1)])
    shutil.copy(release / f"fluid-schema-{newest}.json", release / f"fluid-schema-{following}.json")
    r = drift(root, release, manager)
    check("catches a bundled version that is not vendored here", r.returncode == 1, f"exit={r.returncode}")
    shutil.rmtree(release, ignore_errors=True)

    # 3. the release promoted its preview to stable
    release, manager = _fake_release(root)
    manager.write_text("PREVIEW_VERSIONS: FrozenSet[str] = frozenset({})\n")
    r = drift(root, release, manager)
    check("catches a preview promoted to stable upstream", r.returncode == 1, f"exit={r.returncode}")

    # Python writes an empty set as frozenset(), and that is no unreadable one
    manager.write_text("PREVIEW_VERSIONS: FrozenSet[str] = frozenset()\n")
    r = drift(root, release, manager)
    check("reads an empty list of previews", r.returncode == 1 and "could not find" not in r.stderr, f"exit={r.returncode} {r.stderr[-200:]}")

    # 4. a schema manager it cannot read is an error, not a pass
    manager.write_text("PREVIEW = set()\n")
    r = drift(root, release, manager)
    check("refuses a release whose preview set it cannot read", r.returncode == 2, f"exit={r.returncode}")
    shutil.rmtree(release, ignore_errors=True)
    shutil.rmtree(root, ignore_errors=True)


# --------------------------------------------------------------------------
# the drift check is pinned: it fails closed on a malformed pin, never sends the
# token across a redirect, and a newer upstream release is advisory only
# --------------------------------------------------------------------------


def _load_drift_module():
    spec = importlib.util.spec_from_file_location(
        "check_schema_drift", REPO / "scripts" / "check-schema-drift.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def drift_pin_is_load_bearing() -> None:
    print("\nschema drift pin:")
    root = sandbox()
    versions = root / "scripts" / "schema-versions.json"
    pristine = versions.read_text()

    # Both of these are refused before any network access: a pin that is
    # missing or malformed must not fall back to "whatever is latest".
    for name, mutate in (
        ("a pin with no commit", lambda d: d["upstream"].pop("commit")),
        ("a pin with no ref", lambda d: d["upstream"].pop("ref")),
        ("a pin whose commit is not a full SHA", lambda d: d["upstream"].update(commit="93e78d4")),
        ("a pin whose ref is not a release tag", lambda d: d["upstream"].update(ref="main")),
        ("a pin whose ref could inject into a URL", lambda d: d["upstream"].update(ref="v0.18.1/../../x")),
    ):
        record = json.loads(pristine)
        mutate(record)
        versions.write_text(json.dumps(record, indent=2))
        r = run(root, "scripts/check-schema-drift.py")
        check(f"refuses {name}", r.returncode == 2, f"exit={r.returncode} {r.stderr[-200:]}")
    versions.write_text(pristine)

    for bad in ("main", "v1.2.3; echo pwned", "v1.2.3\n", "$(id)", "v1.2.3/../x"):
        r = run(root, "scripts/check-schema-drift.py", "--ref", bad)
        check(f"refuses --ref {bad!r}", r.returncode == 2, f"exit={r.returncode}")
    shutil.rmtree(root, ignore_errors=True)

    mod = _load_drift_module()
    check(
        "accepts a plain release tag, with and without the v",
        mod.validate_ref("v0.18.1", "t") == "v0.18.1" and mod.validate_ref("0.18.1", "t") == "0.18.1",
    )
    github = mod.GitHubRelease(
        "Agenticstiger/forge-cli", "fluid_build/schemas", "fluid_build/schema_manager.py",
        "v0.18.1", "93e78d4386c70b9e040283f9c5d98a89f901c986",
    )
    check(
        "a pinned run fetches by the commit, not the movable tag",
        "/93e78d4386c70b9e040283f9c5d98a89f901c986/" in github.url("0.7.5") and "v0.18.1" not in github.url("0.7.5"),
        github.url("0.7.5"),
    )

    # the token goes to api.github.com only, and never rides a redirect
    seen: List[urllib.request.Request] = []

    class _Response:
        def __enter__(self): return self
        def __exit__(self, *exc): return False
        def read(self): return b"{}"

    real_urlopen, real_token = urllib.request.urlopen, os.environ.get("GITHUB_TOKEN")
    urllib.request.urlopen = lambda req, timeout=None: seen.append(req) or _Response()
    os.environ["GITHUB_TOKEN"] = "meta-test-token"
    try:
        mod._get("https://api.github.com/repos/x/y/releases/latest")
        mod._get("https://raw.githubusercontent.com/x/y/z/file")
    finally:
        urllib.request.urlopen = real_urlopen
        if real_token is None:
            os.environ.pop("GITHUB_TOKEN", None)
        else:
            os.environ["GITHUB_TOKEN"] = real_token
    api, raw = seen
    check(
        "the token is sent unredirected: not among the headers a redirect copies",
        "Authorization" not in api.headers and api.unredirected_hdrs.get("Authorization") == "Bearer meta-test-token",
        f"headers={dict(api.headers)} unredirected={dict(api.unredirected_hdrs)}",
    )
    check(
        "the token is not sent to any other host",
        "Authorization" not in raw.headers and "Authorization" not in raw.unredirected_hdrs,
    )

    # --latest is advisory: exit 1 with the notice when a newer release exists,
    # exit 0 when the pin is the latest; the default (pinned) run never asks.
    root = sandbox()
    release, manager = _fake_release(root)
    record = json.loads((root / "scripts" / "schema-versions.json").read_text())
    pinned = record["upstream"]["ref"]
    mod.GitHubRelease = lambda *a, **k: mod.LocalDir(release, manager)
    try:
        mod.latest_release_tag = lambda repository: "v99.0.0"
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = mod.run_latest(record)
        check(
            "--latest reports a newer release and exits 1",
            code == 1 and "a newer forge-cli release exists" in out.getvalue(),
            f"exit={code}",
        )
        mod.latest_release_tag = lambda repository: pinned
        with contextlib.redirect_stdout(io.StringIO()):
            code = mod.run_latest(record)
        check("--latest exits 0 when the pinned release is the latest", code == 0, f"exit={code}")
    finally:
        shutil.rmtree(release, ignore_errors=True)
        shutil.rmtree(root, ignore_errors=True)


# --------------------------------------------------------------------------
# a download is tried again when the trouble can pass, and only then
# --------------------------------------------------------------------------


def _reply(body: bytes, length: int) -> http.client.HTTPResponse:
    """A real response that announces `length` bytes and then closes after `body`."""
    raw = f"HTTP/1.1 200 OK\r\nContent-Length: {length}\r\n\r\n".encode() + body

    class _Socket:
        def makefile(self, mode: str) -> io.BytesIO:
            return io.BytesIO(raw)

    response = http.client.HTTPResponse(_Socket())  # type: ignore[arg-type]
    response.begin()
    return response


def _downloads(fetch: Callable[[], Any], outcomes: List[Any]) -> Tuple[Any, int, List[float]]:
    """Run `fetch` with no network and no waiting: the result or the error, the tries, the waits.

    Each try takes the next outcome, and the last one stays. An error is raised,
    a pair (body, announced length) is answered, a function gets the request.
    """
    tries: List[Any] = []
    waits: List[float] = []

    def urlopen(request: Any, timeout: Any = None) -> http.client.HTTPResponse:
        tries.append(request)
        outcome = outcomes[min(len(tries), len(outcomes)) - 1]
        if isinstance(outcome, BaseException):
            raise outcome
        return outcome(request) if callable(outcome) else _reply(*outcome)

    real = urllib.request.urlopen, time.sleep
    urllib.request.urlopen, time.sleep = urlopen, waits.append
    try:
        result = fetch()
    except Exception as exc:  # the error is what some checks look at
        result = exc
    finally:
        urllib.request.urlopen, time.sleep = real
    return result, len(tries), waits


def failed_downloads_are_tried_again() -> None:
    print("\ndownloads:")

    def status(code: int) -> urllib.error.HTTPError:
        return urllib.error.HTTPError("https://example.invalid", code, "status", None, None)  # type: ignore[arg-type]

    body = b'{"a": 1}'
    good = (body, len(body))
    broken = (body[:3], len(body))

    drift = _load_drift_module()
    odps = _load_script("generate", REPO / "interop" / "odps")
    odps.PINNED["test"] = ("https://example.invalid/schema.json", hashlib.sha256(body).hexdigest())

    def pinned() -> Any:
        with tempfile.TemporaryDirectory() as cache:
            return odps.pinned_schema("test", Path(cache))

    for label, fetch, value, failure in (
        ("the drift check", lambda: drift._get("https://example.invalid"), body, drift.SourceError),
        ("the ODPS example", pinned, {"a": 1}, odps.CannotCheck),
    ):
        for trouble, outcome in (
            ("two answers 503", status(503)),
            ("two answers 429", status(429)),
            ("no connection twice", urllib.error.URLError("no route")),
            ("two timeouts", TimeoutError("timed out")),
            ("two reads that break", broken),
        ):
            result, tries, waits = _downloads(fetch, [outcome, outcome, good])
            check(
                f"{label} gets the answer after {trouble}",
                result == value and tries == 3 and waits == [2, 5],
                f"result={result!r} tries={tries} waits={waits}",
            )
        for code in (403, 404):
            result, tries, waits = _downloads(fetch, [status(code)])
            check(
                f"{label} fails at once on {code}",
                isinstance(result, failure) and tries == 1 and not waits,
                f"result={result!r} tries={tries} waits={waits}",
            )
        for trouble, outcome in (("503", status(503)), ("broken reads", broken)):
            result, tries, waits = _downloads(fetch, [outcome])
            check(
                f"{label} gives up after four tries of {trouble}",
                isinstance(result, failure) and tries == 4 and waits == [2, 5, 10],
                f"result={result!r} tries={tries} waits={waits}",
            )

    # urllib changes a request that goes through a proxy. Used twice, it leaves https.
    schemes: List[str] = []

    def through_a_proxy(request: Any) -> Any:
        request.set_proxy("proxy.invalid:3128", "http")
        schemes.append(request.type)
        raise status(503)

    _downloads(lambda: drift._get("https://api.github.com/repos"), [through_a_proxy])
    check("the drift check stays on https behind a proxy, on every try", schemes == ["https"] * 4, f"{schemes}")

    limit, odps.MAX_BYTES = odps.MAX_BYTES, 4
    result, tries, _ = _downloads(pinned, [good])
    odps.MAX_BYTES = limit
    check(
        "the ODPS example does not ask again for a file that is too big",
        isinstance(result, odps.CannotCheck) and tries == 1,
        f"result={result!r} tries={tries}",
    )

    # exit 1 means drift, so a download that keeps failing must end in 2
    code, tries, _ = _downloads(lambda: _quietly(drift.main, []), [broken])
    check("the drift check exits 2 when every read breaks", code == 2, f"exit={code!r} tries={tries}")
    code, tries, _ = _downloads(lambda: _quietly(odps.main, ["--check"]), [status(503)])
    check("the ODPS example exits 2 when every try fails", code == 2, f"exit={code!r} tries={tries}")


def _quietly(main: Callable[[List[str]], int], argv: List[str]) -> int:
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return main(argv)


# --------------------------------------------------------------------------
# generate-docs.py --check accounts for every file under schema/ and specs/
# --------------------------------------------------------------------------


def unaccounted_files_gate_is_load_bearing() -> None:
    print("\nfile inventory (generate-docs.py --check-files, the offline half of --check):")
    # specs/ is ~25 MB, so one copy is mutated and restored rather than one per case.
    root = Path(tempfile.mkdtemp(prefix="fluid-meta-specs-"))
    try:
        for sub in ("schema", "scripts", "specs"):
            shutil.copytree(REPO / sub, root / sub, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        shutil.copy(REPO / "generate-docs.py", root / "generate-docs.py")

        def gate() -> subprocess.CompletedProcess:
            return run(root, "generate-docs.py", "--check-files")

        r = gate()
        check("a tree with every file accounted for passes", r.returncode == 0, f"exit={r.returncode} {r.stderr[-300:]}")

        # 1. a file beside the generated outputs of a synced version
        extra = root / "specs" / "0.7.6" / "extra.html"
        extra.write_text("<p>not generated</p>")
        r = gate()
        check(
            "rejects an extra file beside a synced version's generated pages",
            r.returncode == 1 and "specs/0.7.6/extra.html" in r.stderr,
            f"exit={r.returncode}",
        )
        extra.unlink()

        # 2. one byte appended to a frozen, non-synced page
        frozen_page = root / "specs" / "0.7.1" / "fluid-spec.html"
        original = frozen_page.read_bytes()
        frozen_page.write_bytes(original + b" ")
        r = gate()
        check(
            "rejects a one-byte change to a frozen page (specs/0.7.1)",
            r.returncode == 1 and "specs/0.7.1/fluid-spec.html" in r.stderr,
            f"exit={r.returncode}",
        )
        frozen_page.write_bytes(original)

        # 3. a frozen schema edited
        frozen_schema = root / "schema" / "fluid-schema-0.7.1.json"
        original = frozen_schema.read_bytes()
        frozen_schema.write_bytes(original + b"\n")
        r = gate()
        check("rejects a one-byte change to a frozen schema (0.7.1)", r.returncode == 1, f"exit={r.returncode}")
        frozen_schema.write_bytes(original)

        # 4. a frozen file deleted
        gone = root / "schema" / "fluid-schema-0.5.7.json"
        saved = gone.read_bytes()
        gone.unlink()
        r = gate()
        check("rejects a frozen file that has been deleted", r.returncode == 1, f"exit={r.returncode}")
        gone.write_bytes(saved)

        # 5. a schema that is neither synced nor frozen
        stray = root / "schema" / "fluid-schema-0.7.8.json"
        shutil.copy(root / "schema" / "fluid-schema-0.7.6.json", stray)
        r = gate()
        check(
            "rejects a schema that is neither synced nor frozen",
            r.returncode == 1 and "fluid-schema-0.7.8.json" in r.stderr,
            f"exit={r.returncode}",
        )
        stray.unlink()

        # 6. a support file of an older page edited, and a support file missing from a synced page
        support = root / "specs" / "0.7.1" / "js" / "jquery-3.8.0.min.js"
        original = support.read_bytes()
        support.write_bytes(original + b" ")
        r = gate()
        check(
            "rejects a one-byte change to a support file of an older page",
            r.returncode == 1 and "specs/0.7.1/js/jquery-3.8.0.min.js" in r.stderr,
            f"exit={r.returncode}",
        )
        support.write_bytes(original)

        lost = root / "specs" / "0.7.6" / "font" / "qFdH35WCmI96Ajtm81GlU9s.woff2"
        saved = lost.read_bytes()
        lost.unlink()
        r = gate()
        check(
            "rejects a synced page directory that lacks a support file",
            r.returncode == 1 and "qFdH35WCmI96Ajtm81GlU9s.woff2" in r.stderr,
            f"exit={r.returncode}",
        )
        lost.write_bytes(saved)

        # 7. a page or a stylesheet that loads something from another host
        page = root / "specs" / "0.7.6" / "fluid-spec.html"
        original = page.read_bytes()
        page.write_bytes(original.replace(b"<head>", b'<head><script src="https://cdn.example.org/lib.js"></script>', 1))
        r = gate()
        check(
            "rejects a page that loads a script from another host",
            r.returncode == 1 and "cdn.example.org" in r.stderr,
            f"exit={r.returncode}",
        )
        page.write_bytes(original)

        page.write_bytes(original.replace(b"<head>", b'<head><base href="https://cdn.example.org/">', 1))
        r = gate()
        check(
            "rejects a page that points its base at another host",
            r.returncode == 1 and "cdn.example.org" in r.stderr,
            f"exit={r.returncode}",
        )
        page.write_bytes(original)

        page.write_bytes(original.replace(b"<head>", b'<head><script src=' + b" " * 40 + b'"https://cdn.example.org/lib.js"></script>', 1))
        r = gate()
        check(
            "rejects a load that hides behind a long run of white space",
            r.returncode == 1 and "cdn.example.org" in r.stderr,
            f"exit={r.returncode}",
        )
        page.write_bytes(original)

        sheet = root / "specs" / "0.7.6" / "css" / "schema_doc.css"
        original = sheet.read_bytes()
        sheet.write_bytes(b"@import'//fonts.example.org/a.css';\nbody{background:url( https://img.example.org/a.png )}\n" + original)
        r = gate()
        check(
            "rejects a stylesheet that imports from, or points a url() at, another host",
            r.returncode == 1 and "fonts.example.org" in r.stderr and "img.example.org" in r.stderr,
            f"exit={r.returncode}",
        )
        sheet.write_bytes(original)

        # 8. a lock entry that gives no reason
        versions_file = root / "scripts" / "schema-versions.json"
        saved = versions_file.read_text()

        def drop_reason(doc):
            doc["frozen"]["specs/0.7.1/fluid-spec.html"].pop("reason")
            return doc

        edit_json(versions_file, drop_reason)
        r = gate()
        check(
            "rejects a lock entry that gives no reason",
            r.returncode == 1 and "specs/0.7.1/fluid-spec.html" in r.stderr and "reason" in r.stderr,
            f"exit={r.returncode}",
        )
        versions_file.write_text(saved)

        edit_json(versions_file, lambda doc: doc["frozen"]["specs/0.7.1/fluid-spec.html"].update({"reason": None}) or doc)
        r = gate()
        check(
            "rejects a lock reason that is not text",
            r.returncode == 1 and "specs/0.7.1/fluid-spec.html" in r.stderr,
            f"exit={r.returncode}",
        )
        versions_file.write_text(saved)

        edit_json(versions_file, lambda doc: doc["frozen"].update({"specs/../fluid-spec.html": "0" * 64}) or doc)
        r = gate()
        check(
            "rejects a lock path that leaves specs/, with a message and no traceback",
            r.returncode == 1 and "Traceback" not in r.stderr and "specs/../fluid-spec.html" in r.stderr,
            f"exit={r.returncode}",
        )
        versions_file.write_text(saved)

        # 9. a support file path that leaves its page directory
        saved = versions_file.read_text()
        edit_json(versions_file, lambda doc: doc["offlineAssets"].update({"../../escape.txt": "0" * 64}) or doc)
        r = gate()
        check(
            "rejects a support file path that leaves its page directory",
            r.returncode == 1 and "relative paths inside a page directory" in r.stderr and "escape.txt" in r.stderr,
            f"exit={r.returncode}",
        )
        versions_file.write_text(saved)

        # 10. the hash-locked requirements and the pins people edit must agree
        pins = root / "scripts" / "requirements-docs.txt"
        saved = pins.read_text()
        pins.write_text(saved.replace("Jinja2==3.1.6", "Jinja2==3.1.5"))
        r = gate()
        check("rejects a pin the lock file does not match", r.returncode == 1 and "Jinja2" in r.stderr, f"exit={r.returncode}")
        pins.write_text(saved)

        r = gate()
        check("and passes again once everything is restored", r.returncode == 0, f"exit={r.returncode} {r.stderr[-300:]}")
    finally:
        shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    sandbox_root = sandbox()
    try:
        conformance_gate_is_load_bearing()
        conformance_refuses_to_judge_nothing()
        mutation_coverage_loses_no_case()
        compat_gate_is_load_bearing()
        small_narrowings_are_reported()
        opened_lists_are_judged_by_value()
        rules_for_texts_are_compared_as_a_whole()
        versions_are_read_or_refused()
        source_gate_is_load_bearing()
        the_tables_of_fields_follow_the_schema()
        advice_covers_what_only_0_7_7_refuses()
        a_valid_contract_stays_valid_with_one_member_less()
        what_0_7_7_replaced_is_not_in_0_8()
        experimental_parts_are_outside_the_promise()
        the_reference_check_wants_every_published_version()
        a_publication_keeps_its_promises()
        the_site_has_each_schema_at_its_address()
        a_shared_extension_can_wait()
        advice_source_gate_is_load_bearing()
        register_keeps_the_names_of_076()
        every_advice_rule_has_a_case()
        one_mistake_gives_one_message()
        runners_notice_a_wrong_advice()
        shared_extensions_are_checked()
        rules_of_consistency_have_cases()
        the_rule_for_environments_has_cases()
        an_environment_fits_the_contract()
        the_advice_that_needs_code_has_cases()
        the_example_tool_shows_no_secret_and_ends()
        the_examples_on_the_pages_are_checked()
        check_tool_judges_a_foreign_tool()
        compat_gate_is_sound()
        drift_gate_is_load_bearing()
        drift_pin_is_load_bearing()
        failed_downloads_are_tried_again()
        unaccounted_files_gate_is_load_bearing()
    finally:
        shutil.rmtree(sandbox_root, ignore_errors=True)

    failed = [name for ok, name in RESULTS if not ok]
    print(
        f"\nmeta-test: {len(RESULTS) - len(failed)}/{len(RESULTS)} checks passed"
    )
    if failed:
        print("\nThese gates are NOT load-bearing:")
        for name in failed:
            print(f"  - {name}")
    sys.exit(1 if failed else 0)
