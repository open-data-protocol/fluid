#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2025 The FLUID Authors
# SPDX-License-Identifier: Apache-2.0
"""The FLUID backward-compatibility gate.

The promise, from GOVERNANCE.md: a contract valid under one version stays
valid under its successor. A version is compared with the last stable version
before it: a preview is never the base. The version in
work, which is written in ``source/`` and not published yet, is compared too.
This script checks the promise two independent ways:

  STATIC   walk both schemas together and classify every difference as
           additive (safe) or breaking. The goal is soundness: when nothing is
           reported as breaking, every document valid under the old schema is
           valid under the new one. A difference that no rule can decide is
           reported as breaking, with a "cannot judge ..." kind. Only
           annotations (title, description, format and the like) are ignored.
           Where a closed list of texts or numbers is replaced by type, pattern,
           numeric bounds or text lengths, each value of the list is tried.
           Rules for a text are compared as a whole. The answer is exact where
           text_rules.py can read them.

  EMPIRICAL run the old version's conformance corpus against the new
           schema. Every case the old corpus calls valid MUST still be valid.
           This is the promise stated literally, and it only reports on
           behaviour the corpus actually covers -- which is why the static
           pass exists alongside it.

A part that scripts/experimental-parts.json lists for a version is outside the
promise. When that version is the older one, both ways look only at contracts
that do not use such a part. 0.8.0 and its previews are also compared with each
version that docs/design/0.8.md promises to accept, 0.7.7 included.

Usage:
    python3 scripts/check-compat.py                     # every version after 0.7.1, with its base
    python3 scripts/check-compat.py --all-history       # ... and the versions before the promise
    python3 scripts/check-compat.py --from 0.7.4 --to 0.7.5
    python3 scripts/check-compat.py --format json

Exit 0 when every pair is compatible or every breaking change is waived in
``scripts/compat-waivers.txt``; 1 when a release breaks the promise; 2 on a
usage or input error, or when scripts/schema-versions.json cannot be read.

A waiver is how a DELIBERATE break ships: it records the decision in the repo
instead of quietly weakening the gate. Waivers are one
``<from>-><to> <pointer> <kind>`` per line, ``#`` comments, kept sorted -- the
failure-list convention from protocolbuffers/protobuf (BSD-3-Clause), which
keeps a strict gate adoptable on the day it lands rather than merge-blocking on
history nobody can change. ``<kind>`` is the finding's kind with hyphens for
spaces (``pattern-changed``), so a waiver does not cover a later change of
another kind at the same place. A waiver that matches no finding is an error.

The previews of a version and the one in work share its waivers: ``0.7.6->0.8.0``
also counts for 0.8.0-preview.1. A rule can change from one to the next. So such a
waiver also names the rule it is about, as a mark at the end of the line: ``sha256:``
and the first 12 digits of a hash. The report prints the line with its mark. When the
rule changes, the mark does not fit, and the finding counts again.

The idea that a result that cannot be proven is reported as unknown, never as
compatible, comes from jsoncompat (https://github.com/ostrowr/jsoncompat, MIT).
No code was copied.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from build_schema import SourceError, build, version_in_work
from schema_versions import VERSION_RE, corpus_folder, pairs_to_compare, preview_versions, version_key, versions_in
from text_rules import Unknown, matches, only_texts, refused_text

REPO = Path(__file__).resolve().parent.parent
SCHEMA_DIR = REPO / "schema"
TESTS_DIR = REPO / "tests"
WAIVERS = Path(__file__).resolve().parent / "compat-waivers.txt"

# The first version the compatibility promise covers. Earlier schemas predate
# it, and 0.4.0 -> 0.5.7 is a large, deliberate break (accessPolicy, governance,
# operations, security and slo removed), so a default run starting at 0.0.1
# would exit 1 on history no one can change. --all-history still reports it.
PROMISE_FLOOR = "0.7.1"

# The versions whose contracts 0.8.0 and its previews must accept, whichever of them
# is the last stable one: docs/design/0.8.md, "Compatibility", item 1.
MUST_ACCEPT = {"0.8.0": ("0.7.6", "0.7.7")}

EXPERIMENTAL = Path(__file__).resolve().parent / "experimental-parts.json"

# Bounds on a number or a size. A size that is not stated is at least zero.
LOWER_BOUNDS = ("minimum", "exclusiveMinimum", "minItems", "minLength", "minProperties")
UPPER_BOUNDS = ("maximum", "exclusiveMaximum", "maxItems", "maxLength", "maxProperties")
SIZE_LOWER_BOUNDS = ("minItems", "minLength", "minProperties")

# Keywords that judge one text or number on their own. When a new schema has no
# others, a closed list can be tried against it value by value. multipleOf is not
# one of them: validators round differently.
PER_VALUE = frozenset(
    (
        "type", "pattern", "minimum", "exclusiveMinimum", "maximum",
        "exclusiveMaximum", "minLength", "maxLength",
    )
)

# Findings that say nothing about anything but a text.
ABOUT_TEXTS = ("pattern added", "pattern changed", "minLength tightened", "maxLength tightened")

# These never decide whether a document is valid, so a change to them is not
# looked at. The specification says that `format` is an annotation. `errorMessage`
# is no keyword of JSON Schema. One validator takes the text of a message from it.
# `$schema` is not in the list: another dialect reads the same keywords differently.
ANNOTATIONS = frozenset(
    (
        "title", "description", "$comment", "examples", "default", "deprecated",
        "readOnly", "writeOnly", "$id", "format", "errorMessage",
    )
)

# Keywords that have a rule in `_Comparison`. Any other keyword that differs is
# reported as "cannot judge".
MODELLED = frozenset(
    (
        "$ref", "$defs", "type", "enum", "const", "required", "dependentRequired",
        "dependentSchemas", "properties", "additionalProperties",
        "patternProperties", "unevaluatedProperties", "unevaluatedItems",
        "prefixItems", "items", "propertyNames", "contains", "minContains",
        "maxContains", "allOf", "anyOf", "oneOf", "not", "if", "then", "else",
        "pattern", "multipleOf", "uniqueItems",
    )
    + LOWER_BOUNDS
    + UPPER_BOUNDS
)

# Where subschemas sit, so that a property called "title" is not read as the
# annotation "title".
SCHEMA_MAPS = ("properties", "$defs", "patternProperties", "dependentSchemas")
SCHEMA_LISTS = ("allOf", "anyOf", "oneOf", "prefixItems")
SCHEMA_SINGLES = (
    "items", "contains", "not", "additionalProperties", "propertyNames", "if",
    "then", "else", "unevaluatedProperties", "unevaluatedItems",
)

# The schema that accepts everything. It is one object, because a comparison that
# comes back to itself is recognised by its two objects.
ANYTHING: Dict[str, Any] = {}

# A schema nested deeper than this, or one that needs more comparisons, is not
# followed to its end. It is reported instead. Two releases need about 1,200.
MAX_DEPTH = 100
MAX_COMPARISONS = 50_000


class Finding:
    __slots__ = ("pointer", "kind", "detail", "breaking", "about")

    def __init__(self, pointer: str, kind: str, detail: str, breaking: bool, about: Any = None) -> None:
        self.pointer = pointer or "<root>"
        self.kind = kind
        self.detail = detail
        self.breaking = breaking
        self.about = about

    @property
    def slug(self) -> str:
        """The kind as one word, which is how a waiver names it."""
        return self.kind.replace(" ", "-")

    def as_dict(self) -> Dict[str, Any]:
        return {
            "pointer": self.pointer,
            "slug": self.slug,
            "kind": self.kind,
            "detail": self.detail,
            "breaking": self.breaking,
        }

    def __str__(self) -> str:
        flag = "BREAKING" if self.breaking else "additive"
        return f"  [{flag}] {self.pointer}\n      {self.kind}: {self.detail}"


# --------------------------------------------------------------------------
# discovery
# --------------------------------------------------------------------------


def die(message: str) -> None:
    """A usage or input error: exit 2, which no verdict uses."""
    print(f"check-compat: {message}", file=sys.stderr)
    sys.exit(2)


def published_versions() -> List[str]:
    try:
        return versions_in([p.name for p in SCHEMA_DIR.glob("*.json")], "schema/")
    except ValueError as exc:
        die(str(exc))


def in_work() -> Optional[str]:
    try:
        return version_in_work()
    except SourceError as exc:
        die(str(exc))


def version_pairs(versions: Sequence[str]) -> List[Tuple[str, str]]:
    try:
        return pairs_to_compare(versions, preview_versions())
    except (OSError, ValueError, KeyError, TypeError) as exc:
        die(f"cannot read the previews from scripts/schema-versions.json: {exc!r}")


def load(version: str) -> Dict[str, Any]:
    path = SCHEMA_DIR / f"fluid-schema-{version}.json"
    if path.is_file():
        return json.loads(path.read_text())
    if version != in_work():
        die(f"no such schema: {path}")
    try:
        return build()
    except (SourceError, ImportError) as exc:
        die(str(exc))


# --------------------------------------------------------------------------
# experimental parts
# --------------------------------------------------------------------------


def experimental_parts(version: str) -> List[Dict[str, Any]]:
    """The parts of `version` that the promise does not cover."""
    try:
        return json.loads(EXPERIMENTAL.read_text()).get(version, {}).get("parts", [])
    except (OSError, ValueError, AttributeError) as exc:
        die(f"cannot read {EXPERIMENTAL.name}: {exc!r}")


def without_parts(schema: Dict[str, Any], parts: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """The schema that accepts what `schema` accepts, except contracts that use one of `parts`.

    A listed member becomes the schema ``false``, which no value fits, and a listed
    value leaves its enum. So the result only refuses more, and never by more than
    the parts. A pointer that leads nowhere is an error: the list would then leave
    out less than it says.
    """
    out = copy.deepcopy(schema)

    def find(pointer: str) -> Tuple[Any, str]:
        steps = [s.replace("~1", "/").replace("~0", "~") for s in pointer.split("/")[1:]]
        node = out
        for step in steps[:-1]:
            if isinstance(node, list):
                node = node[int(step)] if step.isdigit() and int(step) < len(node) else None
            else:
                node = node.get(step) if isinstance(node, dict) else None
        if not steps or not isinstance(node, dict) or steps[-1] not in node:
            die(f"{EXPERIMENTAL.name}: there is nothing at {pointer!r}")
        return node, steps[-1]

    for part in parts:
        for pointer in [*part.get("members", []), *part.get("values", {})]:
            if {"not", "if", "oneOf"} & set(pointer.split("/")):
                die(f"{EXPERIMENTAL.name}: {pointer!r} is inside a condition, where refusing more can accept more")
        for pointer in part.get("members", []):
            if pointer.split("/")[-2] != "properties":
                die(f"{EXPERIMENTAL.name}: {pointer!r} is not a member of an object")
            node, name = find(pointer)
            node[name] = False
        for pointer, values in part.get("values", {}).items():
            node, name = find(pointer)
            allowed = node[name].get("enum") if isinstance(node[name], dict) else None
            if not allowed or not set(values) < set(allowed):
                die(f"{EXPERIMENTAL.name}: {pointer!r} is no enum with {', '.join(values)} and other values")
            node[name]["enum"] = [v for v in allowed if v not in values]

    # A definition that only the parts used is no longer used by anything.
    used: Set[str] = set()
    todo = [{k: v for k, v in out.items() if k != "$defs"}]
    while todo:
        for ref in _refs(todo.pop()):
            name = (_steps(ref) + ["", ""])[1] if ref.startswith("#/$defs/") else ""
            if name in out.get("$defs", {}) and name not in used:
                used.add(name)
                todo.append(out["$defs"][name])
    if "$defs" in out:
        out["$defs"] = {k: v for k, v in out["$defs"].items() if k in used}
    return out


# --------------------------------------------------------------------------
# static comparison
# --------------------------------------------------------------------------

def _value(v: Any) -> Any:
    """A JSON value in one spelling: 1.0 is 1, while true and "1" are not."""
    if isinstance(v, float) and v.is_integer():
        return int(v)
    if isinstance(v, list):
        return [_value(x) for x in v]
    if isinstance(v, dict):
        return {k: _value(x) for k, x in v.items()}
    return v


def _key(v: Any) -> str:
    return json.dumps(_value(v), sort_keys=True)


def _strip(schema: Any) -> Any:
    """The schema without its annotations."""
    if not isinstance(schema, dict):
        return schema
    out: Dict[str, Any] = {}
    for kw, v in schema.items():
        if kw in ANNOTATIONS:
            continue
        if kw in SCHEMA_MAPS and isinstance(v, dict):
            out[kw] = {name: _strip(sub) for name, sub in v.items()}
        elif kw in SCHEMA_LISTS and isinstance(v, list):
            out[kw] = [_strip(sub) for sub in v]
        elif kw in SCHEMA_SINGLES:
            out[kw] = _strip(v)
        else:
            out[kw] = v
    return out


def _norm(schema: Any) -> str:
    return _key(_strip(schema))


def _children(schema: Dict[str, Any], pointer: str):
    for kw, v in schema.items():
        if kw in SCHEMA_MAPS and isinstance(v, dict):
            for name, sub in v.items():
                yield f"{pointer}/{kw}/{name}", sub
        elif kw in SCHEMA_LISTS and isinstance(v, list):
            for i, sub in enumerate(v):
                yield f"{pointer}/{kw}/{i}", sub
        elif kw in SCHEMA_SINGLES:
            yield f"{pointer}/{kw}", v


def _refs(schema: Any) -> Set[str]:
    found: Set[str] = set()
    if isinstance(schema, dict):
        if isinstance(schema.get("$ref"), str):
            found.add(schema["$ref"])
        for _, sub in _children(schema, ""):
            found |= _refs(sub)
    return found


def _steps(ref: str) -> List[str]:
    """The steps of a local reference. RFC 6901 decodes it before it is split."""
    return [
        part.replace("~1", "/").replace("~0", "~") for part in unquote(ref).split("/")[1:]
    ]


def _resolve(root: Any, ref: str) -> Any:
    """The subschema a local JSON Pointer reference leads to, or None.

    Only keywords known to hold subschemas are followed. Anywhere else, such as
    in the older `definitions`, nothing has looked for what cannot be judged.
    """
    if ref != "#" and not ref.startswith("#/"):
        return None
    node, at_schema = root, True
    for part in _steps(ref):
        if at_schema and part not in SCHEMA_MAPS + SCHEMA_LISTS + SCHEMA_SINGLES:
            return None
        if isinstance(node, dict) and part in node:
            node = node[part]
        elif isinstance(node, list) and part.isdigit() and int(part) < len(node):
            node = node[int(part)]
        else:
            return None
        at_schema = not at_schema or part in SCHEMA_SINGLES
    return node if at_schema and isinstance(node, (dict, bool)) else None


def _accepts_all(schema: Any) -> bool:
    return schema is True or (
        isinstance(schema, dict) and not set(schema) - ANNOTATIONS - {"$defs"}
    )


def _unjudgeable_references(schema: Any, pointer: str, out: List[Finding]) -> None:
    """References this script does not follow, in every subschema it looks at."""
    if not isinstance(schema, dict):
        return
    ref = schema.get("$ref")
    foreign = ref is not None and ref != "#" and not str(ref).startswith("#/")
    if (
        foreign
        or "$dynamicRef" in schema
        or "$recursiveRef" in schema
        or (pointer and "$id" in schema)
    ):
        out.append(
            Finding(
                pointer,
                "cannot judge reference",
                f"{ref!r}: only local '#/...' references under the root $id are followed",
                True,
            )
        )
    for where, sub in _children(schema, pointer):
        _unjudgeable_references(sub, where, out)


def _breaks(findings: Sequence[Finding]) -> bool:
    return any(f.breaking for f in findings)


def _values_of(schema: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """The values `enum` and `const` allow, or None when neither is present."""
    allowed = None
    if "enum" in schema:
        allowed = {_key(v): v for v in schema["enum"]}
    if "const" in schema:
        key = _key(schema["const"])
        allowed = (
            {key: schema["const"]} if allowed is None or key in allowed else {}
        )
    return allowed


def _types(value: Any) -> Set[str]:
    return {value} if isinstance(value, str) else set(value)


def _show(values: Sequence[Any]) -> str:
    return ", ".join(sorted(v if isinstance(v, str) else json.dumps(v) for v in values))


def _accepts(schema: Dict[str, Any], value: Any) -> bool:
    """Whether the PER_VALUE keywords of `schema` accept a text or a number."""
    text = isinstance(value, str)
    if "type" in schema:
        if text:
            kinds = {"string"}
        elif isinstance(value, int) or value.is_integer():
            kinds = {"number", "integer"}
        else:
            kinds = {"number"}
        if not kinds & _types(schema["type"]):
            return False
    if text:
        if "pattern" in schema and not matches(schema["pattern"], value):
            return False
        length = len(value)
        return schema.get("minLength", 0) <= length <= schema.get("maxLength", length)
    return (
        schema.get("minimum", value) <= value <= schema.get("maximum", value)
        and ("exclusiveMinimum" not in schema or value > schema["exclusiveMinimum"])
        and ("exclusiveMaximum" not in schema or value < schema["exclusiveMaximum"])
    )


def _tried(old: Dict[str, Any], new: Dict[str, Any], pointer: str) -> Optional[Finding]:
    """The answer for a closed list that became a rule for one value, or None.

    The old side allows finitely many values, so trying each one decides what
    comparing keyword by keyword cannot.
    """
    listed = _values_of(old)
    if listed is None or set(new) - ANNOTATIONS - PER_VALUE:
        return None
    values = list(listed.values())
    # type(), not isinstance(): true and false are not numbers here.
    if any(type(v) not in (str, int, float) for v in values):
        return None
    if not isinstance(new.get("type", ""), (str, list)):
        return None
    try:
        refused = [v for v in values if not _accepts(new, v)]
    except Unknown:
        return None
    if refused:
        return Finding(pointer, "enum values removed", _show(refused), True)
    return Finding(pointer, "enum opened", f"all {len(values)} values still fit", False)


def _forbids(schema: Dict[str, Any], name: str) -> bool:
    """No object valid under `schema` has a member called `name`."""
    props = schema.get("properties", {})
    if name in props:
        return props[name] is False
    return schema.get("additionalProperties") is False and not schema.get(
        "patternProperties"
    )


def _never(old: Dict[str, Any], condition: Any) -> bool:
    """True when no document valid under `old` can satisfy `condition`.

    Proved only one way: the condition requires a member that `old` forbids, or
    whose allowed values `old` rules out.
    """
    if not isinstance(condition, dict):
        return condition is False
    # `properties` and `required` say nothing about a value that is no object.
    if "object" not in (old.get("type"), condition.get("type")):
        return False
    for name in condition.get("required", ()):
        if _forbids(old, name):
            return True
        had = old.get("properties", {}).get(name)
        wanted = condition.get("properties", {}).get(name)
        if isinstance(had, dict) and isinstance(wanted, dict):
            a, b = _values_of(had), _values_of(wanted)
            if a is not None and b is not None and not set(a) & set(b):
                return True
    return False


class _Comparison:
    """Is every document valid under `old` also valid under `new`?

    Each rule either proves that for its keyword or reports a breaking finding.
    """

    def __init__(self, old_root: Any, new_root: Any, reverse: bool = True) -> None:
        self.old_root = old_root
        self.new_root = new_root
        # The same question the other way round, for conditions. One level only.
        self.reverse = _Comparison(new_root, old_root, reverse=False) if reverse else None
        self.active: Set[Tuple[int, int]] = set()
        self.comparisons = 0
        self.known_same: Dict[Tuple[int, int], Tuple[bool, Any, Any]] = {}

    def same(self, old: Any, new: Any) -> bool:
        """Do two subschemas mean exactly the same?

        Needed where a wider subschema can make the whole stricter (`not`,
        `if`, `oneOf`). There the same text is not enough: what it refers to
        must not have changed either.
        """
        key = (id(old), id(new))
        if key not in self.known_same:
            # The objects are kept with the answer, so no id is used twice.
            self.known_same[key] = (self._same(old, new), old, new)
        return self.known_same[key][0]

    def _same(self, old: Any, new: Any) -> bool:
        if _norm(old) != _norm(new):
            return False
        seen: Set[str] = set()
        todo = list(_refs(old))
        while todo:
            ref = todo.pop()
            if ref in seen:
                continue
            seen.add(ref)
            a, b = _resolve(self.old_root, ref), _resolve(self.new_root, ref)
            if a is None or b is None or _norm(a) != _norm(b):
                return False
            todo.extend(_refs(a))
        return True

    def trial(self, old: Any, new: Any, pointer: str) -> List[Finding]:
        found: List[Finding] = []
        self.walk(old, new, pointer, found)
        return found

    def implies(self, condition: Any, earlier: Any) -> bool:
        """Can it be proven that what meets the new `condition` met the `earlier` one?"""
        return self.reverse is not None and not _breaks(self.reverse.trial(condition, earlier, ""))

    def walk(self, old: Any, new: Any, pointer: str, out: List[Finding]) -> None:
        if isinstance(old, dict) and ("$defs" in old):
            new_defs = new.get("$defs", {}) if isinstance(new, dict) else {}
            for name in sorted(old["$defs"]):
                where = f"{pointer}/$defs/{name}"
                if name not in new_defs:
                    out.append(Finding(where, "definition removed", name, True, [name]))
                else:
                    self.walk(old["$defs"][name], new_defs[name], where, out)

        if old is False or _accepts_all(new):
            return
        if new is False:
            out.append(
                Finding(pointer, "schema became false", "nothing is valid here now", True)
            )
            return
        if old is True:
            old = ANYTHING
        if not isinstance(old, dict) or not isinstance(new, dict):
            if _norm(old) != _norm(new):
                self.unknown(pointer, "schema", "not a schema", out)
            return

        # A pair already being compared further up is assumed to hold. If it
        # does not, that outer comparison is the one that reports it.
        key = (id(old), id(new))
        if key in self.active:
            return
        self.comparisons += 1
        if len(self.active) >= MAX_DEPTH or self.comparisons > MAX_COMPARISONS:
            self.unknown(pointer, "schema", "nested too deeply, or too many combinations", out)
            return
        self.active.add(key)
        found: List[Finding] = []
        try:
            old_ref, new_ref = old.get("$ref"), new.get("$ref")
            if old_ref == new_ref:
                if old_ref is not None:
                    self.same_ref(old_ref, pointer, found)
                self.keywords(old, new, pointer, found)
            else:
                self.changed_ref(old, new, pointer, found)
        finally:
            self.active.discard(key)
        out.extend(self.texts(old, new, pointer, found) if _breaks(found) else found)

    def texts(self, old: Any, new: Any, pointer: str, found: List[Finding]) -> List[Finding]:
        """The findings, after a closer look where only a text was valid before.

        Keyword by keyword, two patterns cannot be compared. For rules about a
        text as a whole there is an answer, and a text that shows the break.
        """

        def in_old(ref: str) -> Any:
            return _resolve(self.old_root, ref)

        # Where something else was valid too, only these say nothing about it.
        here = Finding(pointer, "", "", False).pointer
        cleared = [f for f in found if f.breaking and f.pointer == here and f.kind in ABOUT_TEXTS]
        try:
            if only_texts(old, in_old):
                cleared = [f for f in found if f.breaking]
            if not cleared:
                return found
            refused = refused_text(old, new, in_old, lambda ref: _resolve(self.new_root, ref))
        except Unknown:
            return found
        if refused is None:
            return [f for f in found if f not in cleared] or [
                Finding(pointer, "rule for texts changed", "every text that was valid still is", False)
            ]
        shown = repr(refused)
        if len(refused) > 60:
            shown = f"a text of {len(refused)} characters, {refused[:20]!r}...,"
        return [
            Finding(f.pointer, f.kind, f"{f.detail}; {shown} was valid", True)
            if f in cleared and f.kind != "enum values removed" else f
            for f in found
        ]

    def within(self, old: Dict[str, Any], goal: Any, pointer: str, out: List[Finding]) -> bool:
        """Can it be proven that everything valid under `old` satisfies `goal`?

        This is how a new assertion is shown to be harmless: the old schema
        already demanded as much. Nothing is reported when it cannot.
        """
        if "$defs" in old:
            old = {k: v for k, v in old.items() if k != "$defs"}
        found = self.trial(old, goal, pointer)
        if _breaks(found):
            return False
        out.extend(found)
        return True

    def types(self, schema: Any, depth: int = 0) -> Optional[Set[str]]:
        """The types a subschema of the new document admits, if it says."""
        if isinstance(schema, dict) and depth < 10:
            if "type" in schema:
                found = _types(schema["type"])
                return found | {"integer"} if "number" in found else found
            if isinstance(schema.get("$ref"), str):
                return self.types(_resolve(self.new_root, schema["$ref"]), depth + 1)
        return None

    def exclusive(self, branches: Sequence[Any]) -> bool:
        """No value can satisfy two of the branches, so `oneOf` acts as `anyOf`."""
        seen: Set[str] = set()
        for branch in branches:
            found = self.types(branch)
            if found is None or found & seen:
                return False
            seen |= found
        return True

    def unknown(self, pointer: str, keyword: str, why: str, out: List[Finding]) -> None:
        out.append(Finding(pointer, f"cannot judge {keyword}", why, True))

    # -- references --------------------------------------------------------

    def same_ref(self, ref: str, pointer: str, out: List[Finding]) -> None:
        old, new = _resolve(self.old_root, ref), _resolve(self.new_root, ref)
        if old is None or new is None:
            self.unknown(pointer, "$ref", f"{ref} does not lead to a subschema that is followed", out)
            return
        # A definition directly under the root $defs is compared by name, once.
        # The reverse comparison never does that, so there it is compared here.
        steps = _steps(ref)
        if self.reverse is None or not (len(steps) == 2 and steps[0] == "$defs"):
            self.walk(old, new, pointer, out)

    def changed_ref(
        self, old: Dict[str, Any], new: Dict[str, Any], pointer: str, out: List[Finding]
    ) -> None:
        """One side refers elsewhere, or only one side has a `$ref`."""
        old_ref, new_ref = old.get("$ref"), new.get("$ref")
        if "$defs" in old:  # already compared by name
            old = {k: v for k, v in old.items() if k != "$defs"}
        # Schemas that accept at least everything `old` does. Proving one of
        # them narrower than what is new is enough.
        wider = [old]
        if old_ref is not None:
            target = _resolve(self.old_root, old_ref)
            if target is None:
                self.unknown(pointer, "$ref", f"{old_ref} does not lead to a subschema that is followed", out)
                return
            wider = [target]
            siblings = {k: v for k, v in old.items() if k != "$ref"}
            # unevaluated* looks through $ref, so without it the rest can be
            # stricter, not wider.
            if not {"unevaluatedProperties", "unevaluatedItems"} & set(siblings):
                wider.append(siblings)

        if new_ref is None:
            goal = new
        else:
            goal = _resolve(self.new_root, new_ref)
            if goal is None:
                self.unknown(pointer, "$ref", f"{new_ref} does not lead to a subschema that is followed", out)
                return

        trials = []
        for schema in wider:
            trials.append(self.trial(schema, goal, pointer))
            if not _breaks(trials[-1]):
                out.extend(trials[-1])
                break
        else:
            out.extend(trials[0])

        # Keywords beside a new $ref apply as well.
        if new_ref is not None:
            self.walk(old, {k: v for k, v in new.items() if k != "$ref"}, pointer, out)

    # -- every other keyword -----------------------------------------------

    def keywords(
        self, old: Dict[str, Any], new: Dict[str, Any], pointer: str, out: List[Finding]
    ) -> None:
        for kw in sorted((set(old) | set(new)) - MODELLED - ANNOTATIONS):
            if kw not in old or kw not in new or _key(old[kw]) != _key(new[kw]):
                self.unknown(pointer, kw, "this script has no rule for this keyword", out)
        listed: List[Finding] = []
        bounds: List[Finding] = []
        self.values(old, new, pointer, listed)
        self.limits(old, new, pointer, bounds)
        # Where those two see a break, trying the values of a closed list may
        # decide better. Its one answer then stands for both.
        tried = _tried(old, new, pointer) if _breaks(listed + bounds) else None
        out.extend(listed if tried is None else [tried])
        self.members(old, new, pointer, out)
        if tried is None:
            out.extend(bounds)
        self.objects(old, new, pointer, out)
        self.arrays(old, new, pointer, out)
        self.combinators(old, new, pointer, out)
        self.unevaluated(old, new, pointer, out)

    def values(self, old, new, pointer, out) -> None:
        """type, enum, const, pattern."""
        if "type" in new:
            if "type" not in old:
                out.append(
                    Finding(pointer, "type constraint added", json.dumps(new["type"]), True)
                )
            elif old["type"] != new["type"]:
                admitted = _types(new["type"])
                if "number" in admitted:
                    admitted.add("integer")
                out.append(
                    Finding(
                        pointer,
                        "type changed",
                        f"{json.dumps(old['type'])} -> {json.dumps(new['type'])}",
                        not _types(old["type"]) <= admitted,
                    )
                )

        before, after = _values_of(old), _values_of(new)
        if after is not None:
            if before is None:
                out.append(
                    Finding(
                        pointer,
                        "enum constraint added",
                        f"values now restricted to {len(after)} option(s)",
                        True,
                    )
                )
            else:
                removed = [before[k] for k in set(before) - set(after)]
                added = [after[k] for k in set(after) - set(before)]
                if removed:
                    out.append(Finding(pointer, "enum values removed", _show(removed), True))
                if added:
                    out.append(Finding(pointer, "enum values added", _show(added), False))

        old_pat, new_pat = old.get("pattern"), new.get("pattern")
        if old_pat != new_pat:
            if old_pat is None:
                out.append(Finding(pointer, "pattern added", f"{new_pat!r}", True))
            elif new_pat is None:
                out.append(Finding(pointer, "pattern removed", f"was {old_pat!r}", False))
            else:
                out.append(Finding(pointer, "pattern changed", f"{old_pat!r} -> {new_pat!r}", True))

    def members(self, old, new, pointer, out) -> None:
        """required, dependentRequired, dependentSchemas."""
        before, after = set(old.get("required", ())), set(new.get("required", ()))
        if after - before:
            out.append(
                Finding(pointer, "required members added", _show(after - before), True)
            )
        if before - after:
            out.append(
                Finding(pointer, "required members relaxed", _show(before - after), False)
            )

        had = old.get("dependentRequired", {})
        for name, needed in sorted(new.get("dependentRequired", {}).items()):
            # A member no old object could have triggers nothing old.
            if old.get("type") == "object" and _forbids(old, name):
                continue
            extra = set(needed) - set(had.get(name, ()))
            if extra:
                out.append(
                    Finding(
                        f"{pointer}/dependentRequired/{name}",
                        "dependentRequired members added",
                        f"{name} now needs {_show(extra)}",
                        True,
                    )
                )

        had = old.get("dependentSchemas", {})
        for name, sub in sorted(new.get("dependentSchemas", {}).items()):
            where = f"{pointer}/dependentSchemas/{name}"
            if name in had:
                self.walk(had[name], sub, where, out)
            elif not _accepts_all(sub):
                out.append(Finding(where, "dependentSchemas added", name, True))

    def limits(self, old, new, pointer, out) -> None:
        """Numeric and size bounds, multipleOf, uniqueItems."""
        for kw in LOWER_BOUNDS + UPPER_BOUNDS:
            if kw not in new:
                continue
            was = old.get(kw, 0 if kw in SIZE_LOWER_BOUNDS else None)
            if was is None:
                tighter = True
            elif kw in LOWER_BOUNDS:
                tighter = new[kw] > was
            else:
                tighter = new[kw] < was
            if tighter:
                out.append(
                    Finding(
                        pointer,
                        f"{kw} tightened",
                        f"{old.get(kw, 'absent')} -> {new[kw]}",
                        True,
                    )
                )

        was, step = old.get("multipleOf"), new.get("multipleOf")
        if step is not None and step != was:
            # Safe only when every multiple of the old step is one of the new.
            # Validators round differently, so that is decided for whole steps.
            if not (isinstance(was, int) and isinstance(step, int) and was % step == 0):
                out.append(
                    Finding(
                        pointer,
                        "multipleOf tightened",
                        f"{old.get('multipleOf', 'absent')} -> {new['multipleOf']}",
                        True,
                    )
                )

        if new.get("uniqueItems") and not old.get("uniqueItems"):
            out.append(
                Finding(pointer, "uniqueItems enabled", "duplicates now rejected", True)
            )

    def objects(self, old, new, pointer, out) -> None:
        """properties, patternProperties, additionalProperties, propertyNames.

        Which schema applies to a member depends on all of the first three, so
        each name is followed from what applied to it to what applies now.
        """
        old_props, new_props = old.get("properties", {}), new.get("properties", {})
        old_pats = old.get("patternProperties", {})
        new_pats = new.get("patternProperties", {})
        old_rest = old.get("additionalProperties", True)
        new_rest = new.get("additionalProperties", True)

        for pat in sorted(new_pats):
            where = f"{pointer}/patternProperties/{pat}"
            if pat not in old_pats or _norm(old_pats[pat]) != _norm(new_pats[pat]):
                self.unknown(where, "patternProperties", "a new or changed entry", out)
            else:
                # The same text, but what it refers to may have changed.
                self.walk(old_pats[pat], new_pats[pat], where, out)
        gone = sorted(set(old_pats) - set(new_pats))
        if gone:
            if _accepts_all(new_rest):
                out.append(Finding(pointer, "patternProperties removed", _show(gone), False))
            else:
                self.unknown(
                    pointer,
                    "patternProperties",
                    f"removed {_show(gone)}, so additionalProperties now applies to those names",
                    out,
                )

        for name in sorted(set(old_props) & set(new_props)):
            self.walk(
                old_props[name], new_props[name], f"{pointer}/properties/{name}", out
            )

        for name in sorted(set(new_props) - set(old_props)):
            # A pattern may have covered the name, so assume anything was allowed.
            applied = True if old_pats else old_rest
            where = f"{pointer}/properties/{name}"
            if not _accepts_all(applied):
                self.walk(applied, new_props[name], where, out)
                continue
            # One finding for the new name, not one for every keyword inside it.
            found = self.trial(True, new_props[name], where)
            first = next((f for f in found if f.breaking), None)
            if first is None:
                out.extend(found)
            else:
                out.append(
                    Finding(
                        where,
                        "property added to an open object",
                        f"{name} could hold any value before; now "
                        f"{first.kind} at {first.pointer}",
                        True,
                    )
                )

        closed_out, removed = [], []
        for name in sorted(set(old_props) - set(new_props)):
            try:
                # A pattern that stays covered the name before as well.
                covered = any(re.search(pat, name) for pat in new_pats)
            except re.error:
                self.unknown(pointer, "patternProperties", "a pattern does not compile", out)
                covered = False
            if not covered and new_rest is False and old_props[name] is not False:
                closed_out.append(name)
                continue
            removed.append(name)
            if not covered and new_rest is not False:
                self.walk(
                    old_props[name], new_rest, f"{pointer}/properties/{name}", out
                )
        if closed_out:
            out.append(
                Finding(
                    pointer,
                    "properties removed from a closed object",
                    _show(closed_out),
                    True,
                )
            )
        if removed:
            out.append(Finding(pointer, "properties removed", _show(removed), False))

        if new_rest is False and old_rest is not False:
            out.append(
                Finding(
                    pointer,
                    "object closed",
                    "additionalProperties became false; previously-allowed extra "
                    "members are now rejected",
                    True,
                )
            )
        elif old_rest is False and new_rest is not False:
            out.append(Finding(pointer, "object opened", "additionalProperties relaxed", False))
        else:
            self.walk(old_rest, new_rest, f"{pointer}/additionalProperties", out)

        # A name is a text, and a closed object has no others than it lists.
        names = old.get("propertyNames", True)
        if names is True:
            names = {"enum": sorted(old_props)} if old_rest is False and not old_pats else {}
        if isinstance(names, dict):
            names = {"type": "string", **names}
        self.walk(names, new.get("propertyNames", True), f"{pointer}/propertyNames", out)

    def arrays(self, old, new, pointer, out) -> None:
        """prefixItems, items, contains, minContains, maxContains."""
        before, after = old.get("prefixItems", []), new.get("prefixItems", [])
        if _norm({"prefixItems": before}) != _norm({"prefixItems": after}):
            # Without a prefix, `items` covers the positions the prefix had.
            if not after and _accepts_all(new.get("items", True)):
                out.append(Finding(pointer, "prefixItems removed", "positions are free", False))
            else:
                self.unknown(f"{pointer}/prefixItems", "prefixItems", "the prefix changed", out)
        else:
            for i, (was_item, item) in enumerate(zip(before, after)):
                self.walk(was_item, item, f"{pointer}/prefixItems/{i}", out)

        self.walk(old.get("items", True), new.get("items", True), f"{pointer}/items", out)

        if "contains" not in new:
            return
        least = new.get("minContains", 1)
        if "contains" not in old:
            if least != 0 or "maxContains" in new:
                out.append(
                    Finding(f"{pointer}/contains", "contains added", "a match is now required", True)
                )
            return
        was = old.get("minContains", 1)
        if least > was:
            out.append(Finding(pointer, "minContains tightened", f"{was} -> {least}", True))
        if "maxContains" in new and (
            "maxContains" not in old or new["maxContains"] < old["maxContains"]
        ):
            out.append(
                Finding(
                    pointer,
                    "maxContains tightened",
                    f"{old.get('maxContains', 'absent')} -> {new['maxContains']}",
                    True,
                )
            )
        where = f"{pointer}/contains"
        if "maxContains" in old or "maxContains" in new:
            # More matches can now be too many.
            if not self.same(old["contains"], new["contains"]):
                self.unknown(where, "contains", "it changed while maxContains is set", out)
        else:
            self.walk(old["contains"], new["contains"], where, out)

    def combinators(self, old, new, pointer, out) -> None:
        """allOf, anyOf, oneOf, not, if/then/else."""
        self.all_of(old, new, f"{pointer}/allOf", out)

        where = f"{pointer}/anyOf"
        if "anyOf" in new:
            if "anyOf" in old:
                self.any_of("anyOf", old["anyOf"], new["anyOf"], where, out)
            elif not any(self.within(old, b, where, out) for b in new["anyOf"]):
                out.append(Finding(where, "anyOf added", "one branch must now match", True))
        elif "anyOf" in old:
            out.append(Finding(where, "anyOf removed", "no longer required", False))

        self.one_of(old, new, f"{pointer}/oneOf", out)

        if "not" in new:
            if "not" not in old:
                out.append(Finding(f"{pointer}/not", "not added", "a new exclusion", True))
            elif not self.same(old["not"], new["not"]):
                self.unknown(f"{pointer}/not", "not", "the excluded schema changed", out)
        elif "not" in old:
            out.append(Finding(f"{pointer}/not", "not removed", "exclusion lifted", False))

        self.conditional(old, new, pointer, out)

    def one_of(self, old, new, pointer, out) -> None:
        if "oneOf" not in new:
            if "oneOf" in old:
                out.append(Finding(pointer, "oneOf removed", "no longer required", False))
            return
        before, after = old.get("oneOf", []), new["oneOf"]
        # The same branches in any order. same(b, b) asks whether what a branch
        # refers to is still the same.
        if sorted(map(_norm, before)) == sorted(map(_norm, after)) and all(
            self.same(b, b) for b in before
        ):
            return
        if self.exclusive(after):
            # Matching one branch is then the same as matching exactly one.
            if before:
                self.any_of("oneOf", before, after, pointer, out)
                return
            if any(self.within(old, b, pointer, out) for b in after):
                return
        self.unknown(pointer, "oneOf", "the branches differ", out)

    def conditional(self, old, new, pointer, out) -> None:
        then, other = new.get("then", True), new.get("else", True)
        if "if" not in new or (_accepts_all(then) and _accepts_all(other)):
            return
        where = f"{pointer}/if"
        if "if" in old and self.same(old["if"], new["if"]):
            for b in ("then", "else"):
                self.walk(old.get(b, True), new.get(b, True), f"{pointer}/{b}", out)
            return
        if "if" in old and _accepts_all(other) and self.implies(new["if"], old["if"]):
            # A narrower condition: `then` applies to fewer documents, and each of
            # them already had to meet the old `then`.
            found = self.trial(old.get("then", True), then, f"{pointer}/then")
            if not _breaks(found):
                out.append(Finding(where, "condition narrowed", "applies to fewer documents", False))
                out.extend(found)
                return
        # A new or changed condition is harmless when the old schema already
        # met every outcome that it can reach.
        reachable = [other] if _never(old, new["if"]) else [then, other]
        proof: List[Finding] = []
        if all(self.within(old, goal, where, proof) for goal in reachable):
            out.extend(proof)
        elif "if" in old:
            self.unknown(where, "if", "the condition changed", out)
        else:
            out.append(Finding(where, "conditional added", "a new if/then/else", True))

    def all_of(self, old, new, pointer, out) -> None:
        before, after = old.get("allOf", []), new.get("allOf", [])
        unmatched = list(range(len(before)))
        added = []
        for j, branch in enumerate(after):
            text = _norm(branch)
            for i in unmatched:
                if _norm(before[i]) == text:
                    unmatched.remove(i)
                    # The same text is skipped only when nothing it refers to
                    # has changed; otherwise the two are compared.
                    if not self.same(before[i], branch):
                        self.walk(before[i], branch, f"{pointer}/{j}", out)
                    break
            else:
                added.append(j)
        for j in added:
            where = f"{pointer}/{j}"
            if _accepts_all(after[j]) or self.within(old, after[j], where, out):
                continue
            if unmatched:
                self.walk(before[unmatched.pop(0)], after[j], where, out)
            else:
                out.append(
                    Finding(where, "allOf branch added", "documents must now match it too", True)
                )

    def any_of(self, keyword, before, after, pointer, out) -> None:
        """Every old branch must fit inside some new branch."""
        spare = list(range(len(after)))
        left = []
        for i, branch in enumerate(before):
            for j in spare:
                if self.same(branch, after[j]):
                    spare.remove(j)
                    break
            else:
                if not any(self.same(branch, b) for b in after):
                    left.append(i)

        missing = 0
        for i in left:
            # Reported at the old branch's own place, which waivers name.
            where = f"{pointer}/{i}"
            text = _norm(before[i])
            alike = [j for j in spare if _norm(after[j]) == text]
            if alike:
                partner = alike[0]
            else:
                partner = i if i in spare else (spare[0] if spare else None)
            order = sorted(range(len(after)), key=lambda j: j != partner)
            trials = {}
            for j in order:
                trials[j] = self.trial(before[i], after[j], where)
                if not _breaks(trials[j]):
                    out.extend(trials[j])
                    if j in spare:
                        spare.remove(j)
                    break
            else:
                if partner is None:
                    missing += 1
                else:
                    spare.remove(partner)
                    out.extend(trials[partner])
        if missing:
            out.append(
                Finding(
                    pointer,
                    f"{keyword} branches removed",
                    f"{len(before)} -> {len(after)} branch(es)",
                    True,
                )
            )

    def unevaluated(self, old, new, pointer, out) -> None:
        """unevaluatedProperties and unevaluatedItems.

        What they apply to depends on the outcome of the other keywords, so
        while one is set, any change to the schema around it cannot be judged.
        """
        for kw in ("unevaluatedProperties", "unevaluatedItems"):
            if kw in new and not _accepts_all(new[kw]):
                if not self.same(old, new):
                    self.unknown(pointer, kw, f"the schema changed while {kw} is set", out)
            elif kw in old and kw not in new:
                out.append(Finding(pointer, f"{kw} removed", "no longer checked", False))


def compare(old: Any, new: Any, pointer: str, out: List[Finding]) -> None:
    """Append to `out` every difference between two schema documents.

    No breaking finding means: every document valid under `old` is valid under
    `new`. tests/meta_test.py checks that claim on random schemas.
    """
    found: List[Finding] = []
    _unjudgeable_references(old, pointer, found)
    _unjudgeable_references(new, pointer, found)
    _Comparison(old, new).walk(old, new, pointer, found)
    seen: Set[Tuple[str, str, str]] = set()
    for f in found:
        key = (f.pointer, f.kind, f.detail)
        if key not in seen:
            seen.add(key)
            out.append(f)


# --------------------------------------------------------------------------
# empirical comparison
# --------------------------------------------------------------------------


def empirical(old_version: str, new_version: str, parts: Sequence[Dict[str, Any]] = ()) -> List[Finding]:
    """Every case the OLD corpus calls valid, and that uses none of `parts`, must still validate under NEW."""
    corpus_dir = TESTS_DIR / corpus_folder(old_version)
    if not corpus_dir.is_dir():
        return []
    try:
        from jsonschema import Draft202012Validator, FormatChecker
    except ImportError:
        die("jsonschema is not installed, so the empirical pass cannot run")

    validator = Draft202012Validator(load(new_version), format_checker=FormatChecker())
    settled = Draft202012Validator(without_parts(load(old_version), parts)) if parts else None
    findings: List[Finding] = []
    for path in sorted(corpus_dir.glob("*.json")):
        doc = json.loads(path.read_text())
        for case in doc.get("cases", []):
            if not case.get("valid"):
                continue
            if settled and not settled.is_valid(case["contract"]):
                continue
            contract = dict(case["contract"])
            # The version member is expected to move with the release; pinning
            # it would make every case fail for a reason the promise excludes.
            if contract.get("fluidVersion") == old_version:
                contract["fluidVersion"] = new_version
            errors = list(validator.iter_errors(contract))
            if errors:
                findings.append(
                    Finding(
                        f"{doc.get('group', path.stem)}/{case['description']}",
                        "previously-valid contract now rejected",
                        errors[0].message[:180],
                        True,
                        sorted([[str(part) for part in e.absolute_path], str(e.validator)] for e in errors),
                    )
                )
    return findings


# --------------------------------------------------------------------------
# waivers
# --------------------------------------------------------------------------


def mark(finding: Finding, new: Any) -> str:
    """A short hash of the new rule that a finding is about, without its texts."""
    about = finding.about
    if about is None:
        node, above, step, deepest = new, None, "", new
        for step in finding.pointer.split("/")[1:]:
            above = node
            deepest = node if node is not None else deepest
            if isinstance(node, list):
                node = node[int(step)] if step.isdigit() and int(step) < len(node) else None
            else:
                node = node.get(step) if isinstance(node, dict) else None
        if step == "if" and isinstance(above, dict) and "if" in above:  # a condition is one rule with what follows from it
            node = {key: above.get(key) for key in ("if", "then", "else")}
        # Behind a new reference the place is not there. Then the last part of the way that is there counts.
        about = {"detail": finding.detail, "allOf": [deepest]} if node is None else node
    # The definitions that the rule refers to belong to it.
    rules, names, todo = [about], set(), _refs(about)
    while todo:
        name = todo.pop().rpartition("/")[2]
        if name not in names and isinstance(new, dict) and name in new.get("$defs", {}):
            names.add(name)
            todo |= _refs(new["$defs"][name])
    rules += [new["$defs"][name] for name in sorted(names)]
    return "sha256:" + hashlib.sha256("\n".join(map(_norm, rules)).encode()).hexdigest()[:12]


def load_waivers() -> Dict[str, Dict[Tuple[str, str], Set[str]]]:
    """``{"<from>-><to>": {(pointer, kind slug): {mark, ...}}}``. Without a mark, the mark is empty."""
    waived: Dict[str, Dict[Tuple[str, str], Set[str]]] = {}
    if not WAIVERS.is_file():
        return waived
    lines = []
    for raw in WAIVERS.read_text().splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        lines.append(line)
        # A pointer can hold spaces (an empirical finding is named after its
        # case), so the pair is the first word and the kind is the last one.
        pair, _, rest = line.partition(" ")
        rest, _, last = rest.strip().rpartition(" ")
        given = last if last.startswith("sha256:") else ""
        pointer, _, slug = rest.rpartition(" ") if given else (rest, "", last)
        old, _, new = pair.partition("->")
        if not (pointer and VERSION_RE.fullmatch(old) and VERSION_RE.fullmatch(new)):
            die(f"{WAIVERS.name}: expected '<from>-><to> <pointer> <kind>', and for a version in work a mark, got {line!r}")
        if new != corpus_folder(new):
            die(f"{WAIVERS.name}: a waiver counts for a version and all its previews, so write {old}->{corpus_folder(new)} in {line!r}")
        waived.setdefault(pair, {}).setdefault((pointer.strip(), slug), set()).add(given)
    if lines != sorted(lines):
        die(f"{WAIVERS.name} must be sorted; run `sort -o {WAIVERS} {WAIVERS}`")
    return waived


# --------------------------------------------------------------------------
# entry point
# --------------------------------------------------------------------------


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--from", dest="old", metavar="X.Y.Z")
    ap.add_argument("--to", dest="new", metavar="X.Y.Z")
    ap.add_argument("--format", choices=("text", "json"), default="text")
    ap.add_argument(
        "--show-additive", action="store_true", help="also list additive changes"
    )
    ap.add_argument(
        "--all-history",
        action="store_true",
        help=f"also compare the pairs before {PROMISE_FLOOR}, which predate the promise",
    )
    args = ap.parse_args(argv)

    if bool(args.old) != bool(args.new):
        ap.error("--from and --to must be given together")

    versions = published_versions()
    if not args.all_history:
        floor = version_key(PROMISE_FLOOR)
        versions = [v for v in versions if version_key(v) >= floor]
    if args.old:
        pairs = [(args.old, args.new)]
    else:
        work = in_work()
        everything = sorted(versions + [work], key=version_key) if work else versions
        pairs = version_pairs(everything)
        for new in everything:
            wanted = [(old, new) for old in MUST_ACCEPT.get(corpus_folder(new), ()) if old in versions]
            pairs += [pair for pair in wanted if pair not in pairs]
    if not pairs:
        print("check-compat: fewer than two schemas; nothing to compare")
        return 0

    waived = load_waivers()
    report: Dict[str, Any] = {}
    broke = False
    stale: List[str] = []
    seen: Dict[str, Set[Tuple[str, str]]] = {}

    for old_v, new_v in pairs:
        findings: List[Finding] = []
        new = load(new_v)
        parts = experimental_parts(old_v)
        compare(without_parts(load(old_v), parts) if parts else load(old_v), new, "", findings)
        findings += empirical(old_v, new_v, parts)
        # A contract moves to a version by naming it in fluidVersion, so the old number alone is no break.
        # 0.8.0 promises more: it also accepts the number 0.7.6.
        moves = ("/properties/fluidVersion", "enum values removed", _show([old_v]))
        if (old_v, corpus_folder(new_v)) != ("0.7.6", "0.8.0"):
            findings = [f for f in findings if (f.pointer, f.kind, f.detail) != moves]

        key = f"{old_v}->{new_v}"
        family = f"{old_v}->{corpus_folder(new_v)}"
        allow = waived.get(family, {})
        can_change = "-preview." in new_v or not (SCHEMA_DIR / f"fluid-schema-{new_v}.json").is_file()

        def covered(finding: Finding) -> bool:
            marks = allow.get((finding.pointer, finding.slug), set())
            return ("" in marks and not can_change) or bool(marks - {""} and mark(finding, new) in marks)

        breaking = [f for f in findings if f.breaking and not covered(f)]
        waived_here = [f for f in findings if f.breaking and covered(f)]
        additive = [f for f in findings if not f.breaking]
        seen.setdefault(family, set()).update((f.pointer, f.slug) for f in findings if f.breaking)
        if breaking:
            broke = True

        report[key] = {
            "breaking": [f.as_dict() for f in breaking],
            "waived": [f.as_dict() for f in waived_here],
            "additive": [f.as_dict() for f in additive],
        }

        if args.format == "text":
            verdict = "BREAKS THE PROMISE" if breaking else "compatible"
            if waived_here and not breaking:
                verdict = "compatible except for what is waived"
            print(f"\n{key}: {verdict}")
            if parts:
                print(f"  outside the promise: {len(parts)} experimental parts of {old_v}, see {EXPERIMENTAL.name}")
            print(
                f"  {len(breaking)} breaking, {len(waived_here)} waived, "
                f"{len(additive)} additive"
            )
            for f in breaking:
                print(f)
                if (f.pointer, f.slug) in allow:
                    print(f"      {WAIVERS.name} has a line for this place, but it is not about this rule")
                if can_change:
                    print(f"      as a waiver: {family} {f.pointer} {f.slug} {mark(f, new)}")
            if args.show_additive:
                for f in additive:
                    print(f)

    # A waiver for a pair that was not compared can never match. A run of one
    # pair says nothing about the others.
    # Another preview of the same version may need the waiver, so only a full run can tell.
    for family in sorted(waived if not args.old else set(seen) & set(report)):
        stale += [f"{family} {pointer} {slug}" for pointer, slug in sorted(set(waived.get(family, {})) - seen.get(family, set()))]
    for line in stale:
        print(f"check-compat: stale waiver (matches no finding), remove it: {line}", file=sys.stderr)
    broke = broke or bool(stale)

    if args.format == "json":
        print(json.dumps(report, indent=2))
    elif not broke:
        print(
            "\ncheck-compat: no break that scripts/compat-waivers.txt does not record."
        )

    return 1 if broke else 0


if __name__ == "__main__":
    sys.exit(main())
