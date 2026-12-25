// SPDX-FileCopyrightText: 2025 The FLUID Authors
// SPDX-License-Identifier: Apache-2.0

// Runs the conformance cases in JavaScript, with the validator Ajv.
//
//     npm ci --prefix conformance
//     python3 scripts/build_schema.py --out /tmp/fluid
//     node conformance/run.mjs /tmp/fluid              # every schema in this folder
//     node conformance/run.mjs /tmp/fluid --self-test  # the runner must be able to fail
//
// conformance/run.py is the runner to use. This one shows that a validator in
// another language gives the same results: the same verdict for each case, and for
// a refused contract each declared error, at the same place and with the same
// keyword. It starts with 0.8, because Ajv cannot load the earlier schemas. The
// optional cases are left out.

import { existsSync, readdirSync, readFileSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import Ajv from 'ajv/dist/2020.js'

const TESTS = resolve(dirname(fileURLToPath(import.meta.url)), '..', 'tests')

function stop(message) {
  console.error(`run.mjs: ${message}`)
  process.exit(2)
}

function read(file) {
  return JSON.parse(readFileSync(file, 'utf8'))
}

function casesOf(version) {
  const folder = join(TESTS, version)
  if (!existsSync(folder)) stop(`no cases for ${version}`)
  return readdirSync(folder)
    .filter((name) => name.endsWith('.json'))
    .sort()
    .flatMap((name) => {
      const group = read(join(folder, name))
      return group.cases.map((c) => ({ ...c, id: `${version}/${group.group}/${c.description}` }))
    })
}

// The errors in the words of the corpus. Ajv names each member that is not allowed
// in an error of its own, and the corpus names them together.
function errorsOf(validate, contract) {
  if (validate(contract)) return []
  const extra = {}
  for (const e of validate.errors) {
    if (e.keyword === 'additionalProperties') (extra[e.schemaPath + e.instancePath] ??= []).push(e.params.additionalProperty)
  }
  return validate.errors.map((e) => ({
    pointer: e.instancePath,
    keyword: e.keyword,
    detail: e.keyword === 'required' ? e.params.missingProperty : extra[e.schemaPath + e.instancePath]?.sort().join(', '),
  }))
}

// Why a case does not come out as the corpus says, or an empty text.
function problem(validate, c) {
  const errors = errorsOf(validate, c.contract)
  if (c.valid) return errors.length ? `valid in the corpus, refused here: ${JSON.stringify(errors.slice(0, 3))}` : ''
  if (!errors.length) return 'refused in the corpus, valid here'
  const missing = c.errors.filter((want) => !errors.some((e) => Object.entries(want).every(([k, v]) => e[k] === v)))
  return missing.length ? `declared but not found: ${JSON.stringify(missing)}, found: ${JSON.stringify(errors.slice(0, 3))}` : ''
}

function selfTest(validate, cases) {
  const good = cases.find((c) => c.valid)
  const bad = cases.find((c) => !c.valid)
  const broken = {
    'a valid contract, called refused': { ...good, valid: false, errors: bad.errors },
    'a refused contract, called valid': { ...bad, valid: true },
    'another keyword': { ...bad, errors: [{ ...bad.errors[0], keyword: 'maxItems' }] },
    'another place': { ...bad, errors: [{ ...bad.errors[0], pointer: '/nowhere' }] },
  }
  for (const [name, c] of Object.entries(broken)) {
    if (!problem(validate, c)) stop(`the runner does not notice: ${name}`)
  }
  console.log(`run.mjs: notices ${Object.keys(broken).length} kinds of mistakes`)
}

const [folder, flag] = process.argv.slice(2)
if (!folder || (flag && flag !== '--self-test')) stop('usage: node conformance/run.mjs <folder with schemas> [--self-test]')
const schemas = readdirSync(folder).filter((name) => /^fluid-schema-.+\.json$/.test(name)).sort()
if (!schemas.length) stop(`no fluid-schema-<version>.json in ${folder}`)

let failed = 0
for (const name of schemas) {
  const version = name.slice('fluid-schema-'.length, -'.json'.length)
  // Ajv stops at a keyword it does not know. `format` is an annotation in FLUID.
  const ajv = new Ajv({ allErrors: true, strict: false, strictSchema: true, validateFormats: false })
  const validate = ajv.compile(read(join(folder, name)))
  const cases = casesOf(version)
  if (!cases.length) stop(`no cases for ${version}`)
  if (flag) {
    selfTest(validate, cases)
    continue
  }
  let wrong = 0
  for (const c of cases) {
    const why = problem(validate, c)
    if (why) {
      wrong += 1
      console.log(`FAIL  ${c.id}\n      ${why}`)
    }
  }
  failed += wrong
  console.log(`${version} in JavaScript: ${cases.length} cases, ${cases.length - wrong} as expected`)
}
process.exit(failed ? 1 : 0)
