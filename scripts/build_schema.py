#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2025 The FLUID Authors
# SPDX-License-Identifier: Apache-2.0
"""Put the JSON Schema of the next FLUID version together from its source.

The source is in ``source/core``. ``contract.json`` is the contract itself.
Every other file holds definitions, grouped by topic. The result is
``contract.json`` followed by ``$defs`` with all definitions, sorted by name.

    python3 scripts/build_schema.py              # check the source, and say what it makes
    python3 scripts/build_schema.py --out DIR    # also write DIR/fluid-schema-<version>.json

Exit 0 when all is well, 1 for a mistake in the source, 2 for a usage error or
when ``jsonschema`` is missing.

Prior art: the source of the OpenTelemetry configuration schema
(https://github.com/open-telemetry/opentelemetry-configuration, Apache-2.0) is
also a set of files by topic that one script puts together. No code was copied.
References are written as in the result, so the script rewrites nothing.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Sequence, Set, Tuple

from schema_versions import VERSION_RE

REPO = Path(__file__).resolve().parent.parent
SOURCE = REPO / "source" / "core"
ADDRESS = "https://open-data-protocol.github.io/fluid/schema/fluid-schema-{version}.json"

REF_HEAD = "#/$defs/"
# The schema has one address and one list of definitions, both at its top.
ONLY_AT_THE_TOP = ("$id", "$schema", "$anchor", "$dynamicAnchor", "$dynamicRef", "$defs")
# The values of these are data, not schemas.
DATA = ("enum", "const", "default", "examples")
# The keys below these are names, not keywords.
NAMED = ("properties", "patternProperties", "dependentSchemas", "dependentRequired", "$defs")


ONE_LINE = REF_HEAD + "oneLine"
# JSON Schema asks authors to use only simple parts in a pattern, because not every
# language has the others or reads them the same way (2020-12 Core, section 6.4).
# These are characters, classes, groups, "|", "^", "$" and repetition. A group can be
# optional but not repeated: one repetition inside another can take forever.
SIMPLE = re.compile(
    r"""(?: (?: [^\\^$.|?*+()\[\]{}]
              | \\[\^$\\.*+?()\[\]{}|/]
              | \[\^?(?: [^\\\[\]^] | \\[\^$\\.*+?()\[\]{}|/-] | \\x[0-9a-f]{2} )+\]
            )(?: [*+?] | \{[0-9]+(?:,[0-9]*)?\} )?(?![*+?{])
          | [\^$|] | \((?!\?) | \)\??(?![*+?{])
        )*""",
    re.VERBOSE,
)


class SourceError(ValueError):
    """A mistake in the source."""


def read_json(path: Path) -> Any:
    def once(pairs: List[Tuple[str, Any]]) -> Dict[str, Any]:
        out: Dict[str, Any] = {}
        for key, value in pairs:
            if key in out:
                raise SourceError(f"{path.name}: the key {key!r} is there twice in one object")
            out[key] = value
        return out

    def no_constant(word: str) -> Any:
        raise SourceError(f"{path.name}: {word} is not JSON")

    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=once, parse_constant=no_constant)
    except SourceError:
        raise
    except (OSError, ValueError) as exc:
        raise SourceError(f"{path.name}: cannot read it as JSON: {exc}") from exc


def _contract() -> Tuple[Dict[str, Any], str]:
    """The contents of contract.json, and the version that its $id names."""
    path = SOURCE / "contract.json"
    if not path.is_file():
        raise SourceError(f"contract.json: not found in {SOURCE}")
    contract = read_json(path)
    if not isinstance(contract, dict):
        raise SourceError("contract.json: must be an object")
    if "$defs" in contract:
        raise SourceError("contract.json: must not have $defs; definitions are in the other files")
    head, tail = ADDRESS.split("{version}")
    address = contract.get("$id")
    if isinstance(address, str) and address.startswith(head) and address.endswith(tail):
        version = address[len(head):-len(tail)]
        if VERSION_RE.fullmatch(version):
            return contract, version
    raise SourceError(f"contract.json: $id must be {ADDRESS}, not {address!r}")


def rules_in(node: Any, where: str) -> Iterator[Tuple[str, Dict[str, Any]]]:
    """Each object below `node` whose keys are keywords, with its place."""
    if isinstance(node, list):
        for i, value in enumerate(node):
            yield from rules_in(value, f"{where}/{i}")
    elif isinstance(node, dict):
        yield where, node
        for key, value in node.items():
            if key in NAMED and isinstance(value, dict):
                for name, below in value.items():
                    yield from rules_in(below, f"{where}/{key}/{name}")
            elif key not in DATA:
                yield from rules_in(value, f"{where}/{key}")


def _references(node: Any, where: str, top: bool, out: Set[str]) -> None:
    """Add to `out` the names that `node` refers to, and refuse what it may not hold."""
    for place, rule in rules_in(node, where):
        for key in ONLY_AT_THE_TOP:
            if key in rule and not (top and rule is node):
                raise SourceError(f"{place}: {key} is only allowed at the top of the schema")
        if "$ref" in rule:
            value = rule["$ref"]
            name = value[len(REF_HEAD):] if isinstance(value, str) and value.startswith(REF_HEAD) else ""
            if not name or "/" in name:
                raise SourceError(f"{place}: $ref must be written {REF_HEAD}<name>, not {value!r}")
            out.add(name)


def _assemble() -> Tuple[Dict[str, Any], Dict[str, str]]:
    """The schema, and the file that each definition is in."""
    contract, _ = _contract()
    definitions: Dict[str, Any] = {}
    files: Dict[str, str] = {}
    for path in sorted(SOURCE.glob("*.json")):
        if path.name == "contract.json":
            continue
        doc = read_json(path)
        if not (
            isinstance(doc, dict)
            and set(doc) == {"$comment", "$defs"}
            and isinstance(doc["$comment"], str)
            and doc["$comment"].strip()
            and isinstance(doc["$defs"], dict)
            and doc["$defs"]
        ):
            raise SourceError(
                f"{path.name}: must have exactly two keys, $comment (a text) and $defs (an object that is not empty)"
            )
        for name, definition in doc["$defs"].items():
            if name in files:
                raise SourceError(f"{path.name}: the definition {name!r} is also in {files[name]}")
            files[name] = path.name
            definitions[name] = definition

    wanted: Set[str] = set()
    _references(contract, "contract.json: ", True, wanted)
    uses: Dict[str, Set[str]] = {}
    for name, definition in definitions.items():
        uses[name] = set()
        _references(definition, f"{files[name]}: definition {name!r}", False, uses[name])

    for where, names in [("contract.json", wanted)] + [(f"{files[n]}: definition {n!r}", uses[n]) for n in uses]:
        for name in sorted(names):
            if name not in definitions:
                raise SourceError(f"{where}: $ref to {name!r}, which no file defines")

    reached: Set[str] = set()
    todo = list(wanted)
    while todo:
        name = todo.pop()
        if name not in reached:
            reached.add(name)
            todo.extend(uses[name])
    unused = [f"{files[n]}: definition {n!r}" for n in sorted(definitions) if n not in reached]
    if unused:
        raise SourceError(f"the contract does not reach {', '.join(unused)}")

    return {**contract, "$defs": {n: definitions[n] for n in sorted(definitions)}}, files


def keywords() -> Set[str]:
    """Every keyword of JSON Schema 2020-12, as its own schemas list them."""
    from jsonschema_specifications import REGISTRY

    parts = ("core", "applicator", "unevaluated", "validation", "meta-data", "format-annotation", "content")
    return {k for p in parts for k in REGISTRY.contents(f"https://json-schema.org/draft/2020-12/meta/{p}")["properties"]}


def doubt_about(rule: Dict[str, Any], known: Set[str]) -> str:
    """What validators could read differently in this rule, or an empty text."""
    unknown = sorted(set(rule) - known)
    if unknown:
        return f"{unknown[0]} is no keyword of JSON Schema, so validators ignore it"
    if "patternProperties" in rule:
        # A pattern for a name cannot refer to oneLine.
        return "patternProperties is not used here; propertyNames and additionalProperties say the same"
    pattern = rule.get("pattern", "")
    if not SIMPLE.fullmatch(pattern):
        return f"the pattern {pattern!r} has a part that not every language reads the same way"
    ends = "$" in re.sub(r"\\.|\[(?:\\.|[^\]])*\]", "", pattern)
    if ends and rule.get("$ref") != ONE_LINE:
        return f"the pattern {pattern!r} has an end, so {{\"$ref\": \"{ONE_LINE}\"}} belongs beside it"
    for place, tested in rules_in(rule.get("if", {}), "if"):
        if "$ref" in tested:
            return f"{place} refers to {tested['$ref']}, and this script does not look into it"
        loose = sorted(set(tested.get("properties", {})) - set(tested.get("required", [])))
        if loose:
            return f"{place} tests {loose[0]!r} but does not require it, so it holds where there is none"
    return ""


def _published(version: str) -> Path:
    return REPO / "schema" / f"fluid-schema-{version}.json"


def version_in_work() -> Optional[str]:
    """The version of the source, or None when schema/ already has this version."""
    version = _contract()[1]
    return None if _published(version).is_file() else version


def build() -> Dict[str, Any]:
    """The schema that the source makes. SourceError when the source is wrong."""
    from jsonschema import Draft202012Validator
    from jsonschema.exceptions import SchemaError

    schema, files = _assemble()

    def file_of(place: str) -> str:
        parts = place.split("/")
        return files.get(parts[2], "contract.json") if parts[1:2] == ["$defs"] and len(parts) > 2 else "contract.json"

    try:
        Draft202012Validator.check_schema(schema)
    except SchemaError as exc:
        place = "".join(f"/{part}" for part in exc.absolute_path)
        raise SourceError(f"{file_of(place)}: not a valid JSON Schema at {place}: {exc.message}") from exc

    known = keywords()
    for place, rule in rules_in(schema, ""):
        doubt = doubt_about(rule, known)
        if doubt:
            raise SourceError(f"{file_of(place)}: at {place or '/'}: {doubt}")

    # An example and a default value must be valid where they stand.
    validator = Draft202012Validator(schema)
    for place, rule in rules_in(schema, ""):
        shown = [("example", value) for value in rule.get("examples", [])]
        if "default" in rule:
            shown.append(("default", rule["default"]))
        for what, value in shown:
            try:
                error = next(validator.evolve(schema=rule).iter_errors(value), None)
            except RecursionError as exc:
                raise SourceError(f"{file_of(place)}: the {what} at {place or '/'} leads to a definition that refers to itself without end") from exc
            if error:
                where = "".join(f"/{part}" for part in error.absolute_path)
                raise SourceError(f"{file_of(place)}: the {what} at {place or '/'} is not valid{where and ' at ' + where}: {error.message}")

    published = _published(_contract()[1])
    if published.is_file():
        # Compared as sorted text, so that true and 1 are not taken as equal.
        if json.dumps(json.loads(published.read_text(encoding="utf-8")), sort_keys=True) != json.dumps(schema, sort_keys=True):
            raise SourceError(
                f"contract.json: the source differs from schema/{published.name}. "
                "A published version does not change; the source needs a new version."
            )
    return schema


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, metavar="DIR", help="also write the schema to this folder")
    args = ap.parse_args(argv)

    try:
        schema, version = build(), _contract()[1]
    except ImportError:
        print("build-schema: jsonschema is not installed", file=sys.stderr)
        return 2
    except SourceError as exc:
        print(f"build-schema: {exc}", file=sys.stderr)
        return 1

    if args.out:
        try:
            args.out.mkdir(parents=True, exist_ok=True)
            (args.out / f"fluid-schema-{version}.json").write_text(
                json.dumps(schema, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
            )
        except OSError as exc:
            print(f"build-schema: cannot write to {args.out}: {exc}", file=sys.stderr)
            return 2

    print(f"{version}: {len(list(SOURCE.glob('*.json')))} files, {len(schema['$defs'])} definitions")
    return 0


if __name__ == "__main__":
    sys.exit(main())
