"""Regression guard for the Windows console-encoding crash.

The backend logs emoji (U+2705 and friends) at import time. Windows' default
console codec is cp1252, which cannot encode them, so importing the module
raises UnicodeEncodeError and the server never starts. The provided .bat
launchers run under exactly that codec.

These tests import each module in a subprocess pinned to cp1252, which is the
condition that actually fails in the field.
"""
import os
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = [pytest.mark.regression, pytest.mark.slow]

BACKEND = Path(__file__).resolve().parent.parent.parent


def _import_under(module: str, encoding: str):
    env = {
        **os.environ,
        "PYTHONIOENCODING": encoding,
        "PYTHONWARNINGS": "ignore",
        "PYTHONPATH": str(BACKEND),
    }
    return subprocess.run(
        [sys.executable, "-c", f"import {module}"],
        cwd=str(BACKEND),
        env=env,
        capture_output=True,
        text=True,
        errors="replace",
        timeout=300,
    )


@pytest.mark.parametrize("module", ["skill_extractor", "api_main"])
def test_module_imports_under_utf8(module):
    """Baseline: these modules are fine when stdout speaks UTF-8."""
    result = _import_under(module, "utf-8")
    assert result.returncode == 0, result.stderr[-800:]


def test_logging_only_module_survives_cp1252():
    """skill_extractor routes its emoji through logging, which degrades safely."""
    result = _import_under("skill_extractor", "cp1252")
    assert result.returncode == 0, result.stderr[-800:]


@pytest.mark.parametrize("module", ["api_main", "bot_api", "skill_extractor"])
def test_entrypoints_import_under_cp1252(module):
    """Every entrypoint must import when stdout cannot encode emoji.

    stdout is cp1252 whenever it is redirected, piped or captured rather than
    attached to a real console, which is the normal case under a launcher or
    a parent process. backend/console_encoding fixes the streams first.
    """
    result = _import_under(module, "cp1252")
    assert result.returncode == 0, (
        "UnicodeEncodeError on import:\n" + result.stderr[-800:]
    )


def test_printing_emoji_survives_cp1252():
    """The streams must carry an emoji, not merely survive the import."""
    result = _import_under("console_encoding; print('\\u2705 ok')", "cp1252")
    assert result.returncode == 0, result.stderr[-400:]


def test_configure_is_idempotent():
    code = (
        "import console_encoding as c;"
        "c.configure(); c.configure(); c.configure();"
        "print('ok')"
    )
    env = {**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONPATH": str(BACKEND)}
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=str(BACKEND), env=env,
        capture_output=True, text=True, errors="replace", timeout=120,
    )
    assert result.returncode == 0, result.stderr[-400:]


def test_child_processes_inherit_a_safe_encoding():
    """PYTHONIOENCODING is seeded so spawned children are born safe."""
    code = "import console_encoding, os; print(os.environ['PYTHONIOENCODING'])"
    env = {k: v for k, v in os.environ.items() if k != "PYTHONIOENCODING"}
    env["PYTHONPATH"] = str(BACKEND)
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=str(BACKEND), env=env,
        capture_output=True, text=True, errors="replace", timeout=120,
    )
    assert result.returncode == 0, result.stderr[-400:]
    assert result.stdout.strip() == "utf-8"


def test_an_explicit_encoding_choice_is_not_overridden():
    """setdefault, not assignment: the caller's choice must win."""
    code = "import console_encoding, os; print(os.environ['PYTHONIOENCODING'])"
    env = {**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONPATH": str(BACKEND)}
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=str(BACKEND), env=env,
        capture_output=True, text=True, errors="replace", timeout=120,
    )
    assert result.stdout.strip() == "cp1252"


@pytest.mark.parametrize("entrypoint", ["api_main.py", "bot_api.py", "start_bot.py"])
def test_entrypoint_imports_the_bootstrap_before_anything_else(entrypoint):
    """An import sorter moving this line would silently re-break startup."""
    source = (BACKEND / entrypoint).read_text(encoding="utf-8")
    imports = [
        line for line in source.splitlines()
        if line.startswith("import ") or line.startswith("from ")
    ]
    assert imports, f"no imports found in {entrypoint}"
    assert imports[0].startswith("import console_encoding"), (
        f"{entrypoint} must import console_encoding first, found: {imports[0]!r}"
    )
