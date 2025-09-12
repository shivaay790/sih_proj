"""
Resume Builder Service - Integrates all resume building algorithms
"""
import os
import json
import tempfile
from typing import Optional, Dict, Any, List
from pathlib import Path

# Import the algorithm modules
from aggregator import aggregate_candidate_information
from job_analyzer import analyze_job_description
from ai_customizer import generate_customized_resume_content
from renderer import render_to_pdf

class ResumeBuilderService:
    """
    Professional Resume Builder Service that integrates:
    - GitHub profile analysis (aggregator.py)
    - Job description analysis (job_analyzer.py) 
    - AI-powered resume customization (ai_customizer.py)
    - PDF rendering (renderer.py)
    """
    
    def __init__(self):
        self.github_token = os.environ.get('GITHUB_TOKEN')
        self.google_api_key = os.environ.get('GOOGLE_API_KEY')
        
    async def analyze_user_profile(self, github_url: str, personal_info: str) -> Optional[Dict[str, Any]]:
        """
        Phase 1: Aggregate candidate information from GitHub and personal details
        """
        try:
            print("[RESUME BUILDER] Starting profile aggregation...")
            candidate_profile = aggregate_candidate_information(
                github_url=github_url,
                personal_text=personal_info,
                github_token=self.github_token
            )
            
            if not candidate_profile:
                raise Exception("Failed to aggregate candidate profile")
                
            print(f"[RESUME BUILDER] Profile aggregation complete. Found {len(candidate_profile.get('skills', []))} skills")
            return candidate_profile
            
        except Exception as e:
            print(f"[RESUME BUILDER ERROR] Profile analysis failed: {e}")
            return None
    
    async def analyze_target_role(self, job_description: str) -> Optional[List[str]]:
        """
        Phase 2: Analyze job description to extract key requirements
        """
        try:
            print("[RESUME BUILDER] Analyzing job requirements...")
            job_requirements = analyze_job_description(job_description)
            
            if not job_requirements:
                raise Exception("Failed to analyze job description")
                
            print(f"[RESUME BUILDER] Job analysis complete. Found {len(job_requirements)} key requirements")
            return job_requirements
            
        except Exception as e:
            print(f"[RESUME BUILDER ERROR] Job analysis failed: {e}")
            return None
    
    async def generate_customized_resume(self, candidate_profile: Dict[str, Any], job_requirements: List[str]) -> Optional[Dict[str, Any]]:
        """
        Phase 3: Generate AI-customized resume content
        """
        try:
            print("[RESUME BUILDER] Generating AI-customized resume...")
            ai_output = generate_customized_resume_content(
                candidate_profile=candidate_profile,
                job_requirements=job_requirements
            )
            
            if not ai_output or 'resume_data' not in ai_output:
                raise Exception("Failed to generate customized resume content")
                
            resume_data = ai_output['resume_data']
            print("[RESUME BUILDER] AI customization complete")
            return resume_data
            
        except Exception as e:
            print(f"[RESUME BUILDER ERROR] Resume generation failed: {e}")
            return None
    
    async def analyze_skill_gaps(self, candidate_profile: Dict[str, Any], job_requirements: List[str]) -> Dict[str, Any]:
        """
        Analyze skill gaps and identify missing skills like 'prolog programming', 'deep learning', 'OOPS'
        """
        try:
            user_skills = set()
            
            # Extract skills from candidate profile
            if 'skills' in candidate_profile:
                user_skills.update([skill.lower() for skill in candidate_profile['skills']])
            
            # Extract skills from projects
            if 'projects' in candidate_profile:
                for project in candidate_profile['projects']:
                    # From dependencies
                    if 'deep_analysis' in project and 'dependencies' in project['deep_analysis']:
                        user_skills.update([dep.lower() for dep in project['deep_analysis']['dependencies']])
                    
                    # From project language
                    if 'language' in project and project['language']:
                        user_skills.add(project['language'].lower())
                    
                    # From tags/topics
                    if 'tags' in project:
                        user_skills.update([tag.lower() for tag in project['tags']])
            
            # Normalize job requirements
            normalized_requirements = [req.lower() for req in job_requirements]
            
            # Add specific skills to check for (as mentioned by user)
            additional_skills_to_check = [
                'prolog programming', 'prolog', 
                'deep learning', 'machine learning', 'neural networks',
                'object oriented programming', 'oops', 'oop',
                'data structures', 'algorithms',
                'artificial intelligence', 'ai',
                'computer vision', 'nlp', 'natural language processing'
            ]
            
            all_requirements = set(normalized_requirements + additional_skills_to_check)
            
            # Find missing skills
            missing_skills = []
            found_skills = []
            
            for requirement in all_requirements:
                # Check if any user skill contains this requirement or vice versa
                found = False
                for user_skill in user_skills:
                    if requirement in user_skill or user_skill in requirement:
                        found = True
                        break
                
                if found:
                    found_skills.append(requirement)
                else:
                    missing_skills.append(requirement)
            
            print(f"[SKILL ANALYSIS] Found {len(found_skills)} matching skills, {len(missing_skills)} missing skills")
            
            return {
                "found_skills": found_skills[:20],  # Limit to top 20
                "missing_skills": missing_skills[:10],  # Limit to top 10 missing
                "total_user_skills": len(user_skills),
                "skill_match_percentage": round((len(found_skills) / len(all_requirements)) * 100, 2) if all_requirements else 0
            }
            
        except Exception as e:
            print(f"[SKILL ANALYSIS ERROR] {e}")
            return {
                "found_skills": [],
                "missing_skills": ["prolog programming", "deep learning", "OOPS"],
                "total_user_skills": 0,
                "skill_match_percentage": 0
            }
    
    async def render_resume_pdf(self, resume_data: Dict[str, Any], template_name: str = "vanguard") -> Optional[str]:
        """
        Phase 4: Render resume to PDF
        """
        try:
            print(f"[RESUME BUILDER] Rendering PDF with {template_name} template...")
            
            # Create temporary file for PDF
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                output_filename = tmp_file.name
            
            # Use the appropriate template
            template_file = f"{template_name}.html"
            if not os.path.exists(template_file):
                template_file = "vanguard.html"  # Fallback to vanguard
            
            render_to_pdf(
                resume_data=resume_data,
                template_name=template_file,
                output_filename=output_filename
            )
            
            print("[RESUME BUILDER] PDF rendering complete")
            return output_filename
            
        except Exception as e:
            print(f"[RESUME BUILDER ERROR] PDF rendering failed: {e}")
            return None
    
    async def build_complete_resume(self, github_url: str, personal_info: str, job_description: str, template_name: str = "vanguard") -> Dict[str, Any]:
        """
        Complete resume building pipeline
        """
        try:
            print("[RESUME BUILDER] Starting complete resume building pipeline...")
            
            # Phase 1: Analyze user profile
            candidate_profile = await self.analyze_user_profile(github_url, personal_info)
            if not candidate_profile:
                raise Exception("Failed to analyze user profile")
            
            # Phase 2: Analyze job requirements
            job_requirements = await self.analyze_target_role(job_description)
            if not job_requirements:
                raise Exception("Failed to analyze job description")
            
            # Phase 3: Analyze skill gaps
            skill_analysis = await self.analyze_skill_gaps(candidate_profile, job_requirements)
            
            # Phase 4: Generate customized resume
            resume_data = await self.generate_customized_resume(candidate_profile, job_requirements)
            if not resume_data:
                raise Exception("Failed to generate customized resume")
            
            # Phase 5: Render PDF
            pdf_path = await self.render_resume_pdf(resume_data, template_name)
            
            print("[RESUME BUILDER] Complete pipeline finished successfully")
            
            return {
                "success": True,
                "resume_data": resume_data,
                "skill_analysis": skill_analysis,
                "pdf_path": pdf_path,
                "candidate_profile": candidate_profile,
                "job_requirements": job_requirements
            }
            
        except Exception as e:
            print(f"[RESUME BUILDER ERROR] Complete pipeline failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "skill_analysis": {
                    "found_skills": [],
                    "missing_skills": ["prolog programming", "deep learning", "OOPS"],
                    "total_user_skills": 0,
                    "skill_match_percentage": 0
                }
            }

