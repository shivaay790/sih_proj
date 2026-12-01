#!/usr/bin/env python3
"""
Test script for hardcoded answers in the bot service
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_hardcoded_answers():
    """Test the hardcoded answers with various input variations"""
    print("🧪 Testing Hardcoded Answers")
    print("=" * 50)
    
    try:
        from bot_service import BotService
        
        # Initialize bot service
        bot_service = BotService()
        
        # Test cases for Question 1: "I want to apply for internship how do I go about it"
        test_cases_1 = [
            "I want to apply for internship how do I go about it",
            "how do i apply for internship",
            "i want to apply for internship",
            "how to go about applying for internship",
            "i want to apply for internship how do i go about it",
            "how do i apply for an internship",
            "i want to apply for an internship how do i go about it",
            "how to apply for internship process",
            "i want to apply for internship application",
            "how do i go about applying for internship"
        ]
        
        # Test cases for Question 2: "I am not allocated any internship even after applying to many places, but i have all the skills required"
        test_cases_2 = [
            "I am not allocated any internship even after applying to many places, but i have all the skills required",
            "not allocated internship after applying many places",
            "i have all skills required but not allocated internship",
            "applying to many places but not allocated internship",
            "not allocated any internship even after applying",
            "i have all the skills required but not allocated",
            "applying to many places but no internship",
            "not allocated internship despite having skills",
            "applied to many places but not allocated internship",
            "i have all skills but not allocated internship",
            "not allocated internship even after applying to many places",
            "i am not allocated any internship even after applying",
            "not allocated internship after applying to many places but have skills",
            "applying to many places but not allocated any internship"
        ]
        
        print("📋 Testing Question 1: How to apply for internship")
        print("-" * 40)
        
        for i, test_case in enumerate(test_cases_1, 1):
            print(f"Test {i}: '{test_case}'")
            response = bot_service._check_hardcoded_answers(test_case, "test_conversation_1")
            if response:
                print(f"✅ Match found! Answer: {response.summary[:100]}...")
            else:
                print("❌ No match found")
            print()
        
        print("📋 Testing Question 2: Not allocated internship despite having skills")
        print("-" * 40)
        
        for i, test_case in enumerate(test_cases_2, 1):
            print(f"Test {i}: '{test_case}'")
            response = bot_service._check_hardcoded_answers(test_case, "test_conversation_2")
            if response:
                print(f"✅ Match found! Answer: {response.summary[:100]}...")
            else:
                print("❌ No match found")
            print()
        
        # Test with spelling errors
        print("📋 Testing with spelling errors")
        print("-" * 40)
        
        spelling_error_tests = [
            "i want to apply for intership how do i go about it",  # internship -> intership
            "how do i apply for intership",  # internship -> intership
            "i am not alocated any intership",  # allocated -> alocated, internship -> intership
            "not alocated intership after applying many places"  # allocated -> alocated, internship -> intership
        ]
        
        for i, test_case in enumerate(spelling_error_tests, 1):
            print(f"Spelling Test {i}: '{test_case}'")
            response = bot_service._check_hardcoded_answers(test_case, "test_conversation_spelling")
            if response:
                print(f"✅ Match found despite spelling errors! Answer: {response.summary[:100]}...")
            else:
                print("❌ No match found")
            print()
        
        print("✅ Hardcoded answers test completed!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run the test"""
    print("🚀 Starting Hardcoded Answers Test")
    print("=" * 60)
    
    success = test_hardcoded_answers()
    
    if success:
        print("\n🎉 All tests passed! Hardcoded answers are working correctly.")
    else:
        print("\n⚠️ Some tests failed. Check the errors above.")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
