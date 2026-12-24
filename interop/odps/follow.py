#!/usr/bin/env python3
"""Read each consumer case the way a consumer would, and compare with the expected result.

A case is a folder of cases/ with an ODPS product, the documents its addresses stand
for, and expected.yaml. This script follows

    pricing plan -> access profile -> contract profile -> document -> output and build

and compares what an ODPS product and an ODCS contract say about the same things.
cases/README.md describes the result. The script never writes expected.yaml.

It is not a reader for any product. It stops when it meets a part it has no rule for,
so nothing is passed over without a word.

Usage:
    python3 interop/odps/follow.py              # check every case
    python3 interop/odps/follow.py --self-test  # the checks, tried on changed copies of the cases

The schemas are the pinned ones of generate.py. ``--cache DIR`` keeps them.

Exit 0 when all is well, 1 when something is wrong, 2 when it could not check.
Needs jsonschema[format] and PyYAML.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
from fractions import Fraction
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Set, Tuple

import yaml
from generate import (
    PINNED,
    REPO,
    CannotCheck,
    contract_id,
    contracts_in,
    load_yaml,
    pinned_schema,
    schema_errors,
)

CASES = Path(__file__).resolve().parent / "cases"
PRODUCT, EXPECTED = "product.odps.yaml", "expected.yaml"
ACCESS = "#/product/dataAccess/"
CONTRACT = "#/product/contract/"
HASHES = {"SHA-256": hashlib.sha256, "SHA-384": hashlib.sha384, "SHA-512": hashlib.sha512}
# ODPS service level -> the ODCS one that states the same thing
SAME_LEVEL = {"uptime": "availability", "updateFrequency": "frequency"}
# ODCS service levels that ODPS has no field for
ONLY_ODCS = {"retention"}
# ODPS quality dimension -> the ODCS metric that measures it on a column
SAME_QUALITY = {"completeness": "nullValues", "uniqueness": "duplicateValues"}
# Spellings of one unit. Any other unit is the same only as itself.
UNITS = {"h": "hours", "hour": "hours", "d": "days", "day": "days", "y": "years", "yr": "years"}
# What a document of an unexpected shape raises on the way. Reported, never passed over.
UNREADABLE = (ValueError, KeyError, TypeError, AttributeError, ArithmeticError)

# The files of one case, by name. Held in memory so that the self-test can change a copy.
Files = Dict[str, bytes]


class Broken(ValueError):
    """The case cannot be followed here."""


class Case:
    """One case while it is followed: its files, what was used, and what is wrong."""

    def __init__(self, files: Files, addresses: Dict[str, str], schemas: Dict[str, Any]) -> None:
        self.files, self.addresses, self.schemas = files, addresses, schemas
        self.used: Set[str] = set()  # addresses that were followed
        self.problems: List[str] = []

    def file_at(self, address: str) -> str:
        """The name of the file that stands for an address. Nothing is downloaded."""
        self.used.add(address)
        name = self.addresses.get(address)
        if name is None:
            raise Broken(f"{address}: has no entry in files")
        if name not in self.files:
            raise Broken(f"{address}: stands for {name}, which is not in the case")
        return name


def contract_errors(case: Case, name: str, document: Any, profile: Dict[str, Any]) -> List[str]:
    """What the contract file gets wrong, against the type and version its profile states."""
    kind, version = profile.get("type"), profile.get("version")
    if not isinstance(document, dict):
        return [f"{name}: is not a contract"]
    fluid = REPO / "schema" / f"fluid-schema-{version}.json"
    if kind == "ODCS" and f"odcs-{version}" in PINNED:
        schema = case.schemas[f"odcs-{version}"]
        stated = str(document.get("apiVersion", "")).lstrip("v")
    elif kind == "FLUID" and fluid.is_file():
        schema = json.loads(fluid.read_text(encoding="utf-8"))
        stated = document.get("fluidVersion")
    else:
        return [f"{name}: there is no schema here for {kind} {version}"]
    if stated != version:
        return [f"{name}: is version {stated}, the profile says {version}"]
    return schema_errors(schema, document, name)


def find_output(document: Dict[str, Any], profile: Dict[str, Any]) -> str:
    """The exposeId of the one output whose contract id is the id of the profile."""
    found = [
        expose["exposeId"]
        for expose in document["exposes"]
        if contract_id(document, expose) == profile.get("id")
    ]
    if len(found) != 1:
        raise Broken(f"id {profile.get('id')!r} belongs to {len(found)} outputs")
    return found[0]


def follow_build(case: Case, profile: Dict[str, Any], document: Any) -> Dict[str, str]:
    name = case.file_at(profile["buildURL"])
    data = case.files[name]
    found = {"build": name, "checksum": "none"}
    if "checksum" in profile:
        digest = HASHES[profile["hashType"]](data).hexdigest()
        found["checksum"] = "matches" if digest == profile["checksum"].lower() else "differs"
    if profile["type"] == "FLUID":
        try:
            if any(contract != document for contract in contracts_in(data)):
                case.problems.append(f"{name}: holds a different contract than the profile's url")
        except ValueError as exc:
            case.problems.append(f"{name}: {exc}")
    return found


def outside(reference: str) -> str:
    """A reference out of the document, which is not followed. One inside it would have to be."""
    if reference.startswith("#"):
        raise Broken(f"{reference}: there is no rule here for a profile that refers to another one")
    return reference


def follow_access(case: Case, product: Dict[str, Any], access: Dict[str, Any]) -> Tuple[Dict[str, str], Any]:
    """The result for one access profile, and its contract document when there is a valid one."""
    address = {"address": access["accessURL"]} if "accessURL" in access else {}
    if "contract" not in access:
        if "$ref" in access:  # the profile is in another document, and its contract with it
            return {"link": "not checked", **address, "reference": outside(access["$ref"])}, None
        return {"link": "none", **address}, None
    reference = access["contract"]["$ref"]
    if not reference.startswith("#"):
        return {"link": "not checked", **address, "reference": reference}, None
    name = reference[len(CONTRACT) :] if reference.startswith(CONTRACT) else None
    profiles = product.get("contract", {})
    profile = profiles.get(name)
    # The profile, or the whole collection, can itself be in another document.
    for value in (profiles, profile):
        if isinstance(value, dict) and "$ref" in value:
            return {"link": "not checked", **address, "reference": outside(value["$ref"])}, None
    if profile is None:
        return {"link": "missing", **address, "reference": reference}, None
    if "url" not in profile or "type" not in profile:
        raise Broken(f"contract profile {name}: this reader needs a type and a url")
    file = case.file_at(profile["url"])
    document = load_yaml(case.files[file])
    result = {"link": "found", **address, "contract": name, "type": profile["type"], "document": file}
    wrong = contract_errors(case, file, document, profile)
    case.problems += wrong
    if wrong:
        return result, None
    if profile.get("scope") == "data" and profile["type"] == "FLUID":
        result["output"] = find_output(document, profile)
    elif profile.get("scope") == "data" and document.get("id") != profile.get("id"):
        raise Broken(f"contract profile {name}: its id is not the id in {file}")
    if "buildURL" in profile:
        result.update(follow_build(case, profile, document))
    return result, document


def joined_profile(product: Dict[str, Any], key: str, reference: str) -> Dict[str, Any]:
    """The SLA or data quality profile a pricing plan refers to."""
    prefix = f"#/product/{key}/declarative/"
    name = reference[len(prefix) :] if reference.startswith(prefix) else None
    profile = product.get(key, {}).get("declarative", {}).get(name)
    if not isinstance(profile, dict) or "dimensions" not in profile:
        raise Broken(f"{reference}: is not a profile with dimensions in this document")
    return profile


def says(value: Any, unit: Any) -> str:
    if value is None:
        raise Broken("a statement has no value")
    return f"{value} {unit}" if unit is not None else str(value)


def compared(odps: Tuple[Any, Any], odcs: Tuple[Any, Any]) -> str:
    """ "agree" or "differ", and "not compared" when the units are not the same."""
    if len({UNITS.get(str(unit), str(unit)) for _, unit in (odps, odcs)}) > 1:
        return "not compared"
    return "agree" if Fraction(str(odps[0])) == Fraction(str(odcs[0])) else "differ"


def known(what: str, names: Sequence[Any], allowed: Iterable[str]) -> None:
    """Stop at a name that has no rule, and at one that stands twice."""
    strange = sorted({str(name) for name in names} - set(allowed))
    if strange:
        raise Broken(f"there is no rule here for the {what} {', '.join(strange)}")
    if len(set(names)) != len(names):
        raise Broken(f"a {what} stands twice")


def statement(
    measure: str, result: str, odps: Optional[Tuple[str, str]] = None, odcs: Optional[Tuple[str, str]] = None
) -> Dict[str, Any]:
    found: Dict[str, Any] = {"measure": measure}
    for key, side in (("odps", odps), ("odcs", odcs)):
        if side is not None:
            found[key] = {"at": side[0], "says": side[1]}
    found["result"] = result
    return found


def service_levels(at: str, sla: Dict[str, Any], contract: Dict[str, Any]) -> List[Dict[str, Any]]:
    ours, theirs = sla.get("dimensions", []), contract.get("slaProperties", [])
    known("ODPS service level", [entry["dimension"] for entry in ours], SAME_LEVEL)
    known("ODCS service level", [level["property"] for level in theirs], {*SAME_LEVEL.values(), *ONLY_ODCS})
    tables = [table["name"] for table in contract.get("schema", [])]
    if len(tables) != 1 or any(level.get("element", tables[0]) != tables[0] for level in theirs):
        raise Broken("there is no rule here for a service level that is not about the one table")
    level_at = {level["property"]: j for j, level in enumerate(theirs)}

    def odcs(j: int) -> Tuple[str, str]:
        return f"/slaProperties/{j}", says(theirs[j].get("value"), theirs[j].get("unit"))

    found: List[Dict[str, Any]] = []
    for i, entry in enumerate(ours):
        measure, target = entry["dimension"], (entry.get("objective"), entry.get("unit"))
        odps = (f"{at}/dimensions/{i}", says(*target))
        j = level_at.pop(SAME_LEVEL[measure], None)
        if j is None:
            found.append(statement(measure, "only in ODPS", odps=odps))
        else:
            level = (theirs[j].get("value"), theirs[j].get("unit"))
            found.append(statement(measure, compared(target, level), odps, odcs(j)))
    odps_name = {name: measure for measure, name in SAME_LEVEL.items()}
    for name, j in level_at.items():
        found.append(statement(odps_name.get(name, name), "only in ODCS", odcs=odcs(j)))
    return found


def column_rules(contract: Dict[str, Any]) -> List[Tuple[str, str, str]]:
    """(metric, pointer, what the rule says) for each quality rule on a column."""
    found = []
    for i, table in enumerate(contract.get("schema", [])):
        if "quality" in table:
            raise Broken("there is no rule here for quality on a table")
        for j, column in enumerate(table.get("properties", [])):
            if "properties" in column or "items" in column:
                raise Broken("there is no rule here for a column inside a column")
            for k, rule in enumerate(column.get("quality", [])):
                known("ODCS metric", [rule.get("metric")], SAME_QUALITY.values())
                # The schema of ODCS allows exactly one limit for a metric.
                [limit] = [key for key in rule if key.startswith("mustBe")]
                text = f"{limit} {says(rule[limit], rule.get('unit'))}"
                found.append((rule["metric"], f"/schema/{i}/properties/{j}/quality/{k}", text))
    return found


def quality_targets(at: str, quality: Dict[str, Any], contract: Dict[str, Any]) -> List[Dict[str, Any]]:
    """An ODPS quality entry names no column, so it is never compared with a rule on a column."""
    entries, rules = quality.get("dimensions", []), column_rules(contract)
    known("ODPS quality dimension", [entry["dimension"] for entry in entries], SAME_QUALITY)
    found: List[Dict[str, Any]] = []
    for i, entry in enumerate(entries):
        measure = entry["dimension"]
        odps = (f"{at}/dimensions/{i}", says(entry.get("objective"), entry.get("unit")))
        same = [rule for rule in rules if rule[0] == SAME_QUALITY[measure]]
        found += [statement(measure, "not compared", odps, rule[1:]) for rule in same]
        if not same:
            found.append(statement(measure, "only in ODPS", odps=odps))
    named = {entry["dimension"] for entry in entries}
    for measure, metric in SAME_QUALITY.items():
        if measure not in named:
            found += [statement(measure, "only in ODCS", odcs=r[1:]) for r in rules if r[0] == metric]
    return found


def follow(case: Case, product: Dict[str, Any]) -> Dict[str, Any]:
    """Everything a reader finds, in the form of expected.yaml without "files"."""
    profiles, pricing = product.get("dataAccess", {}), product.get("pricingPlans", {})
    if "$ref" in profiles:
        raise Broken("there is no rule here for access profiles in another document")
    if set(pricing) - {"declarative"}:
        raise Broken("there is no rule here for pricing plans that are not declarative")
    access: Dict[str, Any] = {}
    documents: Dict[str, Any] = {}
    for name, profile in profiles.items():
        try:
            access[name], documents[name] = follow_access(case, product, profile)
        except UNREADABLE as exc:
            case.problems.append(f"access profile {name}: {exc}")

    plans: Dict[str, str] = {}
    statements: List[Dict[str, Any]] = []
    joined: Dict[str, Tuple[str, str]] = {}  # what was compared: SLA and dataQuality, each once
    for plan in [plan for group in pricing.get("declarative", {}).values() for plan in group]:
        reference = plan.get("access", {}).get("$ref", "")
        name = reference[len(ACCESS) :] if reference.startswith(ACCESS) else None
        if name not in profiles:
            case.problems.append(f"pricing plan {plan.get('name')}: refers to no access profile")
            continue
        if plans.setdefault(plan["name"], name) != name:
            case.problems.append(f"pricing plan {plan['name']}: stands twice, with different access profiles")
            continue
        contract = documents.get(name)
        if contract is None or access[name]["type"] != "ODCS":
            continue
        for key, read in (("SLA", service_levels), ("dataQuality", quality_targets)):
            if key not in plan:
                continue
            try:
                reference = plan[key]["$ref"]
                pair = (access[name]["document"], reference)
                if joined.setdefault(key, pair) != pair:
                    raise Broken(f"there is no rule here for a second contract or {key} profile")
                found = read(reference[1:], joined_profile(product, key, reference), contract)
            except UNREADABLE as exc:
                case.problems.append(f"pricing plan {plan['name']}: {exc}")
                continue
            statements += [s for s in found if s not in statements]  # two plans can share a profile

    result: Dict[str, Any] = {"plans": plans} if plans else {}
    result["access"] = access
    if statements:
        result["statements"] = statements
    return result


def check_case(files: Files, schemas: Dict[str, Any]) -> Tuple[List[str], Dict[str, Any]]:
    """(everything that is wrong, what was found). No problems means the case holds."""
    missing = [name for name in (PRODUCT, EXPECTED) if name not in files]
    if missing:
        return [f"{name}: is missing" for name in missing], {}
    try:
        product, expected = load_yaml(files[PRODUCT]), load_yaml(files[EXPECTED])
        addresses = expected["files"]
        if not all(isinstance(value, str) for pair in addresses.items() for value in pair):
            raise Broken(f"{EXPECTED}: files is not a list of addresses with one file each")
        wrong = schema_errors(schemas["odps-4.3-draft"], product, PRODUCT)
        if wrong:
            return wrong, {}
        case = Case(files, addresses, schemas)
        result = follow(case, product["product"])
    except Broken as exc:
        return [str(exc)], {}
    except (*UNREADABLE, yaml.YAMLError) as exc:
        return [f"cannot be read: {type(exc).__name__}: {exc}"], {}

    problems = case.problems
    unused = [address for address in case.addresses if address not in case.used]
    problems += [f"{address}: is listed in files, and nothing refers to it" for address in unused]
    used = {PRODUCT, EXPECTED} | {case.addresses.get(address) for address in case.used}
    problems += [f"{name}: nothing refers to this file" for name in sorted(set(files) - used)]
    wanted = {key: value for key, value in expected.items() if key != "files"}
    for key in sorted(set(wanted) | set(result), key=str):
        if key not in wanted or key not in result or wanted[key] != result[key]:
            found = json.dumps(result.get(key), default=str)
            problems.append(f"{key}: is not what {EXPECTED} says; found {found}")
    return problems, result


def read_cases(root: Path) -> Dict[str, Files]:
    """Each folder of root is a case. Hidden files are not part of one."""
    cases: Dict[str, Files] = {}
    for folder in sorted(p for p in root.glob("[!.]*") if p.is_dir()):
        entries = sorted(folder.glob("[!.]*"))
        if not all(p.is_file() for p in entries):
            raise CannotCheck(f"{folder.name}: a case holds files only")
        cases[folder.name] = {p.name: p.read_bytes() for p in entries}
    if not cases:
        raise CannotCheck(f"no cases in {root}")
    return cases


# --------------------------------------------------------------------------
# the checks, tried on changed copies of the cases
# --------------------------------------------------------------------------


def edited(files: Files, name: str, edit: Callable[[Any], Any]) -> Files:
    """A copy of a case with one document changed."""
    document = load_yaml(files[name])
    edit(document)
    return {**files, name: yaml.safe_dump(document, sort_keys=False).encode("utf-8")}


def self_test(cases: Dict[str, Files], schemas: Dict[str, Any]) -> int:
    several, without = cases["several-builds"], cases["without-fluid"]
    odcs = "station-use.odcs.yaml"
    Edit = Callable[[Any], Any]

    def product(edit: Edit, case: Files = several) -> Files:
        return edited(case, PRODUCT, lambda d: edit(d["product"]))

    def contract(edit: Edit, case: Files = without) -> Files:
        return edited(case, odcs, edit)

    def expected(edit: Edit) -> Files:
        return edited(several, EXPECTED, edit)

    def plans(p: Any) -> Any:
        return p["pricingPlans"]["declarative"]["en"]

    def level(j: int, case: Files = without, **change: Any) -> Files:
        return contract(lambda d: d["slaProperties"][j].update(change), case)

    def result(files: Files, measure: str) -> List[str]:
        statements = check_case(files, schemas)[1]["statements"]
        return [s["result"] for s in statements if s["measure"] == measure]

    def access(files: Files, name: str = "hourly") -> Dict[str, Any]:
        return check_case(files, schemas)[1]["access"][name]

    def sla(edit: Edit) -> Files:
        return product(lambda p: edit(p["SLA"]["declarative"]["default"]), without)

    def second_sla(p: Any) -> None:
        p["SLA"]["declarative"]["more"] = p["SLA"]["declarative"]["default"]
        plans(p).append({**plans(p)[0], "name": "More", "SLA": {"$ref": "#/product/SLA/declarative/more"}})

    def every(unit: str) -> Files:
        """The product with this unit for updateFrequency."""
        return sla(lambda s: s["dimensions"][1].update(unit=unit))

    elsewhere = {"$ref": "./elsewhere.yaml"}
    # what was changed -> (the changed case, what must be reported)
    noticed: Dict[str, Tuple[Files, str]] = {
        "a changed checksum": (
            product(lambda p: p["contract"]["default"].update(checksum="0" * 64)),
            '"checksum": "differs"',
        ),
        "two swapped archives": (
            {**several, "daily.tgz": several["hourly.tgz"], "hourly.tgz": several["daily.tgz"]},
            "holds a different contract",
        ),
        "another contract id in FLUID": (
            edited(several, "daily.fluid.yaml", lambda d: d["exposes"][0]["contract"].update(id="other")),
            "belongs to 0 outputs",
        ),
        "another id in the ODCS document": (contract(lambda d: d.update(id="other")), "its id is not the id"),
        "an ODCS document that is not valid": (contract(lambda d: d.pop("version")), f"{odcs}: $"),
        "a product that is not valid": (
            product(lambda p: p["dataAccess"]["default"].pop("outputPortType")),
            f"{PRODUCT}: $.product.dataAccess",
        ),
        "a contract profile without its scope": (
            product(lambda p: p["contract"]["default"].pop("scope")),
            "access: is not what",
        ),
        "a plan for an access profile that does not exist": (
            product(lambda p: plans(p)[0]["access"].update({"$ref": ACCESS + "weekly"})),
            "refers to no access profile",
        ),
        "a plan that stands twice": (product(lambda p: plans(p)[2].update(name="Daily")), "stands twice"),
        "a service level without a rule": (level(2, property="errorRate"), "service level errorRate"),
        "a quality metric without a rule": (
            contract(lambda d: d["schema"][0]["properties"][0]["quality"][0].update(metric="missingValues")),
            "ODCS metric missingValues",
        ),
        "a quality rule on a table": (
            contract(lambda d: d["schema"][0].update(quality=[{"metric": "rowCount", "mustBe": 1}])),
            "quality on a table",
        ),
        "a column inside a column": (
            contract(
                lambda d: d["schema"][0]["properties"][0].update(
                    logicalType="object", properties=[{"name": "a", "logicalType": "string"}]
                )
            ),
            "a column inside a column",
        ),
        "a service level on one column": (
            level(0, element="station_use.station_id"),
            "not about the one table",
        ),
        "a service level without a value": (
            sla(lambda s: s["dimensions"][0].pop("objective")),
            "has no value",
        ),
        "a number that is none": (
            sla(lambda s: s["dimensions"][0].update(objective="1/0")),
            "pricing plan Daily: ",
        ),
        "a plan that refers to all SLA profiles": (
            product(lambda p: plans(p)[0]["SLA"].update({"$ref": "#/product/SLA/declarative"}), without),
            "is not a profile with dimensions",
        ),
        "a second SLA profile": (product(second_sla, without), "a second contract or SLA profile"),
        "pricing plans that are not declarative": (
            product(lambda p: p["pricingPlans"].update(executable=[plans(p)[0]])),
            "plans that are not declarative",
        ),
        "a contract profile that refers to another one": (
            product(lambda p: p["contract"].update(hourly={"$ref": CONTRACT + "default"})),
            "a profile that refers to another one",
        ),
        "an access profile that refers to another one": (
            product(lambda p: p["dataAccess"].update(hourly={"$ref": ACCESS + "default"})),
            "a profile that refers to another one",
        ),
        "access profiles in another document": (
            product(lambda p: p.update(dataAccess=elsewhere)),
            "access profiles in another document",
        ),
        "a file nothing refers to": ({**several, "extra.yaml": b"a: 1\n"}, "extra.yaml: nothing refers"),
        "an address nothing refers to": (
            expected(lambda d: d["files"].update({"https://example.org/a": "daily.tgz"})),
            "nothing refers to it",
        ),
        "an address without a file": (expected(lambda d: d["files"].popitem()), "has no entry in files"),
        "a wrong expected result": (
            expected(lambda d: d["plans"].update(Research="hourly")),
            "plans: is not what",
        ),
        "an expected key that nothing finds": (expected(lambda d: d.update(more=None)), "more: is not what"),
        "a key that stands twice": (
            {**several, EXPECTED: several[EXPECTED] + b"files: {}\n"},
            "a key stands twice",
        ),
    }
    results = {
        f"{name}: noticed": text in "\n".join(check_case(f, schemas)[0])
        for name, (f, text) in noticed.items()
    }
    results.update(
        {
            "the cases as committed have no problem": not any(
                check_case(files, schemas)[0] for files in cases.values()
            ),
            "a checksum in capital letters still matches": access(
                product(
                    lambda p: p["contract"]["hourly"].update(
                        checksum=p["contract"]["hourly"]["checksum"].upper()
                    )
                )
            )["checksum"]
            == "matches",
            "a contract or an access profile in another document is not checked": all(
                access(files)["link"] == "not checked"
                for files in (
                    product(lambda p: p.update(contract=elsewhere)),
                    product(lambda p: p["contract"].update(hourly=elsewhere)),
                    product(lambda p: p["dataAccess"].update(hourly=elsewhere)),
                )
            ),
            "equal numbers in one unit agree": result(level(0, value=99.9), "uptime") == ["agree"],
            "two spellings of one unit are one unit": result(
                level(1, every("years"), unit="y"), "updateFrequency"
            )
            == ["agree"],
            "a unit nobody listed is the same as itself": result(
                level(1, every("minutes"), unit="minutes"), "updateFrequency"
            )
            == ["agree"],
            "two units are not compared": result(level(1, unit="h"), "updateFrequency") == ["not compared"],
        }
    )
    for name, holds in results.items():
        print(f"  {'ok   ' if holds else 'FAIL '} {name}")
    print(f"\nself-test: {sum(results.values())}/{len(results)} hold")
    return 0 if all(results.values()) else 1


# --------------------------------------------------------------------------
# entry point
# --------------------------------------------------------------------------


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--self-test", action="store_true", help="try the checks on changed copies of the cases")
    ap.add_argument("--cache", type=Path, metavar="DIR", help="keep the downloaded schemas in DIR")
    args = ap.parse_args(argv)

    try:
        cases = read_cases(CASES)
        with tempfile.TemporaryDirectory() as scratch:
            schemas = {name: pinned_schema(name, args.cache or Path(scratch)) for name in PINNED}
        if args.self_test:
            return self_test(cases, schemas)
        count = 0
        for name, files in cases.items():
            problems = check_case(files, schemas)[0]
            count += len(problems)
            for problem in problems:
                print(f"  wrong  {name}: {problem}")
            if not problems:
                print(f"  ok     {name}")
    except (CannotCheck, OSError, KeyError, UnicodeDecodeError, yaml.YAMLError) as exc:
        print(f"follow: could not check: {exc}", file=sys.stderr)
        return 2
    print(f"check: {count} problem(s)" if count else f"check: {len(cases)} cases, each as expected")
    return 1 if count else 0


if __name__ == "__main__":
    sys.exit(main())
