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


@pytest.mark.xfail(
    strict=True,
    reason="api_main writes emoji to stdout at import time; cp1252 cannot encode "
           "them, so the module fails to import on a default Windows console and "
           "the .bat launchers never start the server",
)
def test_api_main_imports_under_cp1252():
    result = _import_under("api_main", "cp1252")
    assert result.returncode == 0, (
        "UnicodeEncodeError on import:\n" + result.stderr[-800:]
    )
