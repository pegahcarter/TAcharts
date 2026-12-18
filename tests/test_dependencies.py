import ast
import importlib.util
import os
import re
import sysconfig

try:
    import tomllib
except ImportError:  # Python before 3.11
    import tomli as tomllib

from conftest import ROOT


def install_requires():
    with open(os.path.join(ROOT, "pyproject.toml"), "rb") as f:
        reqs = tomllib.load(f)["project"]["dependencies"]
    return {re.split(r"[<>=!~;\[ ]", req)[0] for req in reqs}


def imported_modules():
    for dirpath, _, filenames in os.walk(os.path.join(ROOT, "ta_indicators")):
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


def is_stdlib(module):
    # sys.stdlib_module_names needs Python 3.10
    spec = importlib.util.find_spec(module)
    if spec is None or spec.origin is None:
        return False
    if spec.origin in ("built-in", "frozen"):
        return True
    origin = os.path.realpath(spec.origin)
    stdlib = os.path.realpath(sysconfig.get_paths()["stdlib"])
    return origin.startswith(stdlib + os.sep) and "site-packages" not in origin


def test_every_third_party_import_is_declared():
    allowed = install_requires() | {"ta_indicators"}

    undeclared = sorted(
        (os.path.relpath(path, ROOT), module)
        for path, module in imported_modules()
        if module not in allowed and not is_stdlib(module)
    )

    assert undeclared == []
