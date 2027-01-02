#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2025 The FLUID Authors
# SPDX-License-Identifier: Apache-2.0
"""The smallest tool that reads and checks a FLUID contract. Start your own tool from it.

    python3 conformance/example_tool.py [--schemas DIR] FILE

Exit 0 when the contract is right, 1 when it is not, and 2 when the tool cannot
read the file or fails for another reason. ``check_tool.py`` can test it. A
contract that is right can get advice, and the tool still ends with 0.

Somebody may have written a password where it does not belong. So a message names
the place and the rule, and never the value. The messages of the validator and of
the parsers can repeat it, so the tool does not show them.

Prior art for a limit on the aliases of YAML: go-yaml (https://github.com/yaml/go-yaml,
Apache-2.0) and yaml for JavaScript (https://github.com/eemeli/yaml, ISC). No code
was copied.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import traceback
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from consistency import SINCE, problems
from environments import lost
from jsonschema import Draft202012Validator, ValidationError

# How large a contract can be, in characters, with each alias of YAML written out. A few lines
# with aliases of aliases can stand for billions of values. Each value counts for 100 characters
# more, because it takes time to check it. The largest contract that we know has a tenth of this.
LIMIT = 5_000_000
FOR_EACH_VALUE = 100


class TooLarge(Exception):
    """The file is larger than LIMIT, or it has an alias inside of its own node, which has no end."""


def size(node: Any, known: Dict[int, int]) -> int:
    """How large a node of YAML is with each alias written out. An alias is the same node again, so a node is counted once."""
    if id(node) not in known:
        known[id(node)] = LIMIT  # for an alias inside of its own node
        # The value of a node is a text, a list of nodes, or a list of pairs of nodes.
        inside = [] if isinstance(node.value, str) else [part for one in node.value for part in (one if isinstance(one, tuple) else [one])]
        text = len(node.value) if isinstance(node.value, str) else 0
        known[id(node)] = FOR_EACH_VALUE + text + sum(size(part, known) for part in inside)
    return known[id(node)]


def read(path: Path) -> Any:
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".json":
        # In JSON there are no aliases, and a comma stands before each value but the first one.
        if len(text) + FOR_EACH_VALUE * text.count(",") > LIMIT:
            raise TooLarge
        return json.loads(text)
    import yaml

    class Loader(yaml.SafeLoader):
        pass

    # The schema wants a date as text, so this loader does not make a date from it.
    Loader.yaml_implicit_resolvers = {
        first: [(tag, pattern) for tag, pattern in resolvers if tag != "tag:yaml.org,2002:timestamp"]
        for first, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
    }
    loader = Loader(text)
    node = loader.get_single_node()
    if node is None:
        return None
    if size(node, {}) > LIMIT:
        raise TooLarge
    return loader.construct_document(node)


def where(exc: Exception) -> str:
    """Where a file cannot be read, or what kind of error it is."""
    mark = getattr(exc, "problem_mark", None)
    if mark:
        return f"line {mark.line + 1}, column {mark.column + 1}"
    if isinstance(exc, json.JSONDecodeError):
        return f"line {exc.lineno}, column {exc.colno}"
    return type(exc).__name__


def place(way: Iterable[Any]) -> str:
    """Where a value stands. A name that does not look like one is a * there, because {password:x} has the name password:x."""
    return "".join(f"/{name}" if re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", str(name)) else "/*" for name in way) or "/"


def rule(error: ValidationError) -> str:
    """The name of the rule, and what it asks for when that is short. Both come from the schema."""
    asks = error.validator_value
    if isinstance(asks, (str, int, float)) or isinstance(asks, list) and all(isinstance(one, str) for one in asks):
        return f"{error.validator} {json.dumps(asks)[:200]}"
    return str(error.validator)


def check(contract: Any, schemas: Path) -> Tuple[List[str], List[str]]:
    """Why the contract is not right, and the advice for it. The first list is empty when the contract is right."""
    if not isinstance(contract, dict):
        return ["the file is not an object"], []
    # The contract never becomes a part of a path: the version is looked up in the list of files.
    known = {path.stem[len("fluid-schema-") :]: path for path in schemas.glob("**/fluid-schema-*.json")}
    version = contract.get("fluidVersion")
    if not isinstance(version, str) or version not in known:
        return [f"/fluidVersion: this tool has no schema for this version. It has: {', '.join(sorted(known))}"], []
    validator = Draft202012Validator(json.loads(known[version].read_text(encoding="utf-8")))
    errors = sorted(validator.iter_errors(contract), key=lambda error: str(list(error.absolute_path)))
    if errors:
        return [f"{place(error.absolute_path)}: {rule(error)}" for error in errors], []
    if tuple(int(n) for n in version.split("-")[0].split("."))[: len(SINCE)] < SINCE:
        return [], []

    # From here on, only for 0.8 and later: the rules of consistency, and the advice beside the schema.
    wrong = [f"{place(p['pointer'].split('/')[1:])}: rule {p['rule']}" for p in problems(contract)]
    if wrong:
        return wrong, []
    file = known[version].parent / "advice.json"
    if not file.is_file():
        return [], ["not checked, because there is no advice.json beside the schema"]
    advice = json.loads(file.read_text(encoding="utf-8"))
    found = Draft202012Validator(advice).iter_errors(contract)
    # Only a failed rule with a description is advice. The others are parts of one.
    rules = [(place(error.absolute_path), error.schema) for error in found if isinstance(error.schema, dict) and error.schema.get("description")]
    # Some advice needs code. It is for this version when the file has a text for its id.
    rules += [(place(one["pointer"].split("/")[1:]), advice["$defs"][one["id"]]) for one in lost(contract) if one["id"] in advice["$defs"]]
    return [], sorted(f"{at}: {one['title']}. {one['description']}" for at, one in rules)


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("--schemas", type=Path, metavar="DIR", default=Path(__file__).resolve().parent.parent / "schema")
    ap.add_argument("file", type=Path, metavar="FILE")
    args = ap.parse_args(argv)

    if not any(args.schemas.glob("**/fluid-schema-*.json")):
        print(f"there is no schema file in {args.schemas}", file=sys.stderr)
        return 2
    try:
        contract = read(args.file)
    except Exception as exc:
        print(f"cannot read {args.file}: {where(exc)}", file=sys.stderr)
        return 2
    wrong, advice = check(contract, args.schemas)
    if wrong:
        print("not right:", *wrong[:5], sep="\n  ")
        return 1
    print("right")
    if advice:
        print("advice:", *advice, sep="\n  ")
    if contract.get("requiredExtensions"):
        print(f"This tool does not know these required extensions: {', '.join(contract['requiredExtensions'])}")
        print("It may check the contract. A tool must not build, publish or give access with it.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        # Python ends a crash with exit code 1, which would read as "not right".
        traceback.print_tb(exc.__traceback__)
        print(type(exc).__name__, file=sys.stderr)
        sys.exit(2)
