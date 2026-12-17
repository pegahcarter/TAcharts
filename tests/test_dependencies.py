import ast
import os
import re
import sys

from conftest import ROOT


def install_requires():
    tree = ast.parse(open(os.path.join(ROOT, "setup.py")).read())
    for node in ast.walk(tree):
        if isinstance(node, ast.keyword) and node.arg == "install_requires":
            reqs = ast.literal_eval(node.value)
            return {re.split(r"[<>=!~;\[ ]", req)[0] for req in reqs}
    raise AssertionError("setup.py has no install_requires")


def imported_modules():
    for dirpath, _, filenames in os.walk(os.path.join(ROOT, "TAcharts")):
        for filename in filenames:
            if not filename.endswith(".py"):
                continue
            path = os.path.join(dirpath, filename)
            for node in ast.walk(ast.parse(open(path).read())):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        yield path, alias.name.split(".")[0]
                elif isinstance(node, ast.ImportFrom) and node.level == 0:
                    yield path, node.module.split(".")[0]


def test_every_third_party_import_is_declared():
    allowed = install_requires() | set(sys.stdlib_module_names) | {"TAcharts"}

    undeclared = sorted(
        (os.path.relpath(path, ROOT), module)
        for path, module in imported_modules()
        if module not in allowed
    )

    assert undeclared == []
