# libreoffice-monorepo

[![License: MPL 2.0](https://img.shields.io/badge/license-MPL--2.0-blue.svg)](LICENSE)
[![LibreOffice: 26.8](https://img.shields.io/badge/LibreOffice-26.8-18a303?logo=libreoffice&logoColor=white)](https://www.libreoffice.org/)
[![Output: .oxt](https://img.shields.io/badge/output-.oxt-0a7bbb)](#usage)
[![Docker: aljazmc/libreoffice-debian](https://img.shields.io/badge/Docker-aljazmc%2Flibreoffice--debian-2496ed?logo=docker&logoColor=white)](https://hub.docker.com/r/aljazmc/libreoffice-debian)
[![CI: local, act](https://img.shields.io/badge/CI-local%2C%20act-6b4fbb?logo=githubactions&logoColor=white)](#continuous-integration)

A monorepo of LibreOffice extensions for [extensions.libreoffice.org](https://extensions.libreoffice.org/). Each extension has its own folder, with its Basic test in its `tests/`; the universal tests in `tests/`, a shared test runner and packer sit at the root.

## Repository layout

| Path | Purpose |
| --- | --- |
| `<extension>/` | One extension: `description.xml`, `META-INF/manifest.xml` and the files the manifest lists. For example `starter/`, with a Basic library and a menu item. |
| `<extension>/tests/Tests.xba` | The extension's own test: a Basic module whose `Run` routine writes `ok`, or a description of the failure, to `$TEST_RESULT`. `build.py` leaves it out of the package. |
| `tests/` | The universal tests, which every extension passes: functions `test_<what>(folder)` in files `test_<what>.py`. It is not an extension. |
| `test.py` | Runs the universal tests of `tests/`, then packs a copy of an extension with its own test added to its library, installs it with `unopkg` into a separate profile and runs the test in LibreOffice. |
| `build.py` | Checks an extension, its XML and the files its manifest lists, and packs it into `build/<extension>-<version>.oxt`. |
| `.github/act/ci.yml` | The local continuous integration workflow. |
| `.github/packages.sh` | The packages, their versions and release tags, shared by the local CI and the release workflow. |
| `.github/workflows/publish.yml` | The release workflow. Only its `lint` job (ShellCheck and Ruff) is active until there is something to release. |

## Extensions

`starter/` adds **Tools > Add-Ons > Insert Greeting** to Writer, which appends a paragraph with a greeting to the document. Its Basic library is in `Starter/`, and `Addons.xcu` defines the menu item. It also serves as the template for new extensions:

1. Copy `starter/` to `<name>/`.
2. Change the identifier and name in `description.xml`.
3. Rename the library: its folder, `script.xlb`, `META-INF/manifest.xml` and the URL in `Addons.xcu`.
4. Change the test in its `tests/Tests.xba`.

The [Extension Development](https://wiki.documentfoundation.org/Development/Extension_Development) wiki covers the rest.

## Usage

LibreOffice, Python and Ruff run in Docker, in [`aljazmc/libreoffice-debian`](https://hub.docker.com/r/aljazmc/libreoffice-debian), the same image the CI uses, so nothing needs to be installed on the host:

```sh
./project.sh test starter     # test the extension in LibreOffice
./project.sh build starter    # check and pack it into build/starter-1.0.0.oxt
./project.sh check [name]     # test and build every extension, or one, as the release workflow does
./project.sh lint             # lint test.py and build.py with Ruff
./project.sh fix              # apply Ruff's fixes
./project.sh soffice <args>   # run any LibreOffice command, e.g. ./project.sh soffice --version
./project.sh clean [-n]       # remove build/ and the caches (-n only lists them)
./project.sh shell            # open a shell in the container
```

`docker-compose.yml` runs every command as the host user on the repository, so the files it writes belong to that user. The image is pinned by tag and digest. `build/` is ignored by git. To try a package in LibreOffice, use **Tools > Extensions > Add**.

`clean` removes only files that git ignores and does not track, so it never touches a committed file or a secret. It works from any directory and prints nothing unless something fails.

## Continuous integration

The CI runs locally only, with [act](https://github.com/nektos/act), never on GitHub:

```sh
gh act --trust-project-actrc
```

act reads `.actrc`, which runs `.github/act/ci.yml` in `aljazmc/libreoffice-debian`. Without `--trust-project-actrc`, act ignores the container options in `.actrc`, which mount the output volume. The workflow lints with Ruff, tests and packs every extension, and copies the packages to the `libreoffice-monorepo-ci` Docker volume, under `build/`.

## Naming conventions

An extension's folder is its name; the `identifier` in its `description.xml` is a reverse domain name, such as `org.aljazmc.starter`, and its `version` is a semantic version. A release is tagged `<name>-v<version>`, and its file is `<name>-<version>.oxt`: for example, `starter-v1.0.0` and `starter-1.0.0.oxt`.

## Releases

Each extension is a package of its own: it is tested, versioned and released independently, while the tooling at the root is shared. `.github/packages.sh` defines the packages, the folders with a `description.xml`, for the local CI and the release workflow alike:

```sh
.github/packages.sh list                 # the packages
.github/packages.sh tag starter          # the release tag of one, starter-v1.0.0
.github/packages.sh unreleased           # the packages whose version has no release yet
```

`.github/workflows/publish.yml` releases on every push to `main`: each package whose version has no tag `<package>-v<version>` yet is tested and packed, released on GitHub with that tag, its `.oxt`, and the commits since its previous release as notes, and made ready for extensions.libreoffice.org. That site does not offer an upload API yet, so each release is added there manually, as the summary of the run says, and the extension's page has to be created before the first run. Raising a package's version is therefore what releases it; a package that changed without a new version only produces a warning. A failed job can be rerun, as it keeps the release of its first run. To run the same checks locally, before raising a version or at any other time, use `./project.sh check`, or `./project.sh check <package>` for one package.

The workflow stays commented out until there is something to release, except for its `lint` job, which runs ShellCheck and Ruff on every push to `main`. To enable it, remove the `# ` at the start of the remaining lines; the header of the file lists what has to be set up before the first run.

## License

Copyright (c) 2026 aljazmc. Licensed under the [Mozilla Public License 2.0](LICENSE), the license of LibreOffice.
