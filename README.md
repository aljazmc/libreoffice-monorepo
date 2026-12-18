# libreoffice-monorepo

[![License: MPL 2.0](https://img.shields.io/badge/license-MPL--2.0-blue.svg)](LICENSE)
[![LibreOffice: 26.8](https://img.shields.io/badge/LibreOffice-26.8-18a303?logo=libreoffice&logoColor=white)](https://www.libreoffice.org/)
[![Output: .oxt](https://img.shields.io/badge/output-.oxt-0a7bbb)](#running-things)
[![Docker: aljazmc/libreoffice-debian](https://img.shields.io/badge/Docker-aljazmc%2Flibreoffice--debian-2496ed?logo=docker&logoColor=white)](https://hub.docker.com/r/aljazmc/libreoffice-debian)
[![CI: local, act](https://img.shields.io/badge/CI-local%2C%20act-6b4fbb?logo=githubactions&logoColor=white)](#ci)

LibreOffice extensions for [extensions.libreoffice.org](https://extensions.libreoffice.org/): one folder an extension, a Basic test of it in `tests/`, and a test runner and a packer at the root.

| Path | What it is |
| --- | --- |
| `<extension>/` | An extension: `description.xml`, `META-INF/manifest.xml` and the files it lists, e.g. `starter/`, a Basic library and a menu item. |
| `tests/<extension>.xba` | Its test: a Basic module whose `Run` writes `ok`, or what failed, to `$TEST_RESULT`. |
| `test.py` | Packs a copy of an extension with its test added to its library, installs it with `unopkg` into a profile of its own and runs the test in LibreOffice. |
| `build.py` | Checks an extension, its XML and the files of its manifest, and packs it into `build/<extension>-<version>.oxt`. |
| `.github/act/ci.yml` | The local CI. |
| `.github/workflows/publish.yml` | Publishing, commented out until there is something to publish, but for its job `lint`, ShellCheck and Ruff. |

## An extension

`starter/` adds **Tools > Add-Ons > Insert Greeting** to Writer: a paragraph with a greeting at the end of the document. Its Basic library is `Starter/`, the menu item is `Addons.xcu`. A new extension: copy `starter/` to `<name>/`, change the identifier and name in `description.xml`, rename the library (its folder, `script.xlb`, `META-INF/manifest.xml` and the URL in `Addons.xcu`), and copy `tests/starter.xba` to `tests/<name>.xba`. See the [Extensions development](https://wiki.documentfoundation.org/Development/Extension_Development) wiki for the rest.

## Running things

LibreOffice, Python and Ruff run in Docker, in [`aljazmc/libreoffice-debian`](https://hub.docker.com/r/aljazmc/libreoffice-debian), the image of the CI, nothing is installed on the host:

```sh
./project.sh test starter     # test it in LibreOffice
./project.sh build starter    # build/starter-1.0.0.oxt
./project.sh lint             # lint test.py and build.py with Ruff
./project.sh fix              # write the fixes of Ruff
./project.sh soffice <args>   # any LibreOffice command, e.g. ./project.sh soffice --version
./project.sh clean [-n]       # remove build/ and the caches (-n only lists it)
./project.sh shell            # a shell in the container
```

`clean` removes only what git ignores and does not track, so never a committed file or a secret, works from whichever directory it is run, and prints nothing unless something fails.

`docker-compose.yml` runs them as the host user on the repository; `build/` is ignored by git. To try a package in LibreOffice: **Tools > Extensions > Add**.

## CI

The CI is local only, run from the root with `gh act --trust-project-actrc` ([act](https://github.com/nektos/act)), never on GitHub. It reads `.actrc`; act ignores its container options, which mount the volume, without `--trust-project-actrc`. `.actrc` runs `.github/act/ci.yml` in `aljazmc/libreoffice-debian`: it lints with Ruff, tests and packs every extension and copies the packages into the `libreoffice-monorepo-ci` Docker volume, under `build/`.

## Publishing

`.github/workflows/publish.yml` is commented out until there is something to publish, but for its job `lint`, ShellCheck and Ruff, which runs on a tag or by hand: remove the `# ` at the start of the other lines to enable the rest, which then runs after `lint`. Enabled, it runs on GitHub's own `ubuntu-latest`, with Ubuntu's LibreOffice installed there: run by hand, it tests and packs an extension; on a tag `<extension>-v<version>`, e.g. `starter-v1.0.0`, it also attaches the `.oxt` to a GitHub release. extensions.libreoffice.org has no upload API yet, so a release is added there by hand; the extension's page there is made by hand before the first run.

## License

Copyright (c) 2026 aljazmc. Licensed under the [Mozilla Public License 2.0](LICENSE), the license of LibreOffice.
