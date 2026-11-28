#!/usr/bin/env python3
"""
FastAPI Main Application - Comprehensive API for InternSathi
Handles resume parsing, skill analysis, resume building, roadmap generation,
and internship recommendations.

All data is loaded from database files and environment configuration.
Nothing is hardcoded.
"""

from fastapi import FastAPI, HTTPException, File, UploadFile, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import tempfile
import os
import json
import logging
import re
import sys
from pathlib import Path
import uvicorn
from dotenv import load_dotenv

# This module (and the services it imports) log emoji at import time. Windows
# consoles default to cp1252, which cannot encode them, and the resulting
# UnicodeEncodeError aborts the import before the app object is built -- which
# is why the .bat launchers never managed to start the server. Force UTF-8 on
# the standard streams before anything writes to them.
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, OSError, ValueError):
            pass

# Load environment variables from .env file
load_dotenv(override=True)

# Import our services
from resume_parser import ResumeParser
from skill_extractor import SkillExtractor
from resume_builder_service import ResumeBuilderService
from professional_resume_service import ProfessionalResumeService

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- Configuration from environment ---
API_PORT = int(os.environ.get("API_PORT", "8000"))
CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173").split(",")

app = FastAPI(
    title="InternSathi API",
    description="Comprehensive API for internship recommendations, resume building, and skill analysis",
    version="2.0.0"
)

# Add CORS middleware — origins from .env
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in CORS_ORIGINS],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
resume_parser = ResumeParser()
skill_extractor = SkillExtractor()
resume_builder = ResumeBuilderService()

# --- Database paths (relative to this file) ---
BASE_DIR = Path(__file__).parent
DATABASE_DIR = BASE_DIR / "database"
COMPANIES_FILE = DATABASE_DIR / "companies.json"


# --- Pydantic models ---

class ParsedResume(BaseModel):
    id: str
    name: str
    email: str
    phone: str
    skills: List[Dict[str, Any]]
    experience: List[Dict[str, Any]]
    education: List[Dict[str, Any]]
    certifications: List[Dict[str, Any]]
    summary: Dict[str, Any]


class SkillGapRequest(BaseModel):
    user_skills: List[str]
    company_requirements: List[str]
    company_name: Optional[str] = None


class SkillGapAnalysis(BaseModel):
    found_skills: List[str]
    missing_skills: List[str]
    total_user_skills: int
    skill_match_percentage: float
    recommendations: List[str]


class RoadmapRequest(BaseModel):
    missing_skills: List[str]
    company_name: str
    user_skills: Optional[List[str]] = None


class ResumeBuilderRequest(BaseModel):
    github_url: str
    personal_info: str
    job_description: str
    template_name: str = "vanguard"


class ResumeBuilderResponse(BaseModel):
    success: bool
    resume_data: Optional[Dict[str, Any]] = None
    skill_analysis: Optional[SkillGapAnalysis] = None
    pdf_path: Optional[str] = None
    error: Optional[str] = None


# --- Helper: load companies from database ---
def _load_companies() -> List[Dict[str, Any]]:
    """Load companies from the JSON database file."""
    try:
        if COMPANIES_FILE.exists():
            with open(COMPANIES_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data if isinstance(data, list) else data.get("companies", [])
        # Fallback: check parent database directory
        parent_db = BASE_DIR.parent / "database" / "companies.json"
        if parent_db.exists():
            with open(parent_db, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data if isinstance(data, list) else data.get("companies", [])
    except Exception as e:
        logger.error(f"Error loading companies: {e}")
    return []


# --- Skill synonyms for fuzzy matching ---
SKILL_SYNONYMS = {
    "ml": "machine learning",
    "ai": "artificial intelligence",
    "js": "javascript",
    "ts": "typescript",
    "py": "python",
    "oop": "object oriented programming",
    "oops": "object oriented programming",
    "ds": "data structures",
    "algo": "algorithms",
    "db": "database",
    "fe": "frontend",
    "be": "backend",
    "dl": "deep learning",
    "nlp": "natural language processing",
    "cv": "computer vision",
    "k8s": "kubernetes",
}


def _normalize_skill(skill: str) -> str:
    """Normalize a skill name using synonyms."""
    s = skill.strip().lower()
    return SKILL_SYNONYMS.get(s, s)


def _phrase_contains(outer_tokens: List[str], inner_tokens: List[str]) -> bool:
    """True when inner_tokens appear as a run of whole words inside outer_tokens."""
    if not inner_tokens or len(inner_tokens) > len(outer_tokens):
        return False
    span = len(inner_tokens)
    return any(
        outer_tokens[i : i + span] == inner_tokens
        for i in range(len(outer_tokens) - span + 1)
    )


def _skills_match(skill_a: str, skill_b: str) -> bool:
    """Check if two skill names refer to the same skill.

    Comparison is token-aware rather than substring-based. A plain
    ``a in b`` test made 'Java' match 'JavaScript', 'R' match 'React' and
    'C' match 'C++', each of which inflates a candidate's reported match
    percentage. Single-word skills must therefore be equal, while
    multi-word skills may still contain one another as a whole phrase so
    that 'machine learning' matches 'machine learning engineer'.
    """
    a = _normalize_skill(skill_a)
    b = _normalize_skill(skill_b)
    if a == b:
        return True

    a_tokens = a.split()
    b_tokens = b.split()
    if len(a_tokens) == 1 and len(b_tokens) == 1:
        return False
    return _phrase_contains(a_tokens, b_tokens) or _phrase_contains(b_tokens, a_tokens)


def perform_dynamic_skill_gap_analysis(
    user_skills: List[str], company_requirements: List[str]
) -> SkillGapAnalysis:
    """
    Dynamically compare user skills against a specific company's requirements.
    No hardcoded skill lists — everything is driven by the inputs.
    """
    user_normalized = [_normalize_skill(s) for s in user_skills]
    req_normalized = [_normalize_skill(r) for r in company_requirements]

    found = []
    missing = []

    for req_raw, req_norm in zip(company_requirements, req_normalized):
        matched = any(_skills_match(u, req_norm) for u in user_normalized)
        if matched:
            found.append(req_raw)
        else:
            missing.append(req_raw)

    total = len(company_requirements)
    match_pct = round((len(found) / total * 100), 1) if total > 0 else 0.0

    # Generate dynamic recommendations based on what's actually missing
    recommendations = []
    for skill in missing[:5]:
        recommendations.append(
            f"Develop your {skill} skills through online courses (NPTEL, SWAYAM, Coursera) and hands-on projects."
        )
    if not recommendations:
        recommendations.append(
            "Great job! Your skills align well with the requirements. Keep building projects to strengthen your expertise."
        )

    return SkillGapAnalysis(
        found_skills=found,
        missing_skills=missing,
        total_user_skills=len(user_skills),
        skill_match_percentage=match_pct,
        recommendations=recommendations,
    )


# --- Gemini-powered roadmap generation ---

def _generate_roadmap_with_gemini(
    missing_skills: List[str], company_name: str, user_skills: Optional[List[str]] = None
) -> Dict[str, Any]:
    """Use Google Gemini to generate a personalized learning roadmap."""
    try:
        import google.generativeai as genai

        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not set")

        genai.configure(api_key=api_key)
        model_name = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash")
        model = genai.GenerativeModel(model_name)

        user_skills_str = ", ".join(user_skills) if user_skills else "Not specified"
        missing_str = ", ".join(missing_skills)

        prompt = f"""You are a career development advisor. Generate a personalized learning roadmap for a student.

**Context:**
- Target company: {company_name}
- Student's existing skills: {user_skills_str}
- Skills the student needs to learn: {missing_str}

**Generate a JSON object with this structure:**
{{
  "roadmapTitle": "string - title of the roadmap",
  "summary": "string - 2-3 sentence overview",
  "totalSteps": number,
  "company": {{
    "name": "{company_name}",
    "requirements": {json.dumps(missing_skills)}
  }},
  "recommendations": [
    {{
      "id": number,
      "rank": number,
      "title": "string - skill name",
      "description": "string - what to learn and why it matters",
      "duration": "string - estimated weeks",
      "category": "string - skill category",
      "relevance": number (0-1),
      "resources": [
        {{
          "title": "string - course/resource name",
          "provider": "string - NPTEL/SWAYAM/Coursera/etc",
          "url": "string - actual URL if known, or search URL",
          "type": "course"
        }}
      ],
      "tags": ["string"],
      "prerequisites": ["string"]
    }}
  ]
}}

**Instructions:**
1. Create one recommendation per missing skill.
2. Order by relevance to the target company (most relevant first).
3. Include real course providers like NPTEL, SWAYAM, Coursera, edX, Udemy.
4. For URLs, use the provider's search page if you don't know the exact course URL.
5. Keep descriptions concise and actionable.
6. Output ONLY valid JSON, no markdown formatting.
"""

        response = model.generate_content(prompt)
        text = response.text.strip().replace("```json", "").replace("```", "").strip()
        roadmap = json.loads(text)

        # Ensure required fields exist
        roadmap.setdefault("generatedAt", __import__("datetime").datetime.utcnow().isoformat())
        roadmap.setdefault("totalSteps", len(roadmap.get("recommendations", [])))

        return roadmap

    except Exception as e:
        logger.error(f"Gemini roadmap generation failed: {e}")
        return _generate_fallback_roadmap(missing_skills, company_name)


def _generate_fallback_roadmap(
    missing_skills: List[str], company_name: str
) -> Dict[str, Any]:
    """Generate a basic roadmap when Gemini is unavailable."""
    from datetime import datetime

    recommendations = []
    providers = ["NPTEL", "SWAYAM", "Coursera", "edX"]

    for i, skill in enumerate(missing_skills):
        provider = providers[i % len(providers)]
        search_slug = skill.lower().replace(" ", "+")
        recommendations.append({
            "id": i + 1,
            "rank": i + 1,
            "title": skill,
            "description": f"Learn {skill} to strengthen your profile for {company_name}.",
            "duration": f"{6 + (i * 2)} weeks",
            "category": "Technical Skills",
            "relevance": round(0.95 - (i * 0.05), 2),
            "resources": [
                {
                    "title": f"{skill} Course",
                    "provider": provider,
                    "url": f"https://www.google.com/search?q={search_slug}+course+{provider.lower()}",
                    "type": "course",
                }
            ],
            "tags": [skill],
            "prerequisites": [],
        })

    return {
        "roadmapTitle": f"{company_name} Skill Development Roadmap",
        "generatedAt": datetime.utcnow().isoformat(),
        "company": {"name": company_name, "requirements": missing_skills},
        "candidate": {"name": "Student", "skills": []},
        "recommendations": recommendations,
        "summary": f"Complete {len(missing_skills)} skills to meet {company_name} internship requirements.",
        "totalSteps": len(missing_skills),
    }


# ============================
# API Endpoints
# ============================

@app.get("/")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "InternSathi API is running", "version": "2.0.0"}


@app.get("/api/companies")
@app.get("/companies")
async def get_companies():
    """Get all companies from the database JSON file."""
    companies = _load_companies()
    if not companies:
        raise HTTPException(status_code=404, detail="No companies found in database")
    return companies


@app.post("/api/skill-gap-analysis", response_model=SkillGapAnalysis)
async def skill_gap_analysis(request: SkillGapRequest):
    """
    Dynamically compute skill gap between user skills and company requirements.
    Nothing is hardcoded — everything comes from the request body.
    """
    if not request.company_requirements:
        # If no requirements provided, try to look them up from the company name
        if request.company_name:
            companies = _load_companies()
            company = next(
                (c for c in companies if c.get("company_name", "").lower() == request.company_name.lower()),
                None,
            )
            if company:
                request.company_requirements = company.get("internship_requirements", [])

    if not request.company_requirements:
        raise HTTPException(
            status_code=400, detail="company_requirements is required (or provide a valid company_name)"
        )

    analysis = perform_dynamic_skill_gap_analysis(request.user_skills, request.company_requirements)
    return analysis


@app.post("/api/generate-roadmap")
async def generate_roadmap(request: RoadmapRequest):
    """Generate an AI-powered learning roadmap for missing skills."""
    if not request.missing_skills:
        raise HTTPException(status_code=400, detail="missing_skills list is required")

    roadmap = _generate_roadmap_with_gemini(
        missing_skills=request.missing_skills,
        company_name=request.company_name,
        user_skills=request.user_skills,
    )
    return roadmap


@app.post("/generate-personalized-resume")
async def generate_personalized_resume(request: dict):
    """Generate a personalized resume using the actual resume builder algorithms"""
    try:
        logger.info("Generating personalized resume with professional algorithms")

        parsed_resume_data = request.get("parsed_resume_data")
        company_name = request.get("company_name", "")
        job_description = request.get("job_description")

        if not parsed_resume_data:
            raise HTTPException(status_code=400, detail="Parsed resume data is required")

        # If no company name provided, use a generic one
        if not company_name:
            company_name = "Target Company"

        resume_service = ProfessionalResumeService()

        result = resume_service.generate_personalized_resume(
            parsed_resume_data=parsed_resume_data,
            company_name=company_name,
            job_description=job_description,
        )

        return result

    except Exception as e:
        logger.error(f"Error generating personalized resume: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate resume: {str(e)}")


@app.get("/download-resume/{filename}")
async def download_resume(filename: str):
    """Download generated resume PDF"""
    try:
        file_path = BASE_DIR / filename
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="Resume file not found")

        return FileResponse(
            path=str(file_path), filename=filename, media_type="application/pdf"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading resume: {e}")
        raise HTTPException(status_code=500, detail="Failed to download resume")


@app.post("/parse-resume", response_model=ParsedResume)
async def parse_resume(file: UploadFile = File(...)):
    """Parse uploaded resume and extract structured information with skill gap analysis"""
    try:
        logger.info(f"Processing resume: {file.filename}")

        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(
            delete=False, suffix=Path(file.filename).suffix
        ) as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name

        try:
            # Parse resume
            parsed_data = resume_parser.parse_file(tmp_file_path)

            # Extract skills with comprehensive analysis
            skills = skill_extractor.extract_skills(parsed_data["text"])

            # Extract skill names for gap analysis
            user_skill_names = [s["skill"] for s in skills if isinstance(s, dict) and "skill" in s]

            # Perform skill gap analysis against ALL company requirements from the database
            companies = _load_companies()
            all_requirements = set()
            for company in companies:
                for req in company.get("internship_requirements", []):
                    all_requirements.add(req)

            skill_analysis = perform_dynamic_skill_gap_analysis(
                user_skill_names, list(all_requirements)
            )

            # Extract other entities
            experience = resume_parser.extract_experience(parsed_data["text"])
            education = resume_parser.extract_education(parsed_data["text"])
            certifications = resume_parser.extract_certifications(parsed_data["text"])

            # Generate enhanced summary with skill analysis
            summary = {
                "total_skills": len(skills),
                "years_experience": resume_parser.calculate_experience_years(experience),
                "education_level": education[0]["level"] if education else "Not specified",
                "certification_count": len(certifications),
                "skill_analysis": skill_analysis.dict(),
            }

            parsed_resume = ParsedResume(
                id=f"resume_{hash(file.filename)}",
                name=_extract_name_from_text(parsed_data["text"]),
                email=_extract_email_from_text(parsed_data["text"]),
                phone=_extract_phone_from_text(parsed_data["text"]),
                skills=skills,
                experience=experience,
                education=education,
                certifications=certifications,
                summary=summary,
            )

            logger.info(
                f"Resume parsed successfully. Found {len(skills)} skills, "
                f"{len(skill_analysis.missing_skills)} missing skills identified"
            )

            return parsed_resume

        finally:
            os.unlink(tmp_file_path)

    except Exception as e:
        logger.error(f"Error parsing resume: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to parse resume: {str(e)}")


@app.post("/build-resume", response_model=ResumeBuilderResponse)
async def build_resume(request: ResumeBuilderRequest):
    """Build a customized resume using AI algorithms"""
    try:
        logger.info("Starting resume building process...")

        result = await resume_builder.build_complete_resume(
            github_url=request.github_url,
            personal_info=request.personal_info,
            job_description=request.job_description,
            template_name=request.template_name,
        )

        if result["success"] and "skill_analysis" in result:
            skill_analysis = SkillGapAnalysis(**result["skill_analysis"])
            result["skill_analysis"] = skill_analysis

        return ResumeBuilderResponse(**result)

    except Exception as e:
        logger.error(f"Error building resume: {e}")
        return ResumeBuilderResponse(success=False, error=str(e))


# --- Helper functions for text extraction ---

# Heading lines that sit above the candidate's actual name on many templates.
_DOCUMENT_BANNERS = {
    "resume",
    "cv",
    "curriculum vitae",
    "profile",
    "biodata",
    "bio data",
    "personal details",
    "personal information",
    "contact",
    "contact details",
}


def _extract_name_from_text(text: str) -> str:
    """Extract the candidate's name from resume text.

    Skips document banner lines ('RESUME', 'Curriculum Vitae', 'PROFILE'),
    which were previously returned as the candidate's name whenever they
    were longer than three characters.
    """
    lines = text.strip().split("\n")
    for line in lines[:8]:
        line = line.strip()
        if not line or len(line) <= 3:
            continue
        if line.lower().strip(" :-_*#") in _DOCUMENT_BANNERS:
            continue
        if len(line.split()) <= 4:
            return line
    return "Unknown"


def _extract_email_from_text(text: str) -> str:
    """Extract email from resume text"""
    import re
    email_pattern = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"
    matches = re.findall(email_pattern, text)
    return matches[0] if matches else ""


# A run that starts with '+', '(' or a digit and holds enough digits to be a
# phone number. The previous pattern wrapped the country code in the only
# capturing group, so re.findall returned just that group and the subscriber
# digits were thrown away -- '+91 9876543210' came back as '+91 '.
_PHONE_CANDIDATE = re.compile(r"[+(\d][\d\s().\-]{7,}\d")


def _extract_phone_from_text(text: str) -> str:
    """Extract the most plausible phone number from resume text.

    Returns the candidate carrying the most digits, requiring between 10 and
    15 of them so that year ranges such as '2022 - 2024' are not mistaken
    for phone numbers.
    """
    best = ""
    best_digits = 0
    for match in _PHONE_CANDIDATE.finditer(text):
        candidate = match.group(0).strip(" .-")
        digit_count = sum(c.isdigit() for c in candidate)
        if 10 <= digit_count <= 15 and digit_count > best_digits:
            best, best_digits = candidate, digit_count
    return best


if __name__ == "__main__":
    logger.info(f"Starting InternSathi API server on port {API_PORT}...")
    uvicorn.run("api_main:app", host="0.0.0.0", port=API_PORT, reload=True)
