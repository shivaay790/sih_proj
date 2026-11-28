"""End-to-end test of the candidate journey.

Upload a resume PDF, then feed the skills it produced straight into the
skill-gap endpoint, exactly as the dashboard does. This is the flow a student
actually performs, so it is the one worth pinning down.

Everything runs offline against the synthetic John Doe fixture; no Gemini call
is made.
"""
import pytest

pytestmark = [pytest.mark.e2e, pytest.mark.slow]

REQUIRED_FIELDS = {
    "id", "name", "email", "phone",
    "skills", "experience", "education", "certifications", "summary",
}


@pytest.fixture(scope="module")
def parsed(main_client, sample_pdf_path):
    """Step 1 of the journey: the student uploads their resume."""
    with open(sample_pdf_path, "rb") as fh:
        response = main_client.post(
            "/parse-resume",
            files={"file": (sample_pdf_path.name, fh, "application/pdf")},
        )
    assert response.status_code == 200, response.text
    return response.json()


class TestStep1ParseResume:
    def test_response_matches_the_declared_schema(self, parsed):
        assert REQUIRED_FIELDS <= set(parsed)

    def test_an_id_is_minted(self, parsed):
        assert parsed["id"].startswith("resume_")

    def test_name_and_email_are_recovered(self, parsed):
        assert parsed["name"] == "John Doe"
        assert parsed["email"] == "john.doe@email.com"

    def test_skills_are_found_with_scores(self, parsed):
        assert parsed["skills"], "no skills extracted from the fixture"
        for entry in parsed["skills"]:
            assert "skill" in entry and "proficiency" in entry

    def test_summary_counts_match_the_skill_list(self, parsed):
        assert parsed["summary"]["total_skills"] == len(parsed["skills"])

    @pytest.mark.xfail(
        strict=True,
        reason="_extract_phone_from_text drops the subscriber digits, so the "
               "parsed profile carries a country code only ('+91-')",
    )
    def test_phone_number_survives_parsing(self, parsed):
        digits = "".join(c for c in parsed["phone"] if c.isdigit())
        assert len(digits) >= 10, f"phone came back as {parsed['phone']!r}"

    @pytest.mark.xfail(
        strict=True,
        reason="single-letter substring matching reports 'r' as a skill",
    )
    def test_no_spurious_single_letter_skills(self, parsed):
        assert "r" not in {s["skill"] for s in parsed["skills"]}

    @pytest.mark.xfail(
        strict=True,
        reason="experience blocks parse with empty title/company and dates "
               "bleeding into adjacent fields (start_date='Corp\n2022')",
    )
    def test_experience_entries_are_populated(self, parsed):
        assert parsed["experience"], "no experience parsed"
        for job in parsed["experience"]:
            assert job["title"].strip(), f"empty title in {job}"
            assert job["company"].strip(), f"empty company in {job}"


class TestStep2SkillGapFromParsedResume:
    def test_parsed_skills_feed_the_gap_analysis(self, main_client, parsed):
        skills = [s["skill"] for s in parsed["skills"]]
        response = main_client.post(
            "/api/skill-gap-analysis",
            json={
                "user_skills": skills,
                "company_requirements": [],
                "company_name": "Asian Paints",
            },
        )
        assert response.status_code == 200
        body = response.json()
        assert body["total_user_skills"] == len(skills)
        assert set(body["found_skills"]).isdisjoint(body["missing_skills"])
        assert 0.0 <= body["skill_match_percentage"] <= 100.0

    def test_every_missing_skill_gets_a_recommendation_or_is_capped(self, main_client, parsed):
        skills = [s["skill"] for s in parsed["skills"]]
        body = main_client.post(
            "/api/skill-gap-analysis",
            json={
                "user_skills": skills,
                "company_requirements": [],
                "company_name": "Dell Technologies",
            },
        ).json()
        assert len(body["recommendations"]) == min(5, max(1, len(body["missing_skills"])))

    def test_pipeline_is_deterministic(self, main_client, parsed):
        """Same input twice must give the same verdict."""
        skills = [s["skill"] for s in parsed["skills"]]
        payload = {
            "user_skills": skills,
            "company_requirements": ["Python", "Deep Learning", "OOPS"],
        }
        first = main_client.post("/api/skill-gap-analysis", json=payload).json()
        second = main_client.post("/api/skill-gap-analysis", json=payload).json()
        assert first == second
