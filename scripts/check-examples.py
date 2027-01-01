#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2025 The FLUID Authors
# SPDX-License-Identifier: Apache-2.0
"""Check every YAML example in README.md and on the pages under docs/.

    python3 scripts/check-examples.py

A block that is a whole contract (fluidVersion, kind and exposes) is checked against
the schema of its fluidVersion, and from 0.8 on against the rules of consistency.
A block with nothing but comments is ignored. Every other block needs a mark in the
line above it, ``<!-- fluid-check: ... -->``, with these words. A YAML block that is not
read here is an error, such as one in a quote, behind a list mark or inside of another
block. So nothing on a page can hide an example from this check.

    merge-into=minimal@<version>  merge the block into the contract of
                                  docs/schema/minimal-contract.md, with that fluidVersion
    merge-into=prev               merge it into the result of the block before it on the page
    at=<path>                     merge it at that place, such as exposes/0, not at the top
    expect-invalid=<path>         the result must be refused at that place, such as
                                  build/execution/notifications/0
    skip, <reason>                do not check it

Merging goes member by member in objects, and a list takes the place of a list, but in
``exposes`` and ``builds`` an item is merged with the one that has its ``exposeId`` or
``id`` (with the first one when it has none), and an item with a new id is added and
takes the members that it does not have from the first one.

Exit 0 when all is well, 1 when an example is wrong, and 2 for a usage error or when
a package is missing.
"""

from __future__ import annotations

import argparse
import copy
import functools
import re
import sys
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Tuple

try:
    import yaml
    from jsonschema import Draft202012Validator
    from jsonschema.exceptions import best_match
except ImportError as exc:
    print(f"check-examples: {exc}. Run: pip install jsonschema pyyaml", file=sys.stderr)
    sys.exit(2)

from build_schema import REPO, build, read_json, version_in_work
from schema_versions import schema_path, version_key, versions_here

sys.path.insert(0, str(REPO / "conformance"))
from consistency import RULES, SINCE, problems  # noqa: E402

MINIMAL = "docs/schema/minimal-contract.md"
MARK = re.compile(r"\s*<!--\s*fluid-check\b:?\s*(.*?)\s*-->\s*")
FENCE = re.compile(r"(\s*)(`{3,}|~{3,})\s*([\w-]*)")
YAML_BLOCK = re.compile(r"(`{3,}|~{3,})\s*ya?ml\b", re.I)
IDS = {"exposes": "exposeId", "builds": "id"}


class Loader(yaml.SafeLoader):
    """YAML where a date stays text, and where a key may stand only once."""

    # The schema wants a date as text, so this loader does not make a date from it.
    yaml_implicit_resolvers = {
        first: [(tag, pattern) for tag, pattern in resolvers if tag != "tag:yaml.org,2002:timestamp"]
        for first, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
    }

    def construct_mapping(self, node: yaml.MappingNode, deep: bool = False) -> Dict[Any, Any]:
        keys = [str(self.construct_object(key, deep=True)) for key, _ in node.value if key.tag != "tag:yaml.org,2002:merge"]
        twice = [key for key in keys if keys.count(key) > 1]
        if twice:
            raise yaml.constructor.ConstructorError(None, None, f"the key {twice[0]!r} is there twice in one object", node.start_mark)
        return super().construct_mapping(node, deep)


Block = Tuple[int, Optional[str], Optional[str]]


def blocks(text: str) -> Iterator[Block]:
    """Each YAML block and each mark: the line, the words of the mark, and the YAML (None without a block)."""
    lines = text.split("\n")
    mark: Optional[Tuple[int, str]] = None
    i = 0
    while i < len(lines):
        fence = FENCE.match(lines[i])
        is_yaml = bool(fence) and fence[3].lower() in ("yaml", "yml")
        if mark and not is_yaml:
            yield mark[0], mark[1], None
            mark = None
        if fence:
            end = i + 1
            while end < len(lines) and not re.fullmatch(rf"\s*{fence[2]}{fence[2][0]}*\s*", lines[end]):
                end += 1
            if is_yaml:
                yield i + 1, mark and mark[1], "\n".join(line[len(fence[1]) :] for line in lines[i + 1 : end])
                mark = None
            i = end
        else:
            found = MARK.fullmatch(lines[i])
            if found:
                mark = (i + 1, found[1])
        i += 1
    if mark:
        yield mark[0], mark[1], None


def words(mark: str) -> Dict[str, str]:
    """The words of a mark, each with its value. ValueError when one is wrong."""
    if mark == "skip" or mark.startswith(("skip,", "skip ")):
        reason = mark[len("skip") :].strip()
        if not reason.startswith(",") or not reason[1:].strip():
            raise ValueError("a skip needs a reason, as in: skip, only the first line of a file")
        return {"skip": reason[1:].strip()}
    out: Dict[str, str] = {}
    for word in mark.split():
        name, _, value = word.partition("=")
        known = (name in ("at", "expect-invalid") and value) or (name == "merge-into" and re.fullmatch(r"prev|minimal@.+", value))
        if not known:
            raise ValueError(f"unknown word in the mark: {word}")
        out[name] = value
    if "merge-into" not in out:
        raise ValueError("the mark needs merge-into=... or skip, <reason>")
    return out


def merge(old: Any, new: Any, name: str = "") -> Any:
    """`new` merged into `old`, by the rule in the text at the top."""
    if isinstance(old, dict) and isinstance(new, dict):
        return {**old, **{key: merge(old[key], value, key) if key in old else value for key, value in new.items()}}
    if name not in IDS or not isinstance(old, list) or not isinstance(new, list):
        return new
    out = list(old)
    for item in new:
        if not out or not isinstance(item, dict):
            out.append(item)
            continue
        wanted = item.get(IDS[name])
        ids = [there.get(IDS[name]) for there in out]
        if wanted is None or wanted in ids:
            at = 0 if wanted is None else ids.index(wanted)
            out[at] = merge(out[at], item)
        else:
            out.append({**out[0], **item})
    return out


def merged(base: Any, block: Any, at: str) -> Any:
    """The contract `base` with the block merged at `at`."""
    if not at:
        return merge(base, block)
    out = copy.deepcopy(base)
    node, parts = out, at.split("/")
    try:
        for part in parts[:-1]:
            node = node[int(part) if isinstance(node, list) else part]
        last: Any = int(parts[-1]) if isinstance(node, list) else parts[-1]
        node[last] = merge(node[last], block)
    except (KeyError, IndexError, TypeError, ValueError):
        raise ValueError(f"at={at}: the contract has no such place") from None
    return out


@functools.lru_cache(maxsize=None)
def validator(version: str) -> Draft202012Validator:
    if version in versions_here():
        return Draft202012Validator(read_json(REPO / schema_path(version)))
    if version == version_in_work():
        return Draft202012Validator(build())
    raise ValueError(f"/fluidVersion: there is no schema for {version!r}")


def wrong(contract: Dict[str, Any]) -> List[str]:
    """Why the contract is not valid. Empty when it is."""
    version = contract.get("fluidVersion")
    if not isinstance(version, str):
        raise ValueError("/fluidVersion: it must be a text")
    found = []
    for error in list(validator(version).iter_errors(contract))[:3]:
        error = best_match([error])
        # A message can quote the whole value, so it is cut.
        found.append(f"/{'/'.join(map(str, error.absolute_path))}: {error.message[:160]}")
    if not found and version_key(version)[:2] >= SINCE:
        found = [f"{problem['pointer']}: {RULES[problem['rule']]}" for problem in problems(contract)][:3]
    return found


def minimal(version: str) -> Dict[str, Any]:
    text = (REPO / MINIMAL).read_text(encoding="utf-8")
    source = next(source for _, _, source in blocks(text) if source is not None)
    return {**yaml.load(source, Loader=Loader), "fluidVersion": version}


def check_page(path: Path, counts: Dict[str, int]) -> List[str]:
    """What is wrong with the examples of one page."""
    name = path.relative_to(REPO).as_posix()
    text = path.read_text(encoding="utf-8")
    found_here = list(blocks(text))
    read = {line for line, _, source in found_here if source is not None}
    errors = [
        f"{name}:{line}: this YAML block is not checked, because it stands in a quote, behind a list mark or inside of another block. Give it lines of its own, and look for a block above it that is not closed"
        for line, words_there in enumerate(text.split("\n"), 1)
        if YAML_BLOCK.search(words_there) and line not in read
    ]
    previous: Optional[Dict[str, Any]] = None
    for line, mark, source in found_here:
        try:
            if source is None:
                raise ValueError("the mark has no YAML block in the line under it")
            said = None if mark is None else words(mark)
            if said and "skip" in said:
                counts["skipped"] += 1
                previous = None  # so that the next block does not go into the one before this
                continue
            block = yaml.load(source, Loader=Loader)
            if block is None and said is not None:
                raise ValueError("the mark is above a block that has nothing but comments")
            if block is None:
                continue
            if not isinstance(block, dict):
                raise ValueError("the block is not an object")
            if said is None:
                if not {"fluidVersion", "kind", "exposes"} <= set(block):
                    raise ValueError("this block is not a whole contract. Add a mark in the line above it: <!-- fluid-check: merge-into=minimal@<version> --> or <!-- fluid-check: skip, <reason> -->")
                contract, kind = block, "whole"
            else:
                into = said["merge-into"]
                base = previous if into == "prev" else minimal(into.split("@", 1)[1])
                if base is None:
                    raise ValueError("merge-into=prev: there is no block before this one on the page")
                contract = merged(base, block, said.get("at", ""))
                kind = "invalid" if "expect-invalid" in said else "merged"
            previous = contract
            found = wrong(contract)
            counts[kind] += 1
            if kind == "invalid":
                place = "/" + said["expect-invalid"].strip("/")
                if not any(error.startswith(f"{place}: ") for error in found):
                    raise ValueError("\n    ".join([f"the mark says that {place} is refused. " + ("The result is valid" if not found else "Refused is:"), *found]))
            if kind != "invalid" and found:
                raise ValueError("\n    ".join(["not valid:", *found]))
        except (ValueError, yaml.YAMLError) as exc:
            errors.append(f"{name}:{line}: {exc}")
    return errors


def main() -> int:
    argparse.ArgumentParser(description=__doc__.split("\n")[0]).parse_args()
    pages = [REPO / "README.md", *sorted(p for p in (REPO / "docs").rglob("*.md") if ".vuepress" not in p.parts)]
    counts = {"whole": 0, "merged": 0, "invalid": 0, "skipped": 0}
    errors = [error for page in pages for error in check_page(page, counts)]
    for error in errors:
        print(error)
    print(f"{counts['whole']} whole contracts, {counts['merged']} merged blocks, {counts['invalid']} expected to be invalid, {counts['skipped']} skipped, {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
