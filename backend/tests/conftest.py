"""Shared pytest fixtures for the InternSathi backend.

Importing the backend prints emoji at module level. Under pytest, stdout is
captured rather than attached to a console, so it falls back to the locale
codec (cp1252 on a default Windows install) and those prints raise
UnicodeEncodeError, making the modules unimportable. backend/console_encoding
fixes the streams and is imported here before anything else.
See tests/regression/test_encoding_safety.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import console_encoding  # noqa: E402,F401  # must precede any backend import

import pytest

BACKEND_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = BACKEND_DIR.parent


@pytest.fixture(scope="session")
def backend_dir() -> Path:
    return BACKEND_DIR


@pytest.fixture(scope="session")
def repo_root() -> Path:
    return REPO_ROOT


@pytest.fixture(scope="session")
def sample_pdf_path() -> Path:
    """A synthetic resume shipped with the repo. Contains no real personal data."""
    path = BACKEND_DIR / "John_Doe_Google_India_Resume.pdf"
    if not path.exists():
        pytest.skip(f"synthetic fixture missing: {path}")
    return path


@pytest.fixture
def sample_resume_text() -> str:
    return (
        "Jane Smith\n"
        "Software Engineering Intern\n"
        "jane.smith@example.com | +91 9876543210\n"
        "\n"
        "SKILLS\n"
        "Python, FastAPI, React, Docker, PostgreSQL, Machine Learning\n"
        "\n"
        "EXPERIENCE\n"
        "Built a recommendation service in Python using FastAPI and scikit-learn.\n"
        "Deployed containerised workloads with Docker over 2 years.\n"
    )


@pytest.fixture
def candidate_skills() -> list:
    return ["Python", "FastAPI", "React", "Docker", "SQL"]


@pytest.fixture
def company_requirements() -> list:
    return ["Python", "Django", "React", "Kubernetes", "SQL"]


@pytest.fixture(scope="session")
def main_client():
    """TestClient for api_main. Session-scoped: import loads spaCy + transformers."""
    pytest.importorskip("fastapi")
    from fastapi.testclient import TestClient
    try:
        import api_main
    except Exception as exc:
        pytest.skip(f"api_main could not be imported: {exc}")
    with TestClient(api_main.app) as client:
        yield client


@pytest.fixture(scope="session")
def bot_client():
    """TestClient for the conversational dispute bot API."""
    pytest.importorskip("fastapi")
    from fastapi.testclient import TestClient
    try:
        import bot_api
    except Exception as exc:
        pytest.skip(f"bot_api could not be imported: {exc}")
    with TestClient(bot_api.app) as client:
        yield client
