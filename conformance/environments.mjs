// SPDX-FileCopyrightText: 2025 The FLUID Authors
// SPDX-License-Identifier: Apache-2.0

// The contract for one environment, by the rule of FLUID 0.8, and the advice about it, in
// JavaScript. environments.py says what they are. Both give the same result for every case.

const isObject = (value) => value !== null && typeof value === 'object' && !Array.isArray(value)

// A member with the name __proto__ is data here, so no member is set by assignment.
function changed(value, change) {
  if (!isObject(value) || !isObject(change)) return change
  const old = new Map(Object.entries(value))
  const made = Object.entries(change).map(([name, given]) => [name, old.has(name) ? changed(old.get(name), given) : given])
  return Object.fromEntries([...old, ...made])
}

// An output for the environment. On another platform nothing of the old binding stays, and in another format nothing of
// the old location.
function changedOutput(output, change) {
  const result = changed(output, change)
  const [old, given] = [output.binding, change.binding]
  if (old && given && given.platform !== old.platform) return { ...result, binding: given }
  if (old && given && given.format !== old.format) return { ...result, binding: { ...result.binding, location: given.location } }
  return result
}

export function applied(contract, name) {
  const { environments, ...base } = contract
  const { exposes = [], ...change } = environments[name]
  const outputs = new Map(exposes.map((output) => [output.exposeId, output]))
  const result = changed(base, change)
  if (!outputs.size) return result
  return { ...result, exposes: result.exposes.map((output) => changedOutput(output, outputs.get(output.exposeId) ?? {})) }
}

const isFilled = (value) => Object.keys(value ?? {}).length > 0

// The members of a binding that protect the data. One that limits nothing does not count.
function protection({ encryption, governance, principals }) {
  const found = []
  if (encryption && encryption.kms !== 'none') found.push('encryption')
  const lake = governance?.lakeFormation ?? {}
  if (['grants', 'tags', 'rowFilter'].some((part) => isFilled(lake[part]))) found.push('governance')
  if (Object.values(principals ?? {}).some((one) => one.length === 0)) found.push('principals')
  return found
}

export function lost(contract) {
  const bindings = new Map(contract.exposes.map((output) => [output.exposeId, output.binding]))
  return Object.entries(contract.environments ?? {}).flatMap(([name, { exposes = [] }]) => {
    const where = `/environments/${name.replaceAll('~', '~0').replaceAll('/', '~1')}`
    return exposes.flatMap(({ exposeId, binding }, i) => {
      const old = bindings.get(exposeId)
      // On the machine where the tool runs, a key or a principal has no use.
      if (!old || !binding || [old.platform, 'local'].includes(binding.platform)) return []
      const gone = protection(old).filter((member) => !(member in binding))
      return gone.map((member) => ({ pointer: `${where}/exposes/${i}/binding`, id: `lost-${member}` }))
    })
  })
}
