"""Integration tests for the main recommendation API, driven through TestClient.

No live Gemini or GitHub calls: only routes that work offline are exercised.
"""
import pytest

pytestmark = [pytest.mark.integration, pytest.mark.slow]


class TestHealthRoute:
    def test_root_reports_healthy(self, main_client):
        r = main_client.get("/")
        assert r.status_code == 200
        body = r.json()
        assert body["status"] == "healthy"
        assert "version" in body


class TestCompaniesRoute:
    @pytest.mark.parametrize("path", ["/companies", "/api/companies"])
    def test_both_aliases_return_a_list(self, main_client, path):
        r = main_client.get(path)
        assert r.status_code == 200
        assert isinstance(r.json(), list)

    def test_aliases_agree(self, main_client):
        assert main_client.get("/companies").json() == main_client.get("/api/companies").json()

    def test_companies_carry_a_name(self, main_client):
        companies = main_client.get("/companies").json()
        if not companies:
            pytest.skip("companies.json is empty in this checkout")
        assert any("name" in c or "company_name" in c for c in companies)


class TestSkillGapRoute:
    PATH = "/api/skill-gap-analysis"

    def test_valid_request_returns_the_analysis(self, main_client):
        r = main_client.post(
            self.PATH,
            json={
                "user_skills": ["Python", "React", "SQL"],
                "company_requirements": ["Python", "Django", "React"],
            },
        )
        assert r.status_code == 200
        body = r.json()
        assert body["found_skills"] == ["Python", "React"]
        assert body["missing_skills"] == ["Django"]
        assert body["skill_match_percentage"] == pytest.approx(66.7)
        assert body["recommendations"]

    @pytest.mark.parametrize(
        "payload",
        [
            {},
            {"user_skills": ["Python"]},
            {"company_requirements": ["Python"]},
        ],
    )
    def test_missing_required_fields_rejected(self, main_client, payload):
        assert main_client.post(self.PATH, json=payload).status_code == 422

    def test_empty_requirements_without_a_company_is_400(self, main_client):
        r = main_client.post(self.PATH, json={"user_skills": [], "company_requirements": []})
        assert r.status_code == 400
        assert "company_requirements" in r.json()["detail"]

    def test_empty_requirements_are_resolved_from_company_name(self, main_client):
        """company_requirements may be omitted when a known company is named."""
        r = main_client.post(
            self.PATH,
            json={
                "user_skills": ["Python"],
                "company_requirements": [],
                "company_name": "Asian Paints",
            },
        )
        assert r.status_code == 200
        body = r.json()
        assert "Python" in body["found_skills"]
        assert body["missing_skills"], "Asian Paints requires more than Python"

    def test_company_lookup_is_case_insensitive(self, main_client):
        r = main_client.post(
            self.PATH,
            json={
                "user_skills": ["Python"],
                "company_requirements": [],
                "company_name": "asian paints",
            },
        )
        assert r.status_code == 200

    def test_unknown_company_name_is_400(self, main_client):
        r = main_client.post(
            self.PATH,
            json={
                "user_skills": ["Python"],
                "company_requirements": [],
                "company_name": "No Such Company Ltd",
            },
        )
        assert r.status_code == 400

    def test_explicit_requirements_win_over_company_name(self, main_client):
        r = main_client.post(
            self.PATH,
            json={
                "user_skills": ["Python"],
                "company_requirements": ["Python"],
                "company_name": "Asian Paints",
            },
        )
        assert r.status_code == 200
        assert r.json()["skill_match_percentage"] == 100.0


class TestDownloadRoute:
    def test_unknown_file_is_404(self, main_client):
        r = main_client.get("/download-resume/does-not-exist.pdf")
        assert r.status_code == 404
        assert r.json()["detail"] == "Resume file not found"

    def test_path_traversal_is_not_served(self, main_client):
        """A traversal attempt must never return file content."""
        r = main_client.get("/download-resume/..%2F..%2Fapi_main.py")
        assert r.status_code in (400, 404, 422)


class TestOpenAPIContract:
    def test_schema_is_served(self, main_client):
        r = main_client.get("/openapi.json")
        assert r.status_code == 200
        assert "paths" in r.json()

    def test_documented_routes_are_present(self, main_client):
        paths = main_client.get("/openapi.json").json()["paths"]
        for expected in ("/", "/companies", "/api/skill-gap-analysis", "/parse-resume"):
            assert expected in paths
