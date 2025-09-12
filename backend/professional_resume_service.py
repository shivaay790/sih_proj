#!/usr/bin/env python3
"""
Professional Resume Builder Service
Integrates the actual resume builder algorithms from component design folder
"""

import os
import json
import tempfile
from pathlib import Path
from typing import Dict, Any, Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Import the actual resume builder modules
try:
    from .aggregator import aggregate_candidate_information
    from .job_analyzer import analyze_job_description  
    from .ai_customizer import generate_customized_resume_content
    from .renderer import render_to_pdf, render_to_html
except ImportError:
    # Fallback imports for direct execution
    from aggregator import aggregate_candidate_information
    from job_analyzer import analyze_job_description  
    from ai_customizer import generate_customized_resume_content
    from renderer import render_to_pdf, render_to_html

class ProfessionalResumeService:
    """
    Service that uses the actual resume builder algorithms to create personalized resumes
    """
    
    def __init__(self):
        # Force reload environment variables
        load_dotenv(override=True)
        
        self.github_token = os.environ.get('GITHUB_TOKEN')
        self.gemini_api_key = os.environ.get('GEMINI_API_KEY')
        
        # Try reading directly from .env file if not found in environment
        if not self.gemini_api_key:
            try:
                with open('.env', 'r') as f:
                    for line in f:
                        if line.startswith('GEMINI_API_KEY='):
                            self.gemini_api_key = line.split('=', 1)[1].strip()
                            break
            except:
                pass
        
        if not self.gemini_api_key:
            print("Warning: GEMINI_API_KEY not set. Resume generation may fail.")
        else:
            print(f"✅ GEMINI_API_KEY loaded: {self.gemini_api_key[:10]}...")
            
        if not self.github_token:
            print("Warning: GITHUB_TOKEN not set. GitHub analysis will be limited.")
    
    def generate_personalized_resume(self, 
                                   parsed_resume_data: Dict[str, Any], 
                                   company_name: str,
                                   job_description: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate a personalized resume using the actual resume builder algorithms
        
        Args:
            parsed_resume_data: The parsed resume from ResumeParsingModal
            company_name: Target company name (e.g., "Google India")
            job_description: Optional job description for analysis
            
        Returns:
            Dictionary containing the generated resume data and file paths
        """
        
        try:
            print(f"🎯 Generating personalized resume for {company_name}")
            print(f"📥 Input data received: {json.dumps(parsed_resume_data, indent=2)[:500]}...")
            
            # Step 1: Extract data from parsed resume (handle both formats)
            # The frontend might send 'personal_info' format OR direct fields
            if 'personal_info' in parsed_resume_data:
                personal_info = parsed_resume_data.get('personal_info', {})
                experience = parsed_resume_data.get('experience', [])
                education = parsed_resume_data.get('education', [])
                found_skills = parsed_resume_data.get('found_skills', parsed_resume_data.get('skills', []))
            else:
                # Handle direct format from backend API
                personal_info = {
                    'name': parsed_resume_data.get('name', 'Professional Candidate'),
                    'email': parsed_resume_data.get('email', 'candidate@email.com'),
                    'phone': parsed_resume_data.get('phone', '+91-0000000000'),
                    'location': 'India'  # Default location
                }
                experience = parsed_resume_data.get('experience', [])
                education = parsed_resume_data.get('education', [])
                found_skills = parsed_resume_data.get('skills', [])
            
            print(f"📊 Processing resume for: {personal_info.get('name', 'Unknown')}")
            print(f"🎯 Found {len(found_skills)} skills: {found_skills[:5]}...")
            print(f"💼 Found {len(experience)} work experiences")
            print(f"🎓 Found {len(education)} education entries")
            
            # Format personal information text using the exact structure from main.py
            personal_text = f"""
FULL NAME: {personal_info.get('name', 'Professional Candidate')}
CONTACT: {personal_info.get('phone', '+91-0000000000')} | {personal_info.get('email', 'candidate@email.com')}

LINKS:
- LinkedIn: {personal_info.get('linkedin', 'https://linkedin.com/in/candidate')}
- GitHub: {personal_info.get('github', 'https://github.com/candidate')}

EDUCATION:"""
            
            if education:
                for edu in education:
                    degree = edu.get('degree', edu.get('qualification', 'Degree'))
                    institution = edu.get('institution', edu.get('university', 'Institution'))
                    year = edu.get('year', edu.get('graduation_year', '2024'))
                    gpa = edu.get('gpa', edu.get('score', ''))
                    gpa_text = f", Score: {gpa}" if gpa else ""
                    personal_text += f"\n- {degree}, {year}, {institution}{gpa_text}"
            else:
                personal_text += "\n- Computer Science/Engineering Background"
            
            personal_text += "\n\nINTERNSHIPS:"
            if experience:
                for exp in experience:
                    position = exp.get('position', exp.get('title', 'Software Developer'))
                    company = exp.get('company', exp.get('organization', 'Tech Company'))
                    duration = exp.get('duration', exp.get('period', '2023-2024'))
                    description = exp.get('description', exp.get('details', 'Developed applications using modern technologies.'))
                    personal_text += f"\n- {position}, {company} ({duration}): {description}"
            else:
                personal_text += "\n- Eager to gain practical experience in software development and technology innovation."
            
            personal_text += f"\n\nTECHNICAL SKILLS:\n- Languages: {', '.join(found_skills[:15]) if found_skills else 'Programming, Software Development'}"
            
            # Step 2: Create job description if not provided
            if not job_description:
                job_description = f"""
                Job Title: Software Engineering Intern at {company_name}
                
                We are looking for a motivated Software Engineering Intern to join our team at {company_name}. 
                The ideal candidate should have experience with modern programming languages and frameworks. 
                Strong problem-solving skills and ability to work in a collaborative environment are essential.
                
                Required Skills: Python, JavaScript, Machine Learning, Deep Learning, Object-Oriented Programming,
                Database Management, Software Development, Problem Solving, Team Collaboration.
                
                Nice to have: Prolog Programming, Advanced OOPS concepts, Deep Learning frameworks.
                """
            
            # Step 3: Use the ACTUAL aggregator pipeline from main.py
            print("📊 [PHASE 1] Aggregating candidate information using prebuilt pipeline...")
            
            # Extract GitHub URL from personal info if available
            github_url = personal_info.get('github', '')
            if not github_url and 'github' in personal_text.lower():
                # Try to extract from text
                import re
                github_match = re.search(r'https?://github\.com/[\w-]+', personal_text)
                github_url = github_match.group(0) if github_match else ''
            
            # Use the actual aggregator function from the prebuilt pipeline
            candidate_profile = aggregate_candidate_information(
                github_url=github_url,
                personal_text=personal_text,
                github_token=self.github_token
            )
            
            if not candidate_profile:
                print("⚠️ GitHub analysis failed, creating profile from parsed data...")
                # Fallback to creating profile from parsed resume data
                candidate_profile = {
                    'name': personal_info.get('name', 'Professional Candidate'),
                    'email': personal_info.get('email', 'candidate@email.com'),
                    'phone': personal_info.get('phone', '+91-0000000000'),
                    'raw_text_input': personal_text,
                    'skills': found_skills if found_skills else ['Programming', 'Software Development'],
                    'projects': [],
                    'summary_base': f'Experienced professional seeking opportunities at {company_name}'
                }
                
                # Add projects from experience if available
                for exp in experience:
                    if 'project' in exp.get('description', '').lower():
                        candidate_profile['projects'].append({
                            'name': exp.get('position', 'Professional Project'),
                            'description': exp.get('description', 'Professional project experience'),
                            'language': found_skills[0] if found_skills else 'Programming',
                            'deep_analysis': {
                                'dependencies': found_skills[:5],
                                'file_structure': ['src/', 'components/', 'utils/']
                            }
                        })
            
            print("[SUCCESS] Candidate profile aggregated from actual data.")
            
            # Step 4: [PHASE 2] Analyze job description using actual algorithm from main.py
            print("🔍 [PHASE 2] Analyzing job description using prebuilt pipeline...")
            job_requirements = analyze_job_description(job_description)
            if not job_requirements:
                raise Exception("Could not analyze job description")
            print("[SUCCESS] Job requirements extracted using KeyBERT.")
            
            # Step 5: [PHASE 3] Generate customized content using actual AI customizer from main.py
            print("🤖 [PHASE 3] Generating single-page resume content with Gemini using prebuilt pipeline...")
            ai_output = generate_customized_resume_content(
                candidate_profile=candidate_profile,
                job_requirements=job_requirements
            )
            
            if not ai_output:
                raise Exception("AI did not return valid resume data")
            
            resume_data = ai_output.get('resume_data')
            if not resume_data:
                raise Exception("AI content generation failed - no resume_data in response")
            
            print("[SUCCESS] AI-generated resume content using actual pipeline.")
            
            # Step 6: [FINAL STEP] Render PDF using actual renderer from main.py
            print("📄 [FINAL STEP] Rendering resume to PDF using prebuilt pipeline...")
            output_filename = f"{personal_info.get('name', 'candidate').replace(' ', '_')}_{company_name.replace(' ', '_')}_Resume.pdf"
            
            # Use the exact same call as in main.py
            html_content, pdf_path = render_to_pdf(
                resume_data=resume_data,
                template_name='vanguard.html',
                output_filename=output_filename
            )
            
            if not pdf_path:
                raise Exception("PDF rendering failed")
            
            print(f"[SUCCESS] Resume saved as {pdf_path} using actual prebuilt pipeline.")
            
            # Return the complete resume data
            return {
                'success': True,
                'resume_data': resume_data,
                'html_content': html_content or self._generate_html_preview(resume_data),
                'pdf_path': pdf_path,
                'pdf_filename': output_filename,
                'company_name': company_name,
                'missing_skills': parsed_resume_data.get('missing_skills', []),
                'found_skills': found_skills
            }
            
        except Exception as e:
            print(f"❌ Error generating personalized resume: {e}")
            return {
                'success': False,
                'error': str(e),
                'fallback_data': self._generate_fallback_resume(parsed_resume_data, company_name)
            }
    
    def _generate_html_preview(self, resume_data: Dict[str, Any]) -> str:
        """Generate HTML preview of the resume"""
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>{resume_data.get('name', 'Resume')}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; line-height: 1.6; }}
                .header {{ text-align: center; border-bottom: 2px solid #333; padding-bottom: 20px; margin-bottom: 30px; }}
                .name {{ font-size: 28px; font-weight: bold; color: #333; }}
                .job-title {{ font-size: 16px; color: #666; margin: 10px 0; }}
                .contact {{ font-size: 14px; color: #666; }}
                .section {{ margin: 20px 0; }}
                .section h3 {{ color: #333; border-bottom: 1px solid #ddd; padding-bottom: 5px; }}
                .skills {{ display: flex; flex-wrap: wrap; gap: 10px; }}
                .skill {{ background: #f0f0f0; padding: 5px 10px; border-radius: 3px; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="header">
                <div class="name">{resume_data.get('name', 'N/A')}</div>
                <div class="job-title">{resume_data.get('job_title', 'Software Engineer')}</div>
                <div class="contact">{resume_data.get('email', '')} | {resume_data.get('phone', '')}</div>
            </div>
            
            <div class="section">
                <h3>Professional Summary</h3>
                <p>{resume_data.get('professional_summary', 'Motivated professional seeking opportunities.')}</p>
            </div>
            
            <div class="section">
                <h3>Technical Skills</h3>
                <p>{resume_data.get('key_skills_string', 'Various technical skills')}</p>
            </div>
            
            <div class="section">
                <h3>Education</h3>
                {self._format_education_html(resume_data.get('education', []))}
            </div>
        </body>
        </html>
        """
        return html
    
    def _format_education_html(self, education_list):
        """Format education section for HTML"""
        if not education_list:
            return "<p>Education details not provided</p>"
        
        html = ""
        for edu in education_list:
            html += f"""
            <div style="margin-bottom: 10px;">
                <strong>{edu.get('degree', 'Degree')}</strong><br>
                {edu.get('institution', 'Institution')} ({edu.get('graduation_year', 'Year')})
            </div>
            """
        return html
    
    def _generate_fallback_resume(self, parsed_resume_data: Dict[str, Any], company_name: str) -> Dict[str, Any]:
        """Generate a fallback resume if AI generation fails"""
        personal_info = parsed_resume_data.get('personal_info', {})
        found_skills = parsed_resume_data.get('found_skills', [])
        
        return {
            'name': personal_info.get('name', 'John Doe'),
            'job_title': f'{company_name} Internship Candidate',
            'email': personal_info.get('email', 'john.doe@email.com'),
            'phone': personal_info.get('phone', '+91-9876543210'),
            'professional_summary': f'Motivated computer science student with expertise in {", ".join(found_skills[:3])}. Seeking to leverage technical skills at {company_name}.',
            'key_skills_string': ', '.join(found_skills[:12]),
            'education': parsed_resume_data.get('education', [])
        }


# Example usage and testing
if __name__ == "__main__":
    # Test with sample data
    service = ProfessionalResumeService()
    
    sample_parsed_resume = {
        'personal_info': {
            'name': 'John Doe',
            'email': 'john.doe@email.com',
            'phone': '+91-9876543210',
            'location': 'Mumbai, Maharashtra'
        },
        'found_skills': [
            'Python', 'JavaScript', 'React', 'HTML', 'CSS', 'Git',
            'SQL', 'Node.js', 'Java', 'Machine Learning', 'Data Analysis'
        ],
        'missing_skills': ['Prolog Programming', 'OOPS', 'Deep Learning'],
        'experience': [
            {
                'company': 'Tech Corp',
                'position': 'Software Developer',
                'duration': '2022-2024',
                'description': 'Developed web applications using React and Node.js'
            }
        ],
        'education': [
            {
                'degree': 'B.Tech Computer Science',
                'institution': 'IIT Mumbai',
                'year': '2022'
            }
        ]
    }
    
    result = service.generate_personalized_resume(
        parsed_resume_data=sample_parsed_resume,
        company_name="Google India"
    )
    
    print("Result:", json.dumps(result, indent=2))
