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
    try:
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
    except Exception as e:
        print(f"Error in job analysis: {e}")
        # Fallback keywords for software engineering
        return [
            "python", "javascript", "programming", "software development",
            "problem solving", "algorithms", "data structures", "teamwork",
            "communication", "leadership", "project management", "testing"
        ]