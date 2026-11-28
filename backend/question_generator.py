#!/usr/bin/env python3
"""
Question Generator using Gemini API for missing skills
"""

import os
import json
import requests
from typing import List, Dict, Any
from dotenv import load_dotenv

load_dotenv()

class QuestionGenerator:
    def __init__(self):
        self.gemini_api_key = os.getenv('GEMINI_API_KEY')
        if not self.gemini_api_key:
            print("⚠️ GEMINI_API_KEY not found in environment variables")
    
    def generate_mcq_questions(self, missing_skills: List[str], company_name: str = "Company") -> List[Dict[str, Any]]:
        """Generate 10 MCQ questions for missing skills using Gemini with retry mechanism"""
        print(f"🎯 Generating unique MCQ questions for skills: {missing_skills}")
        print(f"🏢 Company: {company_name}")
        
        if not self.gemini_api_key:
            print("❌ GEMINI_API_KEY not found, cannot generate questions")
            return []
        
        # Use the new retry mechanism
        questions = self.generate_questions_with_retry(missing_skills, company_name)
        
        if questions:
            print(f"✅ Successfully generated {len(questions)} unique questions")
            return questions
        else:
            print("❌ Failed to generate questions after all attempts")
            return []
    
    
    def generate_questions_with_retry(self, missing_skills: List[str], company_name: str = "Company") -> List[Dict[str, Any]]:
        """Generate questions with multiple retry attempts and different prompts"""
        if not self.gemini_api_key:
            print("❌ GEMINI_API_KEY not found, cannot generate questions")
            return []
        
        # Try multiple generation attempts with different approaches
        for attempt in range(1, 4):
            print(f"🔄 Generation attempt {attempt}...")
            
            try:
                questions = self._generate_with_different_approach(missing_skills, company_name, attempt)
                if questions and len(questions) > 0:
                    print(f"✅ Successfully generated {len(questions)} unique questions on attempt {attempt}")
                    return questions
            except Exception as e:
                print(f"⚠️ Attempt {attempt} failed: {e}")
                continue
        
        print("❌ Failed to generate questions after all attempts")
        return []
    
    def _generate_with_different_approach(self, missing_skills: List[str], company_name: str, attempt: int) -> List[Dict[str, Any]]:
        """Generate questions with different approaches for each attempt"""
        import time
        current_time = time.strftime("%Y-%m-%d %H:%M:%S")
        skills_text = ", ".join(missing_skills)
        
        # Different prompt approaches for each attempt
        approaches = [
            # Approach 1: Scenario-based questions
            f"""
            Create 10 unique scenario-based multiple choice questions for {company_name} internship.
            Skills to test: {skills_text}
            Time: {current_time}
            
            Focus on:
            - Real-world problem-solving scenarios
            - Industry-specific situations
            - Practical decision-making
            - Current technology trends
            
            Make each question unique and engaging. Avoid generic textbook questions.
            """,
            
            # Approach 2: Best practices and common mistakes
            f"""
            Generate 10 fresh MCQ questions about best practices and common mistakes for skills: {skills_text}
            Company: {company_name}
            Time: {current_time}
            
            Focus on:
            - Industry best practices
            - Common pitfalls and mistakes
            - Performance optimization
            - Security considerations
            
            Create questions that test practical knowledge and experience.
            """,
            
            # Approach 3: Advanced concepts and implementation
            f"""
            Design 10 advanced multiple choice questions for {company_name} internship.
            Required skills: {skills_text}
            Time: {current_time}
            
            Focus on:
            - Advanced implementation details
            - Architecture and design patterns
            - Performance and scalability
            - Integration and deployment
            
            Make questions challenging and industry-relevant.
            """
        ]
        
        prompt = approaches[attempt - 1] + f"""
        
        Format as JSON:
        {{
            "questions": [
                {{
                    "id": 1,
                    "question": "Unique question text?",
                    "options": {{"A": "Option A", "B": "Option B", "C": "Option C", "D": "Option D"}},
                    "correct_answer": "A",
                    "skill": "Specific skill name",
                    "difficulty": "beginner|intermediate|advanced",
                    "explanation": "Detailed explanation"
                }}
            ]
        }}
        
        Return valid JSON only.
        """
        
        # Call Gemini API
        model_name = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={self.gemini_api_key}"
        
        payload = {
            "contents": [{
                "parts": [{
                    "text": prompt
                }]
            }]
        }
        
        response = requests.post(url, json=payload, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            if 'candidates' in result and len(result['candidates']) > 0:
                content = result['candidates'][0]['content']['parts'][0]['text']
                
                # Extract JSON from response
                import re
                json_match = re.search(r'\{.*\}', content, re.DOTALL)
                if json_match:
                    questions_data = json.loads(json_match.group())
                    questions = questions_data.get('questions', [])
                    return questions
        
        return []

# Global instance
question_generator = QuestionGenerator()
