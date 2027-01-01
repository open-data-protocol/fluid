# Generated files: the HTML reference and the schema diffs

Two directories in this repository are generated from `schema/` and committed:

| Directory | Generator | What it holds |
|---|---|---|
| `specs/<version>/` | `generate-docs.py` | `fluid-spec.html`, the field-by-field HTML reference for one schema version, with the stylesheets, scripts and fonts it loads, in `css/`, `js/` and `font/` beside it |
| `schema-diffs/` | `generate-schema-diffs.py` | one Markdown diff per schema version, against the last stable one before it, and an index |

Neither is edited by hand. The `generated` job in
`.github/workflows/conformance.yml` regenerates both on every pull request and
fails if the committed files differ from a fresh run. It also checks the tables of
fields on the pages under `docs/`, which `generate-schema-tables.py` keeps up to date.

Nothing else may sit beside them. `generate-docs.py --check` also accounts for
every file under `schema/` and `specs/`: each is either generated for a synced
version (or, under `schema/`, a synced schema, which the drift check compares
with the reference implementation), a support file of a page (listed with its
sha256 in `offlineAssets`), published here (listed with its sha256 in
`scripts/published.json`), or listed with its sha256 in the `frozen` map of
`scripts/schema-versions.json`. A file that is none of these, a frozen file
whose bytes changed, and a frozen file that is gone all fail the check. The
frozen files are the schemas before 0.7.2 and the HTML pages of those
versions; changing one is a deliberate edit to `frozen`, and the entry records
why.

## The version record

`scripts/schema-versions.json` says which schema versions are **synced** with
the reference implementation, which one is the latest **stable** version, and
which are **previews**, and it records which reference implementation release
they were vendored from (`upstream.ref` and `upstream.commit`, the release
`scripts/check-schema-drift.py` compares with) and the `frozen` files described
above. Both generators and the drift check read it.

The latest stable version is recorded on its own, not derived from the
highest version number, because a preview has the higher number. Nothing
should link a preview as "latest":

```bash
python3 generate-docs.py --print-latest-stable    # prints the stable version
```

`generate-docs.py` refuses to run if the record is inconsistent: a version
listed as both stable and preview, a stable version that is not synced, or a
synced non-preview version higher than the recorded stable one.

## `generate-docs.py`

```bash
pip install --require-hashes -r scripts/requirements-docs.lock

python3 generate-docs.py                  # every synced version
python3 generate-docs.py --all            # the same, spelled out
python3 generate-docs.py --version 0.7.7  # one version; repeat the flag for more
python3 generate-docs.py --check          # render to a temporary directory and
                                          # exit 1 if specs/ differs, or if a
                                          # file under schema/ or specs/ is not
                                          # accounted for
python3 generate-docs.py --check-files    # only the offline half of --check;
                                          # needs no renderer
```

It renders with [json-schema-for-humans](https://github.com/coveooss/json-schema-for-humans),
in-process, using its `js_offline` template with the footer timestamp turned
off, so the same schema and the same renderer produce the same bytes. The
renderer and the libraries that shape its output are pinned exactly in
`scripts/requirements-docs.txt`, and the script exits with an error naming the
mismatch if any other version is installed. That file is the input; what CI and
the docs deploy install is `scripts/requirements-docs.lock`, the same pins plus
every transitive dependency, each with its hashes, installed with
`--require-hashes` so that a package replaced on PyPI afterwards is refused.
`--check` fails if the two files disagree. To move a pin, change it in
`requirements-docs.txt`, recompile the lock, run `python3 generate-docs.py`, and
commit the lock and the regenerated `specs/` in the same pull request:

```bash
pip install pip-tools     # under Python 3.12, the version CI uses
pip-compile --generate-hashes --strip-extras \
    --output-file=scripts/requirements-docs.lock scripts/requirements-docs.txt
```

A page is labelled by its schema's own `title`. The title of a preview says that it is
one.

One of these files does not come from the renderer. json-schema-for-humans
1.5.1 writes jQuery 3.4.1, which has known security advisories (CVE-2020-11022
and CVE-2020-11023). The script puts
`scripts/vendor/jquery-3.8.0.min.js` in its place and changes the name in the
page. The file is `dist/jquery.min.js` of the npm package `jquery` 3.8.0, the
same bytes as `https://code.jquery.com/jquery-3.8.0.min.js`, under the MIT
licence. Its sha256 is in `offlineAssets`. Nothing is downloaded while the
script runs.

To move to a newer 3.x release, put the new file in `scripts/vendor/` and
compare it with both sources. Then change the name in `generate-docs.py`,
`offlineAssets`, `REUSE.toml`, `tests/meta_test.py` and this file, and render
every page, the frozen ones too. Bootstrap 4.3.1 needs a jQuery below 4.

A page loads nothing from a third-party host. The `js_offline` template writes
the stylesheets, scripts and fonts a page needs beside it, in `css/`, `js/` and
`font/`, and the page refers to them by relative path, so it works from any
base path and without a network. They are the same files in every version and
are listed, with their sha256, in `offlineAssets`. `--check` also fails when a
fresh render writes a different set of files, and `--check-files` fails when a
tag in a page that fetches a file (`script`, `link`, `img`, `iframe`, `embed`,
`object`, `source`, `video`, `audio`, `track`, `input`, `base`, `image`, `use`)
names an absolute or protocol-relative URL, or when an `@import` or `url()` in
a stylesheet beside the page does. That is a tripwire for the usual ways a page
pulls in a third-party file, not a sandbox. It does not see an inline `<style>`
block or `style` attribute, an inline script, a second `srcset` candidate, a
`<form action>`, a `<` or `>` inside an attribute value, `image-set()`, or a
comment or an escape inside an `@import`. The pages themselves are compared
with a fresh render, or locked by hash, byte for byte, which covers all of
those. The pages use no icon font.

`--version` also renders a version that is not synced, if its schema is in
`schema/`. The pages for versions before 0.7.2 are not regenerated with the
others; they are frozen, which is to say checked by hash rather than by
re-rendering. After rendering one on purpose, for example after a renderer
upgrade, update its entry in `frozen` with the new sha256 and the reason.

## `generate-schema-diffs.py`

```bash
python3 generate-schema-diffs.py           # rewrite schema-diffs/
python3 generate-schema-diffs.py --check   # exit 1 if schema-diffs/ is stale
```

It compares each version in `schema/` with the last stable one before it, key by
key, and writes `diff-<old>-to-<new>.md` plus `README.md`. A preview, numbered
or not, is never the older one. Long values are truncated in the output, so a
diff file is a map of where to look, not a substitute for the schema. A
hand-written summary between `<!-- HUMAN-NOTE:START -->` and
`<!-- HUMAN-NOTE:END -->` in a diff file survives regeneration. The index marks
a pair whose newer version is a preview.

## `generate-schema-tables.py`

```bash
python3 generate-schema-tables.py           # bring the tables on the pages up to date
python3 generate-schema-tables.py --check   # exit 1 if a table is not
```

The [Cheatsheet](docs/schema/cheatsheet.md) and the
[Specification](docs/schema/specification.md) have a table for each object of a
contract. A marker above the table names the object:

```text
<!-- fields: exposes[].binding -->
```

The script takes the latest stable version from the version record. It fills in which
members the object has, whether each one is required, its type or values, its default,
and since which version it exists. It marks the experimental parts. The text about a
member belongs to people, so the script keeps it. A new member gets the first sentence
of its description in the schema. When there is none, the script asks for a text and
fails.

So a new stable version needs two steps: run the script, and read the texts of the new
rows and of the fields that it names. Those are the ones that the schema describes with
other words than the version before, so a text on a page can be out of date. A row for a
member further down, such as `encryption.kms`, can be added by hand, and the script
fills in the rest.

The script does not read the texts. A sentence that says something wrong passes the check,
even one with a wrong default. So compare each new text with the description in the schema,
and let somebody else read it. The same holds for the examples: `scripts/check-examples.py`
finds out whether an example is valid, and not whether it does what the page says.

## The docs site

`npm run docs:build` first runs `scripts/sync-public-assets.mjs`, which copies
`schema/` and `specs/` into `docs/.vuepress/public/`, so the site serves every
schema from 0.5.7 on at the URL its `$id` names, and each HTML reference beside it. From
0.8 on, the schema of a version is in the folder of that version in `schema/`, and the
script moves it to its URL ([why](source/README.md#publishing-a-preview)).
`python3 scripts/check-site.py docs/.vuepress/dist` checks the result. The
deploy workflow (`.github/workflows/deploy-docs.yml`) runs
`python3 generate-docs.py` with the locked renderer before that build.
