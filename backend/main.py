from fastapi import FastAPI, HTTPException, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import uvicorn
import os
import tempfile
import json
from pathlib import Path

from resume_parser import ResumeParser
from skill_extractor import SkillExtractor
from gap_analyzer import GapAnalyzer

# Import scraper components
from simple_scraper import generate_roadmap

# Import integrated recommender for advanced web scraping
from integrated_recommender import IntegratedRecommender
from question_generator import question_generator

app = FastAPI(title="Recommendation System API")

# Enable CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize resume parser components
resume_parser = ResumeParser()
skill_extractor = SkillExtractor()
gap_analyzer = GapAnalyzer()

# Initialize integrated recommender for advanced web scraping
internship_recommender = IntegratedRecommender()

# Data models
class Company(BaseModel):
    id: int
    name: str
    is_google: bool = False

class TestQuestion(BaseModel):
    id: int
    question: str
    options: List[str]
    correct_answer: int

class TestSubmission(BaseModel):
    answers: List[int]

class SkillGap(BaseModel):
    skill: str
    course_title: str
    platform: str
    duration: str
    link: str

class RoadmapResponse(BaseModel):
    missing_skills: List[SkillGap]
    summary: str

# Resume parser models
class JobRequirements(BaseModel):
    title: str
    required_skills: List[str]
    preferred_skills: List[str]
    experience_years: int
    education_level: str
    certifications: List[str]

class ParsedResume(BaseModel):
    text: str
    skills: List[Dict[str, Any]]
    experience: List[Dict[str, Any]]
    education: List[Dict[str, Any]]
    certifications: List[Dict[str, Any]]
    summary: Dict[str, Any]

class GapAnalysis(BaseModel):
    missing_skills: List[str]
    skill_gaps: List[Dict[str, Any]]
    experience_gap: Dict[str, Any]
    education_gap: Dict[str, Any]
    missing_certifications: List[str]
    recommendations: List[str]
    match_score: float

# Load companies from database
def load_companies():
    """Load companies from database JSON file"""
    try:
        # Get the absolute path to the database directory
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(current_dir)
        database_dir = os.path.join(project_root, "database")
        companies_path = os.path.join(database_dir, "companies.json")
        
        with open(companies_path, 'r', encoding='utf-8') as f:
            companies_data = json.load(f)
        # Convert to the format expected by the frontend
        companies = []
        for company in companies_data:
            companies.append({
                "id": company["id"],
                "name": company["company_name"],
                "is_google": company["company_name"] == "Google"
            })
        return companies
    except FileNotFoundError:
        print("❌ Companies database not found, using fallback data")
        return [
            {"id": 1, "name": "Google", "is_google": True},
            {"id": 2, "name": "Microsoft", "is_google": False},
            {"id": 3, "name": "Amazon", "is_google": False},
            {"id": 4, "name": "Apple", "is_google": False},
            {"id": 5, "name": "Meta", "is_google": False},
            {"id": 6, "name": "Netflix", "is_google": False},
            {"id": 7, "name": "Tesla", "is_google": False},
            {"id": 8, "name": "Uber", "is_google": False},
            {"id": 9, "name": "Airbnb", "is_google": False},
            {"id": 10, "name": "Spotify", "is_google": False},
            {"id": 11, "name": "Twitter", "is_google": False},
        ]

COMPANIES = load_companies()

# Hardcoded test questions removed - now using dynamic question generation

# Google required skills (loaded from database)
def get_google_required_skills():
    """Get Google's required skills from database"""
    try:
        # Get the absolute path to the database directory
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(current_dir)
        database_dir = os.path.join(project_root, "database")
        companies_path = os.path.join(database_dir, "companies.json")
        
        with open(companies_path, 'r', encoding='utf-8') as f:
            companies_data = json.load(f)
        google_company = next((c for c in companies_data if c["company_name"] == "Google"), None)
        if google_company:
            return google_company["internship_requirements"]
    except FileNotFoundError:
        pass
    # Fallback to hardcoded skills
    return ["Python", "Scikit-learn ML", "Deep Learning", "Prolog Programming", "OOPS"]

GOOGLE_REQUIRED_SKILLS = get_google_required_skills()

# User skills are now extracted from parsed resume - no hardcoded values

# Roadmap data is now generated dynamically through web scraping - no hardcoded values

@app.get("/")
async def root():
    return {"message": "Recommendation System API is running"}

@app.get("/companies", response_model=List[Company])
async def get_companies():
    """Get all companies"""
    return COMPANIES

@app.post("/test-questions")
async def get_test_questions(request: dict):
    """Generate dynamic test questions based on missing skills and company"""
    try:
        missing_skills = request.get('missing_skills', [])
        company_name = request.get('company_name', 'Company')
        
        if not missing_skills:
            raise HTTPException(status_code=400, detail="Missing skills are required")
        
        print(f"🎯 Generating dynamic test questions for skills: {missing_skills}")
        print(f"🏢 Company: {company_name}")
        
        # Generate questions using Gemini
        questions = question_generator.generate_mcq_questions(missing_skills, company_name)
        
        if not questions:
            raise HTTPException(status_code=500, detail="Failed to generate questions")
        
        # Convert to the format expected by the frontend
        formatted_questions = []
        for i, q in enumerate(questions):
            formatted_questions.append({
                "id": i + 1,
                "question": q.get('question', ''),
                "options": [
                    q.get('options', {}).get('A', ''),
                    q.get('options', {}).get('B', ''),
                    q.get('options', {}).get('C', ''),
                    q.get('options', {}).get('D', '')
                ],
                "correct_answer": ['A', 'B', 'C', 'D'].index(q.get('correct_answer', 'A')),
                "skill": q.get('skill', ''),
                "difficulty": q.get('difficulty', ''),
                "explanation": q.get('explanation', '')
            })
        
        return formatted_questions
        
    except Exception as e:
        print(f"❌ Error generating test questions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/submit-test")
async def submit_test(test_submission: TestSubmission, parsed_resume: Optional[ParsedResume] = None):
    """Submit test answers and get roadmap"""
    # Use parsed resume skills if available, otherwise return error
    if parsed_resume:
        user_skills = [skill['skill'] for skill in parsed_resume.skills]
    else:
        raise HTTPException(status_code=400, detail="Parsed resume data is required")
    
    # Find missing skills
    missing_skills_list = []
    for skill in GOOGLE_REQUIRED_SKILLS:
        if skill not in user_skills:
            missing_skills_list.append(skill)
    
    if not missing_skills_list:
        return RoadmapResponse(missing_skills=[], summary="You have all the required skills!")
    
    # Generate basic roadmap response (can be enhanced with dynamic scraping later)
    missing_skills = []
    for skill in missing_skills_list:
        missing_skills.append(SkillGap(
            skill=skill,
            course_title=f"Course for {skill}",
            platform="Government Portal",
            duration="Varies",
            link="#"
        ))
    
    summary = f"Dynamic roadmap generated for {len(missing_skills_list)} missing skills."
    return RoadmapResponse(missing_skills=missing_skills, summary=summary)

@app.post("/skip-test")
async def skip_test(parsed_resume: Optional[ParsedResume] = None):
    """Skip test and get roadmap directly"""
    # Use parsed resume skills if available, otherwise return error
    if parsed_resume and hasattr(parsed_resume, 'skills'):
        user_skills = [skill['skill'] for skill in parsed_resume.skills]
    else:
        raise HTTPException(status_code=400, detail="Parsed resume data is required")
    
    # Find missing skills
    missing_skills_list = []
    for skill in GOOGLE_REQUIRED_SKILLS:
        if skill not in user_skills:
            missing_skills_list.append(skill)
    
    if not missing_skills_list:
        return RoadmapResponse(missing_skills=[], summary="You have all the required skills!")
    
    # Generate basic roadmap response (can be enhanced with dynamic scraping later)
    missing_skills = []
    for skill in missing_skills_list:
        missing_skills.append(SkillGap(
            skill=skill,
            course_title=f"Course for {skill}",
            platform="Government Portal",
            duration="Varies",
            link="#"
        ))
    
    summary = f"Dynamic roadmap generated for {len(missing_skills_list)} missing skills."
    return RoadmapResponse(missing_skills=missing_skills, summary=summary)

@app.post("/parse-resume", response_model=ParsedResume)
async def parse_resume(file: UploadFile = File(...)):
    """Parse uploaded resume and extract structured information"""
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name
        
        # Parse resume
        parsed_data = resume_parser.parse_file(tmp_file_path)
        
        # Extract skills with BERT
        skills = skill_extractor.extract_skills(parsed_data['text'])
        
        # Extract other entities
        experience = resume_parser.extract_experience(parsed_data['text'])
        education = resume_parser.extract_education(parsed_data['text'])
        certifications = resume_parser.extract_certifications(parsed_data['text'])
        
        # Generate summary
        summary = {
            "total_skills": len(skills),
            "years_experience": resume_parser.calculate_experience_years(experience),
            "education_level": education[0]['level'] if education else "Not specified",
            "certification_count": len(certifications)
        }
        
        # Clean up temp file
        os.unlink(tmp_file_path)
        
        return ParsedResume(
            text=parsed_data['text'],
            skills=skills,
            experience=experience,
            education=education,
            certifications=certifications,
            summary=summary
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error parsing resume: {str(e)}")

@app.post("/analyze-gaps", response_model=GapAnalysis)
async def analyze_gaps(
    parsed_resume: ParsedResume,
    job_requirements: JobRequirements
):
    """Analyze gaps between candidate profile and job requirements"""
    try:
        gap_analysis = gap_analyzer.analyze_gaps(
            parsed_resume=parsed_resume,
            job_requirements=job_requirements
        )
        return gap_analysis
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing gaps: {str(e)}")

@app.post("/extract-skills")
async def extract_skills_only(text: str = Form(...)):
    """Extract skills from text using BERT model"""
    try:
        skills = skill_extractor.extract_skills(text)
        return {"skills": skills}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error extracting skills: {str(e)}")

@app.get("/health")
async def health_check():
    return {"status": "healthy", "components": {
        "resume_parser": "ready",
        "skill_extractor": "ready", 
        "gap_analyzer": "ready",
        "integrated_recommender": "ready"
    }}

@app.post("/generate-roadmap")
async def generate_government_roadmap():
    """Generate government course roadmap using the scraper"""
    try:
        # Run the simple scraper to generate roadmap
        generate_roadmap()
        
        # Read the generated file
        if os.path.exists('google_roadmap.txt'):
            with open('google_roadmap.txt', 'r', encoding='utf-8') as f:
                roadmap_content = f.read()
            
            return {
                "status": "success",
                "message": "Roadmap generated successfully",
                "roadmap_content": roadmap_content,
                "file_path": "google_roadmap.txt"
            }
        else:
            raise HTTPException(status_code=500, detail="Roadmap file not generated")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating roadmap: {str(e)}")

@app.get("/roadmap-file")
async def get_roadmap_file():
    """Get the generated roadmap file content"""
    try:
        if os.path.exists('google_roadmap.txt'):
            with open('google_roadmap.txt', 'r', encoding='utf-8') as f:
                roadmap_content = f.read()
            
            return {
                "status": "success",
                "roadmap_content": roadmap_content
            }
        else:
            raise HTTPException(status_code=404, detail="Roadmap file not found")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading roadmap file: {str(e)}")

# Internship Recommendation Endpoints
@app.get("/database/companies")
async def get_companies():
    """Get all companies from the database"""
    try:
        data = internship_recommender.load_database()
        return {"companies": data.get("companies", [])}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading companies: {str(e)}")

@app.get("/database/candidates")
async def get_candidates():
    """Get all candidates from the database"""
    try:
        data = internship_recommender.load_database()
        return {"candidates": data.get("candidates", [])}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading candidates: {str(e)}")

@app.get("/database/internships")
async def get_internships():
    """Get all internships from the database"""
    try:
        data = internship_recommender.load_database()
        return {"internships": data.get("internships", [])}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading internships: {str(e)}")

class RecommendationRequest(BaseModel):
    company_id: int
    candidate_id: Optional[int] = None
    parsed_resume: Optional[ParsedResume] = None

@app.post("/recommend-internship")
async def recommend_internship(request: RecommendationRequest):
    """Generate internship recommendation for a specific company-candidate pair or with parsed resume"""
    try:
        if request.parsed_resume:
            # Use parsed resume data instead of database candidate
            recommendation = internship_recommender.recommend_internship_with_resume(request.company_id, request.parsed_resume)
        else:
            # Use database candidate
            recommendation = internship_recommender.recommend_internship(request.company_id, request.candidate_id)
        
        return {
            "status": "success",
            "recommendation": recommendation,
            "company_id": request.company_id,
            "candidate_id": request.candidate_id,
            "used_parsed_resume": request.parsed_resume is not None
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating recommendation: {str(e)}")

@app.post("/recommend-internship-structured")
async def recommend_internship_structured(request: RecommendationRequest):
    """Generate structured internship recommendation for frontend consumption"""
    print("=" * 80)
    print("🌐 STARTING API ENDPOINT: /recommend-internship-structured")
    print("=" * 80)
    print(f"📨 Received request for company_id: {request.company_id}")
    print(f"📄 Has parsed_resume: {request.parsed_resume is not None}")
    if request.parsed_resume:
        print(f"📋 Parsed resume skills: {[skill['skill'] for skill in request.parsed_resume.skills]}")
    
    try:
        # Load database
        print("📚 Loading database...")
        data = internship_recommender.load_database()
        print(f"✅ Database loaded with {len(data.get('companies', []))} companies")
        
        # Find company
        print(f"🔍 Finding company with ID {request.company_id}...")
        company = next((c for c in data['companies'] if c['id'] == request.company_id), None)
        if not company:
            print(f"❌ Company with ID {request.company_id} not found")
            raise HTTPException(status_code=404, detail=f"Company with ID {request.company_id} not found")
        
        print(f"✅ Found company: {company['company_name']}")
        print(f"🎯 Company requirements: {company['internship_requirements']}")
        
        if request.parsed_resume:
            print("📄 Processing with parsed resume data...")
            # Use parsed resume data
            candidate_skills = [skill['skill'] for skill in request.parsed_resume.skills]
            print(f"👤 Candidate skills from resume: {candidate_skills}")
            missing_skills = internship_recommender.find_missing_skills(candidate_skills, company['internship_requirements'])
            print(f"❌ Missing skills identified: {missing_skills}")
            
            if not missing_skills:
                print("✅ Perfect match - no missing skills!")
                return {
                    "status": "success",
                    "structured_data": {
                        "company": {"name": company['company_name'], "requirements": company['internship_requirements']},
                        "candidate": {"name": "Resume Uploader", "skills": candidate_skills},
                        "missing_skills": [],
                        "steps": [],
                        "summary": "Perfect Match! No missing skills found.",
                        "total_steps": 0
                    },
                    "company_id": request.company_id,
                    "used_parsed_resume": True
                }
            
            # Find courses for missing skills
            print("📚 Finding courses for missing skills...")
            skill_courses = internship_recommender.find_courses_for_missing_skills(missing_skills)
            print(f"📖 Skill courses found: {list(skill_courses.keys())}")
            for skill, courses in skill_courses.items():
                print(f"   - {skill}: {len(courses)} courses")
            
            print("🏗️  Generating structured roadmap...")
            structured_data = internship_recommender.generate_structured_roadmap_with_resume(company, missing_skills, skill_courses)
            print(f"✅ Generated structured data with {len(structured_data.get('recommendations', []))} recommendations")
        else:
            print("👤 Processing with database candidate...")
            # Use database candidate
            candidate = next((c for c in data['candidates'] if c['id'] == request.candidate_id), None)
            if not candidate:
                print(f"❌ Candidate with ID {request.candidate_id} not found")
                raise HTTPException(status_code=404, detail=f"Candidate with ID {request.candidate_id} not found")
            
            candidate_skills = list(candidate['technical_skills'].keys())
            print(f"👤 Candidate skills from database: {candidate_skills}")
            missing_skills = internship_recommender.find_missing_skills(candidate_skills, company['internship_requirements'])
            print(f"❌ Missing skills identified: {missing_skills}")
            
            if not missing_skills:
                print("✅ Perfect match - no missing skills!")
                return {
                    "status": "success",
                    "structured_data": {
                        "company": {"name": company['company_name'], "requirements": company['internship_requirements']},
                        "candidate": {"name": candidate['name'], "skills": candidate_skills},
                        "missing_skills": [],
                        "steps": [],
                        "summary": "Perfect Match! No missing skills found.",
                        "total_steps": 0
                    },
                    "company_id": request.company_id,
                    "candidate_id": request.candidate_id,
                    "used_parsed_resume": False
                }
            
            # Find courses for missing skills
            print("📚 Finding courses for missing skills...")
            skill_courses = internship_recommender.find_courses_for_missing_skills(missing_skills)
            print("🏗️  Generating structured roadmap...")
            structured_data = internship_recommender.generate_structured_roadmap(candidate, company, missing_skills, skill_courses)
            print(f"✅ Generated structured data with {len(structured_data.get('recommendations', []))} recommendations")
        
        response_data = {
            "status": "success",
            "structured_data": structured_data,
            "company_id": request.company_id,
            "candidate_id": request.candidate_id,
            "used_parsed_resume": request.parsed_resume is not None
        }
        print(f"📤 Returning response with {len(structured_data.get('recommendations', []))} recommendations")
        print("=" * 80)
        print("✅ COMPLETED API ENDPOINT: /recommend-internship-structured")
        print("=" * 80)
        return response_data
    except Exception as e:
        print(f"❌ Error in API endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generating structured recommendation: {str(e)}")

@app.post("/analyze-skill-gaps")
async def analyze_skill_gaps(company_id: int, candidate_id: int):
    """Analyze skill gaps between candidate and company requirements"""
    try:
        data = internship_recommender.load_database()
        
        # Find company and candidate
        company = next((c for c in data['companies'] if c['id'] == company_id), None)
        candidate = next((c for c in data['candidates'] if c['id'] == candidate_id), None)
        
        if not company:
            raise HTTPException(status_code=404, detail=f"Company with ID {company_id} not found")
        
        if not candidate:
            raise HTTPException(status_code=404, detail=f"Candidate with ID {candidate_id} not found")
        
        # Extract skills
        candidate_skills = list(candidate['technical_skills'].keys())
        company_requirements = company['internship_requirements']
        
        # Find missing skills
        missing_skills = internship_recommender.find_missing_skills(candidate_skills, company_requirements)
        
        return {
            "status": "success",
            "company": company['company_name'],
            "candidate": candidate['name'],
            "candidate_skills": candidate_skills,
            "company_requirements": company_requirements,
            "missing_skills": missing_skills,
            "match_percentage": round((len(company_requirements) - len(missing_skills)) / len(company_requirements) * 100, 2)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing skill gaps: {str(e)}")

@app.post("/generate-questions")
async def generate_questions(request: dict):
    """Generate MCQ questions for missing skills using Gemini"""
    try:
        missing_skills = request.get('missing_skills', [])
        company_name = request.get('company_name', 'Company')
        
        if not missing_skills:
            raise HTTPException(status_code=400, detail="Missing skills are required")
        
        print(f"🎯 Generating questions for skills: {missing_skills}")
        
        # Generate questions using Gemini
        questions = question_generator.generate_mcq_questions(missing_skills, company_name)
        
        return {
            "questions": questions,
            "total_questions": len(questions),
            "skills_covered": missing_skills
        }
        
    except Exception as e:
        print(f"❌ Error generating questions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
