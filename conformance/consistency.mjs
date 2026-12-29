// SPDX-FileCopyrightText: 2025 The FLUID Authors
// SPDX-License-Identifier: Apache-2.0

// The five rules of consistency of FLUID 0.8, in JavaScript. consistency.py says
// what they are. Both give the same result for every case of the corpus.

const list = ([where, node], member) => (node[member] ?? []).map((value, i) => [`${where}/${member}/${i}`, value])

const environments = (contract) =>
  Object.entries(contract.environments ?? {}).map(([name, value]) => [
    `/environments/${name.replaceAll('~', '~0').replaceAll('/', '~1')}`,
    value,
  ])

const builds = (contract) => [...('build' in contract ? [['/build', contract.build]] : []), ...list(['', contract], 'builds')]

// The order of two texts, character by character as in Python. Without this,
// JavaScript puts some characters such as emoji before others.
function order(a, b) {
  const [x, y] = [a, b].map((text) => [...text].map((character) => character.codePointAt(0)))
  const at = x.findIndex((code, i) => code !== y[i])
  if (at < 0) return x.length - y.length
  return at < y.length ? x[at] - y[at] : 1
}

function sameId(places, member, rule) {
  const seen = new Set()
  const found = []
  for (const [where, node] of places) {
    if (node[member] === undefined) continue
    if (seen.has(node[member])) found.push([`${where}/${member}`, rule])
    seen.add(node[member])
  }
  return found
}

// Each column, and the columns inside of it. A nested type is no column, but its fields are.
function columns(nodes) {
  return nodes.flatMap((node) => [
    node,
    ...columns([...(node.fields ?? []), ...['element', 'key', 'value'].flatMap((part) => node[part] ?? [])]),
  ])
}

// Every object of the contract that may have the member extensions.
function canHaveExtensions(contract) {
  const overrides = environments(contract).map(([, node]) => node)
  const outputs = [contract, ...overrides].flatMap((owner) => owner.exposes ?? [])
  return [
    contract,
    ...overrides,
    ...outputs,
    ...outputs.map((output) => output.binding ?? {}),
    ...columns(outputs.flatMap((output) => output.contract?.schema ?? [])),
    ...builds(contract).map(([, build]) => build),
    ...(contract.consumes ?? []),
    ...(contract.consumers ?? []),
  ]
}

export function problems(contract) {
  const outputs = list(['', contract], 'exposes')
  const made = builds(contract)
  const found = [outputs, ...environments(contract).map((place) => list(place, 'exposes'))].flatMap((places) =>
    sameId(places, 'exposeId', 'output-id'),
  )
  found.push(...sameId(made, 'id', 'build-id'))

  // The stages of a multi-stage build are left out. A stage can also name what only
  // a later stage reads, and that is no output of the contract.
  const known = new Set(outputs.map(([, output]) => output.exposeId))
  for (const [where, node] of made.flatMap((build) => [build, ...list(build, 'transformations')])) {
    for (const [i, name] of (node.outputs ?? []).entries()) {
      if (!known.has(name)) found.push([`${where}/outputs/${i}`, 'build-output'])
    }
  }

  const required = contract.requiredExtensions ?? []
  const used = new Set(canHaveExtensions(contract).flatMap((node) => Object.keys(node.extensions ?? {})))
  for (const [i, name] of required.entries()) {
    if (!used.has(name)) found.push([`/requiredExtensions/${i}`, 'unused-extension'])
  }

  const gaps = [
    ...outputs.filter(([, output]) => !('contract' in output)),
    ...made.filter(([, build]) => build.pattern === 'embedded-logic' && build.properties && !('sql' in build.properties)),
  ]
  for (const [where, node] of gaps) {
    if (!Object.keys(node.extensions ?? {}).some((name) => required.includes(name))) found.push([`${where}/extensions`, 'open-gap'])
  }
  return [...new Map(found.map((one) => [JSON.stringify(one), one])).values()]
    .sort(([a, x], [b, y]) => order(a, b) || order(x, y))
    .map(([pointer, rule]) => ({ pointer, rule }))
}
