g #!/usr/bin/env python3
"""
Debug script for hardcoded answers
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def debug_hardcoded_answers():
    """Debug the hardcoded answers matching"""
    print("🔍 Debugging Hardcoded Answers")
    print("=" * 50)
    
    try:
        from bot_service import BotService
        
        # Initialize bot service
        bot_service = BotService()
        
        # Test the exact message from the user
        test_message = "I am not allocated any internship even after applying to many places, but i have all the skills required"
        
        print(f"Testing message: '{test_message}'")
        print("-" * 50)
        
        # Test the matching logic step by step
        message_lower = test_message.lower().strip()
        print(f"Lowercase message: '{message_lower}'")
        
        # Hardcoded questions and answers
        hardcoded_qa = [
            {
                "keywords": ["apply", "internship", "application", "how", "go", "about", "process", "want", "i"],
                "answer": "Go to the government department, section Select the organization you are interested in, upload your resume, and, if required, complete the optional assessment test. Based on your profile and submissions, a roadmap will be provided to highlight any areas for improvement that align with the company's requirements."
            },
            {
                "keywords": ["not", "allocated", "internship", "applying", "places", "skills", "required", "many", "even", "after", "but", "have", "all"],
                "answer": "Securing an internship can be a competitive process. Apply in the dispute portal for human review."
            }
        ]
        
        # Check for second question first (more specific)
        qa2 = hardcoded_qa[1]
        qa2_keywords = qa2["keywords"]
        qa2_matching = sum(1 for keyword in qa2_keywords if keyword in message_lower)
        
        print(f"Question 2 keywords: {qa2_keywords}")
        print(f"Question 2 matching count: {qa2_matching}")
        
        # Check for specific keywords that indicate the second question
        specific_keywords = ["not", "allocated", "even", "after", "applying", "many", "places"]
        specific_matches = sum(1 for keyword in specific_keywords if keyword in message_lower)
        
        print(f"Specific keywords: {specific_keywords}")
        print(f"Specific matches count: {specific_matches}")
        
        # Check which specific keywords matched
        matched_specific = [keyword for keyword in specific_keywords if keyword in message_lower]
        print(f"Matched specific keywords: {matched_specific}")
        
        # Check which qa2 keywords matched
        matched_qa2 = [keyword for keyword in qa2_keywords if keyword in message_lower]
        print(f"Matched qa2 keywords: {matched_qa2}")
        
        # Test the conditions
        condition1 = specific_matches >= 2
        condition2 = qa2_matching >= 3
        
        print(f"Condition 1 (specific_matches >= 2): {condition1} ({specific_matches} >= 2)")
        print(f"Condition 2 (qa2_matching >= 3): {condition2} ({qa2_matching} >= 3)")
        
        if condition1 and condition2:
            print("✅ Should return Question 2 answer!")
            print(f"Answer: {qa2['answer']}")
        else:
            print("❌ Conditions not met, will not return Question 2 answer")
        
        # Test the actual method
        print("\n" + "=" * 50)
        print("Testing actual method:")
        response = bot_service._check_hardcoded_answers(test_message, "test_conversation")
        if response:
            print(f"✅ Method returned: {response.summary}")
        else:
            print("❌ Method returned None")
        
        return True
        
    except Exception as e:
        print(f"❌ Debug failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run the debug"""
    print("🚀 Starting Hardcoded Answers Debug")
    print("=" * 60)
    
    success = debug_hardcoded_answers()
    
    if success:
        print("\n🎉 Debug completed!")
    else:
        print("\n⚠️ Debug failed. Check the errors above.")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
