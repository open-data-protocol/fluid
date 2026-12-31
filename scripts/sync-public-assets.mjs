// SPDX-FileCopyrightText: 2025 The FLUID Authors
// SPDX-License-Identifier: Apache-2.0

// =====================================================================
// sync-public-assets.mjs
// =====================================================================
// Mirrors the canonical schema/ and specs/ directories into
// docs/.vuepress/public/ so the published site serves them under the
// site base — e.g. https://open-data-protocol.github.io/fluid/schema/
// fluid-schema-0.7.4.json — keeping every schema `$id` URL resolvable
// byte-for-byte.
//
// From 0.8 on, a schema is in the folder of its version in the repository,
// and its address has no such folder. So it moves up one folder in the
// mirror. source/README.md says why. scripts/check-site.py checks that each
// schema is at its address.
//
// The canonical copies stay at the repo root (untouched by the Python
// generators and the schema drift check). These public/ mirrors are
// git-ignored and rebuilt on every `npm run docs:dev` / `docs:build`
// via the npm "sync:assets" prebuild step.
// =====================================================================

import { cpSync, rmSync, existsSync, mkdirSync, readdirSync, renameSync } from 'node:fs'
import { dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..')
const publicDir = resolve(root, 'docs/.vuepress/public')

for (const dir of ['schema', 'specs']) {
  const src = resolve(root, dir)
  const dest = resolve(publicDir, dir)
  if (!existsSync(src)) {
    console.warn(`[sync-assets] source missing: ${src} — skipping`)
    continue
  }
  rmSync(dest, { recursive: true, force: true })
  mkdirSync(dirname(dest), { recursive: true })
  cpSync(src, dest, { recursive: true })
  console.log(`[sync-assets] ${dir}/ -> docs/.vuepress/public/${dir}/`)
}

const schemas = resolve(publicDir, 'schema')
for (const version of existsSync(schemas) ? readdirSync(schemas) : []) {
  const name = `fluid-schema-${version}.json`
  if (existsSync(resolve(schemas, version, name))) {
    renameSync(resolve(schemas, version, name), resolve(schemas, name))
    console.log(`[sync-assets] schema/${version}/${name} -> docs/.vuepress/public/schema/${name}`)
  }
}
