#!/bin/bash

## LibreOffice and Ruff of libreoffice-monorepo, in Docker (aljazmc/libreoffice-debian, as in the CI):
##
##   ./project.sh test <extension>     test it in LibreOffice
##   ./project.sh build <extension>    check it and pack it into build/<extension>-<version>.oxt
##   ./project.sh check [extension]    test and build every extension, or one, in LibreOffice
##                                     without a window, as the release workflow does
##   ./project.sh lint                 lint with Ruff, as the CI does
##   ./project.sh fix                  write the fixes of Ruff
##   ./project.sh soffice <args>       run LibreOffice, e.g. ./project.sh soffice --version
##   ./project.sh clean [-n]           remove build/ and the caches
##   ./project.sh shell                a shell in the container

set -euo pipefail

cd "$(dirname "$0")"

export HOST_UID HOST_GID
HOST_UID=$(id -u)
HOST_GID=$(id -g)

run() {
    docker compose --progress quiet run --rm libreoffice "$@"
}

## need <command> <extension>: stops with the usage when no extension is given
need() {
    [ -n "${2:-}" ] || { echo "usage: ./project.sh $1 <extension>" >&2; exit 1; }
}

## check [package]: tests every extension of .github/packages.sh, or the one given, in
## LibreOffice without a window, and checks and packs it, as the release workflow does
check() {
    local packages=() package
    if [ -n "${1:-}" ]; then
        .github/packages.sh path "$1" > /dev/null
        packages=("$1")
    else
        mapfile -t packages < <(.github/packages.sh list)
    fi
    for package in "${packages[@]}"; do
        run python3 test.py "$package"
        run python3 build.py "$package"
        echo "$package: ok"
    done
}

clean() {

    ## Removes build/, Ruff's cache and Python's bytecode, after stopping the
    ## containers: ./project.sh clean [-n], -n listing them only; without -n it
    ## prints nothing unless something fails. It works in the repository of
    ## this script whichever directory it runs from, and removes only files git
    ## ignores and does not track, so never a committed file, a secret or the
    ## editor's and Claude's files.
    local dry=""
    case "${1:-}" in
        "") ;;
        -n | --dry-run) dry=1 ;;
        *)
            echo "usage: ./project.sh clean [-n]" >&2
            exit 1
            ;;
    esac

    local root
    root=$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")
    cd "$root" || exit 1
    if [[ "$(git rev-parse --show-toplevel 2> /dev/null)" != "$root" ]]; then
        echo "clean: $root is not the root of a git repository, nothing removed" >&2
        exit 1
    fi

    # whole folders, each only if git ignores it and tracks nothing in it
    local folders=(build .ruff_cache) folder
    # Python's bytecode, wherever it was written
    while IFS= read -r -d '' folder; do
        folders+=("${folder#./}")
    done < <(find . \( -name .git -o -name node_modules \) -prune -o -type d -name __pycache__ -print0)

    # generated files anywhere else, by name
    local files=() file
    while IFS= read -r -d '' file; do
        case "${file##*/}" in
            *.pyc)
                files+=("$file")
                ;;
        esac
    done < <(git ls-files -z --others --ignored --exclude-standard -- . "${folders[@]/#/:!:}")

    local remove=()
    for folder in "${folders[@]}"; do
        [[ -e "$folder" ]] || continue
        if ! git check-ignore -q "$folder/"; then
            echo "clean: keeping $folder, git does not ignore it" >&2
        elif [[ -n "$(git ls-files -- "$folder")" ]]; then
            echo "clean: keeping $folder, git tracks files in it" >&2
        else
            remove+=("$folder")
        fi
    done
    remove+=("${files[@]}")

    if [[ -n "$dry" ]]; then
        if docker info > /dev/null 2>&1; then
            echo "would stop and remove the containers and the network"
        fi
        for file in "${remove[@]}"; do
            echo "would remove $file"
        done
        return 0
    fi

    if docker info > /dev/null 2>&1; then
        docker compose --progress quiet down --volumes --remove-orphans
    fi
    for file in "${remove[@]}"; do
        rm -rf -- "$file"
    done

}

case "${1:-}" in
    test) need test "${2:-}"; run python3 test.py "$2" ;;
    build) need build "${2:-}"; run python3 build.py "$2" ;;
    check) check "${2:-}" ;;
    lint) run ruff check --no-cache . ;;
    fix) run ruff check --no-cache --fix . ;;
    soffice) shift; run soffice "$@" ;;
    shell) run bash ;;
    clean) shift; clean "$@" ;;
    *)
        sed -n '3,/^$/s/^## \{0,1\}//p' "$0"
        exit 1
        ;;
esac
