#!/usr/bin/env python3
"""
Test script to check resume parsing API format
"""

import requests
import json

def test_resume_parsing():
    """Test the resume parsing endpoint"""
    
    # Test with a sample PDF file
    url = "http://localhost:8000/parse-resume"
    
    # Create a simple test file or use existing one
    test_text = """
    John Smith
    Email: john.smith@email.com
    Phone: +91-9876543210
    
    EDUCATION:
    - B.Tech Computer Science, IIT Delhi, 2022
    
    EXPERIENCE:
    - Software Developer, Google, 2022-2024
    - Built web applications using Python and React
    
    SKILLS:
    Python, JavaScript, React, Node.js, Machine Learning, SQL
    """
    
    # Save as text file for testing
    with open('test_resume.txt', 'w') as f:
        f.write(test_text)
    
    try:
        with open('test_resume.txt', 'rb') as f:
            files = {'file': ('test_resume.txt', f, 'text/plain')}
            response = requests.post(url, files=files)
        
        print("Status Code:", response.status_code)
        print("Response:")
        print(json.dumps(response.json(), indent=2))
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_resume_parsing()
