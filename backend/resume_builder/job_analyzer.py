from keybert import KeyBERT

def analyze_job_description(job_description_text):
    """
    Analyzes a job description to extract the most important keywords and phrases.
    
    Args:
        job_description_text (str): The full text of the job posting.

    Returns:
        list: A list of the top 15-20 key requirements and skills.
    """
    print("\n[INFO] Analyzing Job Description...")
    kw_model = KeyBERT()
    
    # Use MMR (Maximal Marginal Relevance) to get a diverse set of keywords
    keywords = kw_model.extract_keywords(job_description_text, 
                                         keyphrase_ngram_range=(1, 3), 
                                         stop_words='english', 
                                         use_mmr=True, 
                                         diversity=0.7,
                                         top_n=20)
    
    # We only need the keywords themselves, not their scores
    extracted_keywords = [kw for kw, score in keywords]
    print("[SUCCESS] Job Description analysis complete.")
    return extracted_keywords

if __name__ == '__main__':
    sample_jd = """
    Job Title: Senior Python Backend Engineer (Remote)

    We are looking for a seasoned Python Backend Engineer to join our cloud services team.
    The ideal candidate will have deep experience designing, building, and maintaining scalable,
    high-performance APIs using FastAPI or Django. You will be responsible for our data processing
    pipelines, working extensively with PostgreSQL, Redis, and Celery. A strong understanding
    of cloud infrastructure, particularly AWS (S3, EC2, Lambda), is essential. You must be
    proficient with Docker and have experience deploying applications with CI/CD pipelines (e.g., GitHub Actions).
    Experience with testing frameworks like Pytest is required.
    """
    
    requirements = analyze_job_description(sample_jd)
    print("\n--- Extracted Job Requirements ---")
    for req in requirements:
        print(f"- {req}")