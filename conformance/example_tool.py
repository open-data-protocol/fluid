#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2025 The FLUID Authors
# SPDX-License-Identifier: Apache-2.0
"""The smallest tool that reads and checks a FLUID contract. Start your own tool from it.

    python3 conformance/example_tool.py [--schemas DIR] FILE

Exit 0 when the contract is right, 1 when it is not, and 2 when the tool cannot
read the file or fails for another reason. ``check_tool.py`` can test it.
"""

from __future__ import annotations

import argparse
import json
import sys
import traceback
from pathlib import Path
from typing import Any, List, Optional, Sequence

from consistency import SINCE, problems
from jsonschema import Draft202012Validator


def read(path: Path) -> Any:
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".json":
        return json.loads(text)
    import yaml

    class Loader(yaml.SafeLoader):
        pass

    # The schema wants a date as text, so this loader does not make a date from it.
    Loader.yaml_implicit_resolvers = {
        first: [(tag, pattern) for tag, pattern in resolvers if tag != "tag:yaml.org,2002:timestamp"]
        for first, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
    }
    return yaml.load(text, Loader=Loader)


def check(contract: Any, schemas: Path) -> List[str]:
    """Why the contract is not right. Empty when it is."""
    if not isinstance(contract, dict):
        return ["the file is not an object"]
    # The contract never becomes a part of a path: the version is looked up in the list of files.
    known = {path.stem[len("fluid-schema-") :]: path for path in schemas.glob("**/fluid-schema-*.json")}
    version = contract.get("fluidVersion")
    if not isinstance(version, str) or version not in known:
        return [f"/fluidVersion: this tool has no schema for {version!r}. It has: {', '.join(sorted(known))}"]
    validator = Draft202012Validator(json.loads(known[version].read_text(encoding="utf-8")))
    errors = sorted(validator.iter_errors(contract), key=lambda error: str(list(error.absolute_path)))
    if errors:
        return ["".join(f"/{part}" for part in e.absolute_path) + f": {e.message[:200]}" for e in errors]
    if tuple(int(n) for n in version.split("-")[0].split("."))[: len(SINCE)] >= SINCE:
        return [f"{p['pointer']}: rule {p['rule']}" for p in problems(contract)]
    return []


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
        print(f"cannot read {args.file}: {exc}", file=sys.stderr)
        return 2
    wrong = check(contract, args.schemas)
    if wrong:
        print("not right:", *wrong[:5], sep="\n  ")
        return 1
    print("right")
    if contract.get("requiredExtensions"):
        print(f"This tool does not know these required extensions: {', '.join(contract['requiredExtensions'])}")
        print("It may check the contract. A tool must not build, publish or give access with it.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        # Python ends a crash with exit code 1, which would read as "not right".
        traceback.print_exc()
        sys.exit(2)
