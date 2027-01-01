# SPDX-FileCopyrightText: 2025 The FLUID Authors
# SPDX-License-Identifier: Apache-2.0
"""The contract for one environment, by the rule of FLUID 0.8.

The schema says it in the text of ``environments``: an object changes member by
member, an output is found by its ``exposeId``, a binding that names another platform
replaces the whole one, another format on the same platform replaces the whole location,
and anything else, such as a list, is replaced by what is given there.

``applied(contract, name)`` is for a contract that is valid and consistent, with an
environment that names only outputs of the contract. It leaves the contract as it is.
The result has no ``environments``: it is the contract for this one.

``lost(contract)`` is the advice about it. On another platform, nothing of the old
binding counts, also not what protects the data. It is for a contract that is valid and
consistent. The texts are in ``advice.json``, by the id of the advice.

Both are for 0.8.0-preview.2 and later. In the first preview, a binding always changes
member by member, and its ``advice.json`` has none of these ids.

``environments.mjs`` has the same in JavaScript. Both run on the same cases.

Prior art: JSON Merge Patch (https://www.rfc-editor.org/rfc/rfc7396) also merges
objects and replaces everything else. It removes a member that is given as null. Here
null is a value like any other. The strategic merge patch of Kubernetes
(https://kubernetes.io/docs/tasks/manage-kubernetes-objects/update-api-object-kubectl-patch/)
finds an entry of a list by a key, as an output is found here. A patch that changes the
type of an object can drop the members of the old type there, with ``$retainKeys``. Here
another platform does this for a binding. In the grants of dbt
(https://docs.getdbt.com/reference/resource-configs/grants), an empty list gives nobody
access, and without a list nothing is said. Here too, a member that asks for nothing
counts as named.
"""

from __future__ import annotations

from typing import Any, Dict, Iterator, List


def _changed(value: Any, change: Any) -> Any:
    if not isinstance(value, dict) or not isinstance(change, dict):
        return change
    return {**value, **{name: _changed(value[name], new) if name in value else new for name, new in change.items()}}


def _output(output: Dict[str, Any], change: Dict[str, Any]) -> Dict[str, Any]:
    """An output for the environment. On another platform nothing of the old binding stays, and in another format nothing of the old location."""
    result = _changed(output, change)
    old, new = output.get("binding"), change.get("binding")
    if old and new and new["platform"] != old["platform"]:
        result["binding"] = new
    elif old and new and new["format"] != old["format"]:
        result["binding"]["location"] = new["location"]
    return result


def applied(contract: Dict[str, Any], name: str) -> Dict[str, Any]:
    """The contract for the environment ``name``."""
    change = dict(contract["environments"][name])
    outputs = {output["exposeId"]: output for output in change.pop("exposes", [])}
    result = _changed({member: value for member, value in contract.items() if member != "environments"}, change)
    if outputs:
        result["exposes"] = [_output(output, outputs.get(output["exposeId"], {})) for output in result["exposes"]]
    return result


def _protection(binding: Dict[str, Any]) -> Iterator[str]:
    """The members of a binding that protect the data. One that limits nothing does not count."""
    if "encryption" in binding and binding["encryption"].get("kms") != "none":  # without kms, the product makes a key
        yield "encryption"
    lake = binding.get("governance", {}).get("lakeFormation", {})
    if any(lake.get(part) for part in ("grants", "tags", "rowFilter")):  # the other parts only say how AWS does it
        yield "governance"
    if [] in binding.get("principals", {}).values():  # nothing is granted to this one
        yield "principals"


def lost(contract: Dict[str, Any]) -> List[Dict[str, str]]:
    """What protects the data in the contract, and is not named for an environment on another platform."""
    bindings = {output["exposeId"]: output["binding"] for output in contract["exposes"]}
    found = []
    for name, environment in contract.get("environments", {}).items():
        where = "/environments/" + str(name).replace("~", "~0").replace("/", "~1")
        for i, output in enumerate(environment.get("exposes", [])):
            old, new = bindings.get(output.get("exposeId")), output.get("binding")
            # On the machine where the tool runs, a key or a principal has no use.
            if old and new and new["platform"] not in (old["platform"], "local"):
                found += [{"pointer": f"{where}/exposes/{i}/binding", "id": f"lost-{member}"} for member in _protection(old) if member not in new]
    return found
