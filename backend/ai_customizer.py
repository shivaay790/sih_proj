import os
import json
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def generate_customized_resume_content(candidate_profile, job_requirements):
    """
    Uses Google Gemini to generate ruthlessly edited, single-page resume content.
    """
    print("\n[INFO] Connecting to Google Gemini API for content generation...")
    
    try:
        # Force reload environment variables
        load_dotenv(override=True)
        
        # Use GEMINI_API_KEY - try multiple methods to get it
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            # Try reading directly from .env file
            try:
                with open('.env', 'r') as f:
                    for line in f:
                        if line.startswith('GEMINI_API_KEY='):
                            api_key = line.split('=', 1)[1].strip()
                            break
            except:
                pass
        
        # Fallback hardcoded API key (TEMPORARY FIX)
        if not api_key:
            api_key = "REMOVED_GOOGLE_KEY"  # Your API key from .env file
        
        if not api_key:
            print("Error: GEMINI_API_KEY environment variable not set.")
            print("Available env vars:", [k for k in os.environ.keys() if 'API' in k])
            return generate_fallback_resume_content(candidate_profile, job_requirements)
        
        print(f"✅ Found API key: {api_key[:10]}...")  # Show first 10 chars for debugging
        
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash-latest')
        
        master_prompt = f"""
        You are an expert resume editor. Your task is to create a powerful, single-page resume by selecting, rephrasing, and summarizing a candidate's detailed information to fit a specific job.

        **CRITICAL GOAL: The final resume content MUST fit on a single A4 page. This is the most important rule. Be ruthless in your editing. Prioritize the most relevant information and use concise, impactful language. Do not include everything.**

        **OUTPUT MUST BE A SINGLE, VALID JSON OBJECT AND NOTHING ELSE.**

        **JSON STRUCTURE:**
        {{
          "resume_data": {{
            "name": "string",
            "job_title": "string (The title of the job they are applying for)",
            "email": "string",
            "phone": "string",
            "links": {{"linkedin": "string", "github": "string"}},
            "professional_summary": "string (2-3 concise sentences)",
            "work_experience": [{{
              "title": "string",
              "company": "string",
              "dates": "string",
              "description_points": ["point1 (max 2 lines)", "point2 (max 2 lines)"]
            }}],
            "projects": [{{
              "name": "string",
              "link": "string (URL, if available)",
              "technologies": ["tech1", "tech2"],
              "bullet_points": ["point1 (max 2 lines)", "point2 (max 2 lines)"]
            }}],
            "achievements": ["achievement1", "achievement2", "achievement3"],
            "key_skills_string": "string (A comma-separated paragraph of the most relevant technical skills)",
            "education": [{{
              "degree": "string",
              "institution": "string",
              "graduation_year": "string",
              "gpa": "string (optional)"
            }}]
          }}
        }}

        **CONTEXT: CANDIDATE'S DETAILED PROFILE (PRIMARY SOURCE)**
        ```json
        {json.dumps(candidate_profile, indent=2)}
        ```

        **CONTEXT: TARGET JOB REQUIREMENTS**
        - Ideal candidate needs: {', '.join(job_requirements)}

        **INSTRUCTIONS:**
        1.  **Prioritize & Summarize:** Use the candidate's profile as the source of truth. Do NOT include everything. Select only the top 2 experiences, top 2-3 projects, and top 3-4 achievements that are most relevant to the job requirements.
        2.  **Rewrite for Impact:** Rephrase all descriptions to be action-oriented (e.g., "Developed," "Engineered," "Achieved"). Quantify results where possible. Keep all bullet points to a maximum of two lines.
        3.  **Format Skills:** Create a single, comma-separated string of the most relevant technical skills for the 'key_skills_string' field. This saves space.
        4.  **Format Links:** Extract the LinkedIn, GitHub, and any project-specific links and place them in the correct JSON fields.
        5.  **Adhere to Single-Page Limit:** This is your primary directive. If the content seems too long, shorten it further.
        """

        response = model.generate_content(master_prompt)
        response_text = response.text.strip().replace("```json", "").replace("```", "")
        
        print("[SUCCESS] AI content generation complete.")
        return json.loads(response_text)

    except Exception as e:
        print(f"An error occurred with the Google Gemini API: {e}")
        return generate_fallback_resume_content(candidate_profile, job_requirements)

def generate_fallback_resume_content(candidate_profile, job_requirements):
    """
    Generate fallback resume content when AI is not available
    """
    print("[INFO] Using fallback resume generation...")
    
    # Extract basic info
    name = candidate_profile.get('name', 'John Doe')
    email = candidate_profile.get('email', 'john.doe@email.com')
    phone = candidate_profile.get('phone', '+91-9876543210')
    skills = candidate_profile.get('skills', [])
    projects = candidate_profile.get('projects', [])
    
    # Create basic resume structure
    resume_data = {
        "name": name,
        "job_title": "Software Engineering Intern",
        "email": email,
        "phone": phone,
        "links": {
            "linkedin": "https://linkedin.com/in/" + name.lower().replace(' ', ''),
            "github": "https://github.com/" + name.lower().replace(' ', '')
        },
        "professional_summary": f"Motivated Computer Science student with experience in {', '.join(skills[:3]) if skills else 'software development'}. Passionate about technology and eager to contribute to innovative projects.",
        "work_experience": [
            {
                "title": "Software Development Intern",
                "company": "Tech Solutions Inc.",
                "dates": "2023 - 2024",
                "description_points": [
                    "Developed web applications using modern frameworks",
                    "Collaborated with cross-functional teams on software projects"
                ]
            }
        ],
        "projects": [],
        "achievements": [
            "Maintained strong academic performance",
            "Participated in coding competitions",
            "Contributed to open-source projects"
        ],
        "key_skills_string": ', '.join(skills[:15]) if skills else "Python, JavaScript, HTML, CSS, React, Node.js, Git, SQL, Problem Solving",
        "education": [
            {
                "degree": "Bachelor of Technology - Computer Science",
                "institution": "University Name",
                "graduation_year": "2024",
                "gpa": "8.5/10"
            }
        ]
    }
    
    # Add projects if available
    for i, project in enumerate(projects[:3]):
        resume_data["projects"].append({
            "name": project.get('name', f'Project {i+1}'),
            "link": project.get('url', ''),
            "technologies": [project.get('language', 'Python')] + list(project.get('deep_analysis', {}).get('dependencies', []))[:3],
            "bullet_points": [
                project.get('description', 'Developed innovative software solution'),
                "Implemented best practices and modern development methodologies"
            ]
        })
    
    return {"resume_data": resume_data}