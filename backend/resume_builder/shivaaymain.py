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

    # --- STEP 1: DEFINE NEW CANDIDATE AND JOB INPUTS ---
    
    # Candidate's Information (Transcribed from the new resume image)
    github_url = "https://github.com/shivaay790"
    personal_info_text = """
    FULL NAME: Shivaay Dhondiyal
    CONTACT: +91 00000 00000 | demo@example.com
    
    LINKS:
    - LinkedIn: https://www.linkedin.com/in/shivaay-dhondiyal/ (Placeholder link)
    - GitHub: https://github.com/shivaay790

    EDUCATION:
    - B.Tech in Computer Science and Engineering, Delhi Technological University (DTU), Delhi (August 2024 – Present)
    - High School Diploma (Science Stream), Delhi Private School, Dubai (DPSD) (April 2011 – April 2024)
      - 12th board: 94.2%
      - 10th board: 93%

    WORK EXPERIENCE:
    - AI Intern, COTECH IT Solutions (Oct 2024 - Nov 2024):
      - Sentiment Analysis (NLP Project): Developed an NLP-based sentiment classifier on product reviews using TF-IDF, Word2Vec and Transformer models (BERT). Implemented Logistic Regression, SVM and Naïve Bayes for text classification. Optimized model performance through hyperparameter tuning (GridSearchCV) and evaluation using confusion matrices. Project Link: https://github.com/shivaay790/Sentiment-Analysis
      - Carpole Problem (RL Project): Designed an RL-based optimization system using Proximal Policy Optimization (PPO). Applied reward shaping and hyperparameter tuning to improve model convergence. Evaluated policies using customized simulation environments. Project Link: https://github.com/shivaay790/Carpole-problem

    PROJECTS:
    - AI-powered SEO optimization (Backend Lead): Developed an AI-driven SEO optimization tool using BERT embeddings. Designed and implemented a backend pipeline integrating TF-IDF, Named Entity Recognition (NER), and keyword clustering for real-time content analysis. Project Link: https://github.com/shivaay790/SEO_forge
    - Mental health chatbot: Designed using Streamlit for the frontend and Gemini API for the backend. The system uses prompt engineering to guide the chatbot’s tone and leverages RAG to improve response quality by retrieving information from a FAISS-powered vector store. Project Link: https://arcesium-x-icfdr-hackathon-n2awpzfnmzv5pd6f4rvtqd.streamlit.app/

    POSITIONS OF RESPONSIBILITIES:
    - Member – AIMS DTU (October 2024 – Present): Worked on Hand Gesture Recognition using Computer Vision and Deep Learning. Implemented OpenCV & Mediapipe for real-time hand tracking and a CNN model for gesture classification.
    - Corporate Executive, Yuvaan, Literature & Film Fest DTU (August 2024 – Present): Cultivated relationships with corporate sponsors, secured funding, and led negotiations for strategic partnerships.

    TECHNICAL SKILLS:
    - Languages & Core CS: C, C++ (OOPS), Python (Numpy, Pandas, Scikit-Learn, Matplotlib, OOPS)
    - Web & Databases: HTML, CSS, MySQL, JS
    - Competitive Programming: Leetcode 1563 max
    - Soft Skills: Fluent in English and Hindi, Adaptability, Problem solving, Collaboration
    """
    
    # New Job Description for an NLP role
    job_description = """
    Job Title: AI Engineer (Natural Language Processing)
    Company: InnovateAI Corp.
    
    We are seeking a creative AI Engineer specializing in NLP to help us build the next generation of intelligent language products. The ideal candidate will have hands-on experience developing and fine-tuning models for tasks like text classification and sentiment analysis. You will be responsible for the full model lifecycle, from data preprocessing to performance optimization.
    
    Key Responsibilities:
    - Design, develop, and deploy NLP models using frameworks like Scikit-Learn and transformer-based architectures (BERT).
    - Implement and optimize machine learning pipelines, including hyperparameter tuning with tools like GridSearchCV.
    - Work with core Python data science libraries (Pandas, Numpy).
    - Experience with LLM systems, RAG, or vector databases is a strong plus.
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
            
            # Final Step: Render PDF using the Vanguard template
            render_to_pdf(resume_data, template_name="vanguard.html", output_filename="Shivaay_Dhondiyal_Resume_Vanguard.pdf")
            
        else:
            print("\n--- FAILED TO GENERATE RESUME CONTENT ---")
            
    except Exception as e:
        print(f"\nA critical error occurred: {str(e)}")
        sys.exit(1)