#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2025 The FLUID Authors
# SPDX-License-Identifier: Apache-2.0
"""Check the register of names, and make the advice for the version in work.

Advice is a JSON Schema for contracts that are valid. What it refuses is advice,
and the contract stays valid. It is made from three sources:

* ``source/register.json``: the names that are known, and what they are
* ``source/advice.json``: where the core has such names, and some more rules
* ``source/core``: the way from the contract to each of these places

    python3 scripts/build_advice.py              # check the sources, and say what they make
    python3 scripts/build_advice.py --out DIR    # also write the register and the advice to DIR

Exit 0 when all is well, 1 for a mistake in a source, 2 for a usage error or
when ``jsonschema`` is missing.

Prior art: the registers of the OpenAPI Initiative
(https://github.com/OAI/spec.openapis.org, Apache-2.0) have one entry for each
name, and no two entries with the same meaning. OpenTelemetry
(https://github.com/open-telemetry/semantic-conventions, Apache-2.0) lists
well-known values and allows any other. No code was copied.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Sequence, Set, Tuple

from build_schema import EXTENSIONS, NAMED, ONE_LINE, REF_HEAD, REPO, SourceError, as_text, build, doubt_about, keywords, read_json, rules_in
from schema_versions import VERSION_RE, version_key

REGISTER = REPO / "source" / "register.json"
ADVICE = REPO / "source" / "advice.json"

UNKNOWN_NAME = (
    "This name is not in the register. It is valid, but a tool may not know it. "
    "Check the spelling, or register the name."
)
UNKNOWN_TYPE = "This type does not begin with a type name from the register. It is valid. Check the spelling, or register the name."
NEEDS_CODE = "No rule refers to this, because a JSON Schema cannot compare two places in a contract. tests/README.md in the repository of FLUID says when a tool gives this advice."
COLUMN_TYPE = "columnType"
# The title of a rule is the id of its advice, such as unknown-name.
ID = re.compile("[a-z]+(-[a-z]+)*")

# The keywords that lead from one place to another, one schema each.
ONE = ("items", "additionalProperties", "propertyNames", "then", "else")
# The keywords of a rule in advice.json. Python and JavaScript report each of them at
# the same place and with the same name. Another one needs a look at both first.
CAN_FAIL = {"enum", "const", "pattern", "minItems", "minLength", "maxLength", "minimum", "maximum", "required", "not", "anyOf"}
AGREED = CAN_FAIL | {"$ref", "$comment", "title", "description", "type", "properties", "allOf", "if", *ONE}
# Every object in JavaScript has these members, also when nobody wrote them.
OBJECT_HAS = {
    "constructor", "hasOwnProperty", "isPrototypeOf", "propertyIsEnumerable", "toLocaleString", "toString", "valueOf", "__proto__",
    "__defineGetter__", "__defineSetter__", "__lookupGetter__", "__lookupSetter__",
}


def _exactly(where: str, value: Any, keys: Sequence[str]) -> None:
    if not isinstance(value, dict) or set(value) != set(keys):
        raise SourceError(f"{where}: must have exactly the keys {', '.join(keys)}")


def _text(where: str, value: Any) -> None:
    # A title goes to a screen, so it has no character that changes how the rest is shown.
    if not isinstance(value, str) or not value.strip() or value != value.strip() or not value.isprintable():
        raise SourceError(f"{where}: must be a text that can be printed, without blanks around it")


def register(core: Dict[str, Any], version: str) -> Dict[str, Any]:
    """The register for this version, without the shared extensions that come later. SourceError when it is wrong."""
    doc = read_json(REGISTER)
    file = REGISTER.name
    _exactly(file, doc, ("$comment", "edition", "kinds", "names", "words"))
    if type(doc["edition"]) is not int or doc["edition"] < 1:
        raise SourceError(f"{file}: edition must be 1 or more")
    for part in ("kinds", "names", "words"):
        if not isinstance(doc[part], dict):
            raise SourceError(f"{file}: {part} must be an object")
    for kind, text in doc["kinds"].items():
        _text(f"{file}: kind {kind!r}", text)

    form = re.compile(core["$defs"]["openName"]["pattern"])
    titles: Dict[str, str] = {}
    later: List[str] = []
    for part, keys in (("names", ("kinds", "title", "link")), ("words", ("kinds", "title"))):
        listed = list(doc[part])
        if listed != sorted(listed, key=lambda name: (name.lower(), name)):
            wrong = next(a for a, b in zip(listed, sorted(listed, key=lambda name: (name.lower(), name))) if a != b)
            raise SourceError(f"{file}: {part} must be in the order of the alphabet; look at {wrong!r}")
        for name, entry in doc[part].items():
            where = f"{file}: {name!r}"
            if not form.fullmatch(name):
                raise SourceError(f"{where}: not a name that the core accepts")
            if name.lower().startswith(("example", "com.example.")):
                raise SourceError(f"{where}: a name that begins with example or com.example. is for tests, so it is never registered")
            if part == "words" and name in doc["names"]:
                raise SourceError(f"{where}: is in names and in words")
            waits = part == "names" and isinstance(entry, dict) and "notBefore" in entry
            _exactly(where, entry, (*keys, "notBefore") if waits else keys)
            _text(f"{where}: title", entry["title"])
            kinds = entry["kinds"]
            if not isinstance(kinds, list) or not kinds or kinds != [kind for kind in sorted(doc["kinds"]) if kind in kinds]:
                raise SourceError(f"{where}: kinds must be a list of {', '.join(sorted(doc['kinds']))}, in the order of the alphabet")
            # Types have several words for one thing, such as int and integer. Everything else has one name.
            if kinds != [COLUMN_TYPE]:
                if entry["title"].lower() in titles:
                    raise SourceError(f"{where}: has the same title as {titles[entry['title'].lower()]!r}; one thing has one name")
                titles[entry["title"].lower()] = name
            if part == "names" and not re.fullmatch(r"https://[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+(/[!-~]*)?", str(entry["link"])):
                raise SourceError(f"{where}: link must be an address that begins with https:// and a plain host name")
            if waits:
                if not (EXTENSIONS / f"{name}.json").is_file():
                    raise SourceError(f"{where}: notBefore is only for a shared extension, with its schema in {EXTENSIONS.relative_to(REPO).as_posix()}/")
                first = str(entry["notBefore"])
                if not VERSION_RE.fullmatch(first) or version_key(first) <= version_key(version):
                    raise SourceError(
                        f"{where}: notBefore must be a version after {version}. If {version} gets the extension, "
                        "remove notBefore, and raise the edition of the register and of the advice"
                    )
                later.append(name)
    for path in sorted(EXTENSIONS.glob("*.json")):
        if "extension" not in doc["names"].get(path.stem, {}).get("kinds", []):
            raise SourceError(f"{file}: the shared extension {path.stem!r} is no entry of the kind 'extension'")
    for name in later:
        del doc["names"][name]
    return doc


def still_waiting() -> List[str]:
    """The shared extensions that this version does not have yet, for people."""
    return [f"{name} (from {entry['notBefore']})" for name, entry in read_json(REGISTER)["names"].items() if "notBefore" in entry]


def known(doc: Dict[str, Any], kind: str) -> List[str]:
    """The names and words of one kind."""
    return sorted(name for part in ("names", "words") for name, entry in doc[part].items() if kind in entry["kinds"])


def _rule_for(kind: str, names: List[str], unless: Optional[str]) -> Dict[str, Any]:
    """The advice for a place that takes names of one kind."""
    if kind == COLUMN_TYPE:
        # The name comes first, in small or capital letters: decimal(18,4), ARRAY<STRING>.
        name = "|".join("".join(f"[{c.upper()}{c.lower()}]" if c.isalpha() else c.replace(".", "[.]") for c in n) for n in names)
        return {
            "type": "string",
            "anyOf": [
                {"pattern": f"^[ \t\n\r]*({name})[ \t\n\r(<\\[]"},
                {"$ref": ONE_LINE, "pattern": f"^[ \t]*({name})$"},
            ],
            "title": "unknown-type",
            "description": UNKNOWN_TYPE,
        }
    rule = {"enum": names, "title": "unknown-name", "description": UNKNOWN_NAME}
    return {"type": "string", "if": {"not": {"pattern": unless}}, "then": rule} if unless else rule


def _at(core: Dict[str, Any], place: str) -> Any:
    node: Any = core
    for key in place.split("/")[1:]:
        node = node.get(key) if isinstance(node, dict) else None
    return node


def _open_places(core: Dict[str, Any]) -> Set[str]:
    """Every place of the core that takes a name which the core does not list."""
    return {place for place, rule in rules_in(core, "") if rule.get("$ref") == REF_HEAD + "openName"} | {"/$defs/columnType"}


def _wanted(core: Dict[str, Any], doc: Dict[str, Any], own: Dict[str, Any]) -> Dict[str, Any]:
    """Each place of the core that gets advice, with its rule."""
    file = ADVICE.name
    places = own["places"]
    for place in sorted(_open_places(core) ^ set(places)):
        what = "the core has an open name here, and places does not say its kind" if place not in places else "the core has no open name here"
        raise SourceError(f"{file}: {place}: {what}")
    unused = sorted(set(doc["kinds"]) - {use.get("kind") for use in places.values()})
    if unused:
        raise SourceError(f"{REGISTER.name}: no place takes names of the kind {unused[0]!r}")

    want: Dict[str, Any] = {}
    for place, use in places.items():
        if not {"kind"} <= set(use) <= {"kind", "unless"} or use["kind"] not in doc["kinds"]:
            raise SourceError(f"{file}: {place}: must have a kind from the register, and may have unless")
        names, unless = known(doc, use["kind"]), use.get("unless")
        # The core shows the names that are in use today, so the register has them.
        for example in _at(core, place).get("examples", []):
            if use["kind"] != COLUMN_TYPE and example not in names and not (unless and re.search(unless, example)):
                raise SourceError(f"{REGISTER.name}: {example!r} is an example at {place}, and no entry of the kind {use['kind']!r}")
        want[place] = _rule_for(use["kind"], names, unless)
    for place, rule in own["rules"].items():
        if place in want:
            raise SourceError(f"{file}: {place}: is in places and in rules")
        if not isinstance(_at(core, place), dict):
            raise SourceError(f"{file}: {place}: the core has no such place")
        want[place] = rule
    return want


def _way(node: Any, where: str, want: Dict[str, Any], alive: Set[str]) -> Dict[str, Any]:
    """The part of a schema that leads to the wanted places, with their rules. Empty when there is none."""
    if not isinstance(node, dict):
        return {}
    out: Dict[str, Any] = {}
    ref = node.get("$ref", "")
    if ref[len(REF_HEAD):] in alive:
        out["$ref"] = ref
    below = {name: _way(value, f"{where}/properties/{name}", want, alive) for name, value in node.get("properties", {}).items()}
    if any(below.values()):
        out["properties"] = {name: value for name, value in below.items() if value}
    for key in ONE:
        value = _way(node.get(key), f"{where}/{key}", want, alive)
        if value:
            out[key] = value
    if "additionalProperties" in out:
        # These are the members without a rule of their own, so all names with one must be there.
        out["properties"] = {name: value or True for name, value in below.items()}
    if "then" in out or "else" in out:
        out["if"] = node["if"]
    ways = [value for value in (_way(value, f"{where}/allOf/{i}", want, alive) for i, value in enumerate(node.get("allOf", []))) if value]
    if ways:
        out["allOf"] = ways
    for key, value in node.items():
        # Nobody can say which of several choices a contract means.
        if key not in ("$ref", "properties", "allOf", "if", *ONE) and key not in ("examples", "default", "enum", "const"):
            parts = value.items() if key in NAMED and isinstance(value, dict) else enumerate(value) if isinstance(value, list) else [("", value)]
            for name, part in parts:
                if _way(part, f"{where}/{key}" + (f"/{name}" if name != "" else ""), want, alive):
                    raise SourceError(f"{ADVICE.name}: a way goes through {key} at {where or '/'}, and this script cannot follow it")
    rule = want.get(where, {})
    # Some validators ask for the type beside other keywords. A valid contract has it right.
    kind = {"type": node["type"]} if (out or rule) and "type" in node else {}
    if set(rule) & set(out) == {"properties"} and "additionalProperties" not in {**rule, **out} and not set(rule["properties"]) & set(out["properties"]):
        return {**kind, **out, **rule, "properties": {**out["properties"], **rule["properties"]}}  # different members of one object
    if set(rule) & set(out):
        return {**kind, "allOf": [rule, out]}
    return {**kind, **out, **rule}


def _parts(node: Dict[str, Any], keys: Sequence[str]) -> Iterator[Tuple[str, Any]]:
    """The schemas under some keywords, with their places below `node`."""
    for key in keys:
        value = node.get(key)
        if key in NAMED and isinstance(value, dict):
            yield from ((f"{key}/{name}", below) for name, below in value.items())
        elif isinstance(value, list):
            yield from ((f"{key}/{i}", below) for i, below in enumerate(value))
        elif value is not None:
            yield key, value


def _agreed(place: str, node: Any) -> None:
    """Refuse a rule with a keyword or a name that validators read in different ways."""
    if node is False:
        raise SourceError(f"{ADVICE.name}: {place}: false as a rule has another keyword in every validator; write not")
    for where, rule in rules_in(node, place):
        unknown = sorted(set(rule) - AGREED)
        if unknown:
            raise SourceError(f"{ADVICE.name}: {where}: {unknown[0]} is not used in the advice, because validators may report it in different ways")
        if any(rule.get(key) is False for key in ONE + ("not", "if")) or False in rule.get("properties", {}).values():
            raise SourceError(f"{ADVICE.name}: {where}: false as a rule has another keyword in every validator; write not")
        odd = sorted(OBJECT_HAS & {*rule.get("properties", {}), *rule.get("required", [])})
        if odd:
            raise SourceError(f"{ADVICE.name}: {where}: every object in JavaScript has a member {odd[0]!r}, so a validator there may find it")


def _counted(schema: Dict[str, Any], node: Any, where: str, helpers: Set[str], own: bool, inside: bool = False) -> None:
    """Refuse a rule that one validator would count as advice and another one not.

    A failed rule counts when it has a description. The types of the core are left out
    here, because a valid contract has them right. Every validator reports such a
    rule, unless it is `inside` of a choice or a condition: some also report the
    parts of a choice. And a definition of the core has a description about itself
    and not about advice, so the advice has it without one, as a helper. `own` says
    that the rule was written for the advice.
    """
    if not isinstance(node, dict):
        return
    name = str(node.get("$ref", ""))[len(REF_HEAD):]
    if inside and node.get("description"):
        raise SourceError(f"{ADVICE.name}: {where} is a part of a choice or a condition, so it must have no description")
    if not inside:
        if name in helpers:
            raise SourceError(f"{ADVICE.name}: {where} refers to {name!r} of the core, which has no text to show; write it inside of anyOf")
        if (CAN_FAIL | ({"type"} if own else set())) & set(node) and not node.get("description"):
            raise SourceError(f"{ADVICE.name}: the rule at {where} has no description to show")
        if node.get("description") and not ID.fullmatch(str(node.get("title"))):
            raise SourceError(f"{ADVICE.name}: the rule at {where} needs a title in small letters and hyphens, which is the id of the advice")
        if {"if", "propertyNames"} & set(node) and node.get("description"):
            raise SourceError(f"{ADVICE.name}: {where} has if or propertyNames, so the description belongs one step below")
    elif name:
        _counted(schema, schema["$defs"][name], f"/$defs/{name}", helpers, own, True)
    for key, value in _parts(node, ("properties", "allOf", *ONE)):
        _counted(schema, value, f"{where}/{key}", helpers, own, inside)
    for key, value in _parts(node, ("anyOf", "oneOf", "not", "if", "contains")):
        _counted(schema, value, f"{where}/{key}", helpers, own, True)


def build_advice() -> Tuple[Dict[str, Any], Dict[str, Any], str]:
    """The register, the advice, and the version they are for. SourceError when a source is wrong."""
    from jsonschema import Draft202012Validator
    from jsonschema.exceptions import SchemaError

    core = build()
    version = core["$id"].rsplit("fluid-schema-", 1)[1][: -len(".json")]
    doc = register(core, version)
    own = read_json(ADVICE)
    _exactly(ADVICE.name, own, ("$comment", "edition", "places", "rules", "code", "$defs"))
    want = _wanted(core, doc, own)

    definitions = core["$defs"]
    alive: Set[str] = set()
    while True:
        more = {name for name in definitions if name not in alive and _way(definitions[name], f"/$defs/{name}", want, alive)}
        if not more:
            break
        alive |= more
    root = _way({key: value for key, value in core.items() if key != "$defs"}, "", want, alive)
    made = {name: _way(definitions[name], f"/$defs/{name}", want, alive) for name in alive}

    # What the rules refer to: a definition of the advice, or one of the core as it is.
    for name, definition in own["$defs"].items():
        if name in definitions:
            raise SourceError(f"{ADVICE.name}: the definition {name!r} is also in the core")
        made[name] = definition
    todo = [root, *made.values()]
    used: Set[str] = set()
    helpers: Set[str] = set()
    while todo:
        for _, rule in rules_in(todo.pop(), ""):
            name = str(rule.get("$ref", ""))[len(REF_HEAD):]
            if name and name not in used:
                used.add(name)
                if name not in made:
                    if name not in definitions:
                        raise SourceError(f"{ADVICE.name}: a rule refers to {name!r}, which nobody defines")
                    helpers.add(name)
                    made[name] = {key: value for key, value in definitions[name].items() if key not in ("title", "description")}
                    todo.append(made[name])
    unused = sorted(set(made) - used)
    if unused:
        raise SourceError(f"{ADVICE.name}: nothing refers to {unused[0]!r}")
    # A tool finds here which advice needs code in this version, and its text.
    for name, text in own["code"].items():
        _text(f"{ADVICE.name}: code {name!r}", text)
        if name in made or name in definitions:
            raise SourceError(f"{ADVICE.name}: {name!r} under code is also a definition")
        made[name] = {"$comment": NEEDS_CODE, "title": name, "description": text}

    schema = {
        "$schema": core["$schema"],
        "title": f"Advice for FLUID {version}, edition {own['edition']}, with edition {doc['edition']} of the register",
        "description": "For contracts that are valid. What this schema refuses is advice, and the contract stays valid. "
        "Show the description of the rule and not the message of the validator, which can repeat a secret. The title of the rule is the id of the advice. "
        "A failed rule without a description is a part of a larger one. "
        f"Some advice needs code, and here are only its texts, as definitions: {', '.join(sorted(own['code']))}.",
        **root,
        "$defs": {name: made[name] for name in sorted(made)},
    }
    reached = {place for place in want if _at(schema, place)}
    lost = sorted(set(want) - reached)
    if lost:
        raise SourceError(f"{ADVICE.name}: {lost[0]}: no way leads there")
    try:
        Draft202012Validator.check_schema(schema)
    except SchemaError as exc:
        raise SourceError(f"{ADVICE.name}: not a valid JSON Schema at {'/'.join(map(str, exc.absolute_path))}: {exc.message}") from exc
    for place, rule in [*own["rules"].items(), *((f"/$defs/{name}", rule) for name, rule in own["$defs"].items())]:
        _agreed(place, rule)
        _counted(schema, rule, place, helpers, True)
    for place, rule in [("", root), *((f"/$defs/{name}", made[name]) for name in sorted(set(made) - helpers))]:
        _counted(schema, rule, place, helpers, False)
    texts: Dict[str, str] = {}
    for place, rule in rules_in(schema, ""):
        if place and rule.get("description") and texts.setdefault(rule["title"], rule["description"]) != rule["description"]:
            raise SourceError(f"{ADVICE.name}: at {place}: the id {rule['title']!r} has two texts, and one id is one advice")
    words = keywords()
    for place, rule in rules_in(schema, ""):
        doubt = doubt_about(rule, words)
        if doubt:
            raise SourceError(f"{ADVICE.name}: at {place or '/'}: {doubt}")
    return doc, schema, version


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, metavar="DIR", help="also write the register and the advice to this folder")
    args = ap.parse_args(argv)
    try:
        doc, advice, version = build_advice()
    except ImportError:
        print("build-advice: jsonschema is not installed", file=sys.stderr)
        return 2
    except SourceError as exc:
        print(f"build-advice: {exc}", file=sys.stderr)
        return 1
    if args.out:
        try:
            args.out.mkdir(parents=True, exist_ok=True)
            for name, content in ((f"fluid-advice-{version}.json", advice), ("fluid-register.json", doc)):
                (args.out / name).write_text(as_text(content), encoding="utf-8")
        except OSError as exc:
            print(f"build-advice: cannot write to {args.out}: {exc}", file=sys.stderr)
            return 2
    own = read_json(ADVICE)
    waiting = still_waiting()
    print(
        f"register, edition {doc['edition']}: {len(doc['names'])} names and {len(doc['words'])} words of {len(doc['kinds'])} kinds\n"
        f"advice for {version}, edition {own['edition']}: {len(own['places'])} places for names, {len(own['rules'])} more rules, {len(own['code'])} that need code\n"
        f"ids: {', '.join(sorted({rule['title'] for place, rule in rules_in(advice, '') if place and rule.get('description')}))}"
        + (f"\nnot in this version yet: {', '.join(waiting)}" if waiting else "")
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
