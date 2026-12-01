#!/usr/bin/env python3
"""
Test script for the updated question generator
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add backend to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from question_generator import question_generator

def test_question_generation():
    """Test the question generation functionality"""
    print("🧪 Testing Question Generator")
    print("=" * 50)
    
    # Test data
    missing_skills = ['Python', 'Machine Learning', 'OOPS']
    company_name = 'Google'
    
    print(f"📋 Missing Skills: {missing_skills}")
    print(f"🏢 Company: {company_name}")
    print()
    
    # Check if API key is available
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        print("❌ GEMINI_API_KEY not found in environment variables")
        print("Please set your Gemini API key in the .env file")
        return False
    
    print("✅ GEMINI_API_KEY found in environment variables")
    print()
    
    # Generate questions
    print("🔄 Generating questions...")
    questions = question_generator.generate_mcq_questions(missing_skills, company_name)
    
    if not questions:
        print("❌ No questions generated")
        return False
    
    print(f"✅ Generated {len(questions)} questions")
    print()
    
    # Display first few questions
    print("📝 Sample Questions:")
    print("-" * 30)
    
    for i, question in enumerate(questions[:3], 1):
        print(f"\nQuestion {i}:")
        print(f"  Q: {question.get('question', 'N/A')}")
        print(f"  Options:")
        for key, value in question.get('options', {}).items():
            print(f"    {key}: {value}")
        print(f"  Correct Answer: {question.get('correct_answer', 'N/A')}")
        print(f"  Skill: {question.get('skill', 'N/A')}")
        print(f"  Difficulty: {question.get('difficulty', 'N/A')}")
        print(f"  Explanation: {question.get('explanation', 'N/A')}")
    
    print("\n" + "=" * 50)
    print("✅ Test completed successfully!")
    return True

if __name__ == "__main__":
    success = test_question_generation()
    if not success:
        sys.exit(1)
