#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2025 The FLUID Authors
# SPDX-License-Identifier: Apache-2.0
"""Publish the example product as ODPS 4.3 (development draft) and ODCS.

This is the mapping of README.md as code, for the parts the example uses. It reads

    example/bike-trips.fluid.yaml       the FLUID contract
    example/bike-trips.publisher.yaml   what the contract does not say

and writes

    example/bike-trips.odps.yaml        the product as ODPS
    example/trips.odcs.yaml             the data contract of one output as ODCS
    example/bike-trips.origin.yaml      where each value comes from, and what was left out

It is not an exporter for any contract. It stops when it meets a part it has no rule
for, and it stops unless every value of the contract is published or listed as left
out, so nothing is dropped without a word.

Usage:
    python3 interop/odps/generate.py              # write the three files
    python3 interop/odps/generate.py --check      # they are current, valid and linked
    python3 interop/odps/generate.py --self-test  # the rules, tried on changed copies of the example

``--check`` downloads the ODPS and ODCS schemas at a fixed commit and uses them only
if their SHA-256 is the one written below. ``--cache DIR`` keeps them.

Exit 0 when all is well, 1 when something is wrong, 2 when it could not check.
Needs jsonschema[format] and PyYAML.
"""

from __future__ import annotations

import argparse
import copy
import gzip
import hashlib
import http.client
import io
import json
import sys
import tarfile
import tempfile
import time
import urllib.error
import urllib.request
import zlib
from fractions import Fraction
from itertools import zip_longest
from pathlib import Path, PurePosixPath
from typing import Any, Callable, Dict, Iterator, List, Optional, Sequence, Tuple

import yaml
from jsonschema.exceptions import best_match
from jsonschema.validators import validator_for

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(REPO / "scripts"))

from schema_versions import schema_path  # noqa: E402

EXAMPLE = HERE / "example"
FLUID, PUBLISHER = "bike-trips.fluid.yaml", "bike-trips.publisher.yaml"
ODPS, ORIGIN = "bike-trips.odps.yaml", "bike-trips.origin.yaml"

RAW = "https://raw.githubusercontent.com"
# name -> (address at a fixed commit, SHA-256 of the file)
PINNED: Dict[str, Tuple[str, str]] = {
    # Development draft of 22 December 2026. Not a released version.
    "odps-4.3-draft": (
        f"{RAW}/Open-Data-Product-Initiative/semantics/c5bb79f07658ec7f7a3cb13f3e27dd26df3e6de8"
        "/drafts/semantics/schema/odps.json",
        "ce3cf8c0a13c847c23f5c1d128eef64606d6a0e2d5fca5d6d0ccc5236744f4f3",
    ),
    "odcs-3.1.0": (
        f"{RAW}/bitol-io/open-data-contract-standard/b9d3ffc5aabe9e058afe4469cabe5a218fe9946d"
        "/schema/odcs-json-schema-v3.1.0.json",
        "2cb7dd6fe43344d2233e0406438622681dc3ebadcf8f0d606a15b40c8f6752c0",
    ),
    "odcs-3.2.0": (
        f"{RAW}/bitol-io/open-data-contract-standard/f0bdad95346905d500be5ef4b2c2d9b1d95223b7"
        "/schema/odcs-json-schema-v3.2.0.json",
        "edb41f33ec46e84780e99872ab2bd67f074959d2bf3e9c9fc54e61f8982b0d93",
    ),
}
MAX_BYTES = 5 * 1024 * 1024

# Where a document holds a word of its format (a type, a unit, a reference) or a sentence of this
# script. Every other value says something about the product, so it needs a mark.
ODPS_WORDS = """
    /schema /version /product/dataAccess/*/contract/$ref
    /product/contract/*/scope /product/contract/*/type /product/contract/*/hashType
    /product/SLA/declarative/*/description/* /product/SLA/declarative/*/dimensions/*/dimension
    /product/SLA/declarative/*/dimensions/*/unit /product/SLA/declarative/*/dimensions/*/description
    /product/dataQuality/declarative/*/description/* /product/dataQuality/declarative/*/dimensions/*/dimension
    /product/dataQuality/declarative/*/dimensions/*/unit
    /product/dataQuality/declarative/*/dimensions/*/description
""".split()
ODCS_WORDS = """
    /apiVersion /kind /schema/*/logicalType
    /schema/*/properties/*/quality/*/metric /schema/*/properties/*/quality/*/unit
    /schema/*/properties/*/quality/*/dimension
    /slaProperties/*/property /slaProperties/*/unit /slaProperties/*/element /slaProperties/*/description
""".split()


class NoRule(ValueError):
    """The mapping has no rule for this part of the source."""


class CannotCheck(RuntimeError):
    """The check could not be made. Never the same as "it is fine"."""


class UniqueKeys(yaml.SafeLoader):
    """YAML where a key may stand only once. PyYAML would silently keep the last one."""

    def construct_mapping(self, node: yaml.MappingNode, deep: bool = False) -> Dict[Any, Any]:
        keys = [self.construct_object(key, deep=True) for key, _ in node.value]
        if len(set(map(str, keys))) != len(keys):
            raise yaml.constructor.ConstructorError(None, None, "a key stands twice", node.start_mark)
        return super().construct_mapping(node, deep)


def load_yaml(text: Any) -> Any:
    return yaml.load(text, Loader=UniqueKeys)  # noqa: S506 (a SafeLoader)


# --------------------------------------------------------------------------
# a document that remembers where its values come from
# --------------------------------------------------------------------------


def leaves(value: Any, at: str = "") -> Iterator[str]:
    if isinstance(value, (dict, list)) and value:
        for key, child in value.items() if isinstance(value, dict) else enumerate(value):
            yield from leaves(child, f"{at}/{key}")
    else:
        yield at


def covers(place: str, at: str) -> bool:
    """``at`` is ``place`` or lies below it. ``place`` can hold "*" for any one step."""
    return all(a in ("*", b) for a, b in zip_longest(place.split("/"), at.split("/")[: place.count("/") + 1]))


class Published:
    def __init__(self, words: Sequence[str]) -> None:
        self.words = words
        self.document: Dict[str, Any] = {}
        self.values: List[Dict[str, str]] = []
        self.left_out: List[Dict[str, str]] = []
        self.read: List[str] = []

    def word(self, at: str, value: Any) -> None:
        """A word the format needs, such as a type or a unit, or a sentence of this script. No statement."""
        if not any(place.count("/") == at.count("/") and covers(place, at) for place in self.words):
            raise NoRule(f"{at}: is neither marked nor a word of the format")
        self._put(at, value)

    def _put(self, at: str, value: Any) -> None:
        keys = at.split("/")[1:]
        target: Any = self.document
        for position, key in enumerate(keys):
            slot: Any = int(key) if isinstance(target, list) else key
            if isinstance(target, list) and slot == len(target):
                target.append(None)
            if position == len(keys) - 1:
                target[slot] = value
            elif (target[slot] if isinstance(target, list) else target.get(slot)) is None:
                target[slot] = [] if keys[position + 1].isdigit() else {}
            target = target[slot]

    def declared(self, at: str, value: Any, source: str, close: str = "", also: Sequence[str] = ()) -> None:
        """The contract says it. ``close`` tells what differs when the meanings are not equal.

        ``also`` names further places of the contract that the value or its text was read from.
        """
        self._put(at, value)
        self.read += [source, *also]
        entry = {"at": at, "mark": "declared", "from": source}
        self.values.append({**entry, "close": close} if close else entry)

    def supplied(self, at: str, value: Any) -> None:
        """The contract does not say it. The publisher does."""
        self._put(at, value)
        self.values.append({"at": at, "mark": "supplied"})

    def leave_out(self, source: str, why: str) -> None:
        """Not published. ``source`` can hold "*" for any one step."""
        self.left_out.append({"from": source, "why": why})

    def account_for(self, fluid: Dict[str, Any]) -> "Published":
        """Stop unless every value of the contract is published or listed as left out."""
        everything = list(leaves(fluid))
        # Only what this contract has: a rule of the mapping can name a part that is absent here.
        self.left_out = [e for e in self.left_out if any(covers(e["from"], leaf) for leaf in everything)]
        known = self.read + [entry["from"] for entry in self.left_out]
        for leaf in everything:
            if not any(covers(place, leaf) for place in known):
                raise NoRule(f"{leaf}: neither published nor listed as left out")
        return self


# --------------------------------------------------------------------------
# reading the source
# --------------------------------------------------------------------------


def only(where: str, value: Any, known: str, needed: str = "") -> None:
    """``value`` is an object with no other keys than ``known`` and at least those in ``needed``."""
    if not isinstance(value, dict):
        raise NoRule(f"{where or '/'}: is not an object")
    unknown, missing = sorted(set(value) - set(known.split())), sorted(set(needed.split()) - set(value))
    if unknown or missing:
        what = (
            f"no rule for {', '.join(map(str, unknown))}" if unknown else f"{', '.join(missing)} is missing"
        )
        raise NoRule(f"{where or '/'}: {what}")


def contract_id(fluid: Dict[str, Any], expose: Dict[str, Any]) -> str:
    """The id of an output's contract: its own, else "<product id>.<exposeId>"."""
    return expose["contract"].get("id") or f"{fluid['id']}.{expose['exposeId']}"


def id_sources(at: str, expose: Dict[str, Any]) -> List[str]:
    return [f"{at}/contract/id"] if "id" in expose["contract"] else [f"{at}/exposeId", "/id"]


def quality_rules(at: str, expose: Dict[str, Any]) -> List[Tuple[str, Dict[str, Any]]]:
    rules = expose["contract"].get("dq", {}).get("rules", [])
    return [(f"{at}/contract/dq/rules/{i}", rule) for i, rule in enumerate(rules)]


def share(rule: Dict[str, Any]) -> Optional[Fraction]:
    """The smallest share a quality rule accepts, from 0 to 1. None when its operator states another limit.

    Without a threshold a rule asks for all rows, as the reference implementation reads it.
    No share is above 1, so "== 1" asks for the same as ">= 1".
    """
    least = Fraction(str(rule.get("threshold", 1)))  # str(): 0.995 is meant, not a binary neighbour
    if not 0 <= least <= 1:
        raise NoRule(f"quality rule {rule['id']}: a threshold is a share from 0 to 1")
    operator = rule.get("operator", ">=")
    return least if operator == ">=" or (operator == "==" and least == 1) else None


def number(value: Fraction) -> Any:
    """The number as YAML writes it. Refused when it would be rounded on the way."""
    if value.denominator == 1:
        return int(value)
    if Fraction(repr(float(value))) != value:
        raise NoRule("a number with more digits than a document can state exactly")
    return float(value)


def outputs(fluid: Dict[str, Any]) -> List[Tuple[str, Dict[str, Any]]]:
    """(pointer, output) for each output, after making sure that every part has a rule."""
    only("", fluid, "fluidVersion kind id name description domain metadata builds exposes")
    if not isinstance(fluid.get("description", ""), str):
        raise NoRule("/description: no rule for the form with purpose, usage and limitations")
    only("/metadata", fluid["metadata"], "productType owner")
    only("/metadata/owner", fluid["metadata"]["owner"], "team", needed="team")
    found = [(f"/exposes/{i}", expose) for i, expose in enumerate(fluid["exposes"])]
    for at, expose in found:
        known = "exposeId version title kind description binding qos contract"
        only(at, expose, known, needed="exposeId kind binding contract")
        only(f"{at}/binding", expose["binding"], "platform format location", needed="format")
        only(f"{at}/qos", expose.get("qos", {}), "availability freshnessSLO")
        only(f"{at}/contract", expose["contract"], "id schema dq", needed="schema")
        only(f"{at}/contract/dq", expose["contract"].get("dq", {}), "rules")
        columns = [column.get("name") for column in expose["contract"]["schema"]]
        if len(set(columns)) != len(columns):
            raise NoRule(f"{at}/contract/schema: two columns have the same name")
        for i, column in enumerate(expose["contract"]["schema"]):
            only(f"{at}/contract/schema/{i}", column, "name type required description", needed="name type")
        for where, rule in quality_rules(at, expose):
            only(where, rule, "id type selector operator threshold severity")
            if rule["type"] not in METRIC:
                raise NoRule(f"{where}: no rule for type {rule['type']}")
            if rule.get("selector") not in columns:
                raise NoRule(f"{where}: the selector is not the name of a column")
            share(rule)
    for what, names in {
        "exposeId": [expose["exposeId"] for _, expose in found],
        "contract id": [contract_id(fluid, expose) for _, expose in found],
    }.items():
        if len(set(names)) != len(names):
            raise NoRule(f"two outputs have the same {what}, so a link to one of them is ambiguous")
    return found


def check_publisher(fluid: Dict[str, Any], publisher: Any) -> None:
    keys = "language product contract defaultOutput odcs"
    only(PUBLISHER, publisher, keys, needed=keys)
    only(
        f"{PUBLISHER} product",
        publisher["product"],
        "visibility status type",
        needed="visibility status type",
    )
    only(f"{PUBLISHER} contract", publisher["contract"], "url buildURL", needed="url buildURL")
    names = [expose["exposeId"] for _, expose in outputs(fluid)]
    if "default" in names:
        raise NoRule('an output cannot be called "default": ODPS uses that name for the product')
    only(f"{PUBLISHER} odcs", publisher["odcs"], " ".join(names))
    for name, odcs in publisher["odcs"].items():
        only(f"{PUBLISHER} odcs {name}", odcs, "url version status", needed="url version status")
        if odcs["version"] != "3.1.0":
            raise NoRule(f"{PUBLISHER} odcs {name}: this mapping writes ODCS 3.1.0")
        if not PurePosixPath(odcs["url"]).name.endswith(".odcs.yaml"):
            raise NoRule(f"{PUBLISHER} odcs {name}: the url does not end in .odcs.yaml")
    files = [PurePosixPath(odcs["url"]).name for odcs in publisher["odcs"].values()]
    if len(set(files)) != len(files):
        raise NoRule(f"{PUBLISHER} odcs: two contracts would have the same file name")
    if publisher["defaultOutput"] not in names:
        raise NoRule(f"{PUBLISHER}: defaultOutput is not an output of the contract")


# --------------------------------------------------------------------------
# FLUID to ODPS
# --------------------------------------------------------------------------

# binding.format -> (outputPortType, format or None when ODPS has no value for it)
PORT = {"parquet": ("file", "Parquet"), "csv": ("file", "CSV"), "postgres_table": ("SQL", None)}
METRIC = {"completeness": "nullValues", "uniqueness": "duplicateValues"}
MEASURES = {
    "completeness": "Share of rows in which the column has a value.",
    "uniqueness": "Different values, as a share of the rows in which the column has a value.",
}
NO_PERIOD = "The contract states no measurement period."
OTHER_OPERATOR = "Only the operator >= is mapped, and == for a share of 1."
# Parts of every contract that ODPS has no place for.
NOT_IN_ODPS = {
    "/kind": "ODPS always describes one data product.",
    "/domain": "ODPS keeps it with the legal data holder, which FLUID does not name.",
    "/metadata/owner/team": "A team is not the legal data holder.",
    "/metadata/productType": "It sorts products by their place in a data mesh. The ODPS type says something else.",
    "/builds": "How the product is built stays in the FLUID contract, which the contract profile links.",
    "/builds/*/execution/trigger": "A schedule says when a build is planned. It is not a service level.",
    "/exposes/*/version": "ODPS has a version of the product, not of an output.",
    "/exposes/*/kind": "ODPS has no field for the kind of an output.",
    "/exposes/*/binding/platform": "ODPS has no field for the platform.",
    "/exposes/*/binding/location": "A path or a table name is not an address for consumers. No accessURL.",
    "/exposes/*/contract/schema": "ODPS does not list columns. The contract profile leads to them.",
    "/exposes/*/contract/dq/rules/*/id": "ODPS quality targets have no id.",
    "/exposes/*/contract/dq/rules/*/severity": "ODPS quality targets have no severity.",
}


def to_odps(fluid: Dict[str, Any], publisher: Dict[str, Any], archive: bytes) -> Published:
    out, found, lang = Published(ODPS_WORDS), outputs(fluid), publisher["language"]
    out.word("/schema", "https://opendataproducts.org/v4.3/schema/odps.yaml")
    out.word("/version", "4.3")

    details = f"/product/details/{lang}"
    out.supplied(details, {})  # the language of the texts, for which FLUID has no field
    out.declared(f"{details}/name", fluid["name"], "/name")
    out.declared(f"{details}/productID", fluid["id"], "/id")
    if "description" in fluid:
        out.declared(f"{details}/description", fluid["description"], "/description")
    for key in ("visibility", "status", "type"):
        out.supplied(f"{details}/{key}", publisher["product"][key])

    profile = "/product/contract/default"
    out.word(f"{profile}/scope", "product")
    out.word(f"{profile}/type", "FLUID")
    out.declared(f"{profile}/version", fluid["fluidVersion"], "/fluidVersion")
    out.declared(f"{profile}/id", fluid["id"], "/id")
    out.supplied(f"{profile}/url", publisher["contract"]["url"])
    out.supplied(f"{profile}/buildURL", publisher["contract"]["buildURL"])
    out.word(f"{profile}/hashType", "SHA-256")
    out.supplied(f"{profile}/checksum", hashlib.sha256(archive).hexdigest())
    for at, expose in found:
        odcs = publisher["odcs"].get(expose["exposeId"])
        profile = f"/product/contract/{expose['exposeId']}"
        out.word(f"{profile}/scope", "data")
        out.word(f"{profile}/type", "ODCS" if odcs else "FLUID")
        if odcs:
            out.supplied(f"{profile}/version", odcs["version"])
        else:
            out.declared(f"{profile}/version", fluid["fluidVersion"], "/fluidVersion")
        source, *also = id_sources(at, expose)
        out.declared(f"{profile}/id", contract_id(fluid, expose), source, also=[*also, f"{at}/exposeId"])
        out.supplied(f"{profile}/url", (odcs or publisher["contract"])["url"])

    def name_of(expose: Dict[str, Any]) -> str:
        return "default" if expose["exposeId"] == publisher["defaultOutput"] else expose["exposeId"]

    for at, expose in found:
        base = f"/product/SLA/declarative/{name_of(expose)}"
        _odps_service_levels(out, lang, base, at, expose)
    for at, expose in found:
        base = f"/product/dataQuality/declarative/{name_of(expose)}"
        _odps_quality(out, lang, base, at, expose)
    for at, expose in found:
        _odps_access(out, lang, f"/product/dataAccess/{name_of(expose)}", at, expose)
    for place, why in NOT_IN_ODPS.items():
        out.leave_out(place, why)
    return out.account_for(fluid)


def _odps_service_levels(out: Published, lang: str, base: str, at: str, expose: Dict[str, Any]) -> None:
    name, qos = expose["exposeId"], expose.get("qos", {})
    if "availability" in qos:
        out.word(f"{base}/description/{lang}", f"Service levels of the output {name}.")
        out.word(f"{base}/dimensions/0/dimension", "uptime")
        level = number(Fraction(qos["availability"].rstrip("%")))
        # The schema of the draft takes a whole number or text here, so 99.5 is written as text.
        level = level if isinstance(level, int) else str(level)
        out.declared(f"{base}/dimensions/0/objective", level, f"{at}/qos/availability", NO_PERIOD)
        out.word(f"{base}/dimensions/0/unit", "percent")
        out.word(f"{base}/dimensions/0/description", f"Output {name}. {NO_PERIOD}")
    if "freshnessSLO" in qos:
        why = "It limits the time since the last write. ODPS has no service level for that. updateFrequency states"
        out.leave_out(f"{at}/qos/freshnessSLO", f"{why} a rhythm, which the contract does not.")


def _odps_quality(out: Published, lang: str, base: str, at: str, expose: Dict[str, Any]) -> None:
    name, position = expose["exposeId"], 0
    for source, rule in quality_rules(at, expose):
        least = share(rule)
        if least is None:
            out.leave_out(source, OTHER_OPERATOR)
            continue
        if (least * 100).denominator != 1:
            why = f"The target is {number(least * 100)} percent. An ODPS quality objective is a whole number."
            out.leave_out(source, why)
            continue
        if not position:
            text = f"Quality targets of the output {name}. Targets, not measurements."
            out.word(f"{base}/description/{lang}", text)
        entry, what = f"{base}/dimensions/{position}", MEASURES[rule["type"]]
        out.word(f"{entry}/dimension", rule["type"])
        parts = [f"{source}/{key}" for key in ("type", "selector", "operator", "threshold")]
        close = f"ODPS does not say what is counted. Here: {what}"
        out.declared(f"{entry}/objective", int(least * 100), source, close)
        out.read[-1:] = parts  # the id and the severity of the rule are not published
        out.word(f"{entry}/unit", "percentage")
        out.word(f"{entry}/description", f"Output {name}, column {rule['selector']}. {what}")
        position += 1


def _odps_access(out: Published, lang: str, base: str, at: str, expose: Dict[str, Any]) -> None:
    source = f"{at}/binding/format"
    if expose["binding"]["format"] not in PORT:
        raise NoRule(f"{source}: no rule for {expose['binding']['format']}")
    port, written = PORT[expose["binding"]["format"]]
    if "title" in expose:
        out.declared(f"{base}/name/{lang}", expose["title"], f"{at}/title")
    if "description" in expose:
        out.declared(f"{base}/description/{lang}", expose["description"], f"{at}/description")
    close = "" if written else "SQL is how the output is read. ODPS has no format for a database table."
    out.declared(f"{base}/outputPortType", port, source, close)
    if written:
        out.declared(f"{base}/format", written, source)
    out.word(f"{base}/contract/$ref", f"#/product/contract/{expose['exposeId']}")


# --------------------------------------------------------------------------
# FLUID to ODCS
# --------------------------------------------------------------------------

LOGICAL_TYPE = {"string": "string", "timestamp": "timestamp", "date": "date", "integer": "integer"}
SEVERITY = {"warn": "warning"}
NOT_THE_DATA = "It is about the product or its build, not about the data of this output."


def to_odcs(fluid: Dict[str, Any], publisher: Dict[str, Any], output: str) -> Published:
    out, found = Published(ODCS_WORDS), outputs(fluid)
    at, expose = next((a, e) for a, e in found if e["exposeId"] == output)
    out.word("/apiVersion", f"v{publisher['odcs'][output]['version']}")
    out.word("/kind", "DataContract")
    source, *also = id_sources(at, expose)
    out.declared("/id", contract_id(fluid, expose), source, also=also)
    if "version" not in expose:
        raise NoRule(f"{at}: version is missing, and ODCS requires one")
    versions = "FLUID gives the version of the output, ODCS asks for the version of the contract."
    out.declared("/version", expose["version"], f"{at}/version", versions)
    out.supplied("/status", publisher["odcs"][output]["status"])
    out.declared("/name", output, f"{at}/exposeId")
    out.leave_out("/name", "ODCS has deprecated its field for the name of the product.")
    if "domain" in fluid:
        out.declared("/domain", fluid["domain"], "/domain")
    out.declared("/team/name", fluid["metadata"]["owner"]["team"], "/metadata/owner/team")

    out.declared("/schema/0/name", output, f"{at}/exposeId")
    if "title" in expose:
        out.declared("/schema/0/businessName", expose["title"], f"{at}/title")
    out.word("/schema/0/logicalType", "object")
    out.declared("/schema/0/physicalType", expose["kind"], f"{at}/kind")
    if "description" in expose:
        out.declared("/schema/0/description", expose["description"], f"{at}/description")
    for i, column in enumerate(expose["contract"]["schema"]):
        source, target = f"{at}/contract/schema/{i}", f"/schema/0/properties/{i}"
        if column["type"] not in LOGICAL_TYPE:
            raise NoRule(f"{source}/type: no rule for {column['type']}")
        out.declared(f"{target}/name", column["name"], f"{source}/name")
        out.declared(f"{target}/logicalType", LOGICAL_TYPE[column["type"]], f"{source}/type")
        spelled = "The type as FLUID spells it, not as the database does."
        out.declared(f"{target}/physicalType", column["type"], f"{source}/type", spelled)
        for key in ("required", "description"):
            if key in column:
                out.declared(f"{target}/{key}", column[key], f"{source}/{key}")
        position = 0
        for where, rule in quality_rules(at, expose):
            if rule["selector"] == column["name"]:
                position += _odcs_quality(out, f"{target}/quality/{position}", where, rule)

    qos = expose.get("qos", {})
    if "availability" in qos:
        level = number(Fraction(qos["availability"].rstrip("%")))
        out.word("/slaProperties/0/property", "availability")
        out.declared("/slaProperties/0/value", level, f"{at}/qos/availability")
        out.word("/slaProperties/0/unit", "percent")
        out.word("/slaProperties/0/element", output)
        out.word("/slaProperties/0/description", NO_PERIOD)
    if "freshnessSLO" in qos:
        why = "It limits the time since the last write. latency in ODCS starts when the data is produced, and"
        out.leave_out(
            f"{at}/qos/freshnessSLO", f"{why} frequency states a rhythm. The contract says neither."
        )

    out.leave_out(f"{at}/binding", "The contract names no server a consumer can reach. No servers.")
    out.leave_out("/description", "It describes the product. ODCS asks here for the purpose of the data.")
    for place in ("/id", "/fluidVersion", "/kind", "/metadata/productType", "/builds"):
        if place not in out.read:
            out.leave_out(place, NOT_THE_DATA)
    for other, neighbour in found:
        if other != at:
            out.leave_out(
                other, f"This contract is about {output}. {neighbour['exposeId']} is another output."
            )
    return out.account_for(fluid)


def _odcs_quality(out: Published, target: str, source: str, rule: Dict[str, Any]) -> int:
    """Write one quality rule. Returns how many were written: 1, or 0 when it was left out."""
    least = share(rule)
    if least is None or (rule["type"] == "uniqueness" and least != 1):
        fewer = "ODCS counts duplicate rows. Below a share of 1 that is a different number."
        out.leave_out(source, OTHER_OPERATOR if least is None else fewer)
        return 0
    out.declared(f"{target}/id", rule["id"], f"{source}/id")
    out.word(f"{target}/metric", METRIC[rule["type"]])
    empty = "ODCS counts null values, so an output without rows meets the limit. The contract does not say what holds"
    close = f"{empty} then." if rule["type"] == "completeness" else ""
    if least == 1:
        out.declared(f"{target}/mustBe", 0, source, close)
    else:
        out.declared(f"{target}/mustBeLessOrEqualTo", number((1 - least) * 100), source, close)
        out.word(f"{target}/unit", "percent")
    out.word(f"{target}/dimension", rule["type"])
    out.declared(f"{target}/severity", SEVERITY.get(rule["severity"], rule["severity"]), f"{source}/severity")
    return 1


# --------------------------------------------------------------------------
# writing and checking
# --------------------------------------------------------------------------

HEADER = "# Written by interop/odps/generate.py. Do not edit; change the source and run the script.\n"
DRAFT = "# ODPS 4.3 is a development draft, not a released version. The product is invented.\n"


def generate(fluid: Dict[str, Any], publisher: Dict[str, Any], archive: bytes) -> Dict[str, str]:
    """The text of every generated file, by name."""
    check_publisher(fluid, publisher)
    documents = {ODPS: to_odps(fluid, publisher, archive)}
    for output, odcs in publisher["odcs"].items():
        documents[PurePosixPath(odcs["url"]).name] = to_odcs(fluid, publisher, output)

    def text(value: Any) -> str:
        return yaml.safe_dump(value, sort_keys=False, allow_unicode=True, width=110)

    files = {n: HEADER + (DRAFT if n == ODPS else "") + text(d.document) for n, d in documents.items()}
    origin = {n: {"values": d.values, "leftOut": d.left_out} for n, d in documents.items()}
    files[ORIGIN] = HEADER + text(origin)
    return files


def find_output(odps: Dict[str, Any], fluid: Dict[str, Any], access: str) -> str:
    """The exposeId an ODPS access profile leads to, found the way a reader would find it.

    The access profile references a contract profile. That profile has scope "data", and
    its id is the contract id of exactly one output of the FLUID contract.
    """
    ref = odps["product"]["dataAccess"][access]["contract"]["$ref"]
    prefix, _, name = ref.rpartition("/")
    profile = odps["product"]["contract"].get(name) if prefix == "#/product/contract" else None
    if not isinstance(profile, dict) or profile.get("scope") != "data":
        raise ValueError(f"access profile {access}: {ref} is not a contract profile with scope data")
    found = [e["exposeId"] for e in fluid["exposes"] if contract_id(fluid, e) == profile.get("id")]
    if len(found) != 1:
        raise ValueError(f"access profile {access}: id {profile.get('id')!r} belongs to {len(found)} outputs")
    return found[0]


IN_ARCHIVE = {"MANIFEST.json", "contract.resolved.json", "contract.resolved.yaml"}


def contracts_in(archive: bytes) -> List[Any]:
    """The contract an archive holds, as JSON and as YAML. Nothing is unpacked to disk."""
    try:
        with gzip.GzipFile(fileobj=io.BytesIO(archive)) as packed:
            plain = packed.read(MAX_BYTES + 1)  # so that a small file cannot fill the memory
        if len(plain) > MAX_BYTES:
            raise ValueError("it unpacks to more than this check reads")
        with tarfile.open(fileobj=io.BytesIO(plain), mode="r:") as tar:
            members = tar.getmembers()
            plain_files = all(m.isfile() and not m.issparse() and m.size <= MAX_BYTES for m in members)
            if sorted(m.name for m in members) != sorted(IN_ARCHIVE) or not plain_files:
                raise ValueError(f"it does not hold exactly {', '.join(sorted(IN_ARCHIVE))}")
            texts = {m.name: tar.extractfile(m).read().decode("utf-8") for m in members}  # type: ignore[union-attr]
        return [json.loads(texts["contract.resolved.json"]), load_yaml(texts["contract.resolved.yaml"])]
    except (
        tarfile.TarError,
        EOFError,
        OSError,
        ValueError,
        yaml.YAMLError,
        RecursionError,
        zlib.error,
    ) as exc:
        raise ValueError(f"the archive cannot be read: {exc}") from exc


def pinned_schema(name: str, cache: Path) -> Dict[str, Any]:
    url, want = PINNED[name]
    path = cache / f"{name}-{want[:12]}.json"
    try:
        if path.is_file():
            data = path.read_bytes()
        else:
            for wait in (2, 5, 10, None):  # four tries
                try:
                    with urllib.request.urlopen(url, timeout=30) as reply:  # a fixed https address
                        data = reply.read(MAX_BYTES + 1)
                        # A read with a limit does not complain when the connection breaks.
                        if reply.length and len(data) <= MAX_BYTES:
                            raise http.client.IncompleteRead(data, reply.length)
                    break
                except (OSError, http.client.HTTPException) as exc:
                    # A 4xx such as 404 is an answer, but 429 asks to wait. The rest can pass.
                    answered = isinstance(exc, urllib.error.HTTPError) and exc.code < 500 and exc.code != 429
                    if answered or wait is None:
                        raise
                    time.sleep(wait)
        got = hashlib.sha256(data).hexdigest()
        if got != want:
            raise CannotCheck(f"{name}: SHA-256 is {got}, expected {want}")
        cache.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    except (OSError, http.client.HTTPException) as exc:
        raise CannotCheck(f"{name}: {exc}") from exc
    return json.loads(data)


def schema_errors(schema: Dict[str, Any], document: Any, name: str) -> List[str]:
    cls = validator_for(schema)
    validator = cls(schema, format_checker=cls.FORMAT_CHECKER)
    # A failed "oneOf" says only that nothing matched. best_match goes down to the cause.
    causes = [best_match([error]) for error in validator.iter_errors(document)]
    return [f"{name}: {e.json_path}: {e.message[:200]}" for e in causes]


def fluid_schema(version: Any) -> Optional[Path]:
    """The schema of this FLUID version. None when there is no such version here."""
    try:
        path = REPO / schema_path(version)
    except (TypeError, ValueError):
        return None
    return path if path.is_file() else None


def fluid_errors(fluid: Any) -> List[str]:
    version = fluid.get("fluidVersion") if isinstance(fluid, dict) else None
    schema = fluid_schema(version)
    if version != "0.7.6" or not schema:
        return [f"{FLUID}: this mapping is for FLUID 0.7.6, not {version}"]
    return schema_errors(json.loads(schema.read_text(encoding="utf-8")), fluid, FLUID)


def check(source: Dict[str, Any], committed: Dict[str, str], schemas: Dict[str, Any]) -> List[str]:
    """Everything that is wrong with the example. An empty list means nothing is."""
    fluid, publisher, archive = source["fluid"], source["publisher"], source["archive"]
    problems = fluid_errors(fluid)
    if problems:
        return problems
    files = generate(fluid, publisher, archive)
    problems = [f"{n}: is not what generate.py writes; run it" for n in files if committed.get(n) != files[n]]
    extra = sorted(set(committed) - set(files) - {FLUID, PUBLISHER})
    problems += [f"{n}: nothing writes this file" for n in extra]

    odps = yaml.safe_load(files[ODPS])
    problems += schema_errors(schemas["odps-4.3-draft"], odps, ODPS)
    for name in sorted(set(files) - {ODPS, ORIGIN}):
        odcs = yaml.safe_load(files[name])
        problems += schema_errors(schemas["odcs-3.1.0"], odcs, name)
        # 3.2.0 is the current version of ODCS. The same contract must hold there too.
        problems += schema_errors(schemas["odcs-3.2.0"], {**odcs, "apiVersion": "v3.2.0"}, f"{name} as 3.2.0")
    for access in odps["product"]["dataAccess"]:
        meant = publisher["defaultOutput"] if access == "default" else access
        try:
            if find_output(odps, fluid, access) != meant:
                problems.append(f"access profile {access}: does not lead to the output {meant}")
        except ValueError as exc:
            problems.append(str(exc))
    try:
        if any(contract != fluid for contract in contracts_in(archive)):
            problems.append(f"the archive holds a different contract than {FLUID}")
    except ValueError as exc:
        problems.append(str(exc))
    return problems


# --------------------------------------------------------------------------
# the rules of the mapping, tried on changed copies of the example
# --------------------------------------------------------------------------


def self_test(source: Dict[str, Any], committed: Dict[str, str], schemas: Dict[str, Any]) -> int:
    archive, publisher = source["archive"], source["publisher"]
    Edit = Callable[[Dict[str, Any]], Any]

    def changed(edit: Edit, what: str = "fluid") -> Dict[str, Any]:
        value = copy.deepcopy(source[what])
        edit(value)
        return value

    def odps(fluid: Dict[str, Any]) -> Published:
        return to_odps(fluid, publisher, archive)

    def left_out(document: Published, place: str) -> bool:
        return any(entry["from"] == place for entry in document.left_out)

    def stops(edit: Edit, what: str = "fluid") -> bool:
        try:
            generate(**{**source, what: changed(edit, what)})
        except NoRule:
            return True
        return False

    def rules(fluid: Dict[str, Any]) -> List[Dict[str, Any]]:
        return fluid["exposes"][0]["contract"]["dq"]["rules"]

    def unmarked(at: str) -> bool:
        try:
            Published(ODPS_WORDS).word(at, "3.1.0")
        except NoRule:
            return True
        return False

    first, qos = "/exposes/0/contract/dq/rules/0", "/exposes/0/qos/freshnessSLO"
    no_qos = changed(lambda f: f["exposes"][0].pop("qos", None))
    no_threshold = changed(lambda f: [rules(f)[0].pop(key, None) for key in ("threshold", "operator")])
    at_most = changed(lambda f: rules(f)[0].update(operator="<="))
    all_rows = changed(lambda f: rules(f)[0].update(operator="==", threshold=1.0))
    exactly = changed(lambda f: rules(f)[0].update(operator="==", threshold=0.95))
    renamed = changed(lambda f: f["exposes"][0]["contract"].update(id="another-id"))
    target = "/product/dataQuality/declarative/default/dimensions/0/objective"
    edited = {**committed, ODPS: committed[ODPS].replace("objective: '99.5'", "objective: '99.9'")}
    swapped = yaml.safe_load(committed[ODPS])
    swapped["product"]["dataAccess"]["default"]["contract"]["$ref"] = "#/product/contract/station_use"
    renamed_odps = yaml.safe_load(generate(renamed, publisher, archive)[ODPS])
    odcs = to_odcs(source["fluid"], publisher, "trips")

    def problems(**other: Any) -> str:
        return "\n".join(check({**source, **other}, committed, schemas))

    results = {
        "a schedule alone gives no service level in ODPS": "SLA" not in odps(no_qos).document["product"],
        "a schedule alone gives no service level in ODCS": "slaProperties"
        not in to_odcs(no_qos, publisher, "trips").document,
        "the time since the last write is not published as another promise": left_out(odcs, qos)
        and left_out(odps(source["fluid"]), qos),
        "99.5 percent is left out of ODPS, not rounded": left_out(odps(source["fluid"]), first[:-1] + "2"),
        "a rule without a threshold asks for all rows": any(
            v["at"] == target and v["from"] == first for v in odps(no_threshold).values
        ),
        "an upper limit is not published as a target": left_out(odps(at_most), first),
        "== 1 gives the same documents as >= 1": odps(all_rows).document == odps(source["fluid"]).document
        and to_odcs(all_rows, publisher, "trips").document == odcs.document,
        "a share that must be exactly 0.95 is not published as a target": left_out(odps(exactly), first)
        and left_out(to_odcs(exactly, publisher, "trips"), first),
        "a new contract id still leads to the same output": find_output(renamed_odps, renamed, "default")
        == "trips",
        "two outputs with one contract id stop the script": stops(
            lambda f: f["exposes"][1]["contract"].update(id="mobility.bike_trips.trips")
        ),
        "a service level without a rule stops the script": stops(
            lambda f: f["exposes"][0].setdefault("qos", {}).update(latencyP95="PT2S")
        ),
        "a quality rule on a condition stops the script": stops(
            lambda f: rules(f)[0].update(selector="trip_id IS NOT NULL")
        ),
        "a threshold of 95 stops the script": stops(lambda f: rules(f)[0].update(threshold=95)),
        "an availability that would be rounded stops the script": stops(
            lambda f: f["exposes"][0].setdefault("qos", {}).update(availability="99.99999999999999999%")
        ),
        "two outputs with one name stop the script": stops(
            lambda f: f["exposes"][1].update(exposeId="trips")
        ),
        "two columns with one name stop the script": stops(
            lambda f: f["exposes"][0]["contract"]["schema"].append({"name": "trip_id", "type": "string"})
        ),
        "two ODCS contracts with one file name stop the script": stops(
            lambda p: p["odcs"].update(station_use=dict(p["odcs"]["trips"])), "publisher"
        ),
        "a column type without a rule stops the script": stops(
            lambda f: f["exposes"][0]["contract"]["schema"][0].update(type="geometry")
        ),
        "a part nobody accounts for stops the script": stops(lambda f: f.update(tags=["mobility"])),
        "a statement without a mark stops the script": unmarked("/product/contract/trips/version"),
        "the language of the texts has a mark": {"at": "/product/details/en", "mark": "supplied"}
        in odps(source["fluid"]).values,
        "another version of ODCS stops the script": stops(
            lambda p: p["odcs"]["trips"].update(version="3.2.0"), "publisher"
        ),
        "a publisher file that names no output stops the script": stops(
            lambda p: p.update(defaultOutput="rides"), "publisher"
        ),
        "an edited number is noticed": "is not what" in "\n".join(check(source, edited, schemas)),
        "a link to the other output is noticed": find_output(swapped, source["fluid"], "default") != "trips",
        "an archive with another contract is noticed": "different contract" in problems(fluid=renamed),
        "a file that is no archive is noticed": "cannot be read" in problems(archive=b"text"),
    }
    for name, holds in results.items():
        print(f"  {'ok   ' if holds else 'FAIL '} {name}")
    print(f"\nself-test: {sum(results.values())}/{len(results)} hold")
    return 0 if all(results.values()) else 1


# --------------------------------------------------------------------------
# entry point
# --------------------------------------------------------------------------


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="check the files instead of writing them")
    ap.add_argument("--self-test", action="store_true", help="try the rules on changed copies of the example")
    ap.add_argument("--cache", type=Path, metavar="DIR", help="keep the downloaded schemas in DIR")
    args = ap.parse_args(argv)

    try:
        source: Dict[str, Any] = {
            "fluid": load_yaml((EXAMPLE / FLUID).read_bytes()),
            "publisher": load_yaml((EXAMPLE / PUBLISHER).read_bytes()),
        }
        problems = fluid_errors(source["fluid"])
        if problems:
            print("\n".join(f"  wrong  {p}" for p in problems))
            return 1
        check_publisher(source["fluid"], source["publisher"])
        archive = PurePosixPath(source["publisher"]["contract"]["buildURL"]).name
        source["archive"] = (EXAMPLE / archive).read_bytes()
        if not (args.check or args.self_test):
            for name, text in generate(**source).items():
                (EXAMPLE / name).write_bytes(text.encode("utf-8"))
                print(f"  wrote {name}")
            return 0
        with tempfile.TemporaryDirectory() as scratch:
            schemas = {name: pinned_schema(name, args.cache or Path(scratch)) for name in PINNED}
        committed = {
            p.name: p.read_bytes().decode("utf-8") for p in EXAMPLE.glob("[!.]*") if p.name != archive
        }
        if args.self_test:
            return self_test(source, committed, schemas)
        problems = check(source, committed, schemas)
    except NoRule as exc:
        print(f"  wrong  {exc}")
        return 1
    except (CannotCheck, OSError, UnicodeDecodeError, yaml.YAMLError) as exc:
        print(f"generate: could not check: {exc}", file=sys.stderr)
        return 2
    for problem in problems:
        print(f"  wrong  {problem}")
    print(f"check: {len(problems)} problem(s)" if problems else "check: current, valid and linked")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
