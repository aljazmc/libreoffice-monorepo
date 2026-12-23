"""Checks an extension and packs it into build/<extension>-<version>.oxt, the
file extensions.libreoffice.org takes. An extension is a folder with
description.xml, META-INF/manifest.xml and what the manifest lists.

    python3 build.py <extension>"""

import os
import sys
import zipfile
from xml.etree import ElementTree

DESCRIPTION = "{http://openoffice.org/extensions/description/2006}"
MANIFEST = "{http://openoffice.org/2001/manifest}"
XML = (".xml", ".xcu", ".xcs", ".xba", ".xlb", ".xdl")


def check(folder):
    """The version of the extension, after its XML parses and every file of
    its manifest is there."""
    for directory, _, files in os.walk(folder):
        for file in files:
            if file.endswith(XML):
                ElementTree.parse(os.path.join(directory, file))
    description = ElementTree.parse(os.path.join(folder, "description.xml"))
    version = description.find(f"{DESCRIPTION}version")
    if version is None or not version.get("value"):
        sys.exit("description.xml has no <version value=...>")
    manifest = ElementTree.parse(os.path.join(folder, "META-INF",
                                              "manifest.xml"))
    for entry in manifest.iter(f"{MANIFEST}file-entry"):
        path = entry.get(f"{MANIFEST}full-path")
        if not os.path.exists(os.path.join(folder, path)):
            sys.exit(f"META-INF/manifest.xml lists {path}, which is missing")
    return version.get("value")


def pack(folder, output):
    """Zips the folder into output, its files at the top of the archive."""
    os.makedirs(os.path.dirname(output), exist_ok=True)
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        for directory, folders, files in os.walk(folder):
            # the extension's own tests stay out of the package
            folders[:] = sorted(f for f in folders
                                if f != "tests" or directory != folder)
            for file in sorted(files):
                path = os.path.join(directory, file)
                archive.write(path, os.path.relpath(path, folder))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python3 build.py <extension>")
    name = sys.argv[1]
    root = os.path.dirname(os.path.abspath(__file__))
    folder = os.path.join(root, name)
    if not os.path.isfile(os.path.join(folder, "description.xml")):
        sys.exit(f"extension not found: {name}")
    output = os.path.join(root, "build", f"{name}-{check(folder)}.oxt")
    pack(folder, output)
    print(f"created: {os.path.relpath(output, root)}")
