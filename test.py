"""Tests an extension: runs the universal tests of tests/, which every
extension passes, functions test_<what>(folder) of files test_<what>.py, then
its own test in LibreOffice: packs a copy of it with the Basic module
<extension>/tests/Tests.xba added to its library, installs the copy into a
profile of its own and runs Tests.Run, which writes ok or what failed.

    python3 test.py <extension>"""

import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile

import build

ROOT = os.path.dirname(os.path.abspath(__file__))


def universal_tests():
    """The test functions of the test_*.py files of tests/, in order."""
    found = []
    for file in sorted(os.listdir(os.path.join(ROOT, "tests"))):
        if file.startswith("test_") and file.endswith(".py"):
            path = os.path.join(ROOT, "tests", file)
            spec = importlib.util.spec_from_file_location(file[:-3], path)
            test_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(test_module)
            found += [(f"{file}::{name}", getattr(test_module, name))
                      for name in vars(test_module)
                      if name.startswith("test_")]
    return found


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
tests = os.path.join(folder, "tests", "Tests.xba")
if not os.path.isfile(os.path.join(folder, "description.xml")):
    sys.exit(f"extension not found: {name}")
if not os.path.isfile(tests):
    sys.exit(f"no {name}/tests/Tests.xba")
build.check(folder)
for test_name, test in universal_tests():
    test(folder)
    print(f"  {test_name}: ok")

with tempfile.TemporaryDirectory() as home:
    copy = os.path.join(home, name)
    shutil.copytree(folder, copy, ignore=lambda directory, _: (
        ["tests"] if directory == folder else []))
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
