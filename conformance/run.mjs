// SPDX-FileCopyrightText: 2025 The FLUID Authors
// SPDX-License-Identifier: Apache-2.0

// Runs the conformance cases in JavaScript, with the validator Ajv.
//
//     npm ci --prefix conformance
//     python3 scripts/build_schema.py --out /tmp/fluid
//     python3 scripts/build_advice.py --out /tmp/fluid
//     node conformance/run.mjs /tmp/fluid              # every schema in this folder
//     node conformance/run.mjs /tmp/fluid --self-test  # the runner must be able to fail
//
// conformance/run.py is the runner to use. This one shows that a validator in
// another language gives the same results: the same verdict for each case, and for
// a refused contract each declared error, at the same place and with the same
// keyword. A valid case can also name the problems of its contract, the advice for
// it and the contract for an environment, and both runners compare these too. It
// starts with 0.8, because Ajv cannot load the earlier schemas. The optional cases
// are left out.
//
// The cases of a shared extension, in tests/extensions/, run with its own schema. The
// core must accept every contract there, so that only the extension decides.

import { existsSync, readdirSync, readFileSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { isDeepStrictEqual } from 'node:util'
import Ajv from 'ajv/dist/2020.js'
import { problems } from './consistency.mjs'
import { applied, lost } from './environments.mjs'

const TESTS = resolve(dirname(fileURLToPath(import.meta.url)), '..', 'tests')

function stop(message) {
  console.error(`run.mjs: ${message}`)
  process.exit(2)
}

function read(file) {
  return JSON.parse(readFileSync(file, 'utf8'))
}

const jsonFiles = (folder) => readdirSync(folder).filter((name) => name.endsWith('.json')).sort()

const casesIn = (group, version) => group.cases.map((c) => ({ ...c, id: `${version}/${group.group}/${c.description}` }))

// All numbered previews of a version share its folder, which has the cases for the newest one.
function casesOf(version) {
  const folder = join(TESTS, version.split('-preview.')[0])
  if (!existsSync(folder)) stop(`no cases for ${version}`)
  return jsonFiles(folder).flatMap((name) => casesIn(read(join(folder, name)), version))
}

// The cases for the shared extensions, each with the validator of its extension.
function extensionCasesOf(version, schemas) {
  const folder = join(TESTS, 'extensions')
  if (!existsSync(folder)) return []
  return jsonFiles(folder).flatMap((name) => {
    const group = read(join(folder, name))
    if (group.corpusVersion !== version) return []
    const file = join(schemas, `fluid-extension-${name}`)
    if (!existsSync(file)) stop(`there are cases for ${group.group}, and there is no fluid-extension-${name} in ${schemas}`)
    const own = validator(read(file))
    return casesIn(group, version).map((c) => ({ ...c, own }))
  })
}

// Ajv stops at a keyword it does not know. `format` is an annotation in FLUID.
function validator(schema, more = {}) {
  return new Ajv({ allErrors: true, strict: false, strictSchema: true, validateFormats: false, ...more }).compile(schema)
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

// The advice for a contract, from the schema and from the code. Only a rule with a text for
// people is advice, and its title is the id; the others are parts of one. The same place and
// id count once.
function adviceOf(advise, contract) {
  const errors = advise(contract) ? [] : advise.errors
  const given = errors.filter((e) => e.parentSchema?.description).map((e) => JSON.stringify([e.instancePath, e.parentSchema.title]))
  return [...new Set([...given, ...pairs(lost(contract), 'id')])]
}

// What differs between two complete lists, or an empty text.
function difference(what, given, declared) {
  const missing = declared.filter((one) => !given.includes(one))
  const extra = given.filter((one) => !declared.includes(one))
  if (!missing.length && !extra.length) return ''
  return `the ${what} is not as declared, missing: ${missing.join(' ')}, not declared: ${extra.join(' ')}`
}

const pairs = (list, second) => list.map((one) => JSON.stringify([one.pointer, one[second]]))

// What a tool says about a valid contract beyond the schema: the problems, then the advice.
function beyondTheSchema(advise, c) {
  const found = difference('consistency', pairs(problems(c.contract), 'rule'), pairs(c.problems ?? [], 'rule'))
  if (found || !c.advice) return found
  return difference('advice', adviceOf(advise, c.contract), pairs(c.advice, 'id'))
}

// Each contract for an environment is what the rule makes, and it is valid and consistent.
function forAnEnvironment(validate, c) {
  for (const [name, declared] of Object.entries(c.applied ?? {})) {
    if (!isDeepStrictEqual(applied(c.contract, name), declared)) return `the contract for the environment ${name} is not as declared`
    if (!validate(declared) || problems(declared).length) return `the contract for the environment ${name} is not valid and consistent`
  }
  return ''
}

// Why a case does not come out as the corpus says, or an empty text.
function problem(validate, advise, c) {
  if (c.own) {
    const core = problem(validate, advise, { ...c, own: undefined, valid: true })
    return core ? `the core and not the extension: ${core}` : wrongVerdict(c.own, c)
  }
  return wrongVerdict(validate, c) || (c.valid ? beyondTheSchema(advise, c) || forAnEnvironment(validate, c) : '')
}

function wrongVerdict(validate, c) {
  const errors = errorsOf(validate, c.contract)
  if (c.valid) return errors.length ? `valid in the corpus, refused here: ${JSON.stringify(errors.slice(0, 3))}` : ''
  if (!errors.length) return 'refused in the corpus, valid here'
  const missing = c.errors.filter((want) => !errors.some((e) => Object.entries(want).every(([k, v]) => e[k] === v)))
  return missing.length ? `declared but not found: ${JSON.stringify(missing)}, found: ${JSON.stringify(errors.slice(0, 3))}` : ''
}

function selfTest(validate, advise, cases) {
  const good = cases.find((c) => c.valid)
  const bad = cases.find((c) => !c.valid)
  const broken = {
    'a valid contract, called refused': { ...good, valid: false, errors: bad.errors },
    'a refused contract, called valid': { ...bad, valid: true },
    'another keyword': { ...bad, errors: [{ ...bad.errors[0], keyword: 'maxItems' }] },
    'another place': { ...bad, errors: [{ ...bad.errors[0], pointer: '/nowhere' }] },
  }
  const inconsistent = cases.find((c) => c.problems)
  if (inconsistent) {
    broken['a problem that the case does not name'] = { ...inconsistent, problems: inconsistent.problems.slice(1) }
    broken['a problem that is not there'] = { ...good, problems: [{ pointer: '/nowhere', rule: 'output-id' }] }
  }
  const advised = cases.find((c) => c.advice?.length)
  if (advised) {
    broken['advice that the case does not name'] = { ...advised, advice: advised.advice.slice(1) }
    broken['advice that nobody gives'] = { ...advised, advice: [...advised.advice, { pointer: '/nowhere', id: 'unknown-name' }] }
  }
  const changed = cases.find((c) => c.applied)
  if (changed) {
    const [[name, contract]] = Object.entries(changed.applied)
    broken['another contract for an environment'] = { ...changed, applied: { [name]: { ...contract, name: 'another name' } } }
  }
  const extended = cases.find((c) => c.own && !c.valid)
  if (extended) {
    broken['a contract that the extension refuses, called valid'] = { ...extended, valid: true }
    broken['a contract of an extension that the core refuses'] = { ...extended, contract: bad.contract }
  }
  for (const [name, c] of Object.entries(broken)) {
    if (!problem(validate, advise, c)) stop(`the runner does not notice: ${name}`)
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
  const validate = validator(read(join(folder, name)))
  const cases = casesOf(version)
  if (!cases.length) stop(`no cases for ${version}`)
  cases.push(...extensionCasesOf(version, folder))
  let advise
  if (cases.some((c) => c.advice)) {
    const file = join(folder, `fluid-advice-${version}.json`)
    if (!existsSync(file)) stop(`cases of ${version} declare advice, and there is no fluid-advice-${version}.json in ${folder}`)
    // verbose gives each error the rule it comes from, with its description.
    advise = validator(read(file), { verbose: true })
  }
  if (flag) {
    selfTest(validate, advise, cases)
    continue
  }
  let wrong = 0
  for (const c of cases) {
    const why = problem(validate, advise, c)
    if (why) {
      wrong += 1
      console.log(`FAIL  ${c.id}\n      ${why}`)
    }
  }
  failed += wrong
  console.log(`${version} in JavaScript: ${cases.length} cases, ${cases.length - wrong} as expected`)
}
process.exit(failed ? 1 : 0)
