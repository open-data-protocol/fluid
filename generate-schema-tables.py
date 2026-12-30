#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2025 The FLUID Authors
# SPDX-License-Identifier: Apache-2.0
"""Keep the tables of fields on the pages in step with the schema.

    python3 generate-schema-tables.py            # bring every table up to date
    python3 generate-schema-tables.py --check    # say which table is not, and change nothing

A page marks a table with the object that it is about:

    <!-- fields: exposes[].binding -->
    | Field | Purpose | Required | Since | Type |
    |---|---|:-:|:-:|---|

``.`` is the contract itself, ``[]`` an item of a list, ``{}`` a value under any name, and
``build.properties(acquisition)`` the settings of a build with this pattern. A marker that
ends with ``without tags, labels`` needs no row for these two members.

The script takes the latest stable version from ``scripts/schema-versions.json`` and fills
in what a schema can say:

* a row for each member of the object. A row can also name a member further down, such as
  ``encryption.kms``. A row whose field is gone goes away.
* ``Required``: a tick when the member is always required, "one of" when one of several is,
  and "sometimes" when it depends on something else in the contract.
* ``Since``: the version from which the field has been there without a gap.
* ``Type``: the type, or the values. An object without a table of its own shows its members,
  with a tick at those that are always required in it. A pattern beside fixed values shows how it begins, such as ``dbt-…``. The default of
  the schema stands after it, unless the member is always required. A listed member that
  came later than the field itself has its version.
* An experimental part is marked, with a link to the list.

Every other column belongs to people. The script keeps its text. Only a new row gets one:
the first sentence of the description in the schema. A field without any text is an error,
so somebody writes it. After a run without --check, the script also names the fields that
the version before describes with other words, because their text can be out of date.

Exit 0 when all is well, 1 when a table is not up to date or a text is missing, 2 when a
marker or a table cannot be read. That includes a marker or a column with a typing error,
a line right under a table (it would be a row), and a table without a marker beside others
with the same columns.

Prior art: ``terraform-docs`` fills the part between two markers of a page and has a mode
that only checks. No code was copied.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, Iterator, List, NamedTuple, Optional, Sequence, Set, Tuple

REPO = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO / "scripts"))

from schema_versions import schema_path, version_key, versions_here  # noqa: E402

MARK = re.compile(r"^<!-- fields: (\S+)(?: without ([A-Za-z, ]+))? -->$")
LOOKS_LIKE_ONE = re.compile(r"<!--\s*fields\b", re.I)
BY_SCRIPT = ("Required", "Since", "Type")
# These pages describe a whole contract, so they cannot lose the table for it unnoticed.
WHOLE = ("docs/schema/cheatsheet.md", "docs/schema/specification.md")
COLUMNS = ("Field", "Member", "Purpose", "Meaning", *BY_SCRIPT)
STEP = re.compile(r"([A-Za-z0-9_-]+)(\(([a-z-]+)\))?((?:\[\]|\{\})*)")
EXPERIMENTAL = "[experimental](/fluid/releases/{version}#experimental-parts)"
# Definitions with a name that says more than their type.
NAMED = {
    "identifier": "identifier",
    "isoDuration": "duration",
    "semver": "version",
    "semverRange": "version range",
    "availabilityPct": "percentage",
    "tags": "tag[]",
    "labels": "map<string, string>",
    "openName": "name",
    "columnType": "column type",
}
MANY = 30  # more values than this are counted and not listed


class PageError(ValueError):
    """A marker or a table that the script cannot read."""


class Part(NamedTuple):
    """One schema that describes a place in the contract."""

    node: Dict[str, Any]
    pointer: str
    always: bool  # false below a condition or a choice


@lru_cache(maxsize=None)
def schema(version: str) -> Dict[str, Any]:
    return json.loads((REPO / schema_path(version)).read_text(encoding="utf-8"))


def _parts(version: str, node: Any, pointer: str, always: bool = True) -> Iterator[Part]:
    """The node, and everything that a reference, a condition or a choice adds to it."""
    if not isinstance(node, dict):
        return
    yield Part(node, pointer, always)
    ref = node.get("$ref")
    if isinstance(ref, str) and ref.startswith("#/"):
        target: Any = schema(version)
        for step in ref[2:].split("/"):
            target = target[step.replace("~1", "/").replace("~0", "~")]
        yield from _parts(version, target, ref[1:], always)
    for index, more in enumerate(node.get("allOf", [])):
        yield from _parts(version, more, f"{pointer}/allOf/{index}", always)
    for word in ("anyOf", "oneOf"):
        for index, more in enumerate(node.get(word, [])):
            yield from _parts(version, more, f"{pointer}/{word}/{index}", False)
    for word in ("then", "else"):
        if word in node:
            yield from _parts(version, node[word], f"{pointer}/{word}", False)


def _all(version: str, parts: Sequence[Part]) -> List[Part]:
    return [more for part in parts for more in _parts(version, *part)]


def members(version: str, parts: Sequence[Part]) -> Dict[str, List[Part]]:
    found: Dict[str, List[Part]] = {}
    for part in _all(version, parts):
        for name, node in part.node.get("properties", {}).items():
            if node is not False:
                found.setdefault(name, []).append(Part(node, f"{part.pointer}/properties/{name}", part.always))
    return found


def _below(version: str, parts: Sequence[Part], word: str) -> List[Part]:
    """What stands under ``items`` or ``additionalProperties``."""
    return [Part(p.node[word], f"{p.pointer}/{word}", p.always) for p in _all(version, parts) if isinstance(p.node.get(word), dict)]


def _with_pattern(version: str, build: Sequence[Part], name: str, pattern: str) -> List[Part]:
    """The member `name` of a build, only as the condition for `pattern` describes it."""
    found = []
    for part in _all(version, build):
        if "if" in part.node and f'"{pattern}"' in json.dumps(part.node["if"]):
            found += members(version, [Part(part.node.get("then", {}), f"{part.pointer}/then", True)]).get(name, [])
    return found


def at(version: str, path: str) -> List[Part]:
    """The schemas for a path. Empty when this version does not have it."""
    here = [Part(schema(version), "", True)]
    if path == ".":
        return here
    end = 0
    for step in STEP.finditer(path):
        if step.start() != end:
            break
        name, pattern, down = step[1], step[3], step[4]
        here = _with_pattern(version, here, name, pattern) if pattern else members(version, here).get(name, [])
        for word in re.findall(r"\[\]|\{\}", down):
            here = _below(version, here, "items" if word == "[]" else "additionalProperties")
        end = step.end() + 1  # the dot
    if end != len(path) + 1:
        raise PageError(f"cannot read the path {path!r}")
    return here


def join(path: str, field: str) -> str:
    return field if path == "." else f"{path}.{field}"


# --------------------------------------------------------------------------
# what a schema can say about a field
# --------------------------------------------------------------------------


def since(versions: Sequence[str], path: str) -> str:
    """The first version of the unbroken run up to the newest one."""
    first = versions[-1]
    for version in reversed(versions):
        if not at(version, path):
            break
        first = version
    return first


def required(version: str, parent: Sequence[Part], name: str) -> str:
    how = ""
    for part in _all(version, parent):
        if name in part.node.get("required", []):
            if part.always:
                return "✅"
            how = "sometimes"
        if any(name in others for others in part.node.get("dependentRequired", {}).values()):
            how = "sometimes"
        for word in ("anyOf", "oneOf"):
            choices = [choice.get("required") for choice in part.node.get(word, []) if set(choice) == {"required"}]
            if [name] in choices:
                return "one of"
    return how


def _code(text: Any) -> str:
    return f"`{text}`"


def _form(pattern: str) -> str:
    """How a text begins that fits the pattern: ``dbt-…`` for ``^dbt-[a-z0-9]+$``."""
    # Without classes and groups, a "|" that is left separates whole forms with other beginnings.
    rest, plain = "", re.sub(r"\\.|\[[^\]]*\]", "", pattern)
    while rest != plain:
        rest, plain = plain, re.sub(r"\([^()]*\)", "", plain)
    start = None if "|" in plain else re.match(r"\^((?:[A-Za-z0-9_:/-](?![*+?{]))+)", pattern)
    return _code(f"{start[1]}…") if start else "another text in a fixed form"


def type_of(facts: "Facts", parts: Sequence[Part], path: str, skip: Set[str], known: str = "") -> str:
    """The type in a few words, or the values. `skip` names members that are not listed.

    `known` is the version that the row names. A listed member that came later says so.
    """
    version, kinds = facts.version, []

    def add(kind: str) -> None:
        if kind and kind not in kinds:
            kinds.append(kind)

    def name_of(member: str) -> str:
        came = since(facts.versions, f"{path}.{member}") if known else ""
        # Before 0.5.7, a contract had another shape, so an older version helps nobody.
        notes = [came] if came and version_key(came) > max(version_key(known), version_key("0.5.7")) else []
        if not facts.experimental(path) and facts.experimental(f"{path}.{member}"):
            notes.append("experimental")
        return _code(member) + (f" ({', '.join(notes)})" if notes else "")

    def one(part: Part) -> None:
        node, pointer, always = part
        ref = node.get("$ref", "")
        if ref.startswith("#/$defs/"):
            name = ref[len("#/$defs/") :]
            if name in NAMED:
                return add(_code(NAMED[name]))
            return one(Part(schema(version)["$defs"][name], ref[1:], always))
        if "enum" in node or "const" in node:
            values = node.get("enum", [node.get("const")])
            loose = facts.loose_values.get(pointer, ())
            listed = [_code(v) + (" (experimental)" if v in loose else "") for v in values]
            return add(" \\| ".join(listed) if len(values) <= MANY else f"one of {len(values)} values")
        choices = [Part(choice, f"{pointer}/{word}/{n}", False) for word in ("anyOf", "oneOf") for n, choice in enumerate(node.get(word, []))]
        if any({"type", "enum", "const", "pattern", "$ref"} & set(choice.node) for choice in choices):
            # Beside fixed values, "string" would say that any text is allowed.
            fixed = any({"enum", "const"} & set(choice.node) for choice in choices)
            for choice in choices:
                if fixed and "pattern" in choice.node:
                    add(_form(choice.node["pattern"]))
                else:
                    one(Part({"type": node["type"], **choice.node}, *choice[1:]) if "type" in node else choice)
            return None
        for kind in node["type"] if isinstance(node.get("type"), list) else [node.get("type")]:
            if kind == "array":
                inner = type_of(facts, _below(version, [part], "items"), f"{path}[]", skip, known)
                if " \\| " in inner or not inner.startswith("`"):
                    add(f"list of {inner}" if inner else _code("list"))
                else:
                    add(re.sub(r"^`([^`]*)`", r"`\1[]`", inner))
            elif kind in ("integer", "number"):
                low, high = node.get("minimum"), node.get("maximum")
                add(_code(kind) + (f" {low} to {high}" if None not in (low, high) else f" ≥ {low}" if low is not None else f" ≤ {high}" if high is not None else ""))
            elif kind == "object" or "properties" in node:
                # Its own members, and those that a reference adds. Not those that only a condition adds.
                found = [*members(version, [part]), *(name for name, where in members(version, parts).items() if any(p.always for p in where))]
                names = [name for name in dict.fromkeys(found) if name not in skip and part.node.get("properties", {}).get(name) is not False]
                values = [] if names else _below(version, [part], "additionalProperties")
                if values:
                    add(f"{_code('map')} of {type_of(facts, values, path + '{}', skip, known)}")
                else:
                    listed = [name_of(name) + (" ✅" if required(version, [part], name) == "✅" else "") for name in names]
                    add(_code("object") + (f": {', '.join(listed)}" if names and not facts.has_table(path) else ""))
            elif kind:
                add(_code(kind) + (f" ({node['format']})" if "format" in node else ""))
        return None

    sure = [part for part in parts if part.always]
    for part in sure or parts:
        one(part)
    return " \\| ".join(kinds)


def default_of(version: str, parts: Sequence[Part]) -> str:
    """The value that counts when the member is not there, as the schema names it."""
    for part in _all(version, parts):
        if part.always and "default" in part.node:
            value = part.node["default"]
            return f", default {_code(value if isinstance(value, str) else json.dumps(value))}"
    return ""


def text_of(version: str, parts: Sequence[Part]) -> str:
    """The first sentence of the description, without the note about the version."""
    for part in _all(version, parts):
        text = " ".join(str(part.node.get("description", "")).split())
        text = re.sub(r"^NEW in v[0-9.]+(?: \([a-z]+\))?[:,]? *", "", text)
        if text:
            first = re.match(r"(.+?(?<!e\.g)(?<!i\.e)[.!?])(?= |$)", text)
            sentence = first[1] if first else text + "."
            return (sentence[0].upper() + sentence[1:]).replace("|", "\\|")
    return ""


# --------------------------------------------------------------------------
# pages
# --------------------------------------------------------------------------


def _cells(line: str) -> List[str]:
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip())[1:-1]]


class Facts:
    """The latest stable version, all versions up to it, and its experimental parts."""

    def __init__(self) -> None:
        record = json.loads((REPO / "scripts" / "schema-versions.json").read_text(encoding="utf-8"))
        self.version: str = record["latestStable"]
        self.versions = [v for v in versions_here() if "-" not in v and version_key(v) <= version_key(self.version)]
        parts = json.loads((REPO / "scripts" / "experimental-parts.json").read_text(encoding="utf-8")).get(self.version, {}).get("parts", [])
        self.loose = {pointer for part in parts for pointer in part.get("members", [])}
        self.loose_values = {pointer: set(values) for part in parts for pointer, values in part.get("values", {}).items()}
        self.tables: Set[str] = set()  # the objects with a table on the page in hand
        self.anew: Dict[str, None] = {}  # the fields that the version before describes with other words

    def definitions(self, path: str) -> Set[str]:
        """The definitions that describe this place, such as ``/$defs/column``."""
        return {part.pointer for part in _all(self.version, at(self.version, path)) if re.fullmatch(r"/\$defs/[^/]+", part.pointer) and part.always}

    def notice(self, path: str) -> None:
        """Note the field when its description is not that of the version before."""

        def words(version: str) -> List[Any]:
            return [part.node["description"] for part in _all(version, at(version, path)) if "description" in part.node]

        before = self.versions[-2] if len(self.versions) > 1 else self.version
        if at(before, path) and words(before) != words(self.version):
            self.anew[path] = None

    def has_table(self, path: str) -> bool:
        """Whether the page has a table for this object, or for another place with the same definition."""
        if any(done == path or done.startswith(f"{path}(") for done in self.tables):
            return True
        mine = self.definitions(path)
        return bool(mine) and any(mine & self.definitions(done) for done in self.tables)

    def experimental(self, path: str) -> bool:
        """Whether the field, or something above it, is an experimental part."""
        steps = path.split(".")
        return any(part.pointer in self.loose for n in range(len(steps)) for part in at(self.version, ".".join(steps[: n + 1])))


def table(facts: Facts, path: str, skip: Set[str], lines: Sequence[str], where: str) -> Tuple[List[str], List[str]]:
    """The table as it has to be, and what is wrong with its texts."""
    parent = at(facts.version, path)
    if not parent:
        raise PageError(f"{where}: {facts.version} has no {path!r}")
    if len(lines) < 2 or not re.fullmatch(r"\|[-:| ]+\|", lines[1]):
        raise PageError(f"{where}: a table with a head has to stand directly under the marker")
    head = _cells(lines[0])
    if set(head) - set(COLUMNS):
        raise PageError(f"{where}: unknown column {min(set(head) - set(COLUMNS))!r}. A table has some of: {', '.join(COLUMNS)}")
    texts = [n for n, name in enumerate(head) if n and name not in BY_SCRIPT]
    if not texts:
        raise PageError(f"{where}: the table has no column for a text")
    rows: Dict[str, List[str]] = {}
    for line in lines[2:]:
        cells = _cells(line)
        field = re.match(r"`([^`]+)`", cells[0]) if cells else None
        if not field or len(cells) != len(head):
            raise PageError(f"{where}: cannot read the row {line[:80]!r}")
        if field[1] in rows:
            raise PageError(f"{where}: two rows for {field[1]!r}")
        rows[field[1]] = cells
    direct = members(facts.version, parent)
    if skip - set(direct) - {"tags", "labels"}:
        raise PageError(f"{where}: 'without {min(skip - set(direct) - {'tags', 'labels'})}', but {path!r} has no such member")
    fields = [f for f in rows if at(facts.version, join(path, f))] + [name for name in direct if name not in rows and name not in skip]

    made, wrong = [], []
    for field in fields:
        full = join(path, field)
        above, _, name = field.rpartition(".")
        node = at(facts.version, full)
        facts.notice(full)
        cells = rows.get(field) or [_code(field), *[""] * (len(head) - 1)]
        if not cells[texts[0]]:
            cells[texts[0]] = text_of(facts.version, node)
        if not cells[texts[0]]:
            wrong.append(f"{where}: {field!r} has no text here and no description in the schema, so please write one")
        loose = facts.experimental(full)
        for n, column in enumerate(head):
            if column == "Required":
                cells[n] = required(facts.version, at(facts.version, join(path, above)) if above else parent, re.sub(r"(\[\]|\{\})+$", "", name))
            elif column == "Since":
                cells[n] = since(facts.versions, full) + (", " + EXPERIMENTAL.format(version=facts.version) if loose else "")
            elif column == "Type":
                always = required(facts.version, at(facts.version, join(path, above)) if above else parent, re.sub(r"(\[\]|\{\})+$", "", name)) == "✅"
                known = since(facts.versions, full) if "Since" in head else ""
                kind = type_of(facts, node, full, skip, known) + ("" if always else default_of(facts.version, node))
                cells[n] = (EXPERIMENTAL.format(version=facts.version) + " " if loose and "Since" not in head else "") + kind
        made.append(("| " + " | ".join(cells) + " |").replace("|  |", "| |"))
    return [*lines[:2], *made], wrong


def page(facts: Facts, text: str, name: str) -> Tuple[str, List[str]]:
    """The page with every marked table up to date, and what is wrong with its texts."""
    lines = text.split("\n")
    marks = {n: (found[1], set(re.findall("[A-Za-z]+", found[2] or ""))) for n, line in enumerate(lines) if (found := MARK.match(line))}
    for n, line in enumerate(lines):
        if LOOKS_LIKE_ONE.search(line) and n not in marks:
            raise PageError(f"{name}:{n + 1}: cannot read the marker {line.strip()[:80]!r}")
    facts.tables = {path for path, _ in marks.values()}
    out: List[str] = []
    wrong: List[str] = []
    heads: Set[Tuple[str, ...]] = set()
    alone: List[int] = []  # tables without a marker
    n = 0
    while n < len(lines):
        out.append(lines[n])
        n += 1
        if n - 1 in marks:
            end = n
            while end < len(lines) and lines[end].startswith("|"):
                end += 1
            if end < len(lines) and lines[end].strip():
                raise PageError(f"{name}:{end + 1}: leave an empty line under the table, because this line would be a row of it")
            heads.add(tuple(_cells(lines[n])))
            made, bad = table(facts, *marks[n - 1], lines[n:end], f"{name}:{n}")
            out += made
            wrong += bad
            n = end
        elif lines[n - 1].lstrip().startswith("|") and not (n > 1 and lines[n - 2].lstrip().startswith("|")):
            alone.append(n - 1)
    if name in WHOLE and "." not in facts.tables:
        raise PageError(f"{name}: the table for the contract itself is gone, or its marker. It is <!-- fields: . -->")
    for n in alone:
        if tuple(_cells(lines[n])) in heads:
            raise PageError(f"{name}:{n + 1}: this table looks like the others, and has no marker above it")
    return "\n".join(out), wrong


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="change nothing, and exit 1 when a table is not up to date")
    args = ap.parse_args(argv)
    facts = Facts()
    problems: List[str] = []
    count = 0
    try:
        for path in sorted((REPO / "docs").glob("**/*.md")):
            name = path.relative_to(REPO).as_posix()
            text = path.read_text(encoding="utf-8")
            if name.startswith("docs/.vuepress/") or not (name in WHOLE or LOOKS_LIKE_ONE.search(text)):
                continue
            count += 1
            made, wrong = page(facts, text, name)
            problems += wrong
            if made != text:
                if args.check:
                    first = next(n for n, (a, b) in enumerate(zip(text.split("\n") + [""], made.split("\n") + [""]), 1) if a != b)
                    problems.append(f"{name}:{first}: not up to date with {facts.version}. Run python3 generate-schema-tables.py")
                else:
                    path.write_text(made, encoding="utf-8")
                    print(f"[schema-tables] {name}: up to date with {facts.version} now")
    except (PageError, KeyError) as exc:
        print(f"schema-tables: {exc}", file=sys.stderr)
        return 2
    if facts.anew and not args.check:
        print(f"[schema-tables] {facts.versions[-2]} describes these fields with other words, so read their texts: {', '.join(facts.anew)}")
    for problem in problems:
        print(f"schema-tables: {problem}", file=sys.stderr)
    if not count:
        print("schema-tables: no page has a marked table", file=sys.stderr)
        return 2
    if not problems:
        print(f"[schema-tables] every table on {count} pages is up to date with {facts.version}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
