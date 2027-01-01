// SPDX-FileCopyrightText: 2025 The FLUID Authors
// SPDX-License-Identifier: Apache-2.0

// The contract for one environment, by the rule of FLUID 0.8, in JavaScript.
// environments.py says what the rule is. Both give the same result for every case.

const isObject = (value) => value !== null && typeof value === 'object' && !Array.isArray(value)

// A member with the name __proto__ is data here, so no member is set by assignment.
function changed(value, change) {
  if (!isObject(value) || !isObject(change)) return change
  const old = new Map(Object.entries(value))
  const made = Object.entries(change).map(([name, given]) => [name, old.has(name) ? changed(old.get(name), given) : given])
  return Object.fromEntries([...old, ...made])
}

// An output for the environment. On another platform it is in another place, and nothing of the old one stays.
function changedOutput(output, change) {
  const result = changed(output, change)
  const moved = output.binding && change.binding && change.binding.platform !== output.binding.platform
  return moved ? { ...result, binding: change.binding } : result
}

export function applied(contract, name) {
  const { environments, ...base } = contract
  const { exposes = [], ...change } = environments[name]
  const outputs = new Map(exposes.map((output) => [output.exposeId, output]))
  const result = changed(base, change)
  if (!outputs.size) return result
  return { ...result, exposes: result.exposes.map((output) => changedOutput(output, outputs.get(output.exposeId) ?? {})) }
}
