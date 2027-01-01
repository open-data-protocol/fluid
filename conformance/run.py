#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2025 The FLUID Authors
# SPDX-License-Identifier: Apache-2.0
"""The FLUID conformance runner.

Runs the vector corpus in ``tests/`` against a FLUID schema and reports which
cases an implementation gets right. This runner is what makes "FLUID-conformant"
mean something other than "the reference implementation did not crash".

The version in work is checked too. It is the version that ``source/`` is
written for, as long as ``schema/`` has no file for it. Its schema is made in
memory by ``scripts/build_schema.py``. A valid case of this version can also say
which advice it gets; ``scripts/build_advice.py`` makes the schema for that, and
``environments.py`` has the advice that needs code.

From 0.8 on, a valid contract must also be consistent, by the rules in
``consistency.py``. A case names the problems of its contract. A valid case that
names none must have none. A case can also have the contract as it is for an
environment, by the rule in ``environments.py``.

``tests/extensions/`` has the cases for a tool that knows a shared extension. They
run with the version that ``source/`` is written for. The core must accept every
contract there, so that only the schema of the extension decides.

    python3 conformance/run.py                      # every published version, and the one in work
    python3 conformance/run.py --version 0.7.5      # one version
    python3 conformance/run.py --junit report.xml   # for CI
    python3 conformance/run.py --list               # print test ids

A run that judges nothing is not a pass: it exits 2 when no case is selected,
when a version named ``latestStable`` or ``preview`` in
``scripts/schema-versions.json``, or the version of the source, has no case to run,
and when a corpus folder has no schema.

Exit code is 0 only when every case behaves as the corpus says it must, and
every id in ``conformance/known-failures.txt`` still fails. A known failure
that starts passing is an error, not a quiet success: the corpus and the file
have to be updated together, or the record of what we cannot do yet rots.

Design borrowed (adapt-the-pattern) from prior art surveyed under
borrow-before-build:

* json-schema-org/JSON-Schema-Test-Suite (MIT) -- the corpus is data, grouped
  into per-topic files under a per-version directory, and requires only a JSON
  parser to consume. Its ``optional/`` split is ours too: ``tests/optional/``
  holds cases an implementation may legitimately not reach.
* protocolbuffers/protobuf (BSD-3-Clause) -- the failure-list file: one test id
  per line, ``#`` comments, kept sorted, so a suite can be strict without being
  merge-blocking on the day it lands.
* connectrpc/conformance (Apache-2.0) -- known-failing cases are still
  EXECUTED, so a fix flips them green loudly instead of silently.
* w3c/json-ld-api (W3C-20150513) -- asserting an expected *error code* rather
  than a message string, so the assertion survives rewording.
* flux-spec (Apache-2.0, same owner) -- the vectors envelope, and the
  meta-test discipline of proving a gate can actually fail.

Assertions are on JSON Schema keyword + RFC 6901 instance pointer, never on
message text, because message text is a rendering choice and every validator
words it differently. That is what keeps the corpus portable to ajv, to
check-jsonschema, and to an implementation in a language nobody has written
yet.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple
from xml.etree import ElementTree as ET

REPO = Path(__file__).resolve().parent.parent
TESTS_DIR = REPO / "tests"
KNOWN_FAILURES = Path(__file__).resolve().parent / "known-failures.txt"
VERSIONS_FILE = REPO / "scripts" / "schema-versions.json"
sys.path.insert(0, str(REPO / "scripts"))  # the scripts import schema_versions from there

from build_schema import SourceError, build, extensions, version_in_work, version_of_the_source  # noqa: E402
from consistency import RULES, SINCE, problems  # noqa: E402
from environments import applied, lost  # noqa: E402
from schema_versions import corpus_folder, published, schema_path, version_key, versions_here  # noqa: E402

EXTENSIONS = "extensions"  # the folder in tests/ with the cases for shared extensions
ACTIONS = ("run", "publish", "access")  # what a tool can do with a contract, in the member tool of a case

SCHEMA_URI_TEMPLATE = (
    "https://open-data-protocol.github.io/fluid/schema/fluid-schema-{version}.json"
)


class CorpusError(RuntimeError):
    """The corpus itself is malformed. Never a conformance failure."""


# --------------------------------------------------------------------------
# corpus loading
# --------------------------------------------------------------------------


def _in_work() -> Optional[str]:
    try:
        return version_in_work()
    except SourceError as exc:
        raise CorpusError(str(exc)) from exc


def discover_versions() -> List[str]:
    """The version of each corpus directory. Each must have a schema, published or in work.

    All numbered previews of X.Y.Z share the directory tests/X.Y.Z. Its cases are for
    the version in work, or else for the newest one that is published.
    """
    work = _in_work()
    try:
        newest = {corpus_folder(v): v for v in versions_here()}
    except ValueError as exc:
        raise CorpusError(str(exc)) from exc
    if work:
        newest[corpus_folder(work)] = work
    versions = []
    for child in sorted(TESTS_DIR.iterdir()):
        if not child.is_dir() or child.name in ("optional", EXTENSIONS, "__pycache__"):
            continue
        if child.name not in newest:
            raise CorpusError(f"no schema for the corpus folder tests/{child.name}")
        versions.append(newest[child.name])
    return versions


def required_versions() -> List[str]:
    """The versions people are told to use, and the one of the source: each must have a corpus."""
    try:
        source = version_of_the_source()
    except SourceError as exc:
        raise CorpusError(str(exc)) from exc
    try:
        record = json.loads(VERSIONS_FILE.read_text())
        named = {record["latestStable"], *record.get("preview", []), source}
        # The folder of a numbered preview holds the cases of the newest one only.
        newest = {corpus_folder(v): v for v in sorted(named, key=version_key)}
        return sorted(newest.values(), key=version_key)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise CorpusError(f"cannot read {VERSIONS_FILE.name}: {exc!r}") from exc


def cases_are_here(version: str) -> None:
    """All previews of a version share one folder, and its cases go on with the source. A published preview has its own in its release."""
    if "-preview." in version and version in published() and version != version_of_the_source():
        raise CorpusError(f"the cases of {version} are in the release v{version}. The ones here are for {version_of_the_source()}")


def is_right(case: Dict[str, Any]) -> bool:
    """Whether a tool has to accept the contract: its schema does, and it breaks no rule of consistency."""
    return case["valid"] and not case.get("problems")


def missing_corpora(versions: Sequence[str]) -> List[str]:
    """Required versions without a schema and at least one case."""
    return [
        v
        for v in required_versions()
        if v not in versions or not _corpus_files(v, include_optional=False)
    ]


def load_schema(version: str) -> Dict[str, Any]:
    try:
        path = REPO / schema_path(version)
    except ValueError as exc:
        raise CorpusError(str(exc)) from exc
    if path.is_file():
        return json.loads(path.read_text())
    if version != _in_work():
        raise CorpusError(f"no schema for version {version}: {path}")
    try:
        return build()
    except (SourceError, ImportError) as exc:
        raise CorpusError(str(exc)) from exc


def _corpus_files(
    version: str, include_optional: bool, group: Optional[str] = None
) -> List[Tuple[Path, bool]]:
    pattern = f"{group}.json" if group else "*.json"
    files: List[Tuple[Path, bool]] = [
        (p, False) for p in sorted((TESTS_DIR / corpus_folder(version)).glob(pattern))
    ]
    optional_dir = TESTS_DIR / "optional" / corpus_folder(version)
    if include_optional and optional_dir.is_dir():
        files += [(p, True) for p in sorted(optional_dir.glob(pattern))]
    return files


def load_extensions(version: str) -> Dict[str, Dict[str, Any]]:
    """The schemas of the shared extensions, when their cases run with this version."""
    try:
        shared = extensions() if version == version_of_the_source() else {}
    except (SourceError, ImportError) as exc:
        raise CorpusError(str(exc)) from exc
    files = {path.stem for path in (TESTS_DIR / EXTENSIONS).glob("*.json")} if shared else set()
    for name in sorted(files ^ set(shared)):
        what = "no cases for the shared extension" if name in shared else "no shared extension for the cases of"
        raise CorpusError(f"{what} {name}: tests/{EXTENSIONS}/ and source/extensions/ must have the same names")
    return shared


def load_corpus(
    version: str, include_optional: bool, group: Optional[str] = None, extension: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Flatten every case for ``version``, or for a shared extension, into a list carrying its own id.

    A case id is ``<group>/<description>``. Descriptions are required to be
    unique inside a group so ids stay stable when cases are inserted -- an
    index-based id would renumber every downstream case on an insert and
    silently repoint every known-failure entry.
    """
    cases: List[Dict[str, Any]] = []
    files = [(TESTS_DIR / EXTENSIONS / f"{extension}.json", False)] if extension else _corpus_files(version, include_optional, group)
    for path, optional in files:
        doc = json.loads(path.read_text())
        # Deliberately not rebinding `group`: it is the file filter for the whole
        # loop, and a per-file label would clobber it on the second iteration.
        label = doc.get("group") or path.stem
        if extension and (label, doc.get("corpusVersion")) != (extension, version):
            raise CorpusError(f"{path}: group must be {extension!r} and corpusVersion {version!r}")
        raw_cases = doc.get("cases")
        if not isinstance(raw_cases, list) or not raw_cases:
            raise CorpusError(f"{path}: 'cases' must be a non-empty array")

        seen: set = set()
        for case in raw_cases:
            desc = case.get("description")
            if not desc:
                raise CorpusError(f"{path}: every case needs a 'description'")
            if desc in seen:
                raise CorpusError(f"{path}: duplicate case description {desc!r}")
            seen.add(desc)
            if "contract" not in case:
                raise CorpusError(f"{path}: case {desc!r} has no 'contract'")
            if not isinstance(case.get("valid"), bool):
                raise CorpusError(f"{path}: case {desc!r} needs a boolean 'valid'")
            if case["valid"] and case.get("errors"):
                raise CorpusError(
                    f"{path}: case {desc!r} is valid but declares expected errors"
                )
            if not case["valid"] and not case.get("errors"):
                raise CorpusError(
                    f"{path}: case {desc!r} is invalid but declares no expected "
                    "errors -- an invalid case must say WHY, or it passes for "
                    "any reason at all"
                )
            for member, second in (("problems", "rule"), ("advice", "id")):
                if member in case:
                    _check_complete_list(f"{path}: case {desc!r}", case, member, second)
            if "tool" in case:
                _check_tool(f"{path}: case {desc!r}", case)
            if "applied" in case:
                _check_applied(f"{path}: case {desc!r}", case)
            if "problems" in case and not has_rules(version):
                raise CorpusError(f"{path}: case {desc!r} declares problems, and {version} has no rules of consistency")
            cases.append(
                {
                    "id": f"{label}/{desc}",
                    "group": label,
                    "optional": optional,
                    "extension": extension,
                    "source": str(path.relative_to(REPO)),
                    **case,
                }
            )
    return cases


def _check_complete_list(where: str, case: Dict[str, Any], member: str, second: str) -> None:
    """``problems`` and ``advice`` name everything that a tool says about a valid contract."""
    listed = case[member]
    if not case["valid"]:
        raise CorpusError(f"{where} is not valid, so it cannot declare {member}")
    if not isinstance(listed, list) or not all(
        isinstance(item, dict)
        and set(item) == {"pointer", second}
        and isinstance(item["pointer"], str)
        and (item["pointer"] == "" or item["pointer"].startswith("/"))
        and isinstance(item[second], str)
        and item[second]
        for item in listed
    ):
        raise CorpusError(f"{where}: {member!r} must be a list of objects with exactly 'pointer' and {second!r}")
    if len({(item["pointer"], item[second]) for item in listed}) != len(listed):
        raise CorpusError(f"{where}: {member!r} has the same pointer and {second} twice")
    unknown = sorted({item["rule"] for item in listed} - set(RULES)) if member == "problems" else []
    if unknown:
        raise CorpusError(f"{where}: {unknown[0]!r} is no rule of consistency")


def _check_applied(where: str, case: Dict[str, Any]) -> None:
    """``applied`` has the contract as it is for each environment that it names."""
    given = case["applied"]
    if not isinstance(given, dict) or not given or not all(isinstance(contract, dict) for contract in given.values()):
        raise CorpusError(f"{where}: 'applied' must have a contract for at least one environment")
    if not case["valid"] or case.get("problems"):
        raise CorpusError(f"{where} is not valid and consistent, so it cannot declare 'applied'")
    for name, contract in given.items():
        if name not in case["contract"].get("environments", {}):
            raise CorpusError(f"{where}: the contract has no environment {name!r}")
        if "environments" in contract:
            raise CorpusError(f"{where}: the contract for {name!r} has no member 'environments'")


def _check_tool(where: str, case: Dict[str, Any]) -> None:
    """``tool`` says what a tool does with a contract that has something it cannot know."""
    tool = case["tool"]
    if not isinstance(tool, dict) or set(tool) != {"unknown", "stops"}:
        raise CorpusError(f"{where}: 'tool' must have exactly 'unknown' and 'stops'")
    if not isinstance(tool["stops"], list) or tool["stops"] != [action for action in ACTIONS if action in tool["stops"]]:
        raise CorpusError(f"{where}: 'stops' must be a list of {', '.join(ACTIONS)}, in this order")
    if not isinstance(tool["unknown"], list) or not tool["unknown"]:
        raise CorpusError(f"{where}: 'unknown' must be a list with at least one pointer")
    for pointer in tool["unknown"]:
        if not isinstance(pointer, str) or not pointer.startswith("/"):
            raise CorpusError(f"{where}: {pointer!r} is no pointer to a place in the contract")
        node: Any = case["contract"]
        for step in pointer.split("/")[1:]:
            step = step.replace("~1", "/").replace("~0", "~")
            try:
                node = node[int(step)] if isinstance(node, list) else node[step]
            except (KeyError, IndexError, ValueError, TypeError) as exc:
                raise CorpusError(f"{where}: there is nothing at {pointer!r}") from exc


def has_rules(version: str) -> bool:
    """Whether the rules of consistency are a part of this version."""
    return version_key(version)[: len(SINCE)] >= SINCE


def load_advice(version: str) -> Any:
    """The validator for the advice of the version that the source is written for."""
    if version != version_of_the_source():
        raise CorpusError(f"a case of {version} declares advice, and only the version of the source has advice")
    try:
        from jsonschema import Draft202012Validator

        from build_advice import build_advice

        return Draft202012Validator(build_advice()[1])
    except (SourceError, ImportError) as exc:
        raise CorpusError(str(exc)) from exc


# --------------------------------------------------------------------------
# validation
# --------------------------------------------------------------------------


def _build_validators(schema: Dict[str, Any]) -> Dict[bool, Any]:
    """One validator per tier, keyed by whether `format` is asserted.

    In JSON Schema 2020-12 `format` is an ANNOTATION by default, not an
    assertion: a conformant validator may accept "not-an-email" for
    {"format": "email"}. FLUID now says the same -- a validator MUST NOT reject
    a document solely because a string fails the format named for it -- under
    "Validation semantics" in the specification. Its reference implementation
    does not assert formats either.

    So the core corpus is checked WITHOUT format assertion, which is both the
    specified reading and the universally-agreed one, and cases that depend on
    formats being assertive live in tests/optional/, exactly where
    JSON-Schema-Test-Suite puts its own format tests. That keeps the core
    corpus runnable by any conformant validator while still serving the
    implementations that opt into asserting formats.

    This split predates the specification stating a position and is unchanged
    by it: what changed is that the core tier's behaviour is now required
    rather than merely the safer of two available readings.
    """
    try:
        from jsonschema import Draft202012Validator, FormatChecker
    except ImportError:  # pragma: no cover - environment problem, not a failure
        sys.exit(
            "conformance: the reference runner needs 'jsonschema'.\n"
            "  pip install jsonschema>=4.22\n"
            "An implementation in another language does not need this runner; "
            "the corpus under tests/ is plain JSON."
        )
    return {
        False: Draft202012Validator(schema),
        True: Draft202012Validator(schema, format_checker=FormatChecker()),
    }


def _pointer(error) -> str:
    """RFC 6901 pointer for the instance location that failed."""
    out = ""
    for part in error.absolute_path:
        out += "/" + str(part).replace("~", "~0").replace("/", "~1")
    return out


def _observed(error) -> Dict[str, Any]:
    obs = {"pointer": _pointer(error), "keyword": error.validator}
    # For 'required', the useful discriminator is WHICH property is missing.
    # jsonschema puts it in the message; the schema keeps it in validator_value
    # only as the full list, so recover it from the message deterministically.
    if error.validator == "required":
        msg = error.message
        if "'" in msg:
            obs["detail"] = msg.split("'")[1]
    elif error.validator == "additionalProperties":
        obs["detail"] = ", ".join(sorted(_extra_props(error)))
    return obs


def _extra_props(error) -> Iterable[str]:
    allowed = set()
    schema = error.schema or {}
    allowed |= set((schema.get("properties") or {}).keys())
    instance = error.instance if isinstance(error.instance, dict) else {}
    return sorted(set(instance.keys()) - allowed)


def _matches(expected: Dict[str, Any], observed: Sequence[Dict[str, Any]]) -> bool:
    """An expectation matches if some observed error agrees on every field it names.

    Expectations are deliberately partial: a case that says only
    ``{"keyword": "required", "detail": "fluidVersion"}`` should not break when
    a future schema change moves the pointer.
    """
    for obs in observed:
        if all(obs.get(k) == v for k, v in expected.items()):
            return True
    return False


def _compare(what: str, given: Set[Tuple[str, str]], declared: Sequence[Dict[str, str]], second: str) -> Dict[str, Any]:
    """Both lists are complete, so each difference counts."""
    wanted = {(item["pointer"], item[second]) for item in declared}
    if given == wanted:
        return {"ok": True}
    return {
        "ok": False,
        "reason": f"the {what} is not as declared",
        **{
            name: [{"pointer": pointer, second: value} for pointer, value in sorted(pairs)]
            for name, pairs in (("missing", wanted - given), ("too_much", given - wanted))
        },
    }


def _result(case: Dict[str, Any], rules: bool, advisor: Any) -> Dict[str, Any]:
    """What a tool says about a valid contract beyond the schema: the problems, then the advice."""
    contract = case["contract"]
    if rules:
        found = {(p["pointer"], p["rule"]) for p in problems(contract)}
        outcome = _compare("consistency", found, case.get("problems", []), "rule")
        if not outcome["ok"]:
            return outcome
    if "advice" not in case or advisor is None:  # mutation_coverage.py asks only about the schema
        return {"ok": True}
    # Only a rule with a text for people is advice, and its title is the id. The others are parts of one.
    given = {(_pointer(e), e.schema["title"]) for e in advisor.iter_errors(contract) if isinstance(e.schema, dict) and e.schema.get("description")}
    given |= {(one["pointer"], one["id"]) for one in lost(contract)}
    return _compare("advice", given, case["advice"], "id")


def _for_an_environment(case: Dict[str, Any], validator: Any) -> Dict[str, Any]:
    """Each contract in ``applied`` is what the rule makes, and a tool can use it: valid and consistent."""
    for name, declared in case.get("applied", {}).items():
        if applied(case["contract"], name) != declared:
            return {"ok": False, "reason": f"the contract for the environment {name!r} is not as declared"}
        errors = [_observed(e) for e in validator.iter_errors(declared)]
        if errors or problems(declared):
            return {"ok": False, "reason": f"the contract for the environment {name!r} is not valid and consistent", "observed": errors[:6] or problems(declared)}
    return {"ok": True}


def run_case(case: Dict[str, Any], validators: Dict[bool, Any], rules: bool = False, advisor: Any = None) -> Dict[str, Any]:
    validator = validators[bool(case.get("optional"))]
    errors = sorted(validator.iter_errors(case["contract"]), key=lambda e: str(e.path))
    observed = [_observed(e) for e in errors]
    actually_valid = not errors

    if case["valid"]:
        if actually_valid:
            outcome = _result(case, rules, advisor)
            return _for_an_environment(case, validator) if outcome["ok"] else outcome
        return {
            "ok": False,
            "reason": "expected the contract to be VALID, but the schema rejected it",
            "observed": observed[:6],
        }

    if actually_valid:
        return {
            "ok": False,
            "reason": "expected the contract to be INVALID, but the schema accepted it",
            "observed": [],
        }

    unmet = [e for e in case["errors"] if not _matches(e, observed)]
    if unmet:
        return {
            "ok": False,
            "reason": "the contract was rejected, but not for the declared reason",
            "unmet": unmet,
            "observed": observed[:6],
        }
    return {"ok": True}


def run_extension_case(case: Dict[str, Any], core: Dict[bool, Any], own: Dict[bool, Any], rules: bool, advisor: Any = None) -> Dict[str, Any]:
    """The core accepts the contract and has nothing else to say. Then the schema of the extension gives the verdict."""
    outcome = run_case({**case, "valid": True}, core, rules, advisor)
    if not outcome["ok"]:
        return {**outcome, "reason": f"the core and not the extension: {outcome['reason']}"}
    return run_case(case, own)


# --------------------------------------------------------------------------
# known failures
# --------------------------------------------------------------------------


def load_known_failures() -> List[str]:
    if not KNOWN_FAILURES.is_file():
        return []
    ids = []
    for line in KNOWN_FAILURES.read_text().splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            ids.append(line)
    if ids != sorted(ids):
        raise CorpusError(
            f"{KNOWN_FAILURES.name} must be sorted so merges stay reviewable; "
            "run `sort -o conformance/known-failures.txt "
            "conformance/known-failures.txt`"
        )
    return ids


# --------------------------------------------------------------------------
# reporting
# --------------------------------------------------------------------------


def write_junit(path: Path, results: List[Dict[str, Any]]) -> None:
    suite = ET.Element(
        "testsuite",
        name="fluid-conformance",
        tests=str(len(results)),
        failures=str(sum(1 for r in results if r["status"] == "fail")),
        skipped=str(sum(1 for r in results if r["status"] in ("knownfail", "skip"))),
    )
    for r in results:
        case = ET.SubElement(
            suite, "testcase", classname=r["group"], name=r["id"], file=r["source"]
        )
        if r["status"] == "fail":
            failure = ET.SubElement(case, "failure", message=r["detail"][:200])
            failure.text = r["detail"]
        elif r["status"] in ("knownfail", "skip"):
            ET.SubElement(case, "skipped", message="known failure" if r["status"] == "knownfail" else "optional, does not count")
    path.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(suite).write(path, encoding="utf-8", xml_declaration=True)


def _describe(outcome: Dict[str, Any]) -> str:
    parts = [outcome.get("reason", "failed")]
    for e in outcome.get("unmet", []):
        parts.append(f"  expected error not raised: {json.dumps(e, sort_keys=True)}")
    for a in outcome.get("missing", []):
        parts.append(f"  declared but missing: {json.dumps(a, sort_keys=True)}")
    for a in outcome.get("too_much", []):
        parts.append(f"  not declared: {json.dumps(a, sort_keys=True)}")
    for o in outcome.get("observed", []):
        parts.append(f"  observed: {json.dumps(o, sort_keys=True)}")
    return "\n".join(parts)


# --------------------------------------------------------------------------
# entry point
# --------------------------------------------------------------------------


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        description="Run the FLUID conformance corpus against a published schema, or the one in work."
    )
    ap.add_argument("--version", action="append", dest="versions", metavar="X.Y.Z")
    ap.add_argument(
        "--group",
        metavar="NAME",
        help="run only one corpus file (its stem), e.g. --group agentpolicy. "
        "Other files are not even loaded, so a malformed sibling cannot mask "
        "or break the group under test.",
    )
    ap.add_argument("--junit", type=Path, metavar="PATH")
    ap.add_argument("--list", action="store_true", help="print test ids and exit")
    ap.add_argument(
        "--no-optional",
        action="store_true",
        help="skip tests/optional/, which asserts semantics beyond the schema",
    )
    ap.add_argument("-q", "--quiet", action="store_true")
    args = ap.parse_args(argv)

    try:
        versions = args.versions or discover_versions()
        for version in versions:
            cases_are_here(version)
        if not versions:
            raise CorpusError("no corpus directories found under tests/")
        known = set(load_known_failures())
        missing = [] if args.versions else missing_corpora(versions)
        if missing:
            raise CorpusError(
                f"no corpus for {', '.join(missing)}, named in {VERSIONS_FILE.name} or in the source"
            )
    except CorpusError as exc:
        print(f"conformance: {exc}", file=sys.stderr)
        return 2

    results: List[Dict[str, Any]] = []
    selected = 0
    for version in versions:
        try:
            cases = load_corpus(
                version,
                include_optional=not args.no_optional,
                group=args.group,
            )
            validators = _build_validators(load_schema(version))
            own: Dict[str, Dict[bool, Any]] = {}
            for name, schema in load_extensions(version).items():
                if args.group in (None, name):
                    own[name] = _build_validators(schema)
                    cases += load_corpus(version, include_optional=False, extension=name)
            advisor = load_advice(version) if any("advice" in c for c in cases) else None
        except CorpusError as exc:
            print(f"conformance: {exc}", file=sys.stderr)
            return 2

        # With --group, a version may rightly lack that file.
        if not cases and not args.group:
            print(f"conformance: no cases for {version}", file=sys.stderr)
            return 2

        for case in cases:
            test_id = f"{version}/{case['id']}"
            selected += 1
            if args.list:
                print(test_id)
                continue
            if case["extension"]:
                outcome = run_extension_case(case, validators, own[case["extension"]], has_rules(version), advisor)
            else:
                outcome = run_case(case, validators, has_rules(version), advisor)
            expected_fail = test_id in known
            if outcome["ok"]:
                status = "unexpectedpass" if expected_fail else "pass"
                detail = (
                    "listed in known-failures.txt but PASSED -- remove the entry"
                    if expected_fail
                    else ""
                )
            else:
                status = "knownfail" if expected_fail else "fail"
                detail = _describe(outcome)
            results.append(
                {
                    "id": test_id,
                    "group": f"{version}.{case['group']}",
                    "source": case["source"],
                    "status": status,
                    "detail": detail,
                }
            )

    if not selected:
        what = f" in group {args.group!r}" if args.group else ""
        print(f"conformance: no test cases selected{what}; nothing was checked", file=sys.stderr)
        return 2

    if args.list:
        return 0

    ran = {r["id"] for r in results}
    stale = [] if args.group else sorted(known - ran)
    failed = [r for r in results if r["status"] == "fail"]
    unexpected = [r for r in results if r["status"] == "unexpectedpass"]
    knownfail = [r for r in results if r["status"] == "knownfail"]

    if not args.quiet:
        for r in failed + unexpected:
            marker = "FAIL" if r["status"] == "fail" else "UNEXPECTED PASS"
            print(f"\n{marker}  {r['id']}\n  ({r['source']})\n{r['detail']}")

    print(
        f"\nfluid conformance: {len(results)} cases, "
        f"{len(results) - len(failed) - len(unexpected) - len(knownfail)} passed, "
        f"{len(failed)} failed, {len(unexpected)} unexpectedly passed, "
        f"{len(knownfail)} known failures"
    )
    for entry in stale:
        print(f"  stale known-failure (no such test): {entry}", file=sys.stderr)

    if args.junit:
        write_junit(args.junit, results)
        print(f"  junit: {args.junit}")

    return 1 if (failed or unexpected or stale) else 0


if __name__ == "__main__":
    sys.exit(main())
