"""Force stdout/stderr to UTF-8 before anything in the backend prints.

The backend emits emoji (U+2705, U+26A0, U+1F680 and friends) from roughly
640 print() calls across 32 modules.

On Windows ``sys.stdout.encoding`` is UTF-8 only while stdout is attached to a
real console: since Python 3.6 the interpreter talks to the console API
directly and bypasses the code page. The moment stdout is redirected to a
file, piped, or captured by a parent process it falls back to the locale
codec, which is cp1252 on a default Indian or Western European install, and
encoding an emoji then raises UnicodeEncodeError.

``sys.stderr`` escapes this because it defaults to ``errors='backslashreplace'``,
which is why the logging calls never crash while the print() calls do.

For ``api_main`` the failure is worse than a bad line of output: it constructs
ResumeParser(), SkillExtractor() and ResumeBuilderService() at module scope,
and ResumeParser.__init__ prints an emoji, so the module aborts at *import*
time and the server never starts. Everywhere else the emoji sit inside
function bodies and fail per call instead.

Import this as the FIRST import of every entrypoint::

    import console_encoding  # noqa: E402,F401  # must precede emoji-printing imports

The import must stay above the others, so it carries a noqa for E402. An
auto-formatter that reorders imports will silently re-break startup.

Covered by backend/tests/regression/test_encoding_safety.py.
"""
from __future__ import annotations

import os
import sys

_UTF8_ALIASES = frozenset({"utf8", "utf8sig"})

_applied = False


def configure(encoding: str = "utf-8", errors: str = "replace") -> None:
    """Idempotently make the standard streams able to carry non-ASCII.

    Safe to call when a stream is None (pythonw), already UTF-8 (a real
    console), or replaced by a wrapper with no reconfigure() (pytest capture,
    colorama). In each of those cases it does nothing and never raises.
    """
    global _applied
    if _applied:
        return
    _applied = True

    for name in ("stdout", "stderr"):
        stream = getattr(sys, name, None)
        if stream is None:
            continue
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is None:
            continue
        current = (getattr(stream, "encoding", "") or "").lower().replace("-", "").replace("_", "")
        if current in _UTF8_ALIASES:
            # Already UTF-8, e.g. a real Windows console. Leave the stream's
            # own errors handler alone; emoji encode fine under UTF-8 anyway.
            continue
        try:
            reconfigure(encoding=encoding, errors=errors)
        except (AttributeError, OSError, ValueError):
            pass

    # Child processes inherit this, so a subprocess that prints emoji is born
    # safe too. setdefault rather than assignment, so an explicitly supplied
    # PYTHONIOENCODING still wins - the cp1252 regression test depends on that.
    os.environ.setdefault("PYTHONIOENCODING", encoding)


configure()
