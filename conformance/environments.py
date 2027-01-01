# SPDX-FileCopyrightText: 2025 The FLUID Authors
# SPDX-License-Identifier: Apache-2.0
"""The contract for one environment, by the rule of FLUID 0.8.

The schema says it in the text of ``environments``: an object changes member by
member, an output is found by its ``exposeId``, and anything else, such as a list,
is replaced by what is given there.

``applied(contract, name)`` is for a contract that is valid and consistent, with an
environment that names only outputs of the contract. It leaves the contract as it is.
The result has no ``environments``: it is the contract for this one.

``environments.mjs`` has the same rule in JavaScript. Both run on the same cases.

Prior art: JSON Merge Patch (https://www.rfc-editor.org/rfc/rfc7396) also merges
objects and replaces everything else. It removes a member that is given as null. Here
null is a value like any other.
"""

from __future__ import annotations

from typing import Any, Dict


def _changed(value: Any, change: Any) -> Any:
    if not isinstance(value, dict) or not isinstance(change, dict):
        return change
    return {**value, **{name: _changed(value[name], new) if name in value else new for name, new in change.items()}}


def applied(contract: Dict[str, Any], name: str) -> Dict[str, Any]:
    """The contract for the environment ``name``."""
    change = dict(contract["environments"][name])
    outputs = {output["exposeId"]: output for output in change.pop("exposes", [])}
    result = _changed({member: value for member, value in contract.items() if member != "environments"}, change)
    if outputs:
        result["exposes"] = [_changed(output, outputs.get(output["exposeId"], {})) for output in result["exposes"]]
    return result
