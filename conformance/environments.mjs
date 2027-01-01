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

export function applied(contract, name) {
  const { environments, ...base } = contract
  const { exposes = [], ...change } = environments[name]
  const outputs = new Map(exposes.map((output) => [output.exposeId, output]))
  const result = changed(base, change)
  if (!outputs.size) return result
  return { ...result, exposes: result.exposes.map((output) => changed(output, outputs.get(output.exposeId) ?? {})) }
}
