"""Tests an extension in LibreOffice: packs a copy of it with the Basic module
tests/<extension>.xba added to its library as Tests, installs the copy into a
profile of its own and runs Tests.Run, which writes ok or what failed.

    python3 test.py <extension>"""

import os
import shutil
import subprocess
import sys
import tempfile

import build

ROOT = os.path.dirname(os.path.abspath(__file__))


def library(folder):
    """The folder of the extension's Basic library, the one with script.xlb."""
    for directory, _, files in os.walk(folder):
        if "script.xlb" in files:
            return directory
    sys.exit("the extension has no Basic library (script.xlb)")


if len(sys.argv) != 2:
    sys.exit("usage: python3 test.py <extension>")
name = sys.argv[1]
folder = os.path.join(ROOT, name)
tests = os.path.join(ROOT, "tests", name + ".xba")
if not os.path.isfile(os.path.join(folder, "description.xml")):
    sys.exit(f"extension not found: {name}")
if not os.path.isfile(tests):
    sys.exit(f"no tests/{name}.xba")
build.check(folder)

with tempfile.TemporaryDirectory() as home:
    copy = os.path.join(home, name)
    shutil.copytree(folder, copy)
    basic = library(copy)
    shutil.copy(tests, os.path.join(basic, "Tests.xba"))
    xlb = os.path.join(basic, "script.xlb")
    with open(xlb, encoding="utf-8") as file:
        text = file.read()
    with open(xlb, "w", encoding="utf-8") as file:
        file.write(text.replace(
            "</library:library>",
            '    <library:element library:name="Tests"/>\n</library:library>'))
    package = os.path.join(home, name + ".oxt")
    build.pack(copy, package)

    result = os.path.join(home, "result.txt")
    env = {**os.environ, "HOME": home, "TEST_RESULT": result}
    subprocess.run(["unopkg", "add", "--suppress-license", package], env=env,
                   check=True)
    subprocess.run(["soffice", "--headless", "--norestore",
                    f"macro:///{os.path.basename(basic)}.Tests.Run"],
                   env=env, check=True, timeout=300)
    with open(result, encoding="utf-8") as file:
        outcome = file.read().strip()

if outcome != "ok":
    sys.exit(f"{name}: {outcome}")
print(f"{name}: ok")
