import os
import json
import sys
from dotenv import load_dotenv
from aggregator import aggregate_candidate_information
from job_analyzer import analyze_job_description
from ai_customizer import generate_customized_resume_content
from renderer import render_to_pdf

# Load environment variables from the .env file
load_dotenv()

if __name__ == '__main__':
    print("--- INTELLIGENT RESUME ARCHITECT ---")

    # --- STEP 0: LOAD SECURE CONFIGURATION ---
    GITHUB_PAT = os.environ.get('GITHUB_TOKEN')
    GOOGLE_API_KEY = os.environ.get('GOOGLE_API_KEY') 
    
    # Use fallback values if API keys not found
    GITHUB_PAT = GITHUB_PAT or 'fallback_token'
    GOOGLE_API_KEY = GOOGLE_API_KEY or 'REMOVED_GOOGLE_KEY'
    print(f"✅ Configuration loaded with API key fallbacks")

    # --- STEP 1: DEFINE INPUTS ---
    github_url = "https://github.com/example"
    personal_info_text = """
    FULL NAME: Demo Student
    CONTACT: +91 XXXXXXXXXX | candidate@example.com
    
    LINKS:
    - LinkedIn: https://linkedin.com/in/example
    - GitHub: https://github.com/example

    EDUCATION:
    - B.TECH (Computer Engineering), 2024-2028, Delhi Technological University, New Delhi. Score: 9.2
    - CBSE (Class XII), 2024, Apeejay School, Pitampura. Score: 94.8%
    - CBSE (Class X), 2022, Apeejay School, Pitampura. Score: 96%

    INTERNSHIPS:
    - Social Media and Marketing Intern, Cookieman, Chennai (June 2024 - July 2024): Built social media strategy to enhance marketing. Helped boost follower count by 15% on Instagram.
    - Indian Army AI-ML INTERN, DGIS, MISO, Delhi (June 2025 - Aug 2025): Developed SAMPURNAC, a multi-modular preprocessing pipeline for images, structured data and speech. Worked with Confidential Data.

    ACADEMIC PROJECTS:
    - Prediction of pre-eclampsia using machine learning: Research Paper published on Cureus | Link: https://www.cureus.com/articles/325163-prediction-of-pre-eclampsia-using-machine-learning--a-systematic-review | (2024): Co-authored a published review analyzing ML models (XGBoost, Random Forest, Neural Networks) for early prediction of preeclampsia. Followed PRISMA guidelines and evaluated model performance (AUC 0.76-0.97). Technologies: Python, Scikit-learn, XGBoost, Random Forest, Neural Networks.
    - Hand Recognition Model: Built a compact CNN that classifies hand gestures with 95% validation accuracy. Technologies: Python, CNNs, OpenCV, NumPy.
    - Super Image Resolution Using GANS, Transformers and CNN: Developed SwinIR and GAN models to upscale low-resolution images by 4x. Achieved a PSNR of 26.
    - E2E-Fashion-Project: Developed a Virtual Try-On (VTO) system using IDM-VTON for photo-realistic garment synthesis and built a high-fidelity reconstruction pipeline.

    ACADEMIC ACHIEVEMENTS AND AWARDS:
    - 2nd Runner Up, Product Case Competition 2.0, BITS PILANI Apogee'25
    - Runner Up, IMPACT: E, BITS PILANI Apogee'25
    - Runner Up in E-Conjecture: Economics and Public Policy Case Study Event, at IIM Indore
    - National Finalist in Vendition Vendetta: The Marketing Event, at IIM Indore

    TECHNICAL SKILLS:
    - Languages: C, C++, Python, HTML/CSS. Other Skills: PyTorch, TensorFlow, Transformers, Computer Vision, Object Recognition, Deep Learning, CNNs, GANs, Scikit-learn, XGBoost, Random Forest, Data Augmentation, Model Deployment, Data Preprocessing, Image Processing, Machine Learning Pipelines.
    """
    
    job_description = """
    Job Title: Machine Learning Engineer (Computer Vision)
    We are looking for a skilled Computer Vision Engineer to join our AI research team. The ideal candidate will have strong experience designing and deploying models for tasks like object recognition. You will be responsible for building vision pipelines, working with PyTorch. A solid understanding of deep learning architectures (CNNs, transformers), and image processing is essential. Experience with research and publications is a major plus.
    """

    # --- MAIN EXECUTION PIPELINE ---
    try:
        # Phase 1: Aggregate
        print("\n[PHASE 1] Aggregating candidate information...")
        candidate_profile = aggregate_candidate_information(
            github_url=github_url,
            personal_text=personal_info_text,
            github_token=GITHUB_PAT
        )
        if not candidate_profile: sys.exit("\nERROR: Could not generate candidate profile.")
        print("[SUCCESS] Candidate profile aggregated.")

        # Phase 2: Analyze Job
        print("\n[PHASE 2] Analyzing job description...")
        job_requirements = analyze_job_description(job_description)
        if not job_requirements: sys.exit("\nERROR: Could not analyze job description.")
        print("[SUCCESS] Job requirements extracted.")

        # Phase 3: Generate Content
        print("\n[PHASE 3] Generating single-page resume content with Gemini...")
        ai_output = generate_customized_resume_content(
            candidate_profile=candidate_profile,
            job_requirements=job_requirements
        )
        
        if ai_output:
            resume_data = ai_output.get('resume_data')

            if not resume_data:
                sys.exit("\n--- FAILED: AI did not return valid resume data. ---")

            print("\n--- FINAL AI-GENERATED RESUME CONTENT (JSON) ---")
            print(json.dumps(resume_data, indent=2))
            
            # Final Step: Render PDF using the new Vanguard template
            render_to_pdf(resume_data, template_name="vanguard.html", output_filename="Demo_Student_Resume_Vanguard.pdf")
            
        else:
            print("\n--- FAILED TO GENERATE RESUME CONTENT ---")
            
    except Exception as e:
        print(f"\nA critical error occurred: {str(e)}")
        sys.exit(1)