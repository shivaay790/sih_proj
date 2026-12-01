#!/usr/bin/env python3
"""
Test script for dynamic question generation with real data
"""

import os
import sys
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add backend to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from question_generator import question_generator

def test_dynamic_question_generation():
    """Test dynamic question generation with real company and resume data"""
    print("🧪 Testing Dynamic Question Generation")
    print("=" * 60)
    
    # Test data - simulate real parsed resume
    parsed_resume_data = {
        "skills": [
            {"skill": "Python", "confidence": 0.9},
            {"skill": "Machine Learning", "confidence": 0.8},
            {"skill": "Data Analysis", "confidence": 0.7}
        ],
        "experience": [
            {"title": "Data Analyst", "company": "Tech Corp", "duration": "2 years"}
        ],
        "education": [
            {"degree": "B.Tech Computer Science", "institution": "IIT", "year": "2022"}
        ]
    }
    
    # Test data - simulate real company data
    company_data = {
        "id": 1,
        "company_name": "Google",
        "internship_requirements": [
            "Python",
            "Machine Learning", 
            "Deep Learning",
            "OOPS",
            "Data Structures"
        ]
    }
    
    print("📋 Test Data:")
    print(f"  User Skills: {[skill['skill'] for skill in parsed_resume_data['skills']]}")
    print(f"  Company: {company_data['company_name']}")
    print(f"  Required Skills: {company_data['internship_requirements']}")
    
    # Calculate missing skills
    user_skills = [skill['skill'] for skill in parsed_resume_data['skills']]
    required_skills = company_data['internship_requirements']
    missing_skills = [skill for skill in required_skills 
                     if not any(user_skill.lower() in skill.lower() or 
                               skill.lower() in user_skill.lower() 
                               for user_skill in user_skills)]
    
    print(f"  Missing Skills: {missing_skills}")
    print()
    
    # Check if API key is available
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        print("❌ GEMINI_API_KEY not found in environment variables")
        print("Please set your Gemini API key in the .env file")
        return False
    
    print("✅ GEMINI_API_KEY found in environment variables")
    print()
    
    # Test 1: Generate questions for missing skills
    if missing_skills:
        print("🔄 Test 1: Generating questions for missing skills...")
        questions = question_generator.generate_mcq_questions(
            missing_skills, 
            company_data['company_name']
        )
        
        if questions:
            print(f"✅ Generated {len(questions)} questions for missing skills")
            print("\n📝 Sample Questions for Missing Skills:")
            for i, q in enumerate(questions[:2], 1):
                print(f"\n  Question {i}:")
                print(f"    Q: {q.get('question', 'N/A')}")
                print(f"    Skill: {q.get('skill', 'N/A')}")
                print(f"    Difficulty: {q.get('difficulty', 'N/A')}")
        else:
            print("❌ No questions generated for missing skills")
    else:
        print("ℹ️  No missing skills found, testing with all required skills...")
        questions = question_generator.generate_mcq_questions(
            required_skills, 
            company_data['company_name']
        )
        
        if questions:
            print(f"✅ Generated {len(questions)} questions for all required skills")
        else:
            print("❌ No questions generated")
    
    print()
    
    # Test 2: Test with different company
    print("🔄 Test 2: Testing with different company...")
    microsoft_data = {
        "company_name": "Microsoft",
        "internship_requirements": ["C#", "Azure", "SQL Server", "ASP.NET"]
    }
    
    questions2 = question_generator.generate_mcq_questions(
        microsoft_data['internship_requirements'],
        microsoft_data['company_name']
    )
    
    if questions2:
        print(f"✅ Generated {len(questions2)} questions for Microsoft")
        print(f"  First question skill: {questions2[0].get('skill', 'N/A')}")
    else:
        print("❌ No questions generated for Microsoft")
    
    print()
    
    # Test 3: Verify uniqueness
    print("🔄 Test 3: Testing question uniqueness...")
    questions3 = question_generator.generate_mcq_questions(
        missing_skills[:2] if missing_skills else required_skills[:2],
        company_data['company_name']
    )
    
    if questions and questions3:
        # Check if questions are different
        first_questions = [q.get('question', '') for q in questions[:2]]
        second_questions = [q.get('question', '') for q in questions3[:2]]
        
        if first_questions != second_questions:
            print("✅ Questions are unique between calls")
        else:
            print("⚠️  Questions appear to be the same (may be due to caching)")
    
    print("\n" + "=" * 60)
    print("✅ Dynamic question generation test completed!")
    return True

if __name__ == "__main__":
    success = test_dynamic_question_generation()
    if not success:
        sys.exit(1)
