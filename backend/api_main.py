#!/usr/bin/env python3
"""
FastAPI Main Application - Comprehensive API for InternSathi
Handles resume parsing, skill analysis, resume building, and internship recommendations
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
from pathlib import Path
import uvicorn
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Import our services
from resume_parser import ResumeParser
from skill_extractor import SkillExtractor
from resume_builder_service import ResumeBuilderService
from professional_resume_service import ProfessionalResumeService

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="InternSathi API",
    description="Comprehensive API for internship recommendations, resume building, and skill analysis",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
resume_parser = ResumeParser()
skill_extractor = SkillExtractor()
resume_builder = ResumeBuilderService()

# Pydantic models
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

class SkillGapAnalysis(BaseModel):
    found_skills: List[str]
    missing_skills: List[str]
    total_user_skills: int
    skill_match_percentage: float
    recommendations: List[str]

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

# Define required skills for different domains
SKILL_REQUIREMENTS = {
    "software_engineering": [
        "python", "java", "javascript", "data structures", "algorithms", 
        "object oriented programming", "oops", "database management", "sql",
        "version control", "git", "software testing", "debugging"
    ],
    "machine_learning": [
        "machine learning", "deep learning", "python", "tensorflow", "pytorch",
        "scikit-learn", "pandas", "numpy", "statistics", "linear algebra",
        "data preprocessing", "model evaluation", "neural networks"
    ],
    "data_science": [
        "python", "r", "sql", "statistics", "machine learning", "data visualization",
        "pandas", "numpy", "matplotlib", "seaborn", "jupyter", "data cleaning"
    ],
    "web_development": [
        "html", "css", "javascript", "react", "angular", "vue", "node.js",
        "express", "mongodb", "mysql", "rest api", "json", "responsive design"
    ],
    "cybersecurity": [
        "network security", "cryptography", "penetration testing", "vulnerability assessment",
        "incident response", "security policies", "firewall", "intrusion detection"
    ]
}

def perform_comprehensive_skill_analysis(user_skills: List[Dict[str, Any]], resume_text: str) -> SkillGapAnalysis:
    """
    Perform comprehensive skill gap analysis including specific missing skills
    """
    try:
        # Extract user skill names
        user_skill_names = set()
        for skill in user_skills:
            user_skill_names.add(skill['skill'].lower())
        
        # Define comprehensive skill requirements (including user-specified ones)
        all_required_skills = set()
        
        # Add domain-specific skills
        for domain_skills in SKILL_REQUIREMENTS.values():
            all_required_skills.update([skill.lower() for skill in domain_skills])
        
        # Add specific skills mentioned by user
        specific_missing_skills = [
            "prolog programming", "prolog", 
            "deep learning", "machine learning", "artificial intelligence",
            "object oriented programming", "oops", "oop",
            "data structures", "algorithms",
            "computer vision", "natural language processing", "nlp",
            "neural networks", "tensorflow", "pytorch", "keras",
            "database design", "system design", "software architecture",
            "cloud computing", "aws", "azure", "docker", "kubernetes",
            "web development", "react", "angular", "vue.js", "node.js",
            "mobile development", "android", "ios", "flutter", "react native",
            "cybersecurity", "blockchain", "devops", "ci/cd"
        ]
        
        all_required_skills.update([skill.lower() for skill in specific_missing_skills])
        
        # Find missing and found skills
        found_skills = []
        missing_skills = []
        
        for required_skill in all_required_skills:
            found = False
            
            # Check if user has this skill (direct match or partial match)
            for user_skill in user_skill_names:
                if (required_skill in user_skill or user_skill in required_skill or 
                    _skills_are_similar(required_skill, user_skill)):
                    found_skills.append(required_skill)
                    found = True
                    break
            
            if not found:
                missing_skills.append(required_skill)
        
        # Prioritize the most important missing skills
        priority_missing = []
        high_priority_skills = [
            "prolog programming", "deep learning", "object oriented programming",
            "data structures", "algorithms", "machine learning", "python",
            "java", "javascript", "sql", "git", "html", "css"
        ]
        
        # Add high priority missing skills first
        for skill in high_priority_skills:
            if skill in missing_skills:
                priority_missing.append(skill)
        
        # Add other missing skills
        for skill in missing_skills:
            if skill not in priority_missing:
                priority_missing.append(skill)
        
        # Calculate skill match percentage
        total_skills = len(all_required_skills)
        match_percentage = (len(found_skills) / total_skills * 100) if total_skills > 0 else 0
        
        # Generate recommendations
        recommendations = _generate_skill_recommendations(priority_missing[:10])
        
        logger.info(f"Skill Analysis Complete: {len(found_skills)} found, {len(priority_missing)} missing")
        
        return SkillGapAnalysis(
            found_skills=found_skills[:20],  # Top 20 found skills
            missing_skills=priority_missing[:15],  # Top 15 missing skills with priority to user-specified ones
            total_user_skills=len(user_skill_names),
            skill_match_percentage=round(match_percentage, 1),
            recommendations=recommendations
        )
        
    except Exception as e:
        logger.error(f"Error in skill analysis: {e}")
        # Return default analysis with user-specified missing skills
        return SkillGapAnalysis(
            found_skills=[],
            missing_skills=["prolog programming", "deep learning", "object oriented programming", "data structures", "algorithms"],
            total_user_skills=0,
            skill_match_percentage=0.0,
            recommendations=[
                "Consider learning Prolog programming for logical reasoning",
                "Study deep learning fundamentals with TensorFlow or PyTorch",
                "Master object-oriented programming principles",
                "Practice data structures and algorithms",
                "Build projects to demonstrate these skills"
            ]
        )

def _skills_are_similar(skill1: str, skill2: str) -> bool:
    """Check if two skills are similar (e.g., 'ml' and 'machine learning')"""
    # Common skill synonyms
    synonyms = {
        'ml': 'machine learning',
        'ai': 'artificial intelligence',
        'js': 'javascript',
        'ts': 'typescript',
        'py': 'python',
        'oop': 'object oriented programming',
        'oops': 'object oriented programming',
        'ds': 'data structures',
        'algo': 'algorithms',
        'db': 'database',
        'fe': 'frontend',
        'be': 'backend'
    }
    
    skill1_normalized = synonyms.get(skill1, skill1)
    skill2_normalized = synonyms.get(skill2, skill2)
    
    return (skill1_normalized in skill2_normalized or 
            skill2_normalized in skill1_normalized or
            skill1_normalized == skill2_normalized)

def _generate_skill_recommendations(missing_skills: List[str]) -> List[str]:
    """Generate learning recommendations for missing skills"""
    recommendations = []
    
    skill_recommendations = {
        "prolog programming": "Learn Prolog for logical programming and AI applications through online courses or university resources",
        "deep learning": "Start with TensorFlow or PyTorch tutorials, and practice with datasets from Kaggle",
        "object oriented programming": "Practice OOP concepts with Java or Python, focusing on classes, inheritance, and polymorphism",
        "data structures": "Study fundamental data structures (arrays, linked lists, trees, graphs) and practice on coding platforms",
        "algorithms": "Learn sorting, searching, and optimization algorithms through LeetCode and algorithm courses",
        "machine learning": "Complete online ML courses and work on end-to-end projects with real datasets",
        "python": "Build projects using Python, focusing on libraries like pandas, numpy, and frameworks like Django/Flask",
        "javascript": "Create interactive web applications and learn modern JS frameworks like React or Vue",
        "sql": "Practice database queries and design using MySQL or PostgreSQL with real datasets"
    }
    
    for skill in missing_skills[:5]:  # Top 5 recommendations
        if skill in skill_recommendations:
            recommendations.append(skill_recommendations[skill])
        else:
            recommendations.append(f"Develop {skill} skills through online courses and practical projects")
    
    return recommendations

# API Endpoints

@app.get("/")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "InternSathi API is running"}

@app.get("/companies")
async def get_companies():
    """Get all companies from database"""
    try:
        companies_file = Path("database/companies.json")
        if companies_file.exists():
            with open(companies_file, 'r') as f:
                data = json.load(f)
                # Return the data directly if it's an array, otherwise look for companies key
                if isinstance(data, list):
                    return data
                return data.get("companies", [])
        else:
            # Return default companies if file doesn't exist
            return [
                {
                    "id": 1,
                    "name": "Government of India",
                    "is_google": True,
                    "internship_requirements": [
                        "python", "machine learning", "data analysis", "sql",
                        "data structures", "algorithms", "object oriented programming"
                    ]
                }
            ]
    except Exception as e:
        logger.error(f"Error fetching companies: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch companies")

@app.post("/generate-personalized-resume")
async def generate_personalized_resume(request: dict):
    """Generate a personalized resume using the actual resume builder algorithms"""
    try:
        logger.info("Generating personalized resume with professional algorithms")
        
        # Extract data from request
        parsed_resume_data = request.get("parsed_resume_data")
        company_name = request.get("company_name", "Google India")
        job_description = request.get("job_description")
        
        if not parsed_resume_data:
            raise HTTPException(status_code=400, detail="Parsed resume data is required")
        
        # Initialize the professional resume service
        resume_service = ProfessionalResumeService()
        
        # Generate the personalized resume
        result = resume_service.generate_personalized_resume(
            parsed_resume_data=parsed_resume_data,
            company_name=company_name,
            job_description=job_description
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Error generating personalized resume: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate resume: {str(e)}")

@app.get("/download-resume/{filename}")
async def download_resume(filename: str):
    """Download generated resume PDF"""
    try:
        file_path = Path(__file__).parent / filename
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="Resume file not found")
        
        return FileResponse(
            path=str(file_path),
            filename=filename,
            media_type='application/pdf'
        )
    except Exception as e:
        logger.error(f"Error downloading resume: {e}")
        raise HTTPException(status_code=500, detail="Failed to download resume")

@app.post("/parse-resume", response_model=ParsedResume)
async def parse_resume(file: UploadFile = File(...)):
    """Parse uploaded resume and extract structured information with skill gap analysis"""
    try:
        logger.info(f"Processing resume: {file.filename}")
        
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name
        
        try:
            # Parse resume
            parsed_data = resume_parser.parse_file(tmp_file_path)
            
            # Extract skills with comprehensive analysis
            skills = skill_extractor.extract_skills(parsed_data['text'])
            
            # Perform comprehensive skill gap analysis
            skill_analysis = perform_comprehensive_skill_analysis(skills, parsed_data['text'])
            
            # Extract other entities
            experience = resume_parser.extract_experience(parsed_data['text'])
            education = resume_parser.extract_education(parsed_data['text'])
            certifications = resume_parser.extract_certifications(parsed_data['text'])
            
            # Generate enhanced summary with skill analysis
            summary = {
                "total_skills": len(skills),
                "years_experience": resume_parser.calculate_experience_years(experience),
                "education_level": education[0]['level'] if education else "Not specified",
                "certification_count": len(certifications),
                "skill_analysis": skill_analysis.dict()  # Include skill gap analysis
            }
            
            # Create parsed resume response
            parsed_resume = ParsedResume(
                id=f"resume_{hash(file.filename)}",
                name=_extract_name_from_text(parsed_data['text']),
                email=_extract_email_from_text(parsed_data['text']),
                phone=_extract_phone_from_text(parsed_data['text']),
                skills=skills,
                experience=experience,
                education=education,
                certifications=certifications,
                summary=summary
            )
            
            logger.info(f"Resume parsed successfully. Found {len(skills)} skills, {len(skill_analysis.missing_skills)} missing skills identified")
            
            return parsed_resume
            
        finally:
            # Clean up temporary file
            os.unlink(tmp_file_path)
        
    except Exception as e:
        logger.error(f"Error parsing resume: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to parse resume: {str(e)}")

@app.post("/build-resume", response_model=ResumeBuilderResponse)
async def build_resume(request: ResumeBuilderRequest):
    """Build a customized resume using AI algorithms"""
    try:
        logger.info("Starting resume building process...")
        
        # Use the resume builder service
        result = await resume_builder.build_complete_resume(
            github_url=request.github_url,
            personal_info=request.personal_info,
            job_description=request.job_description,
            template_name=request.template_name
        )
        
        # Convert skill analysis to Pydantic model if successful
        if result["success"] and "skill_analysis" in result:
            skill_analysis = SkillGapAnalysis(**result["skill_analysis"])
            result["skill_analysis"] = skill_analysis
        
        return ResumeBuilderResponse(**result)
        
    except Exception as e:
        logger.error(f"Error building resume: {e}")
        return ResumeBuilderResponse(
            success=False,
            error=str(e),
            skill_analysis=SkillGapAnalysis(
                found_skills=[],
                missing_skills=["prolog programming", "deep learning", "object oriented programming"],
                total_user_skills=0,
                skill_match_percentage=0.0,
                recommendations=["Focus on learning the missing skills identified"]
            )
        )

@app.get("/download-resume/{file_path}")
async def download_resume(file_path: str):
    """Download generated resume PDF"""
    try:
        if os.path.exists(file_path):
            return FileResponse(
                path=file_path,
                media_type='application/pdf',
                filename=os.path.basename(file_path)
            )
        else:
            raise HTTPException(status_code=404, detail="Resume file not found")
    except Exception as e:
        logger.error(f"Error downloading resume: {e}")
        raise HTTPException(status_code=500, detail="Failed to download resume")

# Helper functions for text extraction
def _extract_name_from_text(text: str) -> str:
    """Extract name from resume text"""
    lines = text.strip().split('\n')
    for line in lines[:5]:  # Check first 5 lines
        line = line.strip()
        if line and len(line.split()) <= 4 and len(line) > 3:
            # Simple heuristic: name is usually in the first few lines
            return line
    return "Unknown"

def _extract_email_from_text(text: str) -> str:
    """Extract email from resume text"""
    import re
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    matches = re.findall(email_pattern, text)
    return matches[0] if matches else ""

def _extract_phone_from_text(text: str) -> str:
    """Extract phone from resume text"""
    import re
    phone_pattern = r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
    matches = re.findall(phone_pattern, text)
    return ''.join(matches[0]) if matches else ""

if __name__ == "__main__":
    logger.info("Starting InternSathi API server...")
    uvicorn.run("api_main:app", host="0.0.0.0", port=8000, reload=True)

